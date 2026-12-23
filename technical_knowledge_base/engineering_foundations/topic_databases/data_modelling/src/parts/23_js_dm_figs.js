// ---- Reading: the lesson's figures (dm-f0 to dm-f9). Data: the course's small tables (DBW_SMALL) and the recorded run of the filling (DMFILL); check_numbers.py checks the counts ----
(function(){
'use strict';
const S=DBW_SMALL.tables,T=DBW.text,$=id=>document.getElementById(id);
const get=(t,...c)=>S[t].rows.map(r=>c.map(k=>r[S[t].columns.indexOf(k)]));
const U=get('users','id','user_name','city','country','email').map(([id,name,city,country,email])=>({id,name,city,country,email}));
const MO=get('models','id','model_name','credits_per_token').map(([id,name,price])=>({id,name,price}));
const C=get('chats','id','user_id','model_id','title').map(([id,user,model,title])=>({id,title,user:U.find(u=>u.id===user),model:MO.find(m=>m.id===model)}));
const M=get('messages','id','chat_id','tokens').map(([id,chat,tokens])=>({id,tokens,chat:C.find(c=>c.id===chat)}));
const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r===undefined?6:o.r)+'" fill="'+(o.fill||'var(--card)')+'" stroke="'+(o.st||'var(--dim)')+'"'+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.dash?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
const line=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(o.st||'var(--dim)')+'" stroke-width="'+(o.sw||1.6)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
const arrow=(x1,y1,x2,y2,o)=>{const a=Math.atan2(y2-y1,x2-x1),h=8,f=s=>line(x2,y2,x2-h*Math.cos(a+s),y2-h*Math.sin(a+s),o);return line(x1,y1,x2,y2,o)+f(.45)+f(-.45)};
const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',YES=mix('var(--c1)',26),NO=mix('var(--bad)',18),WAIT=mix('var(--c5)',26),OFF='var(--soft)',MU='var(--mute)';
const cap=s=>'<p class="dm-cap an-cap">'+s+'</p>';
const fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};d();RD.onRender(d);RD.onResize(d);return d};
const RED=[];   // the steppers' drawings, redrawn when the window changes

// 0 one person, two cities
fig('dm-f0',W=>{const R=M.filter(m=>m.chat.user.id===1),w=Math.min(W,440),h=32;let b=T(8,13,'message_id',{fs:12.5,fill:MU})+T(w*.4,13,'user_name',{fs:12.5,fill:MU})+T(w*.7,13,'city',{fs:12.5,fill:MU});
  R.forEach((m,i)=>{const y=22+i*(h+4),old=m.id>4;b+=box(1,y,w-2,h,{fill:old?NO:YES,st:old?'var(--bad)':'var(--c1)',sw:old?2:1})+T(10,y+21,m.id,{fs:14})+T(w*.4,y+21,'Emma',{fs:14})+T(w*.7,y+21,old?'Berlin':'Hamburg',{fs:14,w:700})});
  return DBW.svg(w,22+5*(h+4),b,'Emma has five rows: messages 1 to 4 say Hamburg, message 6 says Berlin')});

// 1 the three accidents
let k1='u';
const f1=fig('dm-f1',W=>{const w=Math.min(W,440),h=25;let b='';[['message_id',.02],['user_name',.36],['city',.68]].forEach(([t,x])=>{b+=T(w*x+4,13,t,{fs:12.5,fill:MU})});
  const R=M.map(m=>({id:m.id,n:m.chat.user.name,c:k1==='u'&&m.chat.user.id===1&&m.id<=4?'Hamburg':m.chat.user.city,k:k1==='u'?(m.chat.user.id!==1?'':m.id<=4?'new':'bad'):k1==='d'&&m.id===5?'gone':''}));if(k1==='i')R.push({id:'NULL',n:'Oskar',c:'Berlin',k:'bad'});
  R.forEach((r,i)=>{const y=20+i*(h+3),f={new:[YES,'var(--c1)'],bad:[NO,'var(--bad)'],gone:['none','var(--bad)']}[r.k]||['var(--card)','var(--line)'];b+=box(1,y,w-2,h,{fill:f[0],st:f[1],sw:r.k?1.8:1,dash:r.k==='gone'||(k1==='i'&&r.k==='bad'),r:5});
    [[r.id,.02],[r.n,.36],[r.c,.68]].forEach(([t,x])=>{b+=T(w*x+4,y+17,t,{fs:13.5,w:r.k?700:400,fill:r.k==='gone'?MU:'var(--ink)'})});if(r.k==='gone')b+=line(8,y+h/2,w-10,y+h/2,{st:'var(--bad)'})});
  return DBW.svg(w,20+9*(h+3),b,{u:'Update: four of Emma\'s five rows say Hamburg, one says Berlin',i:'Insert: a ninth row for Oskar without a message',d:'Delete: the only row with Lucia is gone'}[k1])+
    cap({u:'<b>Update anomaly.</b> Five copies of one fact. Four were changed, message 6 was missed.',i:'<b>Insert anomaly.</b> Oskar has no message. The row that holds him is a message that nobody sent.',d:'<b>Delete anomaly.</b> The only row that knew Lucia\'s name and city goes with her message.'}[k1])});
