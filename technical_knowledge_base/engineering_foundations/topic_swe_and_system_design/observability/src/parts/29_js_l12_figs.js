// ---- Lesson 12's Reading figures. Data: window.L12 (22b_js_l12_data.js, written by src/lab/l12_data.py from src/runs/);
// the world's system diagram: window.SWWD. Every figure is sized from its container and redrawn on resize.
(function(){
if(!window.L12||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L12,W=window.SWWD;
const r1=x=>Math.round(x*10)/10,MU='var(--mute)',BAD='var(--bad)',C1='var(--c1)',LN='var(--line)';
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.m?' font-family="ui-monospace,Menlo,Consolas,monospace"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.ar?' marker-end="url(#l12ar)"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.4)+'"':'')+'/>'};
const DEFS='<defs><marker id="l12ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+l+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const PL=(a,sx,sy,c,o)=>{let d='',on=false;a.forEach(p=>{if(p[1]==null){on=false;return}d+=(on?'L':'M')+r1(sx(p[0]))+','+r1(sy(p[1]));on=true});return '<path fill="none" stroke="'+c+'" stroke-width="'+((o||{}).w||2.4)+'" stroke-linejoin="round" d="'+d+'"/>'};
const fmt=ms=>ms>=1000?(ms/1000)+' s':ms+' ms',com=n=>n.toLocaleString('en-US');
const seg=(id,f)=>{const el=$(id);if(!el)return;el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;el.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f(b.dataset.m)})};
const PH=[60,180,270];
const xsec=(sx,y,w,xs)=>xs.map(v=>T(sx(v),y,v,{fs:10.5,a:'middle',fill:MU})).join('')+T(sx(xs[xs.length-1]/2),y+15,'second of the run',{fs:11,a:'middle',fill:MU});

// the system, with the new block
reg(()=>{const el=$('l12-sys');if(!el)return;W.draw(el,'systemDiagram',{width:wid(el),blocks:['db','model','obs'],hl:['obs'],wall:{at:'app',label:'unseen'}})});

// 1. one dot per log line (a single path with round caps: 7,500 dots stay light)
reg(()=>{const el=$('l12-dots');if(!el)return;const w=wid(el),H=310,m={l:50,t:22},pw=w-60,ph=240,sx=v=>m.l+pw*v/270,sy=v=>m.t+ph*(1-Math.log10(Math.max(v,10)/10)/3);
  let b=R(sx(60),m.t,sx(180)-sx(60),ph,BAD,{op:0.08});[10,100,1000,10000].forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),LN)+T(m.l-5,sy(v)+4,fmt(v),{fs:10.5,a:'end',fill:MU})});
  let a='',s='';D.dots.forEach(p=>{const q='M'+r1(sx(p[0]))+','+r1(sy(p[1]))+'h0';if(p[1]>2000)s+=q;else a+=q});
  b+='<path d="'+a+'" stroke="'+C1+'" stroke-width="2.6" stroke-linecap="round" fill="none" opacity="0.55"/><path d="'+s+'" stroke="'+BAD+'" stroke-width="4" stroke-linecap="round" fill="none"/>';
  b+=L(m.l,sy(2000),m.l+pw,sy(2000),BAD,{d:'5 4',w:1.6})+T(m.l+4,sy(2000)-6,'2 s',{fs:11,w:700,fill:BAD,cls:'halo'})+T(sx(120),m.t+13,'fault on',{fs:11.5,a:'middle',w:700,fill:BAD,cls:'halo'})+xsec(sx,m.t+ph+16,w,[0,60,120,180,240]);
  el.innerHTML=SVG(w,H,b,'Each message as a dot: most start within 100 ms all the time; during the fault some take up to several seconds')});

// 2. the counter and its rate across a restart
reg(()=>{const el=$('l12-reset');if(!el)return;const w=wid(el),d=D.reset,H=330,m={l:50},pw=w-60,sx=v=>m.l+pw*v/150,top=Math.ceil(Math.max(...d.raw.map(p=>p[1]||0))/1000)*1000;
  const s1=v=>24+110*(1-v/top),s2=v=>184+100*(1-v/60);let b='';
  [0,top/2,top].forEach(v=>{b+=L(m.l,s1(v),m.l+pw,s1(v),LN)+T(m.l-5,s1(v)+4,com(v),{fs:10.5,a:'end',fill:MU})});[0,25,50].forEach(v=>{b+=L(m.l,s2(v),m.l+pw,s2(v),LN)+T(m.l-5,s2(v)+4,v,{fs:10.5,a:'end',fill:MU})});
  b+=T(m.l,14,'The counter: chats opened so far',{fs:11.5,w:600})+T(m.l,174,'Its rate: chats a second',{fs:11.5,w:600});
  b+=L(sx(70),24,sx(70),284,BAD,{d:'4 4',w:1.4})+T(sx(70)+5,36,'restart',{fs:11,w:700,fill:BAD,cls:'halo'})+PL(d.raw,sx,s1,C1)+PL(d.rate,sx,s2,'var(--good)')+xsec(sx,300,w,[0,30,60,90,120,150]);
  el.innerHTML=SVG(w,H,b,'The counter falls to zero at the restart; its rate stays near 50 a second')});

