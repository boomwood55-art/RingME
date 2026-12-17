#!/bin/bash
# Rebuild DrLi3d v1 from this folder. Needs: venv with bpy (see SKILL.md), ffmpeg, pillow, numpy, pocketsphinx.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd); WORK=${WORK:-/tmp/drli3d_v1}; VENV=${VENV:-$HOME/drli3d_venv}
mkdir -p "$WORK/work" && cp "$HERE"/code/*.py "$WORK/work/" && cp "$HERE/audio/voice.mp3" "$WORK/work/vo.mp3" && cp "$HERE/words.json" "$WORK/work/words.json"
bash "$HERE/../fetch_assets.sh" "$WORK/assets"
cd "$WORK/work" && python3 textures.py
"$VENV/bin/python" -I scene.py --test 1.0,10.0,12.8,27.9,42.0          # check test/*.jpg before the long render
mkdir -p frames/v1 && OUTDIR=$PWD/frames/v1 "$VENV/bin/python" -I scene.py --render 1-1411
python3 compose.py v1 && cp out/DrLi3d_v1.mp4 "$HERE/video/"
