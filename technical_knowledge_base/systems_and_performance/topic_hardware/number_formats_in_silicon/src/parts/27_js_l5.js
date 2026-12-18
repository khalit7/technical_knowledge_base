// ---- Lesson 5 (Reading tab): every figure, drawn from window.L5 (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const L=window.L5,$=id=>document.getElementById(id),D=window.HWWD;
  if(!L||!D){window.__jsErr&&window.__jsErr('lesson data or world_draw.js missing');return}
  const svg=RD.svg,T=RD.t,f0=v=>Math.round(v).toLocaleString('en-US'),f1=v=>(+v).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}),f2=v=>(+v).toFixed(2);
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const F={};L.fmts.forEach(f=>F[f.k]=f);
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  // a horizontal bar chart on a log2 axis: rows [{label, v, tick, tick2, sub, col}], from lo to hi
  function logBars(w,rows,lo,hi,o){o=o||{};const nar=w<480,lab=nar?96:150,x0=lab,x1=w-(nar?54:70),bh=nar?17:19,gap=nar?9:10,top=34;
    const X=v=>x0+(Math.log2(v)-Math.log2(lo))/(Math.log2(hi)-Math.log2(lo))*(x1-x0);let g='';
    for(let p=Math.ceil(Math.log2(lo));p<=Math.floor(Math.log2(hi));p++){const v=2**p,x=X(v);g+=line(x,top-4,x,top+rows.length*(bh+gap),'var(--line)');
      if(p%(o.every||1)===0)g+=T(x,top-7,f0(v),{a:'middle',fs:9.5,fill:'var(--mute)'})}
    rows.forEach((r,i)=>{const y=top+i*(bh+gap);g+=T(lab-6,y+bh*.7,r.label,{a:'end',fs:nar?10:11.5});
      if(r.v){g+=rect(x0,y,X(r.v)-x0,bh,r.col||'var(--acc)',{rx:3,op:.85});const tx=Math.max(X(r.v),...[r.tick,r.tick2].filter(t=>t&&Math.abs(X(t)-X(r.v))<40).map(X))+5;g+=T(tx,y+bh*.7,r.vl||f1(r.v),{fs:nar?9.5:11,w:600})}
      else g+=T(x0+4,y+bh*.7,r.vl||'',{fs:10,fill:'var(--mute)'});
      [r.tick,r.tick2].forEach(t=>{if(t){const x=X(t);g+=line(x,y-3,x,y+bh+3,'var(--ink)',{w:2})+rect(x-3,y-5,6,4,'var(--ink)')}});
      if(r.sub)g+=T(x0+4,y+bh+gap-1.5,r.sub,{fs:nar?8.5:9.5,fill:'var(--mute)'})});
    return {g,h:top+rows.length*(bh+gap)+4}}

  // opening: TFLOP/s of the 8192 matmul in eight formats, datasheet rows as ticks
  reg(()=>{const el=$('l5-f0');if(!el)return;const w=W(el);
    const order=['fp32','tf32','bf16','fp16','fp16acc16','fp8','int8','mxfp8','nvfp4'],nar=w<480;
    const rows=order.map(k=>{const f=F[k];return {label:f.label.replace(' (lanes)','').replace('fp16, fp16 sums',nar?'fp16/16':'fp16, fp16 sums'),v:f.tflops,tick:f.row,tick2:(k==='fp8'||k==='mxfp8')?f.full:null,col:k==='fp32'?'var(--c5)':'var(--acc)',sub:nar?null:(f.bits+' bits, '+f0(f.mhz)+' MHz')}});
    const r=logBars(w,rows,32,2048,{});let g=T(4,11,'GPU 0, 8192 matmul, 600 W limit, 4 s each; TFLOP/s',{fs:10.5,fill:'var(--mute)'})+r.g;
    el.innerHTML=svg(w,r.h+6,g,'Throughput of the 8192 matmul in eight formats on a doubling scale, with datasheet rows')});

  // section 1: the formats drawn bit by bit
  reg(()=>{const el=$('l5-f1');if(!el)return;const w=W(el),nar=w<480;
    const fm=[['fp32',8,23,'3.4e38','1 in 8,388,608'],['bf16',8,7,'3.4e38','1 in 128'],['fp16',5,10,'65,504','1 in 1,024'],['fp8 e4m3',4,3,'448','1 in 8'],['fp8 e5m2',5,2,'57,344','1 in 4'],['fp4 e2m1',2,1,'6','1 in 2']];
    const lab=nar?58:74,right=nar?84:150,bw=Math.min(14,(w-lab-right-14)/33),rh=nar?30:32;let g=T(4,11,'One box per stored bit; dashed: the hidden 1',{fs:10.5,fill:'var(--mute)'});
    fm.forEach((f,i)=>{const y=22+i*rh;let x=lab;g+=T(lab-6,y+bw*.85,f[0],{a:'end',fs:nar?10:11.5,w:600});
      g+=rect(x,y,bw-1.5,bw,'var(--dim)',{rx:2});x+=bw;
      for(let j=0;j<f[1];j++){g+=rect(x,y,bw-1.5,bw,'var(--c2)',{rx:2,op:.85});x+=bw}
      g+=rect(x+1,y+1,bw-3.5,bw-2,'none',{rx:2,stroke:'var(--acc)',dash:'2 2'});x+=bw;
      for(let j=0;j<f[2];j++){g+=rect(x,y,bw-1.5,bw,'var(--acc)',{rx:2,op:.8});x+=bw}
      const tx=w-right+4;g+=T(tx,y+bw*.55,'max '+f[3],{fs:nar?9:10.5});g+=T(tx,y+bw*.55+11,'step '+f[4],{fs:nar?8.5:9.5,fill:'var(--mute)'})});
    const yL=22+fm.length*rh+4;g+=rect(4,yL,10,9,'var(--dim)',{rx:2})+T(18,yL+8,'sign',{fs:10});g+=rect(54,yL,10,9,'var(--c2)',{rx:2})+T(68,yL+8,'exponent: range',{fs:10});
    g+=rect(nar?4:160,nar?yL+14:yL,10,9,'var(--acc)',{rx:2})+T(nar?18:174,(nar?yL+14:yL)+8,'fraction: precision',{fs:10});
    el.innerHTML=svg(w,yL+(nar?28:16),g,'Bit layouts of six floating-point formats with their largest value and step')});

  // section 2: partial products grid and the bench's energy per FLOP
  let f2k='bf16';
  reg(()=>{const el=$('l5-f2');if(!el)return;const w=W(el),nar=w<480;const sig={fp32:24,fp16:11,bf16:8,fp8:4,nvfp4:2}[f2k];
    const side=Math.min(nar?170:200,w*.45),c=side/24;let g=T(4,11,sig+' x '+sig+' = '+f0(sig*sig)+' one-bit products ('+(f2k==='nvfp4'?'fp4 e2m1':f2k==='fp8'?'fp8 e4m3':f2k)+')',{fs:11,w:600});
    const x0=8,y0=20;g+=rect(x0,y0,side,side,'var(--soft)',{stroke:'var(--line)'});
    for(let i=0;i<sig;i++)for(let j=0;j<sig;j++)g+=rect(x0+side-(j+1)*c+.5,y0+i*c+.5,c-1,c-1,'var(--acc)',{op:.85});
    g+=T(x0+side/2,y0+side+13,'faint square: fp32, 576',{a:'middle',fs:9.5,fill:'var(--mute)'});
    // energy bars to the right (or below on narrow)
    const order=['fp32','tf32','bf16','fp16','fp8','int8','mxfp8','nvfp4'];
    const bx=nar?8:x0+side+24,by=nar?y0+side+28:y0,bwid=nar?w-16:w-bx-8,rh=nar?18:(side+8)/order.length,mx=F.fp32.pj;
    g+=T(bx,by-6+(nar?0:0),'pJ per FLOP at 600 W (bench)',{fs:10.5,fill:'var(--mute)'});
    order.forEach((k,i)=>{const f=F[k],y=by+i*rh,lw=nar?62:56,len=(bwid-lw-40)*f.pj/mx,hl=(k===f2k)||(f2k==='fp8'&&k==='fp8');
      g+=T(bx+lw-4,y+rh*.62,f.label.replace(' (lanes)','').replace('fp16, fp16 sums','fp16/16'),{a:'end',fs:9.5,w:hl?700:400});
      g+=rect(bx+lw,y+2,len,rh-5,hl?'var(--c2)':'var(--acc)',{rx:2,op:hl?1:.6});g+=T(bx+lw+len+3,y+rh*.62,f2(f.pj),{fs:9.5})});
    const h=nar?by+order.length*rh+6:Math.max(y0+side+20,by+order.length*rh+6);
    el.innerHTML=svg(w,h,g,'Grid of one-bit products for the chosen format and the bench energy per FLOP for every format')});
  const m2=$('l5-f2m');if(m2)RD.seg(m2,m=>{f2k=m;draws[2]()});

  // section 4: multiply-adds per SM per clock, rows and bench (random or zeros)
  let f3m='r';
  reg(()=>{const el=$('l5-f3');if(!el)return;if(f3m==='d'||f3m==='b'){accFig(el,f3m==='d'?'1':'2');return}const w=W(el),nar=w<480;
    const ks=['tf32','bf16','fp16acc16','int8','nvfp4'];
    const rows=ks.map(k=>{const f=F[k],z=f3m==='z';const v=z?f.z_ma:f.ma,mhz=z?f.z_mhz:f.mhz,wt=z?f.z_w:f.w;
      return {label:f.label,v,vl:f0(v),tick:f.row_ma,col:z?'var(--c3)':'var(--acc)',sub:f0(mhz)+' MHz, '+f0(wt)+' W'+(f.frac_row&&!z?', '+f.frac_row+'% of the row':'')}});
    const r=logBars(w,rows,64,2048,{});let g=T(4,11,(f3m==='z'?'All-zero matrices':'Random matrices')+': multiply-adds per SM per clock; ticks = datasheet rows',{fs:10.5,fill:'var(--mute)'})+r.g;
    el.innerHTML=svg(w,r.h+6,g,'Multiply-adds per SM per clock for five formats against datasheet rows')});
  const m3=$('l5-f3m');if(m3)RD.seg(m3,m=>{f3m=m;draws[3]()});

  // section 3: the overflow (mode 0); section 4's figure reuses modes 1 (rows by card) and 2 (the bench's fp16 pair and fp8)
  function accFig(el,f4m){const w=W(el),nar=w<480;let g='',h=0;
    if(f4m==='0'){g+=T(4,11,'Setup: 64 products of 448 x 448 = 200,704, added one by one',{fs:10.5,fill:'var(--mute)'});
      const x0=nar?50:60,x1=w-12,top=26,H=150,max=L.acc.exact,Y=v=>top+H-(v/max)*H;
      g+=line(x0,top,x0,top+H,'var(--line)')+line(x0,top+H,x1,top+H,'var(--line)');
      let p='';for(let k=0;k<=64;k++){const x=x0+k/64*(x1-x0);p+=(k?'L':'M')+x.toFixed(1)+' '+Y(k*200704).toFixed(1)}
      g+='<path d="'+p+'" fill="none" stroke="var(--c3)" stroke-width="2.5"/>';
      const yo=Y(L.acc.fp16_max);g+=line(x0,yo,x1,yo,'var(--bad)',{dash:'4 3'})+T(x1,yo-5,'fp16 largest: 65,504',{a:'end',fs:10,fill:'var(--bad)'});
      g+=T(x1,Y(max)+12,'fp32 sum: '+f0(max)+', exact',{a:'end',fs:10.5,w:600,fill:'var(--c3)'});
      g+=T(x0+8,top+16,'An fp16 sum passes 65,504 at the first product:',{fs:10,fill:'var(--bad)'})+T(x0+8,top+29,'infinity. The fp32 sum (green) stays exact.',{fs:10,fill:'var(--bad)'});
      g+=T(x0,top+H+13,'0',{a:'middle',fs:9.5,fill:'var(--mute)'})+T(x1,top+H+13,'64 products',{a:'end',fs:9.5,fill:'var(--mute)'});h=top+H+20}
    else if(f4m==='1'){g+=T(4,11,nar?'Rows, per SM per clock':'Published rows (each card\'s whitepaper), multiply-adds per SM per clock',{fs:10.5,fill:'var(--mute)'});
      const lab=nar?118:170,x0=lab,x1=w-40,mx=1024,bh=12;let y=24;
      L.sheets.forEach(c=>{g+=T(4,y+10,c.card+' ('+c.chip+')',{fs:nar?10:11,w:600});y+=14;
        [['fp16, fp16 sums',c.fp16_sum16_ma,'var(--c3)'],['fp16/bf16, fp32 sums',c.fp16_sum32_ma,'var(--acc)']].forEach(b=>{g+=T(lab-6,y+bh-2,b[0],{a:'end',fs:9.5});
          g+=rect(x0,y,(x1-x0)*b[1]/mx,bh,b[2],{rx:2,op:.85})+T(x0+(x1-x0)*b[1]/mx+4,y+bh-2,f0(b[1]),{fs:10,w:600});y+=bh+3});y+=8});h=y}
    else{g+=T(4,11,'The bench, GPU 0, 600 W, 4 s windows: multiply-adds per SM per clock',{fs:10.5,fill:'var(--mute)'});
      const rows=[{label:'fp16, fp32 sums',v:F.fp16.ma,vl:f0(F.fp16.ma),tick:256,sub:'row 256'},{label:'fp16, fp16 sums',v:F.fp16acc16.ma,vl:f0(F.fp16acc16.ma),tick:512,col:'var(--c3)',sub:'row 512: '+L.ratios.fp16_sum16_over_sum32_ma+' times the fp32-sums run'},
        {label:'fp8, fp32 sums',v:F.fp8.ma,vl:f0(F.fp8.ma),tick:512,tick2:1024,col:'var(--c2)',sub:'rows 512 (fp32 sums) and 1,024'},{label:'MXFP8, fp32 sums',v:F.mxfp8.ma,vl:f0(F.mxfp8.ma),tick:512,tick2:1024,col:'var(--c2)',sub:L.ratios.mxfp8_frac_full+'% of 1,024'}];
      const r=logBars(w,rows,128,2048,{});g+=r.g;h=r.h}
    el.innerHTML=svg(w,h+6,g,f4m==='0'?'64 products of 448 x 448 overflow an fp16 sum and stay exact in fp32':f4m==='1'?'Per SM per clock rows by card: GeForce half rate against the workstation cards':'The bench: fp16 with fp16 and fp32 sums, and fp8 with fp32 sums')}
  reg(()=>{const el=$('l5-f4');if(el)accFig(el,'0')});

  // section 5: sixteen weights, the scale, the e2m1 grid
  let f5m='0';
  reg(()=>{const el=$('l5-f5');if(!el)return;const w=W(el),nar=w<480;const N=L.nv,st=+f5m,rows=N.rows;
    if(f5m==='p'){const top=30,H=nar?200:220,x0=34,x1=w-10,lim=60,Y=v=>top+H/2-v/lim*(H/2),dx=(x1-x0)/16,sm=6*Math.round(N.amax/6/N.t_scale);
      let g=T(4,11,'Step 2: divided by the per-tensor scale '+N.t_scale.toFixed(6)+': largest '+(N.amax/N.t_scale).toFixed(1)+' = 6 x '+(N.amax/6/N.t_scale).toFixed(2)+', stored scale 9',{fs:nar?9.5:10.5,fill:'var(--mute)'});
      g+=line(x0,Y(0),x1,Y(0),'var(--line)');[sm,-sm].forEach(v=>g+=line(x0,Y(v),x1,Y(v),'var(--c2)',{dash:'4 3'})+T(x0-3,Y(v)+3,(v>0?'+':'')+v,{a:'end',fs:8.5,fill:'var(--c2)'}));
      rows.forEach((r,i)=>{const cx=x0+dx*(i+.5);g+='<circle cx="'+cx.toFixed(1)+'" cy="'+Y(r.v/N.t_scale).toFixed(1)+'" r="4" fill="var(--acc)"/>'});
      const y=top+H+16;g+=T(4,y,'orange lines: 6 x the stored scale 9 = 54, where e2m1\'s largest will land',{fs:10,fill:'var(--mute)'});
      el.innerHTML=svg(w,y+8,g,'Sixteen weights divided by the per-tensor scale, against six times the stored block scale');return}
    const grid=[0,.5,1,1.5,2,3,4,6];const top=30,H=nar?200:220,x0=34,x1=w-10,lim=st===0?0.026:7,Y=v=>top+H/2-v/lim*(H/2);
    let g=T(4,11,['Step 1: the 16 weights of the 0.5B guest (layer 0, query projection, row 0)','Step 2: divided by the effective scale, stored 9 x per-tensor 0.000456 = 0.00411','Step 3: rounded to e2m1 and read back: '+N.err_nv+'% error, 4.5 bits each','Step 4: MXFP4 scale 2^-6 / 4 = 0.00390625 (6.09 clamped to 6): '+N.err_mx+'% error'][st],{fs:nar?9.5:10.5,fill:'var(--mute)'});
    g+=line(x0,Y(0),x1,Y(0),'var(--line)');
    if(st===0){[0.02,0.01,-0.01,-0.02].forEach(v=>g+=line(x0,Y(v),x1,Y(v),'var(--line)',{dash:'2 3'})+T(x0-3,Y(v)+3,(v>0?'+':'')+v,{a:'end',fs:9,fill:'var(--mute)'}))}
    else{const sc=st===3?N.mx_scale/N.scale:1;grid.concat(grid.slice(1).map(v=>-v)).forEach(v=>{const yy=Y(v*sc);if(Math.abs(v*sc)<=lim)g+=line(x0,yy,x1,yy,'var(--c2)',{op:.35})+T(x0-3,yy+3,String(v),{a:'end',fs:8.5,fill:'var(--c2)'})})}
    const dx=(x1-x0)/16;
    rows.forEach((r,i)=>{const cx=x0+dx*(i+.5);let v,q=null;
      if(st===0)v=r.v;else if(st===1)v=r.q;else if(st===2){v=r.q;q=r.c}else{v=r.v/N.scale;q=r.mx/N.scale}
      g+='<circle cx="'+cx.toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="4" fill="var(--acc)" opacity="'+(q!=null?.45:.95)+'"/>';
      if(q!=null){g+=line(cx,Y(v),cx,Y(q),'var(--ink)',{op:.5})+'<circle cx="'+cx.toFixed(1)+'" cy="'+Y(q).toFixed(1)+'" r="4.5" fill="'+(q===0&&r.v!==0?'var(--bad)':'var(--c3)')+'"/>'}});
    let y=top+H+16;
    if(st>=2)g+=T(4,y,'blue: weight / scale; green: stored value; red: became 0',{fs:10,fill:'var(--mute)'});
    else if(st===0)g+=T(4,y,'block max '+N.amax.toFixed(4)+'; tensor max '+N.t_amax.toFixed(4)+', per-tensor scale '+N.t_amax.toFixed(4)+' / 2,688 = '+N.t_scale.toFixed(6),{fs:nar?8.5:10,fill:'var(--mute)'});
    else g+=T(4,y,'orange lines: the 15 values e2m1 can hold',{fs:10,fill:'var(--mute)'});
    el.innerHTML=svg(w,y+8,g,'Sixteen real weights scaled and rounded to fp4 e2m1')});
  const m5=$('l5-f5m');if(m5)RD.seg(m5,m=>{f5m=m;draws[5]()});

  // section 6: bytes and time, scaled to bf16
  reg(()=>{const el=$('l5-f6');if(!el)return;const w=W(el),nar=w<480;const d=L.dec;
    const ks=[['bf16','bf16_32'],['fp8 e4m3','fp8_32'],['int8','int8_32'],['NVFP4','nvfp4_32']];const b0=d.bf16_32.mib,t0=d.bf16_32.us;
    const lab=nar?64:80,x0=lab,x1=w-(nar?92:120),bh=14;let y=24,g=T(4,11,'GPU 0, 32 rows x an 8192 x 8192 weight from DRAM, about 2,935 MHz',{fs:10.5,fill:'var(--mute)'});
    ks.forEach(([n,k])=>{const r=d[k];g+=T(lab-6,y+bh+2,n,{a:'end',fs:11,w:600});
      g+=rect(x0,y,(x1-x0)*r.mib/b0,bh,'var(--acc)',{rx:2,op:.4})+T(x0+(x1-x0)*r.mib/b0+4,y+bh-3,f0(r.mib)+' MiB',{fs:10});y+=bh+2;
      g+=rect(x0,y,(x1-x0)*r.us/t0,bh,'var(--acc)',{rx:2,op:.95})+T(x0+(x1-x0)*r.us/t0+4,y+bh-3,f1(r.us)+' \u00b5s',{fs:10,w:600});y+=bh+12});
    g+=rect(4,y,10,9,'var(--acc)',{op:.4})+T(18,y+8,'weight bytes',{fs:10})+rect(110,y,10,9,'var(--acc)')+T(124,y+8,'time per matmul',{fs:10});
    el.innerHTML=svg(w,y+16,g,'Weight size and time of a decode-like matmul in four formats')});

  // summary: the zoom ladder (world), this lesson's rungs
  reg(()=>{const el=$('l5-ladder');if(el)D.draw(el,'zoomLadder',{hl:['fma','gpu'],width:Math.min(520,RD.width(el))})});
})();
