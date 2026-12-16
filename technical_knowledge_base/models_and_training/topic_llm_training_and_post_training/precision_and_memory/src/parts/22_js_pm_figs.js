// ---- Reading tab figures of lesson 3 (prefix pm). Data: window.PMD (22_js_pm_0data.js, written by src/make_data.py from out/).
// The shared world figures (LTWD: lossCurves, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.PMD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const R=(x,y,w,h,fill,o)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" fill="'+fill+'"'+(o||'')+'/>';
const draws=[];const reg=f=>{draws.push(f)};
const all=()=>draws.forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}});
RD.onRender(all);RD.onResize(all);
if(document.readyState!=='loading')setTimeout(all,0);else addEventListener('DOMContentLoaded',all);

// ---- figure 1: bit layouts and ranges
reg(function(){const el=$('pm-f1');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';
  const fm=[['fp32',8,23,'var(--c1)'],['bf16',8,7,'var(--c2)'],['fp16',5,10,'var(--c3)']];
  const lw=narrow?40:48,bw=(W-lw-4)/32,bh=18;
  fm.forEach((f,i)=>{const y=8+i*(bh+10),n=1+f[1]+f[2];b+=T(0,y+13,f[0],{fs:12.5,w:600});
    for(let k=0;k<n;k++){const col=k===0?'var(--bad)':(k<=f[1]?'var(--acc)':f[3]);b+=R(lw+k*bw,y,bw-1,bh,col,' fill-opacity="'+(k===0?0.75:k<=f[1]?0.75:0.45)+'"')}
    if(!narrow||true){b+=T(lw+(1+f[1]/2)*bw,y+13,f[1]+' exp',{fs:11,a:'middle',fill:'var(--card)',w:600});b+=T(lw+(1+f[1]+f[2]/2)*bw,y+13,f[2]+' mantissa',{fs:11,a:'middle',w:600})}});
  let y=8+3*(bh+10)+16;b+=T(0,y,'Positive numbers each format can hold (log scale)',{fs:12,w:600});y+=10;
  const lo=-46,hi=40,X=e=>lw+(e-lo)/(hi-lo)*(W-lw-6),L10=Math.log10;
  const rng=[['fp32',L10(D.formats.fp32.min_subnormal),L10(D.formats.fp32.max),'var(--c1)'],['bf16',L10(D.formats.bf16.min_subnormal),L10(D.formats.bf16.max),'var(--c2)'],['fp16',L10(D.formats.fp16.min_subnormal),L10(D.formats.fp16.max),'var(--c3)']];
  rng.forEach((r,i)=>{const yy=y+i*22;b+=T(0,yy+12,r[0],{fs:12});b+=R(X(r[1]),yy+2,X(r[2])-X(r[1]),13,r[3],' rx="3" fill-opacity=".55"')});
  const ya=y+3*22+4;b+='<line x1="'+lw+'" x2="'+(W-6)+'" y1="'+ya+'" y2="'+ya+'" stroke="var(--line)"/>';
  for(let e=-40;e<=40;e+=10){b+='<line x1="'+r1(X(e))+'" x2="'+r1(X(e))+'" y1="'+ya+'" y2="'+(ya+4)+'" stroke="var(--mute)"/>';if(!narrow||e%20===0)b+=T(X(e),ya+16,'1e'+e,{fs:10.5,a:'middle',fill:'var(--mute)'})}
  const marks=[[0.02,'weight 0.02'],[3e-5,'AdamW move 3e-5'],[1.5e-8,'logit grad 1.5e-8']];
  marks.forEach((m,i)=>{const x=X(L10(m[0]));b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+(y-2)+'" y2="'+(ya)+'" stroke="var(--ink)" stroke-dasharray="3 2"/>';
    b+=T(x+(i===0?4:-4),ya+30+i*14,m[1],{fs:11,a:i===0?'start':'end',w:600})});
  const H=ya+30+3*14;el.innerHTML=SVG(W,H,b,'Bit layouts of fp32, bf16 and fp16, and their ranges on a log scale with three training numbers marked')});
