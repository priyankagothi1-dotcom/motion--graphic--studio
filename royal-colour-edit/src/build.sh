#!/bin/bash
# build.sh shot workdir outW outH out.mp4 bitrate   (PY = python with bpy; cutouts from prep.py live in workdir)
set -e
shot=$1; W=$2; OW=$3; OH=$4; out=$5; br=$6; PY=${PY:-python3}; cd "$(dirname "$0")/.."
N=$($PY -c "import sys;sys.path.insert(0,'scenes');import $shot as s;print(int(s.FPS*s.DUR))")
SOFT=$($PY -c "import sys;sys.path.insert(0,'scenes');import $shot as s;print(s.FG_SOFT+1)"); H=$((N/2))
$PY src/render_set.py $shot BG $W/hq 810 1440 14 0 $((N+1)) 5
$PY src/render_set.py $shot FG $W/hq 810 1440 14 0 $SOFT 1
$PY src/render_set.py $shot FG $W/hq 540 960 8 $SOFT $N 1
$PY src/composite.py $shot $W/hq $W $W/comp_$OW $OW $OH 0 $H & $PY src/composite.py $shot $W/hq $W $W/comp_$OW $OW $OH $H $N; wait
$PY src/score.py $shot assets/audio/${shot}_score.wav
ffmpeg -v error -y -framerate 30 -i $W/comp_$OW/%04d.png -i assets/audio/${shot}_score.wav \
 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -profile:v high -b:v $br -maxrate $br -bufsize $br \
 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -af "loudnorm=I=-14:TP=-1.5:LRA=9" -ar 48000 -c:a aac -b:a 256k -movflags +faststart -shortest "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,bit_rate,color_space:format=duration,size -of compact "$out"
