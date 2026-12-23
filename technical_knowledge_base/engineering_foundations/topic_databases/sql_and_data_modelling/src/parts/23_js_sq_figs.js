// ---- Reading: the lesson's figures (sq-f0 to sq-f9). Data: the course's small tables (DBW_SMALL); the counts shown are checked against lesson/pg.json by check_numbers.py ----
(function(){
'use strict';
const S=DBW_SMALL.tables,T=DBW.text,$=id=>document.getElementById(id),esc=RD.esc;
const get=(t,...c)=>S[t].rows.map(r=>c.map(k=>r[S[t].columns.indexOf(k)]));
const M=get('messages','id','chat_id','sender','tokens','body').map(([id,chat,sender,tokens,body])=>({id,chat,sender,tokens,body}));
const U=get('users','id','user_name').map(([id,name])=>({id,name})),C=get('chats','id','user_id','model_id','title').map(([id,user,model,title])=>({id,user,model,title}));
const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r===undefined?6:o.r)+'" fill="'+(o.fill||'var(--card)')+'" stroke="'+(o.st||'var(--dim)')+'"'+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.dash?' stroke-dasharray="4 3"':'')+(o.op?' opacity="'+o.op+'"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',YES=mix('var(--c1)',26),UNK=mix('var(--c5)',26),OFF='var(--soft)',MU='var(--mute)';
const cap=s=>'<p class="sq-cap an-cap">'+s+'</p>';
const fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};d();RD.onRender(d);RD.onResize(d);return d};
// a message as a square: its id above, its tokens inside
const sq=(x,y,m,o)=>{o=o||{};const w=o.w||44,h=o.h||40;return box(x,y,w,h,{fill:o.fill||'var(--card)',st:o.st,dash:o.dash,c:o.c,sw:o.sw})+T(x+w/2,y+14,'id '+m.id,{fs:12,a:'middle',fill:MU})+T(x+w/2,y+31,m.tokens===null?'NULL':m.tokens,{fs:13.5,w:700,a:'middle'})};

// 0 the two answers
fig('sq-f0',W=>{const n=8,g=5,w=Math.min(52,(W-g*7)/8),x0=(W-(w*n+g*7))/2;let b='';
  [['18 tokens long',m=>m.tokens===18],['not 18 tokens long',m=>m.tokens!==null&&m.tokens!==18]].forEach(([t,f],k)=>{const y=22+k*82;b+=T(x0,y-7,t,{fs:13,w:700});
    M.forEach((m,i)=>{const x=x0+i*(w+g),on=f(m);b+=box(x,y,w,40,{fill:on?YES:'none',st:on?'var(--c1)':m.id===8?'var(--bad)':'var(--line)',dash:!on,sw:m.id===8?2:1})+T(x+w/2,y+26,m.id,{fs:15,w:on||m.id===8?700:400,a:'middle',fill:on?'var(--ink)':m.id===8?'var(--bad)':MU})})});
  return DBW.svg(W,176,b+T(x0+8*w+7*g,166,'message 8: in neither',{fs:13,a:'end',fill:'var(--bad)',w:600}),'Messages 2 and 4 are in the first answer, messages 1, 3, 5, 6 and 7 in the second, message 8 in neither')});

