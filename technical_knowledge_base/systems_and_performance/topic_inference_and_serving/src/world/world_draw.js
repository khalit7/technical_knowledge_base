// ---- INFWD: SVG and HTML drawings of the inference course's running world, the desk (src/world/README.md). ----
// Five figures every lesson reuses: requestTimeline, latencyLoad, kvGrid, tokenGaps, deskCard.
// No network, no libraries. Colours come from the page theme's CSS variables (--ink, --mute, --line, --card, --soft, --acc,
// --acc2, --good, --bad, --c1..--c6), so light and dark both work. Every function takes o.width (px) and fits it: at 390 px
// nothing scrolls sideways. INFWD.draw(el, kind, o) draws at the element's measured width; redraw on resize.
// Data: figdata.js (window.INFW_FIG, written by build_numbers.py from the run files) for the desk's measured numbers.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const PAL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
function style(){if(typeof document==='undefined'||document.getElementById('infwd-style'))return;const st=document.createElement('style');st.id='infwd-style';
  st.textContent='.infwd text{font-family:inherit}.infwd .halo{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}'+
  '.infwd-card{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:10px 12px;font-size:13.5px;line-height:1.45;max-width:100%;box-sizing:border-box}'+
  '.infwd-card .hd{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;margin-bottom:6px}'+
  '.infwd-card .hd b{font-size:15px}.infwd-card .hd span{font-size:12px;color:var(--mute)}'+
  '.infwd-card .gr{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:6px 14px}'+
  '.infwd-card .it{display:flex;flex-direction:column;min-width:0}.infwd-card .it i{font-style:normal;font-size:11.5px;color:var(--mute)}'+
  '.infwd-card .it em{font-style:normal;font-variant-numeric:tabular-nums;font-weight:600;color:var(--ink);overflow-wrap:anywhere}'+
  '.infwd-card .it small{font-size:11.5px;color:var(--mute)}.infwd-card .ft{margin-top:6px;font-size:11.5px;color:var(--mute)}';
  (document.head||document.documentElement).appendChild(st)}
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,body,label)=>'<svg class="infwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+body+'</svg>';
const tw=(s,fs)=>String(s).length*(fs||12)*0.56;   // rough text width (px) for layout decisions
function fmt(v,d){if(v==null||!isFinite(v))return String(v);if(d===undefined&&Math.abs(v-Math.round(v))<1e-9&&Math.abs(v)<1e4)return String(Math.round(v)).replace(/^-/,'−');d=d===undefined?(Math.abs(v)>=100?0:Math.abs(v)>=10?1:2):d;let s=v.toFixed(d);if(Math.abs(v)>=1e4||(Math.abs(v)>=1000&&d===0))s=Math.round(v).toLocaleString('en-US');return s.replace(/^-/,'−')}
function logTicks(lo,hi){const dec=Math.log10(hi/lo),mult=dec<2.5?[1,2,5]:[1],out=[];for(let e=Math.floor(Math.log10(lo));e<=Math.ceil(Math.log10(hi));e++)for(const k of mult){const v=k*Math.pow(10,e);if(v>=lo*0.999&&v<=hi*1.001)out.push(v)}return out}
function linTicks(lo,hi,n){const span=hi-lo,raw=span/Math.max(1,n),p=Math.pow(10,Math.floor(Math.log10(raw))),m=raw/p,step=(m<1.5?1:m<3?2:m<7?5:10)*p,out=[];for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step)out.push(+v.toPrecision(10));return out}
function legend(items,x0,y,W,fs){let b='',lx=x0,ly=y;items.forEach(it=>{const w=tw(it.label,fs)+24;if(lx+w>W-4&&lx>x0){lx=x0;ly+=fs+5}
  b+='<rect x="'+r1(lx)+'" y="'+r1(ly-fs*0.75)+'" width="10" height="10" rx="2" fill="'+it.c+'"'+(it.op?' opacity="'+it.op+'"':'')+(it.stroke?' stroke="'+it.stroke+'" stroke-width="1.5"':'')+'/>'+T(lx+14,ly,it.label,{fs,fill:'var(--mute)'});lx+=w});return {b,h:ly-y+fs+4}}

