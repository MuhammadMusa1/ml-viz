# Озвучка фраз офлайн голосом Windows (OneCore): tts.ps1 lines.json outdir voiceName rate
param($Json, $Out, $Voice = 'Pavel', $Rate = 1.0)
[Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime] | Out-Null
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, $type) { $t = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(); $t.Result }
$s = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$s.Voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like "*$Voice*" } | Select-Object -First 1
$s.Options.SpeakingRate = [double]$Rate
$lines = Get-Content $Json -Encoding UTF8 -Raw | ConvertFrom-Json
foreach ($l in $lines) {
  $st = Await ($s.SynthesizeTextToStreamAsync($l.text)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
  $r = New-Object Windows.Storage.Streams.DataReader($st.GetInputStreamAt(0))
  $n = [uint32]$st.Size; Await ($r.LoadAsync($n)) ([uint32]) | Out-Null
  $b = New-Object byte[] $n; $r.ReadBytes($b)
  [IO.File]::WriteAllBytes((Join-Path $Out ($l.id + '.wav')), $b)
}
"ok " + $s.Voice.DisplayName
