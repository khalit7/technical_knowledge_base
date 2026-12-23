// The figures of lesson 13, 2D, from 50_js_sl_data.js (SLD, from lesson13/l13.json) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.SLD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.SLD,r1=x=>Math.round(x*10)/10,M='var(--mute)',S='var(--soft)',L='var(--dim)',C='var(--card)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',nf=n=>Number(n).toLocaleString('en-US');
  $('sl-strip').innerHTML=DBW.strip({lesson:13});$('sl-place').textContent=DBW.place(13);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const step=(k,n,label,draw,ms)=>{if(!$('sl-fig-'+k))return;const el=$('sl-dr-'+k),a=RD.anim({card:'sl-fig-'+k,ctl:'sl-ctl-'+k,n,ms:ms||5000,label,list:'sl-sx-'+k,draw:i=>{el.innerHTML=draw(RD.width(el),i)}});RD.onResize(()=>a.redraw())};
  const views=(k,first,draw)=>{let m=first;fig('sl-dr-'+k,W=>draw(W,m));RD.seg($('sl-'+k+'-seg'),v=>{m=v;const el=$('sl-dr-'+k);el.innerHTML=draw(RD.width(el),m)})};

  // ---- the ladder, from the bottom up
  fig('sl-ladder',W=>{const R=[['5','Sharding','other rows on other servers','reads, room and writes',B],['4','Partitioning','one table in pieces, same server','old rows leave, the disk stays free',B],['3','Read replicas','more servers with all the rows','reads',B],['2','A larger machine','more of everything, up to a limit','reads, room and writes',M],['1','The cheap steps','better queries, a cache, shared connections','mostly reads',M]],h=62,g=8;let b='';
    R.forEach(([n,t,s,helps,c],i)=>{const y=i*(h+g)+1,ind=(R.length-1-i)*(W<420?5:14),w=W-ind-2;b+=rect(ind+1,y,w,h,mix(c,c===B?14:8),c===B?B:L,{rx:10,sw:i?1.2:2})+T(ind+14,y+37,n,{fs:20,w:700,fill:c})+T(ind+36,y+19,t,{fs:14.5,w:700})+T(ind+36,y+36,s,{fs:12.5})+T(ind+36,y+53,'helps with: '+helps,{fs:12.5,fill:M})});
    return DBW.svg(W,R.length*(h+g),b,'The ladder from the bottom: 1 the cheap steps, 2 a larger machine, 3 read replicas, 4 partitioning, 5 sharding')});

  // ---- the three limits
  fig('sl-bars',W=>{const V=[['Reads per second','28,000 of 20,000',140],['Room on the disk','9.6 of 10 TB',96],['Writes per second','1,400 of 5,000',28]],mx=150,x=v=>v/mx*(W-46);let b='';const h=62;
    V.forEach(([t,s,p],i)=>{const y=i*h+20,c=p>100?X:p>90?O:G;b+=T(0,y+8,t,{fs:13.5,w:600})+T(W,y+8,s,{fs:12.5,a:'end',fill:M})+rect(0,y+15,W-46,20,S,null,{rx:4})+rect(0,y+15,x(p),20,mix(c,65),c,{rx:4})+T(p>85&&p<100?x(100)+7:x(p)+6,y+30,p+'%',{fs:13,w:700})});
    b+=line(x(100),30,x(100),3*h+14,'var(--ink)',1.5,1)+T(x(100),3*h+28,'the limit',{fs:12,a:'middle',fill:M});return DBW.svg(W,3*h+34,b,'Reads 140% of the limit, room 96%, writes 28%')});

  // ---- three servers and their log
  step('rep',5,'Step of the write',(W,i)=>{const N=['Primary','Standby 1','Standby 2'],nar=W<430,h=104,g=12,recv=[[0,0,0],[1,0,0],[1,1,1],[1,1,1],[1,1,1]][i],play=[[0,0,0],[1,0,0],[1,0,1],[1,0,1],[1,1,1]][i],note=['','',''];let b='<defs><pattern id="sl-hat" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="var(--card)"/><rect width="3" height="7" fill="var(--c2)"/></pattern></defs>';
    if(i===1)note[0]='Emma writes message 9';if(i===2){note[1]='received, not repeated';note[2]='received and repeated'}if(i===3)note[1]='Emma\'s page asks here';if(i===4)note[1]='has caught up';
    N.forEach((n,k)=>{const y=k*(h+g)+1,bx=14,bw=W-28-(nar?84:112),old=bw*.72,on=(i===1&&k===0)||(i===3&&k===1)||(i===4&&k===1)||(i===2&&k>0),bad=i===3&&k===1;
      b+=rect(1,y,W-2,h,bad?mix(X,9):on?mix(B,9):C,bad?X:on?B:L,{rx:12,sw:on?2:1})+T(14,y+23,n,{fs:14.5,w:700})+(note[k]?T(W-14,y+23,note[k],{fs:nar?12:13,a:'end',w:600,fill:bad?X:B}):'');
      b+=T(bx,y+45,'log',{fs:12,fill:M})+rect(bx,y+52,bw,22,S,L,{rx:4})+rect(bx,y+52,old,22,mix(B,55),null,{rx:4});
      if(recv[k])b+=rect(bx+old,y+52,bw-old,22,play[k]?O:'url(#sl-hat)',O,{rx:3,c:(i===1&&k===0)||(i===2&&k>0)||(i===4&&k===1)?'rd-new':''});
      b+=T(bx,y+91,recv[k]?(play[k]?'message 9: repeated':'message 9: waiting'):'up to message 8',{fs:12,fill:M});if(k===0&&recv[k])b=b.replace(/message 9: repeated(?=[^]*$)/,'message 9: written');
      b+=T(W-14,y+56,'chat 1 has',{fs:12,a:'end',fill:M})+T(W-14,y+78,play[k]?'5':'4',{fs:22,w:700,a:'end',fill:bad?X:'var(--ink)'})+T(W-14,y+93,'messages',{fs:12,a:'end',fill:M})});
    return DBW.svg(W,3*(h+g)-g+2,b,N.map((n,k)=>n+': answers '+(play[k]?5:4)+' messages'+(recv[k]&&!play[k]?', has received message 9 and not repeated it':'')).join('; '))});

  // ---- the 15 partitions
  views('part','month',(W,m)=>{const mx=13473,x0=62,h=17,g=5,P=D.months,on=k=>m==='month'?k==='2026-01':m==='chat'?true:m==='both'?k==='2025-08'||k==='2025-09':false,x=v=>v/mx*(W-x0-70);let b='';
    P.forEach(([k,v],i)=>{const y=i*(h+g)+2,o=on(k),dr=m==='drop'&&k==='2025-03';b+=T(0,y+13,k,{fs:12.5,w:o||dr?700:400,fill:o||dr?'var(--ink)':M});b+=rect(x0,y,Math.max(3,x(v)),h,o?(m==='month'?B:mix(B,45)):dr?'none':mix(M,16),o?B:dr?X:L,{rx:3,d:dr,sw:dr?1.6:1});b+=T(x0+Math.max(3,x(v))+6,y+13,dr?'gone':nf(v),{fs:12,fill:dr?X:M,w:dr?700:400})});
    const say={month:'"Tokens in January 2026": 1 partition, read from start to end: 13,351 pages.',chat:'"Chat 500,025": the index of all 15 partitions, 49 pages in all.',both:'"Chat 500,025, from August to September 2025": 2 partitions, 14 pages.',drop:'DROP of March 2025: its files are removed. No row in any partition is touched.'}[m];
    return '<p style="margin:0 0 8px;font-size:14px;min-height:2.8em">'+say+'</p>'+DBW.svg(W,P.length*(h+g),b,say)});

  // ---- eight messages on two servers
  step('shard',5,'Question',(W,i)=>{const nar=W<430,Q=['Where does each message live?','Emma\'s chats','The messages of chat 3','How many messages per day?','Karim writes a message'][i],ask=[[0,0],[0,1],[1,1],[1,1],[1,0]][i],A=[['2 messages','6 messages'],['not asked','2 chats'],['nothing found','1 message'],['3 March: 2','2 March: 4, 3 March: 2'],['does the write','has no work']][i];
    const SV=[['Server 0','Karim, Oskar',[['chat 4',[7,8]],['chat 5',[]]]],['Server 1','Emma, Lucia',[['chat 1',[1,2,4,6]],['chat 2',[3]],['chat 3',[5]]]]],h=150,g=12;let b=rect(1,1,W-2,38,S,null,{rx:19})+T(W/2,25,Q,{fs:14.5,w:700,a:'middle'});
    SV.forEach(([n,u,ch],s)=>{const y=52+s*(h+g),a=ask[s];b+=rect(1.5,y,W-3,h,a?mix(B,8):C,a?B:L,{rx:12,sw:a?2.5:1,c:a?'rd-new':''})+T(14,y+23,n,{fs:14.5,w:700})+T(14,y+40,u,{fs:12.5,fill:M})+T(W-14,y+23,A[s],{fs:nar?12.5:13.5,w:600,a:'end',fill:a?B:M});
      ch.forEach(([c,ms],k)=>{const yy=y+52+k*31,hit=(i===1&&s===1&&k<2)||(i===2&&s===1&&k===2);b+=T(14,yy+18,c,{fs:12.5,w:hit?700:400,fill:hit||!i?'var(--ink)':M});const all=i===4&&s===0&&k===1?[...ms,9]:ms;if(!all.length)b+=T(64,yy+18,'empty',{fs:12.5,fill:M});
        all.forEach((v,j)=>{const x=64+j*34,nw=v===9;b+=rect(x,yy,28,26,nw?O:hit||i===3?mix(B,50):mix(B,16),nw?O:B,{rx:5,c:nw?'rd-new':''})+T(x+14,yy+18,v,{fs:13,w:600,a:'middle',fill:nw?'var(--card)':'var(--ink)'})})})});
    return DBW.svg(W,52+2*(h+g)-g+2,b,Q+'. Server 0: '+A[0]+'. Server 1: '+A[1])});

  // ---- the week's writes by key
  fig('sl-keys',W=>{const K=[['user','By user'],['chat','By chat'],['month','By month']],gh=128,x0=68,ww=W-x0-52;let b='';
    K.forEach(([k,t],i)=>{const y=i*gh+16,v=D.keys[k]['last week'];b+=T(0,y,t,{fs:14,w:700});v.forEach((n,s)=>{const p=100*n/D.week,yy=y+10+s*23,c=p>50?X:B;b+=T(0,yy+13,'server '+s,{fs:12.5,fill:M})+rect(x0,yy,ww,17,S,null,{rx:3})+(p?rect(x0,yy,ww*p/100,17,mix(c,60),c,{rx:3}):'')+T(p>15&&p<30?x0+ww*.25+(p>25.6?14:8):x0+ww*p/100+6,yy+13,(p?p.toFixed(p>99?0:1):'0')+'%',{fs:12.5,w:p>50?700:400})});
      b+=line(x0+ww*.25,y+6,x0+ww*.25,y+102,'var(--ink)',1.3,1)});return DBW.svg(W,3*gh-8,b,'Share of the week written by each server: '+K.map(([k,t])=>t+' '+D.keys[k]['last week'].map(n=>(100*n/D.week).toFixed(1)+'%').join(', ')).join('; '))});

  // ---- 48 groups on 4 and 5 servers
  views('move','five',(W,m)=>{const n=m==='four'?4:5,cols=Array.from({length:n},()=>[]);for(let u=(m==='mod'?1:0);u<(m==='mod'?49:48);u++){const mv=m==='five'?D.moved.includes(u):m==='mod'?u%4!==u%5:false;cols[m==='mod'?u%5:mv?4:u%4].push([u,mv])}
    const cw=(W-(n-1)*10)/n,two=cw>=64,q=two?Math.min(34,(cw-18)/2):Math.min(38,cw-12),per=two?2:1,rows=Math.max(...cols.map(c=>Math.ceil(c.length/per))),h=rows*25+44;let b='',mvn=0;
    cols.forEach((c,s)=>{const x=s*(cw+10),sx=x+(cw-per*q-(per-1)*4)/2;b+=rect(x+.5,1,cw-1,h-2,C,s===4?O:L,{rx:10,sw:s===4?2:1})+T(x+cw/2,20,cw>=62?'server '+s:'S'+s,{fs:12.5,w:700,a:'middle'});c.forEach(([u,mv],j)=>{mvn+=mv;const xx=sx+(j%per)*(q+4),yy=30+Math.floor(j/per)*25;b+=rect(xx,yy,q,21,mv?mix(O,55):mix(B,15),mv?O:B,{rx:4})+T(xx+q/2,yy+15,u,{fs:12,a:'middle'})})});
    const say=m==='four'?'48 groups on 4 servers: 12 on each.':m==='five'?mvn+' of 48 groups move to the new server. All others stay.':mvn+' of 48 users move, most of them from one old server to another.';
    return '<p style="margin:0 0 8px;font-size:14px;min-height:2.8em"><b>'+say+'</b></p>'+DBW.svg(W,h,b,say)});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
