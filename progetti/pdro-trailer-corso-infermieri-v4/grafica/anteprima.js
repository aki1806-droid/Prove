const {chromium}=require('playwright');const path=require('path');const D=path.resolve(__dirname,'..');
const T=process.argv.slice(2).map(Number);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+D+'/grafica/trailer.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
let i=0;for(const t of T){await p.evaluate(t=>disegna(t),t);await p.waitForTimeout(150);await p.screenshot({path:`${D}/montaggio/ant_${String(i++).padStart(2,'0')}.png`});}
await b.close();})();
