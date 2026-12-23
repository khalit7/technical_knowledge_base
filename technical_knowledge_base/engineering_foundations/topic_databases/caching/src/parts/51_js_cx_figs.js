// The figures of lesson 12, 2D, from 50_js_cx_data.js (CXD, recorded on PostgreSQL 18.7 and Redis 8.12.2) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.CXD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.CXD,B='var(--c1)',O='var(--c4)',M='var(--mute)',S='var(--soft)',L='var(--line)',G='var(--good)',X='var(--bad)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('cx-strip').innerHTML=DBW.strip({lesson:12});$('cx-place').textContent=DBW.place(12);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 4"':'')+'/>';
  const head=(x,y,s,c)=>'<path d="M'+r1(x)+' '+r1(y)+' l'+(-9*s)+' -5 l0 10 Z" fill="'+c+'"/>';
  const cell=(k,v,c)=>'<div class="'+(c||'')+'"><div class="k">'+k+'</div><div class="v">'+v+'</div></div>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the four columns: request 1, Redis, PostgreSQL, request 2; one arrow for each recorded step
  function lanes(key,o){if(!$('cx-fig-'+key))return;const R=D.runs[o.run||key],n=R.length,host=$('cx-tl-'+key);
    const word=s=>{const v=s.x,t=v&&typeof v==='string'&&v[0]==='['?JSON.parse(v).slice(-1)[0][1]:v;switch(s.a){case 'GET':return 'GET: '+(t===null?'nothing':t);case 'SELECT':return 'SELECT: '+t;case 'UPDATE':return 'UPDATE: '+s.v;case 'DEL':return 'DEL: '+s.x+' removed';case 'SET':return 'SET '+s.c;case 'TICKET':return 'SET ticket '+s.v;case 'SET IFEQ':return s.x?'SET if '+s.v+': stored':'SET if '+s.v+': refused';case 'WAIT':return 'one minute passes';default:return s.a}};
    const draw=i=>{const W=RD.width(host),nar=W<430,m=nar?26:52,x=[m,m+(W-2*m)*.36,m+(W-2*m)*.68,W-m],y0=48,dy=34,H=y0+n*dy+10;let b='';
      const hd=(k,t,u,c,a)=>{const tx=a==='start'?0:a==='end'?W:x[k];return T(tx,14,t,{a,fs:12.5,w:700})+T(tx,30,u,{a,fs:12,fill:M})};
      b+=hd(0,'Request 1',o.who[0],B,'start')+hd(1,'Redis','',M,'middle')+hd(2,nar?'Postgres':'PostgreSQL','',M,'middle')+hd(3,'Request 2',o.who[1],O,'end');
      x.forEach((v,k)=>b+=line(v,38,v,H-4,k===0?B:k===3?O:'var(--dim)',k%3?1.2:1.6,1));
      const hold=()=>{if(o.hold&&i>=o.hold[0]){const e=Math.min(i,o.hold[1]);b+=rect(x[0]-4,y0+o.hold[0]*dy+16,8,(e-o.hold[0])*dy+(e===o.hold[1]?0:14),mix(X,60),X,{rx:3})}};
      R.forEach((s,j)=>{if(j>i)return;const y=y0+j*dy+18,on=j===i,c=s.r===1?B:O;if(on)b+=rect(1,y-20,W-2,dy-2,mix(c,9),'none',{rx:6,c:'rd-new'});
        if(s.a==='WAIT'){b+=line(8,y-3,W-8,y-3,M,1,1)+'<g class="hl">'+T(W/2,y+1,word(s),{a:'middle',fs:12.5,w:600})+'</g>';return}
        const f=s.r===1?x[0]:x[3],t=/SELECT|UPDATE|BEGIN|COMMIT/.test(s.a)?x[2]:x[1],q=t>f?1:-1,bad=o.bad&&o.bad.includes(j),col=bad?X:c;
        b+=line(f+5*q,y,t-8*q,y,col,on?2.6:1.8)+head(t-1*q,y,q,col)+'<g class="hl">'+T(q>0?f+8:f-8,y-6,word(s),{a:q>0?'start':'end',fs:12.5,w:on||bad?700:500,fill:bad?X:'var(--ink)'})+'</g>'});
      hold();const s=R[i],v=s.c===null?'nothing':s.c,wrong=s.c&&s.c!==s.d&&!/^ticket/.test(s.c);
      host.innerHTML='<div class="cx-now">'+cell('Redis holds',v,wrong?'bad':i===n-1&&s.c===s.d?'good':'')+cell('PostgreSQL holds',s.d)+'</div>'+DBW.svg(W,H,b,'Step '+(i+1)+' of '+n+': request '+s.r+', '+word(s)+'. Redis holds '+v+', PostgreSQL holds '+s.d)};
    let last=0;const a=RD.anim({card:'cx-fig-'+key,ctl:'cx-ctl-'+key,n,ms:4600,label:'Step',list:'cx-sx-'+key,draw:i=>{last=i;draw(i)}});RD.onResize(()=>draw(last))}
  lanes('before',{who:['renames','loads'],bad:[5]});lanes('stale',{who:['loads','renames'],hold:[1,4],bad:[4]});lanes('ticket',{who:['loads','renames'],hold:[2,5]});

  // ---- LRU with three places
  if($('cx-fig-lru')){const host=$('cx-dr-lru');let last=0;const draw=i=>{last=i;const W=RD.width(host),s=D.lru[i],g=8,w=(W-2-2*g)/3,p=i?D.lru[i-1].held:[];let b=T(1,16,'Request '+(i+1)+': '+s.ask,{fs:14,w:700})+T(W-1,16,s.hit?'hit':'miss',{a:'end',fs:14,w:700,fill:s.hit?G:X});
      for(let k=0;k<3;k++){const h=s.held[k],nw=h===s.ask,x=1+k*(w+g);b+=rect(x,32,w,58,h?(nw?mix(s.hit?G:B,24):S):'none',h?(nw?(s.hit?G:B):'var(--dim)'):L,{d:!h,c:nw?'rd-new':''})+T(x+w/2,66,h||'free',{a:'middle',fs:14,w:h?600:400,fill:h?'var(--ink)':M})}
      b+=T(1,108,'used last',{fs:12,fill:M})+T(W-1,108,'used longest ago',{a:'end',fs:12,fill:M});
      if(s.out)b+=rect(1+2*(w+g),120,w,34,mix(X,14),X,{d:1,c:'rd-new'})+T(1+2*(w+g)+w/2,142,s.out+' goes',{a:'middle',fs:13,w:600});
      host.innerHTML=DBW.svg(W,158,b,'Request '+(i+1)+', '+s.ask+': '+(s.hit?'hit':'miss')+'. Held: '+s.held.join(', ')+(s.out?'. Thrown out: '+s.out:''))};
    RD.anim({card:'cx-fig-lru',ctl:'cx-ctl-lru',n:6,ms:3600,label:'Request',list:'cx-sx-lru',draw});RD.onResize(()=>draw(last))}

  // ---- the puzzle
  fig('cx-puz',W=>{const g=12,w=(W-g)/2;let b='';[['PostgreSQL','Brown rice','the new title',G],['Redis','Cooking rice','the deleted copy',X]].forEach(([n,t,u,c],k)=>{const x=k*(w+g);b+=T(x+1,16,n+' answers',{fs:13,w:600})+rect(x+.5,26,w-1,64,mix(c,14),c)+T(x+w/2,55,t,{a:'middle',fs:W<400?15:18,w:700})+T(x+w/2,77,u,{a:'middle',fs:12.5})});return DBW.svg(W,94,b,'PostgreSQL answers Brown rice, Redis answers Cooking rice')});
  // ---- who asks: three horizontal bars
  const bars=(W,rows,max,lab,full)=>{let b='';rows.forEach(([t,v,s,c],i)=>{const y=i*56;b+=T(1,y+14,t,{fs:13,w:600})+T(W-1,y+14,s,{a:'end',fs:13,w:600})+(full?rect(.5,y+22,W-1,20,S,L,{rx:4}):'')+rect(.5,y+22,Math.max(2,(W-1)*v/max),20,mix(c||B,55),c||B,{rx:4})});return DBW.svg(W,rows.length*56-8,b,lab)};
  fig('cx-skew',W=>{const c=k=>D.ask[2].find(r=>r[0]===k)[1],p=v=>Math.round(v*100)+'% of the requests';return bars(W,[['busiest 1% of the users',D.ask[0],p(D.ask[0])],['busiest 10%',D.ask[1],p(D.ask[1])],['busiest half',c(50000),p(c(50000))]],1,'The busiest 1% make 16%, the busiest 10% make 42%, the busiest half 83% of the requests',1)});
  fig('cx-hitfig',W=>bars(W,[['hit rate 80%',200,'200'],['hit rate 90%',100,'100'],['hit rate 95%',50,'50'],['hit rate 99%',10,'10'],['the cache is empty',1000,'1,000 of 1,000',X]],1000,'Queries that reach the database out of 1,000 requests: 200, 100, 50, 10; all 1,000 with an empty cache',1));
  // ---- cache-aside: hit and miss
  fig('cx-path',W=>{const bw=W<400?80:104,h=40,x=[0,(W-bw)/2,W-bw];let b='';const box=(k,y,t,c)=>rect(x[k]+.5,y,bw-1,h,mix(c,16),c)+T(x[k]+bw/2,y+25,t,{a:'middle',fs:13,w:600});
    const go=(a,z,y,t,c,lb)=>{const q=z>a?1:-1;return line(a,y,z-7*q,y,c,2)+head(z,y,q,c)+'<g class="hl">'+T((a+z)/2,y+(lb?17:-6),t,{a:'middle',fs:12.5,w:600})+'</g>'};
    b+=T(1,16,'Hit: one trip',{fs:13.5,w:700})+box(0,38,'the app',B)+box(1,38,'Redis',G)+box(2,38,W<400?'Postgres':'PostgreSQL','var(--dim)')+go(bw,x[1],50,'1',G)+go(x[1],bw,68,'the list',G,1)+T(x[2]+bw/2,94,'not asked',{a:'middle',fs:12.5,fill:M});
    const y=132;b+=T(1,y,'Miss: three trips',{fs:13.5,w:700})+rect(.5,y+22,bw-1,106,mix(B,16),B)+T(bw/2,y+79,'the app',{a:'middle',fs:13,w:600})+box(1,y+22,'Redis',G)+box(2,y+88,W<400?'Postgres':'PostgreSQL',O);
    b+=go(bw,x[1],y+30,'1',M)+go(bw,x[1],y+54,'3',G)+go(bw,x[2],y+98,'2',O)+go(x[2],bw,y+116,'the list',O,1)+T(x[1]+bw+8,y+34,'1 nothing there',{fs:12.5})+T(x[1]+bw+8,y+52,'3 store it',{fs:12.5});
    return DBW.svg(W,y+142,b,'A hit: the app asks Redis and gets the list. A miss: 1 the app asks Redis and gets nothing, 2 it asks PostgreSQL, 3 it stores the list in Redis')});
  // ---- 17 requests, LRU against LFU
  fig('cx-dr-lfu',W=>{const h=21,y0=44,c=[34,34+(W-34)*.5+4],w=(W-34)/2-6;let b=T(1,34,'asks',{fs:12,fill:M});['LRU: 7 hits','LFU: 10 hits'].forEach((t,k)=>b+=T(c[k],16,t,{fs:14,w:700})+T(c[k],34,'holds afterwards',{fs:12,fill:M}));
    D.LRU.forEach((s,i)=>{const y=y0+i*h,one=/^s/.test(s.ask);if(one)b+=rect(0,y,W,h,mix(M,10),'none',{rx:0});b+=T(4,y+15,s.ask,{fs:13,w:700});[s,D.LFU[i]].forEach((r,k)=>{b+=rect(c[k],y+1.5,w,h-3,r.hit?mix(G,30):C,r.hit?G:L,{rx:4});const held=[...r.held].sort();held.forEach((v,j)=>b+=T(c[k]+w*(j+.5)/4,y+15,v,{a:'middle',fs:12,w:/^s/.test(v)?400:700,fill:/^s/.test(v)?M:'var(--ink)'}))})});
    return DBW.svg(W,y0+17*h+2,b,'17 requests: LRU has 7 hits, LFU has 10. After the four one-time lists LRU holds only them; LFU still holds A, B and C')});
  // ---- 200 squares twice
  fig('cx-stfig',W=>{const n=25,s=W/n,h=8*s;let b='';[['No protection','200 queries',()=>1],['One asks, the others wait','1 query',i=>i===0]].forEach(([t,u,f],k)=>{const y=k*(h+44);b+=T(1,y+16,t,{fs:13.5,w:700})+T(W-1,y+16,u,{a:'end',fs:13.5,w:700,fill:k?G:X});for(let i=0;i<200;i++)b+=rect((i%n)*s+1,y+26+Math.floor(i/n)*s,s-2,s-2,f(i)?mix(X,75):mix(M,28),'none',{rx:2})});
    return DBW.svg(W,2*(h+44)-14,b,'200 requests: without protection all 200 ask the database; with single flight one asks and 199 wait')});
  // ---- single flight in time: the question on top, three requests below (a sketch)
  fig('cx-flfig',W=>{const x0=W<430?88:104,w=W-x0-2,h=22,X0=f=>x0+f*w;let b=T(1,19,'the question',{fs:13,w:700})+rect(X0(.06),4,.8*w,h,mix(G,45),G,{rx:5})+T(X0(.46),19,W<430?'asks PostgreSQL':'asks PostgreSQL: one query',{a:'middle',fs:12.5,w:600});
    [.04,.16,.34].forEach((s,i)=>{const y=44+i*30,e=i?.86:.52;b+=T(1,y+15,'request '+(i+1),{fs:13})+rect(X0(s),y,(e-s)*w,h,mix(B,16),B,{rx:5,d:!i})+T(X0(s)+8,y+15,i?'waits':W<430?'starts it':'starts it, waits',{fs:12});if(i)b+='<circle cx="'+r1(X0(.86)+12)+'" cy="'+(y+11)+'" r="5.5" fill="'+G+'"/>';else b+=T(X0(e)+7,y+15,'gives up',{fs:12.5,w:600,fill:X})});
    b+=line(X0(.86),4,X0(.86),44+3*30-6,G,1.4,1);return DBW.svg(W,154,b+'<circle cx="7" cy="143" r="5.5" fill="'+G+'"/>'+T(18,147,'has the answer. A sketch: time runs to the right.',{fs:12}),'Request 1 starts the question and gives up; the question goes on, and requests 2 and 3 get its answer')});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
