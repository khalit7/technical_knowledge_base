// Page check for lesson 13 (prefix cp, lesson prefix l13). From the repo root:
//   node technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/continued_pretraining/src/check_page.mjs <shot dir>
// 1. clicks every control in every tab at 390 px dark and 920 px light (reduced motion) and 1400 px light, failing on JS errors,
//    NaN, undefined or Infinity in visible text, or sideways page scroll; screenshots the lesson's figures at each width into <shot dir>;
// 2. checks that the page embeds exactly src/data/runs.json's final numbers (window.L13) and that the replay table's cells
//    agree with them.
import {createRequire} from 'module';
import path from 'path';
import fs from 'fs';
const require=createRequire(path.resolve('html_utils/package.json'));
const puppeteer=require('puppeteer');
const here=path.dirname(new URL(import.meta.url).pathname),page_path=path.resolve(here,'../index.html');
const RUNS=JSON.parse(fs.readFileSync(path.resolve(here,'data/runs.json'),'utf8')).runs;
const shots=process.argv[2];if(!shots){console.log('usage: check_page.mjs <shot dir>');process.exit(2)}fs.mkdirSync(shots,{recursive:true});
let fail=0;const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);if(!c)fail++};
const b=await puppeteer.launch({headless:'shell'});
for(const [scheme,width] of [['dark',390],['light',920],['light',1400]]){
  const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&!/kb_index\.json|Failed to load resource/.test(m.text()))errs.push(m.text())});
  await p.emulateMediaFeatures([{name:'prefers-color-scheme',value:scheme},{name:'prefers-reduced-motion',value:'reduce'}]);
  await p.setViewport({width,height:900});await p.goto('file://'+page_path,{waitUntil:'load'});
  await p.evaluate(()=>{try{localStorage.clear()}catch(e){}});
  if(width===1400){ // the lesson's figures before any click
    for(const id of ['l13-stages','l13-curve','l13-plane1','l13-plane2','l13-lrs','l13-plane3','l13-pub','cmCard']){const el=await p.$('#'+id);if(el&&await el.boundingBox()){await el.scrollIntoView();await new Promise(r=>setTimeout(r,250));await el.screenshot({path:path.join(shots,id+'_'+width+'.png')})}}
  }
  const tabs=await p.$$eval('#tabs button',bs=>bs.map(x=>x.dataset.t));let clicks=0;
  for(const t of tabs){
    await p.click('#tabs button[data-t="'+t+'"]');
    const n=await p.evaluate(async t=>{const root=document.getElementById(t);let c=0;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
      for(const s of root.querySelectorAll('select')){const v0=s.value;for(const o of [...s.options]){s.value=o.value;s.dispatchEvent(new Event('change',{bubbles:true}));c++;await sleep(3)}s.value=v0;s.dispatchEvent(new Event('change',{bubbles:true}))}
      for(const r of root.querySelectorAll('input[type=range]')){const v0=r.value;for(const v of [r.min,r.max,(+r.min+ +r.max)/2,v0]){r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));c++}}
      for(const bt of root.querySelectorAll('button')){if(bt.closest('#tabs'))continue;bt.click();c++;await sleep(2)}
      for(const f of root.querySelectorAll('button[aria-label="Next step"]')){for(let i=0;i<60;i++)f.click();c++}
      for(const s of root.querySelectorAll('.seg')){const bs=s.querySelectorAll('button');if(bs.length){bs[0].click();c++}}
      for(const d of root.querySelectorAll('details'))d.open=true;
      return c},t);clicks+=n;
    await new Promise(r=>setTimeout(r,300));
    const bad=await p.evaluate(t=>{const tx=document.getElementById(t).innerText;return (tx.match(/.{0,40}\b(NaN|undefined|Infinity)\b.{0,20}/g)||[]).slice(0,3)},t);
    ok(bad.length===0,scheme+' '+width+' '+t+': no NaN/undefined in text'+(bad.length?' '+JSON.stringify(bad):''));
    const side=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1);
    ok(!side,scheme+' '+width+' '+t+': no sideways scroll');
    if(width===390&&t==='t-read'){for(const id of ['l13-stages','l13-curve','l13-plane3','l13-pub','cmCard']){const el=await p.$('#'+id);if(el&&await el.boundingBox()){await el.scrollIntoView();await el.screenshot({path:path.join(shots,id+'_390.png')})}}}
  }
  const box=await p.$eval('#jsErr',d=>d.hidden?'':d.textContent);
  ok(!box&&!errs.length,scheme+' '+width+': '+clicks+' controls, no script errors'+(errs.length?' '+JSON.stringify(errs.slice(0,3)):'')+(box?' box: '+box:''));
  if(width===920){
    const L=await p.evaluate(()=>window.L13);
    for(const n of Object.keys(RUNS)){const a=RUNS[n].evals.at(-1),e=L.runs[n]&&L.runs[n].evals.at(-1);ok(e&&Math.abs(a.bpb_c4_domains-e.bpb_c4_domains)<1e-9&&Math.abs(a.bpb_german_heldout-e.bpb_german_heldout)<1e-9,'embedded run '+n+' equals runs.json')}
    const cells=await p.$$eval('#l13-rep-t tr',rs=>rs.slice(1).map(r=>[...r.cells].map(c=>c.textContent)));
    const base=RUNS.base&&RUNS.base.evals[0];
    if(base&&RUNS.de_r0_s0){const fc=(RUNS.de_r0_s0.evals.at(-1).bpb_c4_domains-base.bpb_c4_domains);ok(Math.abs(parseFloat(cells[0][1])-fc)<6e-4,'replay table: German 0% forgetting '+cells[0][1]+' = '+fc.toFixed(4))}
  }
  await p.close();
}
await b.close();console.log(fail?'FAILED '+fail:'all ok');process.exit(fail?1:0);
