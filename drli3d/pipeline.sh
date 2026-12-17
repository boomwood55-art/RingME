#!/bin/bash
# Resumable: renders only from the first missing frame, then finalizes. Safe to re-run after a restart.
cd /tmp/claude-0/s/172742091191/scratchpad/work
PY=../venv/bin/python
first_missing() { d=$1; n=$2; for ((i=1;i<=n;i++)); do f=$(printf "%s/f_%04d.jpg" $d $i); [ -s $f ] || { echo $i; return; }; done; echo 0; }
run() { # ver dir nframes script env...
  V=$1; D=frames/$1; N=$2; S=$3; shift 3; mkdir -p $D
  st=$(first_missing $D $N)
  if [ $st != 0 ]; then [ $st -gt 1 ] && st=$((st-1)); echo "render $V $st-$N" >> chain.log
    env "$@" OUTDIR=$PWD/$D $PY -I $S --render $st-$N >> render_$V.log 2>&1; fi
  [ -s out/DrLi3d_$V.mp4 ] && [ out/DrLi3d_$V.mp4 -nt $D/f_$(printf %04d $N).jpg ] || ./finalize.sh $V >> chain.log 2>&1 || echo "FAIL $V" >> chain.log
}
run v1 1411 scene.py FPS=30
run v3 1112 scene.py FPS=24 STYLE=blueprint TIMING=$PWD/timing_v3.json
run v2 1935 scene_b.py FPS=24
echo ALLDONE >> chain.log
