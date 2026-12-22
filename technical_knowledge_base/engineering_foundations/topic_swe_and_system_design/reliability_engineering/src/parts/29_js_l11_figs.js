// ---- Lesson 11's Reading figures. Data: window.L11 (22b_js_l11_data.js, written by src/lab/l11_data.py from src/runs/);
// the world's figures: window.SWWD. Every figure is sized from its container and redrawn on resize.
(function(){
if(!window.L11||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L11,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+'/>'};
const DEFS='<defs><marker id="l11ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const PL=(a,sx,sy,c,o)=>'<polyline fill="none" stroke="'+c+'" stroke-width="'+((o||{}).w||2.4)+'" stroke-linejoin="round" points="'+a.map((v,k)=>v==null?'':r1(sx(k))+','+r1(sy(v))).join(' ')+'"/>';
// a panel's axes: ticks on y, seconds on x
const axes=(m,pw,ph,sx,sy,yt,xt,yl)=>{let b='';yt.forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,v.toLocaleString('en-US'),{fs:10.5,a:'end',fill:'var(--mute)'})});
  xt.forEach(v=>{b+=T(sx(v),m.t+ph+15,v,{fs:10.5,a:'middle',fill:'var(--mute)'})});return b+T(m.l,m.t-7,yl,{fs:11.5,w:600})};

reg(()=>{const el=$('l11-sys');if(!el)return;const w=wid(el);
  if(w<460){const bw=(w-20)/2,box=(x,y,a,c)=>R(x,y,bw,48,'var(--card)',{rx:8,s:'var(--line)',sw:1.6})+T(x+bw/2,y+21,a,{fs:13,w:700,a:'middle'})+T(x+bw/2,y+37,c,{fs:11,a:'middle',fill:'var(--mute)'});
    const ar=(x1,y1,x2,y2)=>'<line x1="'+r1(x1)+'" y1="'+y1+'" x2="'+r1(x2)+'" y2="'+y2+'" stroke="var(--mute)" stroke-width="1.6" marker-end="url(#l11ar)"/>',c=w/2,q=4+bw/2,z=w-4-bw/2,m=(c+22+z)/2;
    el.innerHTML=SVG(w,248,DEFS+box(c-bw/2,4,'Client','browser or phone')+box(c-bw/2,92,'The app','FastAPI on uvicorn')+box(4,192,'Postgres','the primary database')+box(w-4-bw,192,'Model','streams tokens')+ar(c,54,c,89)+ar(c-22,142,q,189)+ar(c+22,142,z,189)+'<line x1="'+r1(m-7)+'" y1="177" x2="'+r1(m+7)+'" y2="153" stroke="var(--bad)" stroke-width="5" stroke-linecap="round"/>'+T(m+13,157,'slow',{fs:12,w:700,fill:'var(--bad)'}),'Client, app, and behind the app Postgres and the model; the way to the model is slow');return}
  W.draw(el,'systemDiagram',{blocks:['db','model'],wall:{at:'model',label:'slow'}})});

