#!/bin/bash
# contact sheet: sheet.sh DIR OUT COLS
n=$(ls $1/[A-E]_*.png|wc -l); i=0; rm -rf $1/l; mkdir $1/l; for f in $1/[A-E]_*.png; do ln -s $f $1/l/$(printf %03d $i).png; i=$((i+1)); done
ffmpeg -y -loglevel error -start_number 0 -i $1/l/%03d.png -vf "scale=360:-1,tile=$3x$(( (n+$3-1)/$3 ))" -frames:v 1 -pix_fmt rgb24 $2