// 1 SELECT and WHERE on the table
const f1=i=>{const el=$('sq-f1'),W=RD.width(el),wide=W>=520,K=wide?['id','chat_id','sender','tokens','body']:['id','chat_id','sender','tokens'],k2=['id','chat','sender','tokens','body'],
    cw=wide?[40,70,90,70,W-272-54]:[36,66,88,62],x=[2];cw.forEach((c,j)=>x.push(x[j]+c));const right=x[K.length],h=27;let b='';
  K.forEach((c,j)=>{const on=i<2||c==='id'||c==='tokens';b+=T(x[j]+6,20,c,{fs:13,w:700,fill:on?'var(--ink)':MU})});
  M.forEach((m,r)=>{const y=30+r*h,yes=m.tokens!==null&&m.tokens>10;if(i===1&&yes)b+=box(2,y,right-2,h-3,{fill:YES,st:'none',r:4,c:'rd-new'});if(i===2&&yes)[0,K.indexOf('tokens')].forEach(j=>{b+=box(x[j],y,cw[j],h-3,{fill:YES,st:'none',r:4})});
    b+='<line x1="2" x2="'+right+'" y1="'+(y-1.5)+'" y2="'+(y-1.5)+'" stroke="var(--line)"/>';
    K.forEach((c,j)=>{const v=m[k2[j]],on=(i===0||yes)&&(i<2||c==='id'||c==='tokens');if(i===2&&!on)return;let s=v===null?'NULL':String(v);if(c==='body'){const mx=Math.floor((cw[j]-10)/6.6);if(s.length>mx)s=s.slice(0,mx-1).trim()+'…'}b+=T(x[j]+6,y+16,s,{fs:13,fill:on?'var(--ink)':MU,w:c==='tokens'&&on&&i>0?700:400})});
    if(i===1)b+=T(right+8,y+16,yes?'yes':m.tokens===null?'?':'no',{fs:13,w:700,fill:yes?'var(--c1)':MU})});
  el.innerHTML=DBW.svg(W,30+8*h+4,b,'The table messages, step '+(i+1))+cap(['<b>FROM messages:</b> all eight rows.','<b>WHERE tokens &gt; 10:</b> four rows say yes. (Section 3 is about message 8.)','<b>SELECT id, tokens:</b> two columns of the four rows. This is the answer.'][i])};
RD.anim({card:'sq-c1',ctl:'sq-k1',n:3,draw:f1,list:'sx-1',ms:4200,label:'Step of the query'});

// 2 the order before and after
fig('sq-f2',W=>{const n=8,g=5,w=Math.min(52,(W-g*7)/8),x0=(W-(w*n+g*7))/2;let b='';[['before',[1,2,3,4,5,6,7,8]],['after message 1 was written again',[2,3,4,5,6,7,8,1]]].forEach(([t,L],k)=>{const y=22+k*92;b+=T(x0,y-7,t,{fs:13,w:700});
    L.forEach((id,i)=>{const x=x0+i*(w+g);b+=box(x,y,w,38,{fill:id===1?YES:'var(--card)',st:id===1?'var(--c1)':'var(--dim)',sw:id===1?2:1})+T(x+w/2,y+25,id,{fs:15,w:id===1?700:400,a:'middle'})})});
  const a=x0+w/2,c=x0+7*(w+g)+w/2;b+='<path d="M'+a+' 61 C '+a+' 88, '+c+' 78, '+c+' 110" fill="none" stroke="var(--c1)" stroke-width="2"/><path d="M'+(c-5)+' 104 L'+c+' 112 L'+(c+5)+' 104" fill="none" stroke="var(--c1)" stroke-width="2"/>';
  return DBW.svg(W,158,b,'Before: 1 to 8. After: 2 to 8, then 1')});

// 3 three trays
const COND={gt:['tokens > 10',t=>t>10],le:['tokens <= 10',t=>t<=10],eq:['tokens = 18',t=>t===18],ne:['tokens <> 18',t=>t!==18],en:['tokens = NULL',()=>null],is:['tokens IS NULL',null]};let cond='gt';
const tray=(m,k)=>k==='is'?(m.tokens===null?0:1):k==='en'||m.tokens===null?2:COND[k][1](m.tokens)?0:1;
const f3=fig('sq-f3',W=>{const g=8,tw=(W-2*g)/3,per=Math.max(2,Math.floor((tw-8)/50)),w=Math.min(46,(tw-12-(per-1)*4)/per),lines=Math.ceil(8/per),H=30+lines*46+8;let b='';const n=[0,0,0];
  ['true: kept','false','unknown'].forEach((t,k)=>{const x=k*(tw+g);b+=box(x+1,26,tw-2,H-28,{fill:[mix('var(--c1)',9),OFF,mix('var(--c5)',10)][k],st:['var(--c1)','var(--line)','var(--c5)'][k],r:10})+T(x+tw/2,17,t,{fs:13,w:700,a:'middle'})});
  M.forEach(m=>{const k=tray(m,cond),i=n[k]++,x=k*(tw+g)+6+(i%per)*(w+4),y=33+Math.floor(i/per)*46;b+=sq(x,y,m,{w,fill:k===0?YES:k===2?UNK:'var(--card)',st:m.id===8?'var(--ink)':'var(--dim)',sw:m.id===8?2:1})});
  return '<p class="sq-pt">WHERE '+esc(COND[cond][0])+': '+n[0]+(n[0]===1?' row':' rows')+' kept</p>'+DBW.svg(W,H,b,COND[cond][0]+': '+n[0]+' true, '+n[1]+' false, '+n[2]+' unknown')});
