#!/bin/bash
# Dopo il montaggio di una storia delle Feste: nome definitivo, controllo (durata, LUFS, provino), asset account 1.
#   bash chiudi_feste.sh NN [cartella provini]
cd "$(dirname "$(realpath "$0")")/../.."
n=$1; Q=${2:-/tmp}; d=$(ls -d pdro-feste-$n-*)
nome=$(basename $d | sed 's/^pdro-feste-//' | python3 -c "import sys;print('_'.join(w.capitalize() for w in sys.stdin.read().strip().split('-')))")
f=$d/PDRO_Feste_$nome.mp4; for x in $d/PDRO_Feste_*.mp4 $d/pdro_feste_*.mp4; do [ -e "$x" ] && [ "$x" != "$f" ] && mv "$x" "$f"; done
echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) $(ffmpeg -nostdin -i $f -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1)"
ffmpeg -nostdin -v error -y -i $f -vf "fps=1/3,scale=200:-1,tile=14x2" -frames:v 1 $Q/feste_$n.jpg
(cd strumenti && echo "asset $(python3 heygen_api.py asset ../$f 2>&1 | tail -1)")
