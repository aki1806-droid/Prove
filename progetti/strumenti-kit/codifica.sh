#!/bin/bash
# uso: codifica.sh cartella_progetto nome_uscita kbit
cd "$1/lavoro"
ffmpeg -y -v error -i video-solo.mp4 -c:v libx264 -preset slow -b:v ${3}k -pass 1 -passlogfile pass -an -f null /dev/null && \
ffmpeg -y -v error -i video-solo.mp4 -i audio.wav -c:v libx264 -preset slow -b:v ${3}k -pass 2 -passlogfile pass \
  -c:a aac -b:a 128k -pix_fmt yuv420p -movflags +faststart -shortest ../output/$2 && ls -la ../output/$2
