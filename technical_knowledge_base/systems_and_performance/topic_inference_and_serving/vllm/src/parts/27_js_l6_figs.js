// ---- Lesson 6's figures (Reading tab): the puzzle, the processes, the engine loop, the step strips, the block calls, the model runner,
// the configurations (CUDA graphs), async scheduling, the backends, the first replies, the install layers, the summary picture.
// Measured numbers come from window.L6 (22_js_l6_data.js, written by src/code/l6_numbers.py).
(function(){
const $=id=>document.getElementById(id),T=RD.t,F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const box=(x,y,w,h,fill,stroke,rx)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(rx==null?6:rx)+'" fill="'+fill+'" stroke="'+(stroke||'var(--line)')+'"/>';
const arrow=(x1,y1,x2,y2,c)=>{c=c||'var(--mute)';const a=Math.atan2(y2-y1,x2-x1),h=6;
  return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="1.4"/><path d="M'+x2+' '+y2+' L'+(x2-h*Math.cos(a-0.45)).toFixed(1)+' '+(y2-h*Math.sin(a-0.45)).toFixed(1)+' L'+(x2-h*Math.cos(a+0.45)).toFixed(1)+' '+(y2-h*Math.sin(a+0.45)).toFixed(1)+'Z" fill="'+c+'"/>'};
// horizontal bars: rows [{label, v, fill, note}], unit
function hbars(W,rows,o){o=o||{};const narrow=W<460,l=narrow?118:170,r=58,rh=22,g=10,top=6;const mx=o.max||Math.max(...rows.map(x=>x.v))*1.05;
  let b='';rows.forEach((x,i)=>{const y=top+i*(rh+g),w=(W-l-r)*x.v/mx;
    b+=T(l-8,y+rh*0.68,x.label,{fs:narrow?11:12,a:'end',fill:'var(--ink)'});
    b+=box(l,y,Math.max(1,w).toFixed(1),rh,x.fill||'var(--c1)','none',3);
    b+=T((l+w+6).toFixed(1),y+rh*0.68,x.txt||F(x.v,o.d),{fs:12,fill:'var(--ink)',w:600})});
  const h=top+rows.length*(rh+g)+(o.unit?16:0);if(o.unit)b+=T(W-r,h-4,o.unit,{fs:10.5,a:'end',fill:'var(--mute)'});
  return RD.svg(W,h,b,o.label||'')}

// ---- opening: the puzzle
on('en-puz',el=>{const c=L6.configs.default;el.innerHTML=hbars(RD.width(el),[
  {label:'256 users, closed loop',v:c.c256_req,fill:'var(--c1)'},{label:'random, 18 a second',v:L6.p18full.finished_s,fill:'var(--c2)'}],
  {d:1,unit:'requests finished a second',label:'Requests finished a second, closed loop (whole run) against random arrivals (batch full)'})});

// ---- section 1: the processes
let procMode='one';
function procSVG(W){const P=L6.procs[procMode],narrow=W<480;let b='';
  const api=P.find(q=>q.role==='API server'),core=P.find(q=>q.role==='engine core'),wk=P.filter(q=>q.role==='worker').sort((a,c)=>a.name<c.name?-1:1);
  const bw=narrow?W-20:Math.min(260,W*0.42),x0=10,y0=8;
  const blk=(x,y,w,h,title,lines,fill)=>box(x,y,w,h,fill,'var(--line)')+T(x+10,y+19,title,{fs:12.5,w:700,fill:'var(--ink)'})+lines.map((s,i)=>T(x+10,y+37+i*15,s,{fs:11,fill:'var(--mute)'})).join('');
  b+=blk(x0,y0,bw,86,'API server ('+api.name+')',['HTTP, chat template, text to token ids','token ids to text, stop strings, streaming',api.threads+' threads, '+F(api.gib,1)+' GiB, no GPU memory'],'var(--card)');
  const cx=narrow?x0:W-bw-10,cy=narrow?y0+120:y0;
  const coreLines=procMode==='one'?['busy loop: scheduler, KV cache manager','model runner and the model, on GPU 0',core.threads+' threads, '+F(core.gib,1)+' GiB; GPU 0: '+F(core.gpu)+' MiB']:['busy loop: scheduler, KV cache manager','sends each step to the workers',core.threads+' threads, '+F(core.gib,1)+' GiB, no GPU memory'];
  b+=blk(cx,cy,bw,86,'engine core ('+core.name+')',coreLines,'var(--acc2)');
  if(narrow)b+=arrow(x0+bw/2-30,y0+88,x0+bw/2-30,cy-2)+arrow(x0+bw/2+30,cy-2,x0+bw/2+30,y0+88)+T(x0+bw/2+38,y0+106,'ZeroMQ',{fs:10.5,fill:'var(--mute)'});
  else b+=arrow(x0+bw+4,y0+34,cx-4,cy+34)+arrow(cx-4,cy+56,x0+bw+4,y0+56)+T((x0+bw+cx)/2,y0+28,'requests',{fs:10.5,a:'middle',fill:'var(--mute)'})+T((x0+bw+cx)/2,y0+72,'new tokens',{fs:10.5,a:'middle',fill:'var(--mute)'});
  let y=cy+86;
  if(wk.length){const ww=narrow?(bw-10)/2:(bw-10)/2,wy=y+34;
    wk.forEach((q,i)=>{const wx=cx+i*(ww+10);b+=arrow(cx+bw/2,y+2,wx+ww/2,wy-2);
      b+=box(wx,wy,ww,70,'var(--card)','var(--line)')+T(wx+8,wy+18,q.name.replace('VLLM::',''),{fs:12,w:700,fill:'var(--ink)'})+T(wx+8,wy+36,'GPU '+i+': '+F(q.gpu)+' MiB',{fs:11,fill:'var(--mute)'})+T(wx+8,wy+52,q.threads+' threads',{fs:11,fill:'var(--mute)'})});
    y=wy+70}
  return RD.svg(W,y+8,b,'vLLM processes on the desk')}
function drawProc(){const el=$('en-proc-svg');if(!el)return;el.innerHTML=procSVG(RD.width(el));
  $('en-proc-cap').textContent=procMode==='one'?'One GPU: two vLLM processes (plus a one-thread helper). The model and its '+F(L6.procs.kv_one)+'-token cache live in the engine core.':
  'Tensor parallel 2: the engine core holds no GPU memory; each worker holds half of every weight matrix and half of the cache ('+F(L6.procs.kv_two)+' tokens in all).'}
if($('en-proc-modes'))RD.seg($('en-proc-modes'),m=>{procMode=m;drawProc()});
on('en-proc-svg',drawProc);

// ---- section 2: the engine loop, one turn (stepper)
const EX=L6.ex;
const LOOP=[
 {k:0,t:'Take new requests: the input thread queued them; they join the waiting queue.'},
 {k:1,t:'Schedule: the running requests, in the order they joined, get what they need ('+EX[2]+' next tokens here), then prompts (or pieces) fill the budget: '+EX[0]+' of them, '+F(EX[1])+' prompt tokens.'},
 {k:2,t:'KV cache manager: blocks for every scheduled token, taken from the free queue.'},
 {k:3,t:'Model runner: one forward pass over '+F(EX[1]+EX[3])+' tokens, '+F(EX[4],1)+' ms of GPU time.'},
 {k:4,t:'Sample: one token for each request whose prompt is complete.'},
 {k:5,t:'Update: append tokens, check ends, free finished requests\u2019 blocks.'},
 {k:6,t:'Send: new tokens go to the API server, which streams them as text. The loop turns again.'}];
const NODES=['new requests','schedule()','KV cache manager','model runner (GPU)','sampler','update_from_output()','outputs'];
function loopSVG(W,i){const narrow=W<480,n=NODES.length,cx=W/2,cy=narrow?150:160,R=narrow?Math.min(W/2-70,110):Math.min(W/2-90,135);let b='';
  b+='<circle cx="'+cx+'" cy="'+cy+'" r="'+R+'" fill="none" stroke="var(--line)" stroke-width="1.5" stroke-dasharray="4 4"/>';
  NODES.forEach((s,j)=>{const a=-Math.PI/2+j*2*Math.PI/n,x=cx+R*Math.cos(a),y=cy+R*Math.sin(a),on=j===i,done=j<i;
    const w=Math.min(narrow?112:150,s.length*6.6+16);
    b+='<g class="'+(on?'rd-new':'')+'">'+box((x-w/2).toFixed(1),(y-13).toFixed(1),w.toFixed(1),26,on?'var(--acc)':done?'var(--acc2)':'var(--card)',on?'var(--acc)':'var(--line)',13)+
      T(x.toFixed(1),(y+4).toFixed(1),s,{fs:narrow?10.5:11.5,a:'middle',fill:on?'#fff':'var(--ink)',w:on?700:400})+'</g>'});
  b+=T(cx,cy-22,'one step',{fs:narrow?11:12,a:'middle',fill:'var(--mute)'})+T(cx,cy-4,F(EX[4],1)+' ms on the GPU',{fs:narrow?12:13,a:'middle',fill:'var(--ink)',w:700});
  return RD.svg(W,cy+R+24,b,'The engine loop, step '+(i+1)+' of 7')}
if($('en-loop-card')){const draw=i=>{$('en-loop-svg').innerHTML=loopSVG(RD.width($('en-loop-svg')),i)};
  const A=RD.anim({card:'en-loop-card',ctl:'en-loop-ctl',n:LOOP.length,draw,list:'sx-loop',label:'Engine loop step'});RD.onResize(()=>A.redraw())}

// ---- section 3: eighty steps in a row
let stripMode='c256';
function stripSVG(W){const S=L6.strip[stripMode],narrow=W<480,l=34,r=6,top=16,H=narrow?150:180;const mx=Math.max(160,...S.map(x=>x[3]));
  const bw=(W-l-r)/S.length,sy=v=>top+H-H*v/mx;let b='';
  [0,50,100,150].forEach(v=>{b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+sy(v).toFixed(1)+'" y2="'+sy(v).toFixed(1)+'" stroke="var(--line)" stroke-width="0.6"/>'+T(l-4,sy(v)+4,String(v),{fs:10,a:'end',fill:'var(--mute)'})});
  S.forEach((x,i)=>{const X=l+i*bw,y=sy(x[3]);b+=box(X.toFixed(1),y.toFixed(1),Math.max(1,bw-1).toFixed(1),(top+H-y).toFixed(1),x[0]>0?'var(--c2)':'var(--c1)','none',1);
    if(x[0]>0&&bw>=5)b+=T((X+bw/2).toFixed(1),(y-3).toFixed(1),String(x[0]),{fs:9,a:'middle',fill:'var(--ink)'})});
  b+=T(l,10,'GPU ms per step',{fs:10.5,fill:'var(--mute)'});const y=top+H+16;
  b+=box(l,y-9,10,10,'var(--c1)','none',2)+T(l+14,y,'next tokens only',{fs:10.5,fill:'var(--ink)'})+box(l+120,y-9,10,10,'var(--c2)','none',2)+T(l+134,y,'with a prompt (number: how many)',{fs:10.5,fill:'var(--ink)'});
  return RD.svg(W,y+6,b,'Eighty consecutive steps')}
function drawStrip(){const el=$('en-strip-svg');if(!el)return;el.innerHTML=stripSVG(RD.width(el));const S=L6.strip[stripMode],k=S.filter(x=>x[0]>0);
  $('en-strip-cap').textContent=(stripMode==='c256'?'Closed loop: ':'Random arrivals: ')+k.length+' of these 80 steps carry prompts, '+F(k.reduce((a,x)=>a+x[0],0)/Math.max(1,k.length),1)+' prompts each on average.'}
if($('en-strip-modes'))RD.seg($('en-strip-modes'),m=>{stripMode=m;drawStrip()});
on('en-strip-svg',drawStrip);

// ---- section 4: the block calls on the loop
on('en-kv-svg',el=>{const W=RD.width(el),narrow=W<480;const steps=[['schedule()','get_computed_blocks: prefix look-up','allocate_slots: hand out and name blocks'],['model runner','writes keys and values where the tables point',''],['update_from_output()','free: finished requests\u2019 blocks','to the back of the free queue']];
  let b='',y=8;const bw=W-20;steps.forEach((s,i)=>{const h=s[2]?62:46;b+=box(10,y,bw,h,i===1?'var(--card)':'var(--acc2)');b+=T(20,y+19,s[0],{fs:12.5,w:700,fill:'var(--ink)'});
    b+=T(20,y+37,s[1],{fs:narrow?10.5:11.5,fill:'var(--ink)'});if(s[2])b+=T(20,y+53,s[2],{fs:narrow?10.5:11.5,fill:'var(--ink)'});y+=h;if(i<2){b+=arrow(W/2,y+2,W/2,y+18);y+=22}});
  b+=arrow(W-24,y-30,W-24,y+14)+T(W-30,y+28,'next step',{fs:10.5,a:'end',fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,y+34,b,'Where the KV cache manager is called in the loop')});

// ---- section 5: the model runner, CPU side and GPU side
on('en-mr-svg',el=>{const W=RD.width(el),narrow=W<480,half=narrow?W-20:(W-30)/2;let b='';
  const cpu=['scheduler output (CPU)','new: slot 2 = request D','finished: slot 1','tokens: A 1, C 1, D 512','new blocks: D [17, 18, 40, 9, ...]'];
  b+=box(10,8,half,26+cpu.length*16,'var(--card)');cpu.forEach((s,i)=>b+=T(20,27+i*16,s,{fs:i?11:12,w:i?400:700,fill:i?'var(--mute)':'var(--ink)'}));
  const gx=narrow?10:20+half,gy=narrow?30+cpu.length*16+34:8;
  b+=box(gx,gy,half,148,'var(--acc2)');b+=T(gx+10,gy+19,'slot tables (GPU)',{fs:12,w:700,fill:'var(--ink)'});
  const rows=[['0','A','700 tok','12 blocks'],['1','(free)','',''],['2','D','512 tok','8 blocks'],['3','C','650 tok','11 blocks']];
  rows.forEach((r,i)=>{const y=gy+30+i*20;b+=box(gx+10,y,half-20,17,r[1]==='(free)'?'var(--soft)':'var(--card)','var(--line)',3);
    b+=T(gx+16,y+12.5,'slot '+r[0]+': '+r[1]+(r[2]?'  '+r[2]+', '+r[3]:''),{fs:10.5,fill:'var(--ink)'})});
  b+=T(gx+10,gy+128,'kernels build ids, positions, slot mapping',{fs:10.5,fill:'var(--mute)'});
  b+=narrow?arrow(W/2,30+cpu.length*16+4,W/2,gy-4):arrow(10+half+2,40,gx-2,40);
  el.innerHTML=RD.svg(W,gy+156,b,'Model Runner V2: changes on the CPU, state on the GPU')});

// ---- section 8: async scheduling timeline (to scale from the 1-user run)
const AS=[{k:'off',t:'Without async: the CPU works between GPU steps.'},{k:'on',t:'With async: the CPU prepares step N+1 while the GPU runs step N.'}];
function asyncSVG(W,i){const g=L6.c1.dec,on=L6.c1.tpot,off=L6.c1.na_tpot||on,cpu=Math.max(0.2,off-g),l=60,r=10,T3=3*off+0.5,sx=v=>l+(W-l-r)*v/T3;let b='';
  [['CPU',22],['GPU',54]].forEach(([s,y])=>b+=T(l-8,y+14,s,{fs:12,a:'end',fill:'var(--ink)',w:700}));
  const draw=(async_,y0)=>{let t=0,s='';for(let k=0;k<3;k++){const per=async_?on:off;
      if(async_){s+=box(sx(t).toFixed(1),y0,Math.max(2,sx(t+cpu)-sx(t)).toFixed(1),18,'var(--c2)','none',2);
        s+=box(sx(t+cpu).toFixed(1),y0+32,(sx(t+cpu+g)-sx(t+cpu)).toFixed(1),18,'var(--c1)','none',2)+T(((sx(t+cpu)+sx(t+cpu+g))/2).toFixed(1),y0+45,'step '+(k+1),{fs:10.5,a:'middle',fill:'#fff'})}
      else{s+=box(sx(t).toFixed(1),y0,Math.max(2,sx(t+cpu)-sx(t)).toFixed(1),18,'var(--c2)','none',2);
        s+=box(sx(t+cpu).toFixed(1),y0+32,(sx(t+cpu+g)-sx(t+cpu)).toFixed(1),18,'var(--c1)','none',2)+T(((sx(t+cpu)+sx(t+cpu+g))/2).toFixed(1),y0+45,'step '+(k+1),{fs:10.5,a:'middle',fill:'#fff'})}
      t+=async_?g:per}return s};
  b+=T(10,12,i===1?'Step 2 of 2: with async scheduling':'Step 1 of 2: without async scheduling',{fs:11.5,w:700,fill:'var(--ink)'});
  b+=draw(i===1,22);
  b+=T(l,104,'a token every '+F(i===1?on:off,2)+' ms',{fs:11,fill:'var(--mute)'});
  if(i!==1)b+=T(l,119,'CPU part between steps: '+F(off-g,2)+' ms',{fs:11,fill:'var(--mute)'});
  return RD.svg(W,126,b,'CPU and GPU timeline')}
if($('en-async-card')){const draw=i=>{$('en-async-svg').innerHTML=asyncSVG(RD.width($('en-async-svg')),i)};
  const A=RD.anim({card:'en-async-card',ctl:'en-async-ctl',n:2,draw,label:'Async scheduling',ms:4200});RD.onResize(()=>A.redraw())}

// ---- section 9: the backends
on('en-knob-svg',el=>{const B=L6.backends;el.innerHTML=hbars(RD.width(el),[
  {label:'FlashAttention 2 (default)',v:B.FLASH_ATTN.c256,fill:'var(--c2)'},{label:'FlashInfer',v:B.FLASHINFER.c256,fill:'var(--c1)'},{label:'Triton',v:B.TRITON_ATTN.c256,fill:'var(--c1)'}],
  {unit:'output tokens a second, 256 users',label:'Output tokens a second by attention backend'})});

// ---- section 10: the first replies
on('en-first-svg',el=>{const O=L6.first.order,W=RD.width(el),narrow=W<480,l=narrow?92:120,r=44,rh=13,g=12,top=6,mx=Math.max(...O.map(x=>x[1]))*1.05,sx=v=>(W-l-r)*v/mx;let b='';
  const nm={ids:'token ids',ids_lp:'with log-probs',chat:'chat'};
  O.forEach((x,i)=>{const y=top+i*(2*rh+g);b+=T(l-8,y+rh+3,(i+1)+'. '+nm[x[0]],{fs:11,a:'end',fill:'var(--ink)'});
    b+=box(l,y,sx(x[1]).toFixed(1),rh,'var(--c2)','none',2)+T((l+sx(x[1])+4).toFixed(1),y+10.5,F(x[1],1),{fs:10.5,fill:'var(--ink)'});
    b+=box(l,y+rh+1,sx(x[2]).toFixed(1),rh,'var(--c1)','none',2)+T((l+sx(x[2])+4).toFixed(1),y+rh+11.5,F(x[2],1),{fs:10.5,fill:'var(--ink)'})});
  const y=top+O.length*(2*rh+g)+8;b+=box(l,y-9,10,10,'var(--c2)','none',2)+T(l+14,y,'client',{fs:10.5,fill:'var(--ink)'})+box(l+66,y-9,10,10,'var(--c1)','none',2)+T(l+80,y,'vLLM\u2019s TTFT metric (ms)',{fs:10.5,fill:'var(--ink)'});
  el.innerHTML=RD.svg(W,y+6,b,'First replies after a fresh start');
  $('en-first-cap').textContent='In this start, only the first request with log-probabilities waited longer at the client than vLLM\u2019s metric shows: '+F(O[2][1]-O[2][2])+' ms more.'});

// ---- section 11: the software layers
on('en-inst-svg',el=>{const W=RD.width(el),narrow=W<480;const L=[['vLLM 0.35.0 (Python)','',''],['kernel libraries: FlashAttention 2, Marlin, FlashInfer','sm_80 code + PTX from CUDA 13.2','1'],
  ['build tools: nvcc, gcc, CMake','gcc 11.4; the build wants 13','2'],['CUDA runtime libraries (pip CUDA 13.x; system CUDA 11.5)','JIT linked the wrong one','3'],['driver 590.48 (CUDA 13.1)','compiles PTX only from CUDA up to 13.1','1'],['RTX 5090 (sm_120)','','']];
  let b='',y=6;L.forEach((s,i)=>{const h=s[1]?44:28;b+=box(10,y,W-20,h,s[2]?'var(--card)':'var(--acc2)',s[2]?'var(--c2)':'var(--line)');b+=T(20,y+18,s[0],{fs:narrow?10.5:12,w:700,fill:'var(--ink)'});
    if(s[1])b+=T(20,y+35,s[1],{fs:narrow?10:11,fill:'var(--mute)'});if(s[2])b+='<circle cx="'+(W-28)+'" cy="'+(y+h/2)+'" r="9" fill="var(--c2)"/>'+T(W-28,y+h/2+4,s[2],{fs:11,a:'middle',fill:'#fff',w:700});y+=h+6});
  el.innerHTML=RD.svg(W,y,b,'Software layers between vLLM and the GPU, with the failures marked')});
})();
// ---- section 7: one request's GPU time by prompts per mixed step (stacked, from the step model)
(function(){const $=id=>document.getElementById(id),T=RD.t;
function draw(){const el=$('en-cg-svg');if(!el)return;const m=L6.models.default,W=RD.width(el),narrow=W<480,l=narrow?100:150,r=46,rh=24,g=14,top=6;
  const rows=[['closed loop',L6.ppp.c],['random, 18/s',L6.ppp.p],['evenly spaced',1]];const dec=m.a+256*m.per_decode,pr=m.per_prompt512;
  const mx=dec+pr+m.mixed+4,sx=v=>(W-l-r)*v/mx;let b='';
  rows.forEach(([s,k],i)=>{const y=top+i*(rh+g);let x=l;const parts=[[dec,'var(--c1)'],[pr,'var(--c3)'],[m.mixed/k,'var(--c2)']];
    b+=T(l-8,y+15,s,{fs:11.5,a:'end',fill:'var(--ink)'})+T(l-8,y+27,F(k,2)+' prompts\u2019 worth',{fs:9.5,a:'end',fill:'var(--mute)'});
    parts.forEach(([v,c])=>{b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+sx(v).toFixed(1)+'" height="'+rh+'" fill="'+c+'"/>';x+=sx(v)});
    b+=T((x+5).toFixed(1),y+16,F(dec+pr+m.mixed/k,1),{fs:11.5,w:700,fill:'var(--ink)'})});
  let y=top+rows.length*(rh+g)+4,lx=l;[['var(--c1)','decode share'],['var(--c3)','its prompt'],['var(--c2)','share of the mixed-step price']].forEach(([c,t])=>{const w=t.length*6+24;if(lx+w>W-r){lx=l;y+=15}
    b+='<rect x="'+lx+'" y="'+(y-9)+'" width="10" height="10" rx="2" fill="'+c+'"/>'+T(lx+14,y,t,{fs:10.5,fill:'var(--ink)'});lx+=w});
  el.innerHTML=RD.svg(W,y+8,b,'GPU ms per request by prompts per mixed step');
  $('en-cg-cap').textContent='Same work per request; only the shared price changes: '+F(m.mixed/L6.ppp.c,1)+' ms each in the closed loop, '+F(m.mixed/L6.ppp.p,1)+' ms at random, '+F(m.mixed,1)+' ms alone.'}
const F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
RD.onRender(draw);RD.onResize(draw);draw()})();
// ---- summary: the engine in one picture
(function(){const $=id=>document.getElementById(id),T=RD.t;
function draw(){const el=$('en-sum-svg');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';
  const bx=(x,y,w,h,f)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="'+f+'" stroke="var(--line)"/>';
  b+=bx(10,8,W-20,46,'var(--card)')+T(20,28,'API server (section 1)',{fs:12.5,w:700,fill:'var(--ink)'})+T(20,45,'HTTP, text, stop strings, streaming; metrics (10)',{fs:11,fill:'var(--mute)'});
  b+=bx(10,70,W-20,190,'var(--acc2)')+T(20,90,'engine core: the loop (2), async (8)',{fs:12.5,w:700,fill:'var(--ink)'});
  const inner=[['scheduler (3)','budget, cap, order'],['KV cache manager (4)','blocks: look up, hand out, free'],['model runner V2 (5)','slots, inputs, CUDA graphs (6), the mixed-step price (7)'],['GPU (11)','kernels for this card']];
  inner.forEach((s,i)=>{const y=100+i*39;b+=bx(24,y,W-48,33,'var(--card)')+T(34,y+15,s[0],{fs:11.5,w:700,fill:'var(--ink)'})+T(34,y+28,s[1],{fs:10.5,fill:'var(--mute)'})});
  b+=T(W-24,276,'knobs (9) set all of it',{fs:10.5,a:'end',fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,284,b,'The engine in one picture')}
RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- section 6: what graphs are worth (1 user, ms per token)
(function(){const $=id=>document.getElementById(id);
function draw(){const el=$('en-gr-svg');if(!el)return;const C=L6.configs,W=RD.width(el),narrow=W<460,l=narrow?132:170,r=50,rh=22,g=10,top=6,T=RD.t;
  const rows=[['default (full + piecewise)',C.default.c1_tpot,'var(--c1)'],['piecewise only',C.piecewise.c1_tpot,'var(--c3)'],['eager (no graphs)',C.eager.c1_tpot,'var(--c2)']];
  const mx=Math.max(...rows.map(x=>x[1]))*1.05;let b='';
  rows.forEach(([s,v,c],i)=>{const y=top+i*(rh+g),w=(W-l-r)*v/mx;b+=T(l-8,y+rh*0.68,s,{fs:narrow?10.5:12,a:'end',fill:'var(--ink)'})+'<rect x="'+l+'" y="'+y+'" width="'+w.toFixed(1)+'" height="'+rh+'" rx="3" fill="'+c+'"/>'+T((l+w+6).toFixed(1),y+rh*0.68,v.toFixed(2),{fs:12,w:600,fill:'var(--ink)'})});
  const h=top+rows.length*(rh+g)+16;b+=T(W-r,h-4,'ms per output token, 1 user',{fs:10.5,a:'end',fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,h,b,'Time per token with and without CUDA graphs')}
RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- section 7: head packing, before and after (drawn, not traced)
(function(){const $=id=>document.getElementById(id);let mode='dec';
function draw(){const el=$('en-pk-svg');if(!el)return;const W=RD.width(el),narrow=W<480,T=RD.t,K=L6.kvread;let b='';
  const bx=(x,y,w,h,f,s)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" rx="4" fill="'+f+'" stroke="'+(s||'var(--line)')+'"/>';
  const ar=(x1,y1,x2,y2,c)=>'<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+c+'" stroke-width="1.2" opacity="0.8"/><circle cx="'+x2.toFixed(1)+'" cy="'+y2.toFixed(1)+'" r="2.2" fill="'+c+'"/>';
  const cx=12,cw=narrow?74:100,ch=26,cy0=34;b+=T(cx,22,'cached keys and values',{fs:10.5,fill:'var(--mute)'});
  for(let i=0;i<4;i++)b+=bx(cx,cy0+i*(ch+6),cw,ch,'var(--acc2)')+T(cx+8,cy0+i*(ch+6)+17,'block '+(i+1),{fs:10.5,fill:'var(--ink)'});
  const hw=narrow?124:160,hx=W-hw-12,hh=18,hy0=30;b+=T(hx,22,mode==='dec'?(narrow?'one tile: 7 rows':'one tile: 7 query rows, one per head'):'7 tiles: one head each',{fs:10.5,fill:'var(--mute)'});
  if(mode==='dec'){b+=bx(hx-6,hy0-4,hw+12,7*(hh+4)+4,'none','var(--c1)');
    for(let j=0;j<4;j++)b+=ar(cx+cw,cy0+j*(ch+6)+ch/2,hx-6,hy0+3.5*(hh+4)-2,'var(--c1)');
    for(let i=0;i<7;i++)b+=bx(hx,hy0+i*(hh+4),hw,hh,'var(--card)')+T(hx+8,hy0+i*(hh+4)+13,'row '+(i+1)+': head '+(i+1)+'\u2019s query',{fs:10,fill:'var(--ink)'});
    b+=T(W/2,hy0+7*(hh+4)+26,'each chunk loaded on chip once, used by all 7 rows',{fs:narrow?10.5:11.5,a:'middle',w:700,fill:'var(--ink)'});}
  else{for(let i=0;i<7;i++){const y=hy0+i*(hh+4);for(let j=0;j<4;j++)b+=ar(cx+cw,cy0+j*(ch+6)+ch/2,hx,y+hh/2,'var(--c2)')}
    for(let i=0;i<7;i++){const y=hy0+i*(hh+4);b+=bx(hx,y,hw,hh,'var(--card)','var(--c2)')+T(hx+8,y+13,'tile '+(i+1)+': head '+(i+1)+' alone',{fs:10,fill:'var(--ink)'})}
    b+=T(W/2,hy0+7*(hh+4)+26,'each chunk loaded by every tile: up to 7 times',{fs:narrow?10.5:11.5,a:'middle',w:700,fill:'var(--ink)'});}
  el.innerHTML=RD.svg(W,hy0+7*(hh+4)+36,b,'Head packing in FlashAttention 2');
  $('en-pk-cap').textContent=mode==='dec'?'Every request in the step has one query token: the 7 heads share one tile, and the cache is read once (a decode-only step costs '+K.dec+' ms per 100,000 cached tokens).':'One prompt in the step: the call\u2019s longest query is no longer one token, so the packing is off for every request and each head reads the cache itself ('+K.mix+' ms more per 100,000 cached tokens, measured; about '+K.reads+' extra reads of a possible 6, inferred from the slopes).'}
if($('en-pk-modes'))RD.seg($('en-pk-modes'),m=>{mode=m;draw()});
RD.onRender(draw);RD.onResize(draw);draw()})();
