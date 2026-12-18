// ---- Lesson 4 (Reading tab): every figure, drawn from window.RF (src/code/l4_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const R=window.RF,$=id=>document.getElementById(id),D=window.HWWD;
  if(!R||!D){window.__jsErr&&window.__jsErr('lesson data or world_draw.js missing');return}
  const svg=RD.svg,T=RD.t,fm=D.fmt,f0=v=>Math.round(v).toLocaleString('en-US');
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  const row=m=>R.rows.find(r=>r.rows===m);
  const roofs=[{name:'bench, tensor cores',tflops:R.peak_tflops,gbps:R.bw_gbps,c:'var(--acc)'}];

  // a small log-log plot: o.x [lo,hi], o.y [lo,hi], o.xt / o.yt tick lists with labels, o.lines [{pts,c,dash,w}], o.dots [{x,y,c,r}], o.vlines [{x,c,label}]
  function loglog(o){const w=o.width,nar=w<480,H=nar?270:320,m={l:nar?44:54,r:10,t:12,b:44},pw=w-m.l-m.r,ph=H-m.t-m.b;
    const L=Math.log10,sx=v=>m.l+pw*(L(v)-L(o.x[0]))/(L(o.x[1])-L(o.x[0])),sy=v=>m.t+ph*(1-(L(v)-L(o.y[0]))/(L(o.y[1])-L(o.y[0])));
    let g='';(o.yt||[]).forEach(([v,s])=>{g+=line(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,s,{a:'end',fs:10.5,fill:'var(--mute)'})});
    (o.xt||[]).forEach(([v,s])=>{g+=line(sx(v),m.t,sx(v),m.t+ph,'var(--line)')+T(sx(v),m.t+ph+14,s,{a:'middle',fs:10.5,fill:'var(--mute)'})});
    g+=T(m.l+pw/2,H-8,o.xl,{a:'middle',fs:11,fill:'var(--mute)'});
    g+='<text x="12" y="'+(m.t+ph/2)+'" font-size="11" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 12 '+(m.t+ph/2)+')">'+o.yl+'</text>';
    (o.vlines||[]).forEach(v=>{g+=line(sx(v.x),m.t,sx(v.x),m.t+ph,v.c||'var(--mute)',{dash:'4 3',w:1.3});if(v.label)g+=T(sx(v.x)+4,m.t+12,v.label,{fs:10.5,fill:v.c||'var(--mute)'})});
    (o.lines||[]).forEach(l=>{g+='<polyline fill="none" stroke="'+l.c+'" stroke-width="'+(l.w||2)+'"'+(l.dash?' stroke-dasharray="'+l.dash+'"':'')+(l.op!=null?' opacity="'+l.op+'"':'')+' points="'+l.pts.map(p=>sx(p[0]).toFixed(1)+','+sy(p[1]).toFixed(1)).join(' ')+'"/>'});
    (o.dots||[]).forEach(d=>{g+='<circle cx="'+sx(d.x).toFixed(1)+'" cy="'+sy(d.y).toFixed(1)+'" r="'+(d.r||3.4)+'" fill="'+d.c+'" stroke="var(--card)" stroke-width="1"/>';if(d.label)g+=T(sx(d.x)+(d.a==='end'?-7:7),sy(d.y)+(d.dy||4),d.label,{fs:10.5,a:d.a||'start',w:600})});
    (o.notes||[]).forEach(n=>{g+=T(sx(n.x),sy(n.y),n.s,{fs:10.5,a:n.a||'start',fill:n.c||'var(--mute)',w:n.w})});
    return svg(w,H,g,o.label)}
  const leg=(items)=>'<div class="rf-leg">'+items.map(([c,s,dash])=>'<span><i style="background:'+c+(dash?';opacity:.6':'')+'"></i>'+s+'</span>').join('')+'</div>';

  // opening: the bench card (world)
  reg(()=>{const el=$('rf-bench');if(el)D.draw(el,'benchCard',{})});

  // section 1: three shapes of the same matmul, then an addition
  (function(){const box=$('rf-ai-svg');if(!box)return;
    const CASES=[null,{M:1},{M:128},{M:8192},{add:true}];
    function draw(i){const w=W(box),nar=w<480;let g='';const K=8192;
      if(i<4){const M=i===0?128:CASES[i].M,S=nar?92:130,sc=S/K,h=Math.max(3,M*sc),y0=24,gap=nar?18:30;
        const xx=8,xw=xx+S+gap,xo=xw+S+gap;
        g+=T(xx,14,'x: '+f0(M)+' × 8,192',{fs:11,w:600})+T(xw,14,'W: 8,192 × 8,192',{fs:11,w:600})+T(xo,14,'output: '+f0(M)+' × 8,192',{fs:11,w:600});
        g+=rect(xx,y0,S,h,'var(--c2)',{op:.8,rx:2})+T(xx+S+gap/2,y0+S/2+4,'×',{a:'middle',fs:16})+rect(xw,y0,S,S,'var(--acc)',{op:.8,rx:2})+T(xw+S+gap/2,y0+S/2+4,'=',{a:'middle',fs:16})+rect(xo,y0,S,h,'var(--c3)',{op:.8,rx:2});
        const bx=2*M*K,bw=2*K*K,bo=2*M*K,fl=2*M*K*K,mb=v=>(v/1e6).toLocaleString('en-US',{maximumFractionDigits:v<1e6?3:1})+' MB';
        const yb=y0+S+18;g+=T(xx,yb,mb(bx),{fs:11,fill:'var(--mute)'})+T(xw,yb,mb(bw),{fs:11,fill:'var(--mute)'})+T(xo,yb,mb(bo),{fs:11,fill:'var(--mute)'});
        if(i>0){const by=bx+bw+bo,I=fl/by;let y=yb+26;
          g+=T(8,y,'FLOPs 2MKN = '+(fl/1e9).toLocaleString('en-US',{maximumFractionDigits:fl<1e10?3:1})+' billion',{fs:12.5})+T(8,y+18,'bytes moved = '+mb(by),{fs:12.5})+T(8,y+38,'intensity = '+fm(I,1)+' FLOPs per byte',{fs:14,w:700,fill:'var(--acc)'});
          box.innerHTML=svg(w,y+46,g,'Matmul shapes and intensity')}else box.innerHTML=svg(w,yb+8,g,'Matmul shapes')}
      else{const S=nar?260:Math.min(420,w-20),y0=26,h=14;['a','b','c = a + b'].forEach((n,k)=>{g+=T(8,y0+k*28-4,n,{fs:11,w:600})+rect(8,y0+k*28,S,h,k<2?'var(--c2)':'var(--c3)',{op:.8,rx:2})});
        const y=y0+3*28+12;g+=T(8,y,'per element: 1 FLOP; read 2 + 2 bytes, write 2',{fs:12.5})+T(8,y+22,'intensity = 1 / 6 = 0.17 FLOPs per byte, at any length',{fs:14,w:700,fill:'var(--acc)'});
        box.innerHTML=svg(w,y+30,g,'An addition and its intensity')}
      const cap=['Setup: the input x (rows to scale), the weight W, the output; bytes moved under each, in bf16 (2 bytes per number).','1 row: every weight used once. 1.0 FLOPs per byte.','128 rows: the weight is read once for all 128 rows. 124 FLOPs per byte.','8,192 rows: input and output as big as the weight. 2,731 FLOPs per byte.','An elementwise addition: 1 FLOP per 6 bytes, below 1 at any size.'];
      $('rf-ai-cap').innerHTML=cap[i]}
    const an=RD.anim({card:'rf-ai-card',ctl:'rf-ai-ctl',n:5,draw,ms:4200,label:'Step',list:'sx-rf-ai'});RD.onResize(()=>an.redraw())})();

  // section 2: the roofline, built up, then the measured sweep
  (function(){const box=$('rf-roof-svg');if(!box)return;
    function draw(i){const w=W(box),nar=w<480;const r1=row(1),r8=row(8192),r16=row(16);
      let rf=i===0?[]:i===1?[{name:'memory roof',tflops:1e5,gbps:R.bw_gbps,c:'var(--c4)'}]:roofs;let pts=[];
      if(i===1)pts=[{ai:r1.ai,tflops:r1.tflops,label:'1 row: '+fm(r1.tflops)+' TFLOP/s',c:'var(--c2)',big:1}];
      if(i===2)pts=[{ai:r1.ai,tflops:r1.tflops,label:'1 row',c:'var(--c2)',big:1},{ai:r8.ai,tflops:r8.tflops,label:'8,192 rows: '+fm(r8.tflops),la:'end',dy:16,c:'var(--c2)',big:1}];
      if(i>=3)pts=R.rows.map(r=>({ai:r.ai,tflops:r.tflops,c:i===4&&r.rows===16?'var(--bad)':'var(--c2)',big:i===4&&r.rows===16}));
      if(i===4)pts.push({ai:r16.ai,tflops:r16.tflops,c:'var(--bad)',big:1,label:'16 rows: '+fm(r16.tflops)+' (44%)',dy:16});
      D.draw(box,'roofline',{width:w,roofs:rf,points:pts,xRange:[0.5,5000],yRange:[0.5,500],ridgeLabels:i>=2,label:'Roofline of the bench with the 8192 layer'});
      const cap=['Setup: intensity across, TFLOP/s up, both logarithmic.','The memory roof, intensity × 1,684 GB/s; the 1-row point is at 95% of it.','The compute roof at 220.7 TFLOP/s meets the slope at the ridge, 131.','All 23 row counts, 1 to 8,192: the points follow the lower roof.','16 rows (red): 44% of its roof, a different kernel. The model cannot see that choice.'];
      $('rf-roof-cap').innerHTML=cap[i]}
    const an=RD.anim({card:'rf-roof-card',ctl:'rf-roof-ctl',n:5,draw,ms:4200,label:'Step',list:'sx-rf-roof'});RD.onResize(()=>an.redraw())})();

  // section 3: the two floors against rows, and the measured times
  reg(()=>{const el=$('rf-ridge-svg');if(!el)return;const w=W(el);
    const mem=R.rows.map(r=>[r.rows,r.mem_floor_us]),math=R.rows.map(r=>[r.rows,r.math_floor_us]);
    el.innerHTML=loglog({width:w,x:[1,8192],y:[0.5,10000],xl:'rows of input, M (log)',yl:'µs per call (log)',label:'Time against rows: two floors and the measured times',
      xt:[[1,'1'],[8,'8'],[64,'64'],[512,'512'],[4096,'4,096']],yt:[[1,'1'],[10,'10'],[100,'100'],[1000,'1,000'],[10000,'10,000']],
      vlines:[{x:135,label:'135 rows: intensity 131',c:'var(--mute)'}],
      lines:[{pts:mem,c:'var(--c4)',w:2.4},{pts:math,c:'var(--c5)',w:2.4}],
      dots:R.rows.map(r=>({x:r.rows,y:r.us,c:r.rows===16?'var(--bad)':'var(--acc)',r:r.rows===16?4.5:3.4}))})+
      leg([['var(--c4)','memory floor'],['var(--c5)','arithmetic floor'],['var(--acc)','measured'],['var(--bad)','16 rows']])});

  // section 4: whole steps on the roofline
  reg(()=>{const el=$('rf-steps-svg');if(!el)return;const w=W(el),nar=w<480;
    const lab={'0.5B decode, batch 1, graph':['0.5B b1 graph','start',4],'0.5B decode, batch 1, eager':['0.5B b1 eager','start',12],'7B decode, batch 1, graph':['7B b1','end',-6],
      '0.5B decode, batch 64, graph':['0.5B b64','start',12],'7B decode, batch 64, graph':['7B b64','end',-4],'0.5B prefill, 64 prompts of 128 tokens':['0.5B prefill 64','end',14],'7B prefill, 64 prompts of 128 tokens':['7B prefill 64','end',-6],'0.5B prefill, 1 prompt of 128 tokens':['0.5B prefill 1','end',14],'7B prefill, 1 prompt of 128 tokens':['7B prefill 1','end',-6]};
    const pts=R.steps.map(s=>{const l=lab[s.name]||[s.name,'start',4];return {ai:s.ai,tflops:s.tflops,label:l[0],la:l[1],dy:l[2],c:s.kind==='prefill'?'var(--c5)':s.model==='7B'?'var(--c3)':'var(--c2)',big:1}});
    D.draw(el,'roofline',{width:w,roofs,points:pts,xRange:[0.5,20000],yRange:[0.1,500],label:'Whole model steps on the bench roofline'})});

  // section 5: one addition against size, eager and graph, with the floors
  (function(){const box=$('rf-over-svg');if(!box)return;const A=R.adds;
    function draw(i){const w=W(box);const xs=[A[0].elements,A[A.length-1].elements];
      const lines=[],dots=[],notes=[];
      if(i>=0)lines.push({pts:xs.map(n=>[n,n*6/R.bw_gbps/1e3]),c:'var(--c4)',w:2.2});
      if(i>=1){lines.push({pts:A.map(a=>[a.elements,a.eager_us]),c:'var(--c5)'});A.forEach(a=>dots.push({x:a.elements,y:a.eager_us,c:'var(--c5)',r:2.8}));
        lines.push({pts:xs.map(n=>[n,2.63]),c:'var(--c5)',dash:'3 4',w:1.2,op:.8})}
      if(i>=2){lines.push({pts:A.map(a=>[a.elements,a.graph_us]),c:'var(--c2)'});A.forEach(a=>dots.push({x:a.elements,y:a.graph_us,c:'var(--c2)',r:2.8}));
        lines.push({pts:xs.map(n=>[n,0.87]),c:'var(--c2)',dash:'3 4',w:1.2,op:.8})}
      box.innerHTML=loglog({width:w,x:[700,4e8],y:[0.001,3000],xl:'elements per vector (log)',yl:'µs per addition (log)',label:'Addition time against size',
        xt:[[1024,'1K'],[32768,'32K'],[1048576,'1M'],[33554432,'32M']],yt:[[0.01,'0.01'],[0.1,'0.1'],[1,'1'],[10,'10'],[100,'100'],[1000,'1,000']],lines,dots,notes})+
        leg([['var(--c4)','memory floor (6 bytes per element at 1,684 GB/s)']].concat(i>=1?[['var(--c5)','launched from Python (dashed: 2.63 µs per kernel)']]:[]).concat(i>=2?[['var(--c2)','CUDA graph (dashed: 0.87 µs)']]:[]));
      const cap=['Setup: the memory floor alone, a straight line: 4 times the elements, 4 times the time.','Launched one at a time: flat at about 2.5 µs up to a million elements, far above the floor.','In a CUDA graph: flat at 0.82 to 1.02 µs; the CPU is gone, the GPU\'s own per-kernel cost remains.','From 64 million elements both lines meet the floor (1,577 GB/s); in between, the L2 holds the vectors.'];
      $('rf-over-cap').innerHTML=cap[i]}
    const an=RD.anim({card:'rf-over-card',ctl:'rf-over-ctl',n:4,draw,ms:4200,label:'Step',list:'sx-rf-over'});RD.onResize(()=>an.redraw())})();

  // section 6: fusion, bytes per kernel
  (function(){const box=$('rf-fuse-svg');if(!box)return;const F=R.fuse[0],n=F.elements,MB=b=>+(b*n/1e6).toFixed(1);
    function draw(i){const w=W(box);const segs=[{ms:MB(4),label:'h + bias',c:'var(--c2)'},{ms:MB(4),label:'relu',c:'var(--c3)'},{ms:MB(6),label:'x + t2',c:'var(--c4)'}];
      const rows=[{label:'unfused, 3 kernels',segs:segs.map((s,k)=>Object.assign({},s,{dim:i>0&&i<4&&k>=i}))}];
      if(i===4)rows.push({label:'fused, 1 kernel',segs:[{ms:MB(6),label:'one kernel',c:'var(--acc)'}]});
      D.draw(box,'timeline',{width:w,rows,unit:'MB',max:MB(14),label:'Bytes moved: unfused against fused'});
      const cap=['Setup: bytes each kernel moves, in MB, for 67.1 million bf16 elements.','Kernel 1 reads h and writes t1: 268 MB.','Kernel 2 reads t1 back and writes t2: 268 MB.','Kernel 3 reads x and t2, writes out: 403 MB. 939.5 MB in all; measured '+fm(F.unfused_us,1)+' µs.','Fused: 402.7 MB, measured '+fm(F.fused_us,1)+' µs, '+fm(F.unfused_us/F.fused_us,2)+' times faster.'];
      $('rf-fuse-cap').innerHTML=cap[i]}
    const an=RD.anim({card:'rf-fuse-card',ctl:'rf-fuse-ctl',n:5,draw,ms:4200,label:'Step',list:'sx-rf-fuse'});RD.onResize(()=>an.redraw())})();

  // summary: the zoom ladder (world)
  reg(()=>{const el=$('rf-ladder');if(el)D.draw(el,'zoomLadder',{hl:['memory','gpu'],width:W(el)})});
})();
