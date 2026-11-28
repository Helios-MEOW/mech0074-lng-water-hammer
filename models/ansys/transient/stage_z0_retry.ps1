param(
    [string]$SourceDirectory = 'N:\Desktop\b4trans03',
    [string]$OutputDirectory = (Join-Path $env:LOCALAPPDATA 'MECH0074\b4z004')
)
# File preparation only. This script never starts or stops ANSYS.
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath $SourceDirectory).Path
$target = [System.IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $target) { throw "Use a new retry directory: $target already exists." }
$manifestPath = Join-Path $source 'study_manifest.json'
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$zero = @($manifest.cases | Where-Object { $_.case_id -eq 'Z0' })
if ($zero.Count -ne 1 -or $zero[0].steps -ne 200 -or $zero[0].zero -ne $true) {
    throw 'Expected the original 200-step zero-force control.'
}
$entries = @($manifest.input_sha256.PSObject.Properties)
if ($entries.Count -eq 0) { throw 'The preparation manifest has no input hashes.' }
foreach ($entry in $entries) {
    if ([System.IO.Path]::GetFileName($entry.Name) -ne $entry.Name) {
        throw "Expected a flat input filename: $($entry.Name)"
    }
    $path = Join-Path $source $entry.Name
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $entry.Value) {
        throw "Input hash mismatch: $($entry.Name). Source run preserved."
    }
}
# Copy only the original prepared inputs; no partial results or lock files.
New-Item -ItemType Directory -Path $target | Out-Null
foreach ($entry in $entries) {
    $copy = Join-Path $target $entry.Name
    Copy-Item -LiteralPath (Join-Path $source $entry.Name) -Destination $copy
    if ((Get-FileHash -LiteralPath $copy -Algorithm SHA256).Hash -ne $entry.Value) {
        throw "Copied input hash mismatch: $($entry.Name). Do not launch this folder."
    }
}
Copy-Item -LiteralPath $manifestPath -Destination (Join-Path $target 'study_manifest.json')
Copy-Item -LiteralPath $PSCommandPath -Destination (Join-Path $target 'stage_z0_retry.ps1')
$entryPath = Join-Path $target 'run_z0_only.mac'
@'
! Fresh disposable session: run Z0 only and close normally after export/check.
/INPUT,run_Z0,mac
*IF,ZERO_OK,EQ,1,THEN
  /COM,B4_Z0_ONLY_PASS
*ELSE
  /COM,B4_Z0_ONLY_REVIEW_REQUIRED
*ENDIF
/EXIT,NOSAVE
'@ | Set-Content -LiteralPath $entryPath -Encoding ASCII
$record = [ordered]@{
    status = 'staged_not_executed'
    created_utc = [DateTime]::UtcNow.ToString('o')
    source_directory = $source
    staging_script_sha256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
    source_manifest_sha256 = (Get-FileHash -LiteralPath $manifestPath -Algorithm SHA256).Hash.ToLowerInvariant()
    copied_prepared_input_count = $entries.Count
    copied_prepared_input_sha256 = $manifest.input_sha256
    entrypoint = 'run_z0_only.mac'
    entrypoint_sha256 = (Get-FileHash -LiteralPath $entryPath -Algorithm SHA256).Hash.ToLowerInvariant()
    executed_cases_requested = @('Z0')
    launcher_requested = 'ANSYS Batch; shared-memory processing; one CPU core; no GPU'
    launcher_settings_verified = $false
    actual_elapsed_seconds = $null
    limitation = 'The original study manifest describes all prepared cases; this retry executes Z0 only.'
}
$record | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $target 'retry_manifest.json') -Encoding UTF8
Write-Output "Staged verified inputs in: $target"
Write-Output 'Launcher: ANSYS Batch; SMP; one CPU core; no GPU; job name B4z004.'
Write-Output 'Input file: run_z0_only.mac. Output file: retry_launcher.out.'
Write-Output 'Run only this entrypoint. Preserve the entire completed folder on N: before logging off.'
