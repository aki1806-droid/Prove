// Registra la VERA app a 390 px, un fotogramma ogni 1/30 s, con i tocchi veri (coordinate in app/tocchi.json).
const {chromium}=require('playwright'),fs=require('fs');
const URL='https://aki1806-droid.github.io/calendario-cisl/arretrati/',FPS=30;
(async()=>{const quali=process.argv.slice(2);const b=await chromium.launch();
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
async function apri(){const p=await b.newPage({viewport:{width:390,height:700},deviceScaleFactor:2.2,hasTouch:true});await p.goto(URL);await p.waitForTimeout(900);await p.addStyleTag({content:'html{scroll-behavior:auto!important}::-webkit-scrollbar{display:none}'});return p}
const vai=(p,y)=>p.evaluate(y=>window.scrollTo(0,y),y);
const chip=(p,n)=>p.locator('#calcolo button').filter({hasText:new RegExp('^'+n)}).first();
const abs=(p,s)=>p.evaluate(s=>{const r=document.querySelector(s).getBoundingClientRect();return r.top+scrollY},s);
async function gira(p,nome,durata,scroll,tocchi){fs.rmSync('app/'+nome,{recursive:true,force:true});fs.mkdirSync('app/'+nome,{recursive:true});const log=[];let k=0;
 for(let i=0;i<Math.round(durata*FPS);i++){const t=i/FPS;let y=scroll[0][1];for(let j=1;j<scroll.length;j++){const[t0,,d]=scroll[j];if(t>=t0)y=y+(scroll[j][1]-y)*ease((t-t0)/d)}await vai(p,y);
  while(k<tocchi.length&&t>=tocchi[k][0]){const loc=tocchi[k][1],bb=await loc.boundingBox();log.push([t,bb.x+Math.min(bb.width/2,90),bb.y+bb.height/2]);await p.mouse.click(bb.x+Math.min(bb.width/2,90),bb.y+bb.height/2);k++}
  await p.screenshot({path:`app/${nome}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:94})}
 fs.writeFileSync(`app/${nome}.json`,JSON.stringify(log));console.log(nome,log.length,await p.evaluate(()=>totale.innerText))}
const R={
 a1:async()=>{const p=await apri();await gira(p,'a1',3.6,[[0,190],[1.0,300,1.1]],[])},
 a2:async()=>{const p=await apri();await chip(p,'OSS').click();await p.waitForTimeout(1200);const A=await abs(p,'#aree'),c=await p.evaluate(()=>{const b=[...document.querySelectorAll('#calcolo button')].find(x=>/^Infermiere/.test(x.innerText));return b.getBoundingClientRect().top+scrollY});
   await vai(p,A-60);await gira(p,'a2',2.4,[[0,A-60],[.95,c-230,.45]],[[.55,p.locator('#aree label').first()],[1.6,chip(p,'Infermiere')]])},
 a3:async()=>{const p=await apri();await chip(p,'Infermiere').click();await p.waitForTimeout(900);const T=await abs(p,'#tabellone');const m=p.locator('.mese');await vai(p,T-60);for(const i of[1,2,3])await m.nth(i).click();await p.waitForTimeout(900);
   await gira(p,'a3',2.6,[[0,T-60]],[[.5,m.nth(1)],[.95,m.nth(2)],[1.4,m.nth(3)]])},
 a4:async()=>{const p=await apri();await chip(p,'Infermiere').click();const T=await abs(p,'#totale');await vai(p,T-330);await p.waitForTimeout(1500);await gira(p,'a4',2.9,[[0,T-330],[.1,T-150,.6]],[]);fs.writeFileSync('app/a4_box.json',JSON.stringify(await p.evaluate(()=>['totale','nettoBox'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]}))))},
 a5:async()=>{const p=await apri();await chip(p,'Infermiere').click();const T=await p.evaluate(()=>{const h=[...document.querySelectorAll('td,th')].find(e=>/Totale al mese/.test(e.innerText));return h.getBoundingClientRect().top+scrollY});await vai(p,T-330);await p.waitForTimeout(2200);await gira(p,'a5',2.6,[[0,T-330]],[]);fs.writeFileSync('app/a5_box.json',JSON.stringify(await p.evaluate(()=>{const h=[...document.querySelectorAll('tr')].find(e=>/Totale al mese/.test(e.innerText)).getBoundingClientRect();return[[h.left,h.top,h.right,h.bottom]]})))},
 b1:async()=>{const p=await apri();await chip(p,'Infermiere').click();await p.waitForTimeout(900);const T=await abs(p,'#smMese');await vai(p,T-40);for(let i=0;i<30&&!/dicembre 2025/.test(await p.locator('#smMese').innerText());i++)await p.locator('#smP').click();await p.waitForTimeout(1200);const G=await abs(p,'#gradini');
   await gira(p,'b1',3.7,[[0,T-40],[1.75,G+90,.5]],[[.45,p.locator('#smS')],[1.3,p.locator('#gradini button').nth(4)]])}};
await Promise.all(quali.map(q=>R[q]()));await b.close()})().catch(e=>{console.log(e.message);process.exit(1)});
