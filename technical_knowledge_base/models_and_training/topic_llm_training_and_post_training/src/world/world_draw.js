// ---- LTWD: SVG and HTML drawings of the LLM training course's running world (src/world/README.md). ----
// Five figures every lesson reuses: lossCurves, tokenStrip, sampleCard, ladder, pipeline. No network, no libraries.
// Colours come from the page theme's CSS variables (--ink, --mute, --line, --card, --soft, --acc, --acc2, --good, --bad,
// --c1..--c6), so light and dark both work. Every function takes o.width (px) and fits it: at 390 px nothing scrolls sideways.
// LTWD.draw(el, kind, o) draws at the element's measured width; redraw on resize.
// The word rule (wordsUsed) is the same rule as common.py's words_used; check_draw.mjs checks the two agree.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const PAL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
function style(){if(typeof document==='undefined'||document.getElementById('ltwd-style'))return;const st=document.createElement('style');st.id='ltwd-style';
  st.textContent='.ltwd text{font-family:inherit}.ltwd .halo{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}'+
  '.ltwd-strip{display:flex;flex-wrap:wrap;gap:3px 2px;line-height:1.2;font-variant-numeric:tabular-nums}'+
  '.ltwd-tok{display:inline-flex;flex-direction:column;align-items:center;border-radius:4px;padding:2px 3px 1px;border:1px solid var(--line);min-width:14px}'+
  '.ltwd-tok b{font-weight:500;white-space:pre;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;color:var(--ink)}'+
  '.ltwd-tok i{font-style:normal;font-size:10.5px;color:var(--mute)}'+
  '.ltwd-tok.sp{border-style:dashed;border-color:var(--acc)}.ltwd-tok.sp b{color:var(--acc);font-weight:600}'+
  '.ltwd-tok.hl{outline:2px solid var(--acc);outline-offset:1px}'+
  '.ltwd-card{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:10px 12px;font-size:14.5px;line-height:1.55;overflow-wrap:anywhere}'+
  '.ltwd-card .hd{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline;margin-bottom:6px;font-size:12.5px;color:var(--mute)}'+
  '.ltwd-card .pr{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px;color:var(--ink);background:var(--soft);border-radius:5px;padding:1px 6px}'+
  '.ltwd-card .tx{white-space:pre-wrap}'+
  '.ltwd-card mark.u{background:color-mix(in srgb,var(--good) 26%,transparent);color:inherit;border-radius:3px;padding:0 2px;font-weight:600}'+
  '.ltwd-card .chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;font-size:12.5px}'+
  '.ltwd-card .chip{border-radius:999px;padding:1px 9px;border:1px solid var(--line)}'+
  '.ltwd-card .chip.ok{border-color:var(--good);color:var(--good)}.ltwd-card .chip.no{border-color:var(--bad);color:var(--bad);border-style:dashed}'+
  '.ltwd-card .ft{margin-top:6px;font-size:12.5px;color:var(--mute)}';
  (document.head||document.documentElement).appendChild(st)}
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,body,label)=>'<svg class="ltwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+body+'</svg>';

// numbers as a reader wants them: a true minus sign, k and M for big counts
function fmt(v,d){if(!isFinite(v))return String(v);d=d===undefined?2:d;const s=Math.abs(v-Math.round(v))<1e-9&&Math.abs(v)<1e4?String(Math.round(v)):v.toFixed(d);return s.replace(/^-/,'−')}
function big(v){const a=Math.abs(v);if(a>=1e9)return fmt(v/1e9,a>=1e10?0:1)+'B';if(a>=1e6)return fmt(v/1e6,a>=1e7?0:1)+'M';if(a>=1e3)return fmt(v/1e3,a>=1e4?0:1)+'k';return fmt(v,a<1?2:0)}

