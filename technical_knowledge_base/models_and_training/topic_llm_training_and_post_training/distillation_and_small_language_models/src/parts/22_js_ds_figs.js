// ---- Reading tab figures of lesson 14 (prefix ds). Data: window.DSL (22_js_ds_0data.js, written by src/make_data.py).
// The shared world figures (LTWD.lossCurves, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.DSL;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const R=D.runs,ACC='var(--acc)',MUTE='var(--mute)',C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',C6='var(--c6)';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const f3=v=>LTWD.fmt(v,3),pc=v=>(100*v).toFixed(v<0.1?1:0)+'%';
const W=el=>Math.max(260,Math.floor(el.clientWidth||340));
const sub=(el,ids)=>{el.innerHTML=ids.map(i=>'<div id="'+i+'"></div>').join('');return ids.map($)};
const SVG=(w,h,b,label)=>'<svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+'" style="display:block;max-width:100%">'+b+'</svg>';
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.mono?' font-family="ui-monospace,Menlo,monospace"':'')+'>'+esc(s)+'</text>'};
const tok=s=>s.replace(/ /g,'·').replace(/\n/g,'\\n');

// horizontal bars from zero, or (o.dots) dots on a value axis that need not start at zero, with its ticks drawn:
// items [{label, v, color, txt, faint, mono, outline}], o {min, max, title, short, lw, dots, ref:{v,label}}
function bars(el,items,o){const w=W(el),narrow=w<460,lw=narrow?Math.min(140,w*0.42):(o.lw||190),rw=54,top=o.title?24:6,rh=narrow?26:28;
  const vs=items.map(i=>i.v),pw=w-lw-rw-6,st0=0.05,mn=o.dots?Math.floor((Math.min(...vs)-0.02)/st0)*st0:(o.min||0),max=o.dots?Math.ceil((Math.max(...vs)+0.02)/st0)*st0:(o.max||Math.max(...vs)),X=v=>lw+pw*(v-mn)/(max-mn);let b='';
  if(o.title)b+=T(0,15,(narrow&&o.short)?o.short:o.title,{fs:12.5,w:600});
  const bot=top+items.length*rh;
  if(o.dots){const st=(max-mn)>0.5?(narrow?0.2:0.1):(max-mn)>0.3?0.1:0.05;for(let t=Math.ceil(mn/st-1e-9)*st;t<=max+1e-9;t+=st){const x=X(t);
    b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top+2)+'" y2="'+bot+'" stroke="var(--line)"/>'+T(x,bot+13,t.toFixed(st<0.1?2:1),{a:'middle',fs:10.5,fill:MUTE})}}
  items.forEach((it,i)=>{const y=top+i*rh,cy=y+rh/2;b+=T(lw-8,cy+4,it.label,{a:'end',fs:12,fill:it.faint?MUTE:'var(--ink)',mono:it.mono});
    if(o.dots){b+='<line x1="'+lw+'" x2="'+X(it.v).toFixed(1)+'" y1="'+cy+'" y2="'+cy+'" stroke="'+(it.color||ACC)+'" stroke-width="2" opacity=".35"/><circle cx="'+X(it.v).toFixed(1)+'" cy="'+cy+'" r="6" fill="'+(it.color||ACC)+'"'+(it.outline?' stroke="var(--ink)" stroke-width="2"':'')+'/>';
      b+=T(X(it.v)+10,cy+4,it.txt||f3(it.v),{fs:12,fill:it.faint?MUTE:'var(--ink)'})}
    else{b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+Math.max(1,X(it.v)-lw).toFixed(1)+'" height="'+(rh-10)+'" rx="3" fill="'+(it.color||ACC)+'" opacity="'+(it.faint?0.35:0.9)+'"'+(it.outline?' stroke="var(--ink)" stroke-width="2"':'')+'/>';
      b+=T(X(it.v)+5,cy+4,it.txt||f3(it.v),{fs:12,fill:it.faint?MUTE:'var(--ink)'})}});
  const H=bot+(o.dots?18:6)+(o.ref?18:0);
  if(o.ref){const x=X(o.ref.v);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-2)+'" y2="'+bot+'" stroke="'+MUTE+'" stroke-dasharray="4 3"/>'+T(Math.min(Math.max(x,60),w-4),H-2,o.ref.label,{a:x>w-120?'end':'middle',fs:11,fill:MUTE})}
  el.innerHTML=SVG(w,H,b,o.title||'bars')}

