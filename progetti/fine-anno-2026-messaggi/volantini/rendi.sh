#!/bin/bash
# nomi dei volantini come argomenti (senza = tutti); BARLOW = cartella dei font Barlow
# volantini 4:5 (2160x2700): serve la cartella delle immagini in /dev/shm/fa (A = Dieci secondi, C = L'agenda nuova)
BARLOW=${BARLOW:-/home/user/bozze-private/colpa-grave-informativo/font}
Q=$(cd $(dirname $0); pwd); L=/dev/shm/fa/vol; mkdir -p $L/font; cp $Q/*.html $Q/*.css $L/; cp /dev/shm/fa/logo.png $L/
ln -sfn /dev/shm/fa/A/img $L/A; ln -sfn /dev/shm/fa/C/img $L/C; for x in M P H S B; do ln -sfn /dev/shm/fa/$x/img $L/$x; done; for n in 5 7 8; do case $n in 5) k=Medium;; 7) k=Bold;; 8) k=ExtraBold;; esac; cp $BARLOW/Barlow-$k.ttf $L/font/B$n.ttf; done; F=$Q/../../pdro-natale-2026-il-tuo-nome/font
cp "$F/CormorantGaramond[wght].ttf" $L/font/tondo.ttf; cp "$F/CormorantGaramond-Italic[wght].ttf" $L/font/corsivo.ttf
N=${*:-cisl1 cisl2 autore1 autore2 martedi impronte allegra sole colpagrave bilancio}; cd $L; NODE_PATH=$(npm root -g) node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();await Promise.all('$N'.split(' ').map(async n=>{const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await p.goto('file://$L/'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:n+'.png'})}));await b.close()})()"