RD.seg($('sq-s3'),v=>{cond=v;f3()});

// 4 and 5 the grid of pairs. o: {pairs: show every pair, asked: show true and false, nul: user ids with a NULL row, on: c => is the pair true, out: keys thrown out by WHERE, extra: the NULL column}
function grid(W,o){const L=64,n=C.length+(o.extra?1:0),cw=(W-L-2)/n,h=38,y0=54,fs=cw<50?11:cw<58?11.5:12.5;let b='';
  C.concat(o.extra?[{title:'no match',nul:true}]:[]).forEach((c,j)=>{const x=L+j*cw,w=c.title.split(' ');w.forEach((s,k)=>{b+=T(x+cw/2,14+k*14,s,{fs,w:cw<50?400:600,a:'middle',fill:c.nul?MU:'var(--ink)'})});if(!c.nul)b+=T(x+cw/2,45,'('+c.user+')',{fs:12.5,a:'middle',fill:MU})});
  U.forEach((u,i)=>{const y=y0+i*h;b+=T(2,y+23,u.name+' ('+u.id+')',{fs:12.5,w:600});
    C.forEach((c,j)=>{const x=L+j*cw+2,ok=c.user===u.id&&(!o.on||o.on(c)),out=o.out&&ok&&o.out(c);if(!o.pairs)return;
      b+=box(x,y+2,cw-4,h-5,{fill:o.asked&&ok?(out?OFF:YES):'var(--card)',st:o.asked&&ok?(out?'var(--bad)':'var(--c1)'):'var(--line)',dash:out,sw:o.asked&&ok?1.6:1,c:!o.asked||ok?'rd-new':''});
      if(o.asked)b+=T(x+cw/2-2,y+24,ok?(out?'out':'true'):'false',{fs:ok?12.5:12,w:ok?700:400,a:'middle',fill:ok?(out?'var(--bad)':'var(--ink)'):MU})});
    if(o.extra&&(o.nul||[]).includes(u.id)){const x=L+5*cw+2;b+=box(x,y+2,cw-4,h-5,{fill:o.outNul?OFF:UNK,st:o.outNul?'var(--bad)':'var(--c5)',dash:o.outNul,sw:1.6,c:'rd-new'})+T(x+cw/2-2,y+24,o.outNul?'out':'NULL',{fs:12.5,w:700,a:'middle',fill:o.outNul?'var(--bad)':'var(--ink)'})}});
  return {b,h:y0+4*h+4}}
const rowsOf=(L,note)=>'<table class="sq-r"><thead><tr><th>user_name</th><th>title</th></tr></thead><tbody>'+L.map(r=>'<tr><td>'+esc(r[0])+'</td><td>'+(r[1]===null?'<span class="null">NULL</span>':esc(r[1]))+'</td></tr>').join('')+'</tbody></table>';
const name=id=>U.find(u=>u.id===id).name;
const f4=i=>{const el=$('sq-f4'),W=RD.width(el),g=grid(W,{pairs:i>0,asked:i>1});
  el.innerHTML=DBW.svg(W,g.h,g.b,'Users against chats, step '+(i+1))+cap(['Four users, five chats. In brackets: <code>users.id</code> at the side, <code>chats.user_id</code> along the top.','4 × 5 = 20 pairs.','<code>ON users.id = chats.user_id</code> is true for 5 of the 20 pairs: where the two numbers in brackets are equal.','Five true pairs, five rows:'][i])+'<div style="min-height:186px">'+(i===3?rowsOf(C.map(c=>[name(c.user),c.title])):'')+'</div>'};
RD.anim({card:'sq-c4',ctl:'sq-k4',n:4,draw:f4,list:'sx-4',ms:4200,label:'Step of the join'});
const mini=c=>c.model===1;
const f5=i=>{const el=$('sq-f5'),W=RD.width(el),o=[{},{nul:[4]},{on:mini,nul:[1,4]},{nul:[4],out:c=>!mini(c),outNul:true}][i],g=grid(W,Object.assign({pairs:true,asked:true,extra:true},o));
  const R=[];U.forEach(u=>{const L=C.filter(c=>c.user===u.id&&(i<2||mini(c)));L.forEach(c=>R.push([u.name,c.title]));if(!L.length&&(i===1||i===2))R.push([u.name,null])});
  el.innerHTML=DBW.svg(W,g.h,g.b,'Users against chats, '+['inner join','left join','condition in ON','condition in WHERE'][i])+cap(['<b>Inner join:</b> 5 rows, no Oskar.','<b>Left join:</b> 6 rows, one of them for Oskar with NULL.','<b>Condition in ON:</b> two pairs are true. Emma and Oskar have none and get a row with NULL. 4 rows.','<b>Condition in WHERE:</b> the six rows of the left join are asked, and four of them go. 2 rows.'][i])+'<div style="min-height:216px">'+rowsOf(R)+'</div>'};