// ------------------------------------------------------------------ 1. the request timeline
// One request's life as labelled parts, or several requests stacked (each row may start later: o.rows[i].start ms) to show
// batching and queueing. Kinds have fixed colours: queue, tokenize, prefill, decode, stream, detok, free.
// o.rows: [{label, start?, segs:[{kind, ms, label?, steps?}]}]; o.hl: a kind (or list) to light, the rest dimmed;
// o.max: the time axis' end (ms); o.unit: 'ms' or 's' for the axis. Parts too thin to see get a 3 px sliver and their
// duration in the legend.
const KINDS={queue:{n:'waits in the queue',c:'var(--c5)'},tokenize:{n:'tokenize',c:'var(--c6)'},prefill:{n:'prefill',c:'var(--c2)'},
  decode:{n:'decode steps',c:'var(--c1)'},stream:{n:'stream',c:'var(--c3)'},detok:{n:'detokenize',c:'var(--mute)'},free:{n:'free the cache',c:'var(--c4)'},
  http:{n:'HTTP and the server front end',c:'var(--c6)'},idle:{n:'slot wasted (padding)',c:'var(--dim)'}};
function requestTimeline(o){o=o||{};const W=o.width||640,rows=o.rows||[],narrow=W<520,hl=[].concat(o.hl==null?[]:o.hl);
  const labW=narrow?0:Math.min(150,Math.max(...rows.map(r=>tw(r.label,12)))+12),pad=8,x0=pad+labW,x1=W-pad-(narrow?4:8);
  const end=r=>(r.start||0)+r.segs.reduce((s,g)=>s+g.ms,0),max=o.max||Math.max(...rows.map(end));
  const unit=o.unit||(max>=5000?'s':'ms'),div=unit==='s'?1000:1;
  const sx=v=>x0+(x1-x0)*v/max,barH=rows.length>6?14:20;let y=pad,b='';const used={},thin={};
  rows.forEach(r=>{if(narrow&&r.label){b+=T(pad,y+10,r.label,{fs:11.5,w:600});y+=14}else if(r.label)b+=T(x0-8,y+barH/2+4,r.label,{fs:12,a:'end',w:600});
    let t=r.start||0;
    r.segs.forEach(g=>{if(!(g.ms>0))return;const k=KINDS[g.kind]||{n:g.kind,c:g.c||'var(--acc)'};used[g.kind]=k;const xa=sx(t),xb=sx(t+g.ms),w=Math.max(3,xb-xa);
      const on=!hl.length||hl.includes(g.kind);
      b+='<rect x="'+r1(xa)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+barH+'" fill="'+(g.c||k.c)+'" opacity="'+(on?0.9:0.25)+'"'+(on&&hl.length?' stroke="var(--ink)" stroke-width="1.2"':' stroke="var(--card)" stroke-width="0.6"')+'/>';
      if(g.steps&&xb-xa>g.steps*2.5){for(let s=1;s<g.steps;s++){const xs=xa+(xb-xa)*s/g.steps;b+='<line x1="'+r1(xs)+'" x2="'+r1(xs)+'" y1="'+r1(y)+'" y2="'+r1(y+barH)+'" stroke="var(--card)" stroke-width="0.7" opacity="0.8"/>'}}
      const lab=g.label||'';if(lab&&xb-xa>tw(lab,10.5)+8)b+=T((xa+xb)/2,y+barH/2+4,lab,{fs:10.5,a:'middle',fill:'#fff',w:600});
      if(xb-xa<6)thin[g.kind]=(thin[g.kind]||[]).concat(g.ms);
      t+=g.ms});
    y+=barH+(narrow?10:8)});
  const ticks=linTicks(0,max/div,narrow?4:6);b+='<line x1="'+x0+'" x2="'+r1(x1)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--line)"/>';
  ticks.forEach(v=>{const x=sx(v*div),lab=fmt(v),a=x-tw(lab,10.5)/2<2?'start':x+tw(lab,10.5)/2>W-2?'end':'middle';
    b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+r1(y)+'" y2="'+r1(y+4)+'" stroke="var(--mute)"/>'+T(x,y+16,lab,{fs:10.5,a,fill:'var(--mute)'})});
  b+=T(x1,y+30,'time ('+unit+')',{fs:10.5,a:'end',fill:'var(--mute)'});y+=40;
  const items=Object.entries(used).map(([kk,k])=>({c:k.c,label:k.n+(thin[kk]?' ('+thin[kk].map(v=>fmt(v)+' ms').slice(0,2).join(', ')+')':''),op:!hl.length||hl.includes(kk)?0.9:0.25}));
  const L=legend(items,pad,y,W,10.5);b+=L.b;
  return svg(W,y+L.h,b,o.label||'Request timeline')}