RD.seg($('dm-s1'),v=>{k1=v;f1()});

// 2 taking the wide table apart
const KIND={m:['message','var(--c1)'],c:['chat','var(--c4)'],u:['user','var(--c3)'],d:['model','var(--c5)']};
const f2=i=>{const el=$('dm-f2'),W=RD.width(el),w=Math.min(W,470),h=20,fs=12.5;let b='';
  const cell=(k,x,y,cw,t,o)=>box(x,y,cw-2,h-2,Object.assign({fill:mix(KIND[k][1],24),st:'none',r:3},o||{}))+T(x+5,y+13.5,t,{fs});
  const cols=i<3?[['m',.15],['c',.31],['u',i<1?.31:.31],['d',.23]]:[['m',.3],['c',.4]];let x=0;const uni=[...new Map(M.map(m=>[m.chat.title,m.chat])).values()];
  b+=T(0,12,i<3?'everything: 8 rows':'messages: 8 rows',{fs:13,w:700});
  cols.forEach(([k,f])=>{const cw=f*w;M.forEach((m,r)=>{const y=20+r*h,c=m.chat;let t,ref=false;
      if(k==='m')t='id '+m.id;if(k==='c'){t=c.title;ref=i>=3}if(k==='u'){ref=i>=1;t=ref?c.user.name:c.user.name+', '+c.user.city}if(k==='d'){ref=i>=2;t=ref?c.model.name:c.model.name+', '+c.model.price}
      b+=cell(k,x,y,cw,t,ref?{fill:'none',st:KIND[k][1]}:{})});x+=cw});
  const small=(k,X,Y,cw,title,R,on)=>{b+=on?T(X,Y,title,{fs:13,w:700})+R.map((t,r)=>cell(k,X,Y+7+r*h,cw,t,{c:'rd-new'})).join(''):box(X,Y-10,cw-2,3*h+16,{fill:'none',st:'var(--line)',dash:true})};
  const us=[...new Set(uni.map(c=>c.user))].sort((p,q)=>p.id-q.id),md=[...new Set(uni.map(c=>c.model))].sort((p,q)=>p.id-q.id);
  small('u',0,208,w*.56,'users: 3 rows',us.map(u=>u.name+', '+u.city+', '+u.country),i>=1);small('d',w*.6,208,w*.4,'models: 3 rows',md.map(m=>m.name+', '+m.price),i>=2);
  if(i>=3){b+=T(0,296,'chats: 4 rows',{fs:13,w:700});uni.forEach((c,r)=>{const y=303+r*h;b+=cell('c',0,y,w*.4,c.title,{c:'rd-new'})+cell('u',w*.4,y,w*.27,c.user.name,{fill:'none',st:KIND.u[1]})+cell('d',w*.67,y,w*.3,c.model.name,{fill:'none',st:KIND.d[1]})})}else b+=box(0,286,w-2,96,{fill:'none',st:'var(--line)',dash:true});
  el.innerHTML='<p class="dm-n dm-key">'+Object.values(KIND).map(([t,c])=>'<span style="--k:'+c+'">'+t+'</span>').join('')+'</p>'+DBW.svg(w,386,b,'Step '+(i+1)+' of taking the wide table apart')+cap(['Filled: a fact. The user and the model are repeated in row after row.','Each city now stands once. The row keeps only the name, an outline: a pointer to the user.','Each price stands once.','User and model are decided by the chat, so both pointers move there.','Outlines are pointers, filled cells are facts. Each fact is filled in one place.'][i])};
RD.anim({card:'dm-c2',ctl:'dm-k2',n:5,draw:f2,list:'sx-2',ms:4600,label:'Step of taking the table apart'});RED.push(['dm-k2',f2]);

