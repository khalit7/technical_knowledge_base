// ---- Reading: the lesson's figures (sw-f0 to sw-f9). Data: the course's small tables (DBW_SMALL) and the recorded answers (SWQ, STEPQ); check_numbers.py checks the counts ----
(function(){
'use strict';
const S=DBW_SMALL.tables,T=DBW.text,$=id=>document.getElementById(id),esc=RD.esc;
const get=(t,...c)=>S[t].rows.map(r=>c.map(k=>r[S[t].columns.indexOf(k)]));
const M=get('messages','id','chat_id','reply_to','sender','body','tokens').map(([id,chat,re,sender,body,tokens])=>({id,chat,re,sender,body,tokens}));
const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r===undefined?6:o.r)+'" fill="'+(o.fill||'var(--card)')+'" stroke="'+(o.st||'var(--dim)')+'"'+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.dash?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
const line=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(o.st||'var(--dim)')+'" stroke-width="'+(o.sw||1.6)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};
const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',YES=mix('var(--c1)',26),UNK=mix('var(--c5)',26),NO=mix('var(--bad)',18),OFF='var(--soft)',MU='var(--mute)';
const cap=s=>'<p class="sw-cap an-cap">'+s+'</p>';
const fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};d();RD.onRender(d);RD.onResize(d);return d};
const tab=(cols,rows,hot)=>'<div class="tw"><table class="sw-r"><thead><tr>'+cols.map(c=>'<th>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map((r,i)=>'<tr'+(hot&&hot(r,i)?' class="hot"':'')+'>'+r.map(v=>'<td>'+(v===null?'<span class="null">NULL</span>':esc(v))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';

// 0 the two accidents
fig('sw-f0',W=>{const bw=Math.min(104,W*.27),xr=W-bw-1,x1=bw+8,x2=xr-8;let b='';
  const lane=(y,t,left,sent,ans)=>{b+=T(1,y+13,t,{fs:13,w:700})+box(1,y+22,bw,66,{fill:OFF,st:'var(--line)'})+T(1+bw/2,y+50,'program',{fs:13,w:600,a:'middle'})+T(1+bw/2,y+69,'hears nothing',{fs:12,a:'middle',fill:MU})+
      box(xr,y+22,bw,66,{fill:left===90?OFF:YES,st:left===90?'var(--line)':'var(--c1)'})+T(xr+bw/2,y+50,'database',{fs:13,w:600,a:'middle'})+T(xr+bw/2,y+70,'Karim: '+left,{fs:13.5,w:700,a:'middle'});
    const arr=(yy,from,to,lab,lost)=>{const mid=(from+to)/2,end=lost?mid:to,d=to>from?-1:1;b+=T(lost?from+(to-from)*.22:(x1+x2)/2,yy-7,lab,{fs:12.5,a:'middle',fill:lost?'var(--bad)':'var(--ink)'})+line(from,yy,end,yy,{st:lost?'var(--bad)':'var(--c1)',dash:lost,sw:2})+(lost?line(mid-6,yy-6,mid+6,yy+6,{st:'var(--bad)',sw:2.4})+line(mid-6,yy+6,mid+6,yy-6,{st:'var(--bad)',sw:2.4}):line(to,yy,to+d*8,yy-5,{st:'var(--c1)',sw:2})+line(to,yy,to+d*8,yy+5,{st:'var(--c1)',sw:2}))};
    arr(y+44,x1,x2,'charge 32',sent);if(ans)arr(y+78,x2,x1,'done',true)};
  lane(0,'The charge is lost',90,true,false);lane(112,'The answer is lost',58,false,true);
  return DBW.svg(W,204,b,'Top: the charge is lost, Karim has 90. Bottom: the answer is lost, Karim has 58. The program hears nothing in both cases')});

// 1 the running sum
const G=M.filter(m=>m.chat===1);
const f1=i=>{const el=$('sw-f1'),W=RD.width(el),L=84,R=44,k=(W-L-R)/46,h=44;let b=T(0,12,'message',{fs:12,fill:MU})+T(W-1,12,i?'so_far':'tokens',{fs:12.5,fill:MU,a:'end'});
  G.forEach((m,r)=>{const y=22+r*h,on=i===r+1,done=i===0||r<i;b+=T(0,y+22,m.id+' ('+m.tokens+')',{fs:13.5,w:on?700:400,fill:done?'var(--ink)':MU});let x=L,sum=0;
    (i===0||r>=i?[m]:G.slice(0,r+1)).forEach(q=>{const own=q===m;b+=box(x,y,q.tokens*k,32,{fill:!done?'none':own?mix('var(--c1)',48):YES,st:done?'var(--c1)':'var(--line)',dash:!done,r:3,c:on&&!own?'rd-new':''})+(q.tokens*k>18&&done?T(x+q.tokens*k/2,y+21,q.tokens,{fs:12.5,a:'middle'}):'');x+=q.tokens*k;sum+=q.tokens});
    if(i===0||r<i)b+=T(W-1,y+22,i===0?m.tokens:sum,{fs:14.5,w:700,a:'end',fill:on||i===0?'var(--c1)':'var(--ink)'})});
  el.innerHTML=DBW.svg(W,22+4*h,b,'Running sum, step '+(i+1))+cap(['Four messages, each with its own tokens.','Message 1: only itself.','Message 2: message 1 and itself.','Message 4: messages 1, 2 and itself.','Message 6: all four. The dark part is the row\'s own number, the light part comes from the rows before it.'][i])};
RD.anim({card:'sw-c1',ctl:'sw-k1',n:5,draw:f1,list:'sx-1',ms:3000,label:'Step of the running sum'});

// 2 a tie: RANK and ROW_NUMBER
let rk='rank';
const f2=fig('sw-f2',W=>{const w=Math.min(58,(W-62)/4-6),h=72;let b='',kept=0;
  [1,2,3,4].forEach((c,r)=>{const y=6+r*h,L=M.filter(m=>m.chat===c).sort((p,q)=>(q.tokens===null?-1:q.tokens)-(p.tokens===null?-1:p.tokens)||p.id-q.id);b+=T(0,y+25,'chat '+c,{fs:13,w:700});
    L.forEach((m,i)=>{const place=rk==='row'?i+1:1+L.findIndex(q=>q.tokens===m.tokens),on=place===1,x=58+i*(w+6);if(on)kept++;b+=box(x,y,w,40,{fill:on?YES:'var(--card)',st:on?'var(--c1)':'var(--dim)',sw:on?2:1})+T(x+w/2,y+15,'id '+m.id,{fs:12,a:'middle',fill:MU})+T(x+w/2,y+32,m.tokens===null?'NULL':m.tokens,{fs:13.5,w:700,a:'middle'})+T(x+w/2,y+56,place,{fs:13.5,w:on?700:400,a:'middle',fill:on?'var(--c1)':MU})})});
  return DBW.svg(W,6+4*h-8,b,(rk==='row'?'ROW_NUMBER':'RANK')+': '+kept+' messages have place 1')+'<p class="sw-pt">'+(rk==='row'?'ROW_NUMBER':'RANK')+': '+kept+' rows with place 1</p>'});
RD.seg($('sw-s2'),v=>{rk=v;f2()});

// 3 the steps and their rows
const LR=STEPQ.step1.rows.map(r=>[r[0],r[2],String(r[3]).slice(5),r[4]]),PR=STEPQ.step2.rows.map(r=>[String(r[0]).slice(5),r[2],r[3],r[4],r[5]]),PL=STEPQ.placed.rows.map(r=>[String(r[0]).slice(5),r[1],r[2],r[3]]);
const PIPE=[['labelled',LR,['id','user_name','sent_on','tokens'],'One row per message, with its user and its day.'],['per_day',PR,['sent_on','user_name','total','message_count','counted'],'One row per user and day. Karim: two messages, one counted.'],['placed',PL,['sent_on','user_name','total','place'],'The same four rows, with a place within the day.'],['answer',PL.filter(r=>r[3]===1).map(r=>r.slice(0,3)),['sent_on','user_name','total'],'Place 1 of each day.']];
const f3=i=>{const el=$('sw-f3'),W=RD.width(el),g=16,w=(W-3*g-2)/4;let b='';
  PIPE.forEach(([n,R],k)=>{const x=1+k*(w+g),on=k===i,d=k<=i;b+=box(x,2,w,86,{fill:on?mix('var(--c1)',12):'var(--card)',st:on?'var(--c1)':'var(--line)',sw:on?2:1})+T(x+w/2,20,n,{fs:12.5,w:700,a:'middle',fill:d?'var(--ink)':MU});
    if(d){for(let j=0;j<R.length;j++)b+=box(x+w/2-(w*.6)/2,28+j*4.6,w*.6,3,{fill:'var(--c1)',st:'none',r:1.5,c:on?'rd-new':''});b+=T(x+w/2,82,R.length+' rows',{fs:12.5,w:on?700:400,a:'middle'})}
    if(k<3)b+=T(x+w+g/2,49,'›',{fs:17,a:'middle',fill:MU})});
  const P=PIPE[i];el.innerHTML=DBW.svg(W,90,b,'Step '+(i+1)+': '+P[0]+', '+P[1].length+' rows')+'<div class="sw-hold">'+tab(P[2],P[1],r=>i===1&&r[3]!==r[4]||i===3)+cap('<b>'+P[0]+'.</b> '+P[3])+'</div>'};
RD.anim({card:'sw-c3',ctl:'sw-k3',n:4,draw:f3,list:'sx-3',ms:4600,label:'Step of the query'});

// 4 up the chain of replies
const f4=i=>{const el=$('sw-f4'),W=RD.width(el),nw=Math.min(238,W*.58),h=48,at={1:[(W-nw)/2,4],2:[1,82],4:[W-nw*.74-1,82],6:[W-nw*.74-1,160]},wd={1:nw,2:Math.min(nw*.66,W-nw*.74-14),4:nw*.74,6:nw*.74},F=[6,4,1],found=F.slice(0,Math.min(i,2)+1),last=i<3?F[i]:null;let b='';
  [[2,1],[4,1],[6,4]].forEach(([a,c])=>{const x1=at[a][0]+wd[a]/2,x2=Math.max(at[c][0]+20,Math.min(at[c][0]+wd[c]-20,x1)),on=found.includes(a)&&found.includes(c);b+=line(x1,at[a][1],x2,at[c][1]+h,{st:on?'var(--c1)':'var(--dim)',sw:on?2.6:1.4})});
  G.forEach(m=>{const [x,y]=at[m.id],w=wd[m.id],on=found.includes(m.id),now=m.id===last,mx=Math.floor((w-14)/6.4),s=m.body.length>mx?m.body.slice(0,mx-1).trim()+'…':m.body;
    b+=box(x,y,w,h,{fill:on?(now?mix('var(--c1)',44):YES):'var(--card)',st:on?'var(--c1)':'var(--dim)',sw:now?2.4:1,c:now?'rd-new':''})+T(x+8,y+19,m.id+' '+m.sender,{fs:13,w:700,fill:on?'var(--ink)':MU})+T(x+8,y+37,s,{fs:12,fill:on?'var(--ink)':MU})});
  el.innerHTML=DBW.svg(W,212,b,'Replies of chat 1; found so far: '+found.join(', '))+'<div class="sw-kv"><div><span>found last</span><b>'+(last||'nothing')+'</b></div><div><span>all rows so far</span><b>'+found.join(', ')+'</b></div></div>'+cap(['A line goes from a message up to the one it answers. We start at 6.','6 answers 4.','4 answers 1. Message 2 is never touched.','Message 1 answers nothing, so nothing is found, and the query ends.'][i])};
RD.anim({card:'sw-c4',ctl:'sw-k4',n:4,draw:f4,list:'sx-4',ms:3600,label:'Step of the recursive query'});

// 5 with and without WHERE
fig('sw-f5',W=>{const g=4,w=(W-7*g-2)/8;let b='';[['WHERE id = 8',m=>m.id===8],['no WHERE',()=>true]].forEach(([t,f],k)=>{const y=k*92,hit=M.filter(f).length,sum=M.reduce((a,m)=>a+(f(m)?16:m.tokens||0),0),bad=k===1;
    b+=T(1,y+13,t+': '+hit+(hit===1?' row':' rows'),{fs:13,w:700,fill:bad?'var(--bad)':'var(--ink)'})+T(W-1,y+13,'sum '+sum,{fs:13,w:700,a:'end',fill:bad?'var(--bad)':'var(--ink)'});
    M.forEach((m,i)=>{const x=1+i*(w+g),on=f(m);b+=box(x,y+22,w,42,{fill:on?(bad?NO:YES):'var(--card)',st:on?(bad?'var(--bad)':'var(--c1)'):'var(--dim)',sw:on?2:1})+T(x+w/2,y+37,m.id,{fs:12,a:'middle',fill:MU})+T(x+w/2,y+56,on?16:m.tokens,{fs:14,w:on?700:400,a:'middle'})})});
  return DBW.svg(W,160,b,'With WHERE one row is written and the sum is 93; without it eight rows are written and the sum is 128')});

// 6 the upsert, three times
const UP=[[null,12,12,'INSERT','No row for this user and day yet.'],[12,16,28,'UPDATE','The key exists: 12 + 16.'],[28,16,44,'UPDATE','The key exists again: 28 + 16. It should have stayed 28.']];
const f6=i=>{const el=$('sw-f6'),W=RD.width(el),[old,add,now,kind,note]=UP[i],bad=i===2,w=Math.min(118,(W-70)/3),gx=(W-3*w)/2,x=[0,w+gx,2*(w+gx)];let b='';
  [['in the table',old===null?'no row':old],['arrives',add],['afterwards',now]].forEach(([t,v],k)=>{b+=T(x[k]+w/2,14,t,{fs:12.5,a:'middle',fill:MU})+box(x[k]+1,22,w-2,54,{fill:k===2?(bad?NO:YES):k===0&&old===null?'none':'var(--card)',st:k===2?(bad?'var(--bad)':'var(--c1)'):'var(--dim)',dash:k===0&&old===null,sw:k===2?2:1,c:k===2?'rd-new':''})+T(x[k]+w/2,56,v,{fs:k===0&&old===null?13:20,w:700,a:'middle',fill:k===0&&old===null?MU:'var(--ink)'})});
  b+=T(w+gx/2,56,'+',{fs:18,a:'middle',fill:MU})+T(2*w+gx*1.5,56,'=',{fs:18,a:'middle',fill:MU});
  el.innerHTML='<p class="sw-pt">daily_usage, key: user 2, 2026-03-03</p>'+DBW.svg(W,80,b,'Upsert number '+(i+1)+': '+now)+cap('<b>'+kind+'.</b> '+note)};
RD.anim({card:'sw-c6',ctl:'sw-k6',n:3,draw:f6,list:'sx-6',ms:3600,label:'Number of the upsert'});

// 7 the same charge, three attempts
const f7=i=>{const el=$('sw-f7');el.innerHTML='<div class="sw-kv"><div><span>this attempt</span><b>'+['none yet','number '+i][i?1:0]+'</b></div><div><span>rows returned by the INSERT</span><b>'+['–','1','0','0'][i]+'</b></div></div><div class="sw-two"><div><p class="sw-pt">charges</p>'+tab(['message_id','user_id','amount'],i?[[8,2,32]]:[['no rows','','']],()=>i===1)+'</div><div><p class="sw-pt">credits (Karim)</p>'+tab(['user_id','balance'],[[2,i?58:90]],()=>i===1)+'</div></div>'+
  cap(['Before the first attempt.','The name was free: the charge is written down, and 32 credits go.','The name is taken: nothing is written, nothing is taken.','And once more: 58 stays 58.'][i])};
RD.anim({card:'sw-c7',ctl:'sw-k7',n:4,draw:f7,list:'sx-7',ms:3600,label:'Number of the attempt'});

// 8 pasted or as a parameter, live
const PASTE=v=>"SELECT id, title FROM chats\nWHERE user_id = 2 AND title = '"+v+"';",SAFE='SELECT id, title FROM chats\nWHERE user_id = 2 AND title = %s;';let turn=0;
const res=r=>!r?'<p class="sw-n">no result</p>':r.error?'<p class="sw-er">Error: <code>'+esc(r.error)+'</code></p>':r.cols?(r.rows.length?tab(r.cols,r.rows):'')+'<p class="sw-n">'+(r.rows.length===1?'1 row':r.rows.length?r.rows.length+' rows':'no rows')+'</p>':'<p class="sw-n">done</p>';
async function f8(){const v=$('sw-in8').value,el=$('sw-f8'),k=++turn,sql=PASTE(v);let A,B;
  try{A=(await DBW.runFresh(sql)).slice(-1)[0];const E=await DBW.start(),db=new E.SQL.Database(E.bytes),st=db.prepare(SAFE.replace('%s','?'));try{st.bind([v]);const rows=[];while(st.step())rows.push(st.get());B={cols:['id','title'],rows}}finally{st.free();db.close()}}catch(e){A=B={error:'the live database could not start: '+e.message}}
  if(k!==turn)return;const at=sql.indexOf("title = '")+9;
  el.innerHTML='<div class="sw-two"><div><p class="sw-pt" style="color:var(--bad)">Pasted into the text</p><pre class="sw-code">'+esc(sql.slice(0,at))+'<mark>'+esc(v)+'</mark>'+esc(sql.slice(at+v.length))+'</pre>'+res(A)+'</div><div><p class="sw-pt" style="color:var(--good)">As a parameter</p><pre class="sw-code">'+esc(SAFE)+'</pre><p class="sw-n">value, sent beside it: <mark>'+esc(v)+'</mark></p>'+res(B)+'</div></div>';$('sw-c8ok').textContent=A.error?'pasted: error':'pasted: '+A.rows.length}
$('sw-f8').insertAdjacentHTML('afterend','<span id="sw-c8ok" hidden></span>');
RD.seg($('sw-s8'),v=>{$('sw-in8').value=v;f8()});$('sw-in8').addEventListener('input',f8);
{let done=false;const go=()=>{if(!done){done=true;f8()}};if('IntersectionObserver' in window)new IntersectionObserver((es,o)=>{if(es.some(e=>e.isIntersecting)){o.disconnect();go()}},{rootMargin:'300px'}).observe($('sw-f8'));else go()}

// 9 what one row stands for after each join
fig('sw-f9',W=>{const g=4,w=Math.min(38,(W-7*g-72)/8);let b='';[['users','EKLO'],['+ credits','EKLO'],['+ chats','EEKKL'],['+ messages','EEEEEKKL']].forEach(([t,R],k)=>{const y=k*62;b+=T(1,y+13,t,{fs:13,w:700})+T(W-1,y+13,R.length+' rows',{fs:13,a:'end',fill:MU});
    [...R].forEach((c,i)=>{const x=1+i*(w+g),e=c==='E';b+=box(x,y+20,w,30,{fill:e?(k>1?NO:YES):'var(--card)',st:e?(k>1?'var(--bad)':'var(--c1)'):'var(--dim)'})+T(x+w/2,y+40,c,{fs:13.5,w:e?700:400,a:'middle'})});
    const n=[...R].filter(c=>c==='E').length;if(k)b+=T(W-1,y+40,n>1?n+' × 500':'500',{fs:13,w:700,a:'end',fill:k>1?'var(--bad)':'var(--c1)'})});
  return DBW.svg(W,240,b,'Rows after each join: 4, 4, 5, 8. Emma appears 1, 1, 2 and 5 times')});

[['sw-k1',f1],['sw-k3',f3],['sw-k4',f4],['sw-k6',f6]].forEach(([k,f])=>RD.onResize(()=>f(+$(k+'-s').value)));

// the course strip, the live boxes
$('sw-strip').innerHTML=DBW.strip({lesson:2});
document.querySelectorAll('.sw-box .sw-go').forEach(g=>{g.addEventListener('click',()=>{const d=g.closest('.sw-box'),q=SWQ[d.dataset.q],l=d.querySelector('.sw-live');d.querySelectorAll('.sw-sql,.sw-a,.sw-go').forEach(e=>{e.hidden=true});DBW.sqlBox(l,{sql:q.sql,pg:q.pg,setup:q.setup,auto:true});l.querySelector('textarea').focus({preventScroll:true})})});
DBW.sqlBox($('sw-lab'),{sql:'-- write your query here\nSELECT chat_id, id, tokens FROM messages;',rows:7});
})();
