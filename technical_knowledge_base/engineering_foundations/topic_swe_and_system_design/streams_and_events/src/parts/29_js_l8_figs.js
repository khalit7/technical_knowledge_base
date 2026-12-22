// ---- Lesson 8's Reading figures: the system, the dual write, the log, the partition widget, the consumer group,
// the delay chart, the outbox and the saga. Data: window.L8 (22_js_l8_data.js, written by src/lab/l8_data.py from src/runs/);
// the world's figures: window.SWWD. Every figure is sized from its container and redrawn on resize.
(function(){
if(!window.L8||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L8,W=window.SWWD;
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
const DEFS='<defs><marker id="l8ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const BX=(x,y,w,h,title,lines,o)=>{o=o||{};let b=R(x,y,w,h,o.dead?'var(--bad)':o.f||'var(--card)',{rx:8,s:o.dead?'var(--bad)':o.c||'var(--line)',sw:o.c?1.8:1.2,op:o.dead?0.2:0});
  b=b.replace(' opacity="0"','');b+=T(x+w/2,y+18,title,{fs:12,a:'middle',w:700,fill:o.tc||'var(--ink)'});
  (lines||[]).forEach((l,i)=>{const p=Array.isArray(l)?l:[l];b+=T(x+w/2,y+35+i*15,p[0],{fs:11,a:'middle',fill:p[1]||'var(--mute)',w:p[2]||400})});return b};
const AR=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--mute)')+'" stroke-width="'+(o.w||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+' marker-end="url(#l8ar)"/>'};
const cap=(id,i,n,s)=>{const c=$(id);if(c)c.textContent='Step '+(i+1)+' of '+n+'. '+s};
const stepper=(k,n,draw,label,ms)=>{if(!$('l8-'+k))return;const an=RD.anim({card:'l8-'+k+'-card',ctl:'l8-'+k+'-ctl',n:n,draw:draw,list:'sx-'+k,label:label,ms:ms||4600});RD.onResize(()=>an.redraw())};

// 0. the app with this lesson's block and wall, and the summary's diagram
reg(()=>{const el=$('l8-sys');if(el)W.draw(el,'systemDiagram',{blocks:['db','stream'],hl:'stream',wall:{at:'stream',label:'two writes'}})});
reg(()=>{const el=$('l8-sumsys');if(el)W.draw(el,'systemDiagram',{blocks:['db','queue','stream'],hl:'stream',notes:{queue:'a table + workers'}})});

// 1. the dual write, both orders
const DW=[
 {cap:'The app must store message 600,812 in Postgres and publish its event to the broker. No transaction covers both.'},
 {t:'Order A',pg:1,a:'COMMIT',cap:'Order A: the transaction commits; the message is stored.'},
 {t:'Order A',pg:1,dead:1,res:'LOST EVENT: stored, never announced',cap:'The app dies before it publishes: the message is stored and no other service will ever hear of it.'},
 {t:'Order B',k:1,a:'publish',cap:'Order B: the event is published while the transaction is still open.'},
 {t:'Order B',k:1,dead:1,res:'PHANTOM EVENT: announced, never stored',cap:'The app dies before the commit: Postgres undoes the transaction, but the event is out.'}];
stepper('dw',DW.length,i=>{const el=$('l8-dw'),s=DW[i],w=wid(el),nar=w<460,bw=nar?w*0.33:150,rw=nar?w*0.46:220,rx=w-rw-4,H=226;let b=DEFS;
  b+=T(6,16,s.t?(s.t+(s.t==='Order A'?': store, then publish':': publish, then store')):'One message, two writes',{fs:12,w:700,fill:'var(--mute)'});
  b+=BX(4,86,bw,56,'The app',[s.dead?['died here','var(--bad)',700]:[s.a||'message 600,812',s.a?'var(--acc)':'var(--mute)',s.a?700:400]],{dead:s.dead});
  b+=BX(rx,32,rw,64,"The app's Postgres",s.pg?[['message 600,812','var(--good)',700],'credit spent']:i>2?[[s.dead?'undone: no message':'transaction open',s.dead?'var(--bad)':'var(--mute)',s.dead?700:400]]:['no message yet'],{c:s.pg?'var(--good)':''});
  b+=BX(rx,122,rw,64,'The broker (Kafka)',s.k?[['"600,812 was sent"','var(--good)',700]]:[[s.dead?'no event':'no event yet',s.dead?'var(--bad)':'var(--mute)',s.dead?700:400]],{c:s.k?'var(--good)':''});
  const x1=4+bw+4,x2=rx-5;
  b+=AR(x1,104,x2,66,s.pg?'var(--good)':'var(--line)',{d:s.pg?'':'5 4'})+AR(x1,124,x2,152,s.k?'var(--good)':'var(--line)',{d:s.k?'':'5 4'});
  b+=T(w/2,H-10,s.res||(i?'':'both, or neither: that is the goal'),{fs:13,a:'middle',w:700,fill:s.res?'var(--bad)':'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l8-dw-cap',i,DW.length,s.cap)},'Dual write step');

// 2. a queue and a log
const LG=[
 {q:0,cap:'Six entries in a queue and in a log. In the log each entry has an offset, 0 to 5.'},
 {q:2,cap:'The queue: jobs 0 and 1 are done and gone from it.'},
 {q:2,r:[['usage service',4,'var(--c1)']],cap:'The log: the usage service has read offsets 0 to 3 and will read 4 next. All six entries are still there.'},
 {q:2,r:[['usage service',4,'var(--c1)'],['search service',2,'var(--c4)']],cap:'The search service will read offset 2 next. Each reader has its own place.'},
 {q:2,r:[['usage service',4,'var(--c1)'],['search service',2,'var(--c4)'],['new service',0,'var(--good)']],cap:'A new service starts at offset 0 and can read everything the log still keeps.'}];
stepper('lg',LG.length,i=>{const el=$('l8-lg'),s=LG[i],w=wid(el),x0=4,cw=(w-8)/6.6,ch=38,H=270;let b=DEFS;
  b+=T(x0,16,'Job queue: each job is done once',{fs:12,w:700});
  for(let k=0;k<6;k++){const gone=k<s.q;b+=R(x0+k*cw,24,cw-4,ch,gone?'none':'var(--c2)',{rx:5,op:gone?1:0.75,s:gone?'var(--line)':''});b+=T(x0+k*cw+(cw-4)/2,24+ch/2+4,gone?'done':'job '+k,{fs:11,a:'middle',fill:gone?'var(--mute)':'#fff',w:600})}
  const y=106;b+=T(x0,y-10,'Log: entries stay, readers move',{fs:12,w:700});
  for(let k=0;k<6;k++){b+=R(x0+k*cw,y,cw-4,ch,'var(--c1)',{rx:5,op:0.75});b+=T(x0+k*cw+(cw-4)/2,y+ch/2+4,'e'+k,{fs:11,a:'middle',fill:'#fff',w:600})+T(x0+k*cw+(cw-4)/2,y+ch+14,k,{fs:11,a:'middle',fill:'var(--mute)'})}
  b+=T(w-4,y+ch+14,'offset',{fs:10.5,a:'end',fill:'var(--mute)'});
  (s.r||[]).forEach((r,j)=>{const x=x0+r[1]*cw+(cw-4)/2,yy=y+ch+36+j*26;b+=AR(x,yy+4,x,y+ch+19,r[2]);b+=T(r[1]>3?x-8:x+8,yy+4,(w<460?r[0].replace(/^(usage|search) service/,'$1'):r[0])+': next '+r[1],{fs:11.5,w:700,fill:r[2],a:r[1]>3?'end':'start',cls:'halo'})});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l8-lg-cap',i,LG.length,s.cap)},'Log step');

// 4. a consumer group: partitions, saved offsets, a death, a rebalance
const CG=[
 {o:[0,0,0],c:['1'],sv:[2,2,2],cap:'One consumer in the group reads all three partitions. The dark mark is the saved offset.'},
 {o:[0,1,2],c:['1','2','3'],sv:[3,3,3],cap:'Two more join; the partitions are dealt out again, one each.'},
 {o:[0,1,2],c:['1','2','3','4'],sv:[4,4,4],cap:'A fourth consumer gets no partition: one reader per partition and group.'},
 {o:[0,1,2],c:['1','2','3','4'],sv:[6,4,6],dead:1,rd:6,cap:'Consumer 2 dies. It had read two events past its saved offset. Nobody reads partition 1 now.'},
 {o:[0,3,2],c:['1','2','3','4'],sv:[8,4,8],dead:1,rd:6,re:1,cap:'After the session timeout consumer 4 gets partition 1 and starts at the saved offset: two events are read again.'}];
stepper('cg',CG.length,i=>{const el=$('l8-cg'),s=CG[i],w=wid(el),nar=w<460,cb=nar?92:120,pw=w-cb-(nar?46:84),n=9,cw=(pw-26)/n,H=256;let b=DEFS;
  b+=T(4,14,'Topic messages',{fs:12,w:700})+T(w-4,14,'Group "usage"',{fs:12,w:700,a:'end'});
  const py=p=>34+p*70,cy=c=>30+c*52;
  for(let p=0;p<3;p++){const y=py(p);b+=T(4,y+20,'P'+p,{fs:12,w:700});
    for(let k=0;k<n;k++){const done=k<s.sv[p],mid=p===1&&s.rd&&k>=s.sv[p]&&k<s.rd;b+=R(26+k*cw,y,cw-2,30,mid?'var(--bad)':done?'var(--c1)':'var(--soft)',{rx:3,op:mid?0.6:done?0.75:1,s:'var(--line)'})}
    const x=26+s.sv[p]*cw-1;b+=L(x,y-5,x,y+37,'var(--ink)',{w:2.4})+T(x,y+48,'saved: '+s.sv[p],{fs:10.5,a:'middle',fill:'var(--mute)'})}
  if(s.rd)b+=T(26+s.rd*cw+4,py(1)+20,s.re?'read twice':nar?'not saved':'read, not saved',{fs:10.5,fill:'var(--bad)',w:700,cls:'halo'});
  s.c.forEach((c,k)=>{const dead=s.dead&&k===1,idle=s.o.indexOf(k)<0&&!dead;b+=BX(w-cb-3,cy(k),cb,42,'consumer '+c,[[dead?'died':idle?'idle':'reads P'+s.o.map((q,p)=>q===k?p:-1).filter(p=>p>=0).join(', P'),dead?'var(--bad)':idle?'var(--c4)':'var(--mute)',dead||idle?700:400]],{dead:dead})});
  s.o.forEach((k,p)=>{const cut=s.dead&&k===1;b+=L(26+n*cw+2,py(p)+15,w-cb-5,cy(k)+21,cut?'var(--bad)':'var(--c1)',{w:2,d:cut?'4 4':''})});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l8-cg-cap',i,CG.length,s.cap)},'Consumer group step');

// 4b. the delay of consumer 2's partition by the second an event was sent
reg(()=>{const el=$('l8-gap');if(!el||!D.gap)return;const w=wid(el),nar=w<560,H=250,m={l:42,r:14,t:16,b:38},pw=w-m.l-m.r,ph=H-m.t-m.b,xm=80,ym=50,sx=v=>m.l+pw*v/xm,sy=v=>m.t+ph*(1-v/ym);let b='';
  [0,10,20,30,40,50].forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),'var(--line)')+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:'var(--mute)'})});
  [0,20,40,60,80].forEach(v=>{b+=T(sx(v),H-m.b+15,v,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,H-6,'second in which the event was sent',{fs:11,a:'middle',fill:'var(--mute)'})+T(11,m.t+ph/2,'longest wait to be read (s)',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  b+=L(sx(20),m.t,sx(20),H-m.b,'var(--ink)',{d:'4 3'})+T(sx(20)-5,m.t+10,nar?'stops':'consumer 2 goes',{fs:11,a:'end',fill:'var(--ink)',w:600});
  const S=(a,c)=>{b+='<polyline fill="none" stroke="'+c+'" stroke-width="2.4" stroke-linejoin="round" points="'+a.map((v,k)=>r1(sx(k+0.5))+','+r1(sy(v))).join(' ')+'"/>'};
  S(D.gap.killed,'var(--bad)');S(D.gap.stopped,'var(--good)');
  const pk=Math.max(...D.gap.killed),k=D.gap.killed.indexOf(pk);b+=T(sx(k)+(nar?10:14),sy(pk)+6,'killed, default settings: '+pk.toFixed(1)+' s',{fs:11.5,w:700,fill:'var(--bad)',cls:'halo'});
  b+=T(sx(44),sy(0)-9,'stopped cleanly',{fs:11.5,w:700,a:'end',fill:'var(--good)',cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Longest wait by second of sending: a killed consumer against a clean stop')});

// 5. the outbox: processes on the left, stores on the right
const OB=[
 {cap:'Three processes on the left, three stores on the right. Nothing sent yet.'},
 {m:1,o:1,A:'one COMMIT',on:'a',cap:'One transaction stores the message and its event.'},
 {m:1,o:1,dA:1,cap:'The app dies. The event is a row in the outbox: nothing is lost.'},
 {m:1,o:1,k:1,R:'publishes',on:'rk',cap:'The relay reads the unpublished row and publishes the event.'},
 {m:1,o:1,k:1,dR:1,cap:'The relay dies before it marks the row, which still says "unpublished".'},
 {m:1,o:2,k:2,R:'again, then marks',on:'rkm',cap:'A new relay publishes the event again and marks the row. Kafka has it twice.'},
 {m:1,o:2,k:2,u:1,U:'counts it',on:'ku',cap:'The usage service stores the id and adds 1, in one transaction.'},
 {m:1,o:2,k:2,u:1,U:'id known: skips',on:'k',cap:'The second copy: the id is already there, so nothing changes. The message is billed once.'}];
stepper('ob',OB.length,i=>{const el=$('l8-ob'),s=OB[i],w=wid(el),nar=w<460,lw=nar?w*0.34:150,rw=nar?w*0.5:240,rx=w-rw-4,H=300,Y=[24,118,212],h=74;let b=DEFS;
  const on=k=>(s.on||'').indexOf(k)>=0,x1=4+lw+4,x2=rx-5,g='var(--good)',q='var(--line)';
  b+=T(6,14,'processes',{fs:11,fill:'var(--mute)'})+T(w-6,14,'stores',{fs:11,fill:'var(--mute)',a:'end'});
  b+=BX(4,Y[0]+8,lw,58,'The app',[s.dA?['died','var(--bad)',700]:[s.A||(s.k?'running again':'sends'),s.A?g:'var(--mute)',s.A?700:400]],{dead:s.dA});
  b+=BX(4,Y[1]+8,lw,58,'The relay',[s.dR?['died','var(--bad)',700]:[s.R||'waits',s.R?g:'var(--mute)',s.R?700:400]],{dead:s.dR});
  b+=BX(4,Y[2]+8,lw,58,'Usage service',[[s.U||'waits',s.U?g:'var(--mute)',s.U?700:400]]);
  b+=BX(rx,Y[0],rw,h,"The app's Postgres",[[s.m?'messages: 600,812':'messages: -',s.m?g:'var(--mute)',s.m?600:400],[s.o===2?'outbox: 600,812, published':s.o?'outbox: 600,812, unpublished':'outbox: -',s.o===2?g:s.o?'var(--c4)':'var(--mute)',s.o?600:400]],{c:s.on==='a'?g:''});
  b+=BX(rx,Y[1],rw,h,'Kafka, topic messages',s.k?Array(s.k).fill(['600,812 was sent',g,600]):['no events'],{c:on('r')?g:''});
  b+=BX(rx,Y[2],rw,h,nar?"Usage's Postgres":"The usage service's Postgres",[[s.u?'counted: 600,812':'counted: -',s.u?g:'var(--mute)',s.u?600:400],[s.u?"user 7's bill: 1 message":"user 7's bill: 0",s.u?g:'var(--mute)',s.u?600:400]],{c:on('u')?g:''});
  b+=AR(x1,Y[0]+37,x2,Y[0]+37,on('a')?g:q)+AR(x2+3,Y[0]+66,x1,Y[1]+22,on('r')?g:q)+AR(x1,Y[1]+42,x2,Y[1]+42,on('r')?g:q)+AR(x2+3,Y[1]+66,x1,Y[2]+22,on('k')&&!on('r')?g:q)+AR(x1,Y[2]+42,x2,Y[2]+42,on('u')?g:q);
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l8-ob-cap',i,OB.length,s.cap)},'Outbox step');

// 6. the saga
const SG=[
 {st:'charge',cap:'The request stored a saga for user 7; its first step is charge.'},
 {st:'raise_quota',A:'did: charge',p:1,on:0,cap:'Worker A claims the saga, charges the card and records the next step.'},
 {st:'raise_quota',dA:1,p:1,cap:'Worker A dies. The row says: next is raise_quota.'},
 {st:'raise_quota',dA:1,B:'claims the saga',p:1,cap:'The lease has run out; worker B takes the saga and continues at raise_quota.'},
 {st:'refund',dA:1,B:'called raise_quota',p:1,u:1,on:1,cap:'The usage service refuses: the account is suspended. The next step is refund.'},
 {st:'refused',dA:1,B:'did: refund',p:2,u:1,on:0,end:1,cap:'The refund is made and the saga ends as refused: not upgraded, not charged.'}];
stepper('sg',SG.length,i=>{const el=$('l8-sg'),s=SG[i],w=wid(el),nar=w<460,lw=nar?w*0.42:190,rw=nar?w*0.42:210,rx=w-rw-4,H=278,Y=[24,112,200],h=62;let b=DEFS;const g='var(--good)',bad='var(--bad)';
  b+=T(6,14,"the app's side",{fs:11,fill:'var(--mute)'})+T(w-6,14,'the services',{fs:11,fill:'var(--mute)',a:'end'});
  b+=BX(4,Y[0],lw,h,'sagas: row 7',[['step: '+s.st,s.end?bad:'var(--acc)',700],s.end?'finished':'user 7, to Pro'],{c:'var(--acc)',f:'var(--acc2)'});
  b+=BX(4,Y[1],lw,h,'Worker A',[s.dA?['died',bad,700]:[s.A||'idle',s.A?g:'var(--mute)',s.A?700:400]],{dead:s.dA});
  b+=BX(4,Y[2],lw,h,'Worker B',[[s.B||'idle',s.B?g:'var(--mute)',s.B?700:400]]);
  b+=BX(rx,Y[0],rw,h,'Payments service',s.p===2?[['charged, refunded: $0',g,700]]:s.p?[['charged $20',g,700]]:['no charge'],{c:s.on===0?g:''});
  b+=BX(rx,Y[1],rw,h,'Usage service',s.u?[['REFUSED: suspended',bad,700],'quota stays 1,000']:['quota 1,000'],{c:s.on===1?bad:''});
  b+=BX(rx,Y[2],rw,h,'E-mail service',['no receipt']);
  if(s.on!=null){const yy=s.B?Y[2]:Y[1];b+=AR(4+lw+4,yy+30,rx-5,Y[s.on]+34,s.on===1?bad:g)}
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l8-sg-cap',i,SG.length,s.cap)},'Saga step');
})();