const GB=x=>x*1048576/1e9;   // MiB (what the script records) to GB of 10^9 bytes
const COL={fp32:'var(--c1)',bf16:'var(--c2)',bf16pure:'var(--c4)',fp16:'var(--c3)',fp16scaled:'var(--c5)'};
const NAME={fp32:'fp32',bf16:'mixed precision (bf16)',bf16pure:'pure bf16',fp16:'fp16, no scaling',fp16scaled:'fp16 + loss scaling'};

// ---- figure 2: loss curves of the precision runs (fp32, mixed, pure bf16)
reg(function(){const el=$('pm-f2');if(!el||!D.runs)return;const R=D.runs.runs;
  const keys=['fp32','bf16','bf16pure'].filter(k=>R[k]);
  const runs=keys.map(k=>({name:NAME[k],color:COL[k],dash:k==='bf16'?'6 4':'',points:R[k].rows.filter(r=>r[0]>=300).map(r=>[r[0],r[1]])}));
  LTWD.draw(el,'lossCurves',{runs,xLabel:'step',yLabel:'training loss (nats)',xRange:[300,3000]});
  if(R.bf16pure&&R.bf16pure.probes){const W=RD.width(el),pr=R.bf16pure.probes,h=70,L=52,pw=W-L-12;let b=T(0,12,'pure bf16: share of weights a step left unchanged',{fs:12,w:600});
    const X=s=>L+(s-300)/2700*pw,Y=v=>h-6-v*(h-26);b+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(0)+'" y2="'+Y(0)+'" stroke="var(--line)"/>'+T(L-6,Y(0)+4,'0',{fs:11,a:'end',fill:'var(--mute)'})+T(L-6,Y(1)+4,'100%',{fs:11,a:'end',fill:'var(--mute)'});
    b+='<path d="'+pr.filter(p=>p.step>=300).map((p,j)=>(j?'L':'M')+r1(X(p.step))+' '+r1(Y(p.unchanged_frac))).join('')+'" fill="none" stroke="'+COL.bf16pure+'" stroke-width="2"/>';
    pr.filter(p=>p.step>=300).forEach(p=>{b+='<circle cx="'+r1(X(p.step))+'" cy="'+r1(Y(p.unchanged_frac))+'" r="2.5" fill="'+COL.bf16pure+'"/>'});
    const last=pr[pr.length-1];b+=T(X(last.step)-4,Y(last.unchanged_frac)-6,Math.round(last.unchanged_frac*100)+'%',{fs:11,a:'end'});
    el.insertAdjacentHTML('beforeend',SVG(W,h,b,'Share of weights unchanged per step in pure bf16'))}});

// ---- figure 3: logit-gradient sizes against fp16's range, wren at birth and robin-base, unscaled and times 65,536
reg(function(){const el=$('pm-f3');if(!el||!D.underflow)return;const W=RD.width(el),narrow=W<480,L10=Math.log10;
  const lo=-16,hi=0,L=narrow?84:118,pw=W-L-10,X=e=>L+(Math.max(lo,Math.min(hi,e))-lo)/(hi-lo)*pw;let b='';
  const rows=[['wren at birth',1,'wren at birth'],['  × 65,536',65536,'wren at birth'],['robin-base',1,'robin-base'],['  × 65,536',65536,'robin-base']];
  rows.forEach((r,i)=>{const y=22+i*34,q=D.underflow[r[2]].logit_grad_quantiles;b+=T(0,y+14,r[0],{fs:11.5,w:i%2?400:600});
    const qs=['0.01','0.1','0.5','0.9','0.99'].map(k=>L10(q[k]*r[1]));
    b+=R(X(qs[0]),y+3,X(qs[4])-X(qs[0]),16,'var(--c2)',' rx="3" fill-opacity=".3"')+R(X(qs[1]),y+3,X(qs[3])-X(qs[1]),16,'var(--c2)',' rx="3" fill-opacity=".65"');
    b+='<line x1="'+r1(X(qs[2]))+'" x2="'+r1(X(qs[2]))+'" y1="'+(y+1)+'" y2="'+(y+21)+'" stroke="var(--ink)" stroke-width="2"/>'});
  const yb=22+rows.length*34,xf=X(L10(D.formats.fp16.min_subnormal));
  b+='<line x1="'+r1(xf)+'" x2="'+r1(xf)+'" y1="12" y2="'+yb+'" stroke="var(--bad)" stroke-width="2"/>'+T(xf+4,12,'fp16 smallest, 6e-8',{fs:11,fill:'var(--bad)'});
  for(let e=lo;e<=hi;e+=(narrow?4:2)){b+='<line x1="'+r1(X(e))+'" x2="'+r1(X(e))+'" y1="'+(yb)+'" y2="'+(yb+4)+'" stroke="var(--mute)"/>'+T(X(e),yb+16,'1e'+e,{fs:10.5,a:'middle',fill:'var(--mute)'})}
  b+=T(0,yb+34,narrow?'bars: 1-99% and 10-90% of the values; line: median':'bars: 1st to 99th percentile (light) and 10th to 90th (dark) of the values; black line: the median',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,yb+40,b,'Sizes of logit gradients for wren at birth and robin-base, unscaled and scaled, against fp16 smallest number')});

