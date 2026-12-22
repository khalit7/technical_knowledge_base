// ---- Lesson 10's Reading figures. Data: window.L10 (22_js_l10_data.js, from src/runs/l10_calc.json); the world's figures: window.SWWD.
// Every figure is sized from its container and redrawn on resize. ----
(function(){
if(!window.L10||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L10,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+'/>'};
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const fmt=(v,d)=>v.toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const med=a=>{const s=[...a].sort((x,y)=>x-y);return s[Math.floor(s.length/2)]};


// a box with a title and lines under it; an arrow; a stepper's frame
const DEFS='<defs><marker id="l10ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const BX=(x,y,w,h,title,lines,o)=>{o=o||{};let b=R(x,y,w,h,o.dead?'var(--bad)':o.f||'var(--card)',{rx:8,s:o.dead?'var(--bad)':o.c||'var(--line)',sw:o.c?1.8:1.2,op:o.dead?0.2:0});
  b=b.replace(' opacity="0"','');b+=T(x+w/2,y+18,title,{fs:12,a:'middle',w:700,fill:o.tc||'var(--ink)'});
  (lines||[]).forEach((l,i)=>{const p=Array.isArray(l)?l:[l];b+=T(x+w/2,y+35+i*15,p[0],{fs:11,a:'middle',fill:p[1]||'var(--mute)',w:p[2]||400})});return b};
const AR=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--mute)')+'" stroke-width="'+(o.w||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+' marker-end="url(#l10ar)"/>'};
const cap=(id,i,n,s)=>{const c=$(id);if(c)c.textContent='Step '+(i+1)+' of '+n+'. '+s};
const stepper=(k,n,draw,label,ms)=>{if(!$('l10-'+k))return;const an=RD.anim({card:'l10-'+k+'-card',ctl:'l10-'+k+'-ctl',n:n,draw:draw,list:'sx-'+k,label:label,ms:ms||4600});RD.onResize(()=>an.redraw())};

// 0. the app with this lesson's block, and the summary's diagram
reg(()=>{const el=$('l10-sys');if(el)W.draw(el,'systemDiagram',{blocks:['db','replica','coord'],hl:'coord',wall:{at:'replica',label:'who leads?'}})});
reg(()=>{const el=$('l10-sumsys');if(el)W.draw(el,'systemDiagram',{blocks:['db','replica','queue','stream','coord'],hl:'coord',notes:{queue:'a table + workers'}})});
const MC=['var(--c1)','var(--c4)','var(--good)','var(--bad)'];

// 1. range and hash. The hash row is user 1..12 mod 3 by the hash of lab/l10_printed.py
const HM=[0,0,0,0,0,0,0,0,0,0,0,0];for(let i=1;i<=8;i++)HM[i-1]=D.mod.mod3['user '+i];[9,10,11,12].forEach(i=>HM[i-1]=D.mod.more[i]);
const RG=i=>i<=3?0:i<=6?1:2;
const SH=[
 {n:8,cap:'One Postgres holds users 1 to 8; three machines wait.'},
 {n:8,by:'r',hl:[4,5,6],cap:'By range: users 1 to 3, 4 to 6, 7 and up. The outlined users 4 to 6 are together on machine 2.'},
 {n:12,by:'r',hl:[9,10,11,12],cap:'By range, later: users 9 to 12 are new (outlined), and all of them are on machine 3.'},
 {n:12,by:'h',hl:[9,10,11,12],cap:'By hash: the remainder picks the machine, and the new users are spread out.'},
 {n:12,by:'h',hl:[9,10,11],cap:'By hash: users 9 to 11 (outlined) are on three machines, so asking for them means asking all three.'}];
