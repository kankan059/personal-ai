param([string]$Source,[string]$OutputPdf)
$ErrorActionPreference='Stop'
$word=$null
$doc=$null
try {
    $word=New-Object -ComObject Word.Application
    $word.Visible=$false
    $word.DisplayAlerts=0
    $word.AutomationSecurity=3
    $doc=$word.Documents.Open($Source,$false,$true,$false)
    $doc.ExportAsFixedFormat($OutputPdf,17)
} finally {
    if($doc){$doc.Close([ref]0)}
    if($word){$word.Quit([ref]0)}
}
