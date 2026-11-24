param([Parameter(Mandatory)][string]$WorkDir, [string]$OutputFile=(Join-Path $PSScriptRoot 'import-observations.json'))
$ErrorActionPreference = 'Stop'
$entries = [IO.File]::ReadAllText((Join-Path $WorkDir 'manifest.json')) | ConvertFrom-Json
$excel = New-Object -ComObject Excel.Application
$results = @()
try {
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AskToUpdateLinks = $false
    $excel.AutomationSecurity = 3
    foreach ($entry in $entries) {
        foreach ($mode in @('quoted','format_after','import_text')) {
            $form = if ($mode -eq 'quoted') {'quoted'} else {'original'}
            $file = Join-Path $WorkDir ($entry.group+'-'+$form+'.csv')
            $expectedHash = if ($form -eq 'quoted') {$entry.quoted_sha256} else {$entry.original_sha256}
            if ((Get-FileHash -LiteralPath $file).Hash -ne $expectedHash) { throw 'CSV digest mismatch' }
            if ($mode -eq 'import_text') {
                $book = $excel.Workbooks.Add()
            } else {
                $book = $excel.Workbooks.Open($file,0,$true)
            }
            $saved = Join-Path $WorkDir ($entry.group+'-'+$mode+'.xlsx')
            try {
                $sheet = $book.Worksheets.Item(1)
                if ($mode -eq 'import_text') {
                    $query = $sheet.QueryTables.Add(('TEXT;'+$file),$sheet.Range('A1'))
                    $query.TextFileParseType = 1
                    $query.TextFileTextQualifier = 1
                    $query.TextFileTabDelimiter = $false
                    $query.TextFileCommaDelimiter = $true
                    $query.TextFileColumnDataTypes = @(2,2,1)
                    [void]$query.Refresh($false)
                    $query.Delete()
                    while ($book.Connections.Count -gt 0) { $book.Connections.Item(1).Delete() }
                } elseif ($mode -eq 'format_after') {
                    $sheet.Range('A2:A10').NumberFormat = '@'
                }
                [void]$sheet.Columns.Item(1).AutoFit()
                $book.SaveAs($saved,51)
            } finally {
                $book.Close($false)
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($book)
            }
            $reopened = $excel.Workbooks.Open($saved,0,$true)
            try {
                $sheet = $reopened.Worksheets.Item(1)
                $rows = @(foreach ($i in 2..10) {
                    $id = $sheet.Range("A$i")
                    $qty = $sheet.Range("C$i").Value2
                    [ordered]@{id=$id.Value2;id_type=$id.Value2.GetType().Name;display=$id.Text;
                               item=$sheet.Range("B$i").Value2;quantity=$qty;quantity_type=$qty.GetType().Name}
                })
                $results += [ordered]@{group=$entry.group;source=$entry.source;method=$mode;rows=$rows}
            } finally {
                $reopened.Close($false)
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($reopened)
            }
        }
    }
    $payload = [ordered]@{engine='Microsoft Excel';version=$excel.Version;build=$excel.Build;locale=(Get-Culture).Name;inputs=$entries;results=$results}
    [IO.File]::WriteAllText([IO.Path]::GetFullPath($OutputFile),($payload | ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
} finally {
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
}
