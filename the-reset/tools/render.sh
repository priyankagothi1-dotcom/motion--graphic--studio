#!/usr/bin/env bash
# bash tools/render.sh preview|final [chapter-01]
set -euo pipefail; cd "$(dirname "$0")/.."; MODE=${1:-preview}; ID=${2:-chapter-01}; O=out/$ID; NAME=THE_RESET_$(echo "$ID" | tr a-z- A-Z_)
[ -f public/audio/music.wav ] || python3 tools/score.py
node tools/render.mjs "$MODE" "$ID"
ls "$O/$MODE"/seg_????.mp4 | sed "s#.*/#file '#;s#\$#'#" > "$O/$MODE/list.txt"
LIM="alimiter=limit=0.84:level=false:attack=3:release=80"
VO=$(node -p "require('./src/chapters/$ID.json').voiceover||''"); VIN=(); BED="[1:a][2:a]amix=2:normalize=0"
if [ -n "$VO" ]; then VIN=(-i "public/$VO"); BED="[3:a]aresample=48000,aformat=channel_layouts=stereo,apad,asplit[v1][v2];[1:a][2:a]amix=2:normalize=0[bed];[bed][v1]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=350[duck];[duck][v2]amix=2:normalize=0:duration=first"; fi
MIX="$BED,$LIM,aresample=48000[a]"; X="-c:v libx264 -profile:v high -pix_fmt yuv420p -aq-mode 3 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
IN=(-f concat -safe 0 -i "$O/$MODE/list.txt" -i public/audio/music.wav -i public/audio/sfx.wav "${VIN[@]}")
if [ "$MODE" = preview ]; then ffmpeg -v error -y "${IN[@]}" -filter_complex "$MIX" -map 0:v -map "[a]" $X -crf 19 -preset fast -c:a aac -b:a 256k -shortest "$O/${NAME}_PREVIEW_720P.mp4"; exit; fi
ffmpeg -v error -y "${IN[@]}" -filter_complex "$MIX" -map 0:v -map "[a]" $X -level 5.1 -crf 16 -maxrate 80M -bufsize 120M -preset medium -c:a aac -b:a 320k -shortest "$O/${NAME}_4K.mp4"
ffmpeg -v error -y "${IN[@]}" -filter_complex "[0:v]scale=1080:1920:flags=lanczos[v];$MIX" -map "[v]" -map "[a]" $X -crf 14 -maxrate 30M -bufsize 45M -preset slow -c:a aac -b:a 320k -shortest "$O/${NAME}_1080P.mp4"
ffmpeg -v error -y -i "$O/${NAME}_1080P.mp4" -i public/audio/sfx.wav -map 0:v -map 1:a -af "$LIM,aresample=48000" -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$O/${NAME}_NO_MUSIC.mp4"
ls -la "$O"/*.mp4
