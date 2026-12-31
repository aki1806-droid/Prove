#!/bin/bash
# schermate delle due mail: computer e telefono
cd $(dirname $0); D=$PWD; NODE_PATH=$(npm root -g) node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();await Promise.all(['cisl','autore'].flatMap(n=>[[n,'pc',700],[n,'tel',390]]).map(async([n,k,w])=>{const p=await b.newPage({viewport:{width:w,height:900},deviceScaleFactor:k=='tel'?2:1.5});await p.goto('file://$D/'+n+'.html',{waitUntil:'load'}).catch(()=>{});await p.addStyleTag({content:'body{margin:0}'});await p.waitForTimeout(700);console.log(n,k,await p.evaluate(()=>document.documentElement.scrollWidth));await p.screenshot({path:'/dev/shm/fa/mail_'+n+'_'+k+'.jpg',type:'jpeg',quality:86,fullPage:true})}));await b.close()})()"