// ------------------------------------------------------------------ 2. latency against load
// o.series: [{name, points:[[x, y]], c?, dash?, labels?:[text per point]}]; o.xLog / o.yLog (default true, true);
// o.target: {y, label} a horizontal line (a latency promise); o.marks: [{x, label}] vertical lines (a cap, a roof).
function latencyLoad(o){o=o||{};const W=o.width||640,narrow=W<520,H=o.height||(narrow?260:320),series=o.series||[];
  const xLog=o.xLog!==false,yLog=o.yLog!==false;const legH=series.length>1?18*Math.ceil(series.reduce((s,x)=>s+tw(x.name,10.5)+30,0)/(W-60)):0;
  const m={l:narrow?46:58,r:12,t:14+legH,b:narrow?46:42},pw=W-m.l-m.r,ph=H-m.t-m.b;
  const all=series.flatMap(s=>s.points),xs=all.map(p=>p[0]),ys=all.map(p=>p[1]).concat(o.target?[o.target.y]:[]);
  const xr=o.xRange||[Math.min(...xs)*(xLog?0.8:1),Math.max(...xs)*(xLog?1.25:1.05)];
  const yr=o.yRange||(yLog?[Math.min(...ys)*0.7,Math.max(...ys)*1.4]:[0,Math.max(...ys)*1.1]);
  const sx=xLog?(v=>m.l+pw*(Math.log10(v)-Math.log10(xr[0]))/(Math.log10(xr[1])-Math.log10(xr[0]))):(v=>m.l+pw*(v-xr[0])/(xr[1]-xr[0]));
  const sy=yLog?(v=>m.t+ph*(1-(Math.log10(v)-Math.log10(yr[0]))/(Math.log10(yr[1])-Math.log10(yr[0])))):(v=>m.t+ph*(1-(v-yr[0])/(yr[1]-yr[0])));
  let b='';const yt=yLog?logTicks(yr[0],yr[1]):linTicks(yr[0],yr[1],narrow?4:6),xt=o.xTicks||(xLog?logTicks(xr[0],xr[1]):linTicks(xr[0],xr[1],narrow?4:6));
  yt.forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,fmt(v),{fs:10.5,a:'end',fill:'var(--mute)'})});
  let lastX=-1e9;xt.forEach(v=>{const x=sx(v),lab=fmt(v);if(x-tw(lab,10.5)/2<lastX+4)return;lastX=x+tw(lab,10.5)/2;
    b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+m.t+'" y2="'+(m.t+ph)+'" stroke="var(--line)"/>'+T(x,m.t+ph+14,lab,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,H-(narrow?14:8),o.xLabel||'users (requests in flight, log scale)',{fs:11,a:'middle',fill:'var(--mute)'});
  b+=T(12,m.t+ph/2,o.yLabel||'ms (log scale)',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  if(o.target){const y=sy(o.target.y);b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--bad)" stroke-dasharray="6 4" stroke-width="1.5"/>'+T(m.l+pw-4,y-5,o.target.label||'target',{fs:11,a:'end',fill:'var(--bad)',w:600,cls:'halo'})}
  (o.marks||[]).forEach(mk=>{const x=sx(mk.x),right=x>m.l+pw*0.7;b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+m.t+'" y2="'+(m.t+ph)+'" stroke="var(--mute)" stroke-dasharray="4 3"/>'+T(x+(right?-4:4),m.t+12,mk.label,{fs:10.5,a:right?'end':'start',fill:'var(--mute)',cls:'halo'})});
  series.forEach((s,i)=>{const c=s.c||PAL[i%6];b+='<polyline fill="none" stroke="'+c+'" stroke-width="2"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' points="'+s.points.map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
    s.points.forEach((p,j)=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]))+'" r="3" fill="'+c+'" stroke="var(--card)" stroke-width="1"/>';
      const lab=s.labels&&s.labels[j];if(lab){const right=sx(p[0])>m.l+pw*0.75;b+=T(sx(p[0])+(right?-6:6),sy(p[1])-6,lab,{fs:10.5,a:right?'end':'start',fill:c,w:600,cls:'halo'})}})});
  if(series.length>1){const L=legend(series.map((s,i)=>({c:s.c||PAL[i%6],label:s.name})),m.l,12,W,10.5);b+=L.b}
  return svg(W,H,b,o.label||'Latency against load')}

