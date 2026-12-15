# Обновление полей (содержание, номера страниц) и экспорт в PDF через Word COM.
# Использование: powershell -File word_finalize.ps1 <каталог с docx> [-Pdf]
param([string]$Dir, [switch]$Pdf, [string]$Only = "")
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$log = @()
try {
    foreach ($f in Get-ChildItem -LiteralPath $Dir -Filter *.docx | Sort-Object Name) {
        if ($Only -ne "" -and $f.Name -notlike $Only) { continue }
        $doc = $word.Documents.Open($f.FullName, $false, $false)
        try {
            if ($doc.TablesOfContents.Count -gt 0) {
                foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
                # стиль записей содержания: Times New Roman 14, одинарный интервал, без отбивки
                foreach ($sid in @(-20, -21, -22)) {
                    $st = $doc.Styles.Item($sid)
                    $st.Font.Name = "Times New Roman"
                    $st.Font.Size = 14
                    $st.Font.Color = 0
                    $st.Font.Bold = $false
                    $st.Font.Italic = $false
                    $st.ParagraphFormat.LineSpacingRule = 0
                    $st.ParagraphFormat.SpaceBefore = 0
                    $st.ParagraphFormat.SpaceAfter = 0
                }
                foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
            }
            $doc.Fields.Update() | Out-Null
            $doc.Repaginate()
            $pages = $doc.ComputeStatistics(2)
            $doc.Save()
            $pdfPath = [System.IO.Path]::ChangeExtension($f.FullName, ".pdf")
            if ($Pdf) { $doc.SaveAs([ref]$pdfPath, [ref]17) }
            $log += ("{0}: страниц {1}, таблиц {2}, рисунков {3}" -f $f.Name, $pages, $doc.Tables.Count, $doc.InlineShapes.Count)
        } finally {
            $doc.Close($false)
        }
    }
} finally {
    $word.Quit()
}
$log | Out-File -LiteralPath (Join-Path $Dir "word_finalize.log") -Encoding utf8
