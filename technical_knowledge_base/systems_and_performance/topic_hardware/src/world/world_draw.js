// ---- HWWD: SVG and HTML drawings of the hardware course's running world, the bench (src/world/README.md). ----
// Five figures every lesson reuses: zoomLadder, timeline, roofline, sizePlot (bandwidth or latency against size), benchCard.
// No network, no libraries. Colours come from the page theme's CSS variables (--ink, --mute, --line, --card, --soft, --acc,
// --acc2, --good, --bad, --c1..--c6), so light and dark both work. Every function takes o.width (px) and fits it: at 390 px
// nothing scrolls sideways. HWWD.draw(el, kind, o) draws at the element's measured width; redraw on resize.
// Data: figdata.js (window.HWW_FIG, written by build_numbers.py from the run files) for the bench's measured numbers.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const PAL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
function style(){if(typeof document==='undefined'||document.getElementById('hwwd-style'))return;const st=document.createElement('style');st.id='hwwd-style';
  st.textContent='.hwwd text{font-family:inherit}.hwwd .halo{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}'+
  '.hwwd-card{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:10px 12px;font-size:13.5px;line-height:1.45;max-width:100%;box-sizing:border-box}'+
  '.hwwd-card .hd{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;margin-bottom:6px}'+
  '.hwwd-card .hd b{font-size:15px}.hwwd-card .hd span{font-size:12px;color:var(--mute)}'+
  '.hwwd-card .gr{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:6px 14px}'+
  '.hwwd-card .it{display:flex;flex-direction:column;min-width:0}.hwwd-card .it i{font-style:normal;font-size:11.5px;color:var(--mute)}'+
  '.hwwd-card .it em{font-style:normal;font-variant-numeric:tabular-nums;font-weight:600;color:var(--ink);overflow-wrap:anywhere}'+
  '.hwwd-card .it small{font-size:11.5px;color:var(--mute)}.hwwd-card .ft{margin-top:6px;font-size:11.5px;color:var(--mute)}';
  (document.head||document.documentElement).appendChild(st)}
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,body,label)=>'<svg class="hwwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+body+'</svg>';
// rough text width (px) for layout decisions
const tw=(s,fs)=>String(s).length*(fs||12)*0.56;

// numbers as a reader wants them: a true minus sign, thin units
function fmt(v,d){if(v==null||!isFinite(v))return String(v);if(d===undefined&&Math.abs(v-Math.round(v))<1e-9&&Math.abs(v)<1e4)return String(Math.round(v)).replace(/^-/,'−');d=d===undefined?(Math.abs(v)>=100?0:Math.abs(v)>=10?1:2):d;let s=v.toFixed(d);if(Math.abs(v)>=1e4)s=Math.round(v).toLocaleString('en-US');return s.replace(/^-/,'−')}
function sizeLabel(mib){if(mib>=1024)return fmt(mib/1024,mib%1024?1:0)+' GiB';if(mib>=1)return fmt(mib,mib%1?1:0)+' MiB';return fmt(mib*1024,0)+' KiB'}
function logTicks(lo,hi){const dec=Math.log10(hi/lo),mult=dec<2.5?[1,2,5]:[1],out=[];for(let e=Math.floor(Math.log10(lo));e<=Math.ceil(Math.log10(hi));e++)for(const k of mult){const v=k*Math.pow(10,e);if(v>=lo*0.999&&v<=hi*1.001)out.push(v)}return out}
function log2Ticks(lo,hi,maxN){let out=[];for(let e=Math.ceil(Math.log2(lo));e<=Math.floor(Math.log2(hi));e++)out.push(Math.pow(2,e));let st=1;while(out.length/st>maxN)st++;return out.filter((v,i)=>i%st===0)}
function linTicks(lo,hi,n){const span=hi-lo,raw=span/Math.max(1,n),p=Math.pow(10,Math.floor(Math.log10(raw))),m=raw/p,step=(m<1.5?1:m<3?2:m<7?5:10)*p,out=[];for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step)out.push(+v.toPrecision(10));return out}

