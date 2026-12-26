// The figures of lesson 9, 2D: the course's shared drawings (NTW), 40_js_h9_data.js (H9D, recorded) and 45_js_h9_rule.js (H9R).
(function(){
  if(!window.NTW||!window.RD||!window.H9D)return;const $=id=>document.getElementById(id),T=NTW.text,D=H9D,B='var(--c1)',O='var(--c2)',G='var(--good)',P='var(--c4)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',X_='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('h9-strip').innerHTML=NTW.strip({lesson:9});$('h9-place').textContent=NTW.place(9);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,c,r)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||4)+'" fill="'+mix(c,65)+'" stroke="'+c+'"/>',cross=(x,y)=>line(x-6,y-6,x+6,y+6,X_,3)+line(x-6,y+6,x+6,y-6,X_,3);
  const svg=(W,H,b,l)=>NTW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const three=[[3,B],[5,O],[7,P]],colOf={3:B,5:O,7:P};

  fig('h9-map',W=>NTW.map({width:W,show:['laptop','router','middle','resolver','front','app','model'],path:['laptop','router','middle','front'],say:{laptop:"Ana's, asks twenty questions",front:'chat.test, the door: ends every connection'}}));

  // ---- twenty dots on a time axis; dots of nearly the same time are stacked
  function dots(W,R,max,ticks){const x0=6,X=t=>x0+(W-x0-14)*t/max;let y=2,b='';
    R.forEach(([name,v,c,note])=>{b+=T(1,y+13,name,{fs:12.5,w:600})+T(W-1,y+13,note,{a:'end',fs:12.5,w:600});const bins=[];v.slice().sort((a,q)=>a-q).forEach(t=>{const g=bins[bins.length-1];if(g&&t-g[0]<30)g.push(t);else bins.push([t])});const base=y+66;b+=line(x0,base+5,W-6,base+5,L,1.4);
      bins.forEach(g=>{const mid=X(g.reduce((a,q)=>a+q,0)/g.length),cols=g.length>5?4:1;g.forEach((t,i)=>{b+=dot(mid+(cols>1?(i%4-1.5)*9:0),base-Math.floor(i/cols)*9,c,3.7)})});y+=80});
    ticks.forEach(t=>{b+=T(t?X(t):1,y+8,t+(t===ticks[ticks.length-1]?' ms':''),{a:t?(t===ticks[ticks.length-1]?'end':'middle'):'start',fs:12,fill:M})});return [b,y+12]}
  const lastOf=k=>Math.max(...D.done[k]);
  fig('h9-puz',W=>{const R=[['HTTP/1.1, 6 connections','h1 six, none',B],['HTTP/2','h2, none',G],['HTTP/2, one packet lost','h2, 1',O],['HTTP/3, one packet lost','h3, 1',G]].map(([n,k,c])=>[n,D.done[k],c,'last '+lastOf(k)]),[b,h]=dots(W,R,760,[0,180,360,540,720]);return svg(W,h,b,R.map(r=>r[0]+': '+r[3]+' ms').join('; '))});
  fig('h9-lossdots',W=>{const R=[['HTTP/1.1, 20 connections','h1 twenty, 1',B],['HTTP/2','h2, 1',O],['HTTP/3','h3, 1',G]].map(([n,k,c])=>[n,D.done[k],c,D.done[k].filter(t=>t>230).length+' late']),[b,h]=dots(W,R,500,[0,180,260,460]);return svg(W,h,b,R.map(r=>r[0]+': '+r[3]).join('; '))});

  // ---- lanes: one row per connection
  function lanes(W,A,max,o){o=o||{};const n=Math.max(...A.map(a=>a.c))+1,x0=o.names===false?2:20,rh=o.rh||28,X=t=>x0+(W-x0-4)*t/max;let b='';
    for(let c=0;c<n;c++)b+=(x0>2?T(1,c*rh+rh/2+5,String(c+1),{fs:12,fill:M}):'')+rect(x0,c*rh+2,W-x0-4,rh-5,S,L,{rx:3});
    A.forEach(a=>{const w=X(a.to)-X(a.from)-2,k=a.late?O:B;b+=rect(X(a.from)+1,a.c*rh+3,w,rh-7,mix(k,38),k,{rx:3})+(w>18?T(X(a.from)+1+w/2,a.c*rh+rh/2+4.5,String(a.q),{a:'middle',fs:12.5,w:600}):'')});
    const y=n*rh;for(let t=0;t<=max;t+=180)if(!(t+180===max&&(W-x0)*180/max<78))b+=T(t?X(t):x0,y+16,t+(t+180>max?' ms':''),{a:t?(t+100>max?'end':'middle'):'start',fs:12,fill:M});return [b,y+20]}
  fig('h9-rounds',W=>{const [b,h]=lanes(W,H9R.rule('six',20,'none'),720);return svg(W,h,b,'Six connections, four rounds: questions 1 to 6, 7 to 12, 13 to 18, 19 and 20, each round 180 ms')});

  // ---- one request in three forms
  fig('h9-forms',W=>{let y=2,b='';const mono=(x,yy,s,c)=>'<text x="'+x+'" y="'+yy+'" font-size="12.5" font-family="ui-monospace,Menlo,Consolas,monospace" fill="'+(c||I)+'">'+RD.esc(s)+'</text>';
    const head=(t,n)=>{b+=T(1,y+13,t,{fs:13.5,w:700})+T(W-1,y+13,n,{a:'end',fs:12.5,fill:M});y+=20},part=(c,label,L_)=>{const h=(label?19:4)+L_.length*17+6;b+=rect(.5,y,W-1,h,mix(c,12),c,{rx:7});let q=y+(label?15:2);if(label){b+=T(9,q,label,{fs:12.5,w:600,fill:c})}else q-=2;L_.forEach((s,i)=>{b+=mono(9,q+17+i*17-(label?1:1),s)});y+=h+5},body=['{"question":"What','  colour is the sky?"}'],heads=[':method: POST',':scheme: https',':authority: chat.test',':path: /v1/messages','content-type: application/json','content-length: 38'];
    head('HTTP/1.1','99 + 38 = 137 bytes');part(M,'',['POST /v1/messages HTTP/1.1','Host: chat.test','Content-Type: application/json','Content-Length: 38','(empty line)'].concat(body));y+=8;
    head('HTTP/2','9 + 38, 9 + 38 = 94 bytes');part(B,'headers, 38 bytes, number 1',heads);part(G,'data, 38 bytes, number 1, the last',body);y+=8;
    head('HTTP/3','2 + 28, 2 + 38 = 70 bytes');part(B,'headers, 28 bytes',heads);part(G,'data, 38 bytes',body);return svg(W,y,b,'The same request as HTTP/1.1 text, 137 bytes, as two HTTP/2 frames, 94 bytes, and as two HTTP/3 frames, 70 bytes')});

  // ---- animation a: three answers on one connection
  const W5=['The',' sky',' is',' blue','.'],FR=[[3,'status'],[5,'status'],[7,'status'],[3,0],[5,0],[7,0],[5,1],[3,1],[7,1],[5,2],[3,2],[7,2],[5,3],[3,3],[7,3],[5,4],[3,4],[7,4]],A=[{t:82,from:0,to:3},{t:283,from:3,to:6},{t:333,from:6,to:9},{t:433,from:12,to:15},{t:483,from:15,to:18}];
  function sceneA(W,s){let b=T(1,14,'the connection, at '+s.t+' ms',{fs:13,w:700});const cw=(W-8)/3;b+=rect(1,22,W-2,48,S,L,{rx:6});
    FR.slice(s.from,s.to).forEach(([n,w],i)=>{const x=4+i*cw,c=colOf[n];b+=rect(x,26,cw-5,40,mix(c,30),c,{rx:5,c:'rd-new'})+T(x+(cw-5)/2,42,'number '+n,{a:'middle',fs:12,w:700})+T(x+(cw-5)/2,59,w==='status'?'status 200':'"'+W5[w].trim()+'"',{a:'middle',fs:12.5})});
    b+=T(1,94,'arrived first',{fs:12,fill:M})+T(W-1,94,'last',{a:'end',fs:12,fill:M})+T(1,122,'in the program, sorted by number',{fs:13,w:700});
    three.forEach(([n,c],i)=>{const y=130+i*42,got=FR.slice(0,s.to).filter(f=>f[0]===n).map(f=>f[1]),words=got.filter(w=>w!=='status').map(w=>W5[w]).join('');b+=rect(1,y,W-2,36,mix(c,14),c,{rx:6})+T(10,y+23,String(n),{fs:14,w:700,fill:c})+T(30,y+23,words||'200, no word yet',{fs:13.5,fill:words?I:M})+(s.to===18?T(W-10,y+23,'complete',{a:'end',fs:12.5,w:600,fill:G}):'')});
    return svg(W,256,b,'At '+s.t+' ms, frames '+FR.slice(s.from,s.to).map(f=>f[0]).join(', ')+' arrive')}
  const elA=$('h9-dr-a'),anA=RD.anim({card:'h9-fig-a',ctl:'h9-ctl-a',n:A.length,draw:i=>{elA.innerHTML=sceneA(RD.width(elA),A[i])},ms:4200,label:'Moment',list:'h9-sx-a'});

  // ---- the table of headers
  fig('h9-table',W=>{const R=[['83',3,':method: POST',0],['87',7,':scheme: https',0],['c1',65,':authority: chat.test',1],['c0',64,':path: /v1/messages',1],['bf',63,'content-type: application/json',1],['be',62,'x-api-key: demo-key-ana-...',1]];let b=T(1,13,'byte',{fs:12,fill:M})+T(62,13,'entry',{fs:12,fill:M})+T(102,13,'means',{fs:12,fill:M}),y=20;
    R.forEach(([h,n,t,own])=>{const c=own?O:B;b+=rect(1,y,34,26,S,M)+T(18,y+18,h,{a:'middle',fs:13,w:700})+NTW.arrow(37,y+13,54,y+13,{c})+rect(58,y,W-59,26,mix(c,14),c)+T(66,y+18,String(n),{fs:13,w:700})+T(96,y+18,t,{fs:W<330?11.5:12.5});y+=32});
    b+=rect(1,y+6,14,14,mix(B,14),B,{rx:3})+T(22,y+18,'printed in the specification',{fs:12.5})+rect(1,y+28,14,14,mix(O,14),O,{rx:3})+T(22,y+40,'added by the first request',{fs:12.5});return svg(W,y+48,b,R.map(r=>'byte '+r[0]+' is entry '+r[1]+', '+r[2]).join('; '))});
  fig('h9-limits',W=>{const X=v=>1+(W-3)*v/100000;let b='';[['first file: no new room',65535,O,'65,535, stopped'],['second file: new room',100000,G,'100,000, complete']].forEach(([n,v,c,t],i)=>{const y=2+i*62;b+=T(1,y+13,n,{fs:12.5,w:600})+rect(1,y+20,W-3,26,S,L,{rx:4})+rect(1,y+20,X(v)-1,26,mix(c,45),c,{rx:4})+T(10,y+38,t,{fs:12.5,w:600})});b+=line(X(65535),20,X(65535),118,I,1.6,1);return svg(W,122,b,'The first file stopped at 65,535 bytes, the second is complete with 100,000')});

  // ---- animation b: one gap in TCP
  const Bs=[{t:140},{t:180},{t:220},{t:260}];
  function sceneB(W,s){const n=20,cw=(W-4)/10,cell=(i,x,y,c,d)=>rect(x,y,cw-3,20,c?mix(c,40):C,c||M,{rx:3,d})+T(x+(cw-3)/2,y+14.5,String(i),{a:'middle',fs:12,w:600});let b=T(1,14,s.t+' ms',{fs:15,w:700});
    b+=T(1,38,'on the line',{fs:12.5,w:600})+rect(1,44,W-2,52,S,L,{rx:6});const grid=(y,f)=>{let o='';for(let i=1;i<=n;i++)o+=f(i,2+((i-1)%10)*cw,y+Math.floor((i-1)/10)*24);return o};
    if(s.t===140)b+=grid(47,(i,x,y)=>cell(i,x+1,y,i===1?null:B,i===1)+(i===1?cross(x+cw/2,y+10):''));else if(s.t===180)b+=T(W/2,75,'\u201cstill waiting for 1\u201d goes to the server',{a:'middle',fs:12.5,w:600});else if(s.t===220)b+=rect(W/2-24,58,48,24,mix(O,40),O,{c:'rd-new'})+T(W/2,75,'1',{a:'middle',fs:13,w:700});else b+=T(W/2,75,'nothing more to wait for',{a:'middle',fs:12.5,fill:M});
    b+=T(1,118,"kept by the laptop's TCP",{fs:12.5,w:600})+rect(1,124,W-2,52,S,L,{rx:6});const held=s.t===180||s.t===220;b+=held?grid(127,(i,x,y)=>i===1?rect(x+1,y,cw-3,20,C,X_,{rx:3,d:1})+T(x+(cw-1)/2,y+14.5,'?',{a:'middle',fs:13,w:700,fill:X_}):cell(i,x+1,y,B)):T(W/2,155,'nothing',{a:'middle',fs:12.5,fill:M});
    b+=T(1,198,'handed to the program',{fs:12.5,w:600})+rect(1,204,W-2,52,s.t===260?mix(G,12):S,s.t===260?G:L,{rx:6})+(s.t===260?grid(207,(i,x,y)=>cell(i,x+1,y,G)):T(W/2,235,'nothing yet',{a:'middle',fs:12.5,fill:M}));return svg(W,260,b,'At '+s.t+' ms: '+(s.t===260?'all twenty answers handed over':s.t===140?'packet 1 is lost':'answers 2 to 20 are kept back'))}
  const elB=$('h9-dr-b'),anB=RD.anim({card:'h9-fig-b',ctl:'h9-ctl-b',n:Bs.length,draw:i=>{elB.innerHTML=sceneB(RD.width(elB),Bs[i])},ms:4600,label:'Moment',list:'h9-sx-b'});RD.onResize(()=>{anA.redraw();anB.redraw()});

  // ---- QUIC: packets are confirmed, bytes are ordered
  fig('h9-packs',W=>{const c4=[B,O,P,'var(--c6)'],pw=74;let b=T(1,13,'packet',{fs:12.5,w:600})+T(pw+8,13,'what it carries',{fs:12.5,w:600}),y=20;const row=(n,a,lost,end,again)=>{const c=c4[a-1];b+=rect(1,y,pw-4,30,S,M)+T(pw/2-1,y+20,'no. '+n,{a:'middle',fs:12.5,w:700})+rect(pw+4,y,W-pw-5,30,lost?C:mix(c,30),lost?X_:c,{d:lost})+T(pw+12,y+20,'answer '+a+', bytes 0 to 99',{fs:12.5})+T(W-8,y+20,end,{a:'end',fs:12,w:700,fill:lost?X_:G});y+=35};
    row(1,1,1,'lost');row(2,2,0,'to the program');row(3,3,0,'to the program');row(4,4,0,'to the program');const box=(t,c)=>{const q=NTW.wrap(t,W-22,12.5),h=q.length*17+11;b+=rect(1,y+2,W-2,h,mix(c,13),c)+q.map((s,i)=>T(10,y+20+i*17,s,{fs:12.5,w:600})).join('');y+=h+9};
    box('laptop to server: 2, 3 and 4 have arrived',B);box('server: three later ones, but not 1. So 1 is lost',O);row(5,1,0,'to the program');return svg(W,y-3,b,'Packet 1 with answer 1 is lost; packets 2 to 4 arrive and go to the program; the laptop confirms 2, 3, 4; the server sends answer 1 again in packet 5')});
  // ---- two ways of numbering
  fig('h9-numb',W=>{const c4=[B,O,P,'var(--c6)'],Q=[1,2,3,4,1,2,3,4],cw=(W-2)/8;let b=T(1,13,'TCP: one numbering for all',{fs:13,w:700});Q.forEach((a,i)=>{const x=1+i*cw,gone=i===4,wait=i>4;b+=T(x+cw/2-1,34,String(i+1),{a:'middle',fs:12,fill:M})+rect(x,40,cw-3,28,gone?C:mix(c4[a-1],wait?14:42),gone?X_:c4[a-1],{d:gone||wait})+(gone?cross(x+cw/2-1,54):T(x+cw/2-1,59,'A'+a,{a:'middle',fs:12.5,w:600}))});
    b+=T(1+4.5*cw,86,'gap',{a:'middle',fs:12,w:600,fill:X_})+T(1+6.5*cw,86,'must wait',{a:'middle',fs:12,w:600,fill:O});let y=112;b+=T(1,y,'QUIC: each answer has its own',{fs:13,w:700});y+=10;
    for(let a=1;a<=4;a++){b+=T(1,y+19,'answer '+a,{fs:12.5});for(let k=0;k<2;k++){const x=70+k*(cw+8),gone=a===1&&k===1;b+=rect(x,y,cw+2,28,gone?C:mix(c4[a-1],42),gone?X_:c4[a-1],{d:gone})+(gone?cross(x+cw/2+1,y+14):T(x+cw/2+1,y+19,String(k+1),{a:'middle',fs:12.5,w:600}))}b+=T(W-1,y+19,a===1?'waits':'handed over',{a:'end',fs:12.5,w:600,fill:a===1?X_:G});y+=34}
    return svg(W,y,b,'TCP: pieces 1 to 8 of four answers; piece 5 is lost and 6 to 8 wait. QUIC: only answer 1 waits for its second piece')});

  const lad=(ms,aria)=>W=>NTW.ladder({width:W,who:['laptop','front proxy'],messages:ms,scale:.5,aria});
  fig('h9-lad1',lad([{from:0,to:1,at:0,text:'TCP: connect?',kind:'connection'},{from:1,to:0,at:40,text:'yes',kind:'connection'},{from:0,to:1,at:80,text:'TLS: keys?',kind:'key'},{from:1,to:0,at:120,text:'key part, certificate',kind:'key'},{from:0,to:1,at:160,text:'GET /health',kind:'question'},{from:1,to:0,at:200,text:'answer',kind:'answer'}],'HTTP/2: connection 80 ms, encryption 80 ms, request 80 ms, answer at 240 ms'));
  fig('h9-lad2',lad([{from:0,to:1,at:0,text:'QUIC: connect, keys?',kind:'key'},{from:1,to:0,at:40,text:'yes, key part, certificate',kind:'key'},{from:0,to:1,at:80,text:'GET /health',kind:'question'},{from:1,to:0,at:120,text:'answer',kind:'answer'}],'HTTP/3: connection and encryption 80 ms, request 80 ms, answer at 160 ms'));
  fig('h9-visits',W=>{let y=2,b='';const st=(t,s,c)=>{const Lw=NTW.wrap(s,W-24,12.5),h=22+Lw.length*17+4;b+=rect(.5,y,W-1,h,mix(c,13),c,{rx:7})+T(10,y+17,t,{fs:12.5,w:700,fill:c})+Lw.map((q,i)=>T(10,y+35+i*17,q,{fs:12.5})).join('');y+=h;},down=()=>{b+=NTW.arrow(W/2,y+1,W/2,y+17,{c:M});y+=19},title=t=>{b+=T(1,y+14,t,{fs:13.5,w:700});y+=22};
    title('First visit: TCP');st('client, in the handshake','I speak h2 and http/1.1',B);down();st('server, in the handshake','h2',G);down();st('server, with the answer','next time: HTTP/3 on UDP port 443',O);y+=12;title('Next visit: QUIC');st('client, from memory','begins with QUIC at once, HTTP/3',B);down();st('if nothing comes back','TCP again, and h2 or http/1.1',M);return svg(W,y+1,b,'First visit over TCP: the client offers h2 and http/1.1, the server picks h2 and hints at HTTP/3. Next visit: QUIC, with TCP as the way back')});
  [['h9-bars1','one',[B,O,G]],['h9-bars','again',[B,O]]].forEach(([id,key,cols])=>fig(id,W=>{const R=D[key],max=750;let b='',y=2;R.forEach(([n,v],i)=>{const c=cols[i],w=(W-70)*v/max;b+=T(1,y+13,n,{fs:12.5,w:600})+rect(1,y+20,w,22,mix(c,50),c,{rx:3})+T(w+8,y+36,v+' ms',{fs:12.5,w:700});y+=54});return svg(W,y-6,b,R.map(r=>r[0]+': '+r[1]+' ms').join('; '))}));

  // ---- the live box
  (function(){const st={way:'six',lose:'none'},N=$('h9-n');
    function go(){const n=+N.value,A=H9R.rule(st.way,n,st.lose);$('h9-no').textContent=n;const calm=H9R.rule(st.way,n,'none'),last=Math.max(...A.map(a=>a.to)),late=A.filter((a,i)=>a.to>calm[i].to).length,rounds=Math.ceil(n/6);
      const say=st.way==='six'?(rounds+' rounds of 180 ms: '+rounds+' × 180 = '+rounds*180+' ms.'+(st.lose==='none'?'':' That is without the loss. The lost packet has nothing behind it on its connection, so the timer repairs it 280 ms later. Other connections take over the waiting questions.')):st.lose==='none'?'All questions leave at once: one round, 180 ms.':{each:'The other connections notice nothing. On its own connection the lost packet has nothing behind it, so the server waits for its timer, 280 ms from the moment of sending: 140 + 280 + 40 = 460 ms.',h2:'One line of bytes: the lost answer and all behind it wait one more trip, 180 + 80 = 260 ms.',h3:'Only the answer with the gap waits, one more trip: 180 + 80 = 260 ms.'}[st.way];
      $('h9-res').innerHTML='<div class="h9-big"><div><div class="k">last answer</div><div class="v">'+last+' ms</div></div><div><div class="k">later than without the loss</div><div class="v">'+(st.lose==='none'?'-':late+' of '+n)+'</div></div><div><div class="k">connections</div><div class="v">'+(st.way==='six'?6:st.way==='each'?n:1)+'</div></div></div><p class="say">'+say+'</p>';
      const el=$('h9-lanes'),W=RD.width(el),own=st.way!=='six',max=st.way==='six'?900:540,[b,h]=lanes(W,own?A.map((a,i)=>({...a,c:i})):A.map((a,i)=>({...a})),max,own?{rh:21}:{});el.innerHTML=svg(W,h,b,'Time line of '+n+' answers, the last at '+last+' ms')}
    [['h9-way','way'],['h9-lose','lose']].forEach(([id,k])=>RD.seg($(id),v=>{st[k]=v;go()}));N.addEventListener('input',go);stat.push(go)})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
