[CmdletBinding()]
param(
    [string]$EnvFile = ".env.demo"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

if (-not (Test-Path -LiteralPath $EnvFile)) {
    throw "Demo environment file '$EnvFile' was not found. Copy .env.demo.example to .env.demo first."
}
foreach ($line in Get-Content -LiteralPath $EnvFile) {
    if ($line -match '^\s*(#|$)') { continue }
    $parts = $line -split '=', 2
    if ($parts.Count -ne 2) { throw "Invalid environment entry in '$EnvFile'." }
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1], 'Process')
}
if ($env:DEMO_SERVE_FRONTEND -ne "true") { throw "DEMO_SERVE_FRONTEND must be true in $EnvFile." }
if (-not (Test-Path -LiteralPath ".\.venv\Scripts\python.exe")) { throw "Create the Python .venv first." }

& .\.venv\Scripts\python.exe -m app.demo_seed
exit $LASTEXITCODE
