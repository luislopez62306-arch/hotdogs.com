const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1800},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/sobre-plato-print.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(1500);
for(const id of ['p1','p2'])await (await p.$('#'+id)).screenshot({path:`sobre-plato-${id}.png`});
await b.close()})()