// 3. p50 and p99 over the run
reg(()=>{const el=$('l12-pct');if(!el)return;const w=wid(el),H=262,m={l:44,t:22},pw=w-56,ph=190,mx=Math.max(4,Math.ceil(Math.max(...D.p99.map(p=>p[1]||0)))),sx=v=>m.l+pw*v/270,sy=v=>m.t+ph*(1-v/mx);
  let b=R(sx(60),m.t,sx(180)-sx(60),ph,BAD,{op:0.08});for(let v=0;v<=mx;v++)b+=L(m.l,sy(v),m.l+pw,sy(v),LN)+T(m.l-5,sy(v)+4,v+' s',{fs:10.5,a:'end',fill:MU});
  b+=PL(D.p99,sx,sy,BAD)+PL(D.p50,sx,sy,C1)+T(sx(120),sy(0)-9,'p50',{fs:12,w:700,a:'middle',fill:C1,cls:'halo'})+T(sx(120),sy(Math.min(mx,D.p99mid))+(-10),'p99',{fs:12,w:700,a:'middle',fill:BAD,cls:'halo'})+T(sx(62),m.t+12,'fault on',{fs:11,w:700,fill:BAD,cls:'halo'})+xsec(sx,m.t+ph+16,w,[0,60,120,180,240]);
  el.innerHTML=SVG(w,H,b,'The p99 rises from milliseconds to seconds while the fault is on; the p50 stays flat')});

// 3b. the buckets and a percentile
let qm='0.99';const bk=()=>{const el=$('l12-bk');if(!el)return;const w=wid(el),B=D.buckets,N=D.bn,m={l:58},pw=w-m.l-52,rh=19,H=B.length*rh+26,mx=Math.max(...B.map(x=>x[2])),rank=qm*N;
  let b=T(4,12,'took',{fs:10.5,fill:MU})+T(m.l+4,12,w<520?'messages (squeezed scale)':'messages (bars on a squeezed scale, so that small counts show)',{fs:10.5,fill:MU}),c=0,mark='';
  B.forEach((x,k)=>{const y=20+k*rh,[lo,hi,n]=x,W2=n?pw*(0.04+0.96*Math.sqrt(n/mx)):0,hit=c<rank&&c+n>=rank;
    b+=T(m.l-6,y+13,hi==null?'over 10 s':(hi>=1?hi+' s':hi*1000+' ms'),{fs:10.5,a:'end',fill:MU})+R(m.l,y+2,W2,rh-5,hit?'var(--acc)':C1,{op:hit?1:0.5,rx:2})+T(m.l+W2+5,y+13,com(n),{fs:10.5,fill:hit?'var(--ink)':MU,w:hit?700:400});
    if(hit){const f=(rank-c)/n;mark=[lo,hi,c,n,f]}c+=n});
  el.innerHTML=SVG(w,H,b,'Messages per bucket');const[lo,hi,cc,n,f]=mark,v=lo+(hi-lo)*f,u=x=>x>=1?(+x.toFixed(2))+' s':(+(x*1000).toFixed(1))+' ms';
  $('l12-bkr').innerHTML='Rank '+qm+' &times; '+com(N)+' = '+com(Math.round(rank*100)/100)+'. '+com(cc)+' messages are in the buckets before; it is number '+com(Math.round((rank-cc)*100)/100)+' of '+com(n)+' in this one, so '+u(lo)+' + '+f.toFixed(2)+' &times; ('+u(hi)+' &minus; '+u(lo)+') = <b>'+u(v)+'</b>. True value from the log: <b>'+u(D.exact[qm]/1000)+'</b>.'};
reg(bk);seg('l12-qmode',m=>{qm=m;bk()});

