<#
    DevOps Assignment 03 - Docker and Jenkins infrastructure.
    Creates an isolated network, volumes, controller and Linux build agent
    for registration number FA23-BAI-023. Reuses the local Jenkins image.

    Usage:  powershell -ExecutionPolicy Bypass -File scripts\setup_jenkins_docker.ps1
            Optional: -JenkinsPort 8081 -AgentPort 50001

    Port 8080 may be used by another student's Jenkins on the shared laptop,
    so this project publishes its controller on 8081 by default and binds it
    to 127.0.0.1 only.
#>

param(
    [string]$JenkinsPort = "8081",
    [string]$AgentPort   = "50001"
)

$ErrorActionPreference = "Continue"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Prefix      = "fa23bai023"
$Network     = "$Prefix-jenkins-net"
$HomeVolume  = "$Prefix-jenkins-home"
$WsVolume    = "$Prefix-agent-workspace"
$Controller  = "$Prefix-jenkins"
$Agent       = "$Prefix-agent"
$Image       = "$Prefix-jenkins:latest"
$AgentImage  = "$Prefix-jenkins-agent:latest"

function Test-Named($args_list, $name) {
    return ($args_list -contains $name)
}

Write-Host "==> Network and volumes" -ForegroundColor Cyan
$networks = docker network ls --format "{{.Name}}" 2>$null
if (-not (Test-Named $networks $Network)) { docker network create $Network 2>$null | Out-Null }

$volumes = docker volume ls --format "{{.Name}}" 2>$null
foreach ($vol in @($HomeVolume, $WsVolume)) {
    if (-not (Test-Named $volumes $vol)) { docker volume create $vol 2>$null | Out-Null }
}

Write-Host "==> Controller container" -ForegroundColor Cyan
$names = docker ps -a --format "{{.Names}}" 2>$null
if (Test-Named $names $Controller) {
    # Recreate the container so the configured host ports are applied;
    # the named volume keeps Jenkins configuration, jobs and builds.
    docker rm -f $Controller 2>$null | Out-Null
}
docker run -d --name $Controller `
    --network $Network --network-alias $Controller `
    -p "127.0.0.1:${JenkinsPort}:8080" -p "127.0.0.1:${AgentPort}:50000" `
    --cpus 2 --memory 2g `
    -v "${HomeVolume}:/var/jenkins_home" `
    -v "${ProjectRoot}\jenkins\init.groovy.d:/var/jenkins_home/init.groovy.d:ro" `
    $Image 2>$null | Out-Null

Write-Host "==> Waiting for Jenkins to answer" -ForegroundColor Cyan
$ready = $false
for ($i = 0; $i -lt 90; $i++) {
    try {
        $r = Invoke-WebRequest "http://localhost:${JenkinsPort}/login" -UseBasicParsing -TimeoutSec 3
        if ($r.StatusCode -eq 200) { $ready = $true; break }
    } catch { Start-Sleep -Seconds 2 }
}
if (-not $ready) { throw "Jenkins did not start in time. Check: docker logs $Controller" }
Write-Host "Jenkins is up on http://localhost:${JenkinsPort}" -ForegroundColor Green

Write-Host "==> Build agent container" -ForegroundColor Cyan
$secret = ((docker exec $Controller cat /var/jenkins_home/agent-secret.txt) 2>$null) -join ""
$secret = $secret.Trim()
if (-not $secret) { throw "Agent secret not found. The bootstrap script may have failed." }

$names = docker ps -a --format "{{.Names}}" 2>$null
if (Test-Named $names $Agent) { docker rm -f $Agent 2>$null | Out-Null }
docker run -d --name $Agent `
    --network $Network `
    --cpus 1 --memory 1g `
    -v "${WsVolume}:/home/jenkins/agent" `
    $AgentImage `
    -url "http://${Controller}:8080" -secret $secret -name $Agent -workDir /home/jenkins/agent 2>$null | Out-Null

Start-Sleep -Seconds 15
docker ps --filter "name=$Agent" --format "{{.Names}}  {{.Status}}"
Write-Host "Infrastructure ready." -ForegroundColor Green