// ------------------------------------------------------------------ 1. the zoom ladder
// One token's trip, from a multiply-add to a data centre. Each rung: a name, what one unit holds, how many of the rung below.
const RUNGS=[
  {key:'fma',name:'Multiply-add',sub:'a × b + c: 2 FLOPs per clock per lane'},
  {key:'sm',name:'Streaming multiprocessor',sub:'128 lanes + 4 tensor cores, 128 KiB L1'},
  {key:'memory',name:'GPU memory',sub:'96 MiB L2 on chip, 32 GiB GDDR7 beside it'},
  {key:'gpu',name:'The whole GPU',sub:'170 SMs: one RTX 5090'},
  {key:'node',name:'The node',sub:'2 GPUs over PCIe here; 8 over NVLink in an H100 server'},
  {key:'cluster',name:'The cluster',sub:'16,384 H100s trained Llama 3 405B'},
  {key:'building',name:'The data centre',sub:'power, cooling and failures at scale'}];
function zoomLadder(o){o=o||{};const W=o.width||640,rungs=o.rungs||RUNGS,hl=[].concat(o.hl==null?[]:o.hl);
  const narrow=W<520,rowH=narrow?46:40,pad=8,H=rungs.length*rowH+pad*2;let b='';
  const minBar=narrow?W*0.42:W*0.34,maxBar=W-2*pad;
  rungs.forEach((r,i)=>{const on=hl.includes(r.key)||hl.includes(i);const y=pad+i*rowH;
    const need=Math.max(tw((i+1)+'. '+r.name,13),tw(r.sub,11))+24;const bw=Math.min(maxBar,Math.max(need,minBar+(maxBar-minBar)*i/Math.max(1,rungs.length-1)));const x=(W-bw)/2;
    b+='<rect x="'+r1(x)+'" y="'+r1(y+2)+'" width="'+r1(bw)+'" height="'+(rowH-6)+'" rx="7" fill="'+(on?'var(--acc2)':'var(--soft)')+'" stroke="'+(on?'var(--acc)':'var(--line)')+'" stroke-width="'+(on?2:1)+'"/>';
    b+=T(x+10,y+(narrow?19:17),(i+1)+'. '+r.name,{fs:narrow?12.5:13,w:600,fill:on?'var(--acc)':'var(--ink)'});
    let sub=r.sub;const room=bw-20;while(tw(sub,11)>room&&sub.length>8)sub=sub.slice(0,-2);if(sub!==r.sub)sub=sub.replace(/\s+\S*$/,'')+'…';
    b+=T(x+10,y+(narrow?35:32),sub,{fs:11,fill:'var(--mute)'});
  });
  return svg(W,H,b,'The zoom ladder: '+rungs.map(r=>r.name).join(', '))}

// ------------------------------------------------------------------ 2. timeline bar
// o.rows: [{label, segs:[{ms, label, c?(colour index or css), hatch?}]}], all rows on one shared scale (o.max or the longest row).
function timeline(o){o=o||{};const W=o.width||640,rows=o.rows||[],unit=o.unit||'ms',narrow=W<520;
  const labW=narrow?0:Math.min(170,Math.max(...rows.map(r=>tw(r.label,12)))+12),pad=8,x0=pad+labW,x1=W-pad-(narrow?6:52);
  const tot=r=>r.segs.reduce((s,g)=>s+g.ms,0),max=o.max||Math.max(...rows.map(tot));
  const sx=v=>x0+(x1-x0)*v/max,barH=22;let y=pad,b='';
  const col=(g,gi)=>typeof g.c==='number'?PAL[g.c%6]:(g.c||PAL[gi%6]);
  rows.forEach(r=>{if(narrow){b+=T(pad,y+11,r.label,{fs:12,w:600});y+=16}else b+=T(x0-8,y+barH/2+4,r.label,{fs:12,a:'end',w:600});
    let x=0;const small=[];
    r.segs.forEach((g,gi)=>{const xa=sx(x),xb=sx(x+g.ms);
      b+='<rect x="'+r1(xa)+'" y="'+r1(y)+'" width="'+r1(Math.max(1,xb-xa))+'" height="'+barH+'" fill="'+col(g,gi)+'" opacity="'+(g.dim?0.35:0.88)+'" stroke="var(--card)" stroke-width="1"/>';
      if(g.label){if(xb-xa>tw(g.label,10.5)+8)b+=T((xa+xb)/2,y+barH/2+4,g.label,{fs:10.5,a:'middle',fill:'#fff',w:600});else small.push([g,gi])}
      x+=g.ms});
    const t=tot(r),tx=sx(t)+5,ts=fmt(t)+' '+unit;
    if(tx+tw(ts,11.5)<=W-2)b+=T(tx,y+barH/2+4,ts,{fs:11.5,fill:'var(--mute)'});else b+=T(sx(t)-4,y-4,ts,{fs:11.5,a:'end',fill:'var(--mute)'});
    y+=barH;
    if(small.length){let lx=x0,ly=y+13;small.forEach(([g,gi])=>{const txt=g.label+' '+fmt(g.ms)+' '+unit,w=tw(txt,10.5)+22;if(lx+w>W-pad&&lx>x0){lx=x0;ly+=14}
      b+='<rect x="'+r1(lx)+'" y="'+r1(ly-8)+'" width="9" height="9" fill="'+col(g,gi)+'"/>'+T(lx+13,ly,txt,{fs:10.5,fill:'var(--mute)'});lx+=w});y=ly}
    y+=narrow?16:12});
  const ticks=linTicks(0,max,narrow?4:6);b+='<line x1="'+x0+'" x2="'+r1(x1)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--line)"/>';
  ticks.forEach(v=>{const lab=fmt(v),edge=sx(v)-tw(lab,10.5)/2<2;b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+r1(y)+'" y2="'+r1(y+4)+'" stroke="var(--mute)"/>'+T(edge?sx(v)-2:sx(v),y+16,lab,{fs:10.5,a:edge?'start':'middle',fill:'var(--mute)'})});
  b+=T(W-pad,y+16,unit,{fs:10.5,a:'end',fill:'var(--mute)'});
  return svg(W,y+24,b,o.label||'Timeline')}