// 4. the size of /metrics
reg(()=>{const el=$('l12-ser');if(!el)return;const w=wid(el),d=D.ser,H=250,m={l:16,t:26},pw=w-32,ph=170,mx=d[d.length-1].bytes,bw=pw/d.length;let b='';
  d.forEach((x,k)=>{const h=Math.max(1.5,ph*x.bytes/mx),X=m.l+k*bw;b+=R(X+bw*0.18,m.t+ph-h,bw*0.64,h,k>2?BAD:C1,{rx:3})+T(X+bw/2,m.t+ph-h-6,x.label,{fs:11.5,a:'middle',w:700})+T(X+bw/2,m.t+ph+16,com(x.users),{fs:11.5,a:'middle'})});
  b+=L(m.l,m.t+ph,m.l+pw,m.t+ph,MU)+T(w/2,H-10,'users in the label',{fs:11,a:'middle',fill:MU});el.innerHTML=SVG(w,H,b,'The page grows from under a kilobyte to over a hundred megabytes')});

// 5. two traces
const tp=i=>{const el=$('l12-tr');if(!el)return;const w=wid(el),nr=w<470,lab=nr?0:178,rh=nr?31:20;let b='',y=16;
  const one=(tr,title,upto,hot)=>{const m={l:lab+4},pw=w-m.l-54,sx=v=>m.l+pw*v/tr.end;b+=T(2,y,title,{fs:12,w:700});y+=10;
    tr.spans.forEach(s=>{const vis=s.g<=upto,on=hot(s),c=on?(s.long?BAD:'var(--acc)'):s.svc==='model'?'var(--c5)':s.g===1?'var(--c3,var(--mute))':C1,x=sx(s.a),W2=Math.max(2,sx(Math.min(s.a+s.d,tr.end))-x),by=y+(nr?14:4);
      if(vis){b+=T(nr?2:2,y+(nr?11:14),(nr?s.n:s.n.slice(0,29)),{fs:10.5,fill:on?'var(--ink)':MU,w:on?700:400,m:s.sql})+R(x,by,W2,11,c,{rx:2})+T(x+W2+4,by+10,s.lab,{fs:10.5,fill:on?'var(--ink)':MU,w:on?700:400})}y+=rh});
    b+=L(m.l,y+2,m.l+pw,y+2,LN)+T(m.l,y+15,'0',{fs:10.5,fill:MU})+T(m.l+pw,y+15,com(Math.round(tr.end))+' ms: first token',{fs:10.5,a:'end',fill:MU});y+=36};
  one(D.tn,'A normal message',Math.min(i+1,4),s=>i<4&&s.g===i+1);if(i>=4)one(D.ts,'A slow message',4,s=>s.long);else y+=0;
  const H=(D.tn.spans.length*rh+46)+(D.ts.spans.length*rh+46)+8;el.innerHTML=SVG(w,H,b,'The spans of a normal and of a slow message')};
if($('l12-trc')){const an=RD.anim({card:'l12-tcard',ctl:'l12-trc',n:5,draw:tp,ms:4200,label:'Step through the trace',list:'l12-trl'});RD.onResize(()=>an.redraw())}

// 6. the chain
reg(()=>{const el=$('l12-chain');if(!el)return;const w=wid(el),n=w<430,bw=n?(w-24)/2:Math.min(178,(w-90)/2),H=370,xl=6,xr=w-bw-6;
  const box=(x,y,a,c,col)=>R(x,y,bw,46,'var(--card)',{rx:8,s:col||LN})+T(x+bw/2,y+20,a,{fs:12.5,w:700,a:'middle',fill:col&&col!==LN?col:'var(--ink)'})+T(x+bw/2,y+36,c,{fs:10.5,a:'middle',fill:MU});
  const A=C1,cl=xl+bw/2,cr=xr+bw/2;let b=DEFS;
  b+=box(xl,8,'Browser','sends a message')+box(xl,112,'The app','makes the trace ID',A)+box(xr,112,'Model server','reads the header',A)+box(xl,228,'Postgres','has no trace ID')+box((w-bw)/2,316,'Jaeger','one trace of both',A);
  b+=L(cl,56,cl,110,MU,{ar:1,w:1.6})+L(xl+bw,135,xr-2,135,A,{ar:1,w:2.2})+L(cl,160,cl,226,MU,{ar:1,w:1.6})+T(cl+7,190,'UPDATE credits',{fs:10.5,m:1,cls:'halo'});
  b+=T(w/2,n?104:126,'traceparent',{fs:10.5,a:'middle',fill:A,w:700,m:1,cls:'halo'});
  b+='<path d="M'+r1(xl+4)+',158 L'+r1(xl+4)+',222" stroke="none"/>'+'<path fill="none" stroke="'+A+'" stroke-dasharray="4 4" stroke-width="1.4" marker-end="url(#l12ar)" d="M'+r1(cr)+',160 L'+r1(cr)+',200 L'+r1(w-2)+',200 L'+r1(w-2)+',339 L'+r1((w+bw)/2+3)+',339"/><path fill="none" stroke="'+A+'" stroke-dasharray="4 4" stroke-width="1.4" marker-end="url(#l12ar)" d="M'+r1(xl+10)+',160 L'+r1(xl+10)+',200 L2,200 L2,339 L'+r1((w-bw)/2-3)+',339"/>'+T(6,356,'spans',{fs:10.5,fill:A})+T(w-6,356,'spans',{fs:10.5,a:'end',fill:A});
  el.innerHTML=SVG(w,H,b,'The trace ID goes from the app to the model server; Postgres gets no trace ID')});

