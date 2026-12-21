// ---- Lesson 6's Reading figures: the system, coordinated omission (every read of one minute), the step test, the
// flame graph, load balancing, the cache, Wikipedia's day and the planner. Data: window.L6 (22_js_l6_data.js, written
// by src/lab6/l6_data.py); the world's figures: window.SWWD (world_draw.js). Each chart is sized from its container.
(function(){
if(!window.L6||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L6,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+s+'</text>'};
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const fmt=(v,d)=>W.fmt(v,d);
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const lab=v=>v>=1000?(v/1000)+' s':v+' ms';

// 0. the app with this lesson's wall
function sys(){const el=$('cp-sys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','model'],wall:{at:'app',label:'how much can it take?'},notes:{app:'one copy, one core'}})}
reg(sys);

// 1. coordinated omission: every read of one minute, by when it was due and its latency (log)
let coMode='closed';
function cofig(){const el=$('cp-cofig');if(!el||!D.co)return;const w=wid(el),narrow=w<520,H=narrow?250:300;
  const key={closed:'closed_send',corr:'closed_due',open:'open_due'}[coMode],S=D.co[key];
  const m={l:narrow?44:52,r:10,t:14,b:40},pw=w-m.l-m.r,ph=H-m.t-m.b,lo=1,hi=3000;
  const sx=t=>m.l+pw*Math.max(0,Math.min(60,t))/60,sy=v=>m.t+ph*(1-(Math.log10(Math.max(lo,Math.min(hi,v)))-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo)));
  let b='';D.co.stalls_s.forEach(s=>{b+='<rect x="'+r1(sx(s))+'" y="'+m.t+'" width="'+r1(Math.max(2,sx(s+D.co.stall_ms/1000)-sx(s)))+'" height="'+ph+'" fill="var(--bad)" opacity="0.13"/>'});
  [1,10,100,1000].forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,lab(v),{fs:10.5,a:'end',fill:'var(--mute)'})});
  [0,10,20,30,40,50,60].forEach(t=>{b+=T(sx(t),m.t+ph+15,t,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+31,'when the read was due, seconds into the minute',{fs:11,a:'middle',fill:'var(--mute)'});
  b+=T(12,m.t+ph/2,'latency (log)',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  let dots='';S.points.forEach(p=>{dots+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]))+'" r="'+(p[1]>100?1.9:1.3)+'"/>'});
  b+='<g fill="var(--c1)" opacity="0.55">'+dots+'</g>';
  const y=sy(S.p99);b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--bad)" stroke-width="1.8" stroke-dasharray="5 3"/>'+
    T(m.l+pw-4,y-5,'p99 '+fmt(S.p99,S.p99>=100?0:1)+' ms',{fs:12,a:'end',fill:'var(--bad)',w:700,cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Every read of one minute: latency against when it was due');
  const n=S.points.length;$('cp-co-cap').textContent='Setup: run co, the middle repeat (by p99) of '+({closed:'ten closed-loop users, each read timed from its send',corr:'the same ten users, each read timed from when it was due',open:'the open generator, each read timed from its scheduled arrival'})[coMode]+'; '+fmt(S.n,0)+' reads, of which every read slower than 20 ms and one in four of the rest are drawn. Shaded: the four 1.5 s stalls. Red: this reading\'s p99.'}
if($('cp-co-mode'))RD.seg($('cp-co-mode'),m=>{coMode=m;cofig()});
reg(cofig);

// 2. the step test: offered load against p50 and p99, and achieved against offered
function stfig(){const el=$('cp-stfig');if(!el||!D.step)return;const P=D.step.points;
  W.draw(el,'latencyLoad',{series:[{name:'p99, k6 (even starts)',points:P.map(p=>[p.u,p.p99]),c:'var(--bad)'},{name:'p50, k6',points:P.map(p=>[p.u,p.p50]),c:'var(--c1)'},{name:'p99, random arrivals (lesson 5)',points:D.step.poisson,c:'var(--c4)',dash:'5 3'}],
    yLog:true,xRange:[0.25,1.12],xLabel:'offered load, share of the closed-loop maximum ('+fmt(D.step.capacity,0)+' reads/s)',
    vline:{x:0.8,label:'lesson 5: plan below 80%'},label:'Step test: latency against offered load'})}
reg(stfig);

// 3. the flame graph (icicle drawn bottom-up); a long chain of single framework frames is folded into one box
let flMode='as_is',flHit=[];
const cat=n=>/chatapp\//.test(n)?'app':/(fastapi\/encoders|serialize_response|fastapi\/dependencies|fastapi\/_compat|solve_dependencies)/.test(n)?'fw':'srv';
const COL={app:'var(--c1)',fw:'var(--c2)',srv:'var(--mute)'};
function fold(node){let [n,v,k]=node;k=k||[];let chain=0,cur=node;
  while(cur[2]&&cur[2].length===1&&cur[2][0][1]>=0.97*cur[1]&&cat(cur[2][0][0])==='srv'&&cat(cur[0])==='srv'){cur=cur[2][0];chain++}
  if(chain>=2)return [chain+1+' layers: '+n.split(' ')[0]+' \u2026 '+cur[0].split(' ')[0],v,(cur[2]||[]).map(fold),'srv'];
  return [n,v,k.map(fold),cat(n)]}
function flame(){const el=$('cp-flame');if(!el||!D.flame)return;const F=D.flame[flMode],tot=F.samples,root=fold(F.tree);
  const w=wid(el),narrow=w<520,rh=narrow?17:19;let maxd=0;const boxes=[];
  (function walk(nd,x,d){maxd=Math.max(maxd,d);boxes.push({n:nd[0],v:nd[1],x,d,c:nd[3]});let xx=x;(nd[2]||[]).forEach(k=>{walk(k,xx,d+1);xx+=k[1]})})(root,0,0);
  const H=(maxd+1)*rh+6,sx=v=>v/tot*w;flHit=[];let b='';
  boxes.forEach(bx=>{const x=sx(bx.x),bw=sx(bx.v);if(bw<1)return;const y=H-(bx.d+1)*rh;
    flHit.push({x,y,w:bw,h:rh-1,n:bx.n,v:bx.v});
    b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0.6,bw-0.6))+'" height="'+(rh-1)+'" rx="2" fill="'+COL[bx.c]+'" opacity="'+(bx.c==='srv'?0.32:0.8)+'"/>';
    const label=bx.n.replace(/ \(.*\)$/,'');if(bw>46){const maxc=Math.floor((bw-6)/6.2);b+=T(x+3,y+rh-5,esc(label.length>maxc?label.slice(0,Math.max(1,maxc-1))+'\u2026':label),{fs:narrow?10:11,fill:'var(--ink)'})}});
  el.innerHTML=SVG(w,H,b,'Flame graph of the app saturated by reads');el.dataset.h=H}
