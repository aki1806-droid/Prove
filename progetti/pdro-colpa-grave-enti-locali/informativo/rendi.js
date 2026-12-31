const {chromium}=require('/opt/node-tools/node_modules/playwright'),{spawn}=require('child_process'),fs=require('fs');
(async()=>{const [fm,mode,...a]=process.argv.slice(2),[W,H]=fm=='v'?[1080,1920]:[1920,1080];const b=await chromium.launch(),p=await b.newPage({viewport:{width:W,height:H}});
await p.goto('file://'+__dirname+'/scena.html');await p.evaluate(f=>{document.body.className=f;return document.fonts.ready},fm);await p.evaluate(()=>{vai(3);return Promise.all([500,600,700,800].map(w=>document.fonts.load(w+' 40px B')))});
const info=await p.evaluate(()=>info);
if(mode=='info'){console.log(JSON.stringify(info))}
else if(mode=='foto'){for(const t of a){await p.evaluate(t=>vai(t),+t);await p.screenshot({path:`/dev/shm/cg/lavoro/${fm}_${(+t).toFixed(1).padStart(5,'0')}.png`})}}
else{const [i,n]=a.map(Number),N=Math.round(info.FINE*30),da=Math.round(N*i/n),z=Math.round(N*(i+1)/n);const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','1',`/dev/shm/cg/lavoro/${fm}_p${i}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let k=da;k<z;k++){await p.evaluate(t=>vai(t),k/30);const s=await p.screenshot({type:'jpeg',quality:96});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close()})()
