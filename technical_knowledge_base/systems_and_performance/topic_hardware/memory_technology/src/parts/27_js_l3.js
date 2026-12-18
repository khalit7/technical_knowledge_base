// ---- Lesson 3 (Reading tab): every figure, drawn from window.L3 (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const L=window.L3,$=id=>document.getElementById(id),D=window.HWWD;
  if(!L||!D){window.__jsErr&&window.__jsErr('lesson data or world_draw.js missing');return}
  const svg=RD.svg,T=RD.t,f0=v=>Math.round(v).toLocaleString('en-US');
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>{try{f()}catch(e){}}));RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
  const lg=Math.log10;

  // opening: the bench card (world)
  reg(()=>{const el=$('l3-bench');if(el)D.draw(el,'benchCard',{})});

  // section 1: the four levels, bar length = size on a log scale
  reg(()=>{const el=$('l3-ladder');if(!el)return;const w=W(el),nar=w<480;const S=L.sizes,la=L.lat;
    const lv=[{n:'Registers',where:'in each SM',b:S.reg_mib_total*2**20,size:'256 KiB per SM, '+S.reg_mib_total+' MiB',wait:'named by the instruction',bw:'',c:'var(--c1)'},
      {n:'L1 and shared',where:'in each SM',b:S.l1_mib_total*2**20,size:'128 KiB per SM, '+S.l1_mib_total+' MiB',wait:la.l1.ns+' ns',bw:L.l1_plateau_tbps+' TB/s',c:'var(--c2)'},
      {n:'L2 cache',where:'shared, on chip',b:S.l2_mib*2**20,size:S.l2_mib+' MiB',wait:la.l2.ns+' ns',bw:L.sweep_l2_tbps+' TB/s',c:'var(--c5)'},
      {n:'DRAM (GDDR7)',where:'16 chips on the card',b:32*2**30,size:'32 GiB',wait:la.dram.ns+' ns',bw:(L.dram.read_gbps/1000).toFixed(2)+' TB/s',c:'var(--c4)'}];
    const lx=nar?92:120,rw=w-lx-8,x0=lg(1e6),x1=lg(1e11),sx=v=>lx+rw*(lg(v)-x0)/(x1-x0),rh=nar?52:46;let g='';
    for(let e=6;e<=11;e++){const x=sx(10**e);g+=line(x,4,x,4+rh*4,'var(--line)')+T(x,rh*4+18,['1 MB','10 MB','100 MB','1 GB','10 GB','100 GB'][e-6],{a:'middle',fs:10.5,fill:'var(--mute)'})}
    lv.forEach((v,i)=>{const y=8+i*rh;g+=T(4,y+14,v.n,{fs:12.5,w:600})+T(4,y+29,v.where,{fs:10.5,fill:'var(--mute)'});
      g+=rect(lx,y+2,sx(v.b)-lx,16,v.c,{rx:3,op:.85});
      const info=v.size+(v.wait?' · wait '+v.wait:'')+(v.bw?' · '+v.bw:'');
      g+=T(lx+4,y+33,info,{fs:nar?10:11,fill:'var(--ink)'})});
    g+=T(lx,rh*4+34,'size, log scale →',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,rh*4+40,g,'The four memory levels of the bench, bar length showing size on a log scale')});

  // section 1: the pointer chase (world): latency against buffer size
  reg(()=>{const el=$('l3-chase');if(!el)return;
    D.draw(el,'sizePlot',{width:W(el),series:[{name:'one dependent load',points:L.chase.map(p=>[p[0]/1024,p[1]]),c:'var(--acc)'}],
      marks:[{x:128/1024,label:'L1 128 KiB'},{x:96,label:'L2 96 MiB'}],bands:[{y:L.lat.l1.ns,label:L.lat.l1.ns+' ns'},{y:L.lat.l2.ns,label:L.lat.l2.ns+' ns'},{y:L.lat.dram.ns,label:L.lat.dram.ns+' ns'}],
      yLog:true,yRange:[10,500],xLabel:'buffer size',yLabel:'ns per load'})});

  // section 2: read speed against working set: world sweep (L2, DRAM) and this page's L1 run
  reg(()=>{const el=$('l3-sweep');if(!el)return;
    D.draw(el,'sizePlot',{width:W(el),series:[{name:'world sweep (.cg)',points:L.sweep.map(p=>[p[0],p[1]]),c:'var(--c1)'},
      {name:'L1 run',points:L.l1.map(p=>[p[1],p[2]]),c:'var(--good)'}],
      marks:[{x:L.sizes.l1_mib_total,label:'all L1s'},{x:96,label:'L2'}],yLog:true,yRange:[1000,60000],legendBottom:true,xLabel:'total working set, all SMs',yLabel:'GB/s'})});

  // section 3: the two cells, schematic
  reg(()=>{const el=$('l3-cells');if(!el)return;const w=W(el),h=170,half=w/2,nar=w<480;let g='';
    const tr=(x,y,lab)=>rect(x-9,y-7,18,14,'var(--soft)',{rx:2,stroke:'var(--ink)'})+(lab?T(x,y+4,lab,{a:'middle',fs:9}):'');
    // SRAM: two inverters (2 transistors each) in a loop, two access transistors to the bit lines
    const cx=half/2,cy=82;g+=T(cx,16,nar?'SRAM: 6 transistors':'SRAM bit: 6 transistors',{a:'middle',fs:nar?11:12.5,w:600});
    g+=line(18,30,18,150,'var(--mute)',{w:1.5})+line(half-18,30,half-18,150,'var(--mute)',{w:1.5})+T(18,164,'bit line',{a:'middle',fs:9.5,fill:'var(--mute)'})+T(half-18,164,'bit line',{a:'middle',fs:9.5,fill:'var(--mute)'});
    g+=rect(cx-46,cy-34,92,68,'none',{rx:10,stroke:'var(--c2)'});
    [[cx-22,cy-14],[cx-22,cy+14],[cx+22,cy-14],[cx+22,cy+14]].forEach(p=>g+=tr(p[0],p[1]));
    g+=T(cx,cy+48,nar?'2 inverters':'two inverters hold the bit',{a:'middle',fs:10,fill:'var(--c2)'});
    g+=tr(36,cy)+line(18,cy,27,cy,'var(--mute)')+line(45,cy,cx-46,cy,'var(--mute)');
    g+=tr(half-36,cy)+line(half-18,cy,half-27,cy,'var(--mute)')+line(half-45,cy,cx+46,cy,'var(--mute)');
    // DRAM: one transistor and a capacitor
    const dx=half+half/2;g+=T(dx,16,nar?'DRAM: 1 transistor + capacitor':'DRAM bit: 1 transistor + 1 capacitor',{a:'middle',fs:nar?11:12.5,w:600});
    g+=line(half+24,30,half+24,150,'var(--mute)',{w:1.5})+T(half+24,164,'bit line',{a:'middle',fs:9.5,fill:'var(--mute)'});
    g+=tr(dx-10,cy)+line(half+24,cy,dx-19,cy,'var(--mute)')+line(dx-1,cy,dx+30,cy,'var(--mute)');
    g+=line(dx+30,cy-16,dx+30,cy+16,'var(--c4)',{w:3})+line(dx+38,cy-16,dx+38,cy+16,'var(--c4)',{w:3})+line(dx+38,cy,dx+52,cy,'var(--mute)');
    g+=T(nar?dx+10:dx+34,cy+34,nar?'charge = bit; leaks':'charge = the bit; it leaks',{a:'middle',fs:10,fill:'var(--c4)'});
    el.innerHTML=svg(w,h,g,'Schematic of an SRAM cell with six transistors and a DRAM cell with one transistor and a capacitor')});

  // section 3: all SRAM against DRAM, to scale (1 square against 205)
  reg(()=>{const el=$('l3-scale');if(!el)return;const w=W(el),n=L.sizes.dram_over_onchip,cols=Math.max(15,Math.floor((w-8)/15)),s=(w-8)/cols,rows=Math.ceil(n/cols);let g='';
    g+=rect(4,4,s-2,s-2,'var(--c2)',{rx:1});g+=T(4+s+4,4+s-3,'all SRAM: '+L.sizes.onchip_mb+' MB',{fs:11,fill:'var(--ink)'});
    const y0=4+s+12;for(let i=0;i<n;i++){g+=rect(4+(i%cols)*s,y0+Math.floor(i/cols)*s,s-2,s-2,'var(--c4)',{rx:1,op:.75})}
    g+=T(4,y0+rows*s+14,'DRAM: 32 GiB = '+n+' squares',{fs:11,fill:'var(--ink)'});
    el.innerHTML=svg(w,y0+rows*s+20,g,'All the bench SRAM as one square against its DRAM as '+n+' squares')});

  // section 4: useful bandwidth against piece size, random and sequential
  reg(()=>{const el=$('l3-gran');if(!el)return;const rate=17.5e9;
    D.draw(el,'sizePlot',{width:W(el),series:[{name:'in order',points:L.gran.map(p=>[p[0],p[2]]),c:'var(--good)'},{name:'random',points:L.gran.map(p=>[p[0],p[1]]),c:'var(--c4)'},
      {name:'17.5 G reads/s',points:L.gran.filter(p=>p[0]<=128).map(p=>[p[0],p[0]*rate/1e9]),c:'var(--mute)'}],
      marks:[{x:32,label:'32 B sector'},{x:128,label:'128 B line'}],yLog:true,yRange:[40,3000],xFmt:v=>v>=1024?(v/1024)+' KiB':v+' B',legendBottom:true,xLabel:'piece size',yLabel:'useful GB/s'})});

  // section 5: peak, read, copy
  reg(()=>{const el=$('l3-bwbars');if(!el)return;const w=W(el),d=L.dram;const items=[['Peak: 512 × 28 / 8',d.datasheet_gbps,'var(--mute)'],['Read (measured)',d.read_gbps,'var(--c1)'],['Copy (measured)',d.copy_gbps,'var(--c5)']];
    const lx=w<480?120:150,bw=w-lx-70,mx=2000;let g='';
    items.forEach((it,i)=>{const y=8+i*34;g+=T(4,y+15,it[0],{fs:11.5});g+=rect(lx,y+2,bw*it[1]/mx,20,it[2],{rx:3,op:.85});
      g+=T(lx+bw*it[1]/mx+5,y+16,f0(it[1])+' GB/s'+(i?' ('+(i===1?d.read_frac:d.copy_frac)+'%)':''),{fs:11})});
    el.innerHTML=svg(w,112,g,'Bench memory bandwidth: peak 1,792, read 1,684 and copy 1,531 GB/s')});

  // section 7: board energy per byte by level, and per FLOP of the matmul (log)
  reg(()=>{const el=$('l3-ebars');if(!el)return;const w=W(el),E=L.energy;
    const items=[['L1 (per byte)',E.l1.pj,'var(--c2)'],['L2 (per byte)',E.l2.pj,'var(--c5)'],['DRAM (per byte)',E.dram.pj,'var(--c4)'],['matmul (per FLOP)',E.matmul.pj,'var(--c1)']];
    const lx=w<480?110:130,bw=w-lx-70,a=lg(1),b=lg(1000),sx=v=>bw*(lg(v)-a)/(b-a);let g='';
    [1,10,100,1000].forEach(v=>{const x=lx+sx(v);g+=line(x,4,x,4+items.length*34,'var(--line)')+T(x,items.length*34+18,v+' pJ',{a:'middle',fs:10.5,fill:'var(--mute)'})});
    items.forEach((it,i)=>{const y=8+i*34;g+=T(4,y+15,it[0],{fs:11.5});g+=rect(lx,y+2,Math.max(2,sx(it[1])),20,it[2],{rx:3,op:.85});g+=T(lx+Math.max(2,sx(it[1]))+5,y+16,it[1]+' pJ',{fs:11})});
    el.innerHTML=svg(w,items.length*34+26,g,'Board energy per byte from L1, L2 and DRAM, and per FLOP of a matmul')});

  // closing: the token's weights against the caches, to scale (linear)
  reg(()=>{const el=$('l3-tok');if(!el)return;const w=W(el),mx=1000,bw=w-190;
    const items=[['L2: 96 MiB',96*2**20/1e6,'var(--c5)'],['all SRAM',L.sizes.onchip_mb,'var(--c2)'],['token weights',L.token.weights_mb,'var(--c4)']];let g='';
    items.forEach((it,i)=>{const y=8+i*34;g+=T(4,y+15,it[0],{fs:11.5});g+=rect(110,y+2,bw*it[1]/mx,20,it[2],{rx:3,op:.85});g+=T(110+bw*it[1]/mx+4,y+16,f0(it[1])+' MB',{fs:11})});
    el.innerHTML=svg(w,112,g,'The token weights, 988 MB, against the L2 and all on-chip SRAM')});

  // summary: the zoom ladder (world), this lesson's rung
  reg(()=>{const el=$('l3-zoom');if(el)D.draw(el,'zoomLadder',{hl:'memory',width:W(el)})});
})();
