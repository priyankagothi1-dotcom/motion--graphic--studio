#!/usr/bin/env bash
# usage: deliver.sh <picture.mp4> <4k out.mp4> [1080p out.mp4]   both delivery files in one pass, with public/audio/mix.wav
set -e
X="-t 44.8 -c:v libx264 -preset veryfast -profile:v high -g 30 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -x264-params nal-hrd=cbr"
b(){ echo "-b:v $1 -minrate $1 -maxrate $1 -bufsize $1"; }
if [ -n "$3" ]; then
  ffmpeg -v error -y -i "$1" -i public/audio/mix.wav -filter_complex "[0:v]format=yuv420p,split[a][s];[s]scale=1080:1920:flags=lanczos[b]" -map "[a]" -map 1:a $X $(b 50M) "$2" -map "[b]" -map 1:a $X $(b 14M) "$3"
else ffmpeg -v error -y -i "$1" -i public/audio/mix.wav -map 0:v -map 1:a -pix_fmt yuv420p $X $(b 50M) "$2"; fi
