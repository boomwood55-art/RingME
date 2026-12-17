#!/bin/bash
# usage: finalize.sh v1|v2|v3  -> compose video, copy into repo folder with stills + code, rebuild PDF
set -e
V=$1; W=/tmp/claude-0/s/172742091191/scratchpad/work; R=/home/user/RingME/drli3d
case $V in v1) D=v1-kinetic-robot;; v2) D=v2-blueprint-drone;; v3) D=v3-blueprint-robot;; esac
cd $W
python3 compose.py $V > compose_$V.log 2>&1
cp out/DrLi3d_$V.mp4 $R/$D/video/DrLi3d_$D.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/DrLi3d_$V.mp4)
rm -f $R/$D/images/still_*.jpg
for i in 1 2 3 4 5 6 7 8; do
  t=$(python3 -c "print(round($DUR*($i-0.5)/8,2))")
  ffmpeg -v error -y -ss $t -i out/DrLi3d_$V.mp4 -frames:v 1 -vf scale=540:-1 -q:v 3 $R/$D/images/still_0$i.jpg
done
cp scene.py env_b.py scene_b.py anim_b.py textures.py textures_b.py overlay.py compose.py align.py $R/$D/code/ 2>/dev/null || true
[ $V = v2 ] && cp timeline_v2.json $R/$D/ || true
cd $R && python3 make_pdf.py $D > /dev/null 2>&1 || python3 drli3d/make_pdf.py $D
echo "DONE $V $DUR"
