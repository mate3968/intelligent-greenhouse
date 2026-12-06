param([string]$In, [string]$Out)
# Opens the deck in PowerPoint (fails if PowerPoint finds it corrupt) and saves a PDF.
$ErrorActionPreference = 'Stop'
$ppt = New-Object -ComObject PowerPoint.Application
try {
  $deck = $ppt.Presentations.Open($In, $true, $false, $false)
  "slides: $($deck.Slides.Count)"
  $deck.SaveAs($Out, 32)
  $deck.Close()
} finally { $ppt.Quit() }