// ------------------------------------------------------------------ 3. the KV-cache block grid
// o.blocks: [{r: request index (null = free), fill: tokens used of the block (default all), shared: true for a block
// several requests point to (a cached prefix)}]; o.names: labels by request index; o.blockTokens (64); o.cols.
function kvGrid(o){o=o||{};const W=o.width||640,narrow=W<520,blocks=o.blocks||[],bt=o.blockTokens||64,pad=8;
  const cols=o.cols||Math.max(4,Math.min(32,Math.floor((W-2*pad)/(narrow?22:26)))),cell=Math.min(34,(W-2*pad)/cols),gap=Math.max(1.5,cell*0.12),rows=Math.ceil(blocks.length/cols);
  let b='';const seen={};
  blocks.forEach((k,i)=>{const x=pad+(i%cols)*cell,y=pad+Math.floor(i/cols)*cell,s=cell-gap;
    if(k.r==null){b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(s)+'" height="'+r1(s)+'" rx="2" fill="var(--soft)" stroke="var(--line)"/>';seen.free=1;return}
    const c=k.shared?'var(--c4)':PAL[k.r%6],f=Math.max(0,Math.min(1,(k.fill==null?bt:k.fill)/bt));
    b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(s)+'" height="'+r1(s)+'" rx="2" fill="var(--soft)" stroke="'+c+'" stroke-width="1.2"/>';
    b+='<rect x="'+r1(x)+'" y="'+r1(y+s*(1-f))+'" width="'+r1(s)+'" height="'+r1(s*f)+'" rx="2" fill="'+c+'" opacity="0.85"/>';
    if(k.shared){seen.shared=1;b+='<path d="M'+r1(x+2)+' '+r1(y+s-2)+'L'+r1(x+s-2)+' '+r1(y+2)+'" stroke="var(--card)" stroke-width="1.4"/>'}else seen['r'+k.r]=k.r});
  let y=pad+rows*cell+12;const names=o.names||{};
  const items=Object.keys(seen).filter(k=>k[0]==='r').map(k=>({c:PAL[seen[k]%6],label:names[seen[k]]||('request '+(seen[k]+1))}));
  if(seen.shared)items.push({c:'var(--c4)',label:o.sharedLabel||'shared prefix (one copy, several requests)'});
  if(seen.free)items.push({c:'var(--soft)',stroke:'var(--line)',label:'free block'});
  items.push({c:'var(--mute)',op:0.3,label:'one block = '+bt+' tokens; the filled part is in use'});
  const L=legend(items,pad,y,W,10.5);b+=L.b;
  return svg(W,y+L.h,b,o.label||'KV cache blocks')}

