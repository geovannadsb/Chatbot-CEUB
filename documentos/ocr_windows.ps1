# OCR com o motor nativo do Windows (pt-BR). Uso: ocr_windows.ps1 <pasta-de-PNG> <pasta-de-saida>
# Lê cada PNG da pasta e grava um .txt com o mesmo nome.
param([string]$Entrada, [string]$Saida)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait($op, $tipo) { $t = $asTask.MakeGenericMethod($tipo).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }
$motor = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('pt-BR'))
New-Item -ItemType Directory -Force $Saida | Out-Null
foreach ($png in Get-ChildItem $Entrada -Filter *.png) {
  $arq = Wait ([Windows.Storage.StorageFile]::GetFileFromPathAsync($png.FullName)) ([Windows.Storage.StorageFile])
  $fluxo = Wait ($arq.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $dec = Wait ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($fluxo)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $bmp = Wait ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $res = Wait ($motor.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
  $linhas = $res.Lines | ForEach-Object { $_.Text }
  [IO.File]::WriteAllText((Join-Path $Saida ($png.BaseName + '.txt')), ($linhas -join "`n"), [Text.UTF8Encoding]::new($false))
  Write-Output "$($png.Name): $($res.Text.Length) letras"
}
