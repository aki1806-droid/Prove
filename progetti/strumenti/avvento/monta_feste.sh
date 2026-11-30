#!/bin/bash
# Monta le storie delle Feste indicate (numeri a due cifre): clip di scena, os.py monta. Una alla volta.
#   bash monta_feste.sh 01 02 ...
cd "$(dirname "$(realpath "$0")")/../.."
for n in "$@"; do
  d=$(ls -d pdro-feste-$n-*)
  python3 strumenti/avvento/feste_clip.py $d && python3 strumenti/oggetti/os.py $d monta >/dev/null 2>&1 || { echo "ERRORE $d"; continue; }
  N=$(ls $d/pdro_feste_*.mp4 | head -1); nome=$(basename $d | sed 's/^pdro-feste-//' | python3 -c "import sys;print('_'.join(w.capitalize() for w in sys.stdin.read().strip().split('-')))")
  mv $N $d/PDRO_Feste_$nome.mp4 && echo "fatto $d PDRO_Feste_$nome"
done
