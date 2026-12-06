#!/bin/bash
# Monta le puntate indicate (numeri a due cifre): clip di scena, os.py monta, neve. Una alla volta.
#   bash monta_puntate.sh 08 09 ...
cd "$(dirname "$(realpath "$0")")/../.."
for n in "$@"; do
  d=$(ls -d pdro-avvento-$n-*)
  python3 strumenti/avvento/clip_puntata.py $d && python3 strumenti/oggetti/os.py $d monta >/dev/null 2>&1 || { echo "ERRORE $d"; continue; }
  nome=$(echo ${d#pdro-avvento-$n-} | sed 's/^./\u&/'); N="PDRO_Avvento_${n}_${nome}"
  bash strumenti/avvento/neve_sopra.sh $d/${d//-/_}.mp4 $d/$N.mp4 && echo "fatto $d $N"
done
