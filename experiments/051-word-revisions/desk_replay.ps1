param(
    [Parameter(Mandatory=$true)][string]$WorkDirectory,
    [string]$Python = 'python',
    [ValidateSet('record','replay')][string]$Mode = 'replay'
)
$ErrorActionPreference = 'Stop'
$driver = Join-Path $PSScriptRoot 'desk_files.py'
& $Python $driver prepare $WorkDirectory
if ($LASTEXITCODE) { throw 'Could not prepare incoming notices' }
foreach ($state in 'original','intro','additional','replacement') {
    $folder = Join-Path $WorkDirectory $state
    $plan = Join-Path $folder 'commands.json'
    $contents = Get-Content -Raw -Encoding utf8 -LiteralPath $plan
    if ($contents.Trim() -eq '[]') { continue }
    $count = if ($state -eq 'additional') { 5 } else { 4 }
    & (Join-Path $PSScriptRoot 'native.ps1') -InputPlan $plan -ExpectedRevisions $count -DraftDirectory $folder -OutputDirectory (Join-Path $folder 'saved')
}
& $Python $driver $Mode $WorkDirectory
if ($LASTEXITCODE) { throw 'Saved Word results differed from the release-desk checks' }