RD.anim({card:'sq-c5',ctl:'sq-k5',n:4,draw:f5,list:'sx-5',ms:4800,label:'Kind of join'});

// 5 the condition on the cells: Emma and Oskar only. on: the condition stands in ON (else in WHERE)
const f5s=on=>W=>{const L=Math.max(46,W*.2),cw=(W-L)/3,h=50,mine=C.filter(c=>c.user===1),cell=(x,y,a,b,o)=>box(x+2,y+2,cw-4,h-5,Object.assign({sw:1.6},o))+T(x+cw/2,y+20,a,{fs:12.5,w:700,a:'middle',fill:o.txt||'var(--ink)'})+T(x+cw/2,y+37,b,{fs:12,a:'middle',fill:MU});let b='';
  mine.map(c=>c.title.split(' ').concat('model '+c.model)).concat([['no','match']]).forEach((w,j)=>{const x=L+j*cw+cw/2;(w.length===3&&w[0].length<2?[w[0]+' '+w[1],w[2]]:w.length===3?[w[0],w[1],w[2]]:w).forEach((s,k)=>{b+=T(x,13+k*14,s,{fs:12,a:'middle',w:s.startsWith('model')?400:600,fill:s.startsWith('model')||w.length===2?MU:'var(--ink)'})})});
  [U[0],U[3]].forEach((u,i)=>{const y=48+i*h;b+=T(0,y+28,u.name,{fs:12.5,w:600});mine.forEach((c,j)=>{const x=L+j*cw,cond=c.model+' = 1: no';b+=u.id!==c.user?box(x+2,y+2,cw-4,h-5,{st:'var(--line)'})+T(x+cw/2,y+29,'false',{fs:12,a:'middle',fill:MU}):on?cell(x,y,'no pair',cond,{st:'var(--line)',sw:1}):cell(x,y,'out',cond,{fill:OFF,st:'var(--bad)',dash:true,txt:'var(--bad)'})});
    const x=L+2*cw;if(on)b+=cell(x,y,'NULL','stays',{fill:UNK,st:'var(--c5)'});else if(u.id===4)b+=cell(x,y,'out','NULL = 1: ?',{fill:OFF,st:'var(--bad)',dash:true,txt:'var(--bad)'})});
  return DBW.svg(W,152,b,on?'In ON: no pair for Emma or Oskar, both stay with NULL':'In WHERE: the two pairs of Emma and the NULL row of Oskar are thrown out')};
fig('sq-f5a',f5s(true));fig('sq-f5b',f5s(false));

// 6 what the aggregates see
fig('sq-f6',W=>{const L=W<480?0:122,g=4,w=Math.min(48,(W-L-g*7)/8),x=i=>L+i*(w+g),top=L?0:18;let b='',y=4;
  const lab=(t,yy)=>{b+=L?T(0,yy+22,t,{fs:13,w:600}):T(0,yy+12,t,{fs:13,w:600})},row=(t,f,h)=>{lab(t,y);M.forEach((m,i)=>{const r=f(m,i);b+=box(x(i),y+top,w,h||32,{fill:r[1]||'var(--card)',st:r[2]||'var(--dim)',dash:r[3]})+T(x(i)+w/2,y+top+21,r[0],{fs:w<40&&String(r[0]).length>3?12:13.5,w:600,a:'middle',fill:r[3]?MU:'var(--ink)'})});y+=(h||32)+top+12};
  row('tokens',m=>[m.tokens===null?'NULL':m.tokens,m.tokens===null?UNK:'']);
  let k=0;row('COUNT(*): 8',(m,i)=>[i+1,YES,'var(--c1)']);row('COUNT(tokens): 7',m=>m.tokens===null?['skip','none','var(--c5)',true]:[++k,YES,'var(--c1)']);
  const sum=M.reduce((a,m)=>a+(m.tokens||0),0),bw=(W-8)/14;y+=8;
  [['AVG(tokens)',7,'var(--c1)'],['with 0 in place of NULL',8,'var(--c5)']].forEach(([t,n,c])=>{b+=T(0,y+12,t+': '+sum+' ÷ '+n+' = '+sum/n,{fs:13,w:600});b+=box(0,y+18,bw*sum/n,16,{fill:mix(c,55),st:c,r:3});y+=48});
  return DBW.svg(W,y,b,'COUNT(*) is 8, COUNT(tokens) is 7, the average is 11 or, with a 0 for the missing value, 9.625')});

