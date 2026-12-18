// ---- Lesson 1 (Reading tab): every figure, drawn from window.WP (src/lesson_numbers.py) and the course world's world_draw.js (window.HWWD) ----
(function(){
  const P=window.WP,$=id=>document.getElementById(id),D=window.HWWD;
  if(!P){window.__jsErr&&window.__jsErr('lesson data missing');return}
  const N=P.n,svg=RD.svg;
  const r1=v=>(+v).toFixed(1);
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+s+'</text>'};
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'"'+(o.rx?' rx="'+o.rx+'"':'')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"'+(o.sw?' stroke-width="'+o.sw+'"':''):'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'"'+(o.w?' stroke-width="'+o.w+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
  const f0=v=>Math.round(v).toLocaleString('en-US');
  const fx=v=>v>=100?f0(v):v>=10?(+v).toFixed(1).replace(/\.0$/,''):(+v).toFixed(2).replace(/0$/,'');
  const W=el=>Math.min(640,RD.width(el));
  const CPU='var(--c2)',GPU='var(--c1)',GREY='var(--mute)';
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));

  // log-scale horizontal bars: rows [{label, v, c, txt}]; lo, hi the axis; ref: a vertical line
  function logBars(el,rows,o){o=o||{};const w=W(el),nar=w<480,lw=o.lw||(nar?Math.min(150,w*0.42):Math.min(230,w*0.38)),rh=o.rh||(nar?34:30),top=6,H=top+rows.length*rh+30;
    const x0=lw+6,pw=w-x0-(nar?44:56),lo=o.lo,hi=o.hi,sx=v=>x0+pw*(Math.log10(v)-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo));
    let b='';for(let e=Math.ceil(Math.log10(lo));e<=Math.floor(Math.log10(hi));e++){const v=Math.pow(10,e),x=sx(v);b+=line(x,top,x,top+rows.length*rh,'var(--line)')+T(x,top+rows.length*rh+14,o.tick?o.tick(v):f0(v),{fs:10.5,a:'middle',fill:GREY})}
    if(o.ref!=null)rows.forEach((r,i)=>{if(!r.head)b+=line(sx(o.ref),top+i*rh,sx(o.ref),top+(i+1)*rh,'var(--ink)',{dash:'4 3'})});
    rows.forEach((r,i)=>{const y=top+i*rh;if(r.head){b+=T(4,y+rh*0.62,r.label,{fs:nar?11:12,w:600,fill:r.c||'var(--ink)'});return}
      const lab=nar&&r.short?r.short:r.label;b+=T(lw,y+rh*0.62,lab,{fs:nar?10.5:11.5,a:'end',fill:'var(--ink)'});
      const xa=o.ref!=null&&r.v<o.ref?sx(r.v):sx(o.ref!=null?o.ref:lo),xb=o.ref!=null&&r.v<o.ref?sx(o.ref):sx(r.v);
      b+=rect(xa,y+rh*0.2,xb-xa,rh*0.6,r.c,{rx:3,op:r.op!=null?r.op:1,stroke:r.dash?r.c:null,dash:r.dash?'3 2':null});
      b+=T(Math.max(xa,xb)+4,y+rh*0.62,(nar&&r.stxt!=null)?r.stxt:r.txt!=null?r.txt:fx(r.v),{fs:nar?10.5:11.5,w:600,fill:r.c})});
    if(o.xl)b+=T(x0+pw/2,H-2,o.xl,{fs:10.5,a:'middle',fill:GREY});
    el.innerHTML=svg(w,H,b,o.label||'')}

  // opening: the puzzle, GPU against CPU on one chain and on the fp32 matmul (CPU = 1)
  reg(()=>{const el=$('wp-f0');if(!el)return;
    logBars(el,[
      {head:1,label:'One chain of dependent multiply-adds'},
      {label:'CPU, 1 core',short:'CPU, 1 core',v:1,c:CPU,txt:'1 ('+N.cpu_chain_g+' billion/s)',stxt:'1 ('+N.cpu_chain_g+' G/s)'},
      {label:'GPU, 1 thread',short:'GPU, 1 thread',v:N.gpu_thread_g/N.cpu_chain_g,c:GPU,txt:'0.5 ('+N.gpu_thread_g+' billion/s)',stxt:'0.5 ('+N.gpu_thread_g+' G/s)'},
      {head:1,label:'Matrix multiplication, fp32'},
      {label:'CPU, 8 cores',short:'CPU, 8 cores',v:1,c:CPU,txt:'1 ('+f0(N.mm_cpu)+' GFLOP/s)',stxt:'1'},
      {label:'GPU',short:'GPU',v:N.mm_ratio_fp32,c:GPU,txt:N.mm_ratio_fp32.toFixed(0)+' times ('+N.mm_gpu_fp32.toFixed(1)+' TFLOP/s)',stxt:N.mm_ratio_fp32.toFixed(0)+' times'}],
      {lo:0.3,hi:300,ref:1,tick:v=>v<1?String(v):f0(v),xl:'speed against the CPU (CPU = 1, log scale)',label:'GPU against CPU: one chain and the fp32 matmul',lw:W(el)<480?100:140})});

  // section 1: 6 + 3 in a 4-bit ripple-carry adder (stepper)
  (function(){const card=$('wp-addcard');if(!card)return;
    const A=[0,1,1,0],B=[0,0,1,1];// bits, index 0 = leftmost (worth 8)
    // column k from the right (0 = worth 1): carry in, sum, carry out
    const cols=[];let c=0;for(let k=0;k<4;k++){const a=A[3-k],b=B[3-k],s=a^b^c,co=(a&b)|(c&(a^b));cols.push({a,b,ci:c,s,co});c=co}
    const CAP=['<b>Setup.</b> 6 = 0110 and 3 = 0011, one bit per wire (high = 1). Four full adders, one per column; the rightmost has carry in 0.',
      '<b>Column 1.</b> 0 + 1 + carry 0 = 1: sum bit 1, carry 0.',
      '<b>Column 2.</b> 1 + 1 + carry 0 = 2 (binary 10): sum bit 0, carry 1. It had to wait for column 1\'s carry.',
      '<b>Column 3.</b> 1 + 0 + carry 1 = 2: sum bit 0, carry 1.',
      '<b>Column 4.</b> 0 + 0 + carry 1 = 1: sum bit 1, carry 0.',
      '<b>Result.</b> 1001 = 8 + 1 = 9. The answer was right only after the carry crossed all four columns.'];
    function draw(i){const el=$('wp-f1');const w=W(el),nar=w<480,cw=Math.min(118,(w-(nar?54:70))/4),x0=w-12-4*cw,H=nar?236:226;let b='';
      const yA=26,yB=50,yFA=78,fah=54,yS=172;
      b+=T(x0-8,yA+4,'6',{fs:12,a:'end',fill:GREY})+T(x0-8,yB+4,'3',{fs:12,a:'end',fill:GREY})+T(x0-8,yS+4,'sum',{fs:12,a:'end',fill:GREY});
      for(let j=0;j<4;j++){const k=3-j,x=x0+j*cw,cx=x+cw/2,col=cols[k],done=i>=k+1,cur=i===k+1;
        b+=T(cx,12,'worth '+(1<<k),{fs:10.5,a:'middle',fill:GREY});
        b+=T(cx,yA+5,String(A[j]),{fs:15,a:'middle',w:600,fill:A[j]?'var(--acc)':GREY})+T(cx,yB+5,String(B[j]),{fs:15,a:'middle',w:600,fill:B[j]?'var(--acc)':GREY});
        b+=rect(x+15,yFA,cw-30,fah,cur?'var(--hl)':'var(--soft)',{rx:6,stroke:cur?'var(--c2)':'var(--line)',sw:cur?2:1});
        b+=T(cx,yFA+20,nar?'adder':'full adder',{fs:nar?10:11,a:'middle',fill:'var(--ink)'})+T(cx,yFA+38,'5 gates',{fs:10,a:'middle',fill:GREY});
        b+=line(cx,yFA+fah,cx,yS-14,done?'var(--ink)':'var(--line)');
        b+=T(cx,yS+5,done?String(col.s):'?',{fs:17,a:'middle',w:700,fill:done?(col.s?'var(--acc)':'var(--ink)'):GREY});
      }
      // carry arrows between columns (right to left), labelled with the carry value once known
      for(let k=0;k<4;k++){const j=3-k,x=x0+j*cw;const yc=yFA+fah/2;const known=i>=k+1;const xs=x+15;
        if(j>0){b+=line(xs,yc,x-15,yc,known?'var(--c2)':'var(--line)',{w:known?2.2:1.2});b+=T(x,yc-7,known?String(cols[k].co):'',{fs:12,a:'middle',w:700,fill:'var(--c2)'})}
        else{b+=line(xs,yc,xs-10,yc,known?'var(--c2)':'var(--line)',{w:known?2.2:1.2});b+=T(xs-12,yc+4,known?String(cols[k].co):'',{fs:10.5,a:'end',fill:'var(--c2)'})}}
      {const x=x0+4*cw;b+=line(x+2,yFA+fah/2,x-15,yFA+fah/2,'var(--c2)',{w:2.2})+T(x-6,yFA+fah/2-7,'0',{fs:12,a:'middle',w:700,fill:'var(--c2)'})}
      if(i===5)b+=T(x0+2*cw,H-8,'0110 + 0011 = 1001: 6 + 3 = 9',{fs:12.5,a:'middle',w:700,fill:'var(--good)'});
      else b+=T(x0+2*cw,H-8,i===0?'orange numbers: the carry between columns':'columns finished: '+i+' of 4',{fs:11.5,a:'middle',fill:GREY});
      el.innerHTML=svg(w,H,b,'A 4-bit ripple-carry adder adding 6 and 3');$('wp-f1cap').innerHTML=CAP[i]}
    const an=RD.anim({card:'wp-addcard',ctl:'wp-f1c',n:6,draw,ms:3800,label:'Step',list:'wp-f1s'});RD.onResize(()=>an.redraw())})();

  // section 2: one clock tick and the carry's path inside it (illustrative timing)
  reg(()=>{const el=$('wp-f2');if(!el)return;const w=W(el),nar=w<480,lw=nar?70:92,x0=lw,pw=w-x0-10,H=232;let b='';
    const sx=t=>x0+pw*t/10;// one tick = 0..8 units, next edge at 8
    // clock wave
    const yc=22,hc=16;let d='M'+r1(sx(0))+' '+(yc+hc);const edges=[0,8];
    d+=' L'+r1(sx(0))+' '+yc+' L'+r1(sx(4))+' '+yc+' L'+r1(sx(4))+' '+(yc+hc)+' L'+r1(sx(8))+' '+(yc+hc)+' L'+r1(sx(8))+' '+yc+' L'+r1(sx(10))+' '+yc;
    b+=T(lw-6,yc+12,'clock',{fs:11,a:'end',fill:GREY})+'<path d="'+d+'" fill="none" stroke="var(--ink)" stroke-width="1.6"/>';
    edges.forEach((t,i)=>{b+=line(sx(t),yc-4,sx(t),H-34,'var(--acc)',{dash:'4 3'})+T(sx(t)+(i?-3:3),H-22,i?'next edge: registers save':'edge: inputs saved',{fs:10.5,a:i?'end':'start',fill:'var(--acc)'})});
    const rows=['column 1','column 2','column 3','column 4'];
    rows.forEach((r,k)=>{const y=58+k*32;b+=T(lw-6,y+14,r,{fs:11,a:'end',fill:GREY});
      // wrong (hatched) from 0 to 1.5*(k+1), carry compute bar for k, right after
      const tEnd=1.5*(k+1);b+=rect(sx(0),y+4,sx(tEnd)-sx(0),16,'url(#wpHatch)',{rx:2});
      b+=rect(sx(1.5*k),y+4,sx(tEnd)-sx(1.5*k),16,'var(--c2)',{rx:2,op:.85});
      b+=rect(sx(tEnd),y+4,sx(8)-sx(tEnd),16,'var(--good)',{rx:2,op:.25});
      if(k<3)b+=line(sx(tEnd),y+20,sx(tEnd),y+36,'var(--c2)',{w:1.6})});
    b+=T(sx(6)+2,58+3*32+34,'all sum bits right',{fs:10.5,fill:'var(--good)'});
    b+=T(sx(1.5*4)/2+sx(0)/2,H-6,'critical path: the carry through 4 columns',{fs:10.5,a:'middle',fill:'var(--c2)'});
    const defs='<defs><pattern id="wpHatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--soft)"/><line x1="0" y1="0" x2="0" y2="6" stroke="var(--mute)" stroke-width="1.2" opacity=".6"/></pattern></defs>';
    el.innerHTML=svg(w,H,defs+b,'One clock tick: the carry ripples through four columns before the next edge')});

  // section 3: a 4 x 4 matmul, one output as a chain of four multiply-adds
  reg(()=>{const el=$('wp-f3');if(!el)return;const w=W(el),nar=w<480;
    const A=[[1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16]],B=[[5,1,0,2],[6,0,1,3],[7,2,1,0],[8,1,3,1]];
    const cs=nar?17:w>=600?25:21,gap=nar?14:22;let b='';
    const mat=(x,y,M,name,hlRow,hlCol)=>{let s=T(x+2*cs,y-6,name,{fs:12,a:'middle',w:700});for(let r=0;r<4;r++)for(let c=0;c<4;c++){const on=(hlRow!=null&&r===hlRow)||(hlCol!=null&&c===hlCol);
      s+=rect(x+c*cs,y+r*cs,cs-1,cs-1,on?'var(--hl)':'var(--soft)',{stroke:on?'var(--c2)':'var(--line)'});s+=T(x+c*cs+cs/2,y+r*cs+cs*0.68,M==null?(r===0&&c===0?'70':''):String(M[r][c]),{fs:nar?9.5:11,a:'middle',w:on?700:400})}return s};
    const y=30;let x=4;b+=mat(x,y,A,'A',0,null);x+=4*cs+gap;b+=T(x-gap/2,y+2*cs+4,'&#215;',{fs:14,a:'middle'});b+=mat(x,y,B,'B',null,0);x+=4*cs+gap;b+=T(x-gap/2,y+2*cs+4,'=',{fs:14,a:'middle'});b+=mat(x,y,null,'C',null,null);
    b+=rect(x,y,cs-1,cs-1,'none',{stroke:'var(--good)',sw:2.5});
    const steps=[['0 + 1 &#215; 5','5'],['5 + 2 &#215; 6','17'],['17 + 3 &#215; 7','38'],['38 + 4 &#215; 8','70']];
    let sxp,sy;if(nar||w<560){sxp=10;sy=y+4*cs+30}else{sxp=x+4*cs+gap;sy=y}
    const H0=(nar||w<560)?sy+steps.length*26+40:Math.max(y+4*cs+40,sy+steps.length*26+40);
    b+=T(sxp,sy+4,'C[1,1], one multiply-add at a time:',{fs:11,fill:GREY});
    steps.forEach((s,i)=>{const yy=sy+22+i*26;b+=rect(sxp,yy-14,nar?150:170,20,'var(--soft)',{rx:4,stroke:'var(--line)'})+T(sxp+8,yy,'FMA '+(i+1)+': '+s[0]+' = ',{fs:11.5})+T(sxp+(nar?146:166),yy,s[1],{fs:12,a:'end',w:700,fill:i===3?'var(--good)':'var(--c2)'});
      if(i<3)b+=line(sxp+(nar?140:160),yy+6,sxp+(nar?140:160),yy+12,'var(--c2)',{w:1.5})});
    b+=T(4,H0-6,'16 outputs &#215; 4 multiply-adds = 64 FMAs = 128 FLOPs',{fs:11.5,w:600});
    el.innerHTML=svg(w,H0,b,'A 4 by 4 matmul: one output is a chain of four multiply-adds')});

  // section 4: a 4-stage pipeline with one chain and with four (stepper with two modes)
  (function(){const card=$('wp-pipecard');if(!card)return;let mode=1;
    const TV=[0,1,4,8,8];// ticks shown at each step
    const CAP={1:['<b>Setup.</b> An FMA unit drawn in 4 stages, one tick each (an illustration; real stage counts are not published). One chain: each multiply-add needs the result of the one before.',
        '<b>Tick 1.</b> The chain\'s first multiply-add, a1, enters stage 1. Nothing else can enter: a2 needs a1\'s result.',
        '<b>Ticks 2 to 4.</b> a1 moves through stages 2, 3 and 4 while the other stages stay empty. Its result is ready at the end of tick 4: latency 4.',
        '<b>Ticks 5 to 8.</b> a2 can only now enter, and the pattern repeats: 2 results in 8 ticks.',
        '<b>One chain: 0.25 results per tick.</b> Three of the four stages are empty at every tick. Measured on one CPU FMA unit: 0.25 per tick.'],
      4:['<b>Setup.</b> The same 4-stage FMA unit, now with four independent chains, a, b, c and d.',
        '<b>Tick 1.</b> a1 enters stage 1.',
        '<b>Ticks 2 to 4.</b> b1, c1 and d1 enter one tick after another, none waiting for another; at tick 4 every stage is busy and a1 finishes.',
        '<b>Ticks 5 to 8.</b> a2 enters at tick 5, just as a1\'s result is ready; then b2, c2, d2. One result leaves every tick.',
        '<b>Four chains: 1 result per tick.</b> Latency &#215; FMA units = 4 &#215; 1 = 4 independent chains fill this FMA unit. Measured on one CPU FMA unit: 1.00 per tick with 4 chains.']};
    const opAt=(t,s)=>{// which op is in stage s (1..4) at tick t (1..)
      const e=t-s+1;if(e<1)return null;// entered at tick e
      if(mode===1){return (e-1)%4===0?'a'+((e-1)/4+1):null}
      const ch='abcd'[(e-1)%4];return ch+(Math.floor((e-1)/4)+1)};
    const COLS={a:'var(--c1)',b:'var(--c2)',c:'var(--c3)',d:'var(--c4)'};
    function draw(i){const el=$('wp-f4');const w=W(el),nar=w<480,lw=nar?52:64,cw=(w-lw-8)/8,rh=nar?26:28,top=22,H=top+4*rh+52;let b='';
      for(let t=1;t<=8;t++)b+=T(lw+(t-0.5)*cw,14,(nar?'':'tick ')+t,{fs:10.5,a:'middle',fill:GREY});
      for(let s=1;s<=4;s++){const y=top+(s-1)*rh;b+=T(lw-6,y+rh*0.65,'stage '+s,{fs:nar?10:11,a:'end',fill:GREY});
        for(let t=1;t<=8;t++){const x=lw+(t-1)*cw,shown=t<=TV[i],op=shown?opAt(t,s):null;
          b+=rect(x+1,y+1,cw-2,rh-2,op?COLS[op[0]]:'var(--soft)',{rx:3,op:op?0.85:1,stroke:'var(--line)'});
          if(op)b+=T(x+cw/2,y+rh*0.66,op,{fs:nar?10.5:12,a:'middle',w:700,fill:'#fff'})}}
      // results row
      let done=0;const yr=top+4*rh+18;b+=T(lw-6,yr,'done',{fs:nar?10:11,a:'end',fill:GREY});
      for(let t=1;t<=TV[i];t++){const op=opAt(t,4);if(op){done++;b+=T(lw+(t-0.5)*cw,yr,'&#10003;',{fs:13,a:'middle',w:700,fill:'var(--good)'})}}
      b+=T(lw,H-6,TV[i]?done+' result'+(done===1?'':'s')+' in '+TV[i]+' tick'+(TV[i]===1?'':'s')+(i===4?': '+(done/8).toFixed(2)+' per tick':''):'4 stages, 8 ticks',{fs:11.5,w:600,fill:i===4?'var(--c2)':'var(--ink)'});
      el.innerHTML=svg(w,H,b,'A 4-stage pipeline, tick by tick');$('wp-f4cap').innerHTML=CAP[mode][i]}
    const an=RD.anim({card:'wp-pipecard',ctl:'wp-f4c',n:5,draw,ms:4000,label:'Step',list:'wp-f4s1'});
    RD.seg($('wp-f4m'),m=>{mode=+m;$('wp-f4s1').hidden=mode!==1;$('wp-f4s4').hidden=mode!==4;an.reset(5,'wp-f4s'+mode)});
    RD.onResize(()=>an.redraw())})();

  // section 4: measured chains against results per tick (CPU core one lane; GPU per lane)
  reg(()=>{const el=$('wp-f4b');if(!el)return;const w=W(el),nar=w<480,m={l:40,r:10,t:14,b:38},H=nar?230:250,pw=w-m.l-m.r,ph=H-m.t-m.b;
    const sx=c=>m.l+pw*(c-0.5)/12,sy=v=>m.t+ph*(1-v/2.2);let b='';
    [0,0.5,1,1.5,2].forEach(v=>{b+=line(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,String(v),{fs:10.5,a:'end',fill:GREY})});
    [1,2,3,4,6,8,10,12].forEach(c=>{b+=T(sx(c),m.t+ph+14,String(c),{fs:10.5,a:'middle',fill:GREY})});
    b+=T(m.l+pw/2,H-6,'independent chains',{fs:11,a:'middle',fill:GREY});
    b+=line(m.l,sy(2),m.l+pw,sy(2),CPU,{dash:'5 4'})+T(m.l+pw-2,sy(2)-5,'CPU core: 2 FMA units',{fs:10.5,a:'end',fill:CPU});
    b+=line(m.l,sy(1),m.l+pw,sy(1),GPU,{dash:'5 4'})+T(m.l+pw-2,sy(1)-5,'GPU lane: 1 FMA unit',{fs:10.5,a:'end',fill:GPU});
    // the latency line: 1 result per 4 ticks per chain
    b+=line(sx(1),sy(0.25),sx(8),sy(2),'var(--mute)',{dash:'2 3'})+T(sx(1)+2,sy(1.4),nar?'+0.25 per chain':'each chain adds 1/4 (latency 4)',{fs:10.5,a:'start',fill:GREY});
    [[P.sweep_cpu,CPU],[P.sweep_gpu,GPU]].forEach(([pts,c])=>{b+='<polyline fill="none" stroke="'+c+'" stroke-width="2.2" points="'+pts.map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
      pts.forEach(p=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]))+'" r="3" fill="'+c+'"/>'})});
    b+=T(sx(6)-8,sy(1.5)-6,'CPU core, 1 lane',{fs:11,a:'end',w:600,fill:CPU})+T(sx(8),sy(0.6),'GPU, per lane',{fs:11,a:'middle',w:600,fill:GPU,cls:'halo'});
    el.innerHTML=svg(w,H,b,'Measured: results per tick against independent chains')});

  // section 5: the two ladders, multiply-adds per tick (log scale)
  reg(()=>{const el=$('wp-f5');if(!el)return;
    logBars(el,[
      {head:1,label:'CPU (Ryzen 9 9950X)',c:CPU},
      {label:'1 chain, 1 lane',v:N.cpu_chain_per_clock,c:CPU,txt:'0.25'},
      {label:'10 chains, 1 lane',v:N.cpu_scalar_10,c:CPU,txt:'2.00'},
      {label:'1 chain, 16 lanes',v:N.cpu_vec_1,c:CPU,txt:'3.99'},
      {label:'10 chains, 16 lanes',v:N.cpu_vec_10,c:CPU,txt:'31.98'},
      {label:'8 cores',v:N.cpu8_per_clock,c:CPU,txt:f0(N.cpu8_per_clock)},
      {head:1,label:'GPU 0 (RTX 5090)',c:GPU},
      {label:'1 warp, 1 chain',v:7.5,c:GPU,txt:'7.5'},
      {label:'1 warp, 8 chains',v:N.gpu_warp8,c:GPU,txt:N.gpu_warp8.toFixed(1)},
      {label:'1 SM (4 warps)',v:N.gpu_sm,c:GPU,txt:N.gpu_sm.toFixed(1)},
      {label:'170 SMs',v:N.gpu_whole_per_clock,c:GPU,txt:f0(N.gpu_whole_per_clock)}],
      {lo:0.1,hi:1e5,tick:v=>v<1?String(v):v>=1e4?(v/1e3)+'k':f0(v),xl:'multiply-adds finished per tick (log scale)',label:'Multiply-adds per tick, CPU ladder and GPU ladder',lw:W(el)<480?112:150})});

  // section 6: the three factors of a peak, two chips
  reg(()=>{const el=$('wp-f6');if(!el)return;const w=W(el),nar=w<480;let b='';const lw=nar?60:76,pw=(w-lw-16),top=8;
    const panels=[
      {t:'FLOPs per tick',c:N.cpu8_per_clock?512:512,g:43520,ct:'8 cores &#215; 64 = 512',gt:'21,760 lanes &#215; 2 = 43,520',log:[100,1e5]},
      {t:'Clock held (GHz)',c:N.cpu8_mhz/1e3,g:N.gpu_whole_mhz/1e3,ct:(N.cpu8_mhz/1e3).toFixed(3)+' GHz',gt:(N.gpu_whole_mhz/1e3).toFixed(3)+' GHz',lin:6},
      {t:'Peak at that clock (TFLOP/s)',c:N.cpu8_peak_clk/1e3,g:N.gpu_whole_peak_clk,ct:(N.cpu8_peak_clk/1e3).toFixed(2)+' (measured '+(N.cpu8_gflops/1e3).toFixed(2)+')',gt:N.gpu_whole_peak_clk.toFixed(1)+' (measured '+N.gpu_whole_tflops.toFixed(1)+')',log:[1,1000]}];
    let y=top;panels.forEach((p,k)=>{b+=T(4,y+12,p.t,{fs:11.5,w:600});y+=20;
      const sx=p.log?(v=>lw+pw*(Math.log10(v)-Math.log10(p.log[0]))/(Math.log10(p.log[1])-Math.log10(p.log[0]))):(v=>lw+pw*v/p.lin);
      [['CPU',p.c,p.ct,CPU],['GPU',p.g,p.gt,GPU]].forEach(([nm,v,txt,c])=>{b+=T(lw-6,y+13,nm,{fs:11,a:'end',fill:c,w:600});const x1=sx(v);b+=rect(lw,y+3,x1-lw,14,c,{rx:3,op:.85});
        const inside=x1-lw>tw(txt);b+=T(inside?x1-4:x1+4,y+14,txt,{fs:10.5,a:inside?'end':'start',fill:inside?'#fff':c,w:600});y+=20});
      const r=p.g/p.c;b+=T(lw,y+12,'GPU &#247; CPU: '+(r>=10?r.toFixed(0):r.toFixed(2))+(k===0?' (log scale)':k===2?' at peak; measured '+N.fma_ratio_8.toFixed(1)+' (log scale)':''),{fs:10.5,fill:GREY});y+=24});
    function tw(s){return String(s).replace(/&#\d+;/g,'x').length*10.5*0.56}
    el.innerHTML=svg(w,y+2,b,'Units times FLOPs per tick times clock, CPU and GPU')});

  // section 7: six comparisons, GPU over CPU (log scale)
  reg(()=>{const el=$('wp-f7');if(!el)return;
    logBars(el,[
      {label:'One dependent chain',short:'One chain',v:N.gpu_thread_g/N.cpu_chain_g,c:GPU,txt:'0.5'},
      {label:'fp32 multiply-adds, 8 cores',short:'fp32 FMA, 8 cores',v:N.fma_ratio_8,c:GPU,txt:N.fma_ratio_8.toFixed(0)},
      {label:'fp32 multiply-adds, 16 cores (calc.)',short:'FMA, 16 cores (calc.)',v:N.fma_ratio_16,c:GREY,op:.55,dash:1,txt:'about '+N.fma_ratio_16.toFixed(0)},
      {label:'fp32 matmul, 8 cores',short:'fp32 matmul',v:N.mm_ratio_fp32,c:GPU,txt:N.mm_ratio_fp32.toFixed(0)},
      {label:'bf16 matmul, 8 cores',short:'bf16 matmul',v:N.mm_ratio_bf16,c:GPU,txt:N.mm_ratio_bf16.toFixed(0)},
      {label:'bf16 GPU against fp32 CPU',short:'bf16 GPU / fp32 CPU',v:N.mm_ratio_mixed,c:CPU,txt:N.mm_ratio_mixed.toFixed(0)}],
      {lo:0.3,hi:300,ref:1,tick:v=>v<1?String(v):f0(v),xl:'GPU &#247; CPU (log scale; 1 = equal)',label:'Six comparisons of GPU 0 and the CPU',lw:W(el)<480?118:200})});

  // summary: the zoom ladder (world), the multiply-add rung opened
  reg(()=>{const el=$('wp-ladder');if(el&&D)D.draw(el,'zoomLadder',{hl:['fma'],width:W(el)})});
})();
