#!/bin/bash
# volantini 4:5 (2160x2700): serve la cartella delle immagini in /dev/shm/fa (A = Dieci secondi, C = L'agenda nuova)
Q=$(cd $(dirname $0); pwd); L=/dev/shm/fa/vol; mkdir -p $L/font; cp $Q/*.html $Q/*.css $L/; cp /dev/shm/fa/logo.png $L/
ln -sfn /dev/shm/fa/A/img $L/A; ln -sfn /dev/shm/fa/C/img $L/C; F=$Q/../../pdro-natale-2026-il-tuo-nome/font
cp "$F/CormorantGaramond[wght].ttf" $L/font/tondo.ttf; cp "$F/CormorantGaramond-Italic[wght].ttf" $L/font/corsivo.ttf
cd $L; NODE_PATH=$(npm root -g) node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();await Promise.all(['cisl1','cisl2','autore1','autore2'].map(async n=>{const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});await p.goto('file://$L/'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:n+'.png'})}));await b.close()})()"
ffmpeg -v error -y -i cisl1.png -i cisl2.png -i autore1.png -i autore2.png -filter_complex "[0]scale=900:-1[a];[1]scale=900:-1[b];[2]scale=900:-1[c];[3]scale=900:-1[d];[a][b][c][d]xstack=inputs=4:layout=0_0|900_0|0_1125|900_1125" -frames:v 1 prova.png