// grouped distribution rows: one row per token, one thin bar per series. o {tokens, series:[{name, vals, color}], hl (index of the true next token), title}
function dist(el,o){const w=W(el),narrow=w<460,lw=narrow?84:110,rw=46,top=(o.title?24:6)+18,n=o.series.length,bh=12,rh=n*bh+8;
  const pw=w-lw-rw-6,max=o.max||Math.max(...o.series.flatMap(s=>s.vals)),X=v=>lw+pw*v/max;let b='';
  if(o.title)b+=T(0,15,o.title,{fs:12.5,w:600});
  let lx=0;o.series.forEach(s=>{b+='<rect x="'+lx+'" y="'+(top-15)+'" width="11" height="9" rx="2" fill="'+s.color+'"/>'+T(lx+15,top-7,s.name,{fs:11.5});lx+=Math.min(w/n,22+7*s.name.length)});
  o.tokens.forEach((t,i)=>{const y=top+i*rh;const isT=i===o.hl;
    if(isT)b+='<rect x="0" y="'+(y+1)+'" width="'+(w-2)+'" height="'+(rh-2)+'" rx="4" fill="var(--acc)" opacity=".10"/>';
    b+=T(lw-8,y+rh/2+4,t,{a:'end',fs:12,mono:true,w:isT?700:400});
    o.series.forEach((s,j)=>{const v=s.vals[i],yy=y+5+j*bh;b+='<rect x="'+lw+'" y="'+yy+'" width="'+Math.max(1,X(v)-lw).toFixed(1)+'" height="'+(bh-1.5)+'" rx="2" fill="'+s.color+'"/>';
      if(v>=0.01)b+=T(X(v)+4,yy+bh-2.5,pc(v),{fs:10,fill:MUTE})})});
  el.innerHTML=SVG(w,top+o.tokens.length*rh+4,b,o.title||'distribution')}

const P=D.probe,WK=P&&P.worked;
const toks=WK?WK.tokens.map(tok).concat(['rest']):[],hl=WK?WK.token_ids.indexOf(WK.true):-1;

// ---- opening: where pip, robin and owl stand on held-out stories
function f0(){const el=$('ds-f0');if(!el||!R['owl-base'])return;
  const it=[{label:'owl-base, 88M',v:R['owl-base'].heldout,color:C4},{label:'robin-base, 27M',v:D.robin_hl,color:C1},
    {label:'pip, 400M labels',v:R['label-400M'].heldout,color:C2},{label:'pip, 100M labels',v:R['label-100M'].heldout,color:C2}];
  if(R['kd-100M'])it.push({label:'pip, 100M distilled',v:R['kd-100M'].heldout,color:C3});
  bars(el,it,{dots:true,title:'Held-out loss on TinyStories (nats per token)',short:'Held-out loss (nats)'})}

// ---- section 1: the label loss on the same training batches, both pip runs
function f1(){const el=$('ds-f1');if(!el||!R['kd-100M'])return;const [a,b]=sub(el,['ds-f1a','ds-f1b']);
  const pts=n=>R[n].rows.filter(r=>r[0]>=200).map(r=>[r[0]*16384,r[1]]);
  LTWD.draw(a,'lossCurves',{height:250,runs:[{name:'pip on labels',points:pts('label-100M'),color:C2},{name:'pip distilled from owl',points:pts('kd-100M'),color:C3}],
    hlines:[{y:R['owl-base'].heldout,label:'owl-base, held-out '+f3(R['owl-base'].heldout),color:C4}],yRange:[1.2,3.4],
    xLabel:'training tokens (the same batches, in the same order)',yLabel:'loss on the next token (nats)'});
  b.style.marginTop='8px';
  const s=['','-s1','-s2'];bars(b,s.map((x,i)=>({label:'labels, seed '+i,v:R['label-100M'+x].heldout,color:C2})).concat(s.map((x,i)=>({label:'distilled, seed '+i,v:R['kd-100M'+x].heldout,color:C3}))),
    {dots:true,title:'Held-out loss after 100M tokens, three seeds a side',short:'Held-out, three seeds a side'})}