// 3 the bill that changed
fig('dm-f3',W=>{const st=M.filter(m=>m.chat.id===1).reduce((a,m)=>a+m.tokens,0),la=M.find(m=>m.chat.id===2).tokens*20,k=(W-58)/400;let b='';
  [['price 5',5,0],['price now 6, today\'s price',6,1],['price now 6, price at the time',5,0]].forEach(([t,p,bad],i)=>{const y=i*66,a=st*p,c=bad?'var(--bad)':'var(--c1)';b+=T(1,y+13,t,{fs:13,w:700})+box(1,y+20,a*k,30,{fill:bad?NO:YES,st:c,r:3})+T(1+a*k/2,y+40,st+' × '+p+' = '+a,{fs:13,a:'middle'})+box(1+a*k,y+20,la*k,30,{fill:'var(--soft)',st:c,r:3})+T(1+a*k+la*k/2,y+40,la,{fs:13,a:'middle'})+T(W-1,y+41,a+la,{fs:17,w:700,a:'end',fill:bad?'var(--bad)':'var(--ink)'})});
  return DBW.svg(W,186,b,'330 credits at the old price, 376 with today\'s price, 330 with the price at the time')});

// 4 one to many, many to many
const PAIRS=[[1,3,'read'],[1,4,'write'],[4,1,'read']];
fig('dm-f4',W=>{const h=26,g=6,uw=66,cw=Math.min(128,W*.36),X=W-cw-1,pw=62,px=uw+(X-uw)/2-pw/2;let b=T(0,13,'users',{fs:12.5,fill:MU})+T(W-1,13,'chats',{fs:12.5,fill:MU,a:'end'});
  const uy=i=>24+i*(h+g)+14,cy=i=>24+i*(h+g);
  C.forEach((c,i)=>{b+=line(uw+1,uy(c.user.id-1)+h/2,X,cy(i)+h/2,{st:'var(--c1)',sw:2})});
  U.forEach((u,i)=>{b+=box(1,uy(i),uw,h,{r:5})+T(8,uy(i)+18,u.name,{fs:13})});C.forEach((c,i)=>{b+=box(X,cy(i),cw,h,{r:5})+T(X+7,cy(i)+18,c.title,{fs:12.5})});
  const o=214;b+=T(0,o,'guests',{fs:12.5,fill:MU})+T(px+pw/2,o,'chat_guests',{fs:12.5,fill:MU,a:'middle'})+T(W-1,o,'chats',{fs:12.5,fill:MU,a:'end'});
  const gu=[3,4,1],gy=i=>o+12+i*(h+10),ch=[[1,o+30],[4,o+84]];
  PAIRS.forEach(([c,u,p],i)=>{b+=line(px,gy(i)+h/2,uw+1,gy(gu.indexOf(u))+h/2,{st:'var(--c1)',sw:2})+line(px+pw,gy(i)+h/2,X,ch.find(q=>q[0]===c)[1]+h/2,{st:'var(--c1)',sw:2})});
  PAIRS.forEach(([c,u,p],i)=>{b+=box(px,gy(i),pw,h,{fill:YES,st:'var(--c1)',r:5})+T(px+pw/2,gy(i)+18,p,{fs:12.5,a:'middle'})});
  gu.forEach((u,i)=>{b+=box(1,gy(i),uw,h,{r:5})+T(8,gy(i)+18,U[u-1].name,{fs:13})});ch.forEach(([c,y])=>{b+=box(X,y,cw,h,{r:5})+T(X+7,y+18,C[c-1].title,{fs:12.5})});
  return DBW.svg(W,o+118,b,'One to many: each chat has one line to its user. Many to many: three pairs in chat_guests')});

// 5 the email as a key, a number as a key
fig('dm-f5',W=>{const w=Math.min(W,440),h=30;let b='';const row=(y,l,v,hot)=>box(1,y,w-2,h,{fill:hot?NO:'var(--card)',st:hot?'var(--bad)':'var(--line)',r:5})+T(10,y+20,l,{fs:13})+T(w-10,y+20,v,{fs:13,w:hot?700:400,a:'end'});
  const E=C.filter(c=>c.user.id===1),part=(y,t,R)=>{b+=T(1,y+13,t,{fs:13,w:700});R.forEach((r,i)=>{b+=row(y+22+i*(h+4),...r)})};
  part(0,'key: the email. 3 rows to change',[['Emma',U[0].email,1],...E.map(c=>[c.title,U[0].email,1])]);
  part(142,'key: a number. 1 row to change',[['1  Emma',U[0].email,1],...E.map(c=>[c.title,'user_id 1',0])]);
  return DBW.svg(w,268,b,'With the email as key three rows hold it; with a number one row does')});

