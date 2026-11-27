param([string]$RunDirectory = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$run = (Resolve-Path -LiteralPath $RunDirectory).Path
$destination = Join-Path (Split-Path $run -Parent) ((Split-Path $run -Leaf) + '_exports.zip')
if (Test-Path -LiteralPath $destination) { throw "Archive already exists: $destination. Preserve it and choose a new run folder." }
$files = Get-ChildItem -LiteralPath $run -File | Where-Object {
    $_.Extension -in '.csv', '.out', '.err', '.json', '.mac', '.txt', '.log', '.ps1'
}
if (-not $files) { throw 'No text exports found.' }
Compress-Archive -LiteralPath $files.FullName -DestinationPath $destination
Write-Output "Prepared $destination"
Write-Output 'Keep the entire original run folder, including native result files, for later animations.'
