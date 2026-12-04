param(
    [string]$EnvFile = ""
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$composeFile = Join-Path $repoRoot "docker/docker-compose.yml"
if ([string]::IsNullOrWhiteSpace($EnvFile)) {
    $EnvFile = Join-Path $repoRoot "docker/.env"
}
$ddlDir = Join-Path $repoRoot "sql/ddl"

if (-not (Test-Path -LiteralPath $EnvFile)) {
    throw "docker/.env belum ada. Copy docker/.env.example menjadi docker/.env lalu isi nilainya."
}
if (-not (Test-Path -LiteralPath $composeFile)) {
    throw "Compose file tidak ditemukan: $composeFile"
}
if (-not (Test-Path -LiteralPath $ddlDir)) {
    throw "Direktori DDL tidak ditemukan: $ddlDir"
}

# Read DWH credentials from docker/.env; never hardcode user or database.
$settings = @{}
Get-Content -LiteralPath $EnvFile | ForEach-Object {
    if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') {
        $name = $matches[1]
        $value = $matches[2].Trim()
        if ($value.Length -ge 2 -and (
                ($value.StartsWith('"') -and $value.EndsWith('"')) -or
                ($value.StartsWith("'") -and $value.EndsWith("'")))) {
            $value = $value.Substring(1, $value.Length - 2)
        }
        $settings[$name] = $value
    }
}

$dwhDb = $settings["DWH_DB"]
$dwhUser = $settings["DWH_USER"]
if ([string]::IsNullOrWhiteSpace($dwhDb) -or [string]::IsNullOrWhiteSpace($dwhUser)) {
    throw "DWH_DB dan DWH_USER wajib diisi di $EnvFile"
}

$files = @(Get-ChildItem -LiteralPath $ddlDir -Filter "*.sql" -File | Sort-Object Name)
if ($files.Count -eq 0) {
    throw "Tidak ada file .sql di $ddlDir"
}

Push-Location -LiteralPath $repoRoot
try {
    foreach ($file in $files) {
        Write-Host "==> apply $($file.Name)" -ForegroundColor Cyan
        $sql = Get-Content -LiteralPath $file.FullName -Raw
        $sql | docker compose --env-file $EnvFile -f $composeFile exec -T postgres `
            psql -U $dwhUser -d $dwhDb -v ON_ERROR_STOP=1 -q
        if ($LASTEXITCODE -ne 0) {
            throw "Gagal menerapkan $($file.Name) (exit code $LASTEXITCODE)"
        }
    }
}
finally {
    Pop-Location
}

Write-Host "==> DDL selesai: $($files.Count) file diterapkan" -ForegroundColor Green
