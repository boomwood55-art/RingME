#!/bin/bash
# resumable render of the PLA reel
cd /tmp/claude-0/s/172742091191/scratchpad/pla
PY=../venv/bin/python; N=$(python3 -c "print(int(round(25.3*24))+1)")
[ -s anchors.json ] || QUALITY=std $PY -I pla_scene.py --anchors > anchors.log 2>&1
mkdir -p frames
first=0; for ((i=1;i<=N;i++)); do [ -s $(printf "frames/f_%04d.jpg" $i) ] || { first=$i; break; }; done
if [ $first != 0 ]; then [ $first -gt 1 ] && first=$((first-1)); echo "render $first-$N" >> run.log
  QUALITY=plus OUTDIR=$PWD/frames $PY -I pla_scene.py --render $first-$N >> render.log 2>&1; fi
echo RENDERDONE >> run.log
