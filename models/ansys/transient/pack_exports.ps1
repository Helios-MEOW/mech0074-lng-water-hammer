param([string]$RunDirectory = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$run = (Resolve-Path -LiteralPath $RunDirectory).Path
$parent = Split-Path $run -Parent
$stem = (Split-Path $run -Leaf) + '_exports'
$destination = Join-Path $parent ($stem + '.zip')
if (Test-Path -LiteralPath $destination) {
    $destination = Join-Path $parent ($stem + '_' + [guid]::NewGuid().ToString('N') + '.zip')
}
$files = @(Get-ChildItem -LiteralPath $run -File | Where-Object {
    $_.Extension -in '.csv', '.out', '.err', '.json', '.mac', '.txt', '.log', '.ps1'
})
if (-not $files) { throw 'No text exports found.' }
# Require closed files before creating an archive. Never skip a locked error log.
foreach ($file in $files) {
    $stream = $null
    try {
        $stream = [System.IO.File]::Open($file.FullName, [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read, [System.IO.FileShare]::None)
    } catch {
        throw "Cannot exclusively read $($file.Name). Wait for the batch to stop, exit MAPDL normally, then retry. No new ZIP was created. Detail: $($_.Exception.Message)"
    } finally {
        if ($null -ne $stream) { $stream.Dispose() }
    }
}
$temporary = Join-Path $parent ($stem + '_' + [guid]::NewGuid().ToString('N') + '.partial.zip')
try {
    Compress-Archive -LiteralPath $files.FullName -DestinationPath $temporary -ErrorAction Stop
    Move-Item -LiteralPath $temporary -Destination $destination -ErrorAction Stop
} catch {
    if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary -ErrorAction SilentlyContinue }
    throw "Packaging failed; no completed archive was published. Close MAPDL and retry. Existing files are preserved. Detail: $($_.Exception.Message)"
}
Write-Output "Prepared $destination"
Write-Output 'Keep the entire original run folder, including native result files, for later animations.'