// after 6. the wait, on one clock: the job's transaction above, our message below; n numbered steps
const wt=i=>{const el=$('l12-wait');if(!el)return;const w=wid(el),d=D.tl,m={l:10},pw=w-20,H=262,end=Math.max(d.ft,d.job[1])+0.35,sx=v=>m.l+pw*(v+0.25)/(end+0.25),O='var(--c5)',jy=52,my=140;
  const no=(x,y,k)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="9" fill="'+(i===k-1?'var(--acc)':'var(--mute)')+'"/>'+T(x,y+4,k,{fs:11,a:'middle',w:700,fill:'var(--bg)'});let b='';
  b+=T(m.l,18,i>=2?'The job credit-topup, process '+d.holder:i>=1?'Process '+d.holder+': who is it?':'Somewhere else in Postgres',{fs:12,w:700,fill:i>=2?O:MU});if(i>=2)b+=T(m.l,34,'connected at '+d.conn,{fs:10.5,fill:MU})+no(w-22,16,3);
  if(i>=3)b+=R(sx(0),jy,sx(d.job[1])-sx(0),24,O,{rx:3,op:0.85})+T(sx(0)+8,jy+16,'one transaction, 100 users',{fs:11,w:700,fill:'var(--bg)'})+no(sx(0)+(sx(d.job[1])-sx(0))*0.86,jy+12,4);
  else b+=R(sx(0),jy,sx(d.job[1])-sx(0),24,'none',{rx:3,s:LN});
  b+=T(m.l,my-22,'Our message, process '+d.waiter,{fs:12,w:700});const to=i>=4?d.got:i>=1?d.due:d.upd+0.25;
  b+=R(sx(d.arr),my,Math.max(3,sx(d.upd)-sx(d.arr)),24,C1)+R(sx(d.upd),my,sx(to)-sx(d.upd),24,BAD,{op:0.8});if(i>=4)b+=R(sx(d.got),my,Math.max(3,sx(d.ft)-sx(d.got)),24,C1);
  b+=T(sx(d.due)+8,my+16,i>=4?(w<430?'waits ':'UPDATE waits ')+(d.got-d.upd).toFixed(1)+' s':'',{fs:11,w:700,fill:'var(--bg)'})+no(sx(d.arr)-(sx(d.arr)>24?12:-2),my+38,1);
  if(i>=1)b+=L(sx(d.due),my-6,sx(d.due),my+30,'var(--ink)',{w:1.6})+no(sx(d.due),my+40,2);
  if(i>=4)b+=L(sx(d.got),jy-4,sx(d.got),my+30,'var(--ink)',{d:'4 3',w:1.6})+no(sx(d.got),my+40,5)+T(sx(d.got)-6,jy+44,'commit: the lock is gone',{fs:11,a:'end',w:700,cls:'halo'});
  b+=L(m.l,206,m.l+pw,206,LN);for(let v=0;v<=end;v++)b+=L(sx(v),206,sx(v),210,MU)+T(sx(v),222,v,{fs:10.5,a:'middle',fill:MU});b+=T(w/2,240,'seconds after '+d.clock,{fs:11,a:'middle',fill:MU});
  el.innerHTML=SVG(w,H,b,'The job\'s transaction and the waiting UPDATE on one time axis: the wait ends when the job commits')};
