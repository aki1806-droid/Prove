const r=require('module').createRequire('/opt/node-tools/node_modules/');const {chromium}=r('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
for(const f of fs.readdirSync(__dirname+'/html').filter(x=>x.endsWith('.html')).sort()){await p.goto('file://'+__dirname+'/html/'+f);await p.waitForTimeout(400);
await p.screenshot({path:__dirname+'/countdown-'+f.replace('.html','.png')});}await b.close();})();
