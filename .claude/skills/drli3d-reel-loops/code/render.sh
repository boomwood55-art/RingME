#!/bin/bash
# Mac/Linux: ./render.sh [draft]   (one-time: python3.13 -m venv ../venv && ../venv/bin/pip install bpy==5.3.1 pillow numpy && ../venv/bin/python fetch_assets.py)
cd "$(dirname "$0")"; PY=../venv/bin/python; export DEVICE=GPU
[ -s anchors.json ] || QUALITY=std $PY pla_scene.py --anchors
if [ "$1" = draft ]; then export QUALITY=std STEP=2 OUTDIR=$PWD/frames_draft; else export QUALITY=${QUALITY:-plus} STEP=1 OUTDIR=$PWD/frames; fi
mkdir -p "$OUTDIR"; first=1; while [ $first -le 608 ] && [ -s $(printf "%s/f_%04d.jpg" "$OUTDIR" $first) ]; do first=$((first+STEP)); done
[ $first -le 608 ] && $PY pla_scene.py --render $first-608
FRAMES=$OUTDIR $PY compose_pla.py; echo "video in ./out/"
