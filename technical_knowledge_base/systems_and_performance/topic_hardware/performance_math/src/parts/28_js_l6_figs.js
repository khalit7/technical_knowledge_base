// ---- Lesson 6 (Reading tab): every figure, drawn from window.L6 (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const P=window.L6,$=id=>document.getElementById(id),D=window.HWWD;
  if(!P){window.__jsErr&&window.__jsErr('lesson 6 data missing');return}
  const r1=v=>(+v).toFixed(1);
  const esc=s=>String(s);
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const svg=(w,h,b,label)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+label+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
  const f0=v=>Math.round(v).toLocaleString('en-US');
  const W=el=>Math.min(640,RD.width(el));
  const GREY='var(--mute)',C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',C6='var(--c6)';
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}}));RD.onResize(()=>draws.forEach(f=>f()));

  // linear horizontal bars: rows [{label, v, c, txt, floor}]
  function bars(el,rows,o){const w=W(el),nar=w<480,lw=o.lw||(nar?Math.min(130,w*0.4):Math.min(210,w*0.36)),rh=nar?32:30,top=6,H=top+rows.length*rh+30;
    const x0=lw+8,pw=w-x0-(nar?52:70),sx=v=>x0+pw*v/o.max;let b='';
    (o.ticks||[]).forEach(v=>{const x=sx(v);b+=line(x,top,x,top+rows.length*rh,'var(--line)')+T(x,top+rows.length*rh+14,o.tick?o.tick(v):f0(v),{fs:10.5,a:'middle',fill:GREY})});
    rows.forEach((r,i)=>{const y=top+i*rh;b+=T(lw,y+rh*0.62,nar&&r.short?r.short:r.label,{fs:nar?10.5:11.5,a:'end'});
      b+=rect(x0,y+rh*0.2,sx(r.v)-x0,rh*0.6,r.c,{rx:3,op:r.op!=null?r.op:0.9});
      if(r.floor!=null){const xf=sx(r.floor);b+=line(xf,y+rh*0.08,xf,y+rh*0.92,'var(--ink)',{w:2.5})}
      b+=T(Math.max(sx(r.v),r.floor!=null?sx(r.floor):0)+5,y+rh*0.62,r.txt,{fs:nar?10.5:11.5,w:600,fill:r.c})});
    if(o.xl)b+=T(x0+pw/2,H-2,nar&&o.xls?o.xls:o.xl,{fs:10.5,a:'middle',fill:GREY});
    el.innerHTML=svg(w,H,b,o.label||'')}

  // opening: the bench card (world)
  reg(()=>{const el=$('l6-bench');if(el&&D)D.draw(el,'benchCard',{})});

  // section 1: FLOPs of one decode token by part
  reg(()=>{const el=$('l6-f1');if(!el)return;
    bars(el,[
      {label:'MLP',v:P.fwd_mflop_mlp,c:C1,txt:P.fwd_mflop_mlp.toFixed(1)},
      {label:'Output layer (tied table)',short:'Output layer',v:P.fwd_mflop_head,c:C2,txt:P.fwd_mflop_head.toFixed(1)},
      {label:'Attention projections',short:'Attn. projections',v:P.fwd_mflop_attn_proj,c:C3,txt:P.fwd_mflop_attn_proj.toFixed(1)},
      {label:'Attention, 129 positions',short:'Attention (129)',v:P.fwd_mflop_attn_core,c:C4,txt:P.fwd_mflop_attn_core.toFixed(1)},
      {label:'Normalisation',short:'Normalisation',v:P.fwd_mflop_norms,c:C5,txt:'0.1'},
      {label:'Input lookup',short:'Input lookup',v:0,c:GREY,txt:'0'}],
      {max:700,ticks:[0,200,400,600],xl:'millions of FLOPs for one token (total '+P.decode_gflop.toFixed(3)+' GFLOP)',xls:'MFLOP for one token',label:'FLOPs of one decode token by part'})});

  // section 2: training GFLOP per token, stacked, two lengths, 6N line
  reg(()=>{const el=$('l6-f2');if(!el)return;const w=W(el),nar=w<480,lw=nar?84:120,top=10,rh=nar?54:50,x0=lw+8,pw=w-x0-(nar?40:44),max=4.5,sx=v=>x0+pw*v/max;
    const segs=[['forward 2N',C1],['backward 4N',C3],['attention fwd',C4],['attention bwd',C2]];
    const rows=[['1,024 tokens',[P.two_n_gflop,2*P.two_n_gflop,P.s1k_attn_f_gflop_tok,P.s1k_attn_b_gflop_tok],P.s1k_gflop_tok],['4,096 tokens',[P.two_n_gflop,2*P.two_n_gflop,P.s4k_attn_f_gflop_tok,P.s4k_attn_b_gflop_tok],P.s4k_gflop_tok]];
    let b='';[0,1,2,3,4].forEach(v=>{const x=sx(v);b+=line(x,top,x,top+2*rh,'var(--line)')+T(x,top+2*rh+14,String(v),{fs:10.5,a:'middle',fill:GREY})});
    rows.forEach((r,i)=>{const y=top+i*rh;b+=T(lw,y+rh*0.45,r[0],{fs:nar?10.5:11.5,a:'end'})+T(lw,y+rh*0.45+13,'per sequence',{fs:10.5,a:'end',fill:GREY});let acc=0;
      r[1].forEach((v,k)=>{b+=rect(sx(acc),y+rh*0.18,sx(acc+v)-sx(acc),rh*0.5,segs[k][1],{op:0.88});acc+=v});
      b+=T(sx(acc)+4,y+rh*0.5,r[2].toFixed(3),{fs:11.5,w:600})});
    const x6=sx(P.six_n_gflop);b+=line(x6,top-4,x6,top+2*rh,'var(--ink)',{dash:'5 4',w:1.5})+T(x6,top+2*rh+28,'6N = '+P.six_n_gflop.toFixed(3),{fs:11,a:'middle',w:600});
    let lx=4,ly=top+2*rh+46;segs.forEach(([n,c])=>{const tw=n.length*6.4+22;if(lx+tw>w){lx=4;ly+=16}b+=rect(lx,ly-9,12,10,c,{rx:2})+T(lx+16,ly,n,{fs:11,fill:GREY});lx+=tw});
    el.innerHTML=svg(w,ly+6,b,'Training GFLOP per token by part at two sequence lengths')});

  // section 3: the step accounted, ms by group, floors as ticks
  reg(()=>{const el=$('l6-f3');if(!el)return;
    bars(el,[
      {label:'Matrix multiplications',short:'Matmuls',v:P.prof_mm_ms,floor:P.prof_mm_floor_ms,c:C1,txt:P.prof_mm_ms.toFixed(1)},
      {label:'Attention',short:'Attention',v:P.prof_att_ms,floor:P.prof_att_floor_ms,c:C4,txt:P.prof_att_ms.toFixed(1)},
      {label:'Elementwise, norms',short:'Elementwise',v:P.prof_elt_ms,c:C5,txt:P.prof_elt_ms.toFixed(1)},
      {label:'Copies, conversions',short:'Copies',v:P.prof_copy_ms,c:C6,txt:P.prof_copy_ms.toFixed(1)},
      {label:'Optimizer (AdamW)',short:'Optimizer',v:P.prof_opt_ms,floor:P.opt_floor_ms,c:C3,txt:P.prof_opt_ms.toFixed(1)},
      {label:'Gaps between kernels',short:'Gaps',v:P.prof_gap_ms,c:GREY,txt:P.prof_gap_ms.toFixed(1)}],
      {max:66,ticks:[0,20,40,60],xl:'ms per step (dark ticks: floors where the work is counted)',xls:'ms per step; dark ticks: floors',label:'One training step by kernel group against floors'})});

  // log-log line chart: series [{pts:[[x,y]], c, dots, line, dash}]
  function logPlot(el,o){const w=W(el),nar=w<480,H=nar?250:290,m={l:nar?52:62,r:14,t:12,b:40},pw=w-m.l-m.r,ph=H-m.t-m.b;
    const lx=v=>m.l+pw*(Math.log(v)-Math.log(o.x[0]))/(Math.log(o.x[1])-Math.log(o.x[0])),ly=v=>m.t+ph-ph*(Math.log10(v)-Math.log10(o.y[0]))/(Math.log10(o.y[1])-Math.log10(o.y[0]));
    let b='';o.yt.forEach(v=>{b+=line(m.l,ly(v),m.l+pw,ly(v),'var(--line)')+T(m.l-5,ly(v)+4,o.yf(v),{fs:10.5,a:'end',fill:GREY})});
    o.xt.forEach(v=>{b+=line(lx(v),m.t,lx(v),m.t+ph,'var(--line)')+T(lx(v),m.t+ph+14,String(v),{fs:10.5,a:'middle',fill:GREY})});
    b+=T(m.l+pw/2,H-6,o.xl,{fs:10.5,a:'middle',fill:GREY});
    o.series.forEach(s=>{if(s.line)b+='<polyline fill="none" stroke="'+s.c+'" stroke-width="2"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' points="'+s.pts.map(p=>r1(lx(p[0]))+','+r1(ly(p[1]))).join(' ')+'"/>';
      if(s.dots)s.pts.forEach(p=>{b+='<circle cx="'+r1(lx(p[0]))+'" cy="'+r1(ly(p[1]))+'" r="3.5" fill="'+s.c+'"/>'});
      if(s.name){const p=s.pts[s.lab||0];b+=T(lx(p[0])+(s.dx||6),ly(p[1])+(s.dy||-8),s.name,{fs:11,w:600,fill:s.c,cls:'halo',a:s.a})}});
    el.innerHTML=svg(w,H,b,o.label)}

  // section 4: decode tokens/s against batch, measured and ceiling
  reg(()=>{const el=$('l6-f4');if(!el)return;const R=P.dec_rows;
    logPlot(el,{x:[0.8,80],y:[200,200000],xt:[1,2,4,8,16,32,64],yt:[1e3,1e4,1e5],yf:v=>v>=1e3?(v/1e3)+'k':String(v),xl:'batch (sequences per step, log scale)',label:'Decode tokens per second against batch',
      series:[{pts:R.map(r=>[r[0],r[2]]),c:'var(--ink)',line:1,dash:'5 4',name:'ceiling: batch ÷ memory floor',lab:4,dx:-8,dy:-12,a:'end'},{pts:R.map(r=>[r[0],r[1]]),c:C1,line:1,dots:1,name:'measured (CUDA graph)',lab:2,dx:8,dy:16}]})});

  // section 5: GPU-hours and dollars, three chips
  reg(()=>{const el=$('l6-f5');if(!el)return;const w=W(el);
    const half=document.createElement('div'),half2=document.createElement('div');el.innerHTML='';el.appendChild(half);el.appendChild(half2);
    const rows=[['RTX 5090, bench',P.bench_gpu_h,P.bench_usd,C2],['H100 SXM, 40%',P.h100_gpu_h,P.h100_usd,C1],['B200, 40%',P.b200_gpu_h,P.b200_usd,C3]];
    bars(half,rows.map(r=>({label:r[0],v:r[1]/1e3,c:r[3],txt:f0(r[1]/1e3)+'k h'})),{max:160,ticks:[0,50,100,150],xl:'GPU-hours (thousands)',label:'GPU-hours for 18 trillion tokens'});
    bars(half2,rows.map(r=>({label:r[0],v:r[2]/1e3,c:r[3],txt:'$'+f0(r[2]/1e3)+'k'})),{max:220,ticks:[0,100,200],xl:'cost before goodput (thousands of dollars)',label:'Cost of 18 trillion tokens'})});

  // section 6: dollars per million tokens against batch
  reg(()=>{const el=$('l6-f6');if(!el)return;const R=P.fleet_rows;
    logPlot(el,{x:[0.8,80],y:[0.002,2],xt:[1,2,4,8,16,32,64],yt:[0.01,0.1,1],yf:v=>'$'+v,xl:'batch (sequences per step, log scale)',label:'Dollars per million decode tokens against batch',
      series:[{pts:R.map(r=>[r[0],r[3]]),c:'var(--ink)',line:1,dash:'5 4',name:'at the ceiling',lab:5,dx:-40,dy:-10},{pts:R.map(r=>[r[0],r[2]]),c:C2,line:1,dots:1,name:'measured',lab:1,dx:8,dy:-8}]})});

  // summary: the zoom ladder (world), the whole GPU
  reg(()=>{const el=$('l6-ladder');if(el&&D)D.draw(el,'zoomLadder',{hl:['gpu'],width:W(el)})});
})();
