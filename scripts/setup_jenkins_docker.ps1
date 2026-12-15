<#
    DevOps Assignment 03 - Docker and Jenkins infrastructure.
    Creates an isolated network, volumes, controller and Linux build agent
    for registration number FA23-BAI-023. Reuses the local Jenkins image.

    Usage:  powershell -ExecutionPolicy Bypass -File scripts\setup_jenkins_docker.ps1
#>

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Prefix      = "fa23bai023"
$Network     = "$Prefix-jenkins-net"
$HomeVolume  = "$Prefix-jenkins-home"
$WsVolume    = "$Prefix-agent-workspace"
$Controller  = "$Prefix-jenkins"
$Agent       = "$Prefix-agent"
$Image       = "$Prefix-jenkins:latest"
$AgentImage  = "$Prefix-jenkins-agent:latest"

Write-Host "==> Network and volumes" -ForegroundColor Cyan
docker network inspect $Network *> $null
if ($LASTEXITCODE -ne 0) { docker network create $Network | Out-Null }
foreach ($vol in @($HomeVolume, $WsVolume)) {
    docker volume inspect $vol *> $null
    if ($LASTEXITCODE -ne 0) { docker volume create $vol | Out-Null }
}

Write-Host "==> Controller container" -ForegroundColor Cyan
docker ps -a --format "{{.Names}}" | Select-String -Pattern "^$Controller$" -Quiet
if ($LASTEXITCODE -eq 0 -and (docker ps -a --format "{{.Names}}" | Select-String -Pattern "^$Controller$")) {
    docker start $Controller | Out-Null
} else {
    docker run -d --name $Controller `
        --network $Network --network-alias $Controller `
        -p 8080:8080 -p 50000:50000 `
        --cpus 2 --memory 2g `
        -v "${HomeVolume}:/var/jenkins_home" `
        -v "${ProjectRoot}\jenkins\init.groovy.d:/var/jenkins_home/init.groovy.d:ro" `
        $Image | Out-Null
}

Write-Host "==> Waiting for Jenkins to answer" -ForegroundColor Cyan
$ready = $false
for ($i = 0; $i -lt 90; $i++) {
    try {
        $r = Invoke-WebRequest "http://localhost:8080/login" -UseBasicParsing -TimeoutSec 3
        if ($r.StatusCode -eq 200) { $ready = $true; break }
    } catch { Start-Sleep -Seconds 2 }
}
if (-not $ready) { throw "Jenkins did not start in time. Check: docker logs $Controller" }
Write-Host "Jenkins is up on http://localhost:8080" -ForegroundColor Green

Write-Host "==> Build agent container" -ForegroundColor Cyan
$secret = (docker exec $Controller cat /var/jenkins_home/agent-secret.txt).Trim()
if (-not $secret) { throw "Agent secret not found. The bootstrap script may have failed." }

if (docker ps -a --format "{{.Names}}" | Select-String -Pattern "^$Agent$") {
    docker rm -f $Agent | Out-Null
}
docker run -d --name $Agent `
    --network $Network `
    --cpus 1 --memory 1g `
    -v "${WsVolume}:/home/jenkins/agent" `
    $AgentImage `
    -url "http://${Controller}:8080" -secret $secret -name $Agent -workDir /home/jenkins/agent | Out-Null

Start-Sleep -Seconds 12
docker ps --filter "name=$Agent" --format "{{.Names}}  {{.Status}}"
Write-Host "Infrastructure ready." -ForegroundColor Green
