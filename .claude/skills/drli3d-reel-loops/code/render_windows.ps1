# Render + compose the reel on Windows. Usage:
#   .\render_windows.ps1                 # final: plus quality (810x1440), every frame, GPU if present
#   .\render_windows.ps1 -Draft          # fast draft: std quality, every 2nd frame
param([switch]$Draft, [string]$Quality = "plus")
cd $PSScriptRoot
$py = "..\venv\Scripts\python.exe"
$env:DEVICE = "GPU"
if (-not (Test-Path anchors.json)) { $env:QUALITY = "std"; & $py pla_scene.py --anchors }
if ($Draft) { $env:QUALITY = "std"; $env:STEP = "2"; $env:OUTDIR = "$PWD\frames_draft" } else { $env:QUALITY = $Quality; $env:STEP = "1"; $env:OUTDIR = "$PWD\frames" }
New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
# resume: start at the first missing frame
$first = 1; while ($first -le 608 -and (Test-Path ("{0}\f_{1:D4}.jpg" -f $env:OUTDIR, $first))) { $first += $env:STEP }
if ($first -le 608) { & $py pla_scene.py --render "$first-608" }
$env:FRAMES = $env:OUTDIR
& $py compose_pla.py          # add $env:VOICE="path\to\voice.mp3" first to mix the Ethan voiceover
Write-Host "Video in .\out\"
