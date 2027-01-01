#!/usr/bin/env bash
# Full-resolution export. Usage: ./05_export.sh   (resumable: finished 1-second segments are kept)
set -euo pipefail; cd "$(dirname "$0")"; R=../render; mkdir -p $R
python3 04_comp.py --w 2160 --hq 1 --segdir ../cache/seg_2160 --j "${JOBS:-4}"
COL="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
IN="-f concat -safe 0 -i ../cache/seg_2160/list.txt"
ffmpeg -v error -y $IN -i ../audio/mix_full.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v high -level 5.1 -pix_fmt yuv420p -b:v 52M -minrate 45M -maxrate 60M -bufsize 60M -x264-params "keyint=60:nal-hrd=vbr" $COL -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 44.5 $R/NOTHING_MORE_LAUNCH_4K.mp4
ffmpeg -v error -y $IN -i ../audio/mix_full.wav -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -preset slow -profile:v high -pix_fmt yuv420p -crf 15 -maxrate 20M -bufsize 30M $COL -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 44.5 $R/NOTHING_MORE_LAUNCH_1080P.mp4
ffmpeg -v error -y -i $R/NOTHING_MORE_LAUNCH_1080P.mp4 -i ../audio/mix_music_only.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 44.5 $R/NOTHING_MORE_MUSIC_ONLY.mp4
