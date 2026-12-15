param(
    [Parameter(Mandatory = $true)]
    [string]$ProjectPath,
    [Parameter(Mandatory = $true)]
    [string]$OutputDirectory
)

# Run on the computer holding the missing files. This script only reads that
# checkout; it never runs Python jobs, edits CAD, changes Bridge state or pushes Git.
$ErrorActionPreference = 'Stop'
$sourceRoot = (Resolve-Path -LiteralPath $ProjectPath).Path.TrimEnd('\')
$outputRoot = [IO.Path]::GetFullPath($OutputDirectory).TrimEnd('\')
if ($outputRoot -eq $sourceRoot -or $outputRoot.StartsWith($sourceRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Choose an output directory outside the source checkout.'
}
if (Test-Path -LiteralPath $outputRoot) {
    throw 'Output directory already exists; refusing to overwrite.'
}
$bridgeRoot = Join-Path $sourceRoot 'cad\bridge'
if (-not (Test-Path -LiteralPath (Join-Path $bridgeRoot 'jobs'))) {
    throw 'The selected path is not the autoDrommate checkout.'
}
$files = @()
foreach ($folderName in @('jobs', 'results', 'jobs_hold')) {
    $folder = Join-Path $bridgeRoot $folderName
    if (-not (Test-Path -LiteralPath $folder)) { continue }
    foreach ($entry in @(Get-ChildItem -Force -LiteralPath $folder | Where-Object { $_.Name -match '^(236|237)(_|\.|$)' })) {
        if ($entry.PSIsContainer) {
            $files += @(Get-ChildItem -Force -Recurse -File -LiteralPath $entry.FullName)
        } else {
            $files += $entry
        }
    }
}
$files = @($files | Sort-Object FullName -Unique)
if ($files.Count -eq 0) {
    throw 'No job 236/237 files found. Nothing was written or executed.'
}
foreach ($file in $files) {
    if (-not $file.FullName.StartsWith($bridgeRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw 'A selected file escaped the Bridge directory.'
    }
    if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Copying reparse-point files is not supported.'
    }
}
New-Item -ItemType Directory -Path $outputRoot | Out-Null
$manifestFiles = @()
foreach ($file in $files) {
    $relative = $file.FullName.Substring($sourceRoot.Length + 1)
    $target = Join-Path $outputRoot $relative
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
    Copy-Item -LiteralPath $file.FullName -Destination $target
    $sourceHash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
    $copyHash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
    if ($sourceHash -ne $copyHash) { throw ('Copy hash mismatch: ' + $relative) }
    $manifestFiles += [PSCustomObject]@{Path = $relative; Bytes = $file.Length; SHA256 = $sourceHash}
}
$recoveredState = @{}
$statePath = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.claudebridge_done.json'
if (Test-Path -LiteralPath $statePath) {
    $state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
    foreach ($property in $state.PSObject.Properties) {
        if ($property.Name -match '^(236|237)(_|\.|$)') { $recoveredState[$property.Name] = $property.Value }
    }
}
[PSCustomObject]@{
    CollectedAt = [DateTimeOffset]::Now.ToString('o')
    SourceCheckout = $sourceRoot
    SourceHEAD = (git -C $sourceRoot rev-parse HEAD 2>$null)
    Files = $manifestFiles
    BridgeState236237 = $recoveredState
    Note = 'Copied evidence only. Do not place recovered jobs into the live queue or overwrite the destination Bridge state.'
} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $outputRoot 'RECOVERY_MANIFEST.json') -Encoding utf8
$zipPath = $outputRoot + '.zip'
if (Test-Path -LiteralPath $zipPath) { throw 'ZIP target already exists; refusing to overwrite.' }
Compress-Archive -LiteralPath @(Get-ChildItem -Force -LiteralPath $outputRoot | Select-Object -ExpandProperty FullName) -DestinationPath $zipPath
[PSCustomObject]@{FilesVerified = $manifestFiles.Count; Directory = $outputRoot; Zip = $zipPath} | ConvertTo-Json
