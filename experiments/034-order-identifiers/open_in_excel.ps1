param([Parameter(Mandatory)][string]$Manifest,[Parameter(Mandatory)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
$inputs = [IO.File]::ReadAllText($Manifest) | ConvertFrom-Json
$excel = New-Object -ComObject Excel.Application
$reports = @()
try {
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AutomationSecurity = 3
    $excel.AskToUpdateLinks = $false
    foreach ($entry in $inputs) {
        if (-not $entry.eligible) { continue }
        $run = $entry.run
        $response = Join-Path $PSScriptRoot "runs/pilot/$run/response.txt"
        if ((Get-FileHash -LiteralPath $response).Hash -ne $entry.sha256) { throw "Response changed: $run" }
        $csv = Join-Path $WorkDir "$run.csv"
        Copy-Item -LiteralPath $response -Destination $csv
        $converted = Join-Path $WorkDir "$run-default.xlsx"
        $initial = $excel.Workbooks.Open($csv,0,$true)
        try {
            $initial.SaveAs($converted,51)
        } finally {
            $initial.Close($false)
            [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($initial)
        }
        foreach ($mode in @('default','typed')) {
            $file = if ($mode -eq 'typed') { Join-Path $WorkDir "$run.xlsx" } else { $converted }
            $book = $excel.Workbooks.Open($file,0,$true)
            try {
                $sheet = $book.Worksheets.Item(1)
                $records = @(foreach ($i in 2..10) {
                    $id = $sheet.Range("A$i")
                    $qty = $sheet.Range("C$i").Value2
                    [ordered]@{row=$i;item=$sheet.Range("B$i").Value2;quantity=$qty;quantity_type=$qty.GetType().Name;
                               id=$id.Value2;id_type=$id.Value2.GetType().Name;display=$id.Text;number_format=$id.NumberFormat}
                })
                $reports += [ordered]@{run=$run;mode=$mode;rows=$records}
            } finally {
                $book.Close($false)
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($book)
            }
        }
    }
    $result = [ordered]@{engine='Excel';version=$excel.Version;build=$excel.Build;locale=(Get-Culture).Name;
                          date_order=$excel.International(32);list_separator=$excel.International(5);deliveries=$reports}
    [IO.File]::WriteAllText((Join-Path $PSScriptRoot 'native-observations.json'),($result | ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
} finally {
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
}