stepper('sh',SH.length,i=>{const el=$('l10-sh'),s=SH[i],w=wid(el),H=236,g=8,bw=(w-8-2*g)/3,c=Math.min(34,(bw-14)/3-4);let b='';
  const chip=(x,y,u,m)=>{const on=(s.hl||[]).indexOf(u)>=0;return R(x,y,c,24,m==null?'var(--mute)':MC[m],{rx:5,s:on?'var(--ink)':'',sw:2.4})+T(x+c/2,y+16,u,{fs:12,a:'middle',w:700,fill:'#fff'})};
  if(!s.by){b+=BX(w/2-90,6,180,104,'One Postgres',[]);for(let u=1;u<=8;u++){const k=(u-1)%4,r=Math.floor((u-1)/4);b+=chip(w/2-2*(c+5)+k*(c+5)+2,38+r*31,u,null)}}
  else b+=T(w/2,22,s.by==='r'?'By range: 1-3, 4-6, 7 and up':'By hash: hash(user) mod 3',{fs:13,a:'middle',w:700})+T(w/2,42,'users '+(s.n===8?'1 to 8':'1 to 12, of which 9 to 12 are new'),{fs:11.5,a:'middle',fill:'var(--mute)'});
  const y0=s.by?64:128,bh=s.by?160:60;
  for(let m=0;m<3;m++){const x=4+m*(bw+g);b+=BX(x,y0,bw,bh,'Machine '+(m+1),s.by?[]:['empty'],{c:s.by?MC[m]:''});
    if(s.by){let k=0;for(let u=1;u<=s.n;u++){const mm=s.by==='r'?RG(u):HM[u-1];if(mm!==m)continue;b+=chip(x+(bw-3*(c+4)+4)/2+(k%3)*(c+4),y0+32+Math.floor(k/3)*31,u,m);k++}
      b+=T(x+bw/2,y0+bh-8,k+' user'+(k===1?'':'s'),{fs:11,a:'middle',fill:'var(--mute)'})}}
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-sh-cap',i,SH.length,s.cap)},'Sharding step');

// 2. the small circle of 100 places
const RS=[
 {cap:'A circle of 100 places. Machine 1 is at 4, machine 2 at 23, machine 3 at 36.'},
 {u:1,cap:'The eight users, each at the place its hash gives.'},
 {u:1,o:3,cap:'Each user takes the colour of the next machine clockwise.'},
 {u:1,o:3,n:1,cap:'Machine 4 lands at 68 and takes the thick stretch, 37 to 68.'},
 {u:1,o:4,n:1,mv:1,cap:'Users 3 and 4 were on that stretch: they move to machine 4 (outlined). The other six stay.'}];
stepper('rg',RS.length,i=>{const el=$('l10-rg'),s=RS[i],w=wid(el),H=Math.min(330,Math.max(290,w*0.72)),cx=w/2,cy=H/2,r=Math.min(H/2-46,w/2-94);let b='';
  const A=p=>p/100*2*Math.PI-Math.PI/2,P=(p,q)=>[cx+q*Math.cos(A(p)),cy+q*Math.sin(A(p))];
  const arc=(a,z,c,sw,op)=>{const p=P(a,r),q=P(z,r);return '<path d="M'+r1(p[0])+' '+r1(p[1])+'A'+r1(r)+' '+r1(r)+' 0 '+((z-a)>50?1:0)+' 1 '+r1(q[0])+' '+r1(q[1])+'" fill="none" stroke="'+c+'" stroke-width="'+sw+'"'+(op?' opacity="'+op+'"':'')+'/>'};
  b+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(r)+'" fill="none" stroke="var(--line)" stroke-width="8"/>';
  if(s.o){b+=arc(4,23,MC[1],8,.55)+arc(23,36,MC[2],8,.55);b+=s.n?arc(68,104,MC[0],8,.55)+arc(36,68,MC[3],13,.8):arc(36,104,MC[0],8,.55)}
  if(r>95)[0,25,50,75].forEach(p=>{const q=P(p,r-42);b+=T(q[0],q[1]+4,p,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(cx,cy-2,'clockwise',{fs:11.5,a:'middle',fill:'var(--mute)'})+T(cx,cy+12,'0 to 99',{fs:11.5,a:'middle',fill:'var(--mute)'});
  if(s.u)for(let k=1;k<=8;k++){const n='user '+k,p=D.ring.users[n],o=s.o?D.ring[s.o===4?'after':'before'][n]:null,m=o?+o.slice(3)-1:null,q=P(p,r-17),mv=s.mv&&D.ring.moved.indexOf(n)>=0;
    b+='<circle cx="'+r1(q[0])+'" cy="'+r1(q[1])+'" r="10.5" fill="'+(m==null?'var(--mute)':MC[m])+'" stroke="'+(mv?'var(--ink)':'var(--card)')+'" stroke-width="'+(mv?3:1.5)+'"/>'+T(q[0],q[1]+4,k,{fs:11.5,a:'middle',w:700,fill:'#fff'})}
  for(let m=1;m<=(s.n?4:3);m++){const p=D.ring.machines['db-'+m],q=P(p,r),z=P(p,r+22),x=Math.cos(A(p));
    b+='<rect x="'+r1(q[0]-7)+'" y="'+r1(q[1]-7)+'" width="14" height="14" rx="2" fill="'+MC[m-1]+'" stroke="var(--ink)" stroke-width="1.6"/>'+T(z[0],z[1]+4,'machine '+m,{fs:12,w:700,fill:MC[m-1],a:x>0.2?'start':x<-0.2?'end':'middle',cls:'halo'})}
  b+=T(6,H-8,'square: a machine; round: a user',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-rg-cap',i,RS.length,s.cap)},'Circle step');

// 3 to 5. one history on two or three lines: servers down the side, time to the right
const AXN=(w,rows,H,y0,gap)=>{let b='';rows.forEach((r,k)=>{const y=y0+k*gap;b+=T(4,y-7,r,{fs:12,w:700})+L(4,y,w-6,y,'var(--line)',{w:2})});b+=T(w-6,H-6,'time',{fs:11,a:'end',fill:'var(--mute)'})+AR(w-70,H-10,w-36,H-10,'var(--mute)',{w:1.4});return b};
const DOT=(x,y,c,o)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+((o&&o.r)||7)+'" fill="'+c+'" stroke="var(--card)" stroke-width="2"/>';
const SK=[
 {cap:'Two servers. Server 2 shows the true time; server 1 is 120 ms ahead.'},
 {a:1,cap:'True time 0 ms: Ana writes "Lisbon trip" on server 1, stamped 120.'},
 {a:1,m:1,cap:'True time 20 ms: server 2 has the write, and Ben sees it.'},
 {a:1,m:1,b:1,cap:'True time 50 ms: Ben writes "Porto trip" on server 2, stamped 50.'},
 {a:1,m:1,b:1,e:1,cap:'The later stamp wins on both servers: 120 beats 50, and "Lisbon trip" stays.'}];
stepper('sk',SK.length,i=>{const el=$('l10-sk'),s=SK[i],w=wid(el),H=232,y1=62,y2=146,x0=w<430?96:110,X=t=>x0+(w-x0-70)*t/100;let b=DEFS;
  [['Server 1','120 ms ahead',y1],['Server 2','right',y2]].forEach(r=>{b+=T(4,r[2]-4,r[0],{fs:12.5,w:700})+T(4,r[2]+11,r[1],{fs:11,fill:r[1]==='right'?'var(--mute)':'var(--bad)'})+L(x0-14,r[2],w-6,r[2],'var(--line)',{w:2})});
  b+=L(X(0),H-30,X(100),H-30,'var(--line)');[0,20,50,100].forEach(t=>{b+=L(X(t),H-33,X(t),H-27,'var(--mute)')+T(X(t),H-14,t,{fs:10.5,a:'middle',fill:'var(--mute)'})});b+=T(4,H-26,'true time (ms)',{fs:10.5,fill:'var(--mute)'});
  if(s.m)b+=AR(X(0)+3,y1+8,X(20)-2,y2-9,'var(--c1)');
  if(s.a)b+=DOT(X(0),y1,'var(--c1)')+T(X(0)-6,y1-28,'Lisbon trip',{fs:12.5,w:700,fill:'var(--c1)'})+T(X(0)-6,y1-13,'stamp 120',{fs:12,w:700});
  if(s.b)b+=DOT(X(50),y2,'var(--c4)')+T(X(50)-6,y2+20,'Porto trip',{fs:12.5,w:700,fill:'var(--c4)'})+T(X(50)-6,y2+35,'stamp 50',{fs:12,w:700});
  if(s.e)[y1,y2].forEach(y=>{b+=R(w-92,y-16,86,32,'var(--card)',{rx:6,s:'var(--bad)',sw:1.6})+T(w-49,y-2,'keeps',{fs:10.5,a:'middle',fill:'var(--mute)'})+T(w-49,y+12,'Lisbon trip',{fs:11.5,a:'middle',w:700,fill:'var(--bad)'})});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-sk-cap',i,SK.length,s.cap)},'Clock skew step');

// 4 and 5 share the history: Ana on server 1, Ben on server 2 (having seen it), Cy alone on server 3
const EV={ana:[0,.06],s2_gets_ana:[1,.27],ben:[1,.52],s1_gets_ben:[0,.76],cy:[2,.4]};
const hist=(id,frames,val,capid,label)=>stepper(id,frames.length,i=>{const el=$('l10-'+id),s=frames[i],w=wid(el),H=272,y=k=>58+k*76,x0=76,X=f=>x0+(w-x0-34)*f;let b=DEFS;
  ['Server 1','Server 2','Server 3'].forEach((r,k)=>{b+=T(4,y(k)+4,r,{fs:12.5,w:700})+L(x0-8,y(k),w-6,y(k),'var(--line)',{w:2})});
  const has=e=>s.e.indexOf(e)>=0,col={ana:'var(--c1)',s2_gets_ana:'var(--mute)',ben:'var(--c4)',s1_gets_ben:'var(--mute)',cy:'var(--good)'},nm={ana:'Ana: Lisbon trip',ben:'Ben: Porto trip',cy:'Cy: Rome trip',s2_gets_ana:w<560?'':'arrives',s1_gets_ben:w<560?'':'arrives'};
  if(has('s2_gets_ana'))b+=AR(X(EV.ana[1])+4,y(0)+8,X(EV.s2_gets_ana[1])-3,y(1)-9,'var(--c1)');
  if(has('s1_gets_ben'))b+=AR(X(EV.ben[1])+4,y(1)-8,X(EV.s1_gets_ben[1])-3,y(0)+9,'var(--c4)');
  s.e.forEach(e=>{const q=EV[e],x=X(q[1]),yy=y(q[0]),v=val(e),fresh=s.e[s.e.length-1]===e;b+=DOT(x,yy,col[e],{r:fresh?9:7})+T(x,yy+25,v,{fs:14,a:'middle',w:700,cls:'halo'});
    const ar=nm[e]==='arrives';b+=T(e==='ana'?x-10:ar?x+13:e==='ben'?x+10:x,yy-(ar?10:15),nm[e],{fs:11.5,a:e==='ana'||ar?'start':e==='ben'?'end':'middle',w:600,fill:col[e],cls:'halo'})});
  if(s.cmp)b+=T(w/2,H-6,s.cmp,{fs:12.5,a:'middle',w:700,fill:'var(--bad)'});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-'+id+'-cap',i,frames.length,s.cap)},label);
hist('lc',[
 {e:[],cap:'Three servers; every counter is at 0.'},
 {e:['ana'],cap:'Ana\'s rename: server 1 goes from 0 to 1.'},
 {e:['ana','s2_gets_ana'],cap:'The arrival at server 2: larger of 0 and 1, plus one, is 2.'},
 {e:['ana','s2_gets_ana','ben'],cap:'Ben\'s rename: server 2 goes from 2 to 3.'},
 {e:['ana','s2_gets_ana','ben','s1_gets_ben'],cap:'The arrival at server 1: larger of 1 and 3, plus one, is 4.'},
 {e:['ana','s2_gets_ana','ben','s1_gets_ben','cy'],cmp:'1 is smaller than 3, but Cy did not come before Ben',cap:'Cy\'s rename: server 3 goes from 0 to 1. No arrow joins it to the others.'}],e=>String(D.lamport[e]),0,'Lamport clock step');
hist('vc',[
 {e:[],cap:'Every server starts with [0, 0, 0]: nothing heard of.'},
 {e:['ana'],cap:'Ana\'s rename: one event of server 1.'},
 {e:['ana','s2_gets_ana'],cap:'Server 2 takes over the 1 and counts the arrival in its own place.'},
 {e:['ana','s2_gets_ana','ben'],cap:'Ben\'s rename adds one in server 2\'s place.'},
 {e:['ana','s2_gets_ana','ben','cy'],cmp:'[1, 2, 0] and [0, 0, 1]: each is larger somewhere',cap:'Cy\'s rename: he has heard of nobody. Ben\'s and Cy\'s are concurrent.'}],e=>'['+D.vector[e].join(', ')+']',0,'Vector clock step');

// 6. cuts and majorities
const MJ=[
 {n:2,cut:1,g:[0,1],t:['1 of 2','1 of 2'],cap:'Two machines, cut apart: each side has one of two, so neither may go on.'},
 {n:3,cut:2,g:[0,0,1],t:['2 of 3: goes on','1 of 3: stops'],cap:'Three machines, cut apart: two on one side, one on the other.'},
 {n:3,ov:1,cap:'Two majorities, 1 and 2, and 2 and 3. They share machine 2; any two of them share one.'},
 {n:3,ov:1,vote:1,cap:'Machine 2 has one vote. It went to machine 1, so machine 3 stays at one vote.'},
 {n:3,dead:[0,1],cap:'Two of three are silent. The third cannot tell why, so it stops.'}];
stepper('mj',MJ.length,i=>{const el=$('l10-mj'),s=MJ[i],w=wid(el),H=236,n=s.n,bw=Math.min(118,(w-60)/3),gp=(w-n*bw)/(n+1),X=k=>gp+k*(bw+gp),y=78;let b=DEFS;
  if(s.cut){const xc=(X(s.cut-1)+bw+X(s.cut))/2;for(let k=0;k<n-1;k++)if(k+1!==s.cut)b+=L(X(k)+bw,y+28,X(k+1),y+28,'var(--good)',{w:3});b+=L(xc,16,xc,H-46,'var(--bad)',{w:3,d:'7 5'})+T(xc,H-30,'network cut',{fs:11.5,a:'middle',w:700,fill:'var(--bad)'});
    const c1=(X(0)+X(s.cut-1)+bw)/2,c2=(X(s.cut)+X(n-1)+bw)/2,ok=n===3;b+=T(c1,y+88,s.t[0],{fs:13,a:'middle',w:700,fill:ok?'var(--good)':'var(--bad)'})+T(c2,y+88,s.t[1],{fs:13,a:'middle',w:700,fill:'var(--bad)'})}
  if(s.ov){b+='<rect x="'+r1(X(0)-9)+'" y="'+(y-22)+'" width="'+r1(X(1)+bw-X(0)+18)+'" height="100" rx="14" fill="none" stroke="var(--c1)" stroke-width="2.4"/>'+'<rect x="'+r1(X(1)-9)+'" y="'+(y-14)+'" width="'+r1(X(2)+bw-X(1)+18)+'" height="100" rx="14" fill="none" stroke="var(--c4)" stroke-width="2.4"/>'+T(X(0)-8,y-30,'majority of 1 and 2',{fs:12,w:700,fill:'var(--c1)'})+T(X(2)+bw+8,y+104,'majority of 2 and 3',{fs:12,w:700,a:'end',fill:'var(--c4)'})}
  for(let k=0;k<n;k++){const d=s.dead&&s.dead.indexOf(k)>=0,mid=s.ov&&k===1;b+=BX(X(k),y,bw,56,'Machine '+(k+1),[d?['silent','var(--bad)',700]:s.dead?['1 of 3: stops','var(--bad)',700]:s.vote?[k===0?'2 votes: leads':k===1?'voted for 1':'1 vote',k===0?'var(--good)':k===2?'var(--bad)':'var(--ink)',700]:mid?['in both','var(--ink)',700]:['up','var(--mute)']],{dead:d,c:mid?'var(--ink)':''})}
  if(s.vote)b+=AR(X(1)-1,y+44,X(0)+bw+3,y+44,'var(--good)');
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-mj-cap',i,MJ.length,s.cap)},'Majority step');

// 7. an election. f: how much of each timer is left; r: role; t: term
const TRI=(w)=>{const bw=Math.min(136,w*0.3);return {bw,P:[[w/2-bw/2,8],[6,150],[w-bw-6,150]]}};
const EL=[
 {t:[1,1,1],r:['leader','follower','follower'],f:[null,.85,.7],hb:[0,1,2],cap:'Machine 1 leads in term 1. Its heartbeats keep both timers full.'},
 {t:[1,1,1],r:['thinks it leads','follower','follower'],f:[null,.42,.16],cut:1,cap:'Machine 1 is cut off. Without heartbeats both timers run down; machine 3\'s is shorter.'},
 {t:[1,1,2],cut:1,r:['thinks it leads','follower','asks for votes'],f:[null,.26,0],ask:1,v:[0,0,1],cap:'Machine 3\'s timer ran out: term 2, one vote (its own), and it asks the others.'},
 {t:[1,2,2],cut:1,r:['thinks it leads','follower','leader'],f:[null,.9,null],hb:[2,1],v:[0,0,2],cap:'Machine 2 votes for it: 2 of 3. Machine 3 leads in term 2 and sends heartbeats.'},
 {t:[2,2,2],r:['follower','follower','leader'],f:[.8,.75,null],hb:[2,0,1],was:1,cap:'The network is back. Machine 1 hears of term 2, takes it over and follows.'}];
stepper('el',EL.length,i=>{const el=$('l10-el'),s=EL[i],w=wid(el),H=258,q=TRI(w),bw=q.bw,bh=84;let b=DEFS;
  const c=k=>[q.P[k][0]+bw/2,q.P[k][1]+bh/2],ln=(a,z,col,lab,d)=>{const A=c(a),Z=c(z),dx=Z[0]-A[0],dy=Z[1]-A[1],f=1/Math.max(Math.abs(dx)/(bw/2+5),Math.abs(dy)/(bh/2+5));const x1=A[0]+dx*f,y1=A[1]+dy*f,x2=Z[0]-dx*f,y2=Z[1]-dy*f;return AR(x1,y1,x2,y2,col,{d:d?'5 4':''})+(lab?T((x1+x2)/2+(dy&&dx<0?-16:dy?8:0),(y1+y2)/2-(dy?2:8),lab,{fs:11.5,a:!dy?'middle':dx<0?'end':'start',w:600,fill:col,cls:'halo'}):'')};
  if(s.hb)s.hb.slice(1).forEach(z=>{b+=ln(s.hb[0],z,'var(--good)','heartbeat')});
  if(s.ask)b+=ln(2,1,'var(--c4)','vote for me, term 2')+ln(2,0,'var(--c4)','',1);
  for(let k=0;k<3;k++){const r=s.r[k],d=0,col=r==='thinks it leads'?'var(--bad)':r==='leader'?'var(--good)':r==='follower'?'var(--c1)':'var(--c4)',p=q.P[k];
    b+=BX(p[0],p[1],bw,bh,'Machine '+(k+1),[[(bw<120&&r==='asks for votes'?'asks':r)+(s.v&&s.v[k]?' · '+s.v[k]+' of 3':''),d?'var(--bad)':col,700],['term '+s.t[k],'var(--ink)',600]],{dead:d,c:d?'':col});
    if(s.f[k]!=null)b+=R(p[0]+10,p[1]+bh-15,bw-20,8,'var(--soft)',{rx:4,s:'var(--line)'})+R(p[0]+10,p[1]+bh-15,(bw-20)*s.f[k],8,s.f[k]<.2?'var(--bad)':'var(--c1)',{rx:4})}
  if(s.cut){const yc=q.P[0][1]+bh+14;b+=L(w/2-bw/2-26,yc,w/2+bw/2+26,yc,'var(--bad)',{w:2.6,d:'7 5'})+T(w/2-bw/2-30,yc+4,'cut',{fs:11,a:'end',w:700,fill:'var(--bad)'})}
  b+=T(6,H-6,'bar: patience left',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-el-cap',i,EL.length,s.cap)},'Election step');

// 8. the replicated log. each entry [text, term]; c: committed count known to be safe
const E1=['C1 has it',1],E2=['free',2],X3=['C2 has it',2],N3=['C3 has it',4];
const LG=[
 {m:[[E1],[E1],[E1]],t:[2,2,2],l:2,c:1,cap:'All three have "C1 has it". Machine 3 leads in term 2.'},
 {m:[[E1],[E1,E2],[E1,E2]],t:[2,2,2],l:2,c:2,ok:1,say:'"free": on 2 of 3, committed, "done"',cap:'C1 gives the lock back. "free" is on machines 2 and 3: a majority.'},
 {m:[[E1],[E1,E2],[E1,E2,X3]],t:[2,2,2],l:2,c:2,cut:1,say:'"C2 has it": on 1 of 3, never "done"',cap:'Machine 3 is cut off. C2 asks it for the lock, and it can give the entry to nobody.'},
 {m:[[E1],[E1,E2],[E1,E2,X3]],t:[3,3,2],l:-1,old:2,c:2,cut:1,q:1,cap:'Machine 1 asks for votes in term 3. Machine 2 takes over the 3, but refuses.'},
 {m:[[E1,E2],[E1,E2],[E1,E2,X3]],t:[4,4,2],l:1,old:2,c:2,cut:1,ok:1,say:'machine 2 leads and sends "free" to machine 1',cap:'Machine 2 asks in term 4, gets machine 1\'s vote, leads, and sends it "free".'},
 {m:[[E1,E2,N3],[E1,E2,N3],[E1,E2,X3]],t:[4,4,2],l:1,old:2,c:3,cut:1,ok:1,say:'"C3 has it": on 2 of 3, committed, "done"',cap:'C3 asks the new leader for the lock: on machines 1 and 2, committed.'},
 {m:[[E1,E2,N3],[E1,E2,N3],[E1,E2,N3]],t:[4,4,4],l:1,c:3,ok:1,say:'one lock, one holder: C3',cap:'The network is back. Machine 3 sees term 4, follows, and its "C2 has it" is replaced.'}];
stepper('lg',LG.length,i=>{const el=$('l10-lg'),s=LG[i],w=wid(el),x0=w<430?84:100,cw=(w-x0-4)/3,rh=64,y=k=>30+k*rh+(s.cut&&k===2?16:0),H=30+3*rh+16+30;let b=DEFS;
  for(let j=0;j<3;j++)b+=T(x0+j*cw+cw/2-2,18,'entry '+(j+1),{fs:11,a:'middle',fill:'var(--mute)'});
  for(let k=0;k<3;k++){const ld=s.l===k&&!(s.cut&&k===2&&s.old===2),col=ld?'var(--good)':'var(--mute)';b+=T(4,y(k)+20,'Machine '+(k+1),{fs:12.5,w:700})+T(4,y(k)+36,s.old===k?'thinks it leads':ld?'leader':'follower',{fs:11,w:600,fill:s.old===k?'var(--bad)':col})+T(4,y(k)+50,'term '+s.t[k],{fs:11,fill:'var(--mute)'});
    for(let j=0;j<3;j++){const e=s.m[k][j],x=x0+j*cw;if(!e){b+=R(x,y(k)+4,cw-5,46,'none',{rx:6,s:'var(--line)'});continue}
      const bad=e===X3,safe=!bad&&j<s.c;b+=R(x,y(k)+4,cw-5,46,bad?'var(--bad)':safe?'var(--good)':'var(--c4)',{rx:6,op:.18}).replace('/>','/>')+R(x,y(k)+4,cw-5,46,'none',{rx:6,s:bad?'var(--bad)':safe?'var(--good)':'var(--c4)',sw:1.8})+T(x+cw/2-2,y(k)+25,e[0],{fs:cw<66?11:12.5,a:'middle',w:700})+T(x+cw/2-2,y(k)+41,'term '+e[1],{fs:10.5,a:'middle',fill:'var(--mute)'})}}
  if(s.cut)b+=L(4,y(2)-9,w-4,y(2)-9,'var(--bad)',{w:2.6,d:'7 5'})+T(w-6,y(2)-13,'cut',{fs:11,a:'end',w:700,fill:'var(--bad)',cls:'halo'});
  if(s.q)b+=T(w/2,H-8,w<430?'"vote for me, term 3" · "no, you lack free"':'machine 1: "vote for me, term 3" · machine 2: "no, you lack free"',{fs:w<430?11:12.5,a:'middle',w:700,fill:'var(--bad)'});
  else b+=T(w/2,H-8,s.say||'the lock, entry by entry',{fs:12.5,a:'middle',w:700,fill:s.ok?'var(--good)':s.cut?'var(--bad)':'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-lg-cap',i,LG.length,s.cap)},'Log step');

// 9. the frozen coordinator, without and with a token
const FN=[[
 {o:0,map:1,m:[100,0,0],cap:'Group 5 is on machine 1, and the map says so.'},
 {o:1,s:['copying','waits'],map:1,m:[100,100,0],cap:'Coordinator 1 has the lock, has copied to machine 2, and etcd says "still yours".'},
 {o:2,s:['FROZEN','has the lock'],map:1,m:[100,100,0],cap:'Coordinator 1 is frozen; its lease ran out and coordinator 2 has the lock.'},
 {o:2,s:['FROZEN','moved it to 3'],map:3,m:[0,100,110],cap:'Coordinator 2 moved the group to machine 3. Ten new messages went there.'},
 {o:0,s:['wrote "2"','finished'],map:2,bad:1,w:1,m:[0,100,110],cap:'Coordinator 1 woke up and wrote its old plan. The app reads machine 2: 100 of 110.'}],[
 {o:0,map:1,tk:0,m:[100,0,0],cap:'The row in the map also keeps the highest token seen: 0.'},
 {o:1,s:['token 1','waits'],map:1,tk:1,m:[100,100,0],cap:'Coordinator 1 put token 1 on the row, then copied to machine 2.'},
 {o:2,s:['FROZEN, token 1','token 2'],map:1,tk:1,m:[100,100,0],cap:'Coordinator 1 is frozen; coordinator 2 has the lock and token 2.'},
 {o:2,s:['FROZEN, token 1','moved it to 3'],map:3,tk:2,m:[0,100,110],cap:'Coordinator 2 put token 2 on the row and moved the group to machine 3.'},
 {o:0,s:['token 1: refused','finished'],map:3,tk:2,w:2,m:[0,100,110],cap:'Coordinator 1 writes with token 1; the row says 2, so nothing changes. The app finds all 110.'}]];
let fm=0;
if($('l10-fn')){const draw=i=>{const el=$('l10-fn'),s=FN[fm][i],w=wid(el),H=282,cw=Math.min(170,w*.42);let b=DEFS;
  const cb=(k,x)=>{const v=s.s?s.s[k]:'',fz=/^FROZEN/.test(v),bad=k===0&&s.w;b+=BX(x,30,cw,52,'Coordinator '+(k+1),[[v||'idle',fz||bad?'var(--bad)':'var(--mute)',v?700:400]],{c:s.o===k+1?'var(--good)':fz?'var(--bad)':''});if(s.o===k+1)b+=T(x+cw/2,20,'holds the lock',{fs:11.5,a:'middle',w:700,fill:'var(--good)'})};
  cb(0,4);cb(1,w-cw-4);
  const mw=Math.min(230,w*.62),mx=(w-mw)/2;b+=BX(mx,118,mw,54,'Shard map, in Postgres',[['group 5: machine '+s.map+(fm?' · token '+s.tk:''),s.bad?'var(--bad)':'var(--ink)',700]],{c:s.bad?'var(--bad)':'var(--ink)'});
  if(i===3)b+=AR(w-cw/2-4,86,mx+mw*.75,114,'var(--good)');if(s.w)b+=AR(4+cw/2,86,mx+mw*.25,114,'var(--bad)',{d:s.w===2?'5 4':''});if(s.w===2)b+=T(mx+mw*.25-26,106,'✕',{fs:20,a:'middle',w:700,fill:'var(--bad)'});
  const g=8,bw=(w-8-2*g)/3;for(let k=0;k<3;k++){const on=s.map===k+1,x=4+k*(bw+g);b+=BX(x,212,bw,50,'Machine '+(k+1),[[s.m[k]?s.m[k]+(bw<100?'':' messages'):'empty',on?(s.bad?'var(--bad)':'var(--good)'):'var(--mute)',on?700:400]],{c:on?(s.bad?'var(--bad)':'var(--good)'):''});if(on)b+=AR(w/2,175,x+bw/2,208,s.bad?'var(--bad)':'var(--good)')}
  b+=T(w-6,H-4,'green or red: where the app looks',{fs:10.5,a:'end',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l10-fn-cap',i,5,s.cap)};
 const A=RD.anim({card:'l10-fn-card',ctl:'l10-fn-ctl',n:5,draw,list:'sx-fn-0',label:'Fencing step',ms:5200});RD.onResize(()=>A.redraw());
 RD.seg($('l10-fn-seg'),v=>{fm=+v;for(let j=0;j<2;j++)$('sx-fn-'+j).hidden=j!==fm;$('l10-fn-title').textContent=fm?'The token on the row shuts the old holder out':'The old holder of the lock wakes up and writes';A.reset(5,'sx-fn-'+fm)});}
})();
