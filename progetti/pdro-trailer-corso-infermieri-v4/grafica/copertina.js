const {chromium}=require('playwright');const path=require('path');const D=path.resolve(__dirname,'..');
(async()=>{const b=await chromium.launch();for(const [w,h,n] of [[1080,1920,'copertina-1080x1920.png'],[1280,720,'copertina-1280x720.png']]){
const p=await b.newPage({viewport:{width:w,height:h}});await p.goto(`file://${D}/grafica/copertina.html?w=${w}&h=${h}`);await p.evaluate(()=>document.fonts.ready);
await p.waitForTimeout(500);await p.screenshot({path:`${D}/output/${n}`});await p.close();}await b.close();})();
