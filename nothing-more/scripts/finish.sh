#!/usr/bin/env bash
# usage: finish.sh <picture.mp4> <out.mp4> <w> <h> <Mbps>   delivery encode: H.264 High, Rec.709, AAC 48k
ffmpeg -v error -y -threads 3 -i "$1" -i public/audio/mix.wav -map 0:v -map 1:a -vf "scale=$3:$4:flags=lanczos,format=yuv420p" -t 44.8 \
 -c:v libx264 -preset fast -profile:v high -b:v $5M -minrate $5M -maxrate $5M -bufsize $5M -x264-params nal-hrd=cbr -g 30 \
 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$2"
