[CmdletBinding()]
param(
    [string]$EnvFile = ".env.demo"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

function Import-DemoEnvironment([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Demo environment file '$Path' was not found. Copy .env.demo.example to .env.demo first."
    }
    foreach ($line in Get-Content -LiteralPath $Path) {
        if ($line -match '^\s*(#|$)') { continue }
        $parts = $line -split '=', 2
        if ($parts.Count -ne 2) { throw "Invalid environment entry in '$Path'." }
        [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1], 'Process')
    }
}

Import-DemoEnvironment $EnvFile
if ($env:DEMO_SERVE_FRONTEND -ne "true") { throw "DEMO_SERVE_FRONTEND must be true in $EnvFile." }
if (-not (Test-Path -LiteralPath ".\.venv\Scripts\python.exe")) { throw "Create the Python .venv first." }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw "npm is required to build the frontend." }

# Vite only embeds VITE_* values that are present in the build process. Keep
# .env.demo as the source of truth and fail before producing a MINI App build
# that cannot initialize LIFF.
$demoLiffId = [Environment]::GetEnvironmentVariable("VITE_LIFF_ID", "Process")
if ([string]::IsNullOrWhiteSpace($demoLiffId)) {
    throw "VITE_LIFF_ID must be configured in $EnvFile before building the demo frontend."
}
$env:VITE_LIFF_ID = $demoLiffId
Write-Host "VITE_LIFF_ID is configured for the frontend build."

Push-Location frontend
try {
    if (-not (Test-Path -LiteralPath "node_modules")) { npm install }
    $env:VITE_API_BASE_URL = "/api"
    npm run build
    if ($LASTEXITCODE -ne 0) { throw "Frontend build failed." }
} finally {
    Pop-Location
}

& .\.venv\Scripts\python.exe -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw "Alembic migration failed." }
& .\.venv\Scripts\python.exe -m alembic current
if ($LASTEXITCODE -ne 0) { throw "Could not verify the Alembic revision." }
& .\.venv\Scripts\python.exe -c "from app.db import get_engine; from sqlalchemy import text; engine = get_engine(); connection = engine.connect(); connection.execute(text('SELECT 1')); connection.close(); print('Database reachable.')"
if ($LASTEXITCODE -ne 0) { throw "Database preflight failed." }

Write-Host "Demo preparation succeeded. Run scripts/start-demo.ps1 to start FastAPI."