// ---- section 2: owl's distribution at the worked position; and labels against one sample against the whole distribution
function f2(){const el=$('ds-f2');if(!el||!WK)return;const [a,b]=sub(el,['ds-f2a','ds-f2b']);
  const q=WK.rows.owl_T1;
  bars(a,toks.map((t,i)=>({label:t,v:q[i],txt:pc(q[i])+(i===hl?'  (came next)':''),color:i===hl?ACC:C4,outline:i===hl,faint:i===toks.length-1,mono:true})),
    {max:Math.max(...q)*1.25,title:"owl-base's next-token probabilities here",short:"owl-base's probabilities",lw:120});
  b.style.marginTop='10px';
  if(R['sample-100M'])bars(b,[{label:'the labels',v:R['label-100M'].heldout,color:C2},{label:'one draw from owl',v:R['sample-100M'].heldout,color:C5},{label:"owl's whole distribution",v:R['kd-100M'].heldout,color:C3}],
    {dots:true,title:'pip after 100M tokens, trained on ... (held-out loss)',short:'pip trained on ... (held-out)'})}

// ---- section 3: the three distributions at the worked position, and KL to owl
function f3fig(){const el=$('ds-f3');if(!el||!WK)return;const [a,b]=sub(el,['ds-f3a','ds-f3b']);
  dist(a,{tokens:toks,hl,series:[{name:'owl-base',vals:WK.rows.owl_T1,color:C4},{name:'pip on labels',vals:WK.rows['label-100M'],color:C2},{name:'pip distilled',vals:WK.rows['kd-100M'],color:C3}],title:'Three models at the same position'});
  b.style.marginTop='10px';
  bars(b,[{label:'pip on labels',v:R['label-100M'].kl,color:C2},{label:'pip distilled',v:R['kd-100M'].kl,color:C3}],{min:0,max:Math.max(R['label-100M'].kl,R['kd-100M'].kl)*1.15,title:'KL from owl-base to pip, held-out average (nats)',short:'KL from owl to pip (nats)'})}

// ---- section 4: owl at three temperatures; the temperature and mixing runs
function f4(){const el=$('ds-f4');if(!el||!WK)return;const [a,b]=sub(el,['ds-f4a','ds-f4b']);
  dist(a,{tokens:toks,hl,series:[{name:'T = 1',vals:WK.rows.owl_T1,color:C4},{name:'T = 2',vals:WK.rows.owl_T2,color:C1},{name:'T = 4',vals:WK.rows.owl_T4,color:C6}],title:"owl-base's distribution softened"});
  b.style.marginTop='10px';const it=[];
  const add=(n,l,c)=>{if(R[n])it.push({label:l,v:R[n].heldout,color:c})};
  add('label-100M','labels (α = 0)',C2);add('kd-100M-a0.1','α = 0.1, T = 1',C5);add('kd-100M-a0.5','α = 0.5, T = 1',C5);add('kd-100M','α = 1, T = 1',C3);add('kd-100M-T2','α = 1, T = 2',C1);add('kd-100M-T4','α = 1, T = 4',C6);
  bars(b,it,{dots:true,title:'pip after 100M tokens (held-out loss)',short:'pip, 100M tokens (held-out)'})}