function flHover(e){const el=$('cp-flame'),svg=el&&el.querySelector('svg');if(!svg)return;const r=svg.getBoundingClientRect(),sc=r.width/svg.viewBox.baseVal.width;
  const x=(e.clientX-r.left)/sc,y=(e.clientY-r.top)/sc,h=flHit.find(b=>x>=b.x&&x<=b.x+b.w&&y>=b.y&&y<=b.y+b.h);
  if(h)$('cp-fl-hover').textContent=h.n+': '+(100*h.v/D.flame[flMode].samples).toFixed(1)+'% of '+D.flame[flMode].samples.toLocaleString('en-US')+' samples'}
if($('cp-flame')){$('cp-flame').addEventListener('mousemove',flHover);$('cp-flame').addEventListener('click',flHover)}
if($('cp-fl-mode'))RD.seg($('cp-fl-mode'),m=>{flMode=m;flame();$('cp-fl-hover').textContent=m==='as_is'?'Tap or hover a box for its function and share.':'The fix: the encoder\u2019s box (jsonable_encoder, under serialize_response) is gone; the handler encodes the reply itself. '+fmt(D.fix.variant,0)+' reads a second against '+fmt(D.fix.as_is,0)+'.'});
reg(flame);

// 4. load balancing: p99 by policy for each workload
let lbKind='same';
const POL=[['random','Random'],['round_robin','Round robin'],['two_choices','Two choices'],['least_outstanding','Least outstanding']];
function lbfig(){const el=$('cp-lbfig');if(!el||!D.lb)return;const S=D.lb[lbKind];if(!S)return;const w=wid(el),narrow=w<520;
  const rows=POL.map(p=>[p[1],S[p[0]]]),bh=narrow?30:34,m={l:narrow?112:132,r:70,t:8,b:30},H=m.t+rows.length*bh+m.b,pw=w-m.l-m.r;
  const vals=rows.map(r=>r[1].p99.median||r[1].p99),small=vals.filter(v=>v<10000),mx=Math.max(...(small.length?small:vals))*(vals.length>small.length?1.6:1.05),sx=v=>m.l+pw*Math.min(v,mx)/mx;let b='';
  rows.forEach((r,i)=>{const y=m.t+i*bh,v=r[1].p99.median||r[1].p99,v50=r[1].p50?(r[1].p50.median||r[1].p50):null;
    b+=T(m.l-8,y+bh/2+4,r[0],{fs:12,a:'end'});
    b+='<rect x="'+m.l+'" y="'+r1(y+5)+'" width="'+r1(Math.max(1,sx(v)-m.l))+'" height="'+(bh-12)+'" rx="3" fill="var(--c'+(i+1)+')" opacity="0.85"/>';
    if(v50!=null)b+='<line x1="'+r1(sx(v50))+'" x2="'+r1(sx(v50))+'" y1="'+r1(y+3)+'" y2="'+r1(y+bh-5)+'" stroke="var(--ink)" stroke-width="2"/>';
    if(v>mx){b+='<path d="M'+r1(sx(mx)-14)+' '+r1(y+5)+'l8 '+r1((bh-12)/2)+'l-8 '+r1((bh-12)/2)+'" fill="var(--bg)" opacity="0.9"/>';
      b+=T(sx(mx)+5,y+bh/2+4,fmt(v/1000,0)+(narrow?' s':' s, off the scale'),{fs:12,w:600})}
    else b+=T(sx(v)+5,y+bh/2+4,fmt(v,v>=100?0:1)+' ms',{fs:12,w:600})});
  b+=T(m.l+pw/2,H-8,'p99 latency, ms (tick: p50)',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'p99 by balancing policy')}
