#!/usr/bin/env bash
# usage: render.sh <bundle> <out.mp4> <scale> <crf> [props json]   picture only, two halves side by side, memory-capped
set -e
B=$1; OUT=$2; SC=$3; CRF=$4; P=${5:-'{"clean":false}'}; T=${TMPDIR:-/tmp}/r_$(basename "$OUT" .mp4); mkdir -p "$T"
CH=${CHROMIUM:+--browser-executable=$CHROMIUM --chrome-mode=chrome-for-testing}
for r in 0-671 672-1343; do
  [ -s "$T/$r.mp4" ] && continue   # finished half from an earlier run
  npx remotion render "$B" Launch "$T/$r.mp4" $CH --frames=$r --scale=$SC --crf=$CRF --x264-preset=veryfast --color-space=bt709 --concurrency=2 \
    --offthreadvideo-cache-size-in-bytes=900000000 --timeout=180000 --muted --log=error --props="$P" & p="$p $!"
done; for x in $p; do wait $x; done
printf "file '%s'\n" "$T/0-671.mp4" "$T/672-1343.mp4" > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -c copy "$OUT"; echo done "$OUT"