// ---- section 5: one of owl's own stories; labels, owl's stories, owl's distributions at 25M tokens
function f5(){const el=$('ds-f5');if(!el||!D.samples||!R['seq-25M'])return;const [a,b]=sub(el,['ds-f5a','ds-f5b']);
  const s=D.samples.first_stories[0];a.innerHTML='<div class="ds-q" style="font-size:14px"><b style="font-family:ui-sans-serif,system-ui">owl-base, temperature 1, its first story:</b> '+esc(s.length>520?s.slice(0,520)+' …':s)+'</div>';
  bars(b,[{label:'TinyStories labels',v:R['label-25M'].heldout,color:C2},{label:"owl's stories",v:R['seq-25M'].heldout,color:C5},{label:"owl's distributions",v:R['kd-25M'].heldout,color:C3}],
    {dots:true,title:'pip after 25M tokens, trained on ... (held-out loss)',short:'pip, 25M tokens (held-out)'})}

// ---- section 6: held-out loss against training tokens; and three teachers
function f6(){const el=$('ds-f6');if(!el||!R['kd-400M'])return;const [a,b]=sub(el,['ds-f6a','ds-f6b']);
  const p=s=>['25M','100M','400M'].map(t=>[R[s+'-'+t].tokens,R[s+'-'+t].heldout]);
  LTWD.draw(a,'lossCurves',{height:250,logX:true,runs:[{name:'pip on labels',points:p('label'),color:C2},{name:'pip distilled',points:p('kd'),color:C3}],xRange:[2e7,5e8],hlines:[{y:R['owl-base'].heldout,label:'owl-base '+f3(R['owl-base'].heldout),color:C4}],yRange:[1.2,2.45],xLabel:'training tokens (log scale; three runs each)',yLabel:'held-out loss (nats)'});
  b.style.marginTop='8px';const it=[];
  const add=(n,l,c)=>{if(R[n])it.push({label:l,v:R[n].heldout,color:c})};
  add('label-100M','no teacher (labels)',C2);add('kd-100M-owl3e16','owl, 57M tokens ('+f3(D.teachers.owl3e16)+')',C5);add('kd-100M-robin','robin-base ('+f3(D.robin_hl)+')',C1);add('kd-100M','owl-base ('+f3(R['owl-base'].heldout)+')',C3);
  bars(b,it,{dots:true,title:'pip after 100M tokens, by teacher (teacher\u2019s own loss)',short:'pip, 100M tokens, by teacher',lw:210})}

// ---- summary: the pipeline, distillation lit
function fs(){const el=$('ds-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'distil'})}

const all=()=>{[f0,f1,f2,f3fig,f4,f5,f6,fs].forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}})};
RD.onRender(all);RD.onResize(all);all();
})();
// ---- Advanced A12: every run's settings and results, from the logs
(function(){const D=window.DSL,el=document.getElementById('ds-runs');if(!D||!el)return;const f=(v,d)=>v==null?'':LTWD.fmt(v,d===undefined?3:d);
  const rows=Object.entries(D.runs).sort((a,b)=>(a[0]==='owl-base'?-1:b[0]==='owl-base'?1:a[1].tokens-b[1].tokens||a[0].localeCompare(b[0])));
  let h='<table class="dl-t"><tr><th>Run</th><th class="n">Tokens</th><th>Target</th><th class="n">T</th><th class="n">α</th><th class="n">Seed</th><th class="n">Held-out</th><th class="n">KL to owl</th><th class="n">Seconds</th></tr>';
  for(const [n,r] of rows){const tgt=n==='owl-base'?'labels (owl itself)':r.data==='seq'?"labels on owl's stories":!r.teacher?'labels':(r.target==='sample'?'one draw from ':'distribution of ')+(r.teacher_name||'owl-base')+(r.topk?', top '+r.topk:'');
    h+='<tr><td><code>'+n+'</code></td><td class="n">'+LTWD.big(r.tokens)+'</td><td>'+tgt+'</td><td class="n">'+(r.teacher&&r.target!=='sample'?f(r.temp,0):'')+'</td><td class="n">'+(r.teacher&&r.target!=='sample'?f(r.alpha,1):'')+'</td><td class="n">'+r.seed+'</td><td class="n">'+f(r.heldout,4)+'</td><td class="n">'+f(r.kl,4)+'</td><td class="n">'+Math.round(r.wall_s)+'</td></tr>'}
  el.innerHTML=h+'</table>'})();
