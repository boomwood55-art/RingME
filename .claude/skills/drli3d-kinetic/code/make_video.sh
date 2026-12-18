#!/bin/bash
# Make one DrLi3d kinetic short from a video folder. Resumable: re-run after a container restart and it carries on.
#   usage: QUALITY=plus OUT_SCALE=2 bash code/make_video.sh videos/<name>
#   the folder must hold: spec.json, voice.mp3, words.json  (see SKILL.md, step 1-4)
# QUALITY  std | plus | hq   (default plus; see the quality table in SKILL.md)
# OUT_SCALE 1 = 1080x1920 (Instagram max), 2 = 2160x3840 4K (YouTube Shorts)
set -e
CODE="$(cd "$(dirname "$0")" && pwd)"
DIR="$(cd "$1" && pwd)"
PY="${PY:-venv/bin/python}"          # Python that has `import bpy`
export QUALITY="${QUALITY:-plus}" OUT_SCALE="${OUT_SCALE:-2}"
FPS=$(python3 -c "import json;print(json.load(open('$DIR/spec.json')).get('fps',24))")
END=$(python3 -c "import json;print(json.load(open('$DIR/spec.json'))['end'])")
N=$(python3 -c "print(int(round($END*$FPS))+1)")
export FPS TIMING="$DIR/spec.json" ASSETS="${ASSETS:-$CODE/../assets}"

[ -s "$CODE/tex/mat.png" ] || python3 "$CODE/textures.py"
[ -s "$DIR/anchors.json" ] || ANCHORS="$DIR/anchors.json" $PY -I "$CODE/scene.py" --anchors > "$DIR/anchors.log" 2>&1

mkdir -p "$DIR/frames"
first=0
for ((i=1;i<=N;i++)); do [ -s "$(printf "%s/frames/f_%04d.jpg" "$DIR" $i)" ] || { first=$i; break; }; done
if [ $first != 0 ]; then
  [ $first -gt 1 ] && first=$((first-1))          # the last frame may be half-written
  echo "rendering frames $first-$N ($QUALITY)"
  OUTDIR="$DIR/frames" $PY -I "$CODE/scene.py" --render $first-$N >> "$DIR/render.log" 2>&1
fi
OUT="$DIR/out" python3 "$CODE/compose.py" "$DIR/spec.json"
echo "done: $(ls "$DIR"/out/*.mp4)"
