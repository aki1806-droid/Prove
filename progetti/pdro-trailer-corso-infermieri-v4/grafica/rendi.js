// node rendi.js <uscita.mp4> <inizio> <durata> [gancio A|B|C]  -> video muto 1080x1920 30 fps
const {chromium}=require('playwright');const path=require('path');const {spawn}=require('child_process');
const D=path.resolve(__dirname,'..');const [out,t0,dur,g]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+D+'/grafica/trailer.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(600);
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out]);
const N=Math.round(dur*30);
for(let i=0;i<N;i++){const t=t0+i/30;await p.evaluate(([t,g])=>g?gancio(g,t):disegna(t),[t,g||null]);
 const buf=await p.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
 if(i%300==0)console.log(out,i,'/',N);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('fatto',out);})();
