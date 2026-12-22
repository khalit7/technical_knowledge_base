// ---- Lesson 7 (Reading and Advanced tabs): every figure, drawn from window.L7 (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const L=window.L7,$=id=>document.getElementById(id),D=window.HWWD;
  if(!L||!D){window.__jsErr&&window.__jsErr('lesson data or world_draw.js missing');return}
  const svg=RD.svg,T=RD.t,f0=v=>Math.round(v).toLocaleString('en-US'),f1=v=>(+v).toFixed(1);
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const path=(pts,c,o)=>{o=o||{};if(!pts.length)return '';return '<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.w||2)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const dot=(x,y,r,fill,o)=>{o=o||{};return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'" stroke-width="2"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>{try{f()}catch(e){}}));RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
  // a plain x-y frame: returns scale functions and the grid markup
  function frame(w,h,xr,yr,o){o=o||{};const l=o.l||46,r=o.r||12,t=o.t||10,b=o.b||32;
    const sx=v=>l+(w-l-r)*(v-xr[0])/(xr[1]-xr[0]),sy=v=>t+(h-t-b)*(1-(v-yr[0])/(yr[1]-yr[0]));let g='';
    (o.xt||[]).forEach(v=>{g+=line(sx(v),t,sx(v),h-b,'var(--line)')+T(sx(v),h-b+14,o.xf?o.xf(v):v,{a:'middle',fs:10.5,fill:'var(--mute)'})});
    (o.yt||[]).forEach(v=>{g+=line(l,sy(v),w-r,sy(v),'var(--line)')+T(l-5,sy(v)+4,o.yf?o.yf(v):v,{a:'end',fs:10.5,fill:'var(--mute)'})});
    if(o.xl)g+=T((l+w-r)/2,h-4,o.xl,{a:'middle',fs:11,fill:'var(--mute)'});
    if(o.yl)g+=T(4,t-1>8?t-1:10,o.yl,{fs:11,fill:'var(--mute)'});
    return {sx,sy,g,l,r,t,b}}

  // ---- opening: each run's power against the clock it held (deep idle, 10.6 W at 195 MHz, sits below the plotted range)
  reg(()=>{const el=$('l7-open');if(!el)return;const w=W(el),h=Math.round(Math.min(300,w*.66)),nar=w<480;
    const lim=L.limit,dz=L.data[0],drr=L.data[L.data.length-1],t1=L.tokens[0];
    const pts=[{n:'decode, batch 1',w:t1.w,f:t1.mhz,c:'var(--c1)',o:[0,-10,'middle']},{n:'DRAM read',w:lim[3].w,f:lim[3].mhz,c:'var(--c5)',o:[0,18,'middle']},
      {n:'matmul, zeros',w:dz.w,f:dz.mhz,c:'var(--good)',o:[0,-10,'middle']},{n:'L1 stream (flag on)',w:lim[1].w,f:lim[1].mhz,c:'var(--c4)',o:[-9,4,'end']},
      {n:'matmul, random',w:drr.w,f:drr.mhz,c:'var(--acc)',o:[-9,4,'end']},{n:'fp32 matmul',w:L.l5_sus.fp32.w,f:L.l5_sus.fp32.mhz,c:'var(--c2)',o:[-9,4,'end']}];
    const F=frame(w,h,[150,650],[2100,3050],{l:46,t:16,b:34,xt:[200,300,400,500,600],yt:[2200,2400,2600,2800,3000],yf:v=>f0(v),xl:'board power (W)',yl:'clock (MHz)'});
    let g=F.g+line(F.sx(600),F.t,F.sx(600),h-F.b,'var(--bad)',{dash:'5 4',w:1.5})+(nar?'':T(F.sx(600)-4,F.t+8,'600 W cap',{a:'end',fs:10.5,fill:'var(--bad)'}));
    pts.forEach(p=>{const x=F.sx(p.w),y=F.sy(p.f);g+=dot(x,y,5,p.c)+T(x+p.o[0],y+p.o[1],p.n,{a:p.o[2],fs:nar?10:11,fill:'var(--ink)'})});
    el.innerHTML=svg(w,h,g,'Board power against held clock for six runs on GPU 0')});

  // ---- section 1: data patterns, power and clock
  reg(()=>{const el=$('l7-data');if(!el)return;const w=W(el),nar=w<480,rows=L.data,rh=nar?40:34,lx=nar?118:150,h=rows.length*rh+40;
    const sx=v=>lx+(w-lx-60)*(v/650);let g='';
    [0,200,400,600].forEach(v=>{g+=line(sx(v),6,sx(v),rows.length*rh+8,'var(--line)')+T(sx(v),rows.length*rh+22,v+' W',{a:'middle',fs:10.5,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=10+i*rh;g+=T(4,y+13,r.name,{fs:nar?10.5:11.5});
      g+=rect(lx,y+2,sx(r.w)-lx,14,r.capped?'var(--acc)':'var(--good)',{rx:2,op:.85});
      g+=T(sx(r.w)+4,y+13,f0(r.w)+' W',{fs:10.5});
      g+=T(lx,y+30,f0(r.mhz)+' MHz, '+f1(r.tflops)+' TFLOP/s',{fs:10.5,fill:'var(--mute)'})});
    g+=line(sx(600),4,sx(600),rows.length*rh+8,'var(--bad)',{dash:'5 4',w:1.5});
    g+=T(4,rows.length*rh+36,'green: flag clear; blue: power-capped (the flag set)',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'Board power and clock for eight input patterns of the same matmul')});

  // ---- section 1: one wire switching (schematic)
  reg(()=>{const el=$('l7-wire');if(!el)return;const w=W(el),nar=w<480,h=nar?276:150,col=nar?w:w/2;let g='';
    const panel=(x0,y0,k)=>{const cw=col-20,cx=x0+cw*0.42,top=y0+26,bot=y0+112;let s='';
      s+=T(x0,y0+14,k?'1 \u2192 0: the wire empties':'0 \u2192 1: the wire charges',{fs:12,w:600});
      s+=line(x0,top,x0+cw*0.8,top,'var(--ink)',{w:1.5})+T(x0+cw*0.8+4,top+4,'V',{fs:11});
      s+=line(x0,bot,x0+cw*0.8,bot,'var(--ink)',{w:1.5})+T(x0+cw*0.8+4,bot+4,'0',{fs:11});
      s+=line(cx,top,cx,y0+56,'var(--ink)')+rect(cx-10,y0+56,20,16,k?'var(--soft)':'var(--acc)',{rx:3,op:k?1:.8})+line(cx,y0+72,cx,y0+80,'var(--ink)');
      s+=line(cx,y0+80,cx,y0+84,'var(--ink)')+rect(cx-10,y0+84,20,16,k?'var(--c4)':'var(--soft)',{rx:3,op:k?.8:1})+line(cx,y0+100,cx,bot,'var(--ink)');
      s+=line(cx,y0+78,cx+cw*0.25,y0+78,'var(--ink)')+line(cx+cw*0.25-9,y0+74,cx+cw*0.25+9,y0+74,'var(--ink)',{w:2.5})+line(cx+cw*0.25-9,y0+82,cx+cw*0.25+9,y0+82,'var(--ink)',{w:2.5});
      s+=T(cx+cw*0.25+12,y0+81,'C',{fs:11,w:600});
      s+=T(cx-16,y0+68,k?'off':'on',{a:'end',fs:10.5,fill:'var(--mute)'})+T(cx-16,y0+96,k?'on':'off',{a:'end',fs:10.5,fill:'var(--mute)'});
      s+=T(x0,bot+18,k?'stored \u00bdCV\u00b2 lost to ground':'CV\u00b2 drawn: \u00bd heat, \u00bd stored',{fs:10.5,fill:k?'var(--c4)':'var(--acc)'});
      return s};
    g+=panel(6,0,0)+(nar?panel(6,140,1):panel(col+6,0,1));
    el.innerHTML=svg(w,h,g,'Schematic: a wire charging from the supply and emptying to ground')});

  // ---- section 2: idle trace (power and clock against time)
  function tracePlot(el,tr,o){const w=W(el),h=o.h||250,top=Math.round(h*.52);let g='';const tmax=o.tmax||tr[tr.length-1][0];
    const P=frame(w,top,[0,tmax],[0,o.pmax||650],{t:12,b:8,yt:o.pt||[0,200,400,600],yl:'board power (W)'});
    const C=frame(w,h,[0,tmax],[0,3200],{t:top+14,b:30,yt:[0,1000,2000,3000],yf:v=>f0(v),xt:o.xt,xf:v=>v+' s',yl:'',xl:'time (s)'});
    g+=P.g+C.g+T(4,top+12,'clock (MHz)',{fs:11,fill:'var(--mute)'});
    if(o.shade){tr.forEach((p,i)=>{if(p[o.flagCol]&4){const n=tr[i+1]||p;g+=rect(P.sx(p[0]),P.t,P.sx(n[0])-P.sx(p[0])+.5,top-P.t-P.b,'var(--acc)',{op:.12})}})}
    if(o.lim)g+=line(P.l,P.sy(600),w-P.r,P.sy(600),'var(--bad)',{dash:'5 4',w:1.2});
    if(o.inst)g+=path(tr.filter(p=>p[3]!=null).map(p=>[P.sx(p[0]),P.sy(p[3])]),'var(--c2)',{w:1.2,op:.9});
    g+=path(tr.map(p=>[P.sx(p[0]),P.sy(p[2])]),'var(--acc)',{w:2.2});
    g+=path(tr.map(p=>[C.sx(p[0]),C.sy(p[1])]),'var(--c1)',{w:2.2});
    (o.notes||[]).forEach(n=>{g+=T(P.sx(n[0]),P.sy(n[1]),n[2],{fs:10.5,a:n[3]||'start',fill:'var(--ink)'})});
    if(o.cursor!=null){const x=P.sx(o.cursor);g+=line(x,P.t,x,h-C.b,'var(--ink)',{dash:'3 3'})}
    return svg(w,h,g,o.label||'')}
  reg(()=>{const el=$('l7-idle');if(!el)return;const I=L.idle;
    el.innerHTML=tracePlot(el,L.idle_trace,{tmax:28,xt:[0,5,10,15,20,25],lim:true,label:'Board power and clock after the work stops',
      notes:[[0.3,560,'600 W'],[4.3,140,f0(I.ready_w)+' W'],[9,105,f1(I.mid_w)+' W'],[22,70,f1(I.deep_w)+' W']]})});

  // ---- section 4: the boost stepper (first 6 s of the same trace)
  (function(){const card=$('l7-boost-card'),el=$('l7-boost-fig'),cap=$('l7-boost-cap');if(!card||!el)return;
    const tr=L.idle_trace.filter(p=>p[0]<=6.2),we=L.idle_work_end;
    const S=[{t:0,h:'The setup',p:'GPU 0, limit 600 W; the random matmul starts at about 1.0 s.'},
      {t:1.34,h:'The work starts',p:'The clock is still at 2,932 MHz; the readings have not caught up.'},
      {t:1.86,h:'Over the limit',p:'Flag set; clock 2,850 MHz; the instant field shows at least '+L.start.inst_peak+' W.'},
      {t:2.3,h:'At the limit',p:'About 0.9 s after the start: '+f0(L.start.settle_mhz)+' MHz and 600 W.'},
      {t:we,h:'Held there',p:'2,655 MHz and 600.0 W to the end of the work, the flag set throughout.'},
      {t:6.1,h:'The work ends',p:'Power falls to '+L.idle.ready_w+' W, the flag clears, the clock returns to 2,955 MHz.'}];
    const draw=i=>{const s=S[i];el.innerHTML=tracePlot(el,tr.filter(p=>p[0]<=Math.max(s.t,0.05)),{tmax:6.2,xt:[0,1,2,3,4,5,6],lim:true,inst:true,shade:true,flagCol:6,cursor:s.t,h:240,
        label:'The power limit pulling the clock down during the first seconds of a matmul'});
      cap.innerHTML='<div class="t">'+(i+1)+'. '+s.h+'</div><p>'+s.p+'</p>'};
    RD.anim({card:'l7-boost-card',ctl:'l7-boost-ctl',n:S.length,draw,ms:3800,label:'Step',list:'sx-boost'})})();

  // ---- section 3: the V-f points
  function vfPlot(el,pts,o){const w=W(el),h=Math.round(Math.min(290,w*.6));const xr=o.xr||[2600,2860],yr=o.yr||[560,760];
    const F=frame(w,h,xr,yr,{l:46,t:14,b:34,xt:o.xt||[2600,2700,2800],xf:v=>f0(v),yt:[600,650,700,750],xl:'clock (MHz)',yl:'burst power (W)'});
    let g=F.g;const f0_=L.duty[0].mhz,p0=L.duty[0].burst_w,k=L.k_fit;const cur=[],lin=[];
    for(let f=xr[0];f<=xr[1];f+=5){cur.push([F.sx(f),F.sy(p0*Math.pow(f/f0_,k))]);lin.push([F.sx(f),F.sy(p0*f/f0_)])}
    g+=path(cur.filter(p=>p[1]>=F.t),'var(--acc)',{w:2})+path(lin,'var(--mute)',{w:1.5,dash:'5 4'});
    pts.forEach(p=>{const x=F.sx(p.mhz);g+=line(x,F.sy(p.burst_w_lo),x,F.sy(p.burst_w_hi),'var(--ink)',{w:1.5})+dot(x,F.sy(p.burst_w),5,p.duty>=0.8?'var(--c1)':'var(--c4)');
      g+=T(x+7,F.sy(p.burst_w)+(o.lab?4:-8),(o.lab?Math.round(p.duty*100)+'%':f0(p.burst_w)+' W'),{fs:10.5})});
    g+=T(F.l+6,F.t+12,'power \u221d clock^'+f1(k),{fs:10.5,fill:'var(--acc)'})+T(F.l+6,F.t+26,'power \u221d clock (fixed voltage)',{fs:10.5,fill:'var(--mute)'});
    return svg(w,h,g,o.label||'')}
  reg(()=>{const el=$('l7-vfc');if(el)el.innerHTML=vfPlot(el,L.duty,{label:'Derived burst power at three clocks with a fitted curve'})});
  reg(()=>{const el=$('ad-duty');if(el)el.innerHTML=vfPlot(el,L.duty_all.filter(p=>p.duty>=0.4),{xr:[2600,2940],xt:[2600,2700,2800,2900],lab:true,label:'Derived burst power for every busy fraction'})});

  // ---- section 3: bursts and pauses (schematic, to scale in time)
  reg(()=>{const el=$('l7-duty');if(!el)return;const w=W(el),h=120,b=L.cap.burst_ms[0],busy=L.duty[2].busy,gap=b*(1/busy-1),span=4*(b+gap);
    const sx=v=>10+(w-20)*v/span,sy=v=>96-80*v/760;let g='';
    for(let i=0;i<4;i++){const x=i*(b+gap);g+=rect(sx(x),sy(L.duty[2].burst_w),sx(x+b)-sx(x),96-sy(L.duty[2].burst_w),'var(--acc)',{op:.8})+rect(sx(x+b),sy(L.vf.gap_w),sx(x+b+gap)-sx(x+b),96-sy(L.vf.gap_w),'var(--mute)',{op:.5})}
    g+=line(10,sy(L.duty[2].avg_w),w-10,sy(L.duty[2].avg_w),'var(--ink)',{dash:'5 4'})+T(w-12,sy(L.duty[2].avg_w)-4,'average '+f1(L.duty[2].avg_w)+' W',{a:'end',fs:10.5});
    g+=line(10,96,w-10,96,'var(--line)')+T(sx(b/2),sy(L.duty[2].burst_w)+14,L.duty[2].burst_w+' W',{a:'middle',fs:10.5,fill:'#fff'});
    g+=T(10,112,'burst '+f1(b)+' ms, pause '+f1(gap)+' ms (busy '+Math.round(busy*1000)/10+'%)',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'Schematic of bursts and pauses with their average')});

  // ---- section 5: the two points as percentages, and the slider
  reg(()=>{const el=$('l7-capbars');if(!el)return;const c=L.cap,w=W(el),rows=[['power',c.lo_w/c.hi_w],['speed (TFLOP/s)',c.lo_tflops/c.hi_tflops],['energy per FLOP',c.pj_lo/c.pj_hi]];
    const lx=w<480?110:130,sx=v=>lx+(w-lx-60)*v,rh=40,h=rows.length*rh+30;let g='';
    rows.forEach((r,i)=>{const y=8+i*rh;g+=T(4,y+14,r[0],{fs:11.5});g+=rect(lx,y+2,sx(1)-lx,12,'var(--line)',{rx:2})+rect(lx,y+18,sx(r[1])-lx,12,'var(--acc)',{rx:2});
      g+=T(sx(1)+4,y+12,'100%',{fs:10.5,fill:'var(--mute)'})+T(sx(r[1])+4,y+28,Math.round(r[1]*100)+'%',{fs:10.5})});
    g+=T(4,h-6,'grey: '+c.hi_w+' W at '+f0(c.hi_mhz)+' MHz (100%); blue: '+c.lo_w+' W at '+f0(c.lo_mhz)+' MHz',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'Power, speed and energy per FLOP at the 600 W limit as a share of the 80%-busy point')});
  (function(){const inp=$('l7-cap-in'),out=$('l7-cap-out'),v=$('l7-cap-v');if(!inp)return;const c=L.cap,f0_=L.duty[0].mhz,p0=L.duty[0].burst_w,k=L.k_fit;
    const upd=()=>{const cap=+inp.value;v.textContent=cap+' W';const f=f0_*Math.pow(cap/p0,1/k);
      const tf=c.lo_tflops+(c.hi_tflops-c.lo_tflops)*(f-c.lo_mhz)/(c.hi_mhz-c.lo_mhz);const pj=cap/tf;
      out.innerHTML='clock about <b>'+f0(f)+' MHz</b> &middot; about <b>'+f1(tf)+' TFLOP/s</b> ('+Math.round((1-tf/c.hi_tflops)*100)+'% under the 80% point) &middot; about <b>'+pj.toFixed(2)+' pJ per FLOP</b> ('+Math.round((1-pj/c.pj_hi)*100)+'% less energy)'};
    inp.addEventListener('input',upd);upd()})();

  // ---- section 6: the warm run
  reg(()=>{const el=$('l7-warm');if(!el)return;const tr=L.warm_trace,w=W(el),h=300;let g='';const h1=110,h2=190;
    const A=frame(w,h1,[0,60],[30,95],{t:12,b:8,yt:[40,60,80],yl:'chip temperature (C)'});
    const B=frame(w,h2,[0,60],[0,100],{t:h1+14,b:8,yt:[0,50,100],yf:v=>v+'%'});
    const C=frame(w,h,[0,60],[2880,2960],{t:h2+14,b:30,yt:[2900,2950],yf:v=>f0(v),xt:[0,10,20,30,40,50,60],xf:v=>v+' s',xl:'time (s)'});
    g+=A.g+B.g+C.g+T(w-14,h1+24,'fan speed',{a:'end',fs:11,fill:'var(--mute)'})+T(4,h2+12,'clock (MHz)',{fs:11,fill:'var(--mute)'});
    g+=line(A.l,A.sy(90),w-A.r,A.sy(90),'var(--bad)',{dash:'5 4',w:1.2})+T(w-A.r-2,A.sy(90)-3,'90 C max operating',{a:'end',fs:10.5,fill:'var(--bad)'});
    g+=path(tr.map(p=>[A.sx(p[0]),A.sy(p[3])]),'var(--c4)',{w:2.2})+path(tr.filter(p=>p[4]!=null).map(p=>[B.sx(p[0]),B.sy(p[4])]),'var(--c5)',{w:2})+path(tr.filter(p=>p[1]>2800).map(p=>[C.sx(p[0]),C.sy(p[1])]),'var(--c1)',{w:2.2});
    g+=T(A.sx(58),A.sy(L.warm.end_temp)+14,L.warm.end_temp+' C',{a:'end',fs:10.5})+T(w-14,C.sy(2917)+14,'2,932 \u2192 2,917 MHz at '+L.warm.step_temp+' C, no flag',{a:'end',fs:10.5});
    el.innerHTML=svg(w,h,g,'Temperature, fan speed and clock over one minute of a matmul')});

  // ---- section 7: energy per token (log), datasheet pJ per FLOP, the token's watts
  reg(()=>{const el=$('l7-tokc');if(!el)return;const w=W(el),nar=w<480,rows=L.tokens,rh=nar?30:26,lx=nar?130:170,h=rows.length*rh+34;
    const lg=Math.log10,sx=v=>lx+(w-lx-62)*(lg(v)-0)/(lg(10000)-0);let g='';
    [1,10,100,1000,10000].forEach(v=>{g+=line(sx(v),4,sx(v),rows.length*rh+6,'var(--line)')+T(sx(v),rows.length*rh+20,(v>=1000?(v/1000)+' J':v+' mJ'),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=8+i*rh,nm=(r.model==='qwen7b'?'7B':'0.5B')+' '+r.mode+' '+(r.mode==='prefill'?'('+r.batch+' prompts)':'b'+r.batch);
      g+=T(4,y+12,nm,{fs:nar?10.5:11.5});g+=rect(lx,y+2,sx(r.mj)-lx,13,r.model==='qwen7b'?'var(--c2)':(r.mode==='prefill'?'var(--good)':'var(--acc)'),{rx:2,op:.85});
      g+=T(sx(r.mj)+4,y+12,(r.mj>=1000?(r.mj/1000).toFixed(2)+' J':(r.mj>=100?f0(r.mj):r.mj)+' mJ'),{fs:10.5})});
    el.innerHTML=svg(w,h,g,'Energy per token for each run, log scale')});
  reg(()=>{const el=$('l7-pubc');if(!el)return;const w=W(el),nar=w<480,rows=L.pub,rh=28,lx=nar?132:170,h=rows.length*rh+44,sx=v=>lx+(w-lx-50)*v/3;let g='';
    [0,1,2,3].forEach(v=>{g+=line(sx(v),4,sx(v),rows.length*rh+10,'var(--line)')+T(sx(v),rows.length*rh+24,v+' pJ',{a:'middle',fs:10.5,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=8+i*rh;g+=T(4,y+12,r.chip,{fs:nar?10.5:11.5});g+=rect(lx,y+2,sx(r.pj)-lx,13,i===4?'var(--c4)':'var(--c1)',{rx:2,op:.85})+T(sx(r.pj)+4,y+12,r.pj.toFixed(2),{fs:10.5})});
    const yb=8+4*rh;g+=line(sx(L.matmul_pj),yb-2,sx(L.matmul_pj),yb+18,'var(--ink)',{w:2})+T(lx,rows.length*rh+38,'black tick: measured at 600 W, '+L.matmul_pj+' pJ',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'Energy per dense bf16 FLOP at each chip\'s stated power')});
  reg(()=>{const el=$('l7-tokw');if(!el)return;const w=W(el),t=L.tokens[0],rd=L.idle.ready_w,lx=10,sx=v=>lx+(w-30)*v/600,h=92;let g='';
    g+=rect(lx,20,sx(rd)-lx,26,'var(--mute)',{op:.55})+rect(sx(rd),20,sx(t.w)-sx(rd),26,'var(--acc)',{op:.85});
    g+=line(sx(600),12,sx(600),56,'var(--bad)',{dash:'5 4',w:1.5})+T(sx(600)-3,12,'600 W limit',{a:'end',fs:10.5,fill:'var(--bad)'});
    g+=T(lx+4,38,rd+' W ready',{fs:10.5,fill:'#fff'})+T(sx(t.w)+4,38,f1(t.w)+' W in all',{fs:10.5});
    g+=T(lx,72,f0(t.w-rd)+' W with the work: about '+L.tok_dram_w+' W the weights from DRAM, '+L.tok_rest_w+' W not split',{fs:10.5,fill:'var(--mute)'})+T(lx,88,t.mj+' mJ per token at '+f0(t.tps)+' tokens/s',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'The batch-1 token\'s power split into the ready floor and the rest')});
  reg(()=>{const el=$('l7-zoom');if(el)D.draw(el,'zoomLadder',{hl:'gpu',width:W(el)})});

  // ---- Advanced
  const tbl=(head,rows)=>'<table class="dl-t"><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(i?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>').join('')+'</table>';
  reg(()=>{const el=$('ad-data-t');if(el)el.innerHTML=tbl(['Values','Board power','Clock','TFLOP/s','per GHz','Capped'],L.data.map(r=>[r.name,f0(r.w)+' W',f0(r.mhz)+' MHz',f1(r.tflops),f1(r.tf_per_ghz),r.capped?'yes':'no']))});
  reg(()=>{const el=$('ad-duty-t');if(el)el.innerHTML=tbl(['Busy','Clock','Board average','Burst power (range)','Burst TFLOP/s','Flag set'],L.duty_all.map((r,i)=>[f1(r.busy*100)+'%',f0(r.mhz)+' MHz',f1(r.avg_w)+' W',r.burst_w+' W ('+r.burst_w_lo+' to '+r.burst_w_hi+')',f1(L.duty_burst[i].tflops),Math.round(r.capped_frac*100)+'%']))});
  reg(()=>{const el=$('ad-gen-t');if(el)el.innerHTML=tbl(['Chip (year)','Power (kind)','Dense bf16 TFLOP/s','pJ per FLOP'],L.gen.map(r=>[r.chip+' ('+r.year+')',f0(r.w)+' W ('+r.kind+')',r.tf.toLocaleString('en-US'),r.pj.toFixed(2)]))});
  reg(()=>{const el=$('ad-readc');if(!el)return;el.innerHTML=tracePlot(el,L.idle_trace.filter(p=>p[0]<=6.2),{tmax:6.2,xt:[0,2,4,6],inst:true,lim:true,h:220,label:'The board power reading and the instant field'})});
  reg(()=>{const el=$('ad-secc');if(!el)return;const w=W(el),h=Math.round(Math.min(280,w*.6));
    const lim=L.limit,z=L.l5_zeros,pts=[[lim[0],'bf16 random',[-8,-8,'end']],[lim[1],'L1 stream',[8,4,'start']],[lim[2],'fp16 acc. fp16, zeros',[-8,-8,'end']],[lim[3],'DRAM read',[8,4,'start']],[{w:z.fp16acc16.w,mhz:z.fp16acc16.mhz,capped:z.fp16acc16.capped},'same, lesson 5',[8,14,'start']],[{w:z.mxfp8.w,mhz:z.mxfp8.mhz,capped:z.mxfp8.capped},'mxfp8 zeros',[8,4,'start']]];
    const F=frame(w,h,[350,650],[2200,3000],{xt:[400,500,600],yt:[2200,2400,2600,2800,3000],yf:v=>f0(v),xl:'board power (W)',yl:'clock (MHz)'});
    let g=F.g+line(F.sx(600),F.t,F.sx(600),h-F.b,'var(--bad)',{dash:'5 4',w:1.5});
    pts.forEach(([p,n,o])=>{const x=F.sx(p.w),y=F.sy(p.mhz);g+=p.capped?dot(x,y,5,'var(--acc)'):dot(x,y,4,'var(--bg)',{stroke:'var(--acc)'});g+=T(x+o[0],y+o[1],n,{a:o[2],fs:10.5})});
    el.innerHTML=svg(w,h,g,'Runs flagged as power-capped under 600 W')});
  (function(){const el=$('ad-genc'),seg=$('ad-gen-seg');if(!el)return;let m='w';
    const draw=()=>{const w=W(el),nar=w<480,rows=L.gen,rh=24,lx=nar?120:150,h=rows.length*rh+30,mx=m==='w'?2600:6.5,sx=v=>lx+(w-lx-50)*v/mx;let g='';
      rows.forEach((r,i)=>{const y=6+i*rh,v=m==='w'?r.w:r.pj;g+=T(4,y+12,r.chip+' '+r.year,{fs:nar?10:11});g+=rect(lx,y+2,sx(v)-lx,13,r.chip.indexOf('TPU')===0?'var(--c5)':(r.chip.indexOf('MI')===0?'var(--c2)':'var(--c1)'),{rx:2,op:r.chip.indexOf('announced')>0?.45:.85});
        g+=T(sx(v)+4,y+12,m==='w'?f0(v)+' W':v.toFixed(2),{fs:10.5})});
      g+=T(4,h-6,m==='w'?'stated power per chip':'pJ per dense bf16 FLOP at the stated power',{fs:10.5,fill:'var(--mute)'});
      el.innerHTML=svg(w,h,g,'Watts per chip and energy per FLOP by generation')};
    if(seg)RD.seg(seg,v=>{m=v;draw()});reg(draw)})();
  reg(()=>{const el=$('ad-tdpc');if(!el)return;const w=W(el),rows=[['Deep idle',L.idle.deep_w],['Ready, nothing running',L.idle.ready_w],['Decode, batch 1 (0.5B)',L.tokens[0].w],['DRAM read',L.limit[3].w],['Decode, batch 256 (0.5B)',L.tokens[3].w],['Matmul, zeros',L.data[0].w],['Prefill (0.5B)',L.tokens[4].w],['Matmul, random',600]];
    const lx=w<480?140:170,sx=v=>lx+(w-lx-50)*v/650,rh=24,h=rows.length*rh+30;let g='';
    rows.forEach((r,i)=>{const y=6+i*rh;g+=T(4,y+12,r[0],{fs:11});g+=rect(lx,y+2,sx(r[1])-lx,13,'var(--c1)',{rx:2,op:.85})+T(sx(r[1])+4,y+12,f0(r[1])+' W',{fs:10.5})});
    g+=line(sx(600),2,sx(600),rows.length*rh+6,'var(--bad)',{dash:'5 4',w:1.5})+line(sx(575),2,sx(575),rows.length*rh+6,'var(--mute)',{dash:'2 3'});
    g+=T(4,h-6,'red dashed: GPU 0\'s 600 W limit; grey dotted: the 575 W TGP',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'Measured board power of this lesson\'s runs against the limit')});
  reg(()=>{const el=$('ad-bench');if(el)D.draw(el,'benchCard',{})});
})();