// ---- figure 4: heron's memory through one step (stepper)
(function(){const el=$('pm-f4');if(!el||!D.ledger)return;
  const r=D.ledger.runs.find(x=>x.size==='heron'&&x.prec==='bf16'&&!x.ckpt);if(!r)return;const s=r.steps[2];
  const w=GB(r.weights_MiB),st=GB(s.start),adam=st-w,act=GB(s.after_forward)-st,grad=GB(s.after_backward)-st,pk=GB(s.peak);
  const frames=[
    {segs:[],cap:'heron, batch 64 × 256, mixed precision: GPU memory in GB. Nothing yet.'},
    {segs:[['weights (fp32)',w,'var(--c1)']],cap:'Weights: '+w.toFixed(2)+' GB.'},
    {segs:[['weights',w,'var(--c1)'],['Adam m, v',adam,'var(--c4)']],cap:'Plus Adam state: '+st.toFixed(2)+' GB, held between steps.'},
    {segs:[['weights',w,'var(--c1)'],['Adam m, v',adam,'var(--c4)'],['activations',act,'var(--c3)']],cap:'After forward: activations '+act.toFixed(2)+' GB.'},
    {segs:[['weights',w,'var(--c1)'],['Adam m, v',adam,'var(--c4)'],['activations',pk-st-grad,'var(--c3)'],['gradients',grad,'var(--c2)']],cap:'The peak, early in backward: '+pk.toFixed(2)+' GB, gradients '+grad.toFixed(2)+' GB beside activations not yet freed.'},
    {segs:[['weights',w,'var(--c1)'],['Adam m, v',adam,'var(--c4)'],['gradients',grad,'var(--c2)']],cap:'After the step: '+GB(s.after_step).toFixed(2)+' GB = 16 bytes per weight.'},
    {segs:[['weights',w,'var(--c1)'],['Adam m, v',adam,'var(--c4)']],cap:'After zero_grad: '+GB(s.after_zero_grad).toFixed(2)+' GB until the next forward.'}];
  const top=pk*1.08;
  function draw(i){const W=RD.width(el),narrow=W<480,L=0,pw=W-4,f=frames[i];let b='';const X=v=>L+v/top*pw;
    for(let g=0;g<=top;g+=(top>12?4:2)){b+='<line x1="'+r1(X(g))+'" x2="'+r1(X(g))+'" y1="18" y2="66" stroke="var(--line)"/>'+T(X(g)+(g?0:2),80,g+' GB',{fs:11,a:g?'middle':'start',fill:'var(--mute)'})}
    let x=0;f.segs.forEach((sg,k)=>{const nx=x+sg[1];b+='<rect class="'+(k===f.segs.length-1&&i>0?'rd-new':'')+'" x="'+r1(X(x))+'" y="24" width="'+r1(Math.max(1,X(nx)-X(x)))+'" height="36" rx="4" fill="'+sg[2]+'" fill-opacity=".75"/>';
      if(X(nx)-X(x)>(narrow?44:70))b+=T((X(x)+X(nx))/2,46,sg[0],{fs:11.5,a:'middle',w:600});x=nx});
    b+=T(pw,14,x.toFixed(2)+' GB held',{fs:12,a:'end',w:600});
    [['weights','var(--c1)'],['Adam m, v','var(--c4)'],['activations','var(--c3)'],['gradients','var(--c2)']].forEach((g,j)=>{const lx=narrow?(j%2)*130:j*120,ly=narrow?94+Math.floor(j/2)*18:94;b+=R(lx,ly,10,10,g[1],' fill-opacity=".75"')+T(lx+14,ly+9,g[0],{fs:11})});
    el.innerHTML=SVG(W,narrow?128:110,b,'heron GPU memory at one point of a training step');$('pm-f4-cap').textContent=f.cap}
  const an=RD.anim({card:'pm-c4',ctl:'pm-f4-ctl',n:frames.length,draw,list:'sx-f4',label:'Step of the memory ledger'});
  RD.onResize(()=>an.redraw());})();

