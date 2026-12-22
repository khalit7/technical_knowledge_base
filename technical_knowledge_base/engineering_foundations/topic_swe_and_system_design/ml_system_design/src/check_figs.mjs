// Lesson 13's Reading figures at 1400, 1120 and 390 px: every step of every stepper; no text leaves its drawing or overlaps another,
// the caption says "Step i of n" and the step list marks the same step. Run from anywhere: node src/check_figs.mjs [folder for montages]
import {createRequire} from 'module';import path from 'path';import {fileURLToPath} from 'url';import fs from 'fs';
const here=path.dirname(fileURLToPath(import.meta.url)),require=createRequire(path.resolve(here,'../../../../../html_utils/package.json')),puppeteer=require('puppeteer');
const out=process.argv[2];if(out)fs.mkdirSync(out,{recursive:true});let bad=0;const fail=s=>{bad++;console.log(s)};
const b=await puppeteer.launch({headless:'shell'});
for(const [w,scheme] of [[1400,'light'],[1120,'light'],[390,'dark']]){const p=await b.newPage();p.on('pageerror',e=>fail(w+' '+e.message));await p.setViewport({width:w,height:900});
  await p.emulateMediaFeatures([{name:'prefers-color-scheme',value:scheme},{name:'prefers-reduced-motion',value:'reduce'}]);
  await p.goto('file://'+here+'/../index.html');await new Promise(r=>setTimeout(r,300));
  const text=await p.evaluate(()=>{window.__T=(el,k)=>{const R=[],svg=el.querySelector('svg'),vb=svg.viewBox.baseVal,ts=[...svg.querySelectorAll('text')].map(t=>({s:t.textContent,b:t.getBBox()}));
      ts.forEach(t=>{if(t.b.x<-1||t.b.y<-1||t.b.x+t.b.width>vb.width+1||t.b.y+t.b.height>vb.height+2)R.push(k+' leaves: '+t.s)});
      ts.forEach((a,x)=>ts.slice(x+1).forEach(c=>{const ox=Math.min(a.b.x+a.b.width,c.b.x+c.b.width)-Math.max(a.b.x,c.b.x),oy=Math.min(a.b.y+a.b.height,c.b.y+c.b.height)-Math.max(a.b.y,c.b.y);if(ox>2&&oy>4)R.push(k+' overlap: '+a.s+' / '+c.s)}));return R};
    return ['cost','bill'].flatMap(k=>__T(document.getElementById('l13-'+k),k))});text.forEach(x=>fail(w+' '+x));
  for(const [k,m] of [['sk'],['lp'],['ro'],['fk'],['pc','before'],['pc','after'],['ld']]){if(m)await p.$eval(`#l13-${k}-seg button[data-m="${m}"]`,x=>x.click());
    const r=await p.evaluate((k,m)=>{const s=document.getElementById('l13-'+k+'-ctl-s'),el=document.getElementById('l13-'+k),R=[],H=[];
      for(let i=0;i<=+s.max;i++){s.value=i;s.dispatchEvent(new Event('input'));R.push(...__T(el,k+' step '+(i+1)));
        const cap=document.getElementById('l13-'+k+'-cap').textContent,li=[...document.querySelectorAll('#sx-'+k+(m?'-'+m:'')+' li')];
        if(!cap.startsWith('Step '+(i+1)+' of '+li.length))R.push(k+' caption/list disagree at '+(i+1)+': '+cap);if(!li[i]||!li[i].classList.contains('on'))R.push(k+' list mark at '+(i+1));H.push(el.innerHTML)}
      return {R,H}},k,m);r.R.forEach(x=>fail(w+' '+x));
    if(out&&w!==1120){await p.evaluate(H=>{const d=document.createElement('div');d.id='mont';d.style.cssText='position:absolute;left:0;top:0;z-index:99999;background:var(--card);display:grid;gap:10px;padding:8px;grid-template-columns:repeat('+(innerWidth>1000?2:1)+',max-content)';d.innerHTML=H.map(h=>'<div style="border:1px solid var(--line)">'+h+'</div>').join('');document.body.appendChild(d)},r.H);
      await (await p.$('#mont')).screenshot({path:`${out}/${k}${m??''}-${w}.png`});await p.evaluate(()=>document.getElementById('mont').remove())}}
  await p.close()}
await b.close();console.log(bad?bad+' problems':'figures OK: 7 steppers and 2 charts at 1400, 1120 and 390 px');process.exit(bad?1:0);