// 7 grouping
const f7=i=>{const el=$('sq-f7'),W=RD.width(el),w=W<400?40:46,g=4,L=54,x3=L+4*(w+g)+6;let b='';const chats=[1,2,3,4];
  if(i===0)M.forEach((m,k)=>{const x=(k%4)*((W-8)/4)+((W-8)/4-w)/2,y=14+Math.floor(k/4)*84;b+=sq(x,y,m,{w})+T(x+w/2,y+56,'chat '+m.chat,{fs:12.5,a:'middle',fill:MU})});
  else{if(i>1)b+=T(x3+4,12,'COUNT(*)',{fs:12,fill:MU})+T(W-2,12,'SUM',{fs:12,fill:MU,a:'end'});
    chats.forEach((c,r)=>{const y=20+r*50,G=M.filter(m=>m.chat===c),sum=G.reduce((a,m)=>a+(m.tokens||0),0),out=i===3&&sum<=10;b+=T(0,y+25,'chat '+c,{fs:13,w:700,fill:out?MU:'var(--ink)'});
      G.forEach((m,k)=>{b+=sq(L+k*(w+g),y,m,{w,c:i===1?'rd-new':'',fill:out?OFF:i===1?mix('var(--c1)',12):'var(--card)'})});
      if(i>1){b+=box(x3,y+3,W-x3-1,34,{fill:out?OFF:YES,st:out?'var(--bad)':'var(--c1)',dash:out,c:i===2?'rd-new':''})+T(x3+14,y+25,G.length,{fs:14,w:600,fill:out?MU:'var(--ink)'})+(out?T((x3+W)/2+2,y+25,'out',{fs:13,w:700,a:'middle',fill:'var(--bad)'}):'')+T(W-8,y+25,sum,{fs:14,w:700,a:'end',fill:out?MU:'var(--ink)'})}})}
  el.innerHTML=DBW.svg(W,224,b,'Grouping, step '+(i+1))+cap(['Eight rows. Each square is a message with its tokens; below it, its <code>chat_id</code>.','<b>GROUP BY chat_id:</b> four groups. There is none for chat 5, which has no messages.','<b>One row per group.</b> Chat 4: two messages, and the sum is 12, because the NULL is skipped.','<b>HAVING SUM(tokens) &gt; 10:</b> chat 2 has 5 and goes. Three rows are left.'][i])};
RD.anim({card:'sq-c7',ctl:'sq-k7',n:4,draw:f7,list:'sx-7',ms:4400,label:'Step of the grouping'});

// 8 the sums to scale
fig('sq-f8',W=>{const B=Object.fromEntries(get('credits','user_id','balance')),k=(W-4)/1420,col=['var(--c1)','var(--c2)','var(--c3)','var(--c4)'];let b='<defs><pattern id="sq-hat" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="var(--bad)" stroke-width="2.4"/></pattern></defs>',y=4;
  const bar=(t,L)=>{const sum=L.reduce((a,u)=>a+B[u],0);b+=T(1,y+13,t,{fs:13,w:700})+T(W-2,y+13,DBW.num(sum),{fs:15,w:700,a:'end',fill:sum===980?'var(--good)':'var(--bad)'});let x=2;const seen={};
    L.forEach(u=>{const w=B[u]*k,r=seen[u];seen[u]=1;b+=box(x,y+21,w,36,{fill:mix(col[u-1],30),st:col[u-1],r:3})+(r?box(x,y+21,w,36,{fill:'url(#sq-hat)',st:'var(--bad)',r:3,op:.55}):'');
      const lb=w>66?name(u)+' '+B[u]:B[u];if(r)b+=box(x+w/2-DBW.textWidth(lb,12.5)/2-3,y+31,DBW.textWidth(lb,12.5)+6,17,{st:'none',r:3});b+=T(x+w/2,y+44,lb,{fs:12.5,w:600,a:'middle'});x+=w});y+=74};
  const chats=U.flatMap(u=>C.filter(c=>c.user===u.id).map(()=>u.id));bar('the table credits',U.map(u=>u.id));bar('joined with chats',chats);bar('grouped first, then joined',U.map(u=>u.id));
  let x=1;U.forEach((u,i)=>{b+=box(x,y,12,12,{fill:mix(col[i],30),st:col[i],r:3})+T(x+17,y+11,u.name,{fs:12.5});x+=24+DBW.textWidth(u.name,12.5)+10});b+=box(x,y,12,12,{fill:'url(#sq-hat)',st:'var(--bad)',r:3})+T(x+17,y+11,'repeat',{fs:12.5});
  return DBW.svg(W,y+18,b,'980 credits in the table, 1,420 after the join, 980 when the chats are grouped first')});

