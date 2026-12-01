#!/bin/bash
# scarica_clip.sh "NN/S0x uuid" ...   (uuid del file in resource2.heygen.ai/videos/<utente>/<utente>/<uuid>.mp4, account Heygen 2)
cd "$(dirname "$0")/../.."
U=https://resource2.heygen.ai/videos/b63428a9d8e94bf9a5d5ea6535eb7e3c/b63428a9d8e94bf9a5d5ea6535eb7e3c
while read k u; do [ -z "$k" ] && continue; n=${k%/*}; s=${k#*/}; d=$(ls -d pdro-leggende-$n-*); curl -sfo $d/clip_ai/$s.mp4 $U/$u.mp4 || echo ERRORE $k; done