// 6 many programs, one gate
fig('dm-f6',W=>{const pw=Math.min(118,W*.33),gw=14,gx=W*.56,tw=Math.min(96,W-gx-gw-34),tx=W-tw-1;let b='';
  [['the app','checks first',1],['a script','no check',0],['a notebook','no check',0]].forEach(([t,s,ok],i)=>{const y=i*66;b+=box(1,y+2,pw,50,{fill:OFF,st:'var(--line)'})+T(1+pw/2,y+23,t,{fs:13.5,w:600,a:'middle'})+T(1+pw/2,y+41,s,{fs:12.5,a:'middle',fill:MU})+arrow(pw+7,y+27,gx-5,y+27,{st:ok?'var(--c1)':'var(--bad)',sw:2});if(!ok)b+=T((pw+gx)/2,y+20,'asistant',{fs:12,a:'middle',fill:'var(--bad)'})});
  b+=box(gx,2,gw,182,{fill:mix('var(--c1)',60),st:'var(--c1)',r:4})+arrow(gx+gw+4,27,tx-4,27,{st:'var(--c1)',sw:2})+box(tx,2,tw,182)+T(tx+tw/2,88,'messages',{fs:13.5,w:700,a:'middle'})+T(tx+tw/2,108,'8 rows',{fs:12.5,a:'middle',fill:MU})+T(gx+gw/2,204,'the rules of the table',{fs:12.5,a:'middle'});
  return DBW.svg(W,212,b,'The app, a script and a notebook write to messages; the rules of the table refuse the misspelt sender from the last two')});

// 7 one moment, two calendars: hours are counted from 2 March 12:00 UTC
fig('dm-f7',W=>{const w=Math.min(W,470),H=32,x=h=>1+(w-2)*h/H,m=20.5;let b='';
  [['UTC',12,'08:30'],['Honolulu',22,'22:30']].forEach(([t,mid,clock],i)=>{const y=34+i*78;b+=T(1,y,t,{fs:13,w:700})+box(1,y+8,x(mid)-1,38,{fill:m<mid?YES:OFF,st:m<mid?'var(--c1)':'var(--line)',r:3})+box(x(mid),y+8,w-1-x(mid),38,{fill:m<mid?OFF:YES,st:m<mid?'var(--line)':'var(--c1)',r:3})+T(x(mid)/2,y+32,'2 March',{fs:13,a:'middle'})+T((x(i?mid:m)+w)/2,y+32,'3 March',{fs:13,a:'middle'})+T(x(m)+(i?-6:6),y,clock,{fs:13,w:700,a:i?'end':'start',fill:'var(--bad)'})});
  b+=line(x(m),16,x(m),172,{st:'var(--bad)',sw:2})+T(x(m),12,'message 5',{fs:12.5,w:700,a:'middle',fill:'var(--bad)'});
  return DBW.svg(w,176,b,'Message 5 falls on 3 March in UTC and on 2 March in Honolulu')});

// 8 the lock queue
const Q8=[[['report']],[['report','app']],[['report'],['migration']],[['report'],['migration','app']],[['migration'],['app'],1]];
const f8=i=>{const el=$('dm-f8'),W=RD.width(el),w=Math.min(W,470),lw=w*.43,rx=w*.57;let b='';const [hold,wait,done]=[Q8[i][0],Q8[i][1]||[],Q8[i][2]];
  const who=(n,x,y,k)=>box(x+8,y,lw-16,54,{fill:k==='w'?WAIT:YES,st:k==='w'?'var(--c5)':'var(--c1)',sw:n==='migration'?2.4:1.2,c:'rd-new'})+T(x+lw/2,y+23,n,{fs:14,w:700,a:'middle'})+T(x+lw/2,y+42,{report:'"reading"',app:'"reading"',migration:'"mine alone"'}[n],{fs:12.5,a:'middle',fill:MU});
  b+=T(lw/2,14,done?'served in turn':'using messages',{fs:13,w:700,a:'middle'})+box(1,22,lw-2,138,{fill:'none',st:'var(--dim)'})+T(rx+lw/2,14,'waiting in line',{fs:13,w:700,a:'middle'})+box(rx,22,lw-2,138,{fill:'none',st:wait.length&&!done?'var(--c5)':'var(--line)',dash:true});
  if(done)b+=who('migration',0,31,'h')+who('app',0,95,'h')+T(rx+lw/2,95,'nobody',{fs:13,a:'middle',fill:MU});else{hold.forEach((n,k)=>{b+=who(n,0,31+k*64,'h')});if(!wait.length)b+=T(rx+lw/2,95,'nobody',{fs:13,a:'middle',fill:MU});
    wait.forEach((n,k)=>{b+=who(n,rx,31+k*64,'w')});if(wait.length)b+=arrow(rx-3,58,lw+4,58,{st:'var(--c5)',sw:2});if(wait.length>1)b+=arrow(rx+lw/2,94,rx+lw/2,87,{st:'var(--c5)',sw:2})}
  el.innerHTML=DBW.svg(w,164,b,['The report uses the table','The report and the app use the table together','The migration waits for the report','The migration waits for the report, the app waits for the migration','The report has committed, both are served'][i])+
    '<div class="dm-kv"><div><span>report</span><b>'+(done?'committed':'open')+'</b></div><div><span>migration</span><b>'+(i<2?'not started':done?'done':'waits for report')+'</b></div><div><span>app</span><b>'+(i<1||i===2?'no request':i===1?'answered':done?'answered':'waits for migration')+'</b></div></div>'+
    cap(['"I am reading" does not keep other readers out.','Two readers at once. This is a normal day.','The migration cannot share the table. It waits, at the head of the line.','The report is not in the app\'s way. The migration stands in front of it, so the app waits.','One COMMIT, and the whole line moves.'][i])};
