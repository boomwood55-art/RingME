#!/bin/bash
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd); WORK=${WORK:-/tmp/drli3d_v2}; VENV=${VENV:-$HOME/drli3d_venv}
mkdir -p "$WORK/work" && cp "$HERE"/code/*.py "$WORK/work/" && cp "$HERE/audio/voice.mp3" "$WORK/work/vo_v2.mp3" && cp "$HERE/words.json" "$WORK/work/words_v2.json"
bash "$HERE/../fetch_assets.sh" "$WORK/assets"
cd "$WORK/work" && python3 textures.py && python3 textures_b.py
FPS=24 "$VENV/bin/python" -I scene_b.py --atest 1.0,11.1,17.9,38.0,53.0       # check test/a_*.jpg first
mkdir -p frames/v2 && FPS=24 OUTDIR=$PWD/frames/v2 "$VENV/bin/python" -I scene_b.py --render 1-1935
python3 compose.py v2 && cp out/DrLi3d_v2.mp4 "$HERE/video/"
