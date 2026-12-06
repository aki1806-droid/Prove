// un fotogramma per scena (le scene con videoclip usano la foto di partenza come sfondo)
const {chromium}=require('playwright');const path=require('path');
const D=path.resolve(__dirname,'..');
const S=[[1,3.0],[2,2.5,'clip_ai/reparto_v.jpg'],[3,4.6],[4,7.0,'clip_ai/studio_v.jpg'],[5,5.0],[6,2.0,'clip_ai/alba_v.jpg'],[7,4.5,'clip_ai/corridoio_v.jpg'],[8,2.0]];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+D+'/grafica/scene.html');await p.evaluate(()=>document.fonts.ready);
for(const [n,t,bg] of S){await p.evaluate(([n,t,bg])=>{sfondo(bg?'../'+bg:null);disegna(n,t,0,[]);},[n,t,bg||null]);
 await p.waitForTimeout(400);await p.screenshot({path:`${D}/anteprima/scena_${n}.png`});}
await b.close();})();
