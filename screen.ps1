param([switch]$Test,[switch]$FromPipe)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
Add-Type -AssemblyName System.Drawing,System.Windows.Forms,System.Runtime.WindowsRuntime
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.SoftwareBitmap,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime]
$convert=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'} | Select-Object -First 1
function Wait-OcrResult($op,$type) {
    $task=$convert.MakeGenericMethod($type).Invoke($null,@($op))
    $task.GetAwaiter().GetResult()
}
if($FromPipe){
    $mem=[IO.MemoryStream]::new()
    [Console]::OpenStandardInput().CopyTo($mem)
}else{
if($Test){$bmp=[Drawing.Bitmap]::new(800,200)}else{
    $r=[Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp=[Drawing.Bitmap]::new($r.Width,$r.Height)
}
$g=[Drawing.Graphics]::FromImage($bmp)
if($Test){
    $g.Clear([Drawing.Color]::White)
    $g.DrawString('Mira local screen test 123',[Drawing.Font]::new('Arial',32),[Drawing.Brushes]::Black,10,10)
}else{$g.CopyFromScreen($r.Location,[Drawing.Point]::Empty,$r.Size)}
$g.Dispose()
$mem=[IO.MemoryStream]::new()
$bmp.Save($mem,[Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
}
$mem.Position=0
$stream=[System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($mem)
$decoder=Wait-OcrResult ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap=Wait-OcrResult ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$result=Wait-OcrResult ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
$result.Lines | ForEach-Object {$_.Text}
$bitmap.Dispose()
$stream.Dispose()
$mem.Dispose()
