// ---- Lesson 1's Reading figures. Data: window.API (22_js_api_data.js, written by src/code/l1_numbers.py from the runs in
// src/lab/out/); the course world's drawings: window.SWWD (world_draw.js). Every figure is sized from its container.
(function(){
if(!window.API||!window.SWWD||!window.RD)return;
const $=id=>document.getElementById(id),D=window.API,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+s+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const fmt=v=>v>=1000?Math.round(v).toLocaleString('en-US'):(v>=100?Math.round(v)+'':v.toFixed(1));

// 0. the app, this lesson's wall
function sys(){const el=$('api-sys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['model'],wall:{at:'app',label:'one at a time'},notes:{app:'v1: data in memory'}})}
reg(sys);
function sysSum(){const el=$('api-sumsys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['model'],hl:['app'],notes:{app:'loop, workers, container'}})}
reg(sysSum);

// 1. the pipeline inside one request, with early answers
function pipe(){const el=$('api-pipe');if(!el)return;const w=RD.width(el),narrow=w<460;
  const st=[['uvicorn','reads the request\u2019s bytes',''],['router','finds the route','404 no path, 405 wrong method'],
    ['validation','checks the body\u2019s shape','422'],['handler: token','who is calling?','401'],
    ['handler: owner','is it theirs?','404'],['handler: rules','enough credits?','402'],['answer','JSON or a stream','200, 201']];
  const bw=narrow?w*0.5:Math.min(250,w*0.48),bh=38,gap=14,x=8;let b='',y=6;
  b+='<defs><marker id="apiArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker></defs>';
  st.forEach((s,i)=>{const last=i===st.length-1;
    b+='<rect x="'+x+'" y="'+y+'" width="'+r1(bw)+'" height="'+bh+'" rx="8" fill="'+(last?'color-mix(in srgb,var(--good) 18%,var(--card))':'var(--soft)')+'" stroke="'+(last?'var(--good)':'var(--line)')+'"/>'+
      T(x+10,y+16,s[0],{fs:12.5,w:700})+T(x+10,y+31,s[1],{fs:11.5,fill:'var(--mute)'});
    if(s[2]&&!last){const ex=x+bw+8,ey=y+bh/2;b+='<line x1="'+r1(x+bw)+'" y1="'+r1(ey)+'" x2="'+r1(ex+16)+'" y2="'+r1(ey)+'" stroke="var(--bad)" stroke-width="1.4" marker-end="url(#apiArr)"/>'+
      (narrow&&s[2].indexOf(', ')>0?s[2].split(', ').map((t,k)=>T(ex+22,ey-3+k*14,t+(k?'':','),{fs:12,fill:'var(--bad)',w:600})).join(''):T(ex+22,ey+4,s[2],{fs:12,fill:'var(--bad)',w:600}))}
    if(!last)b+='<line x1="'+r1(x+bw/2)+'" y1="'+r1(y+bh)+'" x2="'+r1(x+bw/2)+'" y2="'+r1(y+bh+gap-1)+'" stroke="var(--mute)" stroke-width="1.4" marker-end="url(#apiArr)"/>';
    y+=bh+gap});
  el.innerHTML=SVG(w,y,b,'The stages of one request inside v1, each with its early answer')}
reg(pipe);

// 2. the first ten requests: one thread, then forty threads (stepper)
const concRows=k=>D.conc[k].map((q,i)=>({label:'request '+(i+1),start:q.sched,segs:[{ms:Math.max(0,q.start-q.sched),wait:true},{ms:q.end-q.start,c:'var(--c1)'}]}));
function concDraw(i){const el=$('api-concfig');if(!el)return;const k=i===2?'thr':'oat';
  const maxT=Math.max(...D.conc.oat.map(q=>q.end))*1.02;
  W.draw(el,'requestTimeline',{rows:concRows(k),max:maxT,label:'First ten requests'});
  const cap=['The first ten requests, drawn for both servers on the same axis. Hatched: waiting for a place; solid: holding one.',
    'One thread: a staircase. Each request waits for all before it; request 10 is answered at '+fmt(D.conc.oat[9].end)+' ms.',
    'Forty threads: the same arrivals, each answered about 101 ms after it arrived; request 10 at '+fmt(D.conc.thr[9].end)+' ms.'][i];
  const c=$('api-conc-cap');if(c)c.textContent=cap;const t=$('api-conc-t');if(t)t.textContent=['The first ten requests of the run, as the server handled them','One thread: each request waits for all those before it','Forty threads: no request waits'][i]}
if($('api-concfig')){const a=RD.anim({card:'api-conc-card',ctl:'api-conc-ctl',n:3,draw:concDraw,list:'sx-api-conc',label:'Concurrency step',ms:4500});RD.onResize(()=>a.redraw())}

// 2a. how the server is built: one process, one event loop, a pool of up to 40 threads for def handlers (drawn, not measured)
function srv(){const el=$('api-srvfig');if(!el)return;const w=RD.width(el),narrow=w<430,P=8,fs=narrow?11:12;let b='';
  const box=(x,y,bw,bh,fill,stroke,dash)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(bw)+'" height="'+r1(bh)+'" rx="7" fill="'+fill+'" stroke="'+stroke+'"'+(dash?' stroke-dasharray="4 3"':'')+'/>';
  const arrow=(x1,y1,x2,y2)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="var(--mute)" stroke-width="1.6" marker-end="url(#apiAr)"/>';
  b+='<defs><marker id="apiAr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--mute)"/></marker></defs>';
  const ox=P,ow=w-2*P;let y=6;
  b+=T(ox+ow/2,y+12,'requests in, answers out',{fs:fs,a:'middle',fill:'var(--mute)'});y+=18;b+=arrow(ox+ow/2,y,ox+ow/2,y+16);y+=20;
  const top=y,bh=narrow?76:58,oh=26+44+22+bh+26;b+=box(ox,top,ow,oh,'none','var(--line)');b+=T(ox+10,top+16,'one process: uvicorn',{fs:fs,w:600});y=top+26;
  const lw=ow-20,lx=ox+10;b+=box(lx,y,lw,44,'var(--soft)','var(--c1)');
  b+=T(lx+10,y+18,'the event loop (one thread)',{fs:fs,w:600});b+=T(lx+10,y+35,'reads every request, writes every answer',{fs:fs-0.5});y+=44;
  const half=(lw-12)/2,ax=lx,dx=lx+half+12,y2=y+22;
  b+=arrow(ax+half/2,y,ax+half/2,y2);b+=arrow(dx+half/2,y,dx+half/2,y2);
  b+=box(ax,y2,half,bh,'var(--soft)','var(--c1)');
  const L=narrow?['async def','handler: runs','on the loop']:['async def handler','runs on the loop'];L.forEach((t,i)=>{b+=T(ax+8,y2+17+i*16,t,{fs:fs,w:i?400:600})});
  b+=box(dx,y2,half,bh,'none','var(--mute)',1);
  const R=narrow?['def handler: FastAPI','hands it to one of','up to 40 pool threads']:['def handler','FastAPI hands it to one','of up to 40 pool threads'];R.forEach((t,i)=>{b+=T(dx+8,y2+17+i*16,t,{fs:fs,w:i?400:600})});
  y=y2+bh+8;b+=T(dx+half/2,y+10,'no free thread: waits on the loop',{fs:fs-1,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,Math.max(top+oh,y+16)+6,b,'One uvicorn process: an event loop that reads requests and writes answers; async def handlers run on it, def handlers on up to 40 pool threads')}
reg(srv);
// 3. one thread, three requests: the loop switches at each await (drawn from the rule)
function loop(){const el=$('api-loopfig');if(!el)return;const w=RD.width(el),narrow=w<460,m={l:narrow?8:124,r:10,t:16},pw=w-m.l-m.r,H=200;
  const arr=[0,12,30],sx=v=>m.l+pw*v/150;let b='';const lane=(y,lab)=>{if(!narrow)b+=T(m.l-8,y+13,lab,{fs:12,a:'end',w:600});else b+=T(m.l,y-3,lab,{fs:11.5,w:600})};
  let y=m.t+(narrow?12:0);lane(y,'the loop\u2019s thread');b+='<line x1="'+m.l+'" x2="'+r1(m.l+pw)+'" y1="'+r1(y+9)+'" y2="'+r1(y+9)+'" stroke="var(--line)" stroke-width="2"/>';
  arr.forEach(a=>{[a,a+100].forEach(t=>{b+='<rect x="'+r1(sx(t))+'" y="'+r1(y)+'" width="'+r1(Math.max(4,pw*2/150))+'" height="18" fill="var(--ink)"/>'})});
  y+=narrow?40:34;
  b+='<defs><pattern id="apiH" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--soft)"/><line x1="0" y1="0" x2="0" y2="6" stroke="var(--mute)" stroke-width="2" opacity="0.55"/></pattern></defs>';
  arr.forEach((a,i)=>{lane(y,'request '+(i+1));b+='<rect x="'+r1(sx(a))+'" y="'+r1(y)+'" width="'+r1(pw*100/150)+'" height="18" fill="url(#apiH)" stroke="var(--line)"/>'+
    T(sx(a)+6,y+13,'await: 100 ms',{fs:11})+'<rect x="'+r1(sx(a+100))+'" y="'+r1(y)+'" width="'+r1(Math.max(4,pw*2/150))+'" height="18" fill="var(--c1)"/>';y+=narrow?38:30});
  [0,50,100,150].forEach(v=>{b+=T(sx(v),y+12,v+' ms',{fs:10.5,a:v===0?'start':(v===150?'end':'middle'),fill:'var(--mute)'})});
  el.innerHTML=SVG(w,y+18,b,'One thread runs three requests by turns')}
reg(loop);

// 4. health-check times during the run (log scale)
function block(){const el=$('api-blockfig');if(!el||!D.probe)return;const w=RD.width(el),narrow=w<460,H=narrow?220:250,m={l:narrow?40:46,r:10,t:12,b:34},pw=w-m.l-m.r,ph=H-m.t-m.b;
  const lo=0.1,hi=Math.max(...D.probe.blk,1000)*1.3,sy=v=>m.t+ph*(1-(Math.log10(Math.max(lo,v))-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo)));
  const n=Math.max(D.probe.oat.length,D.probe.blk.length,D.probe.asy.length),sx=i=>m.l+pw*i/Math.max(1,n-1);let b='';
  [0.1,1,10,100,1000,10000].filter(v=>v<=hi).forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,v>=1000?(v/1000)+' s':v+'',{fs:10.5,a:'end',fill:'var(--mute)'})});
  [['oat','var(--mute)'],['asy','var(--good)'],['blk','var(--bad)']].forEach(([k,c])=>{D.probe[k].forEach((v,i)=>{b+='<circle cx="'+r1(sx(i))+'" cy="'+r1(sy(v))+'" r="3" fill="'+c+'" opacity="0.85"/>'})});
  b+=T(m.l+pw/2,H-8,'health checks in the order sent, one every 200 ms',{fs:11,a:'middle',fill:'var(--mute)'})+T(12,m.t+ph/2,'ms',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Health-check latency during the runs')}
reg(block);

// 5. CPU work: requests per second
function cpu(){const el=$('api-cpufig');if(!el)return;const w=RD.width(el),narrow=w<460,rows=D.cpu,lab=narrow?0:150,m={l:8+lab,r:52,t:8},bh=24,gap=12;
  const mx=Math.max(...rows.map(x=>x.rps),D.cpu_rule)*1.08,pw=w-m.l-m.r,sx=v=>m.l+pw*v/mx;let b='',y=m.t;
  rows.forEach((x,i)=>{if(narrow){b+=T(8,y+11,x.name,{fs:11.5,w:600});y+=15}else b+=T(m.l-8,y+bh/2+4,x.name,{fs:12,a:'end',w:600});
    b+='<rect x="'+m.l+'" y="'+y+'" width="'+r1(sx(x.rps)-m.l)+'" height="'+bh+'" rx="4" fill="'+(i===2?'var(--good)':'var(--c1)')+'"/>'+T(sx(x.rps)+5,y+bh/2+4,Math.round(x.rps)+'/s',{fs:12,w:600});y+=bh+gap});
  const xr=sx(D.cpu_rule);b+='<line x1="'+r1(xr)+'" x2="'+r1(xr)+'" y1="'+(m.t-4)+'" y2="'+r1(y-gap+4)+'" stroke="var(--bad)" stroke-dasharray="4 3"/>'+T(xr+3,y+10,'one core: '+Math.round(D.cpu_rule)+'/s',{fs:11,fill:'var(--bad)'});
  el.innerHTML=SVG(w,y+18,b,'Requests per second with CPU work')}
reg(cpu);

// 6. streamed against whole
function stream(){const el=$('api-streamfig');if(!el||!D.stream)return;const s=D.stream;
  W.draw(el,'requestTimeline',{rows:[{label:'streamed',segs:[{ms:s.first,wait:true},{ms:s.done-s.first,c:'var(--c1)',label:'tokens arriving'}]},
    {label:'whole',segs:[{ms:s.wdone,wait:true}]}],marks:[{at:s.first,label:'first token'}],label:'Streamed against whole reply'})}
reg(stream);

// 7. image layers
function layers(){const el=$('api-contfig');if(!el||!D.layers)return;const w=RD.width(el),L=D.layers,tot=L.reduce((a,x)=>a+x[1],0),H=46,cols=['var(--c3)','var(--c2)','var(--c1)','var(--bad)'];
  let x=8,b='';const pw=w-16;L.forEach((l,i)=>{const lw=Math.max(i===3?3:0,pw*l[1]/tot);b+='<rect x="'+r1(x)+'" y="8" width="'+r1(lw)+'" height="'+H+'" fill="'+cols[i]+'" opacity="0.85" stroke="var(--card)"/>';
    if(lw>70)b+=T(x+lw/2,8+H/2-2,l[0],{fs:11.5,a:'middle',fill:'#fff',w:600})+T(x+lw/2,8+H/2+13,(l[1]>=1?l[1].toFixed(1)+' MB':Math.round(l[1]*1000)+' kB'),{fs:11,a:'middle',fill:'#fff'});x+=lw});
  b+=T(w-8,H+26,'the code: '+Math.round(L[3][1]*1000)+' kB (the sliver at the right end)',{fs:11,a:'end',fill:'var(--bad)'});
  el.innerHTML=SVG(w,H+34,b,'Image layers')}
reg(layers);

// 8. shutdown: four streams and the signal, per variant (stepper over variants)
function shutDraw(i){const el=$('api-shutfig');if(!el||!D.shut)return;const v=D.shut[i];if(!v)return;
  const rows=v.streams.map((q,j)=>({label:'reply '+(j+1)+(q.full?'':' (cut)'),segs:[{ms:q.end,c:q.full?'var(--c1)':'var(--bad)',label:q.tokens+' tokens'}]}));
  rows.push({label:'new message',start:v.new_at,segs:[{ms:Math.max(30,v.new_ms||30),c:v.new_ok?'var(--good)':'var(--bad)',label:v.new_label}]});
  const marks=[{at:v.signal,label:v.how}];if(v.exit)marks.push({at:v.exit,label:'exit '+v.code});
  W.draw(el,'requestTimeline',{rows,marks,max:v.max,totals:false,label:'Shutdown run'});
  const c=$('api-shut-cap');if(c)c.textContent=v.cap;const t=$('api-shut-t');if(t)t.textContent=v.title}
if($('api-shutfig')&&D.shut){const a=RD.anim({card:'api-shut-card',ctl:'api-shut-ctl',n:D.shut.length,draw:shutDraw,list:'sx-api-shut',label:'Shutdown run',ms:5500});RD.onResize(()=>a.redraw())}
})();