function lbstrip(){const el=$('cp-lbstrip');if(!el||!D.lb_snaps)return;const w=wid(el),narrow=w<520,rows=[['random','Random'],['least_outstanding','Least outstanding']];
  const rh=narrow?9:11,gap=24,m={l:narrow?8:10,t:18},n=D.lb_snaps.random.length,cw=(w-2*m.l)/n,H=m.t+rows.length*(4*rh+gap)+14;let b='';
  const col=v=>v===0?'var(--soft)':v<=2?'var(--c3)':v<=5?'var(--c5)':v<=10?'var(--c2)':'var(--c4)';
  rows.forEach((r,k)=>{const y0=m.t+k*(4*rh+gap);b+=T(m.l,y0-5,r[1]+(narrow?': reads in flight, copies 1 to 4':': reads in flight at copies 1 to 4 (rows), over 10 s'),{fs:11,fill:'var(--mute)',w:600});
    D.lb_snaps[r[0]].forEach((sn,j)=>{sn.forEach((v,c)=>{b+='<rect x="'+r1(m.l+j*cw)+'" y="'+r1(y0+c*rh)+'" width="'+r1(cw+0.3)+'" height="'+(rh-1)+'" fill="'+col(v)+'"/>'})})});
  const key=[['var(--soft)','idle'],['var(--c3)','1 or 2'],['var(--c5)','3 to 5'],['var(--c2)','6 to 10'],['var(--c4)','more than 10']];let kx=m.l;
  key.forEach(k=>{b+='<rect x="'+r1(kx)+'" y="'+(H-11)+'" width="10" height="10" rx="2" fill="'+k[0]+'"/>';b+=T(kx+14,H-2,k[1],{fs:10.5,fill:'var(--mute)'});kx+=22+k[1].length*(narrow?5.6:6.2)});
  el.innerHTML=SVG(w,H,b,'Reads in flight at each copy over time, random against least outstanding')}
