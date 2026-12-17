#!/bin/bash
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd); WORK=${WORK:-/tmp/drli3d_v3}; VENV=${VENV:-$HOME/drli3d_venv}
mkdir -p "$WORK/work" && cp "$HERE"/code/*.py "$WORK/work/" && cp "$HERE/audio/voice.mp3" "$WORK/work/vo_v3.mp3" && cp "$HERE/words.json" "$WORK/work/words_v3.json" && cp "$HERE/timing.json" "$WORK/work/timing_v3.json"
bash "$HERE/../fetch_assets.sh" "$WORK/assets"
cd "$WORK/work" && python3 textures.py && python3 textures_b.py
STYLE=blueprint TIMING=$PWD/timing_v3.json FPS=24 TESTDIR=test "$VENV/bin/python" -I scene.py --test 2.0,5.6,10.5,26.6,39.5
mkdir -p frames/v3 && STYLE=blueprint TIMING=$PWD/timing_v3.json FPS=24 OUTDIR=$PWD/frames/v3 "$VENV/bin/python" -I scene.py --render 1-1112
python3 compose.py v3 && cp out/DrLi3d_v3.mp4 "$HERE/video/"