// ------------------------------------------------------------------ 3. roofline (log-log)
// o.roofs: [{name, tflops, gbps, c?}]; o.points: [{ai, tflops, label?, c?, roof?}]; o.xRange [lo,hi] FLOP/byte; o.yRange TFLOP/s.
function roofline(o){o=o||{};const W=o.width||640,narrow=W<520,roofs=o.roofs||[],pts=o.points||[];
  // the roofs' legend sits below the axis title, outside the plot, so it never covers a point
  const legH=roofs.length?roofs.length*15+6:0,H=(o.height||(narrow?300:360))+legH;
  const m={l:narrow?40:52,r:12,t:14,b:(narrow?50:44)+legH},pw=W-m.l-m.r,ph=H-m.t-m.b;
  const xr=o.xRange||[0.1,10000],yr=o.yRange||[0.1,1000];
  const sx=v=>m.l+pw*(Math.log10(v)-Math.log10(xr[0]))/(Math.log10(xr[1])-Math.log10(xr[0]));
  const sy=v=>m.t+ph*(1-(Math.log10(v)-Math.log10(yr[0]))/(Math.log10(yr[1])-Math.log10(yr[0])));
  const clampY=v=>Math.max(yr[0],Math.min(yr[1],v));let b='';
  logTicks(xr[0],xr[1]).forEach(v=>{b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+m.t+'" y2="'+(m.t+ph)+'" stroke="var(--line)"/>'+T(sx(v),m.t+ph+14,fmt(v,v<1?1:0),{fs:10.5,a:'middle',fill:'var(--mute)'})});
  logTicks(yr[0],yr[1]).forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,fmt(v,v<1?1:0),{fs:10.5,a:'end',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+(narrow?28:36),o.xLabel||'arithmetic intensity (FLOPs per byte of DRAM traffic, log)',{fs:11,a:'middle',fill:'var(--mute)'});
  b+=T(12,m.t+ph/2,o.yLabel||'TFLOP/s (log)',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  b+='<clipPath id="hwwd-rc"><rect x="'+m.l+'" y="'+m.t+'" width="'+pw+'" height="'+ph+'"/></clipPath><g clip-path="url(#hwwd-rc)">';
  roofs.forEach((r,i)=>{const c=r.c||PAL[i%6],ridge=r.tflops*1e3/r.gbps;const xa=xr[0],ya=r.gbps*xa/1e3;
    b+='<polyline fill="none" stroke="'+c+'" stroke-width="2.2" points="'+r1(sx(xa))+','+r1(sy(clampY(ya)))+' '+r1(sx(ridge))+','+r1(sy(r.tflops))+' '+r1(sx(xr[1]))+','+r1(sy(r.tflops))+'"'+(r.dash?' stroke-dasharray="'+r.dash+'"':'')+'/>';
    b+='<line x1="'+r1(sx(ridge))+'" x2="'+r1(sx(ridge))+'" y1="'+r1(sy(r.tflops))+'" y2="'+(m.t+ph)+'" stroke="'+c+'" stroke-dasharray="3 3" opacity="0.6"/>'});
  pts.forEach(p=>{const c=p.c||(typeof p.roof==='number'?(roofs[p.roof]&&roofs[p.roof].c)||PAL[p.roof%6]:'var(--ink)');
    b+='<circle cx="'+r1(sx(p.ai))+'" cy="'+r1(sy(clampY(p.tflops)))+'" r="'+(p.big?5:3.4)+'" fill="'+c+'" stroke="var(--card)" stroke-width="1"/>';
    if(p.label)b+=T(sx(p.ai)+(p.la==='end'?-7:7),sy(clampY(p.tflops))+(p.dy||4),p.label,{fs:11,a:p.la||'start',cls:'halo',w:600})});
  b+='</g>';
  // the legend: one row per roof below the axis title, values as given (220.7 stays 220.7); ridge values at the bottom of the plot
  const num=v=>Math.abs(v)>=1000?Math.round(v).toLocaleString('en-US'):String(+(+v).toFixed(Math.abs(v)>=100?1:2));
  roofs.forEach((r,i)=>{const c=r.c||PAL[i%6],ridge=r.tflops*1e3/r.gbps,fs=narrow?10.5:11.5;
    let lab=r.name+': '+num(r.tflops)+' TFLOP/s, '+num(r.gbps)+' GB/s';if(m.l+16+tw(lab,fs)>W-4)lab=r.name+': '+num(r.tflops)+' TFLOP/s';
    const ly=m.t+ph+(narrow?50:44)+10+i*15;b+='<rect x="'+m.l+'" y="'+r1(ly-5)+'" width="12" height="3" fill="'+c+'"/>'+T(m.l+16,ly,lab,{fs,fill:c,w:600});
    if(o.ridgeLabels!==false&&ridge>xr[0]&&ridge<xr[1])b+=T(sx(ridge)+3,m.t+ph-6-i*13,'ridge '+fmt(ridge,0),{fs:10.5,fill:c,cls:'halo'})});
  return svg(W,H,b,o.label||'Roofline')}

// ------------------------------------------------------------------ 4. size plot: bandwidth (or latency) against size, log2 x
// o.series: [{name, points:[[mib, value]], c?}]; o.marks: [{x (MiB), label}] vertical dashed lines (cliffs);
// o.bands: [{y, label}] horizontal reference lines (datasheet, plateaus). o.yLog for log y. Sizes in MiB (KiB = /1024) unless
// o.xFmt formats the ticks (for example matrix sizes: xFmt:v=>String(v)).
function sizePlot(o){o=o||{};const W=o.width||640,narrow=W<520,H=o.height||(narrow?260:320);
  const m={l:narrow?44:56,r:12,t:14,b:narrow?52:44},pw=W-m.l-m.r,ph=H-m.t-m.b,series=o.series||[];
  const all=series.flatMap(s=>s.points);const xs=all.map(p=>p[0]),ys=all.map(p=>p[1]);
  const xr=o.xRange||[Math.min(...xs),Math.max(...xs)];let yr=o.yRange||[o.yLog?Math.min(...ys)*0.8:0,Math.max(...ys,...(o.bands||[]).map(b=>b.y))*1.08];
  const sx=v=>m.l+pw*(Math.log2(v)-Math.log2(xr[0]))/(Math.log2(xr[1])-Math.log2(xr[0]));
  const sy=o.yLog?(v=>m.t+ph*(1-(Math.log10(v)-Math.log10(yr[0]))/(Math.log10(yr[1])-Math.log10(yr[0])))):(v=>m.t+ph*(1-(v-yr[0])/(yr[1]-yr[0])));
  let b='';const yt=o.yLog?logTicks(yr[0],yr[1]):linTicks(yr[0],yr[1],narrow?4:6);
  yt.forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,fmt(v,0),{fs:10.5,a:'end',fill:'var(--mute)'})});
  log2Ticks(xr[0],xr[1],narrow?5:9).forEach(v=>{b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+(m.t+ph)+'" y2="'+(m.t+ph+4)+'" stroke="var(--mute)"/>'+T(sx(v),m.t+ph+15,(o.xFmt||sizeLabel)(v),{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,H-(narrow?22:8),o.xLabel||'working set (log scale)',{fs:11,a:'middle',fill:'var(--mute)'});
  b+=T(12,m.t+ph/2,o.yLabel||'GB/s',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  (o.bands||[]).forEach(bd=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(bd.y))+'" y2="'+r1(sy(bd.y))+'" stroke="var(--mute)" stroke-dasharray="5 4"/>'+T(m.l+pw-4,sy(bd.y)-4,bd.label,{fs:10.5,a:'end',fill:'var(--mute)',cls:'halo'})});
  (o.marks||[]).forEach(mk=>{const x=sx(mk.x);b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+m.t+'" y2="'+(m.t+ph)+'" stroke="var(--bad)" stroke-dasharray="4 3" stroke-width="1.5"/>'+
    T(x+(x>m.l+pw*0.7?-4:4),m.t+12,mk.label,{fs:11,a:x>m.l+pw*0.7?'end':'start',fill:'var(--bad)',w:600,cls:'halo'})});
  series.forEach((s,i)=>{const c=s.c||PAL[i%6];b+='<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+s.points.map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
    s.points.forEach(p=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]))+'" r="2.6" fill="'+c+'"/>'})});
  if(series.length>1){let lx=m.l+6;const ly=o.legendBottom?m.t+ph-10:m.t+12;series.forEach((s,i)=>{const c=s.c||PAL[i%6];b+='<rect x="'+r1(lx)+'" y="'+(ly-4)+'" width="10" height="3" fill="'+c+'"/>'+T(lx+14,ly,s.name,{fs:10.5,fill:'var(--mute)',cls:'halo'});lx+=tw(s.name,10.5)+30})}
  return svg(W,H,b,o.label||'Against size')}