reg(lbstrip);
if($('cp-lb-mode'))RD.seg($('cp-lb-mode'),m=>{lbKind=m;lbfig();const c=$('cp-lb-cap');if(c&&c.dataset[m])c.textContent=c.dataset[m]});
reg(lbfig);

// 5. the cache: hit rate against latency, and the stampede
let caMode='hit';
function cafig(){const el=$('cp-cafig');if(!el||!D.cache)return;const C=D.cache;
  if(caMode==='hit'){W.draw(el,'latencyLoad',{series:[{name:'p99',points:C.hit.map(r=>[r[0],r[3]]),c:'var(--bad)'},{name:'mean',points:C.hit.map(r=>[r[0],r[1]]),c:'var(--c1)'},
      {name:'p50',points:C.hit.map(r=>[r[0],r[2]]),c:'var(--c3)'},{name:'mean predicted from hit and miss costs',points:C.hit.map(r=>[r[0],r[0]*C.hit_cost+(1-r[0])*C.miss_cost]),c:'var(--c1)',dash:'4 3'}],
      xRange:[0,1],yRange:[0,9],xLabel:'hit rate',label:'Hit rate against latency'});
    $('cp-ca-cap').textContent='Setup: run (d), the cache stack, the database read made to cost 5 ms, 4,000 reads one at a time per hit rate, medians of three repeats. The x axis is the hit rate; the dashed line is the weighted-sum prediction of the mean.';return}
  const w=wid(el),narrow=w<520,rows=C.stampede,names={none:'No defence',lock:'Redis lock',singleflight:'Single-flight'};
  const half=narrow?w:(w-20)/2,bh=34,m={l:narrow?92:104,t:26},gh=m.t+rows.length*bh+10,H=(narrow?2*gh:gh)+20;let b='';
  [[1,'database queries',v=>v[1],350],[2,'time until the last answer, ms',v=>v[2],1700]].forEach((col,ci)=>{const x0=narrow?0:ci*(half+20),y0=narrow?ci*gh:0,pw=half-m.l-44;
    b+=T(x0+m.l,y0+16,col[1],{fs:11.5,w:600,fill:'var(--mute)'});
    rows.forEach((r,i)=>{const y=y0+m.t+i*bh,v=col[2](r),bw=Math.max(2,pw*v/col[3]);
      b+=T(x0+m.l-6,y+bh/2+3,names[r[0]],{fs:narrow?10.5:12,a:'end'})+'<rect x="'+r1(x0+m.l)+'" y="'+r1(y+6)+'" width="'+r1(bw)+'" height="'+(bh-14)+'" rx="3" fill="'+(r[0]==='none'?'var(--bad)':'var(--c3)')+'" opacity="0.85"/>'+
        T(x0+m.l+bw+4,y+bh/2+3,fmt(v,0),{fs:12,w:600})})});
  el.innerHTML=SVG(w,H,b,'The stampede: database queries and time with and without a defence');
  $('cp-ca-cap').textContent='Setup: run (d), 300 requests for one conversation at the same instant, its cache entry missing, the database read made to cost 100 ms, the app\u2019s pool 20 connections; medians of three repeats. Queries counted from the app\u2019s own metric.'}
if($('cp-ca-mode'))RD.seg($('cp-ca-mode'),m=>{caMode=m;cafig()});
reg(cafig);

