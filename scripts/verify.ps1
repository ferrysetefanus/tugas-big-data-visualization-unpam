param(
    [switch]$SkipEtl
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$composeFile = Join-Path $repoRoot "docker/docker-compose.yml"
$envFile = Join-Path $repoRoot "docker/.env"

function Assert-LastExitCode([string]$Label) {
    if ($LASTEXITCODE -ne 0) {
        throw "$Label gagal dengan exit code $LASTEXITCODE"
    }
}

Write-Host "==> 1/4 Cek container" -ForegroundColor Cyan
docker compose --env-file $envFile -f $composeFile ps
Assert-LastExitCode "docker compose ps"

if (-not $SkipEtl) {
    Write-Host "==> 2/4 Jalankan ETL (main workflow, bila ada)" -ForegroundColor Cyan
    $mainWorkflow = Join-Path $repoRoot "hop/workflows/main.hwf"
    if (Test-Path $mainWorkflow) {
        & (Join-Path $PSScriptRoot "hop-run.ps1") -File "workflows/main.hwf"
    }
    else {
        Write-Host "    dilewati: hop/workflows/main.hwf belum ada (ISSUE-013)" -ForegroundColor Yellow
    }
}

Write-Host "==> 3/4 Cek koneksi database & row count" -ForegroundColor Cyan
docker compose --env-file $envFile -f $composeFile exec -T postgres `
    psql -U dwh -d superstore_dwh -v ON_ERROR_STOP=1 -c `
    "SELECT 'stg.orders_raw' AS tabel, count(*) FROM stg.orders_raw
     UNION ALL SELECT 'dwh.fact_sales', count(*) FROM dwh.fact_sales;"
Assert-LastExitCode "row count check"

Write-Host "==> 4/4 Cek Superset health" -ForegroundColor Cyan
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8088/health" -TimeoutSec 10
    Write-Host "    Superset health: $health" -ForegroundColor Green
}
catch {
    Write-Warning "Superset belum merespons di http://localhost:8088/health"
}

Write-Host "==> Verifikasi dasar selesai" -ForegroundColor Green
