// The figures of lesson 16, 2D: the course's shared drawings (NTW) and 40_js_l16_data.js (L16D, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.L16D)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',V='var(--c4)',G='var(--good)',X='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('l16-strip').innerHTML=NTW.strip({lesson:16});$('l16-place').textContent=NTW.place(16);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const wrapAt=(x,y,t,w,o)=>{o=o||{};const Q=NTW.wrap(t,w,o.fs||12.5);return {n:Q.length,b:Q.map((q,i)=>T(x,y+i*16,q,Object.assign({a:'middle',fs:12.5},o))).join('')}};
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10,c=ok===1?G:ok===-1?X:M;return {h,b:rect(.5,y,W-1,h,mix(c,14),ok?c:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,t,sub,c,p)=>rect(x,y,w,h,c?mix(c,p||16):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+5),t,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12,fill:M}):'');
  const mark=(x,y,ok)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="8.5" fill="'+(ok?G:X)+'"/>'+(ok?'<path d="M'+r1(x-4)+' '+r1(y)+'l3 3.4l5.4 -6.4" fill="none" stroke="var(--card)" stroke-width="2.2"/>':'<path d="M'+r1(x-3.4)+' '+r1(y-3.4)+'l6.8 6.8m0 -6.8l-6.8 6.8" fill="none" stroke="var(--card)" stroke-width="2.2"/>');

  fig('l16-map',W=>NTW.map({show:['laptop','router','middle','front','app','login','calendar'],path:['laptop','router','middle','front','app'],lit:['app','login','calendar'],say:{laptop:'Ana, with her browser',front:'chat.test, the door',app:'the chat service: the app that wants to read',login:'login.test: Ana’s account',calendar:'calendar.test: Ana’s calendar'},width:W,aria:'Ana’s laptop, home router and middle router; behind the middle router the chat service with its front proxy, the login server login.test and the calendar calendar.test'}));

  // ---- 1: password or access token
  fig('l16-keysfig',W=>{const R=[['read the events',1,1],['delete an event',1,0],['change the password',1,0],['works until',0,0]],cw=Math.min(118,(W-110)/2),lx=W-2*cw;let b=T(lx+cw/2,14,'password',{a:'middle',fs:13,w:700})+T(lx+cw*1.5,14,'access token',{a:'middle',fs:13,w:700}),y=24;
    R.forEach(([t,p,k],i)=>{const Q=NTW.wrap(t,lx-14,13);b+=rect(1,y,W-2,40,i%2?C:mix(M,7),L)+Q.map((q,j)=>T(10,y+24-(Q.length-1)*8+j*16,q,{fs:13})).join('');
      if(i<3)b+=mark(lx+cw/2,y+20,p)+mark(lx+cw*1.5,y+20,k);else b+=T(lx+cw/2,y+24,'she changes it',{a:'middle',fs:12,w:600})+T(lx+cw*1.5,y+24,'300 s are over',{a:'middle',fs:12,w:600});y+=44});
    return svg(W,y,b,'With the password the app can read the events, delete one and change the password, until Ana changes it. With the access token it can only read, for 300 seconds')});

  // ---- 2: who trusts whom
  fig('l16-fourfig',W=>{const w=Math.min(150,W*.4),h=50,rx=W-w-1,y2=150,y3=0;let b='';
    b+=box(1,4,w,h,'Ana','with her browser',B)+box(rx,4,w,h,'login.test','login server',G)+box(1,y2,w,h,'chat.test','the app',O)+box(rx,y2,w,h,'calendar.test','her data',V);
    const mx=(w+rx)/2,g=rx-w;b+=arr(w+4,29,rx-4,29,G)+T(mx,21,g>90?'her password':'password',{a:'middle',fs:12});
    b+=arr(rx+w/2,y2-3,rx+w/2,58,G);const q=NTW.wrap('believes its signature',w-8,12);b+=q.map((t,i)=>T(rx+w/2-9,94+i*15,t,{a:'end',fs:12})).join('');
    b+=arr(w*.75,y2-3,rx+6,58,M)+'';b+=T(1,84,'is registered:',{fs:12})+T(1,99,'name, address,',{fs:12})+T(1,114,'secret',{fs:12});
    b+=line(w+4,y2+25,rx-4,y2+25,M,1.4,1)+T(mx,y2+17,g>100?'strangers':'',{a:'middle',fs:12,fill:M})+(g>100?'':T(mx,y2+44,'strangers',{a:'middle',fs:12,fill:M}));
    return svg(W,y2+h+4,b,'Ana gives her password to login.test only. The app chat.test is registered at login.test. The calendar believes the signature of login.test. App and calendar do not know each other')});

  // ---- 3: two ways
  fig('l16-waysfig',W=>{const w=Math.min(104,W*.28),rx=W-w-1,mx=W/2;let b=T(1,13,'through the browser',{fs:13,w:700});
    b+=box(1,24,w,46,'app','',O)+box(rx,24,w,46,'login server','',G)+box(mx-w/2,24,w,46,'browser','Ana',B)+arr(w+4,47,mx-w/2-4,47,B)+arr(mx+w/2+4,47,rx-4,47,B);
    [['she can be asked',1],['the address stands in logs and in the history',0],['she, or somebody else, may change it',0]].forEach(([t,k],i)=>{b+=mark(11,93+i*24,k)+T(27,97+i*24,t,{fs:12.5})});
    const y=182;b+=T(1,y,'directly',{fs:13,w:700})+box(1,y+11,w,46,'app','',O)+box(rx,y+11,w,46,'login server','',G)+arr(w+4,y+34,rx-4,y+34,G)+T(mx,y+26,'POST, https',{a:'middle',fs:12.5});
    [['nobody else reads it',1],['both sides are proved',1],['Ana is not there',0]].forEach(([t,k],i)=>{b+=mark(11,y+80+i*24,k)+T(27,y+84+i*24,t,{fs:12.5})});
    return svg(W,y+142,b,'Through the browser: Ana can be asked, but the address stands in logs and in the history and may be changed. Directly: nobody else reads it and both sides are proved, but Ana is not there')});

  // ---- animation A: the six steps. Four columns, one line per message
  const who=['Ana’s browser','chat.test','login.test','calendar.test'],col=[B,O,G,V];
  const MS=[[[1,0,'go to login.test'],[0,2,'I am chat-app, I want to read']],[[2,0,'Allow?'],[0,2,'password, Allow']],[[2,0,'go to chat.test'],[0,1,'here is a code']],[[1,2,'code + client secret']],[[2,1,'access token']],[[1,3,'events? + access token'],[3,1,'10:00 look at the sky']]];
  const HOLD=[['the wish','nothing yet'],['her password','nothing yet'],['the code','the code'],['nothing new','nothing new'],['nothing new','the access token'],['her next event','her next event']];
  function sceneA(W,s,i){const cx=who.map((_,k)=>W*(k+.5)/4),cw=W/4-6;let b='',y=0;
    who.forEach((n,k)=>{const Q=NTW.wrap(n.replace('.test',' .test'),cw-2,12).map(q=>q.replace(' .test','.test'));const one=W>440||n.indexOf(' ')>0?NTW.wrap(n,cw,W>440?13:12):[n.split('.')[0]];b+=rect(cx[k]-cw/2,1,cw,37,mix(col[k],16),col[k],{sw:1.6})+one.slice(0,2).map((q,j)=>T(cx[k],(one.length>1?16:24)+j*15,q,{a:'middle',fs:W>440?13:12,w:700})).join('')});
    const rowH=34,n=MS.flat().length;y=48;const y0=y,H=y+n*rowH+4;cx.forEach(x=>{b+=line(x,40,x,H,L,1.4)});
    MS.forEach((ms,k)=>ms.forEach(([f,t,m],j)=>{if(!j)b+=(k===i?'<circle cx="10" cy="'+(y+24)+'" r="9" fill="var(--c1)"/>':'')+T(10,y+28,String(k+1),{a:'middle',fs:12,w:700,fill:k===i?'var(--card)':M});const on=k===i,done=k<i,c=on?(k===3||k===4||k===5?G:B):M,x1=cx[f],x2=cx[t],d=x2>x1?1:-1;b+='<g opacity="'+(on?1:done?.55:.13)+'"'+(on?' class="rd-new"':'')+'>'+NTW.arrow(x1+d*3,y+24,x2-d*3,y+24,{c,w:on?2.6:1.6});
      const fs=on?12.5:12,tw=NTW.wrap(m,900,fs)[0].length*fs*.55,mx=Math.max(tw/2+3,Math.min(W-tw/2-3,(x1+x2)/2));b+='<g class="hl">'+T(mx,y+17,m,{a:'middle',fs,w:on?700:400})+'</g></g>';y+=rowH}));
    y=H+10;const w2=(W-10)/2;[['the browser gets to see',HOLD[i][0],B],['the app receives',HOLD[i][1],O]].forEach(([t,v,c],k)=>{const x=k*(w2+10);b+=rect(x+1,y,w2-2,46,mix(c,9),c)+T(x+10,y+18,t,{fs:12,fill:M})+T(x+10,y+36,v,{fs:12.5,w:700})});
    return svg(W,y+48,b,'Step '+(i+1)+': '+MS[i].map(m=>who[m[0]]+' to '+who[m[1]]+': '+m[2]).join('; '))}

  // ---- animation B: PKCE
  const ve=L16D.ve+'...',ch=L16D.ch+'...',SB=[{a:1,note:'the agent makes a secret and its fingerprint'},{a:1,l:1,note:'only the fingerprint goes through the browser'},{a:1,l:1,c:1,note:'the code comes back; Ben reads it too'},{a:1,l:1,c:1,g:-1,note:'Ben guesses: the fingerprints differ, refused',ok:-1},{a:1,l:1,c:1,g:1,note:'the real secret: they fit, here is the access token',ok:1}];
  function sceneB(W,s,i){const w=Math.min((W-56)/2,210),rx=W-w-1;let b=T(1,13,'the agent',{fs:13,w:700})+T(rx,13,'login.test',{fs:13,w:700});
    const cell=(x,y,k,v,c,on,nw)=>'<g'+(nw?' class="rd-new"':'')+'>'+rect(x,y,w,40,on?mix(c,14):'none',on?c:L,{d:!on,sw:on?1.6:1})+(on?T(x+9,y+16,k,{fs:12,fill:M})+T(x+9,y+33,v,{fs:13,w:700}):'')+'</g>';
    b+=cell(1,22,'verifier, secret',ve,O,1,i===0)+cell(1,68,'its fingerprint',ch,B,1,i===0);b+=cell(rx,68,'kept with the code',ch,B,s.l,i===1);if(s.l)b+=arr(w+4,88,rx-4,88,i===1?B:M,i===1);
    b+=cell(1,114,'the code',L16D.code,V,s.c,i===2);if(s.c)b+=arr(rx-4,134,w+4,134,i===2?V:M,i===2)+cell(rx,114,'given out',L16D.code,V,1,i===2);else b+=cell(rx,114,'','',V,0);
    const y=174;b+=T(1,y+13,'Ben',{fs:13,w:700,fill:X})+cell(1,y+21,'has read','code, '+ch,X,s.c,i===2);
    const from=s.g===-1?y+41:42;b+=rect(rx,y+21,w,40,s.g?mix(s.g>0?G:X,14):'none',s.g?(s.g>0?G:X):L,{d:!s.g,sw:s.g?2:1});
    if(s.g){b+=T(rx+9,y+37,s.g>0?'from '+L16D.ve+'...':'from his guess',{fs:12,fill:M})+T(rx+9,y+54,s.g>0?ch:'another one',{fs:13,w:700})+mark(rx+w-14,y+41,s.g>0);if(s.g<0)b+=arr(w+4,y+41,rx-4,y+41,X,1);else b+=arr(w+4,44,rx-4,y+30,G,1)}
    const q=say(W,y+72,s.note,s.ok);return svg(W,y+72+q.h+2,b+q.b,s.note)}
  const play=(k,n,f,label,ms)=>{const el=$('l16-dr-'+k);if(!el)return;const a=RD.anim({card:'l16-fig-'+k,ctl:'l16-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||5500,label,list:'l16-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',6,(W,i)=>sceneA(W,0,i),'Step of the code flow',6000);play('b',5,(W,i)=>sceneB(W,SB[i],i),'Step of PKCE',6000);

  // ---- 5: state; 6: iss
  fig('l16-statefig',W=>{const w=Math.min(118,W*.31),mx=W/2,rx=W-w-1;let b=T(1,13,'state: somebody else’s answer',{fs:13,w:700});
    b+=box(1,24,w,46,'Ben','has a code',X)+box(mx-w/2,24,w,46,'Ana’s browser','never asked',B)+box(rx,24,w,46,'chat.test','',O)+arr(w+3,47,mx-w/2-3,47,X)+arr(mx+w/2+3,47,rx-3,47,X)+T((w+mx-w/2)/2,85,'a link',{a:'middle',fs:12,fill:X});
    const q=say(W,96,'state in the address: Ben’s. In her browser’s cookie: none. Refused',-1);return svg(W,96+q.h+4,b+q.b,'Ben sends Ana a link with his own code. Her browser carries it to chat.test. The state in the address is not in her cookie, so chat.test refuses')});
  fig('l16-issfig',W=>{const w=Math.min(118,W*.31),mx=W/2,rx=W-w-1;let b=T(1,13,'iss: the wrong login server',{fs:13,w:700});
    b+=box(1,24,w,46,'login.test','gives the code',G)+box(mx-w/2,24,w,46,'the agent','',B)+box(rx,24,w,46,'prize.test','Ben’s',X)+arr(w+3,47,mx-w/2-3,47,G)+arr(mx+w/2+3,47,rx-3,47,X)+T((w+mx-w/2)/2,85,'code',{a:'middle',fs:12});
    b+=wrapAt((mx+w/2+rx)/2,86,'code and verifier',w*1.4,{fill:X}).b;const q=say(W,96,'iss = login.test, but the agent waits for prize.test. It stops',-1);return svg(W,96+q.h+4,b+q.b,'login.test gives the agent a code. The agent would carry the code and the verifier to prize.test. The iss in the answer says login.test, so it stops')});

  // ---- 7: three doors
  fig('l16-scopefig',W=>{const w=(W-20)/3;let b=rect(1,1,W-2,60,mix(O,12),O,{sw:1.6})+T(12,21,'access token',{fs:13,w:700})+T(12,39,'aud: https://calendar.test',{fs:12.5})+T(12,54,'scope: calendar.read',{fs:12.5});
    [['chat.test','who am I?',0,0,'401'],['calendar','write',1,0,'403'],['calendar','read',1,1,'200']].forEach(([n,t,a,s,st],i)=>{const x=i*(w+10),m=x+w/2;b+=arr(m,64,m,88,M)+box(x+1,91,w-2,46,n,t,i?V:B)+rect(x+1,143,w-2,38,C,L)+T(x+9,167,'for me?',{fs:12.5})+mark(x+w-14,162,a);
      b+=rect(x+1,187,w-2,38,a?C:'none',L,{d:!a})+(a?T(x+9,211,w>108?'allows this?':'allows it?',{fs:12.5})+mark(x+w-14,206,s):T(m,211,'not asked',{a:'middle',fs:12,fill:M}));b+=rect(x+1,233,w-2,34,mix(s?G:X,15),s?G:X,{sw:2})+T(m,255,st,{a:'middle',fs:14,w:700})});
    return svg(W,270,b,'One token at three doors. At chat.test: not for me, 401. At the calendar, writing: for me, but not allowed, 403. At the calendar, reading: both yes, 200')});

  // ---- 8: ten minutes
  fig('l16-lifefig',W=>{const D=L16D,l=10,r=W-10,E=640,x=t=>l+(r-l)*t/E,row=(y,t)=>T(l,y,t,{fs:12.5,w:700});let b=row(13,'the permission, on the login server’s list')+rect(x(0),20,x(D.removed)-x(0),26,mix(G,30),G,{rx:4})+rect(x(D.removed),20,x(E)-x(D.removed),26,'none',L,{rx:4,d:1})+T(x(D.removed)+6,37,'removed',{fs:12,fill:X,w:600});
    b+=row(74,'access token 1')+rect(x(0),81,x(300)-x(0),26,mix(B,25),B,{rx:4})+T(x(150),98,'300 s',{a:'middle',fs:12.5,w:600});
    b+=row(135,'access token 2')+rect(x(D.start2),142,x(D.removed)-x(D.start2),26,mix(B,25),B,{rx:4})+rect(x(D.removed),142,x(D.end2)-x(D.removed),26,mix(X,22),X,{rx:4})+T(x((D.removed+D.end2)/2),159,W>420?'still accepted, though removed':'still accepted',{a:'middle',fs:12,w:600});
    b+=line(x(D.removed),16,x(D.removed),176,X,1.6,1)+line(l,184,r,184,M,1.2);[0,300,600].forEach(t=>{b+=line(x(t),184,x(t),190,M,1.2)+T(x(t),204,t+' s',{a:t?'middle':'start',fs:12,fill:M})});
    return svg(W,210,b,'Ten minutes: the permission is removed at '+Math.round(D.removed)+' seconds. Access token 1 lives from 0 to 300 seconds, access token 2 from about '+Math.round(D.start2)+' to '+Math.round(D.end2)+' seconds, also after the removal')});

  // ---- 9: ID token and access token
  fig('l16-idfig',W=>{const w=(W-14)/2,note=(x,t,R,c)=>rect(x,58,w,112,mix(c,11),c,{sw:1.8})+T(x+10,78,t,{fs:13.5,w:700})+R.map((q,i)=>T(x+10,99+i*19,q,{fs:12.5})).join('');
    let b=box(W/2-70,1,140,34,'login.test','',G)+arr(W/2-30,37,w/2,55,G)+arr(W/2+30,37,w*1.5+14,55,G);b+=note(1,'ID token',['who: ana','for: chat-app','goes no further'],B)+note(w+13,'access token',['may: calendar.read',W>400?'for: calendar.test':'for: calendar','goes with each','request'].slice(0,W>400?4:4),O);
    b+=arr(w/2,173,w/2,195,B)+arr(w*1.5+14,173,w*1.5+14,195,O)+box(1,198,w,46,'the app','reads it',B)+box(w+13,198,w,46,'the calendar','reads it',V);return svg(W,247,b,'login.test signs two notes. The ID token says who: ana, is for chat-app, and the app reads it. The access token says may: calendar.read, is for the calendar, and the calendar reads it')});

  // ---- 10: the device
  fig('l16-devfig',W=>{const w=Math.min(122,W*.33),rx=W-w-1;let b=box(1,1,w,56,'display',L16D.user,O)+box(rx,58,w,66,'login.test','',G)+box(1,128,w,56,'phone','Ana',B);
    b+=arr(w+4,22,rx-4,76,O)+T(W-2,14,'long code, every 5 s',{a:'end',fs:12.5});b+=arr(w+4,156,rx-4,106,B)+T(W-2,172,'short code, Allow',{a:'end',fs:12.5});b+=arr(w/2,60,w/2,125,M)+T(w/2+9,90,'Ana reads and',{fs:12,fill:M})+T(w/2+9,105,'types it',{fs:12,fill:M});
    return svg(W,188,b,'The display shows a short code. Ana types it on her phone at login.test and allows it. The display asks login.test every 5 seconds with its long code and then gets the tokens')});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