// 6. Wikipedia's average day
function pkfig(){const el=$('cp-pkfig');if(!el||!D.peak)return;const w=wid(el),narrow=w<520,H=narrow?230:270,m={l:40,r:10,t:12,b:56},pw=w-m.l-m.r,ph=H-m.t-m.b;
  const sx=h=>m.l+pw*h/23,sy=v=>m.t+ph*(1-v/2.1);let b='';
  [0,0.5,1,1.5,2].forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="'+(v===1?'var(--mute)':'var(--line)')+'"'+(v===1?' stroke-dasharray="3 3"':'')+'/>'+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:'var(--mute)'})});
  (narrow?[0,6,12,18,23]:[0,3,6,9,12,15,18,21,23]).forEach(h=>{b+=T(sx(h),m.t+ph+15,h+':00',{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+30,'hour of the day (UTC)',{fs:11,a:'middle',fill:'var(--mute)'})+T(11,m.t+ph/2,'over the average',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  const cols={German:'var(--c2)',Japanese:'var(--c4)',English:'var(--c1)'};let lx=m.l;
  ['German','Japanese','English'].forEach(k=>{const s=D.peak[k];b+='<polyline fill="none" stroke="'+cols[k]+'" stroke-width="2.2" points="'+s.map((v,h)=>r1(sx(h))+','+r1(sy(v))).join(' ')+'"/>';
    b+='<line x1="'+lx+'" x2="'+(lx+16)+'" y1="'+(H-10)+'" y2="'+(H-10)+'" stroke="'+cols[k]+'" stroke-width="2.2"/>'+T(lx+20,H-6,k,{fs:10.5,fill:'var(--mute)'});lx+=90});
  el.innerHTML=SVG(w,H,b,'The average day of three Wikipedias')}
reg(pkfig);

// 7. the planner (the same arithmetic as src/lab6/l6_data.py plan())
const PI=D.plan&&D.plan.input;
const SL=[['msgs_day','Messages a day',1e6,1e8,'log',v=>fmt(v/1e6,v<1e7?1:0)+' million'],['peak','Peak factor',1,3,0.01,v=>v.toFixed(2)],
  ['target','Target utilisation',0.4,0.95,0.05,v=>Math.round(v*100)+'%'],['growth','Growth a month',0,0.3,0.01,v=>Math.round(v*100)+'%'],['lead','Lead time, months',0,12,1,v=>v]];
function plan(i){const z=i.zones,avg=i.msgs_day/86400,peak=avg*i.peak,msm=i.cpu_msg_ms+i.reads_per_msg*i.cpu_read_ms,cores=peak*msm/1000,n=Math.ceil(cores/i.target),
  nz=Math.ceil(n*z/(z-1)),graw=peak/i.gpu_rps,g=Math.ceil(graw),gz=Math.ceil(g*z/(z-1)),grow=Math.pow(1+i.growth,i.lead),gzg=Math.ceil(Math.ceil(graw*grow)*z/(z-1)),
  nzg=Math.ceil(Math.ceil(cores*grow/i.target)*z/(z-1)),cg=gz*i.gpu_price,ca=nz*i.vcpu_price,mh=i.msgs_day/24;
  return {avg,peak,cores,n,nz,g,gz,gzg,nzg,grow,cg,ca,cost_msg:(cg+ca)/mh,conns:nz*i.pool}}
function plin(){const el=$('cp-pl-in');if(!el||!PI)return;let h='';SL.forEach(s=>{const v=PI[s[0]],val=s[4]==='log'?Math.log10(v):v,mn=s[4]==='log'?6:s[2],mx=s[4]==='log'?8:s[3],st=s[4]==='log'?0.05:s[4];
  h+='<label>'+s[1]+': <b id="cp-pl-'+s[0]+'-v">'+s[5](v)+'</b><input type="range" id="cp-pl-'+s[0]+'" min="'+mn+'" max="'+mx+'" step="'+st+'" value="'+val+'"></label>'});
  el.innerHTML=h;SL.forEach(s=>$('cp-pl-'+s[0]).addEventListener('input',plfig))}
function plfig(){const el=$('cp-plfig');if(!el||!PI)return;const i=Object.assign({},PI);
  SL.forEach(s=>{const inp=$('cp-pl-'+s[0]);if(!inp)return;let v=+inp.value;if(s[4]==='log')v=Math.round(Math.pow(10,v)/1e5)*1e5;i[s[0]]=v;$('cp-pl-'+s[0]+'-v').textContent=s[5](v)});
  const p=plan(i),w=wid(el),narrow=w<520,rows=[['App copies',p.n,p.nz,p.nzg],['GPUs',p.g,p.gz,p.gzg]],bh=40,m={l:narrow?82:96,r:76,t:10,b:narrow?48:34},H=m.t+rows.length*bh+m.b,pw=w-m.l-m.r;
  const mx=Math.max(...rows.map(r=>Math.max(r[2],r[3])),1),sx=v=>m.l+pw*v/mx;let b='';
  rows.forEach((r,k)=>{const y=m.t+k*bh;b+=T(m.l-8,y+bh/2+4,r[0],{fs:12,a:'end'});
    b+='<rect x="'+m.l+'" y="'+r1(y+8)+'" width="'+r1(Math.max(0,sx(r[3])-m.l))+'" height="'+(bh-16)+'" rx="3" fill="var(--c5)" opacity="0.35"/>';
    b+='<rect x="'+m.l+'" y="'+r1(y+8)+'" width="'+r1(Math.max(0,sx(r[2])-m.l))+'" height="'+(bh-16)+'" rx="3" fill="var(--c'+(k?2:1)+')" opacity="0.4"/>';
    b+='<rect x="'+m.l+'" y="'+r1(y+8)+'" width="'+r1(Math.max(1,sx(r[1])-m.l))+'" height="'+(bh-16)+'" rx="3" fill="var(--c'+(k?2:1)+')" opacity="0.9"/>';
    b+=T(sx(Math.max(r[2],r[3]))+5,y+bh/2+4,r[2]+(r[3]>r[2]?' \u2192 '+r[3]:''),{fs:12,w:600})});
  if(narrow){b+=T(8,H-24,'dark: needed at the target; light: with a zone down;',{fs:10.5,fill:'var(--mute)'});b+=T(8,H-10,'faint: after growth over the lead time',{fs:10.5,fill:'var(--mute)'})}
  else b+=T(m.l,H-10,'dark: needed at the target; light: with a zone down; faint: after growth over the lead time',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'The plan: copies and GPUs');
  $('cp-pl-out').innerHTML='Busy hour: <b>'+fmt(p.peak,0)+'</b> messages a second ('+fmt(p.avg,1)+' on average). App: '+fmt(p.cores,2)+' cores of work, <b>'+p.nz+'</b> copies over three zones, '+p.conns+' database connections'+(p.conns>i.max_conn?' <b style="color:var(--bad)">(over Postgres\u2019s 200)</b>':'')+'. Model: <b>'+p.gz+'</b> GPUs. Fleet <b>$'+fmt(p.cg+p.ca,2)+'</b> an hour, GPUs '+(100*p.cg/(p.cg+p.ca)).toFixed(1)+'%; <b>$'+(p.cost_msg).toFixed(6)+'</b> per message. After '+i.lead+' months of '+Math.round(i.growth*100)+'% growth: '+p.nzg+' copies, '+p.gzg+' GPUs.'}
if($('cp-pl-in')){plin();reg(plfig)}

// summary: the diagram after this lesson
function sum(){const el=$('cp-sumfig');if(!el)return;W.draw(el,'systemDiagram',{blocks:['cache','db','model'],apps:4,hl:['app','cache'],notes:{app:'copies behind a balancer'}})}
reg(sum);
})();