// ------------------------------------------------------------------ 4. token gaps
// Each stream a strip: a tick per token arrival; a gap longer than o.threshold (ms) drawn in --bad with its length.
// o.streams: [{label, t:[ms of each token]}]; o.range: [t0, t1] ms; o.marks: [{t, label}] events (a long prompt arrives).
function tokenGaps(o){o=o||{};const W=o.width||640,narrow=W<520,st=o.streams||[],pad=8,thr=o.threshold||50;
  const labW=narrow?0:Math.min(110,Math.max(0,...st.map(s=>tw(s.label||'',11)))+10),x0=pad+labW,x1=W-pad;
  const allT=st.flatMap(s=>s.t),rg=o.range||[Math.min(...allT),Math.max(...allT)],sx=v=>x0+(x1-x0)*(v-rg[0])/(rg[1]-rg[0]);
  const rowH=narrow?22:20;let b='',y=pad+(o.marks&&o.marks.length?16:0);
  (o.marks||[]).forEach(mk=>{if(mk.t<rg[0]||mk.t>rg[1])return;const x=sx(mk.t),right=x>x0+(x1-x0)*0.6;
    b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+r1(pad+12)+'" y2="'+r1(y+st.length*rowH)+'" stroke="var(--c2)" stroke-dasharray="3 3"/>'+T(x+(right?-3:3),pad+9,mk.label,{fs:10.5,a:right?'end':'start',fill:'var(--c2)',w:600})});
  st.forEach(s=>{if(narrow&&s.label){b+=T(pad,y+9,s.label,{fs:10.5,fill:'var(--mute)'});y+=11}else if(s.label)b+=T(x0-6,y+rowH/2+3,s.label,{fs:11,a:'end',fill:'var(--mute)'});
    const mid=y+rowH/2;b+='<line x1="'+x0+'" x2="'+x1+'" y1="'+r1(mid)+'" y2="'+r1(mid)+'" stroke="var(--line)"/>';
    const ts=s.t.filter(v=>v>=rg[0]&&v<=rg[1]);
    for(let i=1;i<ts.length;i++){const g=ts[i]-ts[i-1];if(g>=thr){const xa=sx(ts[i-1]),xb=sx(ts[i]);
      b+='<rect x="'+r1(xa)+'" y="'+r1(mid-4)+'" width="'+r1(Math.max(2,xb-xa))+'" height="8" fill="var(--bad)" opacity="0.8"/>';
      const lab=fmt(g,0)+' ms';if(xb-xa>tw(lab,9.5)+4)b+=T((xa+xb)/2,mid-6,lab,{fs:9.5,a:'middle',fill:'var(--bad)',w:600,cls:'halo'})}}
    let path='';ts.forEach(v=>{const x=r1(sx(v));path+='M'+x+' '+r1(mid-5)+'V'+r1(mid+5)});b+='<path d="'+path+'" stroke="var(--c1)" stroke-width="0.8" opacity="0.85"/>';
    y+=rowH});
  const span=(rg[1]-rg[0])/1000,ticks=linTicks(0,span,narrow?4:6);b+='<line x1="'+x0+'" x2="'+x1+'" y1="'+r1(y+2)+'" y2="'+r1(y+2)+'" stroke="var(--line)"/>';
  ticks.forEach(v=>{const x=sx(rg[0]+v*1000),lab=fmt(v),a=x-tw(lab,10.5)/2<2?'start':x+tw(lab,10.5)/2>W-2?'end':'middle';b+=T(x,y+16,lab,{fs:10.5,a,fill:'var(--mute)'})});
  b+=T(x1,y+30,'time (s)',{fs:10.5,a:'end',fill:'var(--mute)'});y+=40;
  const L=legend([{c:'var(--c1)',label:'a token arrives'},{c:'var(--bad)',label:'a gap of '+thr+' ms or more (a stall)'}],pad,y,W,10.5);b+=L.b;
  return svg(W,y+L.h,b,o.label||'Token arrival gaps')}

// ------------------------------------------------------------------ 5. the desk card (HTML)
function deskCard(o){o=o||{};style();const F=(root.INFW_FIG&&root.INFW_FIG.card)||{},c=Object.assign({},F,o.card||{});
  const it=(k,v,s)=>'<div class="it"><i>'+esc(k)+'</i><em>'+esc(v)+'</em>'+(s?'<small>'+esc(s)+'</small>':'')+'</div>';
  return '<div class="infwd-card"><div class="hd"><b>The desk</b><span>'+esc(c.engine||'vLLM 0.35.0')+' on GPU 0 of the bench (RTX 5090)</span></div><div class="gr">'+
    it('Model',c.model||'Qwen2.5-7B-Instruct, bf16',(c.weights_gb?fmt(c.weights_gb)+' GB of multiplied weights per decode step':''))+
    it('One user',(c.tpot_c1?fmt(c.tpot_c1)+' ms per token':''),(c.floor_ms?'floor '+fmt(c.floor_ms)+' ms (weights / '+fmt(c.dram_gbps||1684,0)+' GB/s)':''))+
    it('Many users',(c.tok_s_max?fmt(c.tok_s_max,0)+' tokens/s':''),(c.users_max?'at '+c.users_max+' users; '+fmt(c.tpot_max)+' ms per token each':''))+
    it('KV cache',(c.kv_tokens?fmt(c.kv_tokens,0)+' tokens':''),(c.kv_per_token_kib?fmt(c.kv_per_token_kib,0)+' KiB per token; blocks of 64':''))+
    '</div>'+(o.foot?'<div class="ft">'+esc(o.foot)+'</div>':'')+'</div>'}

function draw(el,kind,o){o=Object.assign({},o||{});style();const w=Math.max(260,Math.floor(el.getBoundingClientRect().width||el.clientWidth||640));o.width=o.width||w;
  const f={requestTimeline,latencyLoad,kvGrid,tokenGaps,deskCard}[kind];if(!f)throw new Error('INFWD: no figure '+kind);el.innerHTML=f(o);return el}
root.INFWD={requestTimeline,latencyLoad,kvGrid,tokenGaps,deskCard,draw,fmt,KINDS};
})(typeof window!=='undefined'?window:globalThis);
