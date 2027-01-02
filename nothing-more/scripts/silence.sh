#!/usr/bin/env bash
# usage: silence.sh <in.mp4> <out.mp4>   picture copied untouched, soundtrack replaced by a silent AAC 48k track
set -e
ffmpeg -v error -y -i "$1" -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -t 44.8 -movflags +faststart "$2"
