const {chromium}=require('playwright');const path=require('path');const D=path.resolve(__dirname,'..');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+D+'/grafica/scene.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>{disegna(1,4,0,[2.3]);const d=document.createElement('div');d.className='l fascia';d.textContent='Entra nel gruppo Telegram dei candidati';d.style.fontSize='46px';document.getElementById('root').appendChild(d);});
await p.waitForTimeout(500);await p.screenshot({path:D+'/output/copertina.png'});await b.close();})();