RD.anim({card:'dm-c8',ctl:'dm-k8',n:5,draw:f8,list:'sx-8',ms:4600,label:'Step of the lock queue'});RED.push(['dm-k8',f8]);

// 9 the filling
const B=DMFILL.batches,num=n=>Number(n).toLocaleString('en-US');
const f9=i=>{const el=$('dm-f9'),W=RD.width(el),g=3,nw=44,w=(W-nw-8-9*g)/10,n=[0,0,4,10,10][i],left=n?B[n-1][3]:DMFILL['empty after ADD COLUMN'];let b=T(1,13,'old messages, 10,000 in each block',{fs:12.5,fill:MU})+T(W-1,13,'new',{fs:12.5,fill:MU,a:'end'});
  B.forEach((q,k)=>{const x=1+k*(w+g),on=k<n;b+=box(x,22,w,60,{fill:on?YES:'none',st:on?'var(--c1)':'var(--dim)',dash:!on,r:4,c:on?'rd-new':''})});b+=box(W-nw-1,22,nw,60,{fill:i?YES:'none',st:i?'var(--c1)':'var(--line)',dash:!i,r:4,c:i===1?'rd-new':''});
  if(i>2)b+=line(1,90,W-1,90,{st:'var(--good)',sw:4,c:i===3?'rd-new':''})+T(W/2,108,i===4?'the bill reads token_price':'NOT NULL: no gaps from now on',{fs:13,w:700,a:'middle'});
  el.innerHTML=DBW.svg(W,114,b,'Step '+(i+1)+': '+num(left)+' old messages without a price')+'<div class="dm-kv"><div><span>old rows without a price</span><b>'+num(left)+'</b></div><div><span>new rows</span><b>'+(i?'have a price':'none yet')+'</b></div></div>'+
    cap(['Dashed: NULL. The column is there and holds nothing.','The first release writes the price with each message. The old rows are still empty.','Shown after 4 of 10 batches. Between two batches, everybody else gets their turn.','All 10 batches are done, and the rule is in place.','The second release is running. Its bill multiplies by the price in each message.'][i])};
RD.anim({card:'dm-c9',ctl:'dm-k9',n:5,draw:f9,list:'sx-9',ms:4200,label:'Step of the change'});RED.push(['dm-k9',f9]);
RED.forEach(([k,f])=>RD.onResize(()=>f(+$(k+'-s').value)));

// the course strip, the live boxes
$('dm-strip').innerHTML=DBW.strip({lesson:3});
document.querySelectorAll('.dm-box .dm-go').forEach(g=>{g.addEventListener('click',()=>{const d=g.closest('.dm-box'),q=DMQ[d.dataset.q],l=d.querySelector('.dm-live');d.querySelectorAll('.dm-sql,.dm-a,.dm-go').forEach(e=>{e.hidden=true});DBW.sqlBox(l,{sql:q.sql,pg:q.pg,setup:q.setup,auto:true});l.querySelector('textarea').focus({preventScroll:true})})});
DBW.sqlBox($('dm-lab'),{sql:'-- write your tables here, then insert a row and ask for it\nCREATE TABLE documents (\n  id    INTEGER PRIMARY KEY,\n  title TEXT NOT NULL\n);',rows:9});
})();
