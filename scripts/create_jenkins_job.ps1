<#
    Creates the Jenkins credential and the assignment pipeline job.
    Requires Jenkins running on http://localhost:8081 by default (admin / admin123).
    Override the port with -JenkinsPort if needed.

    Usage: powershell -ExecutionPolicy Bypass -File scripts\create_jenkins_job.ps1
#>

param(
    [string]$JenkinsPort = "8081"
)

$ErrorActionPreference = "Continue"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Base        = "http://localhost:${JenkinsPort}"
$CredId      = "fa23bai023-github"
$JobName     = "FA23-BAI-023-DevOps-Assignment-03"
$RepoUrl     = "https://github.com/Abdullah200401/devops-assignment-03-FA23-BAI-023.git"
$GitUser     = "Abdullah200401"

# The token is read from the Windows credential store, never printed.
$env:GIT_TERMINAL_PROMPT = 0
$cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
$token = (($cred | Select-String '^password=').ToString() -replace '^password=','').Trim()
if (-not $token) { throw "No GitHub credential found on this PC." }

$basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("admin:admin123"))
$authHeader = @{ Authorization = "Basic $basic" }

# One session for the crumb and every write request.
$session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
$crumbInfo = Invoke-RestMethod "$Base/crumbIssuer/api/json" -Headers $authHeader -WebSession $session
$crumbHeader = @{ $crumbInfo.crumbRequestField = $crumbInfo.crumb }
$headers = $authHeader + $crumbHeader
"crumb=$($crumbInfo.crumb.Substring(0,8))..."

Write-Host "==> Jenkins credential" -ForegroundColor Cyan
$escapedToken = [System.Security.SecurityElement]::Escape($token)
$credXml = @"
<com.cloudbees.plugins.credentials.impl.UsernamePasswordCredentialsImpl>
  <scope>GLOBAL</scope>
  <id>$CredId</id>
  <description>GitHub account for FA23-BAI-023 assignment repository</description>
  <username>$GitUser</username>
  <password>$escapedToken</password>
</com.cloudbees.plugins.credentials.impl.UsernamePasswordCredentialsImpl>
"@
$credExists = $false
try {
    $list = Invoke-RestMethod "$Base/credentials/store/system/domain/_/api/json?tree=credentials[id]" -Headers $authHeader -WebSession $session
    $credExists = [bool]($list.credentials | Where-Object { $_.id -eq $CredId })
} catch {}
if ($credExists) {
    Write-Host "Credential already present."
} else {
    try {
        Invoke-RestMethod "$Base/credentials/store/system/domain/_/createCredentials" -Method Post `
            -Headers $headers -WebSession $session -ContentType "application/xml" -Body ([Text.Encoding]::UTF8.GetBytes($credXml)) | Out-Null
        Write-Host "Credential created."
    } catch {
        Write-Host "Credential error: $($_.Exception.Message)"
    }
}

Write-Host "==> Pipeline job" -ForegroundColor Cyan
$configPath = Join-Path $ProjectRoot "jenkins\fa23bai023-pipeline-config.xml"
$config = (Get-Content $configPath -Raw).Replace("__REPO_URL__", $RepoUrl)
$config = $config.Replace("<?xml version='1.1' encoding='UTF-8'?>", "")
Set-Content -Path (Join-Path $ProjectRoot "jenkins\job-config-resolved.xml") -Value $config -Encoding UTF8

$encoded = [System.Uri]::EscapeDataString($JobName)
$existing = $null
try { $existing = Invoke-RestMethod "$Base/job/$encoded/api/json" -Headers $authHeader -WebSession $session } catch {}

try {
    if ($existing) {
        Invoke-RestMethod "$Base/job/$encoded/config.xml" -Method Post -Headers $headers -WebSession $session `
            -ContentType "application/xml" -Body ([Text.Encoding]::UTF8.GetBytes($config)) | Out-Null
        Write-Host "Job updated."
    } else {
        Invoke-RestMethod "$Base/createItem?name=$encoded" -Method Post -Headers $headers -WebSession $session `
            -ContentType "application/xml" -Body ([Text.Encoding]::UTF8.GetBytes($config)) | Out-Null
        Write-Host "Job created."
    }
} catch {
    Write-Host "JOB ERROR: $($_.Exception.Message)"
}

$check = $null
try { $check = Invoke-RestMethod "$Base/job/$encoded/api/json" -Headers $authHeader -WebSession $session } catch {}
if ($check) { Write-Host "Pipeline URL: $Base/job/$encoded/  (builds: $($check.builds.Count))" -ForegroundColor Green }
else { Write-Host "Job was not created." -ForegroundColor Red }
