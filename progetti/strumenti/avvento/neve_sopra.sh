#!/bin/bash
# Mette la neve (strumenti/avvento/neve.mov, 12 s in loop; se manca la rigenera) sopra un video montato.
#   bash neve_sopra.sh <ingresso.mp4> <uscita.mp4>
Q=$(dirname "$(realpath "$0")"); [ -f "$Q/neve.mov" ] || python3 "$Q/neve.py" "$Q/neve.mov"
ffmpeg -nostdin -v error -y -i "$1" -stream_loop -1 -i "$Q/neve.mov" -filter_complex \
  "[1:v]format=rgba,colorchannelmixer=aa=0.8[n];[0:v][n]overlay=0:0:shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset medium -c:a copy -movflags +faststart "$2"
