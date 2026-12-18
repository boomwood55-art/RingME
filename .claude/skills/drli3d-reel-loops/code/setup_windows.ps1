# One-time setup on Windows (PowerShell). Needs Python 3.13 (python.org) and ffmpeg (winget install Gyan.FFmpeg).
cd $PSScriptRoot
py -3.13 -m venv ..\venv
..\venv\Scripts\pip install bpy==5.3.1 pillow numpy
..\venv\Scripts\python fetch_assets.py