if($('l12-wc')){const an=RD.anim({card:'l12-wcard',ctl:'l12-wc',n:5,draw:wt,ms:5200,label:'Step through the wait',list:'l12-wl'});RD.onResize(()=>an.redraw())}

// 7. the cost
reg(()=>{const el=$('l12-cost');if(!el)return;const w=wid(el),d=D.cost,m={l:8},pw=w-104,mx=Math.max(...d.flatMap(x=>[...x.p50,...x.p99])),H=d.length*66+8,sx=v=>m.l+pw*v/mx,md=a=>[...a].sort((p,q)=>p-q)[1];let b='';
  d.forEach((x,k)=>{const y=k*66+14;b+=T(m.l,y,x.name,{fs:12,w:600});[['p50',x.p50,C1],['p99',x.p99,'var(--c5)']].forEach((q,j)=>{const yy=y+8+j*20,v=md(q[1]);b+=R(m.l,yy,sx(v)-m.l,14,q[2],{rx:2,op:0.75});q[1].forEach(z=>{b+='<circle cx="'+r1(sx(z))+'" cy="'+(yy+7)+'" r="2.6" fill="var(--ink)"/>'});b+=T(Math.max(sx(Math.max(...q[1])),sx(v))+7,yy+11,q[0]+' '+v.toFixed(2)+' ms',{fs:11})})});
  el.innerHTML=SVG(w,H,b,'p50 and p99 of an opened chat for each way of reporting')});

// 8. burn rates over two windows
let bm='incident';const bf=()=>{const el=$('l12-burnf');if(!el)return;const c=D.rules[bm],w=wid(el),H=270,m={l:46,t:20},pw=w-58,ph=200,X=bm==='incident'||bm==='leak'?200:120,sx=v=>m.l+pw*(v+10)/(X+10),sy=v=>m.t+ph*(1-Math.log10(Math.max(v,0.1)/0.1)/4);
  const win=(t,k)=>c.share/0.001*Math.max(0,Math.min(t,c.minutes)-Math.max(0,t-k))/k,a=[],s=[];let on=null,off=null,b='';for(let t=-10;t<=X;t+=0.25){a.push([t,win(t,60)]);s.push([t,win(t,5)]);const f=win(t,60)>14.4&&win(t,5)>14.4;if(f&&on==null)on=t;if(f)off=t}
  if(on!=null)b+=R(sx(on),m.t,sx(off)-sx(on),ph,BAD,{op:0.13})+T((sx(on)+sx(off))/2,m.t+ph-8,'page',{fs:11.5,a:'middle',w:700,fill:BAD,cls:'halo'});
  [0.1,1,10,100,1000].forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),LN)+T(m.l-5,sy(v)+4,com(v),{fs:10.5,a:'end',fill:MU})});
  b+=PL(s,sx,sy,'var(--c5)')+PL(a,sx,sy,C1)+L(m.l,sy(14.4),m.l+pw,sy(14.4),BAD,{d:'5 4',w:1.6})+T(m.l+pw,sy(14.4)-6,'14.4',{fs:11,a:'end',w:700,fill:BAD,cls:'halo'});
  b+=T(m.l,12,'Burn rate: ',{fs:11.5,w:600})+T(m.l+62,12,'last hour',{fs:11.5,w:700,fill:C1})+T(m.l+122,12,'last 5 minutes',{fs:11.5,w:700,fill:'var(--c5)'});
  for(let v=0;v<=X;v+=30)b+=T(sx(v),m.t+ph+16,v,{fs:10.5,a:'middle',fill:MU});b+=T(m.l+pw/2,m.t+ph+32,'minutes since the trouble began',{fs:11,a:'middle',fill:MU});
  el.innerHTML=SVG(w,H,b,'Burn rate over one hour and over five minutes against the limit of 14.4');
  $('l12-burnr').innerHTML=on==null?(bm==='blip'?'The last 5 minutes jump far above 14.4, the last hour stays below. <b>No page</b>, and it is over anyway.':'Both lines settle at '+(c.share/0.001).toFixed(0)+', below 14.4. <b>No page</b>, however long it lasts.'):'The last 5 minutes react first; the last hour crosses 14.4 after about '+Math.max(1,Math.floor(on))+' minute'+(Math.floor(on)>1?'s':'')+': <b>page</b>. The trouble ends at minute '+c.minutes+', and the page stops about '+Math.max(1,Math.round(off-c.minutes))+' min later.'};
reg(bf);seg('l12-bmode',m=>{bm=m;bf()});
})();
