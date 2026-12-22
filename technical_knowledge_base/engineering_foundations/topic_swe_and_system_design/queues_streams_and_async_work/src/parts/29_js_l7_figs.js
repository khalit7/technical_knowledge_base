// ---- Lesson 7's Reading figures: the system, the deploy timeline, the claim chart, the crash stepper, the crash counts,
// the retry waves and the backlog. Data: window.L7 (22_js_l7_data.js, written by src/lab/l7_data.py from src/runs/);
// the world's figures: window.SWWD (world_draw.js). Every chart is sized from its container and redrawn on resize.
(function(){
if(!window.L7||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L7,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+'/>'};
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const fmt=(v,d)=>v.toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const med=a=>{const s=[...a].sort((x,y)=>x-y);return s[Math.floor(s.length/2)]};

// 0. the app with this lesson's wall, and the summary's diagram
function sys(){const el=$('l7-sys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','queue','model'],hl:'queue',wall:{at:'model',label:'40 s: too long to wait'},notes:{queue:'a table + workers'}})}
reg(sys);
function sumsys(){const el=$('l7-sumsys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','queue','model'],hl:'queue',notes:{queue:'a table + workers'}})}
reg(sumsys);

// 1. the same report inside a request and as a job, on one time axis (seconds)
function tl(){const el=$('l7-tl');if(!el||!D.inline)return;const w=wid(el),narrow=w<520,H=narrow?250:230;
  const m={l:narrow?8:12,r:12,t:22,b:34},pw=w-m.l-m.r,xmax=45,sx=v=>m.l+pw*v/xmax;const kill=med(D.inline.seconds),need=39.9;
  let b='';const rowH=30,y1=m.t+40,y2=y1+rowH+52;
  [0,10,20,30,40].forEach(v=>{b+=L(sx(v),m.t+10,sx(v),H-m.b,'var(--line)')+T(sx(v),H-m.b+14,v+' s',{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=R(sx(5),m.t+10,sx(35)-sx(5),H-m.b-m.t-10,'var(--bad)',{op:0.07});
  b+=L(sx(5),m.t+6,sx(5),H-m.b,'var(--bad)',{w:1.6,d:'4 3'})+T(sx(5)+4,m.t+4,'deploy: stop signal at 5 s',{fs:11,fill:'var(--bad)',w:600});
  b+=T(sx(35)-4,m.t+20,'30 s drain ends',{fs:10.5,a:'end',fill:'var(--bad)'});
  b+=T(m.l,y1-8,'Inside the request',{fs:12,w:700});
  b+=R(sx(0),y1,sx(need)-sx(0),rowH,'var(--c1)',{op:0.18,rx:4})+R(sx(0),y1,sx(kill)-sx(0),rowH,'var(--c1)',{op:0.75,rx:4});
  b+=T(Math.min(sx(kill)+5,w-4),y1+rowH/2+4,'error at '+kill.toFixed(1)+' s',{fs:11,fill:'var(--bad)',w:700,cls:'halo',a:sx(kill)+90>w?'end':'start'});
  b+=T(sx(1),y1+rowH/2+4,'model writing the report',{fs:11,fill:'#fff'});
  b+=T(m.l,y2-8,'As a job',{fs:12,w:700});
  b+=R(sx(0),y2,Math.max(3,sx(0.4)-sx(0)),rowH*0.4,'var(--good)',{rx:2});
  b+=T(sx(0.8),y2+10,'202 after '+D.inline.enq_p50.toFixed(1)+' ms',{fs:10.5,fill:'var(--good)',w:600});
  b+=R(sx(0),y2+rowH*0.55,sx(need)-sx(0),rowH*0.6,'var(--c2)',{op:0.8,rx:4});
  b+=T(sx(1),y2+rowH*0.55+13,'a worker writes it',{fs:11,fill:'#fff'});
  b+=T(Math.min(w-4,sx(need)+4),y2+rowH*0.55+34,narrow?'stored at 39.9 s':'report stored at 39.9 s',{fs:11,a:'end',fill:'var(--good)',w:700,cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Timeline: a 39.9 s report inside a request fails at the deploy; as a job it finishes')}
reg(tl);

// 2. jobs per second against workers, four ways
function claim(){const el=$('l7-claim');if(!el||!D.claim)return;const w=wid(el),narrow=w<520,H=narrow?280:300;
  const m={l:narrow?34:42,r:narrow?10:158,t:14,b:40},pw=w-m.l-m.r,ph=H-m.t-m.b,ns=[1,2,4,8];
  const top=Math.max(80,Math.ceil(Math.max(...Object.values(D.claim).flat())/20)*20);
  const sx=i=>m.l+pw*i/3,sy=v=>m.t+ph*(1-v/top);let b='';
  for(let v=0;v<=top;v+=20)b+=L(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:'var(--mute)'});
  ns.forEach((n,i)=>{b+=T(sx(i),m.t+ph+15,n,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+31,'worker processes',{fs:11,a:'middle',fill:'var(--mute)'})+T(11,m.t+ph/2,'jobs finished per second',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  const one=D.claim['held.skip'][0];b+='<polyline fill="none" stroke="var(--mute)" stroke-width="1.2" stroke-dasharray="2 3" points="'+ns.map((n,i)=>r1(sx(i))+','+r1(sy(Math.min(top,one*n)))).join(' ')+'"/>';
  b+=T(sx(3)-6,sy(Math.min(top,one*8))+4,'perfect',{fs:10,a:'end',fill:'var(--mute)'});
  const S=[['held.wait','held, FOR UPDATE','var(--bad)',''],['held.skip','held, SKIP LOCKED','var(--good)',''],['lease.wait','lease, FOR UPDATE','var(--c4)','6 4'],['lease.skip','lease, SKIP LOCKED','var(--c1)','6 4']];
  const ends=S.map(s=>D.claim[s[0]][3]);
  S.forEach((s,k)=>{const v=D.claim[s[0]];b+='<polyline fill="none" stroke="'+s[2]+'" stroke-width="2.2"'+(s[3]?' stroke-dasharray="'+s[3]+'"':'')+' points="'+v.map((y,i)=>r1(sx(i))+','+r1(sy(y))).join(' ')+'"/>';
    v.forEach((y,i)=>{b+='<circle cx="'+r1(sx(i))+'" cy="'+r1(sy(y))+'" r="3" fill="'+s[2]+'"/>'})});
  if(!narrow){// labels at the right end, spread so they do not overlap
    const order=S.map((s,k)=>[sy(ends[k]),k]).sort((a,b)=>a[0]-b[0]);let last=-99;
    order.forEach(([y,k])=>{const yy=Math.max(y+4,last+13);last=yy;b+=T(m.l+pw+8,yy,S[k][1]+' '+fmt(ends[k],1),{fs:10.5,fill:S[k][2],w:600})})}
  let HH=H;if(narrow){HH=H+30;S.forEach((s,k)=>{const x=m.l+(k%2)*(pw/2),y=H+(k>1?14:0);b+=R(x,y-7,12,3,s[2])+T(x+16,y-3,s[1],{fs:10,fill:s[2]})})}
  el.innerHTML=SVG(w,HH,b,'Jobs per second against workers for four claim methods')}
reg(claim);

// 3. the crash stepper: one job, two orders
const STEPS=[
 {a:'claims job 7',b:'',row:'running, A, lease 3 s',cr:0,rep:0,cap:'Worker A claims job 7; its lease says it must be done within 3 s.'},
 {a:'acks: marks it done',b:'',row:'done',cr:0,rep:0,cap:'At-most-once: A marks the row done before doing the work.'},
 {a:'crashed',b:'',row:'done',cr:0,rep:0,dead:1,lost:1,cap:'A dies before the work: no credit, no reply, and the row says done. The job is lost, and nothing reports an error.'},
 {a:'does the work',b:'',row:'running, A, lease 3 s',cr:1,rep:1,cap:'At-least-once, the same job: A does the work first; 1 credit spent, 1 reply stored.'},
 {a:'crashed',b:'',row:'running, A, lease 3 s',cr:1,rep:1,dead:1,cap:'A dies before the ack; the row still says running, under its lease.'},
 {a:'crashed',b:'claims job 7',row:'running, B, lease 3 s',cr:1,rep:1,dead:1,cap:'3 s later the lease has run out; worker B claims the abandoned job.'},
 {a:'crashed',b:'works, then acks',row:'done',cr:2,rep:2,dead:1,twice:1,cap:'B does the work again and acks: 2 credits spent, 2 replies. Done twice, but not lost.'}];
function stepDraw(i){const el=$('l7-step');if(!el)return;const s=STEPS[i],w=wid(el),narrow=w<480,bh=50;let b='';
  const bw=narrow?(w-24)/2:Math.min(150,(w-40)/3.2);
  const wa={x:8,y:16},wb={x:8,y:16+bh+26},q=narrow?{x:w-bw-8,y:16}:{x:w/2-bw/2,y:16},fx=narrow?{x:w-bw-8,y:16+bh+26}:{x:w-bw-8,y:16};
  const H=wb.y+bh+44;
  const wk=(p,name,txt,dead)=>R(p.x,p.y,bw,bh,dead?'var(--bad)':'var(--card)',{rx:8,s:dead?'var(--bad)':'var(--line)',op:dead?0.25:1})+T(p.x+bw/2,p.y+19,name,{fs:12,a:'middle',w:700})+T(p.x+bw/2,p.y+37,txt||'idle',{fs:11,a:'middle',fill:dead?'var(--bad)':'var(--mute)',w:dead?700:400});
  const hold=s.row.indexOf(', A,')>0?wa:s.row.indexOf(', B,')>0?wb:null;
  if(hold)b+=L(hold.x+bw,hold.y+bh/2,q.x,q.y+bh/2,'var(--acc)',{w:2,d:hold===wa&&s.dead?'4 3':''})+(narrow?'':T((hold.x+bw+q.x)/2,(hold.y+q.y)/2+bh/2-5,'holds the lease',{fs:10,a:'middle',fill:'var(--acc)'}));
  b+=wk(wa,'Worker A',s.a,s.dead)+wk(wb,'Worker B',s.b,false);
  b+=R(q.x,q.y,bw,bh,'var(--acc2)',{rx:8,s:'var(--acc)'})+T(q.x+bw/2,q.y+19,'jobs: row 7',{fs:12,a:'middle',w:700,fill:'var(--acc)'})+T(q.x+bw/2,q.y+37,s.row,{fs:10.5,a:'middle'});
  const fh=narrow?bh:bh+26;
  b+=R(fx.x,fx.y,bw,fh,'var(--card)',{rx:8,s:'var(--line)'})+T(fx.x+bw/2,fx.y+17,"The job's user",{fs:12,a:'middle',w:700})+T(fx.x+bw/2,fx.y+32,'credits spent: '+s.cr,{fs:11,a:'middle',fill:s.cr>1?'var(--bad)':'var(--ink)',w:s.cr>1?700:400})+T(fx.x+bw/2,fx.y+45,'replies: '+s.rep,{fs:11,a:'middle',fill:s.rep>1?'var(--bad)':'var(--ink)'});
  const res=s.lost?['LOST: never done, no error','var(--bad)']:s.twice?['DONE TWICE: charged twice','var(--bad)']:i<3?(i?['order: ack, then work','var(--mute)']:['one job, two workers','var(--mute)']):['order: work, then ack','var(--mute)'];
  b+=T(w/2,H-10,res[0],{fs:13,a:'middle',w:700,fill:res[1]});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);const c=$('l7-step-cap');if(c)c.textContent='Step '+(i+1)+' of '+STEPS.length+'. '+s.cap}
if($('l7-step')){const an=RD.anim({card:'l7-step-card',ctl:'l7-step-ctl',n:STEPS.length,draw:stepDraw,list:'sx-step',label:'Crash step',ms:4200});RD.onResize(()=>an.redraw())}

// 4. the crash counts: lost and extra charges, three variants, three repeats each, with the expected values
function crash(){const el=$('l7-crash');if(!el||!D.crash)return;const w=wid(el),narrow=w<520,H=260;
  const all=[].concat(...Object.values(D.crash).map(x=>x.lost.concat(x.extra)));const ymax=Math.max(70,Math.ceil(Math.max(...all)/10)*10+10);
  const m={l:narrow?30:38,r:10,t:16,b:narrow?64:52},pw=w-m.l-m.r,ph=H-m.t-m.b,sy=v=>m.t+ph*(1-v/ymax);let b='';
  for(let v=0;v<=ymax;v+=20)b+=L(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:'var(--mute)'});
  const G=[['at_most_once','lost','Ack, then work','jobs lost',50,'var(--bad)'],['at_least_once','extra','Work, then ack','extra charges',52.6,'var(--c4)'],['with_key','extra',narrow?'Work, ack, key':'Work, then ack, key','extra charges',null,'var(--good)']];
  const gw=pw/3;G.forEach((g,k)=>{const v=D.crash[g[0]][g[1]],x0=m.l+gw*k+gw*0.22,bw=gw*0.56,mv=med(v);
    b+=R(x0,sy(mv),bw,sy(0)-sy(mv),g[5],{op:0.8,rx:3});
    v.forEach((y,j)=>{b+='<circle cx="'+r1(x0+bw*(0.25+0.25*j))+'" cy="'+r1(sy(y))+'" r="3" fill="var(--ink)"/>'});
    if(g[4])b+=L(x0-4,sy(g[4]),x0+bw+4,sy(g[4]),'var(--ink)',{w:1.4,d:'4 3'})+T(x0+bw/2,sy(Math.max(g[4],Math.max(...v)))-8,'expected '+g[4],{fs:10,a:'middle',fill:'var(--mute)'});
    b+=T(x0+bw/2,g[4]?sy(0)-6:sy(mv)-6,'median '+fmt(mv),{fs:11,a:'middle',w:700,fill:g[4]?'#fff':g[5]});
    b+=T(x0+bw/2,H-m.b+16,g[2],{fs:narrow?10:11,a:'middle',w:600})+(narrow?T(x0+bw/2,H-m.b+29,g[3],{fs:9.5,a:'middle',fill:'var(--mute)'})+T(x0+bw/2,H-m.b+42,v.join(', '),{fs:9.5,a:'middle',fill:'var(--mute)'}):T(x0+bw/2,H-m.b+30,g[3]+': '+v.join(', '),{fs:10,a:'middle',fill:'var(--mute)'}))});
  el.innerHTML=SVG(w,H,b,'Jobs lost and extra charges in 1,000 jobs with crashes, three repeats')}
reg(crash);

// 5. retry waves: attempts per 0.5 s for the three policies, the outage shaded
function retry(){const el=$('l7-retry-fig');if(!el||!D.retry)return;const w=wid(el),narrow=w<520;const P=[['now','At once','var(--bad)'],['backoff','Backoff, no jitter','var(--c4)'],['jitter','Full jitter','var(--c1)'],['equal','Equal jitter','var(--good)']].filter(p=>D.retry[p[0]]);
  const ph=narrow?62:70,gap=32,m={l:narrow?34:42,r:10,t:8,b:24},pw=w-m.l-m.r,xmax=40,nb=xmax*2,sx=v=>m.l+pw*v/xmax;let b='';
  const H=m.t+P.length*(ph+gap)+m.b;
  P.forEach((p,k)=>{const y0=m.t+k*(ph+gap)+16,d=D.retry[p[0]],per=d.per_half_s.slice(0,nb),mx=Math.max(4,...per),ys=v=>y0+ph*(1-v/mx);
    b+=R(sx(0),y0,sx(10)-sx(0),ph,'var(--bad)',{op:0.08});
    b+=T(m.l,y0-5,p[1]+': '+fmt(d.attempts)+' attempts, '+fmt(d.dead)+' of 200 dead',{fs:11.5,w:700,fill:p[2]});
    per.forEach((n,i)=>{if(n)b+=R(sx(i*0.5)+0.3,ys(n),Math.max(1,pw/nb-0.8),y0+ph-ys(n),p[2],{op:0.85})});
    b+=L(m.l,y0+ph,m.l+pw,y0+ph,'var(--mute)')+T(m.l-4,ys(mx)+8,fmt(mx),{fs:9.5,a:'end',fill:'var(--mute)'})+T(m.l-4,y0+ph,'0',{fs:9.5,a:'end',fill:'var(--mute)'});
    if(k===0)b+=T(sx(10)+3,y0+11,'model back at 10 s',{fs:10,fill:'var(--mute)'})});
  const yb=m.t+(P.length-1)*(ph+gap)+16+ph;[0,10,20,30,40].forEach(v=>{b+=T(sx(v),yb+14,v+' s',{fs:10.5,a:v===40?'end':'middle',fill:'var(--mute)'})});
  el.innerHTML=SVG(w,H,b,'Attempts per half second under three retry policies during a 10 s outage')}
reg(retry);

// 6. the backlog: depth and age of the oldest job over time, three scenarios
const BKCAP={burst:'Setup: jobs arrive at random, 25 a second, then 50 a second from 30 to 60 s (shaded), then 25 again; 4 workers, capacity about @CAP4@ a second. Top: jobs waiting (the depth); bottom: the age of the oldest waiting job. One repeat of three (the middle one by peak depth), sampled every 0.5 s.',
 slow_model:'Setup: jobs arrive at random, 25 a second throughout; from 30 to 50 s (shaded) the model stub is 10 times slower, so the 4 workers finish only about @S_TP@ a second. For a similar depth the oldest job is older than in the burst: its age is about the depth divided by the rate those jobs arrived, 25 a second here against 50. One repeat of three, sampled every 0.5 s.',
 bounded:'Setup: the burst again (50 a second from 30 to 60 s, shaded), but the producer refuses a job while 150 are waiting. The depth stops at the bound and the age stays bounded; a refused job is told at once to try later. One repeat of three, sampled every 0.5 s.'};
let bkMode='burst';
function bk(){const el=$('l7-bk');if(!el||!D.backlog)return;const d=D.backlog[bkMode];if(!d)return;const w=wid(el),narrow=w<520;
  const m={l:narrow?36:44,r:10,t:10,b:30},ph=narrow?92:105,gap=30,H=m.t+2*ph+gap+m.b+14,pw=w-m.l-m.r,xmax=130,sx=v=>m.l+pw*v/xmax;let b='';
  const dmax=Math.max(...Object.values(D.backlog).map(x=>Math.max(...x.depth))),amax=Math.max(...Object.values(D.backlog).map(x=>Math.max(...x.age)));
  const nice=v=>{const p=Math.pow(10,Math.floor(Math.log10(v))),f=v/p;return (f<=2?2:f<=5?5:10)*p};const dt=nice(dmax),at=nice(amax);
  const sh=bkMode==='slow_model'?[30,50]:[30,60];
  [[0,'jobs waiting (the depth)',d.depth,dt,'var(--c1)'],[1,'age of the oldest waiting job, s',d.age,at,'var(--bad)']].forEach(([k,lab,ys,top,c])=>{const y0=m.t+14+k*(ph+gap),sy=v=>y0+ph*(1-v/top);
    b+=R(sx(sh[0]),y0,sx(sh[1])-sx(sh[0]),ph,'var(--c4)',{op:0.1});
    [0,top/2,top].forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,fmt(v,top<10?1:0),{fs:10,a:'end',fill:'var(--mute)'})});
    b+=T(m.l,y0-4,lab,{fs:11.5,w:700,fill:c});
    b+='<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+d.t.map((t,i)=>r1(sx(t))+','+r1(sy(ys[i]))).join(' ')+'"/>';
    if(k===0&&bkMode==='bounded')b+=L(m.l,sy(150),m.l+pw,sy(150),'var(--bad)',{d:'5 3',w:1.3})+T(m.l+pw-4,sy(150)-4,'bound: 150',{fs:10,a:'end',fill:'var(--bad)'});
    const im=ys.indexOf(Math.max(...ys));b+=T(Math.min(sx(d.t[im])+5,m.l+pw-70),Math.max(y0+12,sy(ys[im])+4),'peak '+fmt(ys[im],k?1:0),{fs:10.5,fill:c,w:600,cls:'halo'})});
  const yb=m.t+14+2*ph+gap;[0,30,60,90,120].forEach(v=>{b+=T(sx(v),yb+14,v+' s',{fs:10.5,a:'middle',fill:'var(--mute)'})});
  el.innerHTML=SVG(w,H,b,'Depth and age of the oldest job over time');const c=$('l7-bk-cap');if(c)c.textContent=(BKCAP[bkMode]||'')+(bkMode==='bounded'?' Refused in this repeat: '+fmt(d.refused)+'.':'')}
reg(bk);
if($('l7-bk-modes'))RD.seg($('l7-bk-modes'),m=>{bkMode=m;bk()});
})();
