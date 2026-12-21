#!/usr/bin/env bash
# Renders the coming-soon reel end to end: frames -> soundtrack -> MP4.
# Usage: ./build.sh [output.mp4]
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-../renders/nothing-more-coming-soon.mp4}"
WORK="$(mktemp -d)"
[ -d node_modules ] || npm ci
node render.js "$WORK/frames" 0 108 & node render.js "$WORK/frames" 108 216 &
node render.js "$WORK/frames" 216 324 & node render.js "$WORK/frames" 324 432 & wait
python3 music.py "$WORK/music.wav"
mkdir -p "$(dirname "$OUT")"
ffmpeg -y -loglevel error -framerate 30 -i "$WORK/frames/f_%04d.jpg" -i "$WORK/music.wav" \
  -c:v libx264 -preset slow -crf 16 -maxrate 20M -bufsize 30M -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -af "loudnorm=I=-14:TP=-1:LRA=7" -c:a aac -b:a 256k -ar 48000 -shortest "$OUT"
rm -rf "$WORK"
echo "Wrote $OUT"
