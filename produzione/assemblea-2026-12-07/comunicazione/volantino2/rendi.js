const r=require('module').createRequire('/opt/node-tools/node_modules/');const {chromium}=r('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2.5});
await p.goto('file://'+__dirname+'/volantino.html');await p.waitForTimeout(600);
await p.pdf({path:__dirname+'/volantino-7-dicembre-premium.pdf',width:'210mm',height:'297mm',printBackground:true});
await p.screenshot({path:__dirname+'/volantino-7-dicembre-premium.png'});await b.close();})();
