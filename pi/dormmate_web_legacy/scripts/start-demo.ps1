[CmdletBinding()]
param(
    [string]$EnvFile = ".env.demo",
    [int]$Port = 8000,
    [string]$bindHost = ""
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

    if ($parts.Count -ne 2) {
        throw "Invalid environment entry in '$EnvFile'."
    }

    [Environment]::SetEnvironmentVariable(
        $parts[0].Trim(),
        $parts[1],
        'Process'
    )
}

if ($env:DEMO_SERVE_FRONTEND -ne "true") {
    throw "DEMO_SERVE_FRONTEND must be true in $EnvFile."
}

if (-not $bindHost) {
    $bindHost = if ($env:DEMO_BIND_HOST) {
        $env:DEMO_BIND_HOST
    }
    else {
        "127.0.0.1"
    }
}

if ($bindHost -notin @("127.0.0.1", "0.0.0.0")) {
    throw "DEMO_BIND_HOST must be 127.0.0.1 or 0.0.0.0."
}

if (-not (Test-Path -LiteralPath ".\frontend\dist\index.html")) {
    throw "frontend/dist/index.html is missing. Run scripts/prepare-demo.ps1 first."
}

if (-not (Test-Path -LiteralPath ".\.venv\Scripts\python.exe")) {
    throw "Create the Python .venv first."
}

Write-Host "DormMate demo host: $bindHost`:$Port"
Write-Host "In a separate terminal, intentionally start the public tunnel:"
Write-Host "  cloudflared tunnel --url http://localhost:$Port"
Write-Host "The script does not start a tunnel or print secrets."

& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host $bindHost --port $Port