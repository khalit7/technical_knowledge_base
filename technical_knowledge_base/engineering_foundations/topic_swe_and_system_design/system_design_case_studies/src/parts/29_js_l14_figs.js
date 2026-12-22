// ---- Lesson 14's Reading figures. Data: window.L14 (22_js_l14_data.js). Every figure is sized from its container and redrawn on resize. ----
(function(){
if(!window.L14||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L14,W=window.SWWD;
const r1=x=>Math.round(x*10)/10,esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.m?' marker-end="url(#l14ar)"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const DEFS='<defs><marker id="l14ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+DEFS+b+'</svg>';
const wid=el=>RD.width(el);
const usd=v=>'$'+Math.round(v).toLocaleString('en-US');
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const cap=(id,i,n,s)=>{const c=$(id);if(c)c.textContent='Step '+(i+1)+' of '+n+'. '+s};
const stepper=(k,n,draw,label,ms,list)=>{if(!$('l14-'+k))return null;const an=RD.anim({card:'l14-'+k+'-card',ctl:'l14-'+k+'-ctl',n:n,draw:draw,list:list||'sx-'+k,label:label,ms:ms||4600});RD.onResize(()=>an.redraw());return an};
const PCT=v=>v+'%';
// a labelled box; o: {on, d (dashed), fill, fs}
const BX=(x,y,w,h,t,s,c,o)=>{o=o||{};const op=o.on===false?0.4:1,fs=o.fs||(w<92?11.5:13);return '<g opacity="'+op+'">'+R(x,y,w,h,o.fill||'var(--soft)',{s:c||'var(--line)',sw:o.sw||1.5,rx:8,d:o.d?'5 4':null})+T(x+w/2,y+h/2+(s?-3:4),t,{a:'middle',w:600,fs:fs})+(s?T(x+w/2,y+h/2+13,s,{a:'middle',fs:o.ss||(w<92?10.5:11.5),fill:'var(--mute)'}):'')+'</g>'};
const GR='var(--good)',BD='var(--bad)',C1='var(--c1)',C2='var(--c2)',C4='var(--c4)',MU='var(--mute)',LI='var(--line)',INK='var(--ink)';

// 0. the two drawings
reg(()=>{const el=$('l14-two');if(!el)return;const w=wid(el),g=w<420?10:22,bw=(w-2*g-4)/3,bh=38,vg=20,X=k=>2+k*(bw+g),Y=k=>24+k*(bh+vg);let b=T(2,13,'Nine boxes',{w:700,fs:13});
  const N=[['Load balancer','App copies','Cache'],['ID service','Queue','Database shards'],['Workers','Analytics store','Replicas']],nm=w<420?{'Load balancer':'Balancer','Database shards':'DB shards','Analytics store':'Analytics'}:{};
  N.forEach((r,j)=>r.forEach((t,i)=>{b+=BX(X(i),Y(j),bw,bh,nm[t]||t,'',MU,{fs:w<420?11.5:12.5})}));
  const ar=(x1,y1,x2,y2)=>L(x1,y1,x2,y2,MU,{w:1.3,m:1}),mid=k=>X(k)+bw/2;
  b+=ar(X(0)+bw,Y(0)+bh/2,X(1)-2,Y(0)+bh/2)+ar(X(1)+bw,Y(0)+bh/2,X(2)-2,Y(0)+bh/2)+ar(mid(1),Y(0)+bh,mid(1),Y(1)-2)+ar(mid(1)-bw*0.3,Y(0)+bh,mid(0)+bw*0.3,Y(1)-2)+ar(mid(2),Y(0)+bh,mid(2),Y(1)-2)+ar(mid(2),Y(1)+bh,mid(2),Y(2)-2)+ar(mid(1)-bw*0.3,Y(1)+bh,mid(0)+bw*0.3,Y(2)-2)+ar(X(0)+bw,Y(2)+bh/2,X(1)-2,Y(2)+bh/2);
  const y=Y(2)+bh+34;b+=L(2,y-18,w-2,y-18,LI)+T(2,y,'Two boxes',{w:700,fs:13})+BX(X(0),y+12,bw,bh+6,'Service','one copy',C1)+BX(X(1),y+12,bw,bh+6,'Postgres','one table',C1)+L(X(0)+bw,y+12+(bh+6)/2,X(1)-2,y+12+(bh+6)/2,C1,{w:1.8,m:1});
  el.innerHTML=SVG(w,y+bh+26,b,'Two designs for a link shortener: nine boxes, and two boxes')});

// 1. the method
const ME=[['1 Requirements','a click may be late, or lost'],['2 Estimate','232 clicks/s; one bad minute'],['3 Interface and data','2 calls, 1 table'],['4 Simplest design','1 service, 1 database'],['5 What breaks first?','section 4 finds out'],['6 The fix, its price','section 4 pays it']];
const MEC=['Six questions, top to bottom. On the right: what the shortener answers.','Numbers next: they decide which boxes come later.','The calls that clients make, and the rows behind them.','The fewest boxes that do step 3.','Step 2\'s numbers, held against step 4\'s drawing.','One change, one price. Then back to step 5, until the numbers are met.'];
stepper('me',6,i=>{const el=$('l14-me'),w=wid(el),rh=40,g=14,bw=Math.min(180,w*0.42);let b='';
  ME.forEach((r,k)=>{const y=4+k*(rh+g),on=k<=i;b+=BX(2,y,bw,rh,r[0],'',k===i?C1:on?GR:LI,{on:on,sw:k===i?2.4:1.4,fs:w<420?12:13});if(k<5)b+=L(2+bw/2,y+rh,2+bw/2,y+rh+g-2,on&&k<i?GR:LI,{w:1.6,m:1});
    if(on)b+=T(bw+14,y+25,r[1],{fs:w<420?11.5:13,w:k===i?600:400,fill:k===i?INK:MU})});
  if(i===5){const y5=4+4*(rh+g),x=w<420?bw+8:bw+150;b+=(w<420?'':'<path d="M'+x+' '+(y5+rh+g+28)+' C '+(x+60)+' '+(y5+rh+g+28)+', '+(x+60)+' '+(y5+12)+', '+x+' '+(y5+12)+'" fill="none" stroke="'+C2+'" stroke-width="1.8" stroke-dasharray="5 4" marker-end="url(#l14ar)"/>'+T(x+52,y5+rh+4,'again',{fs:12,fill:C2,w:600}))}
  el.innerHTML=SVG(w,6*(rh+g)-4,b,ME[i][0]+': '+ME[i][1]);cap('l14-me-cap',i,6,MEC[i])},'Step');

// 2. the estimate
const ES=[['10 million messages a day','1 in 10 carries an address','1 million new links a day'],['1 million links a day','each is clicked 10 times','10 million clicks a day = 116 a second'],['116 a second on average','twice that in the busy hour','232 clicks a second'],['1 million links a day','365 days, 5 years, 500 bytes','0.9 TB'],['1 million users','1 in 10 clicks within a minute','1,667 a second, on one link']];
const ESC=['Start: lesson 6\'s messages, and one assumption.','A second assumption turns links into clicks.','The busy hour is what the service must hold.','The other question: how many bytes?','The worst minute: far more clicks, and all on one link.'];
stepper('es',5,i=>{const el=$('l14-es'),w=wid(el),rh=54;let b='';
  ES.forEach((r,k)=>{const y=2+k*(rh+8),on=k<=i,hi=k===2||k===4;b+='<g opacity="'+(on?1:0.18)+'">'+R(2,y,w-4,rh,k===i?'color-mix(in srgb,var(--c1) 9%,var(--bg))':'var(--soft)',{s:k===i?C1:LI,rx:8})+T(12,y+20,r[0]+', '+r[1],{fs:w<420?10.8:12.5,fill:MU})+T(12,y+42,'= '+r[2],{fs:w<420?13:15,w:700,fill:hi?(k===4?BD:C1):INK})+'</g>'});
  el.innerHTML=SVG(w,5*(rh+8)-2,b,ES[i].join(', '));cap('l14-es-cap',i,5,ESC[i])},'Step');

// 3. create and follow
const SI=['Maya sends a long address.','The service draws a code and inserts the row. The primary key makes sure that the code is new.','Maya gets the code and shares the link in a chat.','Ben clicks. One statement adds 1 and returns the address.','The answer is 302 with the long address, and Ben\'s browser goes there.'];
stepper('si',5,i=>{const el=$('l14-si'),w=wid(el),nr=w<420,bw=nr?84:130,bh=52,x0=2,x1=(w-bw)/2,x2=w-bw-2,y=30;let b='';const who=i<3?'Maya':'Ben';
  b+=BX(x0,y,bw,bh,who,'browser',C4)+BX(x1,y,bw,bh,'Service',nr?'':'one copy',C1)+BX(x2,y,bw,bh,'Postgres',nr?'':'table links',C1);
  const ym=y+bh/2,A=(a,c,back,t)=>{const x=a?x1+bw:x0+bw,z=a?x2:x1;return (back?L(z-3,ym,x+3,ym,c,{w:2.6,m:1}):L(x+3,ym,z-3,ym,c,{w:2.6,m:1}))+T((x+z)/2,y-10,t,{a:'middle',fs:nr?10.5:12,w:600,fill:c})};
  b+=i===0?A(0,C4,0,'POST /links'):i===1?A(1,C1,0,'INSERT'):i===2?A(0,GR,1,'201 q7Hd2Lx'):i===3?A(1,C1,0,'UPDATE'):A(0,GR,1,'302');
  const ty=y+bh+30,cw=[0.26,0.52,0.22],X=[2,2+(w-4)*0.26,2+(w-4)*0.78];b+=T(2,ty-8,'The table links',{fs:12,w:600});
  ['code','url','clicks'].forEach((t,k)=>{b+=R(X[k],ty,(w-4)*cw[k],26,'var(--soft)',{s:LI})+T(X[k]+8,ty+17,t,{fs:12,fill:MU,w:600})});
  const row=i>=1?['q7Hd2Lx',nr?'https://exam...':'https://example.com/an/article...',i>=3?'1':'0']:['','(no row yet)',''];
  row.forEach((t,k)=>{const ch=(i===1)||(i===3&&k===2);b+=R(X[k],ty+26,(w-4)*cw[k],30,ch?'color-mix(in srgb,var(--good) 18%,var(--bg))':'var(--card)',{s:LI})+T(X[k]+8,ty+46,t,{fs:nr?11.5:12.5,w:ch?700:400,fill:i?INK:MU})});
  el.innerHTML=SVG(w,ty+62,b,SI[i]);cap('l14-si-cap',i,5,SI[i])},'Step');

// 4. the announcement
const BR=['The busy hour, version 1: every click has its own row, and the connections are mostly free.','The announcement: every click on the one link needs the same row. One goes at a time.','All 10 connections wait for that row. Clicks on other links cannot reach the database either.','Version 2: clicks only read. The count sits in memory and is written once a second.'];
stepper('br',4,i=>{const el=$('l14-br'),w=wid(el),nr=w<420,sx=nr?70:150,sw=nr?96:150,dx=w-(nr?100:150)-2,dw=nr?100:150,y0=30,H=214;let b='';
  const dot=(x,y,c)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="5" fill="'+c+'"/>';
  b+=T(2,14,'clicks',{fs:12,w:600})+T(sx,14,nr?'service':'the service\'s 10 connections',{fs:12,w:600})+T(dx,14,nr?'rows':'rows in Postgres',{fs:12,w:600});
  const hot=i===1||i===2;
  // waiting clicks
  if(i===0){for(let k=0;k<3;k++)b+=dot(14+k*18,72+k*34,GR)}else for(let k=0;k<30;k++){const o=k%8===5;b+=dot(9+(k%4)*(nr?13:18),44+Math.floor(k/4)*17,o?GR:C2)}
  if(!nr)b+=L(92,H/2,sx-6,H/2,MU,{m:1,w:1.4});
  // connections
  const ch=(H-y0-4)/10;for(let k=0;k<10;k++){const busy=i===0?k<3:i===1?k<6:i===2?true:k<3,c=i===0||(i===3&&k===2)?GR:C2;b+=R(sx,y0+k*ch,sw,ch-4,busy?c:'var(--soft)',{s:LI,rx:4,op:busy?0.85:1})+(busy&&!nr?T(sx+8,y0+k*ch+12,hot?(k===0?'has the row':'waits for the row'):i===0?'changes its own row':'reads, then free',{fs:10.5,fill:'#fff'}):'')}
  // rows
  const rows=[0,1,2,3,4];rows.forEach(k=>{const y=y0+k*36,h=k===1;b+=R(dx,y,dw,28,h&&hot?BD:'var(--soft)',{s:LI,rx:5})+T(dx+8,y+18,h?(i===0?'a link':'the one link'):'another link',{fs:nr?10.5:12,fill:h&&hot?'#fff':MU,w:h?700:400})});
  if(hot)b+=L(sx+sw+2,y0+6,dx-3,y0+36+14,BD,{w:2.6,m:1});else [0,1,2].forEach(k=>b+=L(sx+sw+2,y0+k*ch+7,dx-3,y0+(i===3?[46,54,122]:[14,50,122])[k],i===3&&k<2?C2:GR,{w:1.6,m:1}));
  if(i===3)b+=R(sx,H+2,sw+(dx-sx-sw)+dw,26,'color-mix(in srgb,var(--good) 18%,var(--bg))',{s:GR,rx:6})+T(sx+8,H+19,nr?'in memory: +1,667':'count in memory: +1,667, written once a second',{fs:nr?11:12.5,w:600});
  const by=H+46,bar=(y,t,v,c)=>T(2,y+14,t,{fs:nr?11:12.5})+R(nr?84:150,y,(w-(nr?140:210)),18,'var(--soft)',{s:LI})+R(nr?84:150,y,(w-(nr?140:210))*v/100,18,c)+T(w-2,y+14,PCT(v),{a:'end',w:700,fs:13});
  b+=T(2,by,'Answered within one second',{fs:12,w:600,fill:MU});
  if(i===0)b+=bar(by+8,nr?'all links':'clicks on all links',D.b1,GR);else{const v=i===3?[D.a2,D.o2]:[D.a1,D.o1];b+=bar(by+8,nr?'the one link':'clicks on the one link',v[0],v[0]>90?GR:BD)+(i>1?bar(by+32,'other links',v[1],v[1]>90?GR:BD):'')}
  el.innerHTML=SVG(w,by+54,b,BR[i]);cap('l14-br-cap',i,4,BR[i])},'Step',5600);

// 5. the limiter
const LIC=['The count is 99, the limit 100. Copy A reads the count.','Copy B reads it before A has written.','Both saw 99, so both allow, and both add 1: 101.','The atomic way: each adds 1 and gets its own new count back.'];
stepper('li',4,i=>{const el=$('l14-li'),w=wid(el),nr=w<420,bw=nr?92:140,bh=62,xc=(w-bw)/2,xr=w-bw-2,y=50;let b='';const at=i===3;
  const a=[['read 99',''],['read 99',''],['allows','added 1'],['got 100','allows']][i],c=[['',''],['read 99',''],['allows','added 1'],['got 101','refuses']][i];
  b+=T(w/2,16,at?'INCR: add 1 and return the new count':'read, compare, then add 1',{a:'middle',w:600,fs:13,fill:at?GR:BD});
  b+=BX(2,y,bw,bh,'Copy A',a[0]+(a[1]&&!nr?', '+a[1]:''),i===2||at?GR:C1)+BX(xr,y,bw,bh,'Copy B',c[0]+(c[1]&&!nr?', '+c[1]:''),i===2?BD:at?BD:C1,{on:i>0});
  b+=R(xc,y-8,bw,bh+16,'var(--card)',{s:C4,sw:2,rx:10})+T(w/2,y+14,'count in Redis',{a:'middle',fs:nr?10.5:12,fill:MU})+T(w/2,y+48,[99,99,101,101][i],{a:'middle',fs:26,w:700,fill:i===2?BD:INK});
  const ym=y+bh/2;
  if(i<2)b+=L(xc-3,ym,2+bw+3,ym,C1,{w:i===0?3:1.4,m:1})+(i===1?L(xc+bw+3,ym,xr-3,ym,C1,{w:3,m:1}):'');
  else b+=L(2+bw+3,ym,xc-3,ym,at?GR:BD,{w:2.6,m:1})+L(xr-3,ym,xc+bw+3,ym,at?GR:BD,{w:2.6,m:1});
  const by=y+bh+44,mx=200,bar=(yy,t,v,cc)=>T(2,yy-6,t,{fs:12})+R(2,yy,(w-50)*v/mx,20,cc)+T(8+(w-50)*v/mx,yy+15,v,{w:700,fs:13});
  if(i>=2){b+=T(2,by-14,'Allowed, of 200 at the same moment',{fs:12,fill:MU,w:600})+bar(by+16,'read, compare, then add',D.lim[0],BD)+(at?bar(by+60,'add, then compare',D.lim[1],GR):'')+L(2+(w-50)*100/mx,by+4,2+(w-50)*100/mx,by+84,INK,{d:'4 3',w:1.4})+T(2+(w-50)*100/mx+4,by+2,'limit',{fs:11,fill:MU})}
  el.innerHTML=SVG(w,by+88,b,LIC[i]);cap('l14-li-cap',i,4,LIC[i])},'Step',5000);

// 6. the feed
const FE=['On read: opening one feed asks for the posts of 75 people (8 drawn).','On write: one post goes into 75 lists (8 drawn). Opening a feed reads one list.','A celebrity\'s post, copied into every follower\'s list.','Both: ordinary posts are copied; a celebrity\'s post stays in one place, and readers fetch it.'];
stepper('fe',4,i=>{const el=$('l14-fe'),w=wid(el),nr=w<420,bw=nr?92:130,bh=48,n=8,H=228,xr=w-bw-2,rh=(H-20)/n;let b='';
  const rows=(x,t,c)=>{let s='';for(let k=0;k<(i===3?5:n);k++)s+=R(x,16+k*rh,bw,rh-6,'var(--soft)',{s:c,rx:4})+T(x+8,16+k*rh+rh/2+1,t,{fs:nr?10.5:11.5,fill:MU});return s};
  if(i===0){b+=BX(2,H/2-bh/2,bw,bh,'A reader','opens the feed',C1)+rows(xr,nr?'their posts':'one person\'s posts',C1);for(let k=0;k<n;k++)b+=L(xr-3,16+k*rh+rh/2-3,2+bw+4,H/2,C1,{w:1.6,m:1})}
  else{const cel=i===2;b+=BX(2,(i===3?52:H/2)-bh/2,bw,bh,cel?'Celebrity':'An author','writes a post',cel?BD:C2)+rows(xr,'a reader\'s list',cel?BD:C2);
    for(let k=0;k<(i===3?5:n);k++)b+=L(2+bw+3,i===3?52:H/2,xr-4,16+k*rh+rh/2-3,cel?BD:C2,{w:cel?3:1.6,m:1});
    if(i===3)b+=BX(2,166,bw,bh,'Celebrity','one stored post',GR)+BX(xr,166,bw,bh,nr?'A feed':'A feed, opened','list + celebrity',C1)+L(2+bw+3,190,xr-4,190,GR,{w:2.4,m:1})+L(xr+bw/2,16+5*rh-6,xr+bw/2,163,C2,{w:2,m:1})}
  const tx=[['22.5 million look-ups a second','300,000 readings × 75'],['375,000 writes a second','5,000 posts × 75'],['31 million writes for one post','reported: up to 5 minutes'],['one row for the celebrity\'s post','plus a few look-ups per reading']][i];
  b+=T(2,H+24,tx[0],{fs:nr?14:16,w:700,fill:[BD,GR,BD,GR][i]})+T(2,H+42,tx[1],{fs:12,fill:MU});
  el.innerHTML=SVG(w,H+50,b,FE[i]);cap('l14-fe-cap',i,4,FE[i])},'Step',5200);

// 7. the seat
const SE=['Check, then insert. Ada asks whether seat 7 is free.','Ben asks too, before Ada\'s row is there.','Both insert. Two rows for one seat.','The seat is the key: Ada\'s insert is stored, Ben\'s stores nothing.','Ada\'s request comes again: nothing new is stored, and she gets the same answer.'];
stepper('se',5,i=>{const el=$('l14-se'),w=wid(el),nr=w<420,bw=nr?82:130,bh=56,xr=w-bw-2,y=40,tw=nr?112:180,xt=(w-tw)/2,ok=i>=3;let b='';
  b+=T(w/2,16,ok?'the table allows one row per seat':'the table allows any row',{a:'middle',w:600,fs:nr?12:13,fill:ok?GR:BD});
  b+=BX(2,y,bw,bh,'Ada',['free?','free: yes','"yours"','"yours"','"yours" again'][i],i>=2?GR:C1)+BX(xr,y,bw,bh,'Ben',['','free?','"yours"','"taken"','"taken"'][i],i===2?BD:i>2?MU:C1,{on:i>0});
  b+=R(xt,y-6,tw,24,'var(--soft)',{s:LI})+T(xt+8,y+10,'seat',{fs:12,w:600,fill:MU})+T(xt+52,y+10,'person',{fs:12,w:600,fill:MU});
  const rw=(k,t,c)=>R(xt,y+18+k*28,tw,28,c?'color-mix(in srgb,'+c+' 18%,var(--bg))':'var(--card)',{s:LI})+(c?T(xt+8,y+36+k*28,7,{fs:12.5,w:700})+T(xt+52,y+36+k*28,t,{fs:12.5,w:700}):T(xt+8,y+36+k*28,t,{fs:12.5,fill:MU}));
  b+=i<2?rw(0,'no row for seat 7')+rw(1,''):i===2?rw(0,'Ada',BD)+rw(1,'Ben',BD):rw(0,'Ada',GR)+rw(1,'');
  const ya=y+bh/2;if(i===0||i===2||i===3)b+=L(2+bw+2,ya,xt-3,ya,i===0?C1:i===2?BD:GR,{w:2.4,m:1});if(i===4)b+=L(2+bw+2,ya,xt-3,ya,GR,{w:2.4,d:'5 4',m:1});if(i===1||i===2)b+=L(xr-2,ya,xt+tw+3,ya,i===1?C1:BD,{w:2.4,m:1});if(i===3)b+=L(xr-2,ya,xt+tw+16,ya,MU,{w:2.4})+T(xt+tw+(nr?2:4),ya+5,'×',{fs:18,w:700,fill:BD});
  const by=y+118,cs=ok?GR:BD,v=ok?D.seat[1]:D.seat[0];if(i>=2)b+=T(2,by,'Of 200 seats, 20 people asking for each at once',{fs:nr?11:12,fill:MU})+R(2,by+10,(w-60),20,'var(--soft)',{s:LI})+R(2,by+10,(w-60)*v/200,20,cs)+T(w-2,by+25,v,{a:'end',w:700,fs:14})+T(2,by+48,'sold more than once',{fs:12,w:600});
  el.innerHTML=SVG(w,by+56,b,SE[i]);cap('l14-se-cap',i,5,SE[i])},'Step',5000);

// 8. the clock
const HO=[[0,5,'Requirements','"Is it bad if we miss a click?"'],[5,10,'Estimate','"232 a second: one copy is enough."'],[10,16,'Interface and data','"Two calls, one table, key: the code."'],[16,25,'Simplest design','"Here is one click, from left to right."'],[25,42,'What breaks first, the fix, its price','"All clicks hit one row, so ..."'],[42,45,'Close','"Next I would test a table larger than memory."']];
stepper('ho',6,i=>{const el=$('l14-ho'),w=wid(el),X=m=>2+(w-4)*m/45,cs=[C4,C1,'var(--c6)',GR,C2,'var(--c5)'];let b='';
  HO.forEach((r,k)=>{b+=R(X(r[0])+1,26,X(r[1])-X(r[0])-2,46,cs[k],{rx:5,op:k===i?1:k<i?0.55:0.22})+T(X(r[0])+1,88,r[0],{fs:11.5,fill:MU,a:k?'middle':'start'})+(k===i?T(Math.min(Math.max((X(r[0])+X(r[1]))/2,30),w-40),17,(r[1]-r[0])+' minutes',{a:'middle',fs:12.5,w:700}):'')});b+=T(w-2,88,'45',{a:'end',fs:11.5,fill:MU});
  b+=T(2,122,HO[i][2],{fs:16,w:700})+T(2,146,HO[i][3],{fs:w<420?12.5:14,fill:MU});
  el.innerHTML=SVG(w,156,b,HO[i][2]);cap('l14-ho-cap',i,6,'Minutes '+HO[i][0]+' to '+HO[i][1]+'.')},'Step');

// 9. the finished shortener
reg(()=>{const el=$('l14-sumsys');if(!el)return;const w=wid(el),nr=w<420,g=nr?16:34,bw=(w-4-2*g)/3,bh=62,X=k=>2+k*(bw+g);let b='';const s=nr?{ss:9.8,fs:11}:{};
  const d=Object.assign({d:1},s);
  b+=BX(X(0),70,bw,bh,nr?'Balancer':'Load balancer',nr?'for the spare':'because of the spare',C1,s)+BX(X(1),70,bw,bh,'Service × 2',nr?'232/s: 1 + 1':'232 a second: 1 + 1 spare',C1,s)+BX(X(2),70,bw,bh,'Postgres','0.9 TB, one table',C1,s);
  b+=BX(X(1),162,bw,bh,nr?'Redis':'Redis: limit',nr?'one count':'one count for all copies',C4,s)+BX(X(2),162,bw,bh,nr?'Split by code':'Split by code','at 18 TB',MU,d)+BX(X(1),2,bw,44,nr?'Cache':'Cache for links',nr?'not yet':'if they outgrow memory',MU,d)+BX(X(2),2,bw,44,'2 replicas',nr?'if a disk dies':'links outlive a machine',C1,s);
  const y=101;b+=L(X(0)+bw+1,y,X(1)-3,y,C1,{w:2,m:1})+L(X(1)+bw+1,y,X(2)-3,y,C1,{w:2,m:1})+L(X(1)+bw/2,133,X(1)+bw/2,159,C4,{w:2,m:1})+L(X(2)+bw/2,133,X(2)+bw/2,159,MU,{w:1.4,d:'4 3'})+L(X(1)+bw/2,69,X(1)+bw/2,48,MU,{w:1.4,d:'4 3'})+L(X(2)+bw/2,69,X(2)+bw/2,49,C1,{w:2,m:1});
  el.innerHTML=SVG(w,228,b,'The finished shortener: load balancer, two copies of the service, Postgres with two replicas, Redis for the limit; cache and splitting wait')});
})();
