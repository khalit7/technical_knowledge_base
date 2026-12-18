// ---- Lesson 2 (Reading tab): every figure, drawn from window.L2 (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const L=window.L2,$=id=>document.getElementById(id),D=window.HWWD;
  if(!L||!D){window.__jsErr&&window.__jsErr('lesson data or world_draw.js missing');return}
  const svg=RD.svg,T=RD.t,f0=v=>Math.round(v).toLocaleString('en-US'),f1=v=>(+v).toFixed(1);
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));

  // opening: the bench card (world)
  reg(()=>{const el=$('l2-bench');if(el)D.draw(el,'benchCard',{})});

  // section 1: GB202's plan (12 GPCs x 16 SM slots, 170 on) and one SM opened
  reg(()=>{const el=$('l2-f1');if(!el)return;const w=W(el),nar=w<480;const B=L.bench;
    // which 22 slots are off is not published: 1 whole GPC (16) plus 6 spread over others, drawn to make 170 of 192 visible
    const off=new Set();for(let i=0;i<16;i++)off.add(11*16+i);[0,2,4,6,8,10].forEach(g=>off.add(g*16+15));
    const cols=nar?4:6,rows=12/cols,pad=6,gw=(w-pad*(cols+1))/cols,cs=(gw-10)/4,gh=cs*4+18;
    let g='',y0=4;const mcH=12;
    for(let i=0;i<8;i++){g+=rect(pad+i*(w-2*pad)/8+2,y0,(w-2*pad)/8-4,mcH,'var(--c4)',{rx:2,op:.55})}
    g+=T(w/2,y0+mcH-2.5,'8 of 16 GDDR7 memory controllers',{a:'middle',fs:9.5,fill:'var(--ink)'});
    let y=y0+mcH+6,on=0;
    for(let gp=0;gp<12;gp++){const r=Math.floor(gp/cols),c=gp%cols;if(gp===12/2&&false){}
      const yy=y+r*(gh+pad)+(r>=Math.ceil(rows/2)?26:0),xx=pad+c*(gw+pad);
      g+=rect(xx,yy,gw,gh,'var(--soft)',{rx:5,stroke:'var(--line)'});
      g+=T(xx+5,yy+11,'GPC '+(gp+1)+(gp===11?' (off)':''),{fs:9.5,fill:'var(--mute)'});
      for(let s=0;s<16;s++){const k=gp*16+s,sx=xx+5+(s%4)*cs,sy=yy+15+Math.floor(s/4)*cs,isOn=!off.has(k);if(isOn)on++;
        g+=rect(sx+1,sy+1,cs-2,cs-2,isOn?'var(--acc)':'var(--dim)',{rx:2,op:isOn?.85:.35})}}
    const midY=y+Math.ceil(rows/2)*(gh+pad)-pad/2+2;g+=rect(pad,midY,w-2*pad,22,'var(--c3)',{rx:4,op:.5});
    g+=T(w/2,midY+15,'L2 cache, '+B.l2_mib+' MiB, shared by every SM',{a:'middle',fs:11,w:600});
    let yb=y+rows*(gh+pad)+26;
    for(let i=0;i<8;i++){g+=rect(pad+i*(w-2*pad)/8+2,yb,(w-2*pad)/8-4,mcH,'var(--c4)',{rx:2,op:.55})}
    g+=T(w/2,yb+mcH-2.5,'the other 8 memory controllers',{a:'middle',fs:9.5,fill:'var(--ink)'});
    yb+=mcH+8;g+=T(4,yb+10,on+' of '+B.sms_full+' SMs on (blue); the 22 off are illustrative positions',{fs:10.5,fill:'var(--mute)'});
    // one SM opened
    let ys=yb+22;g+=T(4,ys+10,'One SM, opened',{fs:12,w:600});ys+=16;
    const qw=(w-2*pad-3*pad)/4,qlw=(qw-10)/8,qh=38+4*(qlw*.7+1)+60;
    for(let q=0;q<4;q++){const x=pad+q*(qw+pad);g+=rect(x,ys,qw,qh,'var(--card)',{rx:6,stroke:'var(--line)'});
      g+=T(x+qw/2,ys+13,'quadrant '+(q+1),{a:'middle',fs:10,fill:'var(--mute)'});
      g+=rect(x+5,ys+18,qw-10,15,'var(--c5)',{rx:3,op:.7})+T(x+qw/2,ys+29,'scheduler',{a:'middle',fs:nar?8.5:10});
      const lw=(qw-10)/8;for(let i=0;i<32;i++){g+=rect(x+5+(i%8)*lw+.6,ys+38+Math.floor(i/8)*(lw*.7+1),lw-1.2,lw*.7,'var(--acc)',{op:.8})}
      const ly=ys+38+4*(lw*.7+1);g+=T(x+qw/2,ly+11,'32 lanes',{a:'middle',fs:nar?8.5:10});
      g+=rect(x+5,ly+16,qw-10,18,'var(--c2)',{rx:3,op:.8})+T(x+qw/2,ly+29,'tensor core',{a:'middle',fs:nar?8.5:10,fill:'var(--bg)',w:600});
      g+=rect(x+5,ly+38,qw-10,16,'var(--c3)',{rx:3,op:.55})+T(x+qw/2,ly+50,nar?'64 KiB regs':'64 KiB registers',{a:'middle',fs:nar?8.5:10})}
    ys+=qh+5;g+=rect(pad,ys,w-2*pad,20,'var(--c6)',{rx:4,op:.45})+T(w/2,ys+14,B.l1_kib_per_sm+' KiB L1 cache + shared memory (shared by the 4 quadrants)',{a:'middle',fs:nar?9.5:11});
    el.innerHTML=svg(w,ys+26,g,'GB202 plan with 170 of 192 SMs on, and one SM with four quadrants')});

  // section 2: tiles -> block -> warps -> lanes
  reg(()=>{const el=$('l2-f2');if(!el)return;const w=W(el),nar=w<480;const K=L.cublas&&L.cublas.bf16_8192||{};
    let g='';const gs=nar?120:150,n=16,c=gs/n; // 128 x 64 tiles drawn as 16 x 16 cells of 4 x 8 tiles... coarse
    g+=T(4,12,'8192 x 8192 output, 8,192 tiles',{fs:11,w:600});
    for(let i=0;i<n;i++)for(let j=0;j<n;j++)g+=rect(4+j*c,18+i*c,c-1,c-1,(i===5&&j===9)?'var(--c2)':'var(--acc)',{op:(i===5&&j===9)?1:.25});
    const hx=4+9*c,hy=18+5*c;
    const bx=gs+(nar?24:40),bw=w-bx-6,by=18;
    g+=line(hx+c,hy,bx,by,'var(--c2)',{dash:'3 3'})+line(hx+c,hy+c,bx,by+90,'var(--c2)',{dash:'3 3'});
    g+=rect(bx,by,bw,90,'var(--card)',{rx:6,stroke:'var(--c2)'});
    g+=T(bx+6,by+13,'one tile = one block, 128 threads',{fs:nar?9.5:11,w:600});
    g+=T(bx+6,by+26,'runs on one SM until done',{fs:nar?9:10,fill:'var(--mute)'});
    const ww=(bw-12-9)/4;for(let k=0;k<4;k++){const x=bx+6+k*(ww+3);g+=rect(x,by+34,ww,48,'var(--soft)',{rx:4,stroke:'var(--line)'})+T(x+ww/2,by+46,'warp '+k,{a:'middle',fs:nar?8.5:10,w:600});
      const lw=(ww-6)/8;for(let t=0;t<32;t++)g+=rect(x+3+(t%8)*lw+.4,by+52+Math.floor(t/8)*6,lw-.8,4.5,'var(--acc)',{op:.75})}
    let y=18+gs+18;
    const rows=nar?[['block','one SM (1 fits: 72 KiB shared)'],['warp','one quadrant\'s scheduler'],['32 threads','32 lanes, or the tensor core']]:[['block','one SM (an SM holds 1 such block: 72 KiB of shared memory each)'],['warp','one quadrant: its scheduler issues the warp\'s instructions'],['32 threads','32 lanes for an FFMA, or the quadrant\'s tensor core for an MMA']];
    rows.forEach((r,i)=>{g+=T(4,y+i*17,r[0],{fs:11,w:600})+T(nar?72:90,y+i*17,'on '+r[1],{fs:nar?9.5:11})});
    y+=3*17;g+=T(4,y+4,(nar?'cuBLAS: ':'cuBLAS kernel: grid ')+(K.blocks?f0(K.blocks):'8,192')+' blocks x '+(K.threads||128)+' threads, '+(K.regs||154)+(nar?' regs':' registers per thread'),{fs:10,fill:'var(--mute)'});
    el.innerHTML=svg(w,y+12,g,'The 8192 output cut into tiles; one tile is a block of four warps')});

  // section 3: the scheduler stepper (port of hide_sim in src/lesson_numbers.py; must reproduce L2.hide)
  (function(){const card=$('l2-hide-card');if(!card)return;
    const MODES=L.hide.map(h=>({W:h.W,n:h.nload,C:h.C})),LAT=L.hide[0].lat,TT=L.hide[0].T,S=L.hide[0].steady_from;
    const FR=[100,1100,3000,TT];
    function sim(m){const prog=[];for(let i=0;i<m.n;i++)prog.push('L');for(let i=0;i<m.C;i++)prog.push('C');
      const pc=new Array(m.W).fill(0),ra=new Array(m.W).fill(0),st=[];let cur=0,iss=0,steady=0;const cum=new Int32Array(TT+1);
      for(let w=0;w<m.W;w++)st.push(new Uint8Array(TT));
      for(let t=0;t<TT;t++){for(let w=0;w<m.W;w++)st[w][t]=ra[w]>t?1:0;
        let pick=-1;if(ra[cur]<=t)pick=cur;else{for(let w=0;w<m.W;w++)if(ra[w]<=t){pick=w;break}}
        if(pick>=0){cur=pick;const op=prog[pc[pick]];iss++;if(t>=S)steady++;
          if(op==='L'){st[pick][t]=3;ra[pick]=(pc[pick]===m.n-1)?t+LAT:t+1}else{st[pick][t]=2;ra[pick]=t+1}
          pc[pick]=(pc[pick]+1)%prog.length}
        cum[t+1]=iss}
      const runs=st.map(a=>{const r=[];let s0=0;for(let t=1;t<=TT;t++){if(t===TT||a[t]!==a[s0]){r.push([s0,t,a[s0]]);s0=t}}return r});
      return {W:m.W,st,runs,cum,steady:steady/(TT-S)}}
    const R=MODES.map(sim);
    R.forEach((r,i)=>{const h=L.hide[i];if(Math.abs(r.steady-h.util_steady)>1e-3||r.cum[TT]!==h.issued||FR.some(f=>r.cum[f]!==h.issued_by[String(f)]))window.__jsErr&&window.__jsErr('scheduler sim mismatch, mode '+i)});
    window.L2_HIDE={R:R.map(r=>({steady:r.steady,at:FR.map(f=>r.cum[f])})),FR};
    let mode=0;const COL=['var(--acc)','color-mix(in srgb,var(--mute) 22%,transparent)','var(--acc)','var(--c2)'];
    const CAP=[['Two warps: each load leaves the quadrant idle for 955 clocks.','Each warp has 9 instructions per 963-clock round.','The same short burst, then the same long gap.','1.8% of clocks issued from clock 3,000 on.'],
      ['All 12 warp slots full, one load each.','12 warps x 9 instructions = 108 busy clocks per round.','Bursts and gaps: the slots are full, the scheduler is not.','10.8% of clocks issued: more warps alone did not hide the wait.'],
      ['Each warp issues 16 independent loads, then waits for the last.','The data returns while other warps compute: the gaps close.','The scheduler has issued every clock since about clock 970.','100%: the same 12 warps, now with 16 loads in flight each.']];
    function draw(i){const r=R[mode],box=$('l2-hide-svg'),tc=FR[i],w=W(box),lw=w<480?46:58,pw=w-lw-6;
      const rh=r.W>4?Math.max(9,Math.min(13,170/r.W)):20,y0=36,X=t=>lw+t/TT*pw;
      let g=T(2,11,'clock',{fs:10.5,fill:'var(--mute)'});
      for(let t=0;t<=TT;t+=1000)g+=line(X(t),15,X(t),y0+r.W*rh+2,'var(--line)')+T(X(t),11,f0(t),{a:t===TT?'end':(t===0?'start':'middle'),fs:10.5,fill:'var(--mute)'});
      // issue row
      g+=T(2,28,'issued',{fs:10.5,w:600});
      let s0=-1;for(let t=0;t<=tc;t++){const b=t<tc&&(r.cum[t+1]>r.cum[t]);if(b&&s0<0)s0=t;if(!b&&s0>=0){g+=rect(X(s0),19,Math.max(.8,X(t)-X(s0)),11,'var(--ink)',{op:.75});s0=-1}}
      for(let wi=0;wi<r.W;wi++){const y=y0+wi*rh;g+=T(2,y+rh-2.5,'warp '+(wi+1),{fs:Math.min(10.5,rh-1),fill:'var(--mute)'});
        r.runs[wi].forEach(s=>{if(s[0]>=tc)return;const e=Math.min(s[1],tc);g+=rect(X(s[0]),y+1,Math.max(.7,X(e)-X(s[0])),rh-2,COL[s[2]],{op:s[2]===0?.08:1})})}
      const yb=y0+r.W*rh+4;g+=line(X(tc),15,X(tc),yb,'var(--bad)',{w:1.5});
      box.innerHTML=svg(w,yb+4,g,'One quadrant: which warp issues at each clock');
      const used=r.cum[tc];$('l2-hide-cap').innerHTML='<b>Clock '+f0(tc)+':</b> '+f0(used)+' instructions issued. '+CAP[mode][i]}
    const an=RD.anim({card:'l2-hide-card',ctl:'l2-hide-ctl',n:4,draw,ms:4200,label:'Step',list:'sx-l2hide-0'});
    RD.seg($('l2-hide-modes'),m=>{mode=+m;[0,1,2].forEach(k=>{$('sx-l2hide-'+k).hidden=k!==mode});an.reset(4,'sx-l2hide-'+mode)});
    RD.onResize(()=>an.redraw())})();

  // section 3: measured bandwidth against warps (world sizePlot, log2 x)
  reg(()=>{const el=$('l2-f3b');if(!el)return;const S=L.inflight.series;const nar=W(el)<480;
    D.draw(el,'sizePlot',{width:W(el),series:[{name:nar?'4 loads/thread':'4 loads per thread (2 KiB per warp)',points:S['1'].points,c:'var(--acc)'},{name:nar?'16 loads/thread':'16 loads per thread (8 KiB per warp)',points:S['4'].points,c:'var(--c2)'}],
      bands:[{y:L.little.bw_gbps,label:'memory read, '+f0(L.little.bw_gbps)+' GB/s'}],xFmt:v=>f0(v),xLabel:'warps reading at once (log scale)',yLabel:'GB/s',legendBottom:false,label:'Read bandwidth against warps'})});

  // section 4: FFMA against mma.sync, and measured fraction of peak
  reg(()=>{const el=$('l2-f4');if(!el)return;const w=W(el),nar=w<480,M=L.matmul_8192;let g='';
    const half=(w-18)/2;
    g+=T(4,12,'FFMA: 32 multiply-adds',{fs:nar?10.5:12,w:600})+T(half+14,12,'mma m16n8k16: 2,048',{fs:nar?10.5:12,w:600});
    // FFMA: 32 lanes in a column of 4x8, each a*b+c
    const lc=Math.min(18,(half-10)/8);for(let i=0;i<32;i++){const x=6+(i%8)*lc,y=22+Math.floor(i/8)*lc;g+=rect(x,y,lc-2,lc-2,'var(--acc)',{rx:2,op:.8})}
    g+=T(6,22+4*lc+12,'one lane: a x b + c',{fs:10,fill:'var(--mute)'});
    // MMA: A 16x16, B 16x8, C 16x8
    const u=Math.min(nar?4.2:5.6,(half-20)/(16+8+3)),ax=half+14,ay=34;
    g+=rect(ax,ay+17*u,16*u,16*u,'var(--c2)',{op:.45})+T(ax+8*u,ay+33*u+12,'A 16x16',{a:'middle',fs:9.5});
    g+=rect(ax+17*u,ay,8*u,16*u,'var(--c4)',{op:.45})+T(ax+21*u,ay-2,'B 16x8',{a:'middle',fs:9.5});
    g+=rect(ax+17*u,ay+17*u,8*u,16*u*0+16*u,'var(--c2)',{op:.9});
    for(let i=0;i<=16;i+=4)g+=line(ax+17*u,ay+17*u+i*u,ax+25*u,ay+17*u+i*u,'var(--bg)');for(let j=0;j<=8;j+=4)g+=line(ax+17*u+j*u,ay+17*u,ax+17*u+j*u,ay+33*u,'var(--bg)');
    g+=T(ax+21*u,ay+33*u+(nar?24:12),'C 16x8 += A x B',{a:'middle',fs:9.5});
    let y=Math.max(22+4*lc+18,ay+33*u+20)+14;
    g+=T(4,y,'8192 matmul, measured against the peak at the clock it held',{fs:nar?10.5:11.5,w:600});y+=8;
    const rows=[['fp32 on the lanes',M.fp32],['tf32 on tensor cores',M.tf32],['bf16 on tensor cores',M.bf16],['lanes, FFMA only (no loads)',{tflops:L.lanes_fma.tflops,peak_at_clock:L.lanes_fma.peak_at_clock,mhz:L.lanes_fma.mhz,frac:L.lanes_fma.frac}]];
    const lab=nar?118:170,bw=w-lab-(nar?118:150),mx=240;
    rows.forEach((r,i)=>{const d=r[1],yy=y+6+i*30;g+=T(4,yy+11,r[0],{fs:nar?9.5:10.5});
      g+=rect(lab,yy,bw*d.peak_at_clock/mx,14,'var(--soft)',{stroke:'var(--line)'})+rect(lab,yy,bw*d.tflops/mx,14,i===3?'var(--c3)':(i===0?'var(--c4)':'var(--c2)'),{op:.9});
      g+=T(lab+bw*d.peak_at_clock/mx+4,yy+11,f1(d.tflops)+' of '+f1(d.peak_at_clock)+' ('+Math.round(d.frac*100)+'%)',{fs:9.5});
      g+=T(lab,yy+25,'at '+f0(d.mhz)+' MHz',{fs:9,fill:'var(--mute)'})});
    y+=6+rows.length*30;el.innerHTML=svg(w,y+4,g,'An FFMA against an MMA, and each path\'s measured fraction of peak')});

  // section 5: the peak widget (a widget the reader drives; no autoplay)
  (function(){const card=$('l2-peak-card');if(!card)return;const P=L.flops_per_clock_per_sm,M=L.matmul_8192,DS={fp32:104.8,tf32:104.8,bf16:209.5,fp16acc16:419};
    const NM={fp32:'lanes, fp32',tf32:'tensor cores, tf32',bf16:'tensor cores, bf16 (fp32 sums)',fp16acc16:'tensor cores, fp16 (fp16 sums)'};
    let fmt='fp32';const sl=$('l2-peak-clk');
    function draw(){const mhz=+sl.value,per=Math.round(P[fmt]),pk=L.bench.sms*per*mhz*1e6/1e12,m=M[fmt];
      $('l2-peak-clkv').textContent=f0(mhz)+' MHz';
      $('l2-peak-eq').innerHTML=NM[fmt]+': '+L.bench.sms+' SMs &times; '+f0(per)+' FLOPs per clock &times; '+f0(mhz)+' MHz = <b>'+f1(pk)+' TFLOP/s</b>';
      const el=$('l2-f5'),w=W(el),lab=w<480?96:130,bw=w-lab-70,mx=Math.max(450,pk)*1.02;let g='';
      const bars=[['peak at '+f0(mhz)+' MHz',pk,'color-mix(in srgb,var(--acc) 40%,transparent)','var(--acc)'],['datasheet (2,407)',DS[fmt],'color-mix(in srgb,var(--mute) 25%,transparent)','var(--mute)'],['measured 8192',m.tflops,'var(--c2)',null]];
      bars.forEach((b,i)=>{const y=6+i*30;g+=T(4,y+13,b[0],{fs:10.5});g+=rect(lab,y,bw*b[1]/mx,18,b[2],{stroke:b[3]||undefined,op:i===2?.9:1});g+=T(lab+bw*b[1]/mx+4,y+13,f1(b[1]),{fs:10.5,w:600})});
      const y=6+3*30;g+=T(4,y+10,'measured at '+f0(m.mhz)+' MHz, '+f0(m.w)+' W: '+Math.round(m.frac*100)+'% of its peak at that clock ('+f1(m.peak_at_clock)+')',{fs:10,fill:'var(--mute)'});
      el.innerHTML=svg(w,y+18,g,'Peak at the chosen clock, datasheet and measured')}
    RD.seg($('l2-peak-fmt'),v=>{fmt=v;draw()});
    sl.addEventListener('input',draw);RD.onRender(draw);RD.onResize(draw);draw()})();

  // section 6: the wave staircase (this page's Triton kernel and cuBLAS on the same shapes)
  reg(()=>{const el=$('l2-f6');if(!el)return;const w=W(el),nar=w<480,m={l:nar?40:50,r:10,t:12,b:40},H=nar?250:290,pw=w-m.l-m.r,ph=H-m.t-m.b;
    const P=L.waves.points,C=L.waves.cublas||[],xm=Math.max(...P.map(p=>p[0])),ym=Math.max(...P.map(p=>p[1]),...C.map(p=>p[1]))*1.08;
    const X=v=>m.l+pw*v/xm,Y=v=>m.t+ph*(1-v/ym);let g='';
    for(let v=0;v<=ym;v+=200)g+=line(m.l,Y(v),m.l+pw,Y(v),'var(--line)')+T(m.l-4,Y(v)+4,f0(v),{a:'end',fs:10,fill:'var(--mute)'});
    for(let k=1;k*L.bench.sms<=xm;k++)g+=line(X(k*L.bench.sms),m.t,X(k*L.bench.sms),m.t+ph,'var(--mute)',{dash:'4 3'});
    for(let v=0;v<=xm;v+=512)g+=T(X(v),m.t+ph+14,f0(v),{a:v>=xm?'end':'middle',fs:10,fill:'var(--mute)'});
    g+=T(m.l+pw/2,H-8,'tiles of 128 x 128 (each dashed line: one more wave of 170)',{a:'middle',fs:10.5,fill:'var(--mute)'});
    g+='<text x="11" y="'+(m.t+ph/2)+'" font-size="10.5" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 11 '+(m.t+ph/2)+')">kernel time, &#181;s</text>';
    if(C.length)g+='<polyline fill="none" stroke="var(--c4)" stroke-width="1.5" stroke-dasharray="3 2" points="'+C.map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'"/>';
    P.forEach(p=>{g+='<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="2.6" fill="var(--acc)"/>'});
    const lx=m.l+pw-(nar?170:215),ly=m.t+ph-34;g+=rect(lx-4,ly-8,(nar?172:217),34,'var(--card)',{op:.85})+rect(lx,ly+1,10,3,'var(--acc)')+T(lx+14,ly+6,'this page\'s kernel, one tile per SM',{fs:10,fill:'var(--mute)'});
    if(C.length)g+=rect(lx,ly+15,10,3,'var(--c4)')+T(lx+14,ly+20,'cuBLAS, same shapes (its own tiles)',{fs:10,fill:'var(--mute)'});
    el.innerHTML=svg(w,H,g,'Kernel time against tiles: a step per wave')});

  // section 6: cuBLAS TFLOP/s against n (world sizePlot)
  reg(()=>{const el=$('l2-f6b');if(!el)return;const pts=o=>Object.keys(o).map(k=>[+k,o[k].tflops]).sort((a,b)=>a[0]-b[0]);
    D.draw(el,'sizePlot',{width:W(el),series:[{name:'bf16 (tensor cores)',points:pts(L.sizes_bf16),c:'var(--c2)'},{name:'fp32 (lanes)',points:pts(L.sizes_fp32),c:'var(--c4)'}],
      bands:[{y:209.5,label:'bf16 datasheet 209.5'},{y:104.8,label:'fp32 datasheet 104.8'}],xFmt:v=>f0(v),xLabel:'n (n x n matrices, log scale)',yLabel:'TFLOP/s',legendBottom:false,label:'cuBLAS TFLOP/s against size'})});

  // summary: the zoom ladder with this lesson's rungs lit
  reg(()=>{const el=$('l2-ladder');if(el)D.draw(el,'zoomLadder',{hl:['sm','gpu'],width:W(el)})});
})();
