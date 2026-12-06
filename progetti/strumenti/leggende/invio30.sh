#!/bin/bash
# invio30.sh file.mp4 ...  -> rifà la copia d'invio a due passate se supera i 29 MB (bitrate = 27,8*8*1024/durata - 96 kbps)
for f in "$@"; do
  i=${f%.mp4}_invio.mp4; [ -f "$i" ] && [ $(stat -c %s "$i") -lt 30000000 ] && continue
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); b=$(python3 -c "print(int(27.8*8*1024/$d-96))")
  t=$(mktemp -d); (cd $t && ffmpeg -nostdin -v error -y -i "$f" -c:v libx264 -b:v ${b}k -pass 1 -an -f null /dev/null && \
    ffmpeg -nostdin -v error -y -i "$f" -c:v libx264 -b:v ${b}k -pass 2 -c:a aac -b:a 96k -movflags +faststart "$i"); rm -rf $t
  echo "$i $(du -m "$i" | cut -f1)MB"
done
