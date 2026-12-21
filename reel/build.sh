#!/usr/bin/env bash
# Renders the reel end to end: 3D frames -> soundtrack -> MP4.
# Usage: reel/build.sh [output.mp4]
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-../renders/social-priyanka-3d-reel.mp4}"
WORK="$(mktemp -d)"
[ -d node_modules ] || npm ci
node render.js "$WORK/frames" 0 180 & node render.js "$WORK/frames" 180 360 & node render.js "$WORK/frames" 360 540 & wait
python3 music.py "$WORK/music.wav"
mkdir -p "$(dirname "$OUT")"
ffmpeg -y -loglevel error -framerate 30 -i "$WORK/frames/f_%04d.jpg" -i "$WORK/music.wav" \
  -c:v libx264 -preset slow -b:v 12M -maxrate 16M -bufsize 24M -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -af "loudnorm=I=-12:TP=-1:LRA=7" -c:a aac -b:a 256k -shortest "$OUT"
echo "Wrote $OUT"
