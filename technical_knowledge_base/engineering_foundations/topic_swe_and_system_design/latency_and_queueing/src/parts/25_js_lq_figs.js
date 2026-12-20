// ---- Lesson 5's Reading figures: the system, the latency histogram, the fan-out widget, the timelines, the knee stepper,
// Little's law on the streams, and the pool. Data: window.LQ (22_js_lq_data.js, written by src/code/l5_theory.py);
// the world's figures: window.SWWD (world_draw.js). Every chart is sized from its container and redrawn on resize.
(function(){
if(!window.LQ||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.LQ,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+s+'</text>'};
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));

// 0. the app with this lesson's wall
function sys(){const el=$('lq-sys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','model'],wall:{at:'app',label:'slows before full'},notes:{app:'one core, one line'}})}
reg(sys);

// 1. histogram of the 4,740 reads
function hist(){const el=$('lq-hist');if(!el||!D.hist)return;const w=wid(el),narrow=w<520,H=narrow?230:260;
  const m={l:narrow?38:46,r:10,t:30,b:38},pw=w-m.l-m.r,ph=H-m.t-m.b,h=D.hist,c=h.counts,mx=Math.max(...c);
  const xmax=80,sx=v=>m.l+pw*v/xmax,sy=v=>m.t+ph*(1-v/(mx*1.05));let b='';
  (()=>{const st=mx>600?200:100,r=[];for(let v=0;v<=mx*1.05;v+=st)r.push(v);return r})().forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:'var(--mute)'})});
  c.forEach((n,i)=>{if(!n)return;b+='<rect x="'+r1(sx(i)+0.5)+'" y="'+r1(sy(n))+'" width="'+r1(Math.max(1,pw/xmax-1))+'" height="'+r1(m.t+ph-sy(n))+'" fill="var(--c1)" opacity="0.85"/>'});
  (narrow?[0,20,40,60,80]:[0,10,20,30,40,50,60,70,80]).forEach(v=>{b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+(m.t+ph)+'" y2="'+(m.t+ph+4)+'" stroke="var(--mute)"/>'+T(sx(v),m.t+ph+15,v,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+31,'latency, ms (1 ms bins)',{fs:11,a:'middle',fill:'var(--mute)'})+T(11,m.t+ph/2,'reads',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  const s=h.summary,marks=[['p50',s.p50,'var(--good)'],['mean',s.mean,'var(--ink)'],['p99',s.p99,'var(--bad)'],['p99.9',s.p999,'var(--c4)']];
  marks.forEach((k,i)=>{const x=sx(k[1]);const lab=k[0]+' '+(k[1]>=10?k[1].toFixed(1):k[1].toFixed(1));const yl=m.t-4-((i%2)?0:12);
    b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+(yl+3)+'" y2="'+(m.t+ph)+'" stroke="'+k[2]+'" stroke-width="1.6" stroke-dasharray="'+(k[0]==='mean'?'2 3':'5 3')+'"/>'+
      T(Math.min(w-4,Math.max(4,x+(i===0?-3:3))),yl,lab,{fs:11,a:i===0?'end':(x>w-60?'end':'start'),fill:k[2],w:600,cls:'halo'})});
  el.innerHTML=SVG(w,H,b,'Histogram of 4,740 read latencies')}
reg(hist);

// 1b. fan-out widget: P(at least one of n requests slower than the percentile) = 1 - (1 - p)^n
function fan(){const el=$('lq-fan');if(!el)return;const n=+$('lq-fan-n').value,p=+$('lq-fan-p').value;$('lq-fan-nv').textContent=n;
  const w=wid(el),narrow=w<520,H=narrow?190:210,m={l:narrow?38:44,r:12,t:12,b:34},pw=w-m.l-m.r,ph=H-m.t-m.b;
  const sx=v=>m.l+pw*(v-1)/199,sy=v=>m.t+ph*(1-v);let b='';
  [0,0.25,0.5,0.75,1].forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,Math.round(v*100)+'%',{fs:10.5,a:'end',fill:'var(--mute)'})});
  [1,50,100,150,200].forEach(v=>{b+=T(sx(v),m.t+ph+15,v,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+30,'requests per user (n)',{fs:11,a:'middle',fill:'var(--mute)'});
  let pts=[];for(let k=1;k<=200;k++)pts.push(r1(sx(k))+','+r1(sy(1-Math.pow(1-p,k))));
  b+='<polyline fill="none" stroke="var(--acc)" stroke-width="2.2" points="'+pts.join(' ')+'"/>';
  const v=1-Math.pow(1-p,n);b+='<circle cx="'+r1(sx(n))+'" cy="'+r1(sy(v))+'" r="5" fill="var(--bad)" stroke="var(--card)" stroke-width="1.5"/>'+
    T(sx(n)>m.l+pw*0.6?sx(n)-8:sx(n)+8,sy(v)-8,(v*100).toFixed(1)+'%',{fs:12,a:sx(n)>m.l+pw*0.6?'end':'start',fill:'var(--bad)',w:700,cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Share of users meeting the tail');
  $('lq-fan-cap').textContent='With '+n+' request'+(n>1?'s':'')+' per user, each slower than the '+(p===0.01?'p99':'p99.9')+' with probability '+(p*100)+'%: 1 - '+(1-p)+'^'+n+' = '+(v*100).toFixed(1)+'% of users meet at least one slow request (assuming independence).'}
if($('lq-fan')){$('lq-fan-n').addEventListener('input',fan);$('lq-fan-p').addEventListener('change',fan);reg(fan)}

// 2 and 4. timelines (calculated: [arrival, wait, service] in ms)
function rows(tl,prefix){return tl.map((r,i)=>({label:(prefix||'read ')+(i+1),start:r[0],segs:(r[1]>0.005?[{ms:r[1],wait:true,label:'wait'}]:[]).concat([{ms:r[2],c:'var(--c1)'}])}))}
function tl80(){const el=$('lq-tl80');if(!el)return;W.draw(el,'requestTimeline',{rows:rows(D.tl.p80),max:110,totals:false,label:'Twelve reads at 80% busy'})}
reg(tl80);
function tl90(){const el=$('lq-tl90');if(!el)return;const w=wid(el);const a=document.createElement('div'),c=document.createElement('div');
  el.innerHTML='<div class="rd-ph" style="font-weight:500;font-size:13px">Even arrivals, a gap of 4.88 ms</div>';el.appendChild(a);
  const t2=document.createElement('div');t2.className='rd-ph';t2.style.cssText='font-weight:500;font-size:13px;margin-top:8px';t2.textContent='Random (Poisson) arrivals, the same average gap';el.appendChild(t2);el.appendChild(c);
  const mx=Math.max(...D.tl.p90.map(r=>r[0]+r[1]+r[2]),...D.tl.e90.map(r=>r[0]+r[1]+r[2]))+2;
  W.draw(a,'requestTimeline',{rows:rows(D.tl.e90),max:mx,totals:false,label:'Even arrivals at 90%'});
  W.draw(c,'requestTimeline',{rows:rows(D.tl.p90),max:mx,totals:false,label:'Random arrivals at 90%'})}
reg(tl90);

// 3. the knee stepper
const K=D.knee;
const kneeSteps=[
 {s:[],cap:'Utilisation across, latency up. Each load is run 30 s on the app; the median of three repeats is drawn.'},
 {s:['p50'],cap:'The typical read (p50): 5.7, 6.3, 9.0, 11.6, 18.6 and 42.9 ms at 30 to 95% busy.'},
 {s:['p50','p99'],cap:'The slowest 1 in 100 (p99): 15.5, 22.0, 33.3, 48.7, 131.6, 303.4 ms. The knee lies between 80% and 90%.'},
 {s:['p50','p99','md1'],cap:'Constant-work theory (M/D/1, dashed, exact): p99 '+K.md1_p99.map(p=>p[1].toFixed(1)).join(', ')+' ms; within 4% of the measured p99 at 70% and 80%.'},
 {s:['p50','p99','md1','mm1'],cap:'Variable-work theory (M/M/1, dotted): p99 29.3, 40.9, 67.9, 101.6, 202.7, 405.0 ms, about twice the constant-work line.'},
 {s:['p50','p99','md1','mm1'],cap:'At 100% (off the chart): p50 242 ms and p99 649 ms after 30 s, and neither theory has an answer: no steady line length.',v:true}];
const SER={p50:{name:'measured p50',c:'var(--good)',pts:K.poisson_p50},p99:{name:'measured p99',c:'var(--bad)',pts:K.poisson_p99},
  md1:{name:'M/D/1 p99 (constant work)',c:'var(--c1)',pts:K.md1_p99,dash:'6 4'},mm1:{name:'M/M/1 p99 (variable work)',c:'var(--c4)',pts:K.mm1_p99,dash:'2 3'}};
let kneeAnim=null;
function kneeDraw(i){const el=$('lq-kneefig');if(!el)return;const st=kneeSteps[i];
  const series=st.s.map(k=>({name:SER[k].name,c:SER[k].c,points:SER[k].pts,dash:SER[k].dash}));
  if(!series.length)series.push({name:' ',c:'transparent',points:[[0.3,0.01]],dots:false});
  W.draw(el,'latencyLoad',{series:series,xRange:[0.25,1],yRange:[0,420],yLabel:'latency, ms',vline:st.v?{x:1,label:'100%: p99 649 ms'}:{x:1,label:'capacity'}});
  $('lq-knee-cap').textContent=st.cap}
if($('lq-kneefig')){kneeAnim=RD.anim({card:'lq-knee-card',ctl:'lq-knee-ctl',n:kneeSteps.length,draw:kneeDraw,list:'sx-lq-knee',label:'Knee step',ms:4500});RD.onResize(()=>kneeAnim.redraw())}

// 5. Little's law on the streams: the stub's gauge over the window, with rate x mean duration
function little(){const el=$('lq-littlefig');if(!el||!D.streams)return;const w=wid(el),narrow=w<520,H=narrow?250:280;
  const m={l:narrow?36:44,r:narrow?10:96,t:14,b:40},pw=w-m.l-m.r,ph=H-m.t-m.b,S=D.streams;
  const ymax=Math.ceil(Math.max(...S.series20.map(p=>p[1]))/10)*10+10,sx=v=>m.l+pw*v/S.window,sy=v=>m.t+ph*(1-v/ymax);let b='';
  for(let v=0;v<=ymax;v+=10){b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:'var(--mute)'})}
  for(let v=0;v<=S.window;v+=10)b+=T(sx(v),m.t+ph+15,v+' s',{fs:10.5,a:'middle',fill:'var(--mute)'});
  b+=T(m.l+pw/2,m.t+ph+31,'time in the 40 s window',{fs:11,a:'middle',fill:'var(--mute)'})+T(11,m.t+ph/2,'replies streaming',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  [['series10','l10','var(--c1)','10 messages/s'],['series20','l20','var(--c2)','20 messages/s']].forEach(k=>{
    b+='<polyline fill="none" stroke="'+k[2]+'" stroke-width="1.6" opacity="0.9" points="'+S[k[0]].map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
    const y=sy(S[k[1]]);b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--ink)" stroke-width="1.4" stroke-dasharray="6 4"/>';
    const lab='\u03bbW = '+S[k[1]].toFixed(1);
    if(narrow)b+=T(m.l+pw-4,y-6,k[3]+': '+lab,{fs:11,a:'end',fill:k[2],w:600,cls:'halo'});else b+=T(m.l+pw+6,y+4,lab,{fs:11.5,fill:k[2],w:700})+T(m.l+pw+6,y+18,k[3],{fs:10.5,fill:'var(--mute)'})});
  el.innerHTML=SVG(w,H,b,"Little's law on the model stub's streams")}
reg(little);

// 6. the pool: four lines against one line, measured and calculated
function poolPic(){const el=$('lq-poolpic');if(!el)return;const w=wid(el),H=118,half=w/2;let b='';
  const srv=(x,y,lab)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="34" height="18" rx="4" fill="var(--acc2)" stroke="var(--acc)"/>'+T(x+17,y+13,lab,{fs:10.5,a:'middle',fill:'var(--ink)'});
  const dot=(x,y)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="4" fill="var(--c2)"/>';
  b+=T(8,13,w<560?'Split':'Split: a line per copy',{fs:12,w:600});b+=T(half+8,13,w<560?'Shared: one line':'Shared: one line for four',{fs:12,w:600});
  const q=[2,0,3,0];for(let i=0;i<4;i++){const y=26+i*22;b+=srv(half-50,y,'copy '+(i+1));for(let k=0;k<q[i];k++)b+=dot(half-62-k*11,y+9)}
  for(let i=0;i<4;i++){const y=26+i*22;b+=srv(w-46,y,'copy '+(i+1))}
  for(let k=0;k<4;k++)b+=dot(w-86-k*11,59+9);
  b+='<path d="M'+r1(w-80)+','+(68)+' L'+r1(w-50)+','+(35)+' M'+r1(w-80)+','+68+' L'+r1(w-50)+','+(57)+' M'+r1(w-80)+','+68+' L'+r1(w-50)+','+79+' M'+r1(w-80)+','+68+' L'+r1(w-50)+','+101+'" stroke="var(--line)" fill="none"/>';
  const nar=w<560;b+=T(8,H-2,nar?'2 copies idle, 5 reads wait':'copies 2 and 4 idle while 5 reads wait',{fs:10.5,fill:'var(--bad)'})+T(half+8,H-2,nar?'next read: first free copy':'the next read goes to whichever copy frees first',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Four lines against one line')}
reg(poolPic);
function pool(){const el=$('lq-poolfig');if(!el||!D.pool)return;const P=D.pool;
  W.draw(el,'latencyLoad',{series:[{name:'split, measured p99',c:'var(--bad)',points:P.split_p99_x},{name:'shared, measured p99',c:'var(--good)',points:P.shared_p99_x},
    {name:'4 \u00d7 M/D/1 p99',c:'var(--bad)',points:P.th_split_x,dash:'6 4'},{name:'M/D/4 p99',c:'var(--good)',points:P.th_shared_x,dash:'6 4'}],
    xRange:[0.4,1],yRange:[0,P.ymax],xLabel:'load: share of the four copies\u2019 split capacity',yLabel:'p99 latency, ms',vline:{x:1,label:'capacity'}})}
reg(pool);

// summary: the growing system
function sum(){const el=$('lq-sumsys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','model'],apps:4,wall:{at:'app',label:'slows before full'},notes:{app:'keep \u03c1 left of the knee',apps:'four copies, one shared line'}})}
reg(sum);
})();
