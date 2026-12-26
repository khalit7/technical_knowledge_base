// The figures of lesson 18, 2D: the course's shared drawings (NTW) and 40_js_l18_data.js (L18D, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.L18D)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',V='var(--c4)',G='var(--good)',X='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('l18-strip').innerHTML=NTW.strip({lesson:18});$('l18-place').textContent=NTW.place(18);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const wrapAt=(x,y,t,w,o)=>{o=o||{};const Q=NTW.wrap(t,w,o.fs||12.5);return {n:Q.length,b:Q.map((q,i)=>T(x,y+i*16,q,Object.assign({a:'middle',fs:12.5},o))).join('')}};
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10,c=ok===1?G:ok===-1?X:M;return {h,b:rect(.5,y,W-1,h,mix(c,14),ok?c:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,t,sub,c,p)=>rect(x,y,w,h,c?mix(c,p||16):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+5),t,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12,fill:M}):'');
  const mark=(x,y,ok)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="8.5" fill="'+(ok?G:X)+'"/>'+(ok?'<path d="M'+r1(x-4)+' '+r1(y)+'l3 3.4l5.4 -6.4" fill="none" stroke="var(--card)" stroke-width="2.2"/>':'<path d="M'+r1(x-3.4)+' '+r1(y-3.4)+'l6.8 6.8m0 -6.8l-6.8 6.8" fill="none" stroke="var(--card)" stroke-width="2.2"/>');

  fig('l18-map',W=>NTW.map({show:['laptop','router','middle','login','calendar','tools'],path:['laptop','router','middle','tools'],lit:['login','calendar','tools'],say:{laptop:'Ana’s assistant',login:'login.test: Ana’s account',calendar:'calendar.test: her calendar',tools:'tools.test, of a stranger'},width:W,aria:'Ana’s laptop with the assistant, home router and middle router; behind the middle router the login server login.test, the calendar calendar.test and the tool server tools.test'}));

  // ---- 1: envelope: headers outside, body inside
  fig('l18-headfig',W=>{let b=rect(1,1,W-2,196,mix(B,9),B,{sw:1.8})+T(12,22,'the headers: a proxy may read them',{fs:13,w:700});
    [['version','2026-07-28'],['method','tools/call'],['name','look_at_sky']].forEach(([k,v],i)=>{b+=T(12,45+i*20,k,{fs:12.5,fill:M})+T(78,45+i*20,v,{fs:13,w:700})});
    b+=rect(12,99,W-24,86,C,L)+T(22,119,'the body: only the tool server reads it',{fs:12.5,fill:M})+T(22,142,'tools/call, look_at_sky',{fs:12.5})+T(22,162,'city: Cairo',{fs:12.5});
    const w=(W-20)/2,y=236;b+=arr(W/2,200,W/2,y-4,M)+rect(1,y,W-2,40,mix(O,14),O,{sw:1.8})+T(W/2,y+25,'proxy: which tool? Then where to?',{a:'middle',fs:13,w:700});
    b+=arr(w/2,y+43,w/2,y+66,O)+arr(w*1.5+20,y+43,w*1.5+20,y+66,M)+box(1,y+69,w,48,'look_at_sky','to the fast copies',O)+box(w+19,y+69,w,48,'take_photo','to the slow ones','');
    return svg(W,y+120,b,'An envelope. Outside, in the headers: version 2026-07-28, method tools/call, name look_at_sky. Inside, in the body: the same and the city Cairo. A proxy reads only the outside and sends look_at_sky to one group of copies, take_photo to another')});

  // ---- 2: five copies
  fig('l18-copyfig',W=>{const g=6,w=(W-4*g-2)/5;const part=(y,t,R,bad)=>{let b=T(1,y+13,t,{fs:13,w:700});R.forEach(([q,k],i)=>{const x=1+i*(w+g),m=x+w/2,Q=NTW.wrap(q,w-2,12);b+=Q.map((s,j)=>T(m,y+(Q.length>1?34:41)+j*15,s,{a:'middle',fs:12})).join('')+arr(m,y+54,m,y+74,k?G:X)+rect(x,y+77,w,58,mix(k?G:X,12),k?G:X,{sw:1.6})+T(m,y+95,'copy '+(i+1),{a:'middle',fs:12,w:W>380?600:400})+mark(m,y+117,k)});return b};
    let b=part(0,'older: "I am number '+L18D.session+'"',[['begin',1],['ready?',0],['news?',0],['call',0],['end',0]].map((x,i)=>i===1?['news?',0]:i===2?['ready',0]:x));b+=say(W,142,'Only copy 1 gave out the number. The others: 404',-1).b;
    b+=part(190,'present: everything in each request',[['call',1],['tools?',1],['call',1],['tools?',1],['call',1]]);b+=say(W,332,'Any copy can answer',1).b;return svg(W,362,b,'Older generation: five requests of one call go to five copies; only copy 1, which gave out the session number, accepts, the others answer 404. Present generation: every request is answered, whichever copy it reaches')});

  // ---- animation A: from no to the first answer
  const cA=['the assistant','tools.test','login.test'],kA=[B,O,G];
  const MA=[[[0,1,'tools?'],[1,0,'401, look here: address 1']],[[0,1,'address 1, please'],[1,0,'login.test; tools.use']],[[0,2,'your description?'],[2,0,'addresses 2 and 3']],[[0,2,'the login of lesson 16'],[2,0,'access token']],[[0,1,'tools? + access token'],[1,0,'200: three tools']]];
  const KN=['only the address of tools.test','+ where tools.test describes itself','+ whom it trusts, which right it wants','+ where to log in, where to hand in the code','+ an access token for tools.test'];
  function sceneA(W,i){const cx=cA.map((_,k)=>W*(k+.5)/3),cw=W/3-8;let b='',y;cA.forEach((n,k)=>{b+=rect(cx[k]-cw/2,1,cw,32,mix(kA[k],16),kA[k],{sw:1.6})+T(cx[k],22,n,{a:'middle',fs:W>380?13:12,w:700})});
    const rh=33,n=10,H=42+n*rh+4;y=42;cx.forEach(x=>{b+=line(x,33,x,H,L,1.4)});
    MA.forEach((ms,k)=>ms.forEach(([f,t,m],j)=>{const on=k===i,done=k<i,c=on?(j?kA[f]:B):M,x1=cx[f],x2=cx[t],d=x2>x1?1:-1;if(!j)b+=(on?'<circle cx="10" cy="'+(y+23)+'" r="9" fill="var(--c1)"/>':'')+T(10,y+27,String(k+1),{a:'middle',fs:12,w:700,fill:on?'var(--card)':M});
      b+='<g opacity="'+(on?1:done?.6:.13)+'"'+(on?' class="rd-new"':'')+'>'+NTW.arrow(x1+d*3,y+23,x2-d*3,y+23,{c,w:on?2.6:1.6});const fs=on?12.5:12,tw=m.length*fs*.56,mx=Math.max(tw/2+22,Math.min(W-tw/2-3,(x1+x2)/2));b+='<g class="hl">'+T(mx,y+16,m,{a:'middle',fs,w:on?700:400})+'</g></g>';y+=rh}));
    y=H+8;const kn=Math.min(5,i+2);b+=rect(1,y,W-2,28+kn*18,mix(B,9),B)+T(12,y+19,'after this step the assistant knows',{fs:12,fill:M});KN.slice(0,kn).forEach((t,k)=>{b+='<g'+(k===i+1?' class="rd-new"':'')+'>'+T(12,y+37+k*18,t,{fs:12.5,w:k===i+1?700:400})+'</g>'});
    return svg(W,H+8+30+5*18,b,'Step '+(i+1)+': '+MA[i].map(m=>cA[m[0]]+' to '+cA[m[1]]+': '+m[2]).join('; '))}

  // ---- animation B: a tool that asks back
  const SB=[{note:'the assistant calls the tool'},{q:1,note:'no photo yet: a question and a sealed note'},{q:1,r:1,p:1,note:'the whole request again, with both: photo 1'},{q:1,bad:1,p:1,note:'one character changed: the seal is broken',ok:-1},{q:1,r:1,p:2,note:'the seal is in order: photo 2, paid again',ok:-1}];
  function sceneB(W,i){const s=SB[i],w=Math.min(150,W*.36),rx=W-w-1,H=214,mx=(w+rx)/2;let b=box(1,1,w,36,'the assistant','',B)+box(rx,1,w,36,'the tool server','',O);b+=line(w/2,38,w/2,H,L,1.4)+line(rx+w/2,38,rx+w/2,H,L,1.4);
    const x1=w/2+4,x2=rx+w/2-4,c0=W/2,ln=(y,t,dir,c,on,x)=>'<g opacity="'+(on?1:.5)+'"'+(on?' class="rd-new"':'')+'><g class="hl">'+T(c0,y-7,t,{a:'middle',fs:12.5,w:on?700:400})+'</g>'+(dir>0?NTW.arrow(x1,y,x2,y,{c,w:on?2.6:1.6}):NTW.arrow(x2,y,x1,y,{c,w:on?2.6:1.6}))+(x||'')+'</g>';
    b+=ln(66,'take_photo, Cairo',1,i===0?B:M,i===0);if(s.q)b+=ln(104,'"2 credits. Take it?" + state',-1,i===1?O:M,i===1);
    if(i>1){b+=ln(150,'take_photo, Cairo + "yes" + state',1,s.bad?X:B,1);b+=ln(192,i===2?'photo 1 taken':i===3?'invalid state':'photo 2 taken',-1,s.ok===-1?X:G,1)}
    const y=H+6,st=(x,t,v,c,o)=>rect(x,y,(W-10)/2-1,46,c?mix(c,12):'none',c||L,{d:!c,c:o?'rd-new':''})+(c?T(x+10,y+18,t,{fs:12,fill:M})+T(x+10,y+36,v,{fs:12.5,w:700}):'');
    b+=st(1,'state, sealed',s.bad?L18D.state.slice(0,6)+'A...':L18D.state+'...',s.q?(s.bad?X:V):'',i===1||i===3)+st(W/2+5,'credits paid',String(2*(s.p||0)),s.p?O:'',i===2||i===4);
    const q=say(W,y+56,s.note,s.ok);return svg(W,y+56+q.h+18,b+q.b,s.note)}
  const play=(k,n,f,label,ms)=>{const el=$('l18-dr-'+k);if(!el)return;const a=RD.anim({card:'l18-fig-'+k,ctl:'l18-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||5500,label,list:'l18-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',5,sceneA,'Step of the search for the login',6000);play('b',5,sceneB,'Step of asking back',6000);

  // ---- 4: one field, all the way
  fig('l18-resfig',W=>{let b='',y=2;const A='https://tools.test/mcp',R=[['the tool server describes itself','resource',O],['the wish in the browser’s address','resource',B],['the signed access token','aud',G]];
    R.forEach(([t,k,c],i)=>{b+=rect(1,y,W-2,58,mix(c,11),c,{sw:1.8})+T(12,y+21,t,{fs:12.5,fill:M})+T(12,y+43,k+': ',{fs:13})+T(12+(k.length+2)*7.2,y+43,A,{fs:13,w:700});y+=58;if(i<2){b+=arr(W/2-70,y+3,W/2-70,y+27,M)+T(W/2-58,y+20,i?'login.test writes it down':'the assistant copies it',{fs:12.5});y+=30}});
    b+=arr(W/2-70,y+3,W/2-70,y+27,M)+T(W/2-58,y+20,'and at the door',{fs:12.5});y+=30;b+=rect(1,y,W-2,40,mix(O,16),O,{sw:2})+T(W/2,y+25,'tools.test: is this me? Yes',{a:'middle',fs:13,w:700});return svg(W,y+43,b,'The address https://tools.test/mcp stands as resource in the tool server’s description, as resource in the wish, and as aud in the signed access token. The tool server compares it with its own address')});

  // ---- 5: the game, the tool server, the calendar
  fig('l18-depfig',W=>{const w=Math.min(104,W*.27),m=W/2,rx=W-w-1;const row=(y,t,ok)=>{let b=T(1,y+13,t,{fs:13,w:700})+box(1,y+58,w,50,'Party','an app',X)+box(m-w/2,y+58,w,50,'tools.test','',O)+box(rx,y+58,w,50,'calendar','',V);
      b+=arr(w+3,y+75,m-w/2-3,y+75,X)+wrapAt((1+m)/2,y+34,'its token: sub ana, aud party.test',w+34,{fs:12}).b;
      if(ok){b+=T(m,y+126,'refused, 401',{a:'middle',fs:12.5,w:700,fill:G})+line(m+w/2+4,y+83,rx-4,y+83,L,1.6,1)}
      else b+=arr(m+w/2+3,y+75,rx-3,y+75,O)+wrapAt((m+W)/2,y+34,'its own token for Ana: aud calendar.test',w+38,{fs:12}).b+arr(rx-3,y+97,m+w/2+3,y+97,V)+arr(m-w/2-3,y+97,w+3,y+97,X)+T(W/2,y+128,'Ana’s next event: "'+L18D.event+'"',{a:'middle',fs:12.5,w:700,fill:X});return b};
    return svg(W,284,row(0,'without the audience check',0)+line(1,142,W-1,142,L)+row(150,'with it',1),'Without the audience check: the app Party shows tools.test a token with sub ana and aud party.test; tools.test asks the calendar with its own token for Ana and hands her next event to Party. With the check: tools.test refuses with 401 and never asks the calendar')});

  // ---- 6: three ways
  fig('l18-regfig',W=>{const w=Math.min(112,W*.31),rx=W-w-1;let b='',y=0;const row=(n,t,a,f)=>{b+=T(1,y+14,n+'. '+t,{fs:13,w:700});b+=box(1,y+24,w,44,a[0],a[1],B)+box(rx,y+24,w,44,'login server','',G);f(y+46);y+=94};
    const mx=(w+rx)/2;row(1,'registered in advance',['a person','beforehand'],v=>{b+=arr(w+4,v,rx-4,v,B)+T(mx,v-9,'enters it',{a:'middle',fs:12.5})});
    row(2,'a document at an address',['assistant.test','client.json'],v=>{b+=arr(rx-4,v,w+4,v,G)+T(mx,v-9,'reads it',{a:'middle',fs:12.5})});
    row(3,'on the spot',['the assistant','at login'],v=>{b+=arr(w+4,v-8,rx-4,v-8,B)+arr(rx-4,v+10,w+4,v+10,G)+T(mx,v-16,'sends it',{a:'middle',fs:12.5})+T(mx,v+27,'a new client_id',{a:'middle',fs:12.5})});
    return svg(W,y-10,b,'One: a person enters the client at the login server beforehand. Two: the login server reads a document at the address assistant.test/client.json. Three: the assistant sends its description and gets a new client_id')});

  // ---- 8: two ways into the laptop
  fig('l18-locfig',W=>{const w=(W-34)/2-6;let b=rect(1,70,W-2,128,mix(M,8),M,{sw:1.6})+T(12,190,'your laptop',{fs:12.5,fill:M,w:600});
    b+=box(10,1,w,40,'a web page','',X)+box(W-10-w,1,w,40,'a remote server','',X);b+=arr(10+w/2,44,10+w/2,80,M)+arr(W-10-w/2,44,W-10-w/2,80,X);b+='<g class="hl">'+T(10+w/2+9,60,'opened',{fs:12})+T(W-10-w/2-9,60,'"address"',{a:'end',fs:12})+'</g>';
    b+=box(10,83,w,34,'the browser','',B)+box(W-10-w,83,w,34,'mcp-remote','',O);b+=arr(10+w/2,120,10+w/2,140,X)+arr(W-10-w/2,120,W-10-w/2,140,X);b+=box(10,143,w,34,'port 6277','',O)+box(W-10-w,143,w,34,'a command','runs'.slice(4),X);
    b+=mark(12,214,1)+wrapAt(26,218,'demand a secret; check Origin',w-14,{a:'start',fs:12.5}).b+mark(W-8-w,214,1)+wrapAt(W+6-w,218,'open only https, without a command line',w-14,{a:'start',fs:12.5}).b;
    return svg(W,254,b,'Left: a web page in the browser sends a request to a service on port 6277 of the same laptop; the service must demand a secret and check Origin. Right: a remote server sends a command in place of an address to mcp-remote on the laptop; it must open only https addresses, and not through a command line')});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
