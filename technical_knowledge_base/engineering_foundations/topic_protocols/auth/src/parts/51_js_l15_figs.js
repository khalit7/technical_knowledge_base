// The figures of lesson 15, 2D: the course's shared drawings (NTW) and 40_js_l15_data.js (L15D, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.L15D)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',V='var(--c4)',G='var(--good)',X='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('l15-strip').innerHTML=NTW.strip({lesson:15});$('l15-place').textContent=NTW.place(15);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10,c=ok===1?G:ok===-1?X:M;return {h,b:rect(.5,y,W-1,h,mix(c,14),ok?c:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,t,sub,c,p)=>rect(x,y,w,h,c?mix(c,p||16):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+5),t,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12,fill:M}):'');
  const mark=(x,y,ok)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="8.5" fill="'+(ok?G:X)+'"/>'+(ok?'<path d="M'+r1(x-4)+' '+r1(y)+'l3 3.4l5.4 -6.4" fill="none" stroke="var(--card)" stroke-width="2.2"/>':'<path d="M'+r1(x-3.4)+' '+r1(y-3.4)+'l6.8 6.8m0 -6.8l-6.8 6.8" fill="none" stroke="var(--card)" stroke-width="2.2"/>');


  fig('l15-map',W=>NTW.map({show:['laptop','router','middle','front','app'],path:['laptop','router','middle','front','app'],lit:['app'],say:{laptop:'Ana, with a browser and a program',front:'chat.test, the door',app:'the chat service: who is it?'},width:W,aria:'Ana’s laptop, home router, middle router, front proxy of chat.test, and behind it the chat service, which decides who is asking'}));

  // ---- 401, 403, 404
  fig('l15-doors',W=>{const bw=Math.min(W*.52,200),ex=bw+44,ew=W-ex-1;let b=box(1,1,bw,36,'request',''),y=37;
    [['who is it?','401','I do not know you'],['is there such a chat, and may she know?','404','nothing here for you'],['may she do this?','403','I know you: no']].forEach(([q,s,t],i)=>{const Q=NTW.wrap(q,bw-14,13),h=Q.length*17+20;b+=arr(bw/2,y+1,bw/2,y+21,B);if(i)b+=T(bw/2+9,y+15,'yes',{fs:12,fill:M});y+=23;
      b+=rect(1,y,bw,h,mix(B,13),B,{sw:1.8})+Q.map((l,k)=>T(1+bw/2,y+24+k*17-1,l,{a:'middle',fs:13,w:700})).join('');b+=arr(bw+3,y+h/2,ex-3,y+h/2,X)+T(bw+22,y+h/2-7,'no',{a:'middle',fs:12,fill:M});
      const S=NTW.wrap(t,ew-10,12),eh=Math.max(h,S.length*15+28),ey=y+h/2-eh/2;b+=rect(ex,ey,ew,eh,mix(X,13),X,{sw:1.6})+T(ex+ew/2,ey+19,s,{a:'middle',fs:14,w:700})+S.map((l,k)=>T(ex+ew/2,ey+35+k*15,l,{a:'middle',fs:12,fill:M})).join('');y+=h});
    b+=arr(bw/2,y+1,bw/2,y+21,G)+T(bw/2+9,y+15,'yes',{fs:12,fill:M});y+=23;b+=rect(1,y,bw,34,mix(G,16),G,{sw:2})+T(1+bw/2,y+22,'200: the chat',{a:'middle',fs:13,w:700});
    return svg(W,y+36,b,'A request meets three questions. Who is it? No: 401. Is there such a chat, and may she know about it? No: 404. May she do this? No: 403. Three times yes: 200')});

  // ---- key, fingerprint, list
  fig('l15-keyfig',W=>{let b='',y=0;const g=16,w=(W-g)/2,R=[['demo-key-..-real','3dd9e989...',1],['demo-key-..-reel','d34dd1f7...',0]];
    R.forEach(([k,f,ok],i)=>{const x=i*(w+g);b+=T(x+w/2,13,ok?'the right key':'one letter wrong',{a:'middle',fs:12.5,fill:M})+box(x+1,20,w-2,34,k,'',O)+arr(x+w/2,56,x+w/2,86,M)+T(x+w/2+9,75,'SHA-256',{fs:12,fill:M})+box(x+1,89,w-2,34,f,'',B)+arr(x+w/2,125,x+w/2,151,ok?G:X)+mark(x+w/2+18,138,ok)});
    y=154;b+=rect(1,y,W-2,96,mix(M,7),M)+T(12,y+19,'the service’s list',{fs:12.5,w:700});b+=rect(10,y+28,W-20,26,mix(G,18),G,{sw:1.6})+T(20,y+46,'3dd9e989...',{fs:13,w:700})+T(W-20,y+46,'ana',{a:'end',fs:13,w:700});b+=rect(10,y+60,W-20,26,C,L)+T(20,y+78,'... other customers',{fs:12.5,fill:M});
    return svg(W,y+98,b,'The right key gives the fingerprint 3dd9e989, which stands in the list beside ana. With one letter wrong the fingerprint is d34dd1f7, which is not in the list')});

  // ---- what the log keeps
  fig('l15-logfig',W=>{let b='',y=0;[['key in the address','GET /v1/me?key=demo-key...',1,'(no header with a key)'],['key in a header','GET /v1/me',0,'x-api-key: demo-key...']].forEach(([t,a,bad,h])=>{b+=T(1,y+13,t,{fs:13,w:700});y+=20;b+=rect(1,y,W-2,28,mix(bad?X:B,14),bad?X:B,{sw:1.6})+T(11,y+19,a,{fs:13,w:700});b+=rect(1,y+31,W-2,28,bad?'none':mix(O,14),bad?L:O,{d:bad})+T(11,y+50,h,{fs:12.5,fill:bad?M:'var(--ink)'});y+=62;
      b+=arr(W/2,y,W/2,y+22,bad?X:M)+T(W/2+10,y+15,'first line only',{fs:12,fill:M});y+=25;b+=rect(1,y,W-2,28,mix(M,8),bad?X:M)+T(11,y+19,'log: '+a,{fs:12.5,w:600});b+=mark(W-16,y+14,!bad);y+=50});return svg(W,y-18,b,'With the key in the address, the log line contains the key. With the key in a header, the log line contains only the path')});

  fig('l15-ladder',W=>NTW.ladder({who:['browser','chat service'],width:W,times:false,scale:.8,messages:[{from:0,to:1,at:0,took:40,text:'name and password',kind:'login'},{from:1,to:0,at:80,took:40,text:'Set-Cookie: login=8 to 9 ...',kind:'key'},{from:0,to:1,at:160,took:40,text:'who am I? Cookie: login=...',kind:'question'},{from:1,to:0,at:240,took:40,text:'ana',kind:'answer'},{from:0,to:1,at:320,took:40,text:'log out, with the cookie',kind:'login'},{from:1,to:0,at:400,took:40,text:'done; forget the cookie',kind:'plain'}].map(m=>Object.assign(m,{text:m.text.replace('login=8 to 9 ...','login='+L15D.login.slice(0,6)+'...')})),waits:[{who:1,from:42,to:78,text:'notes: ana',kind:'plain'},{who:1,from:202,to:238,text:'looks it up',kind:'plain'},{who:1,from:362,to:398,text:'strikes it out',kind:'plain'}],aria:'The browser sends name and password once and gets a random number. It sends the number with the next request; the service looks it up and answers ana. At the log-out the service strikes the number out'}));

  // ---- CSRF, without and with SameSite=Lax
  fig('l15-csrffig',W=>{let b='',y=0;[['SameSite=None: the browser adds the cookie',1],['SameSite=Lax: it does not',0]].forEach(([t,bad])=>{b+=T(1,y+13,t,{fs:13,w:700});y+=22;const w=(W-2*46)/3;
      b+=box(1,y,w-1,58,'prize.test','a form',X)+box(w+46,y,w,58,'browser','has the cookie',B)+box(2*w+92,y,w-1,58,'chat.test','',G);b+=arr(w+3,y+29,w+43,y+29,X)+T(w+23,y+20,'POST',{a:'middle',fs:12});b+=arr(2*w+49,y+29,2*w+89,y+29,bad?X:M)+T(2*w+69,y+20,'POST',{a:'middle',fs:12});y+=66;
      const q=say(W,y,bad?'amount=500, with Ana’s cookie: 500 credits bought':'amount=500, no cookie: 401',bad?-1:1);b+=q.b;y+=q.h+20});return svg(W,y-18,b,'A form of prize.test makes the browser send a POST to chat.test. If the cookie goes along, 500 credits are bought. With SameSite=Lax it stays behind and the service answers 401')});

  // ---- animation A: the token
  const TK=L15D.token,A=[{c:'ana',note:'open to every reader'},{c:'ana',sig:1,note:'the service keeps no copy'},{c:'ana',sig:1,re:1,note:'equal, and in time: this is Ana',ok:1},{c:'ben',sig:1,re:2,note:'not equal: refused',ok:-1},{c:'ana',sig:1,re:1,late:1,note:'equal, but 3 seconds are over: refused',ok:-1}];
  const SG=[TK[2].slice(0,6)+'...','Hu1C7l...'];
  function sceneA(W,s,i){let b='';const ch=s.c==='ben';b+=T(1,13,i>1?'the token comes back':'the token',{fs:13,w:700});
    b+=rect(1,21,W-2,30,mix(M,9),M)+T(11,41,'header',{fs:12.5,fill:M})+T(W-11,41,'HS256',{a:'end',fs:13,w:700});
    b+='<g'+(i===3||i===0?' class="rd-new"':'')+'>'+rect(1,55,W-2,66,mix(ch?X:V,13),ch?X:V,{sw:ch?2.4:1.4})+T(11,75,'content',{fs:12.5,fill:M})+T(W-11,75,'sub: '+s.c,{a:'end',fs:14,w:700})+T(W-11,93,'for: chat.test',{a:'end',fs:12.5})+T(W-11,111,'end: '+(s.late?'over':'3 s after it was made'),{a:'end',fs:12.5,fill:s.late?X:'var(--ink)',w:s.late?700:400})+'</g>';
    b+='<g'+(i===1?' class="rd-new"':'')+'>'+rect(1,125,W-2,30,s.sig?mix(G,13):'none',s.sig?G:L,{d:!s.sig})+(s.sig?T(11,145,'signature',{fs:12.5,fill:M})+T(W-11,145,SG[0],{a:'end',fs:13,w:700}):'')+'</g>';
    const y=176;b+=T(1,y+13,'at the service',{fs:13,w:700});const w=(W-12)/2;b+=rect(1,y+21,w-1,44,mix(O,24),O,{sw:2})+T(w/2,y+48,'its secret',{a:'middle',fs:13,w:700});
    const on=s.re,good=s.re===1;b+='<g'+(i>1?' class="rd-new"':'')+'>'+rect(w+12,y+21,w-1,44,on?mix(good?G:X,14):'none',on?(good?G:X):L,{d:!on})+(on?T(w+12+w/2,y+39,'calculated again',{a:'middle',fs:12,fill:M})+T(w+12+w/2,y+57,SG[good?0:1],{a:'middle',fs:13,w:700}):'')+'</g>';
    const q=say(W,y+76,s.note,s.ok);return svg(W,y+76+q.h+2,b+q.b,s.note)}

  // ---- animation B: the puzzle over time
  const S6=[{t:'0 s',list:1,note:'cookie: a number, and a line on the list'},{t:'0 s',list:1,tok:1,note:'token: signed, no line anywhere'},{t:'60 s',list:-1,tok:1,note:'logged out: the line is struck out'},{t:'60 s',list:-1,tok:1,ask:'c',note:'cookie: not on the list, refused',ok:-1},{t:'60 s',list:-1,tok:1,ask:'t',note:'token: signature fits, 540 s left: accepted',ok:1},{t:'600 s',list:-1,tok:-1,ask:'t',note:'token: its end is over, refused',ok:-1}];
  function sceneB(W,s,i){const g=30,w=(W-g)/2,rx=w+g,n=L15D.login.slice(0,6)+'...';let b=T(1,13,'Ana has',{fs:13,w:700})+T(rx,13,'the service has',{fs:13,w:700})+T(W-1,13,s.t,{a:'end',fs:13,w:700,fill:B});
    b+=box(1,22,w-1,46,'cookie',n,s.ask==='c'?B:M,s.ask==='c'?22:8);b+=s.tok?'<g'+(i===1?' class="rd-new"':'')+'>'+box(1,84,w-1,46,'token','ana, ends at '+(i===5?'600 s':'600 s'),s.ask==='t'?B:M,s.ask==='t'?22:8)+'</g>':rect(1,84,w-2,46,'none',L,{d:1});
    b+=rect(rx,22,w-1,46,C,M)+T(rx+9,39,'the list',{fs:12,fill:M})+T(rx+9,58,n+' ana',{fs:12.5,w:700,fill:s.list<0?M:'var(--ink)'});if(s.list<0)b+='<g'+(i===2?' class="rd-new"':'')+'>'+line(rx+6,54,rx+w-9,54,X,2.4)+'</g>';
    b+=rect(rx,84,w-1,46,mix(O,18),O,{sw:1.6})+T(rx+w/2,104,'its secret',{a:'middle',fs:13,w:700})+T(rx+w/2,121,'to check with',{a:'middle',fs:12,fill:M});
    if(s.ask==='c')b+=arr(w+3,45,rx-3,45,X,1);if(s.ask==='t')b+=arr(w+3,107,rx-3,107,s.ok>0?G:X,1);
    const q=say(W,144,s.note,s.ok);return svg(W,144+q.h+2,b+q.b,s.note)}
  const play=(k,Q,f,label,ms)=>{const el=$('l15-dr-'+k);if(!el)return;const a=RD.anim({card:'l15-fig-'+k,ctl:'l15-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i],i)},ms:ms||5500,label,list:'l15-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,sceneA,'Step of the token',6000);play('b',S6,sceneB,'Step of the puzzle',6000);

  // ---- the five checks
  fig('l15-gates',W=>{const R=[['method','the one I fixed?','InvalidAlgorithmError'],['signature','does it fit?','InvalidSignatureError'],['end','given, and not over?','MissingRequiredClaimError, ExpiredSignatureError'],['issuer','whom I trust?','InvalidIssuerError'],['audience','meant for me?','InvalidAudienceError']],w=Math.min(W*.4,170),ex=w+26,ew=W-ex-1;let b='',y=0;
    R.forEach(([n,q,e],i)=>{const E=NTW.wrap(e.replace(/, /g,' or '),ew-8,12),h=Math.max(46,E.length*15+14);if(i){b+=arr(w/2,y+1,w/2,y+17,G);y+=19}b+=rect(1,y,w,h,mix(B,13),B,{sw:1.8})+T(1+w/2,y+h/2-3,(i+1)+' '+n,{a:'middle',fs:13,w:700})+T(1+w/2,y+h/2+14,q,{a:'middle',fs:12,fill:M})+arr(w+3,y+h/2,ex-3,y+h/2,X)+rect(ex,y,ew,h,mix(X,10),X)+E.map((l,k)=>T(ex+ew/2,y+h/2+4-(E.length-1)*7.5+k*15,l,{a:'middle',fs:12,w:600})).join('');y+=h});
    b+=arr(w/2,y+1,w/2,y+17,G);y+=19;b+=rect(1,y,w,32,mix(G,16),G,{sw:2})+T(1+w/2,y+21,'"ana"',{a:'middle',fs:13,w:700});return svg(W,y+34,b,'Five checks one after the other: method, signature, end, issuer, audience. Each has its own error. Only when all say yes, the service believes the content')});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
