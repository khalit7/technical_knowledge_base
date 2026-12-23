// The figures of lesson 11, 2D, from 50_js_rp_data.js (RPD, recorded) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.RPD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.RPD,r1=x=>Math.round(x*10)/10,M='var(--mute)',S='var(--soft)',C='var(--card)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',V='var(--c4)',Q='var(--dim)',nf=n=>Number(n).toLocaleString('en-US');
  $('rp-strip').innerHTML=DBW.strip({lesson:11});$('rp-place').textContent=DBW.place(11);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="6 5"':'')+'/>';
  const arrow=(x1,y1,x2,y2,c,d)=>{const l=Math.hypot(x2-x1,y2-y1),u=(x2-x1)/l,v=(y2-y1)/l;return line(x1,y1,x2-u*9,y2-v*9,c,2.5,d)+'<path d="M'+r1(x2)+' '+r1(y2)+' L'+r1(x2-u*11-v*6)+' '+r1(y2-v*11+u*6)+' L'+r1(x2-u*11+v*6)+' '+r1(y2-v*11-u*6)+' Z" fill="'+c+'"/>'};
  const cross=(x,y,r,c)=>line(x-r,y-r,x+r,y+r,c,3.5)+line(x-r,y+r,x+r,y-r,c,3.5);
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const step=(k,n,label,draw,ms)=>{if(!$('rp-fig-'+k))return;const el=$('rp-dr-'+k),a=RD.anim({card:'rp-fig-'+k,ctl:'rp-ctl-'+k,n,ms:ms||5000,label,list:'rp-sx-'+k,draw:i=>{el.innerHTML=draw(RD.width(el),i)}});RD.onResize(()=>a.redraw())};
  const N=D.pitr.n,back=nf(N[4]-N[3]);

  // ---- the puzzle: both servers, before and after
  fig('rp-puz',W=>{let b='',y=0;[['Primary',B],['Standby',V]].forEach(([n,c])=>{b+=T(1,y+15,n,{fs:14,w:700});[['14:01:59',N[1],0],['14:02:01',N[2],1]].forEach(([t,v,k],i)=>{const y0=y+24+i*32,x0=66,w=(W-x0-2)*v/N[1];b+=T(1,y0+18,t,{fs:12.5,fill:M})+rect(x0,y0,W-x0-1,26,'none',Q,{d:1})+rect(x0,y0,w,26,mix(k?O:c,30),k?O:c)+T(x0+10,y0+18,nf(v)+' rows',{fs:13,w:700})});y+=104});
    return DBW.svg(W,y-6,b,'Primary and standby each have '+nf(N[1])+' rows at 14:01:59 and '+nf(N[2])+' at 14:02:01')});

  // ---- one log, three servers. x: seconds after 14:00
  const tline=(W,i)=>{const nar=W<420,x0=8,x1=W-22,t0=Math.min(-30,D.pitr.bk-12),t1=172,x=t=>x0+(x1-x0)*(t-t0)/(t1-t0),bk=D.pitr.bk,H=338,del=x(120),end=[bk+9,112,124,150,166][i];let b='';
    b+=line(x0,H-24,x1,H-24,M,1);[[0,'14:00'],[60,'14:01'],[120,'14:02']].forEach(([t,s])=>{b+=line(x(t),H-28,x(t),H-20,M,1.5)+T(x(t),H-6,s,{a:'middle',fs:12,fill:M})});
    const lane=(y,n,c,cnt,from,to,o)=>{o=o||{};b+=T(1,y+13,n,{fs:13,w:700})+T(x1,y+13,cnt,{a:'end',fs:13,w:700,fill:o.cc||I});b+=rect(x0,y+22,x1-x0,24,S,'none');if(to>from)b+=rect(x(from),y+22,x(to)-x(from),24,mix(c,o.p||32),c,{c:o.nw?'rd-new':''})};
    const cnt=i<1?nf(N[0]):i<2?nf(N[1]):i<3?nf(N[2]):i<4?nf(N[3]):nf(N[4]);
    lane(0,'Primary: its log',B,cnt+' rows',t0,end,{cc:i===2?X:i===4?G:I});lane(72,'Standby: repeats at once',V,cnt+' rows',t0,end,{cc:i===2?X:i===4?G:I});
    b+=T(1,157,'Archive: log files',{fs:13,w:700});b+=rect(x0,166,x1-x0,24,S,'none');const cuts=[bk,bk+60,bk+120,bk+180,bk+240].map(t=>Math.min(t,end));for(let k=0;k<4;k++)if(cuts[k+1]-cuts[k]>3)b+=rect(x(cuts[k])+1,167,x(cuts[k+1])-x(cuts[k])-2,22,mix(O,20),O,{rx:3});
    b+=rect(x(bk)-7,200,14,18,mix(G,50),G,{rx:2,c:i===0?'rd-new':''})+T(x(bk)+12,214,'backup of the files',{fs:12.5,w:600});
    if(i>=3){b+=T(1,243,'Third server: backup + log',{fs:13,w:700})+T(x1,243,nf(N[1])+' rows',{a:'end',fs:13,w:700,fill:G})+rect(x0,252,x1-x0,24,S,'none')+rect(x(bk),252,x(119)-x(bk),24,mix(G,34),G,{c:i===3?'rd-new':''})+line(x(119),246,x(119),282,G,3)+T(x(119)-6,296,'stops at 14:01:59',{a:'end',fs:12.5,w:600,fill:G})}
    if(i>=2){[[18,50],[90,122],[162,194]].forEach(([a,c])=>{b+=line(del,a,del,c,X,3)});b+=T(del+6,38,'DELETE',{fs:nar?11.5:12.5,w:700,fill:X})+T(del+6,110,'DELETE',{fs:nar?11.5:12.5,w:700,fill:X})}
    if(i===4){const xa=W-7;b+='<g class="rd-new">'+line(x(119)+4,264,xa,264,G,2.5)+line(xa,264,xa,34,G,2.5)+arrow(xa,34,x(166)+2,34,G)+'</g>'+T(W-1,296,nar?back+' back':back+' rows back',{a:'end',fs:12.5,w:700,fill:G})}
    return DBW.svg(W,H,b,['The backup is made and the archive begins','300 messages are written; both servers have '+nf(N[1])+' rows','The DELETE is on the primary, the standby and in the archive; both servers have '+nf(N[2])+' rows','A third server repeats the archived log from the backup to 14:01:59 and has '+nf(N[1])+' rows',back+' rows are copied back; primary and standby have '+nf(N[4])+' rows'][i])};
  step('tl',5,'Step on the time line',tline,6000);fig('rp-tl2',W=>tline(W,3));

  // ---- primary and standby
  const pair=(W,o)=>{const nar=W<420,bw=Math.min(170,W*.4),bh=112,y=46,xb=W-bw-1,mid=(bw+xb)/2+.5;let b='';
    const box=(x,q,c)=>{b+=rect(x,y,bw,bh,q.dead?S:mix(c,14),q.dead?Q:c,{rx:10,sw:q.on?3:1.4,d:q.dead})+T(x+bw/2,y+24,q.n,{a:'middle',fs:nar?12.5:14,w:700,fill:q.dead?M:I});q.l.forEach((l,k)=>{b+=T(x+bw/2,y+48+k*20,l[0],{a:'middle',fs:nar?12:13,w:l[1]?700:400,fill:q.dead?M:l[2]||I})});if(q.dead)b+=cross(x+bw/2,y+90,12,X)};
    box(1,o.a,B);box(xb,o.b,V);
    if(o.link==='on')b+=arrow(bw+7,y+bh/2,xb-6,y+bh/2,O)+T(mid,y+bh/2-12,'log',{a:'middle',fs:13,w:700,fill:O});
    if(o.link==='cut')b+=line(bw+7,y+bh/2,xb-6,y+bh/2,Q,2.5,1)+cross(mid,y+bh/2,9,X);
    const w1=o.wa,w2=o.wb;if(w1)b+=T(1+bw/2,15,w1,{a:'middle',fs:nar?12:13,w:600})+arrow(1+bw/2,21,1+bw/2,y-3,I);if(w2)b+=T(xb+bw/2,15,w2,{a:'middle',fs:nar?12:13,w:600})+arrow(xb+bw/2,21,xb+bw/2,y-3,I);
    b+=T(W/2,y+bh+26,o.say,{a:'middle',fs:nar?12.5:13.5,w:600,fill:o.bad?X:I});return DBW.svg(W,y+bh+38,b,o.say)};
  const st=n=>[[nf(n),1],['messages']];
  fig('rp-sb',W=>pair(W,{a:{n:'Primary',l:[['commits'],['answers at once'],['sends the log']]},b:{n:'Standby',l:[['repeats it'],['can be read'],['refuses writes']]},link:'on',wa:'reads, writes',wb:'reads only',say:'Every change, a moment later'}));
  step('fo',5,'Step of the failover',(W,i)=>pair(W,[
    {a:{n:'Primary',l:st(100000)},b:{n:'Standby',l:st(100000)},link:'on',wa:'writes',say:'Both have the same'},
    {a:{n:'Primary',on:1,l:[['100,500',1,O],['messages']]},b:{n:'Standby',l:st(100000)},link:'cut',wa:'500 writes',say:'500 answered, none of them sent'},
    {a:{n:'Primary',dead:1,l:[['100,500',1],['messages']]},b:{n:'Standby',l:st(100000)},link:'cut',say:'The primary is dead'},
    {a:{n:'Old primary',dead:1,l:[['100,500',1],['messages']]},b:{n:'New primary',on:1,l:[['100,000',1,X],['messages']]},wb:'writes',say:'500 messages are missing',bad:1},
    {a:{n:'Old primary',on:1,l:[['100,500',1],['messages'],['Karim: 40',1,X]]},b:{n:'New primary',on:1,l:[['100,000',1],['messages'],['Karim: 60',1,X]]},wa:'charge 50',wb:'charge 30',say:'Two primaries, two answers',bad:1}][i]));

  // ---- the pool as slots
  step('pl',4,'Second',(W,i)=>{const q=D.pool[i],good=i===3,g=6,cw=(W-2-9*g)/10,ch=Math.min(cw,40),dots=(n,y,c,o)=>{let s='';for(let k=0;k<n;k++)s+='<circle cx="'+r1(9+(k%15)*Math.min(20,(W-10)/15))+'" cy="'+r1(y+Math.floor(k/15)*20)+'" r="6.5" fill="'+(o?'none':mix(c,55))+'" stroke="'+c+'" stroke-width="1.5"/>';return s};let b=T(1,15,(good?'gives_it_back':'keeps_it')+', second '+q.t,{fs:14,w:700});
    b+=T(1,42,'10 connections: '+q.held+' taken',{fs:13,w:600});for(let k=0;k<10;k++)b+=rect(1+k*(cw+g),50,cw,ch,k<q.held?mix(O,45):mix(G,14),k<q.held?O:G,{rx:5,sw:k<q.held?2:1.2});
    let y=50+ch+26;const row=(t,n,c,o)=>{b+=T(1,y,t+': '+n,{fs:13,w:600,fill:n&&c===X?X:I})+dots(n,y+17,c,o);y+=30+20*Math.max(1,Math.ceil(n/15))};
    row('Waiting for a connection',q.wait,X);row('Asking the model without a connection',q.ask,B);row('Answered',q.done,G);b+=T(1,y+2,'At the server: 0 queries running',{fs:13,w:600,fill:M});
    return DBW.svg(W,50+ch+26+3*50+14,b,(good?'gives_it_back':'keeps_it')+', second '+q.t+': '+q.held+' of 10 connections taken, '+q.wait+' requests wait, '+q.ask+' ask the model without a connection, '+q.done+' answered')},5500);

  // ---- 1,000 clients on 20 connections
  fig('rp-bf',W=>{const cols=W<420?40:50,rows=1000/cols,c=(W-2)/cols,q=D.bn;let b=T(1,14,'1,000 clients',{fs:13.5,w:700}),y=22;const run=q.sv_active;for(let k=0;k<1000;k++)b+=rect(1+(k%cols)*c+.7,y+Math.floor(k/cols)*c+.7,c-1.4,c-1.4,k<run?O:mix(B,30),'none',{rx:1});y+=rows*c+8;
    b+=arrow(W/2,y,W/2,y+26,M);y+=30;b+=rect(1,y,W-2,34,mix(V,18),V,{rx:8})+T(W/2,y+22,'PgBouncer',{a:'middle',fs:13.5,w:700});y+=38;b+=arrow(W/2,y,W/2,y+26,M);y+=30;const w=(W-2)/20;for(let k=0;k<20;k++)b+=rect(1+k*w+1.5,y,w-3,22,mix(O,50),O,{rx:3});y+=40;b+=T(1,y,'20 connections, 20 processes at the database',{fs:13.5,w:700});return DBW.svg(W,y+10,b,'1,000 clients, PgBouncer, and 20 connections to the database')});

  // ---- a clock with 12 transaction numbers: past or future by PostgreSQL's rule, the signed difference on the circle (TransactionIdPrecedes)
  fig('rp-ck',W=>{const past=(n,now)=>((n-now)%12+12)%12>=6,R=Math.min(86,W/4-26),H=2*R+92;let b='';
    [[3,W/4],[5,3*W/4]].forEach(([now,cx])=>{const cy=R+44,ok=past(10,now);b+=T(cx,16,'Now is '+now,{a:'middle',fs:14,w:700});for(let n=1;n<=12;n++){const g=n*Math.PI/6,x=cx+R*Math.sin(g),y=cy-R*Math.cos(g),t=n===now?I:past(n,now)?B:Q;b+='<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="13" fill="'+(n===now?I:past(n,now)?mix(B,30):C)+'" stroke="'+(n===10?O:t)+'" stroke-width="'+(n===10?3.5:1.3)+'"/>'+T(x,y+4.5,String(n),{a:'middle',fs:12.5,w:700,fill:n===now?C:I})}
      b+=T(cx,cy-3,'row 10:',{a:'middle',fs:12.5,w:600})+T(cx,cy+14,ok?'past':'future',{a:'middle',fs:13.5,w:700,fill:ok?G:X})+T(cx,H-8,ok?'you see it':'it would vanish',{a:'middle',fs:13,w:700,fill:ok?G:X})});
    return DBW.svg(W,H+18,b+T(1,H+14,'Blue: past. Empty: future. Orange ring: the row.',{fs:12,fill:M}),'A clock with 12 numbers. Now is 3: 9 to 2 are past, the row 10 is past. Now is 5: 11 to 4 are past, the row 10 is in the future')});

  // ---- four limits over one transaction
  fig('rp-lf',W=>{const nar=W<420,x0=1,x1=W-1,u=(x1-x0)/100,seg=[[0,7,'BEGIN',Q,0],[7,44,'UPDATE',B,1],[44,74,'pause',Q,2],[74,92,'UPDATE',B,1],[92,100,'',G,0]],y=22;let b=T(1,13,'BEGIN',{fs:12,w:600})+T(W/2,13,'one transaction',{a:'middle',fs:13,w:700})+T(W-1,13,'COMMIT',{a:'end',fs:12,w:600});
    seg.forEach(([a,z,t,c,k])=>{b+=rect(x0+a*u+1,y,(z-a)*u-2,36,k===2?S:mix(c,k?34:22),c,{d:k===2,rx:4});if(t&&t!=='BEGIN')b+=T(x0+(a+z)/2*u+(a===7?8*u:0),y+23,t,{a:'middle',fs:12.5,w:600})});
    b+=rect(x0+7*u+2,y+2,15*u,32,mix(X,30),X,{rx:4})+T(x0+7*u+2+7.5*u,y+23,nar?'wait':'waits',{a:'middle',fs:12,w:600});
    [[7,22,'lock_timeout','one wait for a lock',X],[7,44,'statement_timeout','one statement',B],[44,74,'idle_in_transaction_session_timeout','one pause',M],[0,100,'transaction_timeout',nar?'the whole transaction':'everything, from BEGIN to COMMIT',V]].forEach(([a,z,n,t,c],k)=>{const yy=y+58+k*54;b+=line(x0+a*u+1,yy,x0+z*u-1,yy,c,3.5)+line(x0+a*u+1,yy-7,x0+a*u+1,yy+7,c,2)+line(x0+z*u-1,yy-7,x0+z*u-1,yy+7,c,2);b+=T(1,yy+22,n,{fs:nar?12:13,w:700})+(nar&&k===2?'':T(1+DBW.textWidth(n,nar?12:13)*1.1+8,yy+22,t,{fs:12.5,fill:M}))});
    return DBW.svg(W,y+58+3*54+32,b,'lock_timeout measures one wait for a lock, statement_timeout one statement, idle_in_transaction_session_timeout one pause, transaction_timeout everything from BEGIN to COMMIT')});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
