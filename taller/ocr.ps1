# Lee el texto de imágenes con el lector que trae Windows: gratis, sin internet y sin Claude. Uso: ocr.ps1 a.png b.png   Devuelve por renglón: archivo, palabras y su lugar en píxeles.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$como = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, $tipo) { $t = $como.MakeGenericMethod($tipo).Invoke($null, @($op)); $t.Wait(); $t.Result }
$motor = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$sale = @()
foreach ($r in $args) {
  $f = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($r)) ([Windows.Storage.StorageFile])
  $s = Wait-Op ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $d = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $b = Wait-Op ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $o = Wait-Op ($motor.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
  $l = @($o.Lines | ForEach-Object { , @($_.Words | ForEach-Object { , @($_.Text, [int]$_.BoundingRect.X, [int]$_.BoundingRect.Y, [int]$_.BoundingRect.Width, [int]$_.BoundingRect.Height) }) })
  $sale += @{ archivo = $r; renglones = $l }
  $s.Dispose()
}
ConvertTo-Json -InputObject $sale -Depth 6 -Compress
