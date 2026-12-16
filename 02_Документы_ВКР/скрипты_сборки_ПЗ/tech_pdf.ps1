param([string]$Src, [string]$DstPdf)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
  $doc = $word.Documents.Open($Src, $false, $false)
  foreach ($t in $doc.TablesOfContents) { $t.Update() }
  $doc.Fields.Update() | Out-Null
  $doc.Save()
  $doc.ExportAsFixedFormat($DstPdf, 17)
  $doc.Close($false)
  Write-Output "PDF_OK $DstPdf"
} finally {
  $word.Quit()
}
