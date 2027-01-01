#!/bin/bash
# assemble.sh workdir W H out.mp4 "video encoder args" [step]   (PY = python with the project deps)
# Composites the film in parallel chunks, joins them without loss of sync and adds the score.
set -e; cd "$(dirname "$0")/.."; W=$1; export STEP=${6:-1}; T=$W/chunks_$2; mkdir -p $T; rm -f $T/*.mp4 $T/list.txt
N=12; L=$((1140/N)); L=$((L/15*15+15)); a=0
while [ $a -lt 1140 ]; do b=$((a+L)); [ $b -gt 1140 ] && b=1140; echo "$a $b"; a=$b; done > $T/jobs
xargs -P ${JOBS:-3} -L1 sh -c "$PY src/film.py $W $T/\$(printf %04d \$0).mp4 $2 $3 \$0 \$1 ${CRF:-9} > $T/\$0.log 2>&1" < $T/jobs
for f in $T/*.mp4; do echo "file '$f'"; done > $T/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -i assets/audio/film_score.wav -map 0:v -map 1:a $5 -c:a aac -b:a 320k -ar 48000 -t 38 -movflags +faststart "$4"
