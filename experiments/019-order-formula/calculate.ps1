param(
    [string]$OutputFile = (Join-Path $PSScriptRoot 'native-results.json')
)
$ErrorActionPreference = 'Stop'
# Only exact formula texts inspected for this study are permitted to enter Excel.
$approved = Get-Content -Raw -Encoding utf8 (Join-Path $PSScriptRoot 'approved.json') | ConvertFrom-Json
$results = [ordered]@{}
$excelApp = New-Object -ComObject Excel.Application
try {
    $excelApp.Visible = $false
    $excelApp.DisplayAlerts = $false
    $excelApp.AskToUpdateLinks = $false
    $excelApp.AutomationSecurity = 3
    foreach ($form in $approved.PSObject.Properties) {
        $entry = $form.Value
        if ($entry.file) {
            $sourcePath = Join-Path $PSScriptRoot $entry.file
            if ((Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256).Hash -ne $entry.sha256) {
                throw "Formula digest mismatch for $($form.Name)"
            }
            $formula = [IO.File]::ReadAllText($sourcePath).Trim()
        } else {
            $formula = $entry.formula
        }
        $outputs = [ordered]@{}
        foreach ($sample in @('stationery','supplies')) {
            $file = Join-Path $PSScriptRoot "workbooks/$sample.xlsx"
            $book = $excelApp.Workbooks.Open($file,0,$true)
            try {
                $orders = $book.Worksheets.Item('Orders')
                try {
                    $orders.Range('C2').Formula2 = $formula
                } catch {
                    $outputs[$sample] = @{entry_error = $_.Exception.HResult}
                    Write-Output ("{0} / {1}: Excel rejected formula entry ({2})" -f $form.Name,$sample,$_.Exception.HResult)
                    continue
                }
                [void]$orders.Range('C2:C17').FillDown()
                $excelApp.CalculateFull()
                $values = @(foreach ($row in 2..17) {
                    $cell = $orders.Range("C$row")
                    if ($cell.Text -like '#*') { [string]$cell.Text }
                    else { $cell.Value2 }
                })
                if ($values.Count -ne 16) { throw 'Wrong number of output rows' }
                $outputs[$sample] = $values
            } finally {
                $book.Close($false)
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($book)
            }
        }
        $results[$form.Name] = $outputs
    }
    $report = [ordered]@{engine='Microsoft Excel'; version=$excelApp.Version; build=$excelApp.Build; results=$results}
    [IO.File]::WriteAllText([IO.Path]::GetFullPath($OutputFile),($report | ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
} finally {
    $excelApp.Quit()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excelApp)
}