// 1. the cascade: open files, and reads answered
reg(()=>{const el=$('l11-fd');if(!el||!D.sm)return;const w=wid(el),d=D.sm.nothing,H=330,pw=w-58,sx=v=>44+pw*v/80;let b='';
  const m1={l:44,t:24},p1=110,s1=v=>m1.t+p1*(1-v/1200),m2={l:44,t:186},p2=100,s2=v=>m2.t+p2*(1-v/150);
  b+=R(sx(10),m1.t,sx(50)-sx(10),p1,'var(--bad)',{op:0.09})+R(sx(10),m2.t,sx(50)-sx(10),p2,'var(--bad)',{op:0.09});
  b+=axes(m1,pw,p1,sx,s1,[0,500,1000],[],'Open files')+axes(m2,pw,p2,sx,s2,[0,50,100,150],[0,10,20,30,40,50,60,70,80],'Chat histories answered each second');
  b+=L(44,s1(1024),44+pw,s1(1024),'var(--bad)',{d:'5 4',w:1.6})+T(sx(12),s1(1024)-6,'limit: 1,024',{fs:11,w:700,fill:'var(--bad)',cls:'halo'});
  b+=PL(d.fd,sx,s1,'var(--c1)');
  d.reads.forEach((x,k)=>{b+=R(sx(k)+0.5,s2(x[0]),pw/80-1,s2(0)-s2(x[0]),'var(--good)')});
  b+=T(44+pw/2,H-10,'second of the run',{fs:11,a:'middle',fill:'var(--mute)'})+T(sx(30),m1.t+p1-8,'model 20 s late',{fs:11,a:'middle',fill:'var(--bad)',cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Open files climb to 1,024 after the model slows, and reads stop being answered')});

// 2. with and without the timeout
reg(()=>{const el=$('l11-to');if(!el||!D.sm)return;const w=wid(el),H=230,m={l:44,t:26},pw=w-58,ph=150,sx=v=>44+pw*v/80,sy=v=>m.t+ph*(1-v/1200);let b='';
  b+=R(sx(10),m.t,sx(50)-sx(10),ph,'var(--bad)',{op:0.09})+axes(m,pw,ph,sx,sy,[0,500,1000],[0,10,20,30,40,50,60,70,80],'Open files');
  b+=PL(D.sm.nothing.fd,sx,sy,'var(--bad)')+PL(D.sm.deadline.fd,sx,sy,'var(--good)');
  b+=T(sx(79),sy(1024)+18,'no timeout',{fs:12,a:'end',w:700,fill:'var(--bad)',cls:'halo'})+T(sx(79),sy(200)-12,'2 s timeout',{fs:12,a:'end',w:700,fill:'var(--good)',cls:'halo'});
  b+=T(44+pw/2,H-10,'second of the run',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Open files over the run: at the limit without a timeout, low with one')});

// 3. three layers, three tries each
reg(()=>{const el=$('l11-amp');if(!el)return;const w=wid(el),H=292,cx=w/2;let b=DEFS;
  const rows=[['One tap on "send"',1,'var(--c1)'],['Calls to the app',3,'var(--c1)'],['Calls to the gateway',9,'var(--c4)'],['Calls to the model',27,'var(--bad)']];
  const room=w-12,step=room/27,Y=i=>38+i*70;
  const xs=n=>Array.from({length:n},(_,k)=>6+room*(k+0.5)/n);
  for(let i=0;i<3;i++){const a=xs(rows[i][1]),c=xs(rows[i+1][1]);c.forEach((x,k)=>{b+=L(a[Math.floor(k/3)],Y(i)+9,x,Y(i+1)-9,'var(--line)',{w:1.3})})}
  rows.forEach((r,i)=>{xs(r[1]).forEach(x=>{const s=Math.min(16,step-2);b+=R(x-s/2,Y(i)-8,s,16,r[2],{rx:3})});
    b+=T(6,Y(i)-15,r[0],{fs:12,w:600,cls:'halo'})+T(w-6,Y(i)-15,r[1],{fs:15,w:700,a:'end',fill:r[2],cls:'halo'})});
  b+=T(cx,H-8,'each layer makes three tries: 3 × 3 × 3 = 27',{fs:12,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'One tap becomes 3, then 9, then 27 calls')});

// 4. the storm, one policy at a time
const PO=[['no_retries','No retries','Without retries: the line for a connection empties soon after the fault, and all reads are answered again.'],
 ['retries','3 retries','Three retries: the attempts stay far above what the app can finish, long after the fault has gone. Few reads are answered.'],
 ['jitter','+ backoff, jitter','Three retries with backoff and jitter: as many attempts, only spread out. The storm goes on.'],
 ['budget','+ a retry budget','Retries with a budget of 10%: the attempts barely rise, and the app recovers like the one without retries.'],
 ['cap_late','Limit from second 30','Three retries at once; from second 30 the app refuses reads beyond 15 in progress. The storm ends there.']];
let cur='retries';
const drawSt=()=>{const el=$('l11-st');if(!el||!D.st)return;const w=wid(el),d=D.st[cur],H=250,m={l:40,t:26},pw=w-52,ph=168,mx=700,sx=v=>40+pw*v/45,sy=v=>m.t+ph*(1-v/mx);let b='';
  b+=R(sx(10),m.t,sx(15)-sx(10),ph,'var(--bad)',{op:0.12})+axes(m,pw,ph,sx,sy,[0,200,400,600],[0,10,20,30,40],'Each second');
  d.ok.forEach((v,k)=>{b+=R(sx(k)+0.5,sy(v),pw/45-1,sy(0)-sy(v),'var(--good)')});
  b+=L(40,sy(D.cap),40+pw,sy(D.cap),'var(--mute)',{d:'5 4',w:1.4})+T(40+pw-2,sy(D.cap)-6,'most it can finish: '+D.cap,{fs:11,a:'end',fill:'var(--mute)',cls:'halo'});
  b+=PL(d.att,k=>sx(k+0.5),sy,'var(--bad)');
  if(cur==='cap_late')b+=L(sx(30),m.t,sx(30),m.t+ph,'var(--ink)',{d:'3 3'})+T(sx(30)+4,m.t+11,'limit on',{fs:11,w:700});
  b+=T(40+pw/2,H-8,'second of the run',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML='<div class="l11-key"><span><i style="background:var(--bad)"></i>attempts made</span><span><i style="background:var(--good);height:9px"></i>reads answered</span><span><i style="background:color-mix(in srgb,var(--bad) 20%,transparent);height:9px"></i>the fault</span></div>'+SVG(w,H,b,PO.find(p=>p[0]===cur)[2]);
  $('l11-st-cap').textContent=PO.find(p=>p[0]===cur)[2]+' 150 reads a second are asked for; the database is 40 ms late in seconds 10 to 15 only. One of three repeats, the middle one.'};
{const p=$('l11-st-pick');if(p){p.innerHTML=PO.map(x=>'<button type="button" data-p="'+x[0]+'" aria-pressed="'+(x[0]===cur)+'"'+(x[0]===cur?' class="on"':'')+'>'+x[1]+'</button>').join('');
  p.addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;cur=q.dataset.p;p.querySelectorAll('button').forEach(z=>{z.classList.toggle('on',z===q);z.setAttribute('aria-pressed',z===q)});drawSt()})}}
reg(drawSt);

// 5. the breaker's three states
reg(()=>{const el=$('l11-cb');if(!el)return;const w=wid(el),H=290,bw=Math.min(180,w*0.42),bh=66;let b=DEFS;
  const N=[[4,20,'Closed','calls go through','var(--good)'],[w-bw-4,20,'Open','refused at once, 2 s','var(--bad)'],[w/2-bw/2,196,'Half-open','one trial call','var(--c4)']];
  N.forEach(n=>{b+=R(n[0],n[1],bw,bh,'var(--card)',{rx:12,s:n[4],sw:2})+T(n[0]+bw/2,n[1]+28,n[2],{fs:14,a:'middle',w:700,fill:n[4]})+T(n[0]+bw/2,n[1]+47,n[3],{fs:11.5,a:'middle',fill:'var(--mute)'})});
  const A=(x1,y1,x2,y2,c)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="2" marker-end="url(#l11ar)"/>';
  b+=A(4+bw+3,53,w-bw-8,53,'var(--bad)')+T(w/2,w<460?13:44,'5 failures in a row',{fs:11.5,a:'middle',cls:'halo'});
  b+=A(w-bw*0.72,90,w/2+bw*0.18,192,'var(--mute)')+A(w/2+bw*0.42,192,w-bw*0.34,90,'var(--bad)')+A(w/2-bw*0.3,192,bw*0.5,90,'var(--good)');
  const mx=(a,c)=>(a+c)/2;
  b+=T(mx(w-bw*0.72,w/2+bw*0.18)-10,128,'after 2 s',{fs:11.5,a:'end',cls:'halo'})+T(mx(w/2+bw*0.42,w-bw*0.34)+12,158,w<460?'fails':'trial fails',{fs:11.5,fill:'var(--bad)',cls:'halo'})+T(mx(w/2-bw*0.3,bw*0.5)-12,158,w<460?'succeeds':'trial succeeds',{fs:11.5,a:'end',fill:'var(--good)',cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Closed goes to open after five failures, open to half-open after 2 s, half-open to closed or open by one trial')});

// 6. one shared supply, or a wall
reg(()=>{const el=$('l11-bh');if(!el)return;const w=wid(el),H=270,cw=Math.min(150,(w-30)/2),h=180,t=44,x=[w/2-cw-10,w/2+10];let b='';
  const S=(i,name)=>{b+=T(x[i]+cw/2,18,name,{fs:12.5,a:'middle',w:700})+R(x[i],t,cw,h,'var(--soft)',{rx:8,s:'var(--line)'})};
  S(0,'No limit');b+=R(x[0]+3,t+3,cw-6,h-6,'var(--bad)',{rx:6,op:0.75})+T(x[0]+cw/2,t+h/2-4,'waiting',{fs:12,a:'middle',fill:'#fff',w:700})+T(x[0]+cw/2,t+h/2+12,'messages: all',{fs:12,a:'middle',fill:'#fff',w:700});
  b+=T(x[0]+cw/2,t+h+18,'reads: no room',{fs:12,a:'middle',w:700,fill:'var(--bad)'});
  S(1,'A limit per kind');const hm=h*400/1024;b+=R(x[1]+3,t+h-hm,cw-6,hm-3,'var(--c4)',{rx:6,op:0.8})+T(x[1]+cw/2,t+h-hm/2-4,'messages:',{fs:12,a:'middle',fill:'#fff',w:700})+T(x[1]+cw/2,t+h-hm/2+11,'at most 400',{fs:12,a:'middle',fill:'#fff',w:700});
  b+=L(x[1]-5,t+h-hm,x[1]+cw+5,t+h-hm,'var(--ink)',{w:3})+T(x[1]+cw/2,t+(h-hm)/2+4,'free: 624',{fs:12.5,a:'middle',w:700,fill:'var(--good)'});
  b+=T(x[1]+cw/2,t+h+18,'reads: always room',{fs:12,a:'middle',w:700,fill:'var(--good)'})+T(w/2,H-6,'height = the 1,024 files the app may hold open',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Without a limit messages take all open files; with one, reads keep 624')});

// 7. the health check that restarts everything
reg(()=>{const el=$('l11-hc');if(!el||!D.hc)return;const w=wid(el),H=286,pw=w-66,sx=v=>56+pw*v/70,nm={app:'copy 1',app2:'copy 2',app3:'copy 3'};let b='';
  b+=T(56,16,'Copies',{fs:11.5,w:600});
  Object.keys(nm).forEach((c,i)=>{const y=26+i*24;b+=T(50,y+13,nm[c],{fs:11,a:'end',fill:'var(--mute)'})+R(56,y,pw,17,'var(--good)',{op:0.45,rx:3});
    D.hc.down.filter(r=>r.copy===c).forEach(r=>{b+=R(sx(r.at),y,sx(Math.min(70,r.up_again))-sx(r.at),17,'var(--bad)',{rx:3})})});
  const m={l:56,t:130},ph=104,sy=v=>m.t+ph*(1-v/14);
  b+=R(sx(10),22,sx(40)-sx(10),m.t+ph-22,'var(--bad)',{op:0.08})+axes(m,pw,ph,sx,sy,[0,5,10],[0,10,20,30,40,50,60,70],'Chat histories asked for each second');
  D.hc.reads.forEach((x,k)=>{b+=R(sx(k)+0.6,sy(x[0]),pw/70-1.2,sy(0)-sy(x[0]),'var(--good)')+R(sx(k)+0.6,sy(x[0]+x[1]),pw/70-1.2,sy(x[0])-sy(x[0]+x[1]),'var(--bad)')});
  b+=T(56+pw/2,H-8,'second of the run',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML='<div class="l11-key"><span><i style="background:var(--good);height:9px"></i>up, or answered</span><span><i style="background:var(--bad);height:9px"></i>down, or failed</span></div>'+SVG(w,H,b,'All three copies restart together twice while the database is slow, and reads fail meanwhile')});

// 8. what each event takes from the budget
reg(()=>{const el=$('l11-bud');if(!el)return;const w=wid(el),H=236,B=300000,bw=w-12;let b='';
  [['One-hour outage',799200,'266%'],['Bad release, everyone, 10 min',26640,'8.9%'],['Model slow for 40 s',8880,'3.0%'],['Bad release, 5% canary, 10 min',1332,'0.4%']].forEach((r,i)=>{const y=26+i*52,f=r[1]/B;
    b+=T(6,y-7,r[0],{fs:12,w:600})+T(w-6,y-7,r[2],{fs:13,a:'end',w:700,fill:f>1?'var(--bad)':'var(--ink)'})+R(6,y,bw,20,'var(--soft)',{rx:4,s:'var(--line)'})+R(6,y,Math.max(2,bw*Math.min(1,f)),20,f>1?'var(--bad)':'var(--c4)',{rx:3})});
  b+=T(w/2,H-6,'full width = 300,000 failed messages',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Share of the error budget each event takes')});
})();
