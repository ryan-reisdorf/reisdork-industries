// Capture the product interfaces as image sequences for the film's screens. Run: node tools/film/capture.js one|feed|loop
const {chromium}=require('playwright');require('fs').mkdirSync('/tmp/film/tex',{recursive:true});(async()=>{const b=await chromium.launch();
async function cap(page,sel,name,vw,scale,times,css=''){const p=await b.newPage({viewport:{width:vw,height:1000},deviceScaleFactor:scale});
await p.goto('file://'+require('path').resolve(__dirname,'../..')+'/'+page);await p.addStyleTag({content:'.rv,.in{animation:none!important;opacity:1!important;transform:none!important}'+css});
await p.waitForTimeout(300);const e=await p.$(sel);console.log(name,JSON.stringify(await e.boundingBox()));
let i=0;for(const t of times){const d=await p.evaluate(t=>{let m=0;for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000;m=Math.max(m,+a.effect.getTiming().duration||0)}return m},t);if(!i)console.log('dur',d);
await e.screenshot({path:`/tmp/film/tex/${name}_${String(i++).padStart(3,'0')}.png`})}await p.close()}
const r=(a,z,k)=>Array.from({length:k},(_,i)=>a+(z-a)*i/k);
const N=process.argv[2];
if(N=='one')await cap('one.html','.win','one',1280,1.6,r(2,9.5,168));if(N=='feed')await cap('feed.html','.scr','feed',1280,2,r(3.2,11.6,132));if(N=='loop')await cap('feed.html','.scr','feedloop',1280,1.6,r(0,14,288));
await b.close()})()
