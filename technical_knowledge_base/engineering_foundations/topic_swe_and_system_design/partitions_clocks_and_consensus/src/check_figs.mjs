// Every Reading stepper at every step, and the two widgets: node src/check_figs.mjs [folder for montages].
// Checks at 1400 light and 390 dark: no text leaves its figure, no two texts overlap, caption and list agree on the step, both
// fencing modes, the ring's numbers against runs/l10_ring.json, the clocks widget against lab/clocks_def.py's history.
import puppeteer from '../../../../../html_utils/node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js';
import path from 'node:path'; import fs from 'node:fs'; import {execSync} from 'node:child_process';
const here=path.dirname(new URL(import.meta.url).pathname),out=process.argv[2];let bad=0;const fail=m=>{bad++;console.log('FAIL',m)};
const b=await puppeteer.launch({headless:'shell',args:['--no-sandbox']});
const ring=JSON.parse(fs.readFileSync(here+'/runs/l10_ring.json'));
for(const [w,sch] of [[1400,'light'],[1120,'light'],[390,'dark']]){
  const p=await b.newPage();p.on('pageerror',e=>fail(w+' '+e.message));await p.setViewport({width:w,height:900});await p.emulateMediaFeatures([{name:'prefers-color-scheme',value:sch}]);
  await p.goto('file://'+here+'/../index.html');await new Promise(r=>setTimeout(r,300));
  const runs=[['sh'],['rg'],['sk'],['lc'],['vc'],['mj'],['el'],['lg'],['fn',0],['fn',1]];
  for(const [k,m] of runs){
    if(m!=null)await p.$eval(`#l10-${k}-seg button[data-m="${m}"]`,x=>x.click());
    const r=await p.evaluate((k,m)=>{const s=document.getElementById('l10-'+k+'-ctl-s'),el=document.getElementById('l10-'+k),R=[],H=[];
      for(let i=0;i<=+s.max;i++){s.value=i;s.dispatchEvent(new Event('input'));const svg=el.querySelector('svg'),vb=svg.viewBox.baseVal;
        const ts=[...svg.querySelectorAll('text')].map(t=>({s:t.textContent,b:t.getBBox()}));
        ts.forEach(t=>{if(t.b.x<-1||t.b.y<-1||t.b.x+t.b.width>vb.width+1||t.b.y+t.b.height>vb.height+2)R.push(k+' step '+(i+1)+' leaves: '+t.s)});
        ts.forEach((a,x)=>ts.slice(x+1).forEach(c=>{const ox=Math.min(a.b.x+a.b.width,c.b.x+c.b.width)-Math.max(a.b.x,c.b.x),oy=Math.min(a.b.y+a.b.height,c.b.y+c.b.height)-Math.max(a.b.y,c.b.y);if(ox>2&&oy>4)R.push(k+' step '+(i+1)+' overlap: '+a.s+' / '+c.s)}));
        const cap=document.getElementById('l10-'+k+'-cap').textContent,li=[...document.querySelectorAll('#sx-'+k+(m!=null?'-'+m:'')+' li')];
        if(!cap.startsWith('Step '+(i+1)+' of '+li.length))R.push(k+' caption/list disagree at '+(i+1)+': '+cap);if(!li[i]||!li[i].classList.contains('on'))R.push(k+' list mark at '+(i+1));
        H.push(el.innerHTML)}
      return {R,H}},k,m);
    r.R.forEach(x=>fail(w+' '+x));
    if(out){await p.evaluate(H=>{const d=document.createElement('div');d.id='mont';d.style.cssText='position:absolute;left:0;top:0;z-index:99999;background:var(--card);display:grid;gap:10px;padding:8px;grid-template-columns:repeat('+(innerWidth>1000?2:1)+',max-content)';d.innerHTML=H.map(h=>'<div style="border:1px solid var(--line)">'+h+'</div>').join('');document.body.appendChild(d)},r.H);
      await (await p.$('#mont')).screenshot({path:`${out}/${k}${m??''}-${w}.png`});await p.evaluate(()=>document.getElementById('mont').remove())}
  }
  // the ring widget
  for(const mode of ['mod','ring'])for(const [n,v] of [[4,3],[4,0],[2,0],[10,5]]){await p.$eval(`#rd-ring-seg button[data-m="${mode}"]`,x=>x.click());
    const t=await p.evaluate((n,v)=>{for(const [i,x] of [['rd-ring-n',n],['rd-ring-v',v]]){const e=document.getElementById(i);e.value=x;e.dispatchEvent(new Event('input'))}return document.getElementById('rd-ring-out').textContent},n,v);
    const e=ring[mode==='mod'?`mod_${n}`:`ring_${n}_${[1,4,16,64,128,256][v]}`];if(!t.includes(e.moved.toLocaleString('en-US')+' of 10,000')||!t.includes('×'+e.imb.toFixed(2)))fail(`ring ${mode} ${n} ${v}: ${t}`)}
  // the clocks widget: recomputed in Python from clocks_def.py
  const js=await p.evaluate(()=>({L:DSF_CLK.C.L,V:DSF_CLK.C.V}));
  const py=JSON.parse(execSync(`python3 -B -c "
import json,sys
sys.path.insert(0,'${here}/lab')
from clocks_def import P,MSG
src={b:a for a,b in MSG};N=list(P);L={};V={}
def f(p,i):
    e=P[p][i]
    if e in L: return e
    l=0;v=[0]*len(N)
    for q in ([f(p,i-1)] if i else [])+([f(next(x for x in P if src[e] in P[x]),next(P[x].index(src[e]) for x in P if src[e] in P[x]))] if e in src else []):
        l=max(l,L[q]);v=[max(a,b) for a,b in zip(v,V[q])]
    L[e]=l+1;v[N.index(p)]+=1;V[e]=v;return e
for p in P:
    for i in range(len(P[p])): f(p,i)
print(json.dumps({'L':L,'V':V}))"`).toString());
  for(const e in py.L)if(py.L[e]!==js.L[e]||String(py.V[e])!==String(js.V[e]))fail('clock '+e);
  if(Object.keys(py.L).length!==10)fail('clock count');
  await p.close()}
await b.close();console.log(bad?bad+' problems':'figures OK: 10 steppers, ring and clocks widgets, at 1400, 1120 and 390 px');process.exit(bad?1:0);
