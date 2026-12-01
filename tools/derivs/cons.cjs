const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:695,height:800}});
p.on('console',m=>{if(m.text().includes('TZERR'))console.log(m.text())});p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto('file://'+path.join(__dirname,process.argv[2]));await p.waitForFunction(()=>window.__mathDone===true,{timeout:20000});
const r=await p.evaluate(()=>[...document.querySelectorAll('.tz')].map((t,i)=>i+':'+t.querySelectorAll('.tzsvg path').length).join(' '));console.log(r);await b.close();})();
