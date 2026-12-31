#!/usr/bin/env bash
# Render the picture, add fine film grain, mux the mix. Usage: build.sh [already-rendered.mp4]
set -euo pipefail; cd "$(dirname "$0")/.."
pic="${1:-/tmp/reel-picture.mp4}"; [ $# -gt 0 ] || node scripts/render.mjs "$pic" 1 8
ffmpeg -v error -y -i "$pic" -i audio/master.m4a -map 0:v -map 1:a -vf "noise=c0s=5:c0f=t+u,format=yuv420p" \
  -c:v libx264 -preset medium -crf 16 -maxrate 18M -bufsize 30M -profile:v high -level 4.2 -r 24 -g 48 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart ../renders/client-reel-final.mp4
