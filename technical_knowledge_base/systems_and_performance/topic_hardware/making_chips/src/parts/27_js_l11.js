// ---- Lesson 11 (Reading and Advanced tabs): every figure, drawn from window.L11 (src/chip_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const L=window.L11,$=id=>document.getElementById(id),D=window.HWWD;
  if(!L){window.__jsErr&&window.__jsErr('lesson data missing');return}
  const svg=RD.svg,T=RD.t,f0=v=>Math.round(v).toLocaleString('en-US'),f1=v=>(+v).toFixed(1);
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const circ=(x,y,r,fill,o)=>{o=o||{};return '<circle cx="'+(+x).toFixed(1)+'" cy="'+(+y).toFixed(1)+'" r="'+r+'" fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'" stroke-width="'+(o.sw||1.5)+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const path=(pts,c,o)=>{o=o||{};if(!pts.length)return '';return '<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.w||2)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>{try{f()}catch(e){}}));RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
  const I=L.inputs,R0=I.wafer_d_mm/2,RU=R0-I.edge_mm,SC=I.scribe_mm;

  // ---- the model, the same as src/chip_numbers.py (check/check_numbers.mjs compares them)
  function grid(w,h){const px=w+SC,py=h+SC,NO=40,i0=-Math.floor(RU/px)-2;let best=0,bo=[0,0];
    for(let a=0;a<NO;a++)for(let c=0;c<NO;c++){const ox=a/NO*px,oy=c/NO*py;let n=0;
      for(let i=i0;i<=-i0;i++){const x0=ox+i*px,xm=Math.max(Math.abs(x0),Math.abs(x0+w));if(xm>RU)continue;
        const Y=Math.sqrt(RU*RU-xm*xm),lo=Math.ceil((-Y-oy)/py-1e-12),hi=Math.floor((Y-h-oy)/py+1e-12);if(hi>=lo)n+=hi-lo+1}
      if(n>best){best=n;bo=[ox,oy]}}
    return {n:best,off:bo,w,h}}
  function cells(g){const px=g.w+SC,py=g.h+SC,out=[];const i0=-Math.floor(R0/px)-2,j0=-Math.floor(R0/py)-2;
    for(let i=i0;i<=-i0;i++)for(let j=j0;j<=-j0;j++){const x0=g.off[0]+i*px,y0=g.off[1]+j*py,x1=x0+g.w,y1=y0+g.h;
      const xm=Math.max(Math.abs(x0),Math.abs(x1)),ym=Math.max(Math.abs(y0),Math.abs(y1));
      const inside=xm*xm+ym*ym<=RU*RU;
      // drawn: whole dies, and partial positions that still touch the wafer
      const xn=Math.min(Math.abs(x0),Math.abs(x1))*((x0<0&&x1>0)?0:1),yn=Math.min(Math.abs(y0),Math.abs(y1))*((y0<0&&y1>0)?0:1);
      if(inside||xn*xn+yn*yn<R0*R0)out.push({x0,y0,x1,y1,inside})}
    return out}
  const murphy=(a,d0)=>{const x=a/100*(d0||I.d0_per_cm2);return x>0?Math.pow((1-Math.exp(-x))/x,2):1};
  const poisson=(a,d0)=>Math.exp(-a/100*(d0||I.d0_per_cm2));
  window.L11M={grid,murphy,poisson};

  // wafer drawing: cs = cells, hit = Set of indices hit (optional)
  function wafer(w,cs,o){o=o||{};const S=Math.min(w,o.max||420),k=(S-8)/(2*R0),cx=w/2,cy=S/2;let g='';
    g+=circ(cx,cy,R0*k,'var(--soft)',{stroke:'var(--line)'})+circ(cx,cy,RU*k,'var(--bg)',{stroke:'var(--line)',sw:1});
    cs.forEach((c,i)=>{const x=cx+c.x0*k,y=cy+c.y0*k,ww=(c.x1-c.x0)*k,hh=(c.y1-c.y0)*k;
      if(!c.inside)g+=rect(x,y,ww,hh,'none',{stroke:'var(--line)',sw:.8,op:.8});
      else{const hit=o.hit&&o.hit.has(i);g+=rect(x,y,ww,hh,hit?'var(--bad)':'var(--acc)',{op:hit?.75:.55})}});
    (o.pts||[]).forEach(p=>{g+=circ(cx+p[0]*k,cy+p[1]*k,Math.max(1.8,S/190),'var(--ink)')});
    return {g,h:S}}

  // ---- opening: the reticle field, GB202, and a B200's two dies (to scale, mm)
  reg(()=>{const el=$('l11-open');if(!el)return;const w=W(el),nar=w<480;
    const mmW=26+8+26+26+14,k=Math.min(6.2,(w-16)/mmW),h=Math.round(33*k+64);let g='';
    const x0=8,y0=26,s=Math.sqrt(750);
    g+=T(x0,16,'The bench: GB202',{fs:nar?11:12,w:600});
    g+=rect(x0,y0,26*k,33*k,'none',{stroke:'var(--mute)',dash:'5 4',sw:1.2});
    g+=rect(x0+(26-s)/2*k,y0+(33-s)/2*k,s*k,s*k,'var(--acc)',{op:.6,rx:2});
    g+=T(x0+13*k,y0+16.5*k+4,'750 mm\u00b2',{a:'middle',fs:nar?10.5:12,fill:'var(--ink)',w:600});
    g+=T(x0,y0+33*k+16,nar?'dashed: one field':'dashed: 26 \u00d7 33 mm field',{fs:10.5,fill:'var(--mute)'});
    const bx=x0+(26+8)*k;g+=T(bx,16,'A B200: two dies, eight stacks',{fs:nar?11:12,w:600});
    for(let d=0;d<2;d++)g+=rect(bx+(7+d*26.6)*k,y0,26*k,33*k,'var(--c2)',{op:.45,rx:2,stroke:'var(--mute)',dash:'5 4',sw:1});
    for(let r=0;r<4;r++){g+=rect(bx,y0+(1+r*8.1)*k,5.6*k,6.6*k,'var(--c4)',{op:.7,rx:1});g+=rect(bx+(7+53.2+1.2)*k,y0+(1+r*8.1)*k,5.6*k,6.6*k,'var(--c4)',{op:.7,rx:1})}
    g+=T(bx+(7+26.3)*k,y0+16.5*k+4,'2 \u00d7 ~858 mm\u00b2',{a:'middle',fs:nar?10.5:12,w:600});
    g+=T(bx,y0+33*k+16,nar?'boxes: HBM3E stacks':'side boxes: HBM3E stacks (not to scale)',{fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,g,'The bench chip inside one reticle field; a B200 as two reticle-sized dies with eight HBM stacks')});

  // ---- section 1: density bars and boost clock dots
  reg(()=>{const el=$('l11-dens');if(!el)return;const w=W(el),nar=w<480,h=Math.round(Math.min(280,w*.6));
    const C=L.chips.filter(c=>c.k!=='p100'),clk={v100:1530,a100:1410,gb202:2407};
    const l=42,r=44,t=14,b=42,bw=(w-l-r)/C.length;const sy=v=>t+(h-t-b)*(1-v/140),sc=v=>t+(h-t-b)*(1-v/2800);let g='';
    [0,40,80,120].forEach(v=>{g+=line(l,sy(v),w-r,sy(v),'var(--line)')+T(l-5,sy(v)+4,v,{a:'end',fs:10.5,fill:'var(--mute)'})});
    [0,1000,2000].forEach(v=>{g+=T(w-r+5,sc(v)+4,f0(v),{fs:10.5,fill:'var(--c4)'})});
    g+=T(4,10,'M/mm\u00b2',{fs:10.5,fill:'var(--mute)'})+T(w-4,10,'MHz',{a:'end',fs:10.5,fill:'var(--c4)'});
    const pts=[];
    C.forEach((c,i)=>{const x=l+i*bw+bw*.18,bb=bw*.64;g+=rect(x,sy(c.mtr_mm2),bb,sy(0)-sy(c.mtr_mm2),c.k==='gb202'?'var(--acc)':'var(--c2)',{op:.75,rx:2});
      g+=T(x+bb/2,sy(c.mtr_mm2)+15,f1(c.mtr_mm2),{a:'middle',fs:11,w:600});
      g+=T(x+bb/2,h-b+14,c.name.split(' ')[0],{a:'middle',fs:nar?10:11});g+=T(x+bb/2,h-b+27,c.year,{a:'middle',fs:10.5,fill:'var(--mute)'});
      if(clk[c.k]){const y=sc(clk[c.k]);pts.push([x+bb/2,y]);}});
    g+=path(pts,'var(--c4)',{w:1.5,dash:'4 3'});pts.forEach(p=>{g+=circ(p[0],p[1],4.5,'var(--c4)')});
    el.innerHTML=svg(w,h,g,'Transistor density and boost clock of five NVIDIA dies')});

  // ---- section 2: wafer map with three die sizes
  let wmMode='750';
  function wm(){const el=$('l11-wmap');if(!el)return;const w=W(el);
    const g=wmMode==='858'?grid(26,33):grid(Math.sqrt(+wmMode),Math.sqrt(+wmMode));const cs=cells(g);const d=wafer(w,cs,{max:400});
    el.innerHTML=svg(w,d.h,d.g,'A 300 mm wafer with whole dies filled and partial positions outlined');
    const cap=$('l11-wmap-cap');if(cap){const lab=wmMode==='858'?'26 \u00d7 33 mm (858 mm\u00b2)':wmMode+' mm\u00b2';
      cap.textContent='A 300 mm wafer drawn to scale, dies of '+lab+': '+g.n+' whole dies (filled). Grey ring: the 3 mm edge exclusion; outlined: positions lost at the rim. Dies 0.1 mm apart, best of 1,600 grid positions (40 \u00d7 40 offsets; this page\u2019s script). Squares for 750 and 100 mm\u00b2, since NVIDIA gives only GB202\u2019s area.'}}
  reg(wm);
  const wmB=$('l11-wm-modes');if(wmB)RD.seg(wmB,m=>{wmMode=m;wm()});

  // ---- section 3: defects on one wafer, die area slider
  function ym(){const el=$('l11-ymap'),s=$('l11-ys');if(!el||!s)return;const w=W(el),a=+s.value;$('l11-ysv').textContent=a+' mm\u00b2';
    const side=Math.sqrt(a),g=grid(side,side),cs=cells(g),hit=new Set();
    cs.forEach((c,i)=>{if(c.inside&&L.defects.some(p=>p[0]>=c.x0&&p[0]<=c.x1&&p[1]>=c.y0&&p[1]<=c.y1))hit.add(i)});
    const d=wafer(w,cs,{max:380,hit,pts:L.defects});el.innerHTML=svg(w,d.h,d.g,'Wafer with 71 random defects; dies hit in orange, clean in blue');
    const m=murphy(a),good=g.n*m,usd=I.wafer_usd/good;
    $('l11-yread').innerHTML='<b>'+g.n+'</b> whole dies; this draw: <b>'+hit.size+'</b> hit, <b>'+(g.n-hit.size)+'</b> clean ('+Math.round(100*(g.n-hit.size)/g.n)+'%).<br>Model (Murphy, 0.10 per cm\u00b2): yield <b>'+(100*m).toFixed(1)+'%</b> (Poisson '+(100*poisson(a)).toFixed(1)+'%), '+f1(good)+' good dies, <b>$'+f0(usd)+'</b> per good die, $'+(usd/a).toFixed(2)+' per mm\u00b2.'}
  reg(ym);const ys=$('l11-ys');if(ys)ys.addEventListener('input',ym);

  // ---- section 3: yield and cost per mm2 against area
  reg(()=>{const el=$('l11-ycurve');if(!el)return;const w=W(el),nar=w<480,h=Math.round(Math.min(260,w*.56));const l=44,r=48,t=14,b=34;
    const sx=v=>l+(w-l-r)*v/900,sy=v=>t+(h-t-b)*(1-v),sc=v=>t+(h-t-b)*(1-v/0.8);let g='';
    [0,.25,.5,.75,1].forEach(v=>{g+=line(l,sy(v),w-r,sy(v),'var(--line)')+T(l-5,sy(v)+4,Math.round(v*100)+'%',{a:'end',fs:10.5,fill:'var(--mute)'})});
    [0,.4,.8].forEach(v=>{g+=T(w-r+5,sc(v)+4,'$'+v.toFixed(1),{fs:10.5,fill:'var(--c4)'})});
    [0,200,400,600,800].forEach(v=>{g+=T(sx(v),h-b+14,v,{a:'middle',fs:10.5,fill:'var(--mute)'})});
    g+=T((l+w-r)/2,h-4,'die area (mm\u00b2)',{a:'middle',fs:11,fill:'var(--mute)'});
    g+=line(sx(858),t,sx(858),h-b,'var(--bad)',{dash:'5 4'});
    const py=[],pc=[];L.by_area.forEach(x=>{py.push([sx(x.mm2),sy(x.murphy)]);pc.push([sx(x.mm2),sc(x.usd_per_good_mm2)])});
    g+=path(py,'var(--acc)',{w:2.2})+path(pc,'var(--c4)',{w:2,dash:'6 3'});
    [100,750,858].forEach(a=>{const x=L.by_area.find(z=>z.mm2===a);g+=circ(sx(a),sy(x.murphy),4,'var(--acc)')+circ(sx(a),sc(x.usd_per_good_mm2),4,'var(--c4)')});
    g+=T(sx(120),sy(L.small100.murphy)-8,'yield',{fs:11,fill:'var(--acc)'})+T(sx(560),sc(.54)-10,'$ per good mm\u00b2',{a:'middle',fs:11,fill:'var(--c4)'});
    if(!nar)g+=T(sx(858)-4,t+10,'858',{a:'end',fs:10.5,fill:'var(--bad)'});
    el.innerHTML=svg(w,h,g,'Murphy yield and cost per good square millimetre against die area')});

  // ---- section 4: die areas against the reticle
  reg(()=>{const el=$('l11-ret-fig');if(!el)return;const w=W(el),nar=w<480;const rows=L.chips.map(c=>({n:c.name.split(' ')[0]+' ('+c.year+')',a:c.mm2,b:c.k==='gb202'})).concat([{n:'B200, each die',a:858,hat:1}]);
    const rh=26,lx=nar?104:130,h=rows.length*rh+34,sx=v=>lx+(w-lx-46)*v/900;let g='';
    [0,300,600,900].forEach(v=>{g+=line(sx(v),4,sx(v),rows.length*rh+6,'var(--line)')+T(sx(v),rows.length*rh+20,v,{a:'middle',fs:10.5,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=8+i*rh;g+=T(4,y+13,r.n,{fs:nar?10.5:11.5});
      g+=rect(lx,y+2,sx(r.a)-lx,16,r.hat?'none':(r.b?'var(--acc)':'var(--c2)'),{op:r.hat?1:.75,rx:2,stroke:r.hat?'var(--c2)':null,dash:r.hat?'4 3':null,sw:1.5});
      g+=r.hat?T(lx+6,y+14,nar?'near-reticle; area unpublished':'near-reticle; area not published',{fs:10.5,fill:'var(--mute)'}):T(sx(r.a)-5,y+14,f0(r.a),{a:'end',fs:10.5,w:600})});
    g+=line(sx(858),2,sx(858),rows.length*rh+8,'var(--bad)',{dash:'5 4',w:1.5});
    g+=T(sx(858),rows.length*rh+32,'858 mm\u00b2 = 26 \u00d7 33 mm',{a:'end',fs:10.5,fill:'var(--bad)'});
    el.innerHTML=svg(w,h+6,g,'Die areas of NVIDIA chips against the 858 square millimetre reticle limit')});

  // ---- section 5: three packages in cross-section (schematic)
  const PK=[
    {cap:'The bench\u2019s RTX 5090: one die soldered to an organic substrate (resin and copper layers); the 16 GDDR7 chips sit on the card\u2019s board, joined by board wiring, a 512-bit bus. Schematic, not to scale.'},
    {cap:'One die and its HBM stacks side by side on a silicon interposer (CoWoS-S), on an organic substrate: the P100 to the H100. The interposer carries thousands of fine wires between die and stacks; it is made like a chip, so it is costly to make large (about 3.3 reticles at most). Schematic.'},
    {cap:'Two dies and HBM3E stacks on CoWoS-L (the B200): an organic interposer with small silicon bridges embedded only where dies meet; NV-HBI carries 10 TB/s between the two dies across a bridge. Schematic; eight stacks in the real package, two drawn.'}];
  let pkMode=0;
  function pk(){const el=$('l11-pk');if(!el)return;const w=W(el),nar=w<480,h=200,m=pkMode;let g='';const fs=nar?10:11;
    const board=170,sub=[140,22];
    g+=rect(4,board,w-8,14,'var(--c3)',{op:.35,rx:2})+T(8,board+28,'card or board',{fs:10.5,fill:'var(--mute)'});
    if(m===0){const sx=w*.3,sw=w*.4;g+=rect(sx,sub[0],sw,sub[1],'var(--c5)',{op:.45,rx:3})+T(sx+sw/2,sub[0]+15,'organic substrate',{a:'middle',fs:fs});
      g+=rect(sx+sw*.15,sub[0]-26,sw*.7,24,'var(--acc)',{op:.7,rx:2})+T(sx+sw/2,sub[0]-10,'GB202 die',{a:'middle',fs:fs,fill:'var(--ink)',w:600});
      [[w*.06],[w*.82]].forEach(p=>{g+=rect(p[0],board-18,w*.12,18,'var(--c4)',{op:.75,rx:2})+T(p[0]+w*.06,board-24,'GDDR7',{a:'middle',fs:fs})});
      g+=line(w*.18,board-6,sx,board-6,'var(--ink)',{dash:'3 3'})+line(sx+sw,board-6,w*.82,board-6,'var(--ink)',{dash:'3 3'});
      g+=T(w/2,board+28,'bus through the board: 512 wires',{a:'middle',fs:10.5,fill:'var(--mute)'})}
    else{const sx=w*.06,sw=w*.88;g+=rect(sx,sub[0],sw,sub[1],'var(--c5)',{op:.45,rx:3})+T(sx+sw/2,sub[0]+15,'organic substrate',{a:'middle',fs:fs});
      const iy=sub[0]-16,ih=14;
      if(m===1){g+=rect(sx+sw*.04,iy,sw*.92,ih,'var(--c2)',{op:.55,rx:2})+T(sx+sw/2,iy+11,'silicon interposer (fine wiring)',{a:'middle',fs:fs})}
      else{g+=rect(sx+sw*.04,iy,sw*.92,ih,'var(--c6)',{op:.35,rx:2});g+=rect(sx+sw*.47,iy+2,sw*.06,ih-4,'var(--c2)',{op:.9,rx:1});
        g+=rect(sx+sw*.2,iy+2,sw*.05,ih-4,'var(--c2)',{op:.9,rx:1})+rect(sx+sw*.75,iy+2,sw*.05,ih-4,'var(--c2)',{op:.9,rx:1});
        g+=T(w-8,board+28,'orange: silicon bridges in an organic interposer',{a:'end',fs:10.5,fill:'var(--mute)'})}
      const stack=(x)=>{let s='';for(let k=0;k<(m===1?8:12);k++)s+=rect(x,iy-6-(k+1)*((m===1?44:46)/(m===1?8:12)),sw*.12,(m===1?44:46)/(m===1?8:12)-1,'var(--c4)',{op:.75});
        s+=rect(x,iy-6,sw*.12,5,'var(--c3)',{op:.9});return s};
      g+=stack(sx+sw*.06);g+=stack(sx+sw*.82);g+=T(sx+sw*.12,iy-60,'HBM',{a:'middle',fs:fs})+T(sx+sw*.88,iy-60,'HBM',{a:'middle',fs:fs});
      if(m===1){g+=rect(sx+sw*.26,iy-30,sw*.48,28,'var(--acc)',{op:.7,rx:2})+T(sx+sw/2,iy-12,'GPU die',{a:'middle',fs:fs,w:600})}
      else{g+=rect(sx+sw*.21,iy-30,sw*.28,28,'var(--acc)',{op:.7,rx:2})+rect(sx+sw*.51,iy-30,sw*.28,28,'var(--acc)',{op:.7,rx:2});
        g+=T(sx+sw*.35,iy-12,'die 1',{a:'middle',fs:fs,w:600})+T(sx+sw*.65,iy-12,'die 2',{a:'middle',fs:fs,w:600});
        g+=T(sx+sw/2,iy-36,'NV-HBI 10 TB/s',{a:'middle',fs:fs,fill:'var(--c2)',w:600})}}
    el.innerHTML=svg(w,h-10,'<g transform="translate(0,-40)">'+g+'</g>','Schematic cross-section of a GPU package');const c=$('l11-pk-cap');if(c)c.textContent=PK[m].cap}
  reg(pk);const pkB=$('l11-pk-modes');if(pkB)RD.seg(pkB,v=>{pkMode=+v;pk()});

  // ---- section 6: an HBM stack in cross-section (schematic)
  const HB=[
    {n:4,lab:'HBM2 (P100): 4 DRAM dies of 8 Gbit on a base die: 4 GB; 1,024 data wires; over 5,000 TSVs per DRAM die (NVIDIA)',base:'base die (memory maker)'},
    {n:12,lab:'HBM3E 12-high: 12 DRAM dies of 24 Gbit: 36 GB; 1,024 data wires at 9.6 Gb/s: 1,229 GB/s; dies about 40% thinner than the 8-high\u2019s (reported), same stack height',base:'base die (memory maker\u2019s process)'},
    {n:12,lab:'HBM4 12-high: 36 GB with 24 Gbit dies; 2,048 data wires at up to 8 Gb/s: 2,048 GB/s (JEDEC); the base die from a logic foundry (TSMC 12 nm or 5 nm class for SK hynix)',base:'base die (logic foundry)'}];
  let hbMode=1;
  function hb(){const el=$('l11-hb');if(!el)return;const w=W(el),nar=w<480,m=HB[hbMode],h=230;let g='';const x0=nar?40:70,sw=Math.min(w-x0-90,300);
    const top=18,bot=176,dh=(bot-top-24)/12,dz=m.n*dh;const b0=bot-22;
    g+=rect(x0-20,bot,sw+40,14,'var(--c2)',{op:.5,rx:2})+T(x0+sw/2,bot+11,'interposer',{a:'middle',fs:10.5});
    g+=rect(x0,b0,sw,20,hbMode===2?'var(--c6)':'var(--c3)',{op:.85,rx:2});
    for(let k=0;k<m.n;k++){const y=b0-(k+1)*dh;g+=rect(x0,y+1,sw,dh-2.2,'var(--c4)',{op:.7})}
    const nt=nar?5:7;for(let t=0;t<nt;t++){const x=x0+sw*(t+.5)/nt;g+=line(x,b0-dz,x,b0+20,'var(--ink)',{w:1.6})}
    for(let k=0;k<=m.n;k++){const y=b0-k*dh;for(let t=0;t<nt;t++){const x=x0+sw*(t+.5)/nt;g+=circ(x,y,1.8,'var(--bad)')}}
    const lx=x0+sw+8;g+=T(lx,b0-dz/2,m.n+' DRAM dies',{fs:11})+T(lx,b0-dz/2+14,'(thinned)',{fs:10.5,fill:'var(--mute)'});
    g+=T(lx,b0-dz-4,'TSVs: lines',{fs:10.5,fill:'var(--mute)'})+T(lx,b0+14,'base die',{fs:11})+T(x0+sw/2,bot+30,m.base+'; microbumps: dots',{a:'middle',fs:10.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h-20+30,g,'Schematic cross-section of an HBM stack');const c=$('l11-hb-cap');if(c)c.textContent=m.lab+'. Schematic: thicknesses and TSV counts not to scale.'}
  reg(hb);const hbB=$('l11-hb-modes');if(hbB)RD.seg(hbB,v=>{hbMode=+v;hb()});

  // ---- section 7: the supply chain
  reg(()=>{const el=$('l11-chain');if(!el)return;const w=W(el),nar=w<480;const bw=nar?w-16:(w-40)/2;let g='',h;
    const box=(x,y,ww,hh,c,t1,t2,t3)=>rect(x,y,ww,hh,c,{op:.18,rx:8,stroke:c,sw:1.5})+T(x+10,y+20,t1,{fs:12,w:600})+T(x+10,y+38,t2,{fs:10.5})+(t3?T(x+10,y+54,t3,{fs:10.5,fill:'var(--mute)'}):'');
    if(nar){g+=box(8,6,bw,62,'var(--acc)','2 logic dies','reticle-limited, leading-edge wafer','TSMC, Oct 2025: front end "very tight"');
      g+=box(8,88,bw,62,'var(--c4)','8 HBM4 stacks (as reported)','96 DRAM dies + 8 base dies','SK hynix, Oct 2026: sold out through 2029');
      g+=box(8,176,bw,62,'var(--bad)','1 CoWoS-L package','dies + stacks joined, tested','TSMC, Jul 2026: "limiting my customers"');
      g+=T(w/2,83,'+',{a:'middle',fs:16,w:600})+line(w/2,150,w/2,176,'var(--ink)',{w:2})+box(8,266,bw,44,'var(--good)','1 Rubin GPU','','');g+=line(w/2,238,w/2,266,'var(--ink)',{w:2});h=316}
    else{g+=box(8,6,bw,62,'var(--acc)','2 logic dies','reticle-limited, leading edge','TSMC, Oct 2025: "very tight"');
      g+=box(32+bw,6,bw,62,'var(--c4)','8 HBM4 stacks (reported)','96 DRAM dies + 8 base dies','SK hynix: sold out to 2029');
      g+=line(8+bw/2,68,w/2,104,'var(--ink)',{w:2})+line(32+bw*1.5,68,w/2,104,'var(--ink)',{w:2});
      g+=box(w/2-bw/2,104,bw,62,'var(--bad)','1 CoWoS-L package','dies and stacks joined, tested','TSMC, Jul 2026: "limiting"');
      g+=line(w/2,166,w/2,190,'var(--ink)',{w:2})+box(w/2-bw/2,190,bw,30,'var(--good)','1 Rubin GPU','','');h=226}
    el.innerHTML=svg(w,h,g,'The parts of one Rubin GPU and the makers\u2019 statements about each')});

  // ---- section 8: transistors per GPU (log) and memory per GPU
  const GEN=[{n:'V100',y:2017,t:[21.1],gb:16,tb:.9},{n:'A100',y:2020,t:[54.2],gb:80,tb:2.039},{n:'H100',y:2022,t:[80],gb:80,tb:3.35},{n:'H200',y:2023,t:[80],gb:141,tb:4.8},
    {n:'B200',y:2024,t:[104,104],gb:192,tb:8},{n:'B300',y:2025,t:[104,104],gb:288,tb:8},{n:'Rubin',y:2026,t:[168,168],gb:288,tb:19.2}];
  window.L11G=GEN;
  reg(()=>{const el=$('l11-gtr');if(!el)return;const w=W(el),nar=w<480,h=240,l=40,r=10,t=12,b=34;const G=GEN.filter(x=>x.n!=='H200');
    const sy=v=>t+(h-t-b)*(1-v/350),bw=(w-l-r)/(G.length+1);let g='';
    [0,100,200,300].forEach(v=>{g+=line(l,sy(v),w-r,sy(v),'var(--line)')+T(l-5,sy(v)+4,v,{a:'end',fs:10.5,fill:'var(--mute)'})});
    g+=T(4,10,'B transistors',{fs:10.5,fill:'var(--mute)'});
    G.concat([{n:'GB202',y:2025,t:[92.2],bench:1}]).forEach((x,i)=>{const xx=l+i*bw+bw*.15,bb=bw*.7,tot=x.t.reduce((a,c)=>a+c,0);
      if(x.bench)g+=rect(xx,sy(tot),bb,sy(0)-sy(tot),'none',{stroke:'var(--acc)',sw:1.8,dash:'4 3',rx:2});
      else{const y1=sy(tot);if(x.t.length===2){const ym=sy(tot/2);g+=rect(xx,ym,bb,sy(0)-ym,'var(--c2)',{op:.75})+rect(xx,y1,bb,ym-y1-1.5,'var(--c2)',{op:.45})}
        else g+=rect(xx,y1,bb,sy(0)-y1,'var(--c2)',{op:.75})}
      g+=T(xx+bb/2,sy(tot)-4,f1(tot).replace('.0',''),{a:'middle',fs:10.5});g+=T(xx+bb/2,h-b+14,x.n,{a:'middle',fs:nar?10:11});g+=T(xx+bb/2,h-b+27,x.y,{a:'middle',fs:10.5,fill:'var(--mute)'})});
    el.innerHTML=svg(w,h,g,'Transistors per GPU by generation, split into dies')});
  reg(()=>{const el=$('l11-gmem');if(!el)return;const w=W(el),nar=w<480,h=230,l=40,r=40,t=12,b=34;
    const G=GEN.concat([{n:'5090',y:2025,gb:32,tb:1.792,bench:1}]);const sy=v=>t+(h-t-b)*(1-v/320),sb=v=>t+(h-t-b)*(1-v/20),bw=(w-l-r)/G.length;let g='';
    [0,100,200,300].forEach(v=>{g+=line(l,sy(v),w-r,sy(v),'var(--line)')+T(l-5,sy(v)+4,v,{a:'end',fs:10.5,fill:'var(--mute)'})});
    [0,10,20].forEach(v=>{g+=T(w-r+5,sb(v)+4,v,{fs:10.5,fill:'var(--c4)'})});
    g+=T(4,10,'GB',{fs:10.5,fill:'var(--mute)'})+T(w-4,10,'TB/s',{a:'end',fs:10.5,fill:'var(--c4)'});
    G.forEach((x,i)=>{const xx=l+i*bw+bw*.15,bb=bw*.7;g+=rect(xx,sy(x.gb),bb,sy(0)-sy(x.gb),x.bench?'var(--acc)':'var(--c2)',{op:x.bench?.5:.7,rx:2});
      g+=circ(xx+bb/2,sb(x.tb),4.5,'var(--c4)');g+=T(xx+bb/2,h-b+14,x.n,{a:'middle',fs:nar?9.5:11})});
    el.innerHTML=svg(w,h,g,'Memory capacity and bandwidth per GPU by generation')});

  // ---- closing: the bench chip in five numbers
  reg(()=>{const el=$('l11-flow');if(!el)return;const w=W(el),nar=w<480;const items=[['Wafer','72 whole dies','of 750 mm\u00b2'],['Yield (model)','49.5% clean','about $477 each'],['Harvest','170 of 192 SMs','on the RTX 5090'],['Reticle','87% of the field','750 of 858 mm\u00b2'],['Package','1 die, no HBM','GDDR7 on the board']];
    const cols=nar?1:2,cw=(w-16-(cols-1)*10)/cols,rh=56;let g='';
    items.forEach((it,i)=>{const c=i%cols,r=Math.floor(i/cols),x=8+c*(cw+10),y=4+r*(rh+8);g+=rect(x,y,cw,rh,'var(--acc)',{op:.12,rx:8,stroke:'var(--acc)',sw:1});
      g+=T(x+10,y+18,it[0],{fs:11,fill:'var(--mute)'})+T(x+10,y+36,it[1],{fs:13,w:600})+T(x+10,y+50,it[2],{fs:10.5,fill:'var(--mute)'})});
    const rows=Math.ceil(items.length/cols);el.innerHTML=svg(w,rows*(rh+8)+4,g,'The bench chip in five numbers')});

  // ---- summary: the zoom ladder
  reg(()=>{const el=$('l11-zoom');if(el&&D)D.draw(el,'zoomLadder',{hl:'gpu',width:W(el)})});

  // ---- Advanced A1: the full table and good dies against area
  reg(()=>{const el=$('ad-yield-t');if(!el||el.dataset.done)return;el.dataset.done=1;
    let s='<table class="dl-t"><tr><th>Die area</th><th>Whole dies (grid)</th><th>Formula</th><th>Poisson</th><th>Murphy</th><th>Good dies</th><th>$ per good die</th><th>$ per good mm\u00b2</th></tr>';
    L.by_area.forEach(x=>{s+='<tr><td class="n">'+x.mm2+' mm\u00b2</td><td class="n">'+x.gross+'</td><td class="n">'+f1(x.formula)+'</td><td class="n">'+(100*x.poisson).toFixed(1)+'%</td><td class="n">'+(100*x.murphy).toFixed(1)+'%</td><td class="n">'+f1(x.good_murphy)+'</td><td class="n">'+f0(x.usd_per_good)+'</td><td class="n">'+x.usd_per_good_mm2.toFixed(2)+'</td></tr>'});
    el.innerHTML=s+'</table>'});
  reg(()=>{const el=$('ad-ydies');if(!el)return;const w=W(el),h=240,l=44,r=12,t=12,b=34;const sx=v=>l+(w-l-r)*v/900,sy=v=>t+(h-t-b)*(1-Math.log10(v/10)/Math.log10(150));let g='';
    [10,30,100,300,1000].forEach(v=>{g+=line(l,sy(v),w-r,sy(v),'var(--line)')+T(l-5,sy(v)+4,v,{a:'end',fs:10.5,fill:'var(--mute)'})});
    [0,300,600,900].forEach(v=>{g+=T(sx(v),h-b+14,v,{a:'middle',fs:10.5,fill:'var(--mute)'})});g+=T((l+w-r)/2,h-4,'die area (mm\u00b2)',{a:'middle',fs:11,fill:'var(--mute)'});
    const pg=[],pd=[];L.by_area.forEach(x=>{pg.push([sx(x.mm2),sy(x.gross)]);pd.push([sx(x.mm2),sy(x.good_murphy)])});
    g+=path(pg,'var(--c2)',{w:2,dash:'5 3'})+path(pd,'var(--acc)',{w:2.2});L.by_area.forEach(x=>{g+=circ(sx(x.mm2),sy(x.good_murphy),3,'var(--acc)')});
    const r5=L.by_area.find(z=>z.mm2===500),r4=L.by_area.find(z=>z.mm2===400);g+=T(sx(500),sy(r5.gross*1.5),'whole dies',{fs:11,fill:'var(--c2)'})+T(sx(400)-6,sy(r4.good_murphy*0.62),'good dies',{a:'end',fs:11,fill:'var(--acc)'});
    el.innerHTML=svg(w,h,g,'Whole and good dies per wafer against die area')});
})();