// ------------------------------------------------------------------ the word rule (same as common.py)
function forms(w){const f=new Set([w,w+'s',w+'es',w+'ed',w+'d',w+'ing',w+'er',w+'est',w+'ly',w+"'s"]);
  if(w.endsWith('e'))f.add(w.slice(0,-1)+'ing');
  if(w.endsWith('y')&&w.length>2)for(const s of ['ied','ies','ier','iest','ily'])f.add(w.slice(0,-1)+s);
  const V='aeiou';if(w.length>=3&&!'aeiouwxy'.includes(w[w.length-1])&&V.includes(w[w.length-2])&&!V.includes(w[w.length-3]))for(const s of ['ed','ing','er','est','y'])f.add(w+w[w.length-1]+s);
  return f}
function wordList(text){return (text.toLowerCase().match(/[a-z']+/g)||[])}
function wordsUsed(words,text){const seen=new Set(wordList(text));for(const s of [...seen])if(s.endsWith("'s"))seen.add(s.slice(0,-2));
  return words.map(w=>{for(const f of forms(w.toLowerCase()))if(seen.has(f))return true;return false})}

// ------------------------------------------------------------------ nice axis ticks
function ticks(lo,hi,n){const span=hi-lo||1,step0=span/n,mag=Math.pow(10,Math.floor(Math.log10(step0))),err=step0/mag;
  const step=(err>=7.5?10:err>=3.5?5:err>=1.5?2:1)*mag,out=[];for(let v=Math.ceil(lo/step)*step;v<=hi+step*1e-9;v+=step)out.push(+v.toFixed(12));return out}
function logTicks(lo,hi){const out=[];for(let e=Math.floor(Math.log10(lo));e<=Math.ceil(Math.log10(hi));e++)for(const m of [1,2,5]){const v=m*Math.pow(10,e);if(v>=lo*0.999&&v<=hi*1.001)out.push(v)}return out}

// ------------------------------------------------------------------ 1. loss curves
// o: {width, height, runs:[{name, points:[[x,y],...], color, dash, width}], logX, logY, xLabel, yLabel, xFmt (fn), yFmt,
//     xRange:[lo,hi], yRange:[lo,hi], hlines:[{y, label, color}], vlines:[{x, label}], legend (default true), title (aria)}
function lossCurves(o){o=o||{};style();const W=o.width||600,narrow=W<480,H=o.height||Math.round(Math.max(220,Math.min(360,W*0.58)));
  const runs=o.runs||[];let xs=[],ys=[];for(const r of runs)for(const p of r.points){xs.push(p[0]);ys.push(p[1])}
  for(const h of o.hlines||[])ys.push(h.y);
  let [x0,x1]=o.xRange||[Math.min(...xs),Math.max(...xs)],[y0,y1]=o.yRange||[Math.min(...ys),Math.max(...ys)];
  if(!o.yRange&&!o.logY){const pad=(y1-y0)*0.06||0.1;y0-=pad;y1+=pad}
  if(o.logX&&x0<=0)x0=Math.min(...xs.filter(v=>v>0));
  const fx=o.logX?Math.log10:(v=>v),fy=o.logY?Math.log10:(v=>v);
  const legendRows=o.legend===false?0:(narrow?Math.ceil(runs.length/2):Math.ceil(runs.length/4));
  const L=narrow?44:52,R=12,Tp=10+legendRows*18,B=o.xLabel?44:28,pw=W-L-R,ph=H-Tp-B;
  const X=v=>L+(fx(v)-fx(x0))/((fx(x1)-fx(x0))||1)*pw,Y=v=>Tp+ph-(fy(v)-fy(y0))/((fy(y1)-fy(y0))||1)*ph;
  const xf=o.xFmt||big,yf=o.yFmt||(v=>fmt(v,Math.abs(y1-y0)<0.5?2:1));let b='';
  const xt=o.logX?logTicks(x0,x1):ticks(x0,x1,narrow?4:6),yt=o.logY?logTicks(y0,y1):ticks(y0,y1,5);
  for(const v of yt){const y=Y(v);if(y<Tp-1||y>Tp+ph+1)continue;b+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--line)"/>'+T(L-6,y+4,yf(v),{a:'end',fs:11,fill:'var(--mute)'})}
  for(const v of xt){const x=X(v);if(x<L-1||x>L+pw+1)continue;b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+Tp+'" y2="'+(Tp+ph)+'" stroke="var(--line)" stroke-opacity=".6"/>'+T(x,Tp+ph+16,xf(v),{a:'middle',fs:11,fill:'var(--mute)'})}
  b+='<rect x="'+L+'" y="'+Tp+'" width="'+pw+'" height="'+ph+'" fill="none" stroke="var(--line)"/>';
  if(o.xLabel)b+=T(L+pw/2,H-8,o.xLabel,{a:'middle',fs:12,fill:'var(--mute)'});
  if(o.yLabel)b+=T(12,Tp+ph/2,o.yLabel,{a:'middle',fs:12,fill:'var(--mute)',rot:-90});
  for(const h of o.hlines||[]){const y=Y(h.y);b+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="'+(h.color||'var(--mute)')+'" stroke-dasharray="4 4"/>';
    if(h.label)b+=T(L+pw-4,y-4,h.label,{a:'end',fs:11,fill:h.color||'var(--mute)',cls:'halo'})}
  for(const v of o.vlines||[]){const x=X(v.x);b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+Tp+'" y2="'+(Tp+ph)+'" stroke="var(--mute)" stroke-dasharray="3 4"/>';if(v.label)b+=T(x+4,Tp+13,v.label,{fs:11,fill:'var(--mute)',cls:'halo'})}
  b+='<clipPath id="ltwd-clip-'+W+'-'+H+'-'+Tp+'-'+B+'"><rect x="'+L+'" y="'+Tp+'" width="'+pw+'" height="'+ph+'"/></clipPath><g clip-path="url(#ltwd-clip-'+W+'-'+H+'-'+Tp+'-'+B+')">';
  runs.forEach((r,i)=>{const col=r.color||PAL[i%PAL.length],pts=r.points.filter(p=>!(o.logX&&p[0]<=0)&&!(o.logY&&p[1]<=0));if(!pts.length)return;
    if(r.dots)for(const p of pts)b+='<circle cx="'+r1(X(p[0]))+'" cy="'+r1(Y(p[1]))+'" r="3" fill="'+col+'"/>';
    else b+='<path d="'+pts.map((p,j)=>(j?'L':'M')+r1(X(p[0]))+' '+r1(Y(p[1]))).join('')+'" fill="none" stroke="'+col+'" stroke-width="'+(r.width||2)+'"'+(r.dash?' stroke-dasharray="'+r.dash+'"':'')+' stroke-linejoin="round"/>'});
  b+='</g>';
  if(legendRows){const per=narrow?2:4,cw=(W-L)/per;runs.forEach((r,i)=>{const x=L+(i%per)*cw,y=4+Math.floor(i/per)*18,col=r.color||PAL[i%PAL.length];
    b+='<line x1="'+r1(x)+'" x2="'+r1(x+16)+'" y1="'+(y+8)+'" y2="'+(y+8)+'" stroke="'+col+'" stroke-width="3"'+(r.dash?' stroke-dasharray="'+r.dash+'"':'')+'/>'+T(x+21,y+12,r.name,{fs:12})})}
  return svg(W,H,b,o.title||('Loss curves: '+runs.map(r=>r.name).join(', ')))}

// ------------------------------------------------------------------ 2. token strip
// o: {tokens:[{t:'text piece', id:123}], ids (default true), hl:[indices to outline], max (cut after n, with a count)}
// Pieces come from Python (common.encode / tokenizer), never re-tokenised in the browser. Special tokens (ids 0 and 4096+)
// are drawn dashed in the accent colour. Spaces show as a middle dot, newlines as a return arrow, so every piece is visible.
function tokenStrip(o){o=o||{};style();const toks=o.tokens||[],n=o.max?Math.min(o.max,toks.length):toks.length;let h='<div class="ltwd-strip" role="list">';
  for(let i=0;i<n;i++){const k=toks[i],sp=k.id===0||k.id>=4096,col=sp?'':' style="background:color-mix(in srgb,'+PAL[i%PAL.length]+' 15%,var(--card))"';
    const shown=sp?k.t:k.t.replace(/ /g,'·').replace(/\n/g,'↵');
    h+='<span role="listitem" class="ltwd-tok'+(sp?' sp':'')+(o.hl&&o.hl.includes(i)?' hl':'')+'"'+col+' title="id '+k.id+'"><b>'+esc(shown)+'</b>'+(o.ids===false?'':'<i>'+k.id+'</i>')+'</span>'}
  if(n<toks.length)h+='<span class="ltwd-tok" style="border-style:dotted"><b>…</b><i>+'+(toks.length-n)+'</i></span>';
  return h+'</div>'}

// ------------------------------------------------------------------ 3. sample card
// o: {model ('robin-sft'), prompt ('Words: dog, ball, happy'), words:['dog','ball','happy'], text, seed, note, maxChars}
// Each use of a required word (any form the rule accepts) is highlighted; chips under the text say used or missing.
function sampleCard(o){o=o||{};style();const words=o.words||[],used=wordsUsed(words,o.text||'');let text=o.text||'',cut='';
  if(o.maxChars&&text.length>o.maxChars){cut=' … ('+(text.length-o.maxChars)+' more characters)';text=text.slice(0,o.maxChars)}
  const fs=words.map(w=>forms(w.toLowerCase()));
  const body=esc(text).replace(/[A-Za-z']+/g,m=>{const l=m.toLowerCase(),l2=l.endsWith("'s")?l.slice(0,-2):l;return fs.some(f=>f.has(l)||f.has(l2))?'<mark class="u">'+m+'</mark>':m});
  let h='<div class="ltwd-card"><div class="hd">'+(o.model?'<b style="color:var(--ink)">'+esc(o.model)+'</b>':'')+(o.prompt?'<span class="pr">'+esc(o.prompt)+'</span>':'')+(o.seed!==undefined?'<span>seed '+esc(o.seed)+'</span>':'')+'</div>';
  h+='<div class="tx">'+body+esc(cut)+'</div>';
  if(words.length){const k=used.filter(Boolean).length;h+='<div class="chips">'+words.map((w,i)=>'<span class="chip '+(used[i]?'ok':'no')+'">'+(used[i]?'✓ ':'✗ ')+esc(w)+'</span>').join('')+
    '<span class="chip" style="border:none;color:var(--mute)">'+k+' of '+words.length+(k===words.length?': all three':'')+'</span></div>'}
  if(o.note)h+='<div class="ft">'+esc(o.note)+'</div>';
  return h+'</div>'}

// ------------------------------------------------------------------ 4. the size ladder
// o: {width, sizes:[{name, params, d_model, n_layer}], hl:'robin', log (default true), roles:{robin:'main model', ...}}
const LADDER=[{name:'pip',params:1352832,d_model:128,n_layer:4},{name:'wren',params:5852416,d_model:256,n_layer:6},
  {name:'finch',params:15858048,d_model:384,n_layer:8},{name:'robin',params:27435520,d_model:512,n_layer:8},
  {name:'owl',params:88345344,d_model:768,n_layer:12},{name:'heron',params:205882368,d_model:1024,n_layer:16}];
const ROLES={pip:'distillation student',wren:'one step, many runs',finch:'scaling',robin:'the main model',owl:'distillation teacher',heron:'memory and sharding'};
function ladder(o){o=o||{};style();const W=o.width||600,sz=o.sizes||LADDER,roles=o.roles||ROLES,narrow=W<520,log=o.log!==false;
  const rowH=narrow?46:34,Tp=6,H=Tp+sz.length*rowH+(log?26:8),nameW=narrow?52:60,numW=narrow?52:64,barX=nameW+numW,barW=W-barX-(narrow?8:250);
  const mx=Math.max(...sz.map(s=>s.params)),mn=Math.min(...sz.map(s=>s.params));
  const len=p=>log?Math.max(6,barW*(Math.log10(p)-Math.log10(mn/3))/(Math.log10(mx)-Math.log10(mn/3))):Math.max(3,barW*p/mx);let b='';
  sz.forEach((s,i)=>{const y=Tp+i*rowH,hl=o.hl===s.name,bh=narrow?16:18;
    b+=T(0,y+bh-4,s.name,{fs:13,w:hl?700:500,fill:hl?'var(--acc)':'var(--ink)'})+T(nameW+numW-8,y+bh-4,big(s.params),{a:'end',fs:12,fill:'var(--mute)'});
    b+='<rect x="'+barX+'" y="'+y+'" width="'+r1(len(s.params))+'" height="'+bh+'" rx="3" fill="'+(hl?'var(--acc)':'var(--c1)')+'" fill-opacity="'+(hl?0.85:0.35)+'"/>';
    const lab=(s.d_model?s.d_model+' wide, '+s.n_layer+' layers':'')+(roles[s.name]?(s.d_model?' · ':'')+roles[s.name]:'');
    if(narrow)b+=T(barX,y+bh+14,lab,{fs:11,fill:'var(--mute)'});else b+=T(barX+len(s.params)+8,y+bh-4,lab,{fs:11.5,fill:'var(--mute)'})});
  if(log)b+=T(narrow?0:barX,H-8,narrow?'bar length: parameters, log scale':'bar length: parameters, log scale (each step right is about 3x)',{fs:11,fill:'var(--mute)'});
  return svg(W,H,b,'The size ladder: '+sz.map(s=>s.name+' '+big(s.params)).join(', '))}

// ------------------------------------------------------------------ 5. the pipeline
// o: {width, hl:'sft' | ['sft','dpo'] (stage ids: pretrain sft pref rl lora quant distil), checkpoints (default true)}
// Row 1: the training stages, each producing a checkpoint; row 2: making the trained model cheaper.
const STAGES=[{id:'pretrain',name:'Pretrain',sub:'robin-base',note:'next token, ~486M tokens'},{id:'sft',name:'SFT',sub:'robin-sft',note:'answers, graded on the answer'},
  {id:'pref',name:'Preference',sub:'robin-dpo',note:'this one is better'},{id:'rl',name:'RL',sub:'robin-grpo',note:'sample, check, reinforce'}];
const CHEAP=[{id:'lora',name:'LoRA',note:'train a small change'},{id:'quant',name:'Quantize',note:'fewer bits per weight'},{id:'distil',name:'Distil',note:'a big model teaches a small one'}];
function pipeline(o){o=o||{};style();const W=o.width||640,narrow=W<560,hl=new Set([].concat(o.hl||[])),ck=o.checkpoints!==false;
  const gap=narrow?12:22,bw=(W-2-3*gap)/4,bh=ck?(narrow?62:56):40,y1=6;let b='';
  const box=(x,y,w,h,s,on)=>{b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="9" fill="'+(on?'var(--acc2)':'var(--soft)')+'" stroke="'+(on?'var(--acc)':'var(--line)')+'" stroke-width="'+(on?2:1)+'"/>';
    b+=T(x+w/2,y+18,s.name,{a:'middle',fs:narrow?12.5:13.5,w:700,fill:on?'var(--acc)':'var(--ink)'});
    if(s.sub&&ck)b+=T(x+w/2,y+35,s.sub,{a:'middle',fs:11,fill:'var(--ink)'});
    if(!narrow&&s.note&&ck)b+=T(x+w/2,y+50,s.note.length*5.6>w-6?s.note.slice(0,Math.floor((w-14)/5.6))+'…':s.note,{a:'middle',fs:10.5,fill:'var(--mute)'});
    if(narrow&&s.note&&ck&&!s.sub)b+=''};
  const arrow=(xa,xb,y)=>{b+='<line x1="'+r1(xa+2)+'" x2="'+r1(xb-5)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--mute)" stroke-width="1.6"/><path d="M'+r1(xb-1)+' '+r1(y)+'l-6 -4v8z" fill="var(--mute)"/>'};
  STAGES.forEach((s,i)=>{const x=1+i*(bw+gap);box(x,y1,bw,bh,s,hl.has(s.id));if(i<3)arrow(x+bw,x+bw+gap,y1+bh/2)});
  // row 2: make it cheaper, fed by the finished model
  const y2=y1+bh+(narrow?38:40),cw=narrow?(W-2-2*gap)/3:Math.min(bw*1.05,(W-2-2*gap)/3),cx0=W-1-3*cw-2*gap,ch=narrow?40:46;
  const rx=1+3*(bw+gap)+bw/2;b+='<path d="M'+r1(rx)+' '+r1(y1+bh)+'V'+r1(y2-16)+'" stroke="var(--mute)" stroke-width="1.6" fill="none"/>';
  b+='<path d="M'+r1(cx0+cw/2)+' '+r1(y2-16)+'H'+r1(cx0+2.5*cw+2*gap)+'" stroke="var(--mute)" stroke-width="1.6" fill="none"/>';
  for(let i=0;i<3;i++){const x=cx0+i*(cw+gap)+cw/2;b+='<path d="M'+r1(x)+' '+r1(y2-16)+'V'+r1(y2-5)+'" stroke="var(--mute)" stroke-width="1.6"/><path d="M'+r1(x)+' '+r1(y2-1)+'l-4 -6h8z" fill="var(--mute)"/>'}
  b+=T(narrow?1:cx0-10,y2-(narrow?22:21),'then make it cheaper',{a:narrow?'start':'end',fs:11.5,fill:'var(--mute)'});
  CHEAP.forEach((s,i)=>{const x=cx0+i*(cw+gap),on=hl.has(s.id);b+='<rect x="'+r1(x)+'" y="'+r1(y2)+'" width="'+r1(cw)+'" height="'+ch+'" rx="9" fill="'+(on?'var(--acc2)':'var(--card)')+'" stroke="'+(on?'var(--acc)':'var(--line)')+'" stroke-width="'+(on?2:1)+'" stroke-dasharray="'+(on?'':'5 4')+'"/>';
    b+=T(x+cw/2,y2+18,s.name,{a:'middle',fs:narrow?12.5:13,w:700,fill:on?'var(--acc)':'var(--ink)'});
    b+=T(x+cw/2,y2+34,narrow?'':s.note,{a:'middle',fs:10.5,fill:'var(--mute)'})});
  const H=y2+ch+4;
  return svg(W,H,b,'The pipeline: pretrain, SFT, preference, RL, then LoRA, quantize, distil'+(hl.size?'; highlighted: '+[...hl].join(', '):''))}

// draw into an element at its measured width: LTWD.draw(el, 'lossCurves'|'tokenStrip'|'sampleCard'|'ladder'|'pipeline', o)
function draw(el,kind,o){if(!el)return;const w=Math.max(260,Math.floor(el.clientWidth||Math.min(860,(typeof innerWidth!=='undefined'?innerWidth:400)-40)));
  const f={lossCurves,tokenStrip,sampleCard,ladder,pipeline}[kind];el.innerHTML=f(Object.assign({width:w},o||{}))}

root.LTWD={lossCurves,tokenStrip,sampleCard,ladder,pipeline,draw,wordsUsed,forms,fmt,big,LADDER,STAGES,CHEAP};
})(typeof window!=='undefined'?window:globalThis);
