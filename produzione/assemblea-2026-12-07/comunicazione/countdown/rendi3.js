const r=require('module').createRequire('/opt/node-tools/node_modules/');const {chromium}=r('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
fs.mkdirSync(__dirname+'/out',{recursive:true});
for(const st of ['A','B','C'])for(const f of fs.readdirSync(__dirname+'/html/'+st).filter(x=>x.endsWith('.html')).sort()){await p.goto('file://'+__dirname+'/html/'+st+'/'+f);await p.waitForTimeout(350);
await p.screenshot({path:__dirname+'/out/'+f.replace('.html','-'+st+'.png')});}await b.close();})();