// ---- figure 5: what one heron block saves
reg(function(){const el=$('pm-f5');if(!el||!D.blockKinds)return;const W=RD.width(el),narrow=W<480,k=D.blockKinds;let b='';
  const mx=Math.max(...k.map(x=>x[1])),lw=narrow?130:190,pw=W-lw-60;
  k.forEach((x,i)=>{const y=6+i*24;b+=T(lw-6,y+14,x[0],{fs:11.5,a:'end'})+R(lw,y,pw*x[1]/mx,18,x[2]==='fp32'?'var(--c1)':'var(--c2)',' rx="3" fill-opacity=".7"')+T(lw+pw*x[1]/mx+4,y+14,x[1].toFixed(0)+' MB',{fs:11.5})});
  const H=6+k.length*24+20;b+=T(lw,H-4,'blue: fp32 (4 bytes); orange: bf16 (2 bytes)',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,H,b,'Bytes one heron block saves for backward, by kind')});

// ---- figure 6: heron peak memory against batch
reg(function(){const el=$('pm-f6');if(!el||!D.batch)return;const rows=D.batch.rows,tot=GB(D.batch.total_MiB);
  const ser=[['fp32',false,'fp32','var(--c1)'],['bf16',false,'mixed precision','var(--c2)'],['bf16',true,'mixed + checkpointing','var(--c3)']];
  const runs=ser.map(s=>({name:s[2],color:s[3],points:rows.filter(r=>r.prec===s[0]&&r.ckpt===s[1]&&!r.oom).map(r=>[r.batch,GB(r.peak_MiB)])}));
  runs.forEach(r=>r.points.length===1&&(r.dots=true));
  LTWD.draw(el,'lossCurves',{runs,logX:true,xLabel:'batch (windows of 256 tokens)',yLabel:'peak memory (GB)',yRange:[0,Math.max(36,tot+3)],hlines:[{y:tot,label:'GPU: '+tot.toFixed(1)+' GB',color:'var(--bad)'}],xFmt:v=>String(Math.round(v)),yFmt:v=>String(Math.round(v))})});

// ---- figure 7: tokens/s and MFU by model and setting
reg(function(){const el=$('pm-f7');if(!el||!D.speedRows)return;const W=RD.width(el),narrow=W<480,S=D.speedRows;let b='';
  const sets=[['fp32','fp32','var(--c1)'],['tf32','TF32','var(--c5)'],['bf16','bf16','var(--c2)'],['compile','bf16 + compile','var(--c3)']];
  const sizes=['wren','robin','heron'],lw=narrow?44:56,pw=W-lw-58,bh=11,gp=4;let y=4;
  sizes.forEach(sz=>{b+=T(0,y+28,sz,{fs:12.5,w:600});sets.forEach((st,j)=>{const r=S[sz]&&S[sz][st[0]];if(!r)return;const yy=y+j*(bh+gp);
    b+=R(lw,yy,pw*r.mfu,bh,st[2],' rx="2" fill-opacity=".75"')+T(lw+pw*r.mfu+4,yy+bh-1,(r.mfu*100).toFixed(0)+'%',{fs:11})});y+=sets.length*(bh+gp)+12});
  sets.forEach((st,j)=>{const lx=narrow?(j%2)*120:lw+j*110,ly=narrow?y+Math.floor(j/2)*18:y;b+=R(lx,ly+2,10,10,st[2],' fill-opacity=".75"')+T(lx+14,ly+11,st[1],{fs:11})});if(narrow)y+=18;
  b+=T(lw,y+30,'bar length: MFU (share of the units\' peak)',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,y+36,b,'MFU of wren, robin and heron in four settings')});

// ---- the pipeline, pretraining lit
reg(function(){const el=$('pm-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'pretrain'})});

})();
