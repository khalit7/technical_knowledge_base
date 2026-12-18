// ---- Lesson 8 (Reading tab): every figure, drawn from window.L8 (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const L=window.L8,$=id=>document.getElementById(id),D=window.HWWD;
  if(!L||!D){window.__jsErr&&window.__jsErr('lesson data or world_draw.js missing');return}
  const N=L.n,Dt=L.d,svg=RD.svg,T=RD.t;
  const f0=v=>Math.round(v).toLocaleString('en-US'),f1=v=>(+v).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}),f2=v=>(+v).toFixed(2);
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  const sz=b=>b>=1073741824?f0(b/1073741824)+' GiB':b>=1048576?f0(b/1048576)+' MiB':b>=1024?f0(b/1024)+' KiB':f0(b)+' B';
  const us=v=>v>=1000?(v>=1e5?f0(v/1000):f1(v/1000))+' ms':(v>=100?f0(v):v>=10?f1(v):f2(v))+' µs';

  // a log-log plot: x bytes (powers of 4 ticks), y µs; series [{name, pts:[[x,y]], c, dots, line, dash}], vlines [{x,label}]
  function loglog(o){const w=o.width,nar=w<480,H=o.h||(nar?250:300),m={l:nar?46:56,r:10,t:12,b:nar?50:44},pw=w-m.l-m.r,ph=H-m.t-m.b;
    const lx=v=>Math.log10(v),X=v=>m.l+pw*(lx(v)-lx(o.x[0]))/(lx(o.x[1])-lx(o.x[0])),Y=v=>m.t+ph*(1-(lx(v)-lx(o.y[0]))/(lx(o.y[1])-lx(o.y[0])));
    let g='';o.yt.forEach(v=>{g+=line(m.l,Y(v),m.l+pw,Y(v),'var(--line)')+T(m.l-5,Y(v)+4,v>=1000?f0(v/1000)+' ms':f0(v)+' µs',{a:'end',fs:10,fill:'var(--mute)'})});
    o.xt.forEach(v=>{g+=line(X(v),m.t+ph,X(v),m.t+ph+4,'var(--mute)')+T(X(v),m.t+ph+15,sz(v),{a:'middle',fs:10,fill:'var(--mute)'})});
    g+=T(m.l+pw/2,H-(nar?20:8),o.xl||'message size (log)',{a:'middle',fs:11,fill:'var(--mute)'});
    (o.vlines||[]).forEach(v=>{g+=line(X(v.x),m.t,X(v.x),m.t+ph,'var(--mute)',{dash:'4 3'})+T(X(v.x)+4,m.t+12,v.label,{fs:10.5,fill:'var(--mute)'})});
    o.series.forEach(s=>{if(s.line)g+='<polyline fill="none" stroke="'+s.c+'" stroke-width="'+(s.lw||2)+'"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' points="'+s.pts.map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'"/>';
      if(s.dots)s.pts.forEach(p=>{g+='<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="3" fill="'+s.c+'"/>'})});
    if(o.mark){const p=o.mark;g+='<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="6" fill="none" stroke="var(--bad)" stroke-width="2"/>'}
    let lx0=m.l+6;const ly=m.t+12;o.series.filter(s=>s.name).forEach(s=>{const t=s.name;g+=rect(lx0,ly-5,10,3,s.c)+T(lx0+14,ly,t,{fs:10.5,fill:'var(--mute)'});lx0+=t.length*5.6+30;if(lx0>w-60){lx0=m.l+6}});
    return {svg:svg(w,H,g,o.label),X,Y}}

  // the bench as a diagram: host memory and CPU above, two x8 links, two GPUs below; arrows [{gpu:0|1, dir:'h2d'|'d2h', label}]
  function node(w,arrows,o){o=o||{};const nar=w<480,cx=w/2,H=nar?250:270,gx=[w*0.22,w*0.78],gw=nar?118:150,gy=H-70,cy=96,cw=nar?170:220;
    let g='<defs><marker id="'+o.id+'-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--c2)"/></marker></defs>';
    g+=rect(cx-cw/2,8,cw,38,'var(--soft)',{rx:8,stroke:'var(--line)'})+T(cx,24,'Host memory (CPU DRAM)',{a:'middle',fs:12,w:600})+T(cx,39,'60 GiB',{a:'middle',fs:10.5,fill:'var(--mute)'});
    g+=line(cx,46,cx,cy-18,'var(--line)',{w:3});
    g+=rect(cx-cw/2,cy-18,cw,40,'var(--card)',{rx:8,stroke:'var(--line)'})+T(cx,cy,'CPU and its host bridge',{a:'middle',fs:12,w:600})+T(cx,cy+15,'Ryzen 9 9950X',{a:'middle',fs:10.5,fill:'var(--mute)'});
    [0,1].forEach(i=>{const x=gx[i];g+=line(cx+(i?1:-1)*cw*0.3,cy+22,x,gy,'var(--line)',{w:4});
      g+=rect(x-gw/2,gy,gw,50,'var(--card)',{rx:8,stroke:'var(--acc)',sw:1.5})+T(x,gy+19,'GPU '+i+' (RTX 5090)',{a:'middle',fs:nar?11:12,w:600})+T(x,gy+35,'32 GiB, 1,684 GB/s',{a:'middle',fs:10,fill:'var(--mute)'});
      if(o.links){const mx=(cx+(i?1:-1)*cw*0.3+x)/2,my=(cy+22+gy)/2;if(nar){const lx=i?Math.min(mx+6,w-62):Math.max(mx-6,62);g+=T(lx,my,'PCIe 5.0 x8',{a:'middle',fs:10,w:600})+T(lx,my+12,'31.5 GB/s',{a:'middle',fs:9.5,fill:'var(--mute)'})}
        else g+=T(mx+(i?8:-8),my,'PCIe 5.0 x8',{a:i?'start':'end',fs:10.5,w:600})+T(mx+(i?8:-8),my+13,'31.5 GB/s each way on paper',{a:i?'start':'end',fs:10,fill:'var(--mute)'})}});
    g+=line(gx[0]+gw/2+4,gy+25,gx[1]-gw/2-4,gy+25,'var(--bad)',{dash:'4 4',op:.7})+T(cx,gy+20,'no direct link',{a:'middle',fs:10.5,fill:'var(--bad)'});
    arrows.forEach(a=>{const i=a.gpu,x0=cx+(i?1:-1)*cw*0.3,y0=cy+22,x1=gx[i],y1=gy,dx=x1-x0,dy=y1-y0,l=Math.hypot(dx,dy),nx=-dy/l,ny=dx/l,off=(a.dir==='h2d'?-9:9)*(i?-1:1);
      let ax=x0+nx*off+dx*0.08,ay=y0+ny*off+dy*0.08,bx=x1+nx*off-dx*0.08,by=y1+ny*off-dy*0.08;if(a.dir==='d2h'){[ax,bx]=[bx,ax];[ay,by]=[by,ay]}
      g+='<line class="rd-new" x1="'+ax.toFixed(1)+'" y1="'+ay.toFixed(1)+'" x2="'+bx.toFixed(1)+'" y2="'+by.toFixed(1)+'" stroke="var(--c2)" stroke-width="3" marker-end="url(#'+o.id+'-ah)"/>';
      const lx=(ax+bx)/2+nx*off*2.6,ly=(ay+by)/2+ny*off*2.6;g+=T(lx.toFixed(1),(ly+4).toFixed(1),a.label,{a:'middle',fs:11,w:700,fill:'var(--c2)'})});
    if(o.total)g+=T(cx,H-4,o.total,{a:'middle',fs:12,w:700,fill:'var(--acc)'});
    return svg(w,H,g,o.label||'The bench: two GPUs on PCIe links to the CPU')}

  // opening: the step as compute plus gradient sum (timeline)
  reg(()=>{const el=$('l8-f0');if(!el)return;const t=N.trace,r=N.ddp.rows[1];
    D.draw(el,'timeline',{width:W(el),rows:[{label:'One GPU',segs:[{ms:r.local_ms,label:'forward and backward',c:1}]},
      {label:'Two GPUs (GPU 0)',segs:[{ms:t.compute_union,label:'forward and backward',c:1},{ms:t.nccl_union,label:'gradient sum',c:2},{ms:t.idle_ms,label:'neither',c:'var(--mute)',dim:1}]}],unit:'ms',label:'One GPU against the two-GPU step on GPU 0'})});

  // section 1: the bench
  reg(()=>{const el=$('l8-f1');if(!el)return;el.innerHTML=node(W(el),[],{id:'f1',links:1,label:'The bench: host memory, the CPU, two PCIe 5.0 x8 links, two GPUs, no link between the GPUs'})});

  // section 2: copy rate against size, pinned and pageable
  reg(()=>{const el=$('l8-f2');if(!el)return;const c=Dt.copy,p=a=>a.map(x=>[x[0]/1048576,x[2]]),nar=W(el)<560;
    const se=[{name:nar?'pinned':'pinned, to GPU',points:p(c.h2d.pinned),c:'var(--c2)'},{name:nar?'pageable':'pageable, to GPU',points:p(c.h2d.pageable),c:'var(--c5)'}];
    if(!nar)se.push({name:'pinned, to host',points:p(c.d2h.pinned),c:'var(--c3)'},{name:'pageable, to host',points:p(c.d2h.pageable),c:'var(--c4)'});
    D.draw(el,'sizePlot',{width:W(el),series:se,
      xRange:[64/1048576,1024],yRange:[0,40],xFmt:v=>sz(Math.round(v*1048576)),bands:[{y:N.pcie.raw_x8_gbps,label:'link: 31.5 GB/s each way'}],xLabel:'copy size (log scale)',yLabel:'GB/s',legendBottom:false,label:'Copy rate against size for pinned and pageable host memory',height:W(el)<520?280:330})});

  // section 3: the alpha-beta model, with a size slider
  (function(){const el=$('l8-f3'),s=$('l8-f3s'),v=$('l8-f3v');if(!el||!s)return;const a=Dt.ab_copy.alpha*1e6,b=Dt.ab_copy.beta/1e6;// µs and bytes per µs
    const sizes=[64,256,1024,1792,4096,16384,65536,262144,1048576,4194304,16777216,67108864,268435456,988065536,1073741824];s.max=sizes.length-1;s.value=sizes.indexOf(1792);
    const model=n=>a+n/b;
    function draw(){const w=W(el),n=sizes[+s.value],pts=Dt.copy.h2d.pinned.map(x=>[x[0],x[1]]),ml=[];for(let e=5;e<=30.01;e+=0.25)ml.push([2**e,model(2**e)]);
      const r=loglog({width:w,x:[32,2**31],y:[1,1e5],xt:[64,4096,262144,16777216,1073741824],yt:[1,10,100,1000,10000,100000],
        series:[{name:'model',pts:ml,c:'var(--acc)',line:1},{name:'measured',pts,c:'var(--c2)',dots:1}],vlines:[{x:a*b,label:'n½ = '+f0(a*b/1000)+' KB'}],mark:[n,model(n)],label:'Copy time against size, measured and the alpha-beta model'});
      el.innerHTML=r.svg;const t=model(n),sh=100*a/t;
      v.innerHTML='<b>'+(n===1792?'1,792 B (one token)':n===988065536?'988 MB (the gradients)':sz(n))+'</b>: '+us(t)+' = &alpha; '+f2(a)+' µs + n &divide; &beta; '+us(n/b)+' ('+f0(sh)+'% fixed cost)'}
    s.addEventListener('input',draw);draws.push(draw);try{draw()}catch(e){window.__jsErr&&window.__jsErr(String(e))}})();

  // section 4: concurrent copies, stepped
  (function(){const el=$('l8-f4');if(!el)return;const C={};Dt.conc.forEach(x=>C[x[0]]={n:x[1],each:x[2],tot:x[3]});
    const st=[{ar:[],tot:''},
      {ar:[{gpu:0,dir:'h2d',label:f1(C.g0_h2d_alone.each)}],tot:'total '+f1(C.g0_h2d_alone.tot)+' GB/s'},
      {ar:[{gpu:0,dir:'h2d',label:f1(C.g0_both_directions.each)},{gpu:0,dir:'d2h',label:f1(C.g0_both_directions.each)}],tot:'total '+f1(C.g0_both_directions.tot)+' GB/s'},
      {ar:[{gpu:0,dir:'h2d',label:f1(C.both_gpus_h2d.each)},{gpu:1,dir:'h2d',label:f1(C.both_gpus_h2d.each)}],tot:'total '+f1(C.both_gpus_h2d.tot)+' GB/s'},
      {ar:[0,1].flatMap(g=>['h2d','d2h'].map(d=>({gpu:g,dir:d,label:f1(C.both_gpus_both_directions.each)}))),tot:'total '+f1(C.both_gpus_both_directions.tot)+' GB/s: about 12 each'}];
    const cap=['Setup: each arrow will be one 256 MiB copy, labelled with its rate in GB/s; all copies in a step start together.','One copy, host to GPU 0: '+f1(C.g0_h2d_alone.each)+' GB/s.','GPU 0 both ways at once: '+f1(C.g0_both_directions.each)+' each, '+f1(C.g0_both_directions.tot)+' in total.','Both GPUs, host to GPU: '+f1(C.both_gpus_h2d.each)+' each, '+f1(C.both_gpus_h2d.tot)+' in total, on two separate links.','All four: '+f1(C.both_gpus_both_directions.each)+' each, '+f1(C.both_gpus_both_directions.tot)+' in total: the exchange an all-reduce makes.'];
    function draw(i){el.innerHTML=node(W(el),st[i].ar,{id:'f4',total:st[i].tot,label:'Concurrent copies on the bench, step '+(i+1)});$('l8-f4-cap').innerHTML=cap[i]}
    const an=RD.anim({card:'l8-f4-card',ctl:'l8-f4-ctl',n:5,draw,ms:4200,label:'Step',list:'sx-l8-f4'});RD.onResize(()=>an.redraw())})();

  // section 5: a ring all-reduce on four GPUs (a model), stepped
  (function(){const el=$('l8-f5');if(!el)return;const P=4;
    // state per step: have[g][c] = number of GPUs summed into GPU g's chunk c; sends: [from, chunk]
    function states(){const S=[];let h=[...Array(P)].map(()=>Array(P).fill(1));S.push({h:h.map(r=>r.slice()),send:[]});
      for(let s=0;s<2*(P-1);s++){const send=[],nh=h.map(r=>r.slice());for(let g=0;g<P;g++){const c=((g-s)%P+P)%P,to=(g+1)%P;send.push([g,c]);
          if(s<P-1)nh[to][c]=h[to][c]+h[g][c];else nh[to][c]=P}
        h=nh;S.push({h:h.map(r=>r.slice()),send})}return S}
    const S=states(),steps=[0,1,3,6];// shown states: setup, after step 1, after step 3 (reduce-scatter done), after step 6 (all-reduce done)
    function ring(w,k){const nar=w<480,cx=w/2,H=nar?250:270,R=nar?78:96,cy=H/2+4,cw=nar?13:20,ch=nar?22:30;let g='<defs><marker id="f5-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--c2)"/></marker></defs>';
      const st=S[k],pos=[...Array(P)].map((_,g)=>{const t=-Math.PI/2+g*2*Math.PI/P;return [cx+R*1.35*Math.cos(t),cy+R*Math.sin(t)]});
      const cols=['var(--c1)','var(--c2)','var(--c3)','var(--c4)'];
      st.send.forEach(([g,c])=>{const a=pos[g],b=pos[(g+1)%P],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=mx-cx,dy=my-cy,l=Math.hypot(dx,dy)||1;
        const qx=mx+dx/l*22,qy=my+dy/l*22;g+='<path class="rd-new" d="M'+(a[0]+(b[0]-a[0])*0.28).toFixed(1)+','+(a[1]+(b[1]-a[1])*0.28).toFixed(1)+' Q'+qx.toFixed(1)+','+qy.toFixed(1)+' '+(b[0]-(b[0]-a[0])*0.28).toFixed(1)+','+(b[1]-(b[1]-a[1])*0.28).toFixed(1)+'" fill="none" stroke="var(--c2)" stroke-width="2.2" marker-end="url(#f5-ah)"/>';
        g+=T(qx.toFixed(1),(qy+4).toFixed(1),'chunk '+(c+1),{a:'middle',fs:10,fill:'var(--c2)',w:600})});
      pos.forEach(([x,y],gi)=>{const bw=P*cw+(P-1)*3;g+=T(x,y-ch/2-6,'GPU '+gi,{a:'middle',fs:11.5,w:600});
        for(let c=0;c<P;c++){const n=st.h[gi][c];g+=rect(x-bw/2+c*(cw+3),y-ch/2,cw,ch,cols[c],{rx:2,op:(0.18+0.82*(n-1)/(P-1)).toFixed(2),stroke:'var(--line)'})+T(x-bw/2+c*(cw+3)+cw/2,y+ch/2+12,n,{a:'middle',fs:9.5,fill:'var(--mute)'})}});
      return svg(w,H,g,'Ring all-reduce on four GPUs, state '+k)}
    function pair(w){const nar=w<480,H=nar?220:230,x=[w*0.25,w*0.75],y=70;let g='';
      [0,1].forEach(i=>{g+=T(x[i],y-26,'GPU '+i,{a:'middle',fs:12,w:600})+rect(x[i]-40,y-16,38,30,'var(--c1)',{rx:3,op:.5})+rect(x[i]+2,y-16,38,30,'var(--c2)',{rx:3,op:.5})+T(x[i]-21,y+4,'half 1',{a:'middle',fs:9.5})+T(x[i]+21,y+4,'half 2',{a:'middle',fs:9.5})});
      g+=T(w/2,y+44,'step 1 (reduce-scatter): each sends one half, n/2, and adds the half it gets',{a:'middle',fs:nar?9.5:11});
      g+=T(w/2,y+64,'step 2 (all-gather): they swap the summed halves, n/2 each',{a:'middle',fs:nar?9.5:11});
      g+=T(w/2,y+92,'each GPU sends n and receives n, both at once:',{a:'middle',fs:nar?10:11.5,w:600});
      g+=T(w/2,y+110,'four copies through host memory (section 4), about 13 GB/s each way',{a:'middle',fs:nar?10:11.5,w:600,fill:'var(--acc)'});
      g+=line(x[0]+42,y-6,x[1]-42,y-6,'var(--c2)',{w:2})+line(x[0]+42,y+6,x[1]-42,y+6,'var(--c2)',{w:2});
      return svg(w,H,g,'The bench: an all-reduce on two GPUs')}
    const cap=['Setup: 4 GPUs, 4 chunks each; the number under a chunk counts the GPUs summed into it (1 = only its own).','Step 1: every GPU sends one chunk (n/4 bytes) to its right; the receiver adds it. All 4 links busy at once.','After step 3: each GPU holds one chunk summed over all 4 GPUs (4 under it): a reduce-scatter.','After step 6: every chunk on every GPU is the full sum. Each GPU sent 6 × n/4 = 1.5 n bytes.','The bench, p = 2: two steps of n/2 each way per GPU, as four copies at once through host memory.'];
    function draw(i){const w=W(el);el.innerHTML=i<4?ring(w,steps[i]):pair(w);$('l8-f5-cap').innerHTML=cap[i]}
    const an=RD.anim({card:'l8-f5-card',ctl:'l8-f5-ctl',n:5,draw,ms:4400,label:'Step',list:'sx-l8-f5'});RD.onResize(()=>an.redraw())})();

  // section 5: NCCL time against size, four collectives and the model
  reg(()=>{const el=$('l8-f5b');if(!el)return;const c=Dt.coll,a=Dt.ab_coll.alpha*1e6,b=Dt.ab_coll.beta/1e6,ml=[];for(let e=3;e<=30.01;e+=0.25)ml.push([2**e,a+2**e/b]);
    const p=k=>c[k].map(x=>[x[0],x[1]]);
    el.innerHTML=loglog({width:W(el),x:[6,2**31],y:[5,3e5],xt:[16,4096,1048576,1073741824],yt:[10,100,1000,10000,100000],
      series:[{name:'model',pts:ml,c:'var(--acc)',line:1,lw:1.6},{name:'all-reduce',pts:p('all_reduce'),c:'var(--c2)',dots:1,line:1,lw:1},{name:'all-gather',pts:p('all_gather'),c:'var(--c3)',dots:1},{name:'broadcast',pts:p('broadcast'),c:'var(--c5)',dots:1}],label:'NCCL time against size on the bench'}).svg});

  // section 6: per GPU each way, log bars
  reg(()=>{const el=$('l8-f6');if(!el)return;const w=W(el),nar=w<480,lab=nar?108:190,x0=lab,x1=w-(nar?44:56),bh=nar?16:18,gap=8,top=24;
    const rows=[['Bench all-reduce',N.coll.all_reduce.busbw_plateau,'var(--mute)'],['Bench, one copy alone',N.copy.h2d_pinned_gbps,'var(--mute)'],['PCIe 5.0 x16',63,'var(--acc)'],['MI300X, one pair',64,'var(--acc)'],['MI300X, all 7 links',448,'var(--acc)'],['H100 NVLink 4',450,'var(--acc)'],['B200 NVLink 5',900,'var(--acc)'],['Rubin NVLink 6',1500,'var(--acc)']];
    const lo=8,hi=2400,X=v=>x0+(Math.log10(v)-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo))*(x1-x0);let g='';
    [10,30,100,300,1000].forEach(v=>{g+=line(X(v),top-4,X(v),top+rows.length*(bh+gap),'var(--line)')+T(X(v),top-8,f0(v),{a:'middle',fs:9.5,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=top+i*(bh+gap);let l=r[0];if(nar)l=l.replace(' (4 copies)','').replace(', one copy alone',', 1 copy').replace(', all 7 links',', 7 links');
      g+=T(lab-6,y+bh*.72,l,{a:'end',fs:nar?9.5:11.5})+rect(x0,y,X(r[1])-x0,bh,r[2],{rx:3,op:.85})+T(X(r[1])+4,y+bh*.72,f1(r[1]),{fs:nar?9.5:11,w:600})});
    const xd=X(N.world.dram_gbps);g+=line(xd,top-4,xd,top+rows.length*(bh+gap),'var(--bad)',{dash:'4 3'})+T(xd-3,top+rows.length*(bh+gap)+12,'bench DRAM 1,684',{a:'end',fs:10,fill:'var(--bad)'});
    el.innerHTML=svg(w,top+rows.length*(bh+gap)+18,g,'GB/s each way per GPU: the bench against datacenter links, log scale')});

  // section 7: the traced step in 1 ms slices, and the bound
  reg(()=>{const el=$('l8-f7');if(!el)return;const w=W(el),nar=w<480,bins=Dt.trace.bins,n=bins.compute.length,x0=nar?30:40,x1=w-8,ht=nar?60:72,top=16,bw=(x1-x0)/n;let g='';
    g+=T(x0,11,'share of each 1 ms slice busy',{fs:10,fill:'var(--mute)'});
    for(let i=0;i<n;i++){const c=bins.compute[i],k=bins.nccl[i],x=x0+i*bw;if(c>0)g+=rect(x,top+ht*(1-c),bw+0.3,ht*c,'var(--c2)');if(k>0)g+=rect(x,top+ht*(1-c-k),bw+0.3,ht*k,'var(--c4)')}
    g+=line(x0,top+ht,x1,top+ht,'var(--mute)');[0,50,100,150].forEach(v=>{const x=x0+v*bw;g+=line(x,top+ht,x,top+ht+4,'var(--mute)')+T(x,top+ht+15,v+' ms',{a:'middle',fs:10,fill:'var(--mute)'})});
    const xs=x0+N.trace.first_nccl_ms*bw;g+=line(xs,top-4,xs,top+ht,'var(--bad)',{dash:'3 3'})+T(xs+3,top+8,'sum starts, '+f1(N.trace.first_nccl_ms)+' ms',{fs:10,fill:'var(--bad)'});
    g+=rect(x0,top+ht+24,10,8,'var(--c2)')+T(x0+14,top+ht+32,'forward and backward',{fs:10.5,fill:'var(--mute)'})+rect(x0+(nar?130:150),top+ht+24,10,8,'var(--c4)')+T(x0+(nar?144:164),top+ht+32,'NCCL (gradient sum)',{fs:10.5,fill:'var(--mute)'});
    const H1=top+ht+40,box=document.createElement('div');D.draw(box,'timeline',{width:w,rows:[{label:'As measured',segs:[{ms:N.trace.compute_union,label:'compute',c:1},{ms:N.trace.nccl_union,label:'gradient sum',c:3},{ms:N.trace.idle_ms,c:'var(--mute)',dim:1}]},
      {label:'Perfect overlap',segs:[{ms:N.trace.first_nccl_ms,label:'compute',c:1},{ms:N.trace.nccl_union,label:'gradient sum, compute under it',c:3}]}],unit:'ms',label:'The traced step and the bound with perfect overlap'});
    el.innerHTML=svg(w,H1,g,'GPU 0 busy per 1 ms slice during one two-GPU step')+box.innerHTML});

  // summary: the zoom ladder
  reg(()=>{const el=$('l8-ladder');if(!el)return;D.draw(el,'zoomLadder',{hl:['node'],width:W(el)})});
})();
