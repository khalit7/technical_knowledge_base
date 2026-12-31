// Page check for lesson 15 (prefix mc). From the repo root, under the browser lock:
//   node technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/model_collapse/src/check_page.mjs <shot dir>
// 1. every tab at 390 px dark and 920 px light (reduced motion): clicks every control, steps every animation to its end,
//    fails on JS errors, NaN / undefined / Infinity in visible text, sideways scroll; screenshots each Reading figure card;
// 2. the page embeds window.MC exactly as parts/26_js_mc_data.js wrote it; every fact of data/facts.json used in the
//    prose appears in the built text (no fact left PENDING); the older categorical widget reports "Matches" against Python.
import {createRequire} from 'module';
import path from 'path';
import fs from 'fs';
const require=createRequire(path.resolve('html_utils/package.json'));
const puppeteer=require('puppeteer');
const here=path.dirname(new URL(import.meta.url).pathname),page_path=path.resolve(here,'../index.html');
const shots=process.argv[2];
let fail=0;const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);if(!c)fail++};
const html=fs.readFileSync(page_path,'utf8');
ok(!/PENDING\(/.test(html),'no PENDING fact in the built page');
ok(!/@@[A-Za-z0-9_]+@@/.test(html),'no unfilled @@fact@@');
const dataJs=fs.readFileSync(path.resolve(here,'parts/26_js_mc_data.js'),'utf8');
const MC=JSON.parse(dataJs.slice(dataJs.indexOf('window.MC=')+10).trim().replace(/;$/,''));
const b=await puppeteer.launch({headless:'shell'});
for(const [scheme,width] of [['dark',390],['light',920],['light',1400]]){
  const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&!/kb_index\.json/.test(m.text()))errs.push(m.text())});
  await p.emulateMediaFeatures([{name:'prefers-color-scheme',value:scheme},{name:'prefers-reduced-motion',value:'reduce'}]);
  await p.setViewport({width,height:900});await p.goto('file://'+page_path,{waitUntil:'load'});
  await p.evaluate(()=>{try{localStorage.clear()}catch(e){}});
  const tabs=await p.$$eval('#tabs button',bs=>bs.map(x=>x.dataset.t));let clicks=0;
  for(const t of tabs){
    await p.click('#tabs button[data-t="'+t+'"]');await new Promise(r=>setTimeout(r,300));
    if(shots&&width!==920&&t==='t-read'){fs.mkdirSync(shots,{recursive:true});
      for(const id of ['mc-loop','mc-g-card','mc-c-rank','mc-c-alive','mc-r-fig','mc-w-card','mc-t-bars','mc-t-fig']){const el=await p.$('#'+id);if(el){await el.evaluate(e=>e.scrollIntoView());await new Promise(r=>setTimeout(r,150));
        const card=await el.evaluateHandle(e=>e.closest('.card')||e);try{await card.asElement().screenshot({path:path.join(shots,scheme+width+'-'+id+'.png')})}catch(e){}}}}
    const n=await p.evaluate(async t=>{const root=document.getElementById(t);let c=0;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
      for(const s of root.querySelectorAll('select')){const v0=s.value;for(const o of [...s.options]){s.value=o.value;s.dispatchEvent(new Event('change',{bubbles:true}));c++;await sleep(3)}s.value=v0;s.dispatchEvent(new Event('change',{bubbles:true}))}
      for(const r of root.querySelectorAll('input[type=range]')){const v0=r.value;for(const v of [r.min,r.max,(+r.min+ +r.max)/2,v0]){r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));c++}}
      for(const bt of root.querySelectorAll('button')){bt.click();c++;await sleep(2)}
      for(const f of root.querySelectorAll('button[aria-label="Next step"]')){for(let i=0;i<40;i++)f.click();c++}
      for(const l of root.querySelectorAll('ol.sx li')){l.click();c++;await sleep(2)}
      for(const s of root.querySelectorAll('.seg')){const bs=s.querySelectorAll('button');if(bs.length){bs[0].click();c++}}
      for(const d of root.querySelectorAll('details'))d.open=true;
      return c},t);clicks+=n;
    const bad=await p.evaluate(t=>{const tx=document.getElementById(t).innerText;return (tx.match(/.{0,40}(NaN|undefined|Infinity).{0,20}/g)||[]).slice(0,3)},t);
    ok(bad.length===0,scheme+' '+width+' '+t+': no NaN/undefined in text'+(bad.length?' '+JSON.stringify(bad):''));
    const side=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1);
    ok(!side,scheme+' '+width+' '+t+': no sideways scroll');
    if(t==='t-adv'){const par=await p.evaluate(()=>{const e=document.getElementById('sc-par');return e?e.innerText:''});ok(/^Matches/.test(par),'older categorical widget matches the Python run: '+par.slice(0,40))}
  }
  ok(errs.length===0&&!(await p.evaluate(()=>!document.getElementById('jsErr').hidden)),scheme+' '+width+': no JS errors ('+clicks+' controls exercised)'+(errs.length?' '+errs.slice(0,3).join(' | '):''));
  if(width===920){const emb=await p.evaluate(()=>JSON.stringify(window.MC));ok(emb===JSON.stringify(MC),'page embeds exactly window.MC from parts/26_js_mc_data.js')}
  await p.close();
}
await b.close();
console.log(fail?fail+' FAILED':'all checks passed');process.exit(fail?1:0);