// 9 the order of evaluation
const EV=[['FROM, JOIN',8,2,'rows','Every message, with its chat and its user.'],['WHERE',5,3,'rows',"Only <code>sender = 'user'</code>: messages 1, 3, 5, 6 and 7."],['GROUP BY',3,4,'groups','Emma 15, Karim 12, Lucia 14.'],['HAVING',2,5,'groups','More than 12: Emma 15, Lucia 14.'],['SELECT',2,1,'rows','The columns <code>user_name</code> and <code>total</code> are made.'],['ORDER BY',2,6,'rows','Smallest total first: Lucia 14, Emma 15.'],['LIMIT',1,7,'row','Lucia 14. This is the answer.']];
const f9=i=>{const el=$('sq-f9'),W=RD.width(el),h=37,xq=110,s=Math.min(18,(W-xq-86)/8-3);let b=T(28,12,'evaluated',{fs:12,fill:MU})+T(W-2,12,'written',{fs:12,fill:MU,a:'end'});
  EV.forEach(([n,k,w,unit],r)=>{const y=20+r*h,on=r===i,done=r<=i;b+=box(1,y,W-2,h-5,{fill:on?mix('var(--c1)',12):'var(--card)',st:on?'var(--c1)':'var(--line)',sw:on?2:1,r:8})+T(9,y+21,r+1,{fs:13,w:700,fill:MU})+T(26,y+21,n,{fs:13,w:700,fill:done?'var(--ink)':MU});
    if(done){for(let j=0;j<k;j++)b+=box(xq+j*(s+3),y+16-s/2,s,s,{fill:YES,st:'var(--c1)',r:3,c:on?'rd-new':''});b+=T(xq+8*(s+3)+46,y+21,k+' '+unit,{fs:12.5,a:'end',w:on?700:400})}
    b+=T(W-10,y+21,w,{fs:13,a:'end',fill:n==='SELECT'?'var(--c2)':MU,w:n==='SELECT'?700:400})});
  el.innerHTML=DBW.svg(W,20+7*h+2,b,'The order of evaluation, step '+(i+1)+': '+EV[i][0])+cap('<b>'+(i+1)+' '+EV[i][0]+'.</b> '+EV[i][4])};
RD.anim({card:'sq-c9',ctl:'sq-k9',n:7,draw:f9,list:'sx-9',ms:3600,label:'Step of the evaluation'});

// after a resize the steppers are drawn again at their step (the slider holds it)
[['sq-k1',f1],['sq-k4',f4],['sq-k5',f5],['sq-k7',f7],['sq-k9',f9]].forEach(([k,f])=>RD.onResize(()=>f(+$(k+'-s').value)));

// the course strip, the live boxes
$('sq-strip').innerHTML=DBW.strip({lesson:1});
document.querySelectorAll('.sq-box').forEach(d=>{d.querySelector('.sq-go').addEventListener('click',()=>{const q=SQQ[d.dataset.q],l=d.querySelector('.sq-live');d.querySelectorAll('.sq-sql,.sq-a,.sq-go').forEach(e=>{e.hidden=true});DBW.sqlBox(l,{sql:q.sql,pg:q.pg,auto:true});l.querySelector('textarea').focus({preventScroll:true})})});
DBW.sqlBox($('sq-lab'),{sql:'-- write your query here\nSELECT id, user_name FROM users;',rows:7});
})();
