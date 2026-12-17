#!/bin/bash
cd /tmp/claude-0/s/172742091191/scratchpad/work
while pgrep -f "scene.py --render 1-1411" >/dev/null; do sleep 60; done
./finalize.sh v1 >> chain.log 2>&1 || echo "FAIL v1" >> chain.log
sleep 120
while pgrep -f "scene.py --render 1-1112" >/dev/null; do sleep 60; done
./finalize.sh v3 >> chain.log 2>&1 || echo "FAIL v3" >> chain.log
sleep 120
while pgrep -f "scene_b.py --render" >/dev/null || pgrep -f queue_v2.sh >/dev/null; do sleep 60; done
./finalize.sh v2 >> chain.log 2>&1 || echo "FAIL v2" >> chain.log
