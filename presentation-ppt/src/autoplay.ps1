# Включает автозапуск роликов: видео играет само, как только открывается его слайд.
# pptxgenjs так не умеет, поэтому после сборки это делает сам PowerPoint (нужен установленный Office).
#   powershell -ExecutionPolicy Bypass -File autoplay.ps1            — основной файл занятия 1
#   powershell -ExecutionPolicy Bypass -File autoplay.ps1 путь.pptx  — другой файл
param([string]$File = (Join-Path $PSScriptRoot '..\Занятие 1 — компьютер и машинное обучение.pptx'))
$File = (Resolve-Path $File).Path
$tmp = Join-Path $env:TEMP ('autoplay-' + [guid]::NewGuid() + '.pptx')
$pp = New-Object -ComObject PowerPoint.Application
$p = $pp.Presentations.Open($File, $false, $false, $false)
foreach ($s in $p.Slides) {
  foreach ($sh in $s.Shapes) {
    if ($sh.Type -eq 16) {   # 16 = видео или звук
      # 83 = «Воспроизведение», 2 = «Вместе с предыдущим»: старт сразу при показе слайда
      [void]$s.TimeLine.MainSequence.AddEffect($sh, 83, 0, 2)
      "слайд $($s.SlideIndex): $($sh.Name), $([math]::Round($sh.MediaFormat.Length / 1000, 1)) с"
    }
  }
}
$p.SaveAs($tmp, 24)   # 24 = .pptx
$p.Close(); $pp.Quit()
Move-Item $tmp $File -Force
"готово: $File"
