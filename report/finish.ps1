# Opens the report in Word, updates the table of contents, the lists of tables and
# figures and all page numbers, saves it, and exports a PDF preview to preview\.
# Close the report in Word before running this.
param(
  [string]$Report = (Join-Path $PSScriptRoot '..\documents\Final_Report.docx'),
  [string]$Pdf = (Join-Path $PSScriptRoot 'preview\FINAL_PROJECT_6631501167.pdf')
)
$ErrorActionPreference = 'Stop'
$Report = (Resolve-Path $Report).Path
New-Item -ItemType Directory -Force (Split-Path $Pdf) | Out-Null

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Report)
  # Twice: the first pass can change the page count, which changes the numbers.
  foreach ($pass in 1, 2) {
    $doc.Repaginate()
    [void]$doc.Fields.Update()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
  }
  $doc.Save()
  $doc.ExportAsFixedFormat($Pdf, 17)
  Write-Output "pages: $($doc.ComputeStatistics(2)); preview: $Pdf"
  $doc.Close(0)
} finally {
  $word.Quit()
  [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