// ------------------------------------------------------------------ 5. bench card (HTML)
function benchCard(o){o=o||{};style();const F=(root.HWW_FIG&&root.HWW_FIG.card)||{},c=Object.assign({},F,o.card||{});
  const it=(k,v,s)=>'<div class="it"><i>'+esc(k)+'</i><em>'+esc(v)+'</em>'+(s?'<small>'+esc(s)+'</small>':'')+'</div>';
  return '<div class="hwwd-card"><div class="hd"><b>The bench</b><span>GPU 0 of two, '+esc(c.gpu||'RTX 5090')+', '+esc(c.power_w||600)+' W limit</span></div><div class="gr">'+
    it('Compute','170 SMs · 21,760 lanes · 680 tensor cores','datasheet boost '+fmt(c.boost_mhz||2407,0)+' MHz; runs 2.4 to 2.95 GHz')+
    it('bf16 matmul',(c.bf16_meas?fmt(c.bf16_meas)+' TFLOP/s measured':'')+'','datasheet '+fmt(c.bf16_dense||209.5)+' dense at boost'+(c.bf16_meas_mhz?'; measured at '+fmt(c.bf16_meas_mhz,0)+' MHz':''))+
    it('Memory','96 MiB L2 · 32 GiB GDDR7 (NVIDIA: 96 MB, 32 GB)',(c.dram_read_meas?fmt(c.dram_read_meas)+' GB/s read measured; ':'')+'datasheet '+fmt(c.dram_gbps||1792)+' GB/s')+
    it('Links','PCIe 5.0 x8 per GPU','no NVLink, no peer-to-peer')+
    '</div>'+(o.foot?'<div class="ft">'+esc(o.foot)+'</div>':'')+'</div>'}

function draw(el,kind,o){o=Object.assign({},o||{});style();const w=Math.max(260,Math.floor(el.getBoundingClientRect().width||el.clientWidth||640));o.width=o.width||w;
  const f={zoomLadder,timeline,roofline,sizePlot,benchCard}[kind];if(!f)throw new Error('HWWD: no figure '+kind);el.innerHTML=f(o);return el}
root.HWWD={zoomLadder,timeline,roofline,sizePlot,benchCard,draw,fmt,sizeLabel,RUNGS};
})(typeof window!=='undefined'?window:globalThis);
