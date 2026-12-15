param(
    [ValidateSet('core', 'ocr', 'yolo')]
    [string]$Environment = 'core'
)

$projectRoot = Split-Path -Parent $PSScriptRoot
$environmentPath = switch ($Environment) {
    'core' { Join-Path $projectRoot '.venv' }
    'ocr' { Join-Path $projectRoot 'venv\ocr' }
    'yolo' { Join-Path $projectRoot 'venv\yolo' }
}
$activation = Join-Path $environmentPath 'Scripts\Activate.ps1'
if (-not (Test-Path -LiteralPath $activation)) {
    throw "Environment has not been installed: $environmentPath"
}
. $activation
if ($Environment -eq 'yolo') {
    $env:YOLO_CONFIG_DIR = Join-Path $projectRoot 'venv\setup-logs\ultralytics'
}

$pandocDirectory = Join-Path $projectRoot '.venv\Lib\site-packages\pypandoc\files'
if (Test-Path -LiteralPath (Join-Path $pandocDirectory 'pandoc.exe')) {
    $env:PANDOC_PATH = Join-Path $pandocDirectory 'pandoc.exe'
    $env:PATH = $pandocDirectory + [IO.Path]::PathSeparator + $env:PATH
}
$localApps = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'AppData\Local\Programs'
$arduinoDirectory = Join-Path $localApps 'Arduino IDE\resources\app\lib\backend\resources'
if (Test-Path -LiteralPath (Join-Path $arduinoDirectory 'arduino-cli.exe')) {
    $env:PATH = $arduinoDirectory + [IO.Path]::PathSeparator + $env:PATH
}
Set-Location -LiteralPath $projectRoot
Write-Host "autoDrommate / $Environment / $environmentPath"
