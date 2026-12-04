param(
    [Parameter(Mandatory = $true)]
    [string]$File,

    [string]$RunConfig = "local"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$composeFile = Join-Path $repoRoot "docker/docker-compose.yml"
$envFile = Join-Path $repoRoot "docker/.env"

if (-not (Test-Path $envFile)) {
    throw "docker/.env belum ada. Copy docker/.env.example menjadi docker/.env lalu isi nilainya."
}

Write-Host "==> hop-run: $File (run config: $RunConfig)" -ForegroundColor Cyan

Push-Location $repoRoot
try {
    docker compose --env-file $envFile -f $composeFile --profile etl run --rm `
        -e "HOP_FILE_PATH=/files/$File" `
        -e "HOP_RUN_CONFIG=$RunConfig" `
        -e "HOP_IMPORT_ENVIRONMENT_VARIABLES=Y" `
        hop
    if ($LASTEXITCODE -ne 0) {
        throw "hop-run gagal dengan exit code $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}

Write-Host "==> hop-run selesai" -ForegroundColor Green
