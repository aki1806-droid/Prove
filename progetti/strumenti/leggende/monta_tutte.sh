#!/bin/bash
# monta_tutte.sh NN NN ...  -> monta, copia d'invio sotto 30 MB, asset sull'account 1 (heygen_api.py)
cd "$(dirname "$0")/../.."
for n in "$@"; do
  d=$(ls -d pdro-leggende-$n-*)
  python3 strumenti/leggende/monta.py $d > $d/montaggio/log.txt 2>&1 || { echo "ERRORE $n"; tail -3 $d/montaggio/log.txt; continue; }
  f=$(ls $d/PDRO_Leggende_${n}_*.mp4 | grep -v _invio | head -1)
  ffmpeg -nostdin -v error -y -i $f -c:v libx264 -crf 24 -preset medium -c:a copy -movflags +faststart ${f%.mp4}_invio.mp4
  a=$(cd strumenti && python3 heygen_api.py asset ../$f 2>&1 | tail -1)
  echo "fatto $n $(basename $f) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) $(du -m ${f%.mp4}_invio.mp4 | cut -f1)MB asset $a"
done
