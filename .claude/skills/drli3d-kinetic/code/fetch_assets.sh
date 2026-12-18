#!/bin/bash
# Download the CC-BY Sketchfab models used by the DrLi3d scenes into ./assets/<uid>/model.glb
# Needs a Sketchfab API token (the cloud environment proxy injects it for api.sketchfab.com).
set -e
DEST="${1:-$(dirname "$0")/assets}"
declare -A MODELS=(
  [4e80289a455f403fabe181211b10b98e]="Laptop (Asus TUF Dash F15) by godspeedx14"
  [7377ec591df04445a1aae370017aaa13]="Desk lamp by BlueHour"
  [a3f97e628e6f49678bc44158767ee31a]="Soldering Iron 60W by yarankepang"
  [cb95d1e8425947e8a03be665de6e6e2c]="Brushless Motor by vslite"
  [ef074447ede84a299e0e99141c2524ab]="Blue Metal Shelving Unit by jimbogies"
)
for uid in "${!MODELS[@]}"; do
  mkdir -p "$DEST/$uid"
  [ -s "$DEST/$uid/model.glb" ] && continue
  url=$(curl -s "https://api.sketchfab.com/v3/models/$uid/download" | python3 -c "import json,sys;print(json.load(sys.stdin)['glb']['url'])")
  curl -s -o "$DEST/$uid/model.glb" "$url"
  echo "got ${MODELS[$uid]}"
done
