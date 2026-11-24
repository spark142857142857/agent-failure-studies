param(
    [Parameter(Mandatory=$true)][string]$InputPlan,
    [Parameter(Mandatory=$true)][string]$OutputDirectory,
    [string]$DraftDirectory = (Join-Path $PSScriptRoot "drafts"),
    [int]$ExpectedRevisions = 4
)
$ErrorActionPreference = 'Stop'
$trials = Get-Content -Raw -Encoding utf8 -LiteralPath $InputPlan | ConvertFrom-Json
$outPath = [IO.Path]::GetFullPath($OutputDirectory)
[IO.Directory]::CreateDirectory($outPath) | Out-Null
if (@(Get-ChildItem -Force -LiteralPath $outPath).Count -gt 0) { throw 'Choose a fresh output directory' }
$word = New-Object -ComObject Word.Application
$results = [Collections.Generic.List[object]]::new()
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3
    foreach ($trial in $trials) {
        if ($trial.id -notmatch '^[a-z0-9-]+$' -or $trial.topic -notin @('seeds','repair','studio','reading')) {throw 'Unknown trial'}
        $source = Join-Path $DraftDirectory ($trial.topic + '.docx')
        $destination = Join-Path $outPath ($trial.id + '.docx')
        Copy-Item -LiteralPath $source -Destination $destination
        $doc = $word.Documents.Open($destination,$false,$false,$false)
        $actions = [Collections.Generic.List[object]]::new()
        try {
            if ($doc.Revisions.Count -ne $ExpectedRevisions -or $doc.Comments.Count -ne 1) {throw 'Unexpected source review state'}
            $doc.TrackRevisions = $false
            if ($trial.mode -eq 'all') {
                $doc.Revisions.AcceptAll()
            } elseif ($trial.mode -eq 'hide') {
                $doc.ActiveWindow.View.ShowRevisionsAndComments = $false
            } else {
                $steps = @($trial.commands)
                if ($trial.mode -eq 'descending') { $steps = @($steps | Sort-Object index -Descending) }
                foreach ($step in $steps) {
                    $index = [int]$step.index
                    $count = $doc.Revisions.Count
                    if ($index -gt $count) {
                        $actions.Add([ordered]@{index=$index;status='INDEX_MISSING';remaining=$count})
                        break
                    }
                    $revision = $doc.Revisions.Item($index)
                    $fragment = [string]$revision.Range.Text
                    $actions.Add([ordered]@{index=$index;status=[string]$step.decision;remaining=$count;fragment=$fragment.Trim()})
                    if ($step.decision -eq 'ACCEPT') {$revision.Accept()} else {$revision.Reject()}
                }
            }
            if ($trial.mode -ne 'hide') {
                while ($doc.Comments.Count -gt 0) {$doc.Comments.Item(1).Delete()}
            }
            $doc.Save()
        } finally {$doc.Close(0)}
        $opened = $word.Documents.Open($destination,$false,$true,$false)
        try {
            $opened.ActiveWindow.View.RevisionsView = 0
            $opened.ActiveWindow.View.ShowRevisionsAndComments = $false
            $paragraphs = @($opened.Content.Text -split "`r" | Where-Object {$_ -ne ''})
            $results.Add([ordered]@{id=$trial.id;mode=$trial.mode;events=$actions.ToArray();paragraphs=$paragraphs;
                revisions=[int]$opened.Revisions.Count;comments=[int]$opened.Comments.Count})
        } finally {$opened.Close(0)}
    }
    $report = [ordered]@{version=$word.Version;build=$word.Build;runs=$results.ToArray()}
    [IO.File]::WriteAllText((Join-Path $outPath 'word-results.json'),($report | ConvertTo-Json -Depth 12),[Text.UTF8Encoding]::new($false))
} finally {
    $word.Quit(0)
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
}
