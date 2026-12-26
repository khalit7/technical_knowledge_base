// The figures of lesson 7, 2D: the course's shared drawings (NTW) and 40_js_l7_data.js (L7D, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.L7D)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',V='var(--c4)',G='var(--good)',X='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('l7-strip').innerHTML=NTW.strip({lesson:7});$('l7-place').textContent=NTW.place(7);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10,c=ok===1?G:ok===-1?X:M;return {h,b:rect(.5,y,W-1,h,mix(c,14),ok?c:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,t,sub,c,p)=>rect(x,y,w,h,c?mix(c,p||16):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+5),t,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12,fill:M}):'');
  const mark=(x,y,ok)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="8.5" fill="'+(ok?G:X)+'"/>'+(ok?'<path d="M'+r1(x-4)+' '+r1(y)+'l3 3.4l5.4 -6.4" fill="none" stroke="var(--card)" stroke-width="2.2"/>':'<path d="M'+r1(x-3.4)+' '+r1(y-3.4)+'l6.8 6.8m0 -6.8l-6.8 6.8" fill="none" stroke="var(--card)" stroke-width="2.2"/>');

  fig('l7-map',W=>NTW.map({show:['laptop','router','middle','front'],path:['laptop','router','middle','front'],lit:['middle'],say:{middle:'here the impostor answers',front:'chat.test, the real one'},width:W,aria:'Ana’s laptop, the home router, the middle router where the impostor answers, and the front proxy of the real chat.test'}));

  // ---- animation A: sign and check
  const A=[{note:'the 9 stays at the service; 5 and 69 are for everybody'},{n:1,note:'"blue" is the number 10'},{n:1,s:1,note:'only the holder of the 9 can make the 43'},{n:1,s:1,sent:1,c:1,note:'10 and 10: signed by the service',ok:1},{n:1,s:1,sent:2,c:2,note:'10 and 20: refused',ok:-1}];
  function sceneA(W,s,i){const g=W<420?34:54,bw=(W-g)/2,rx=bw+g;let b='';
    b+=T(1,13,'the service',{fs:13,w:700})+T(W-1,13,'Ana',{a:'end',fs:13,w:700});
    b+=rect(1,22,bw-2,30,mix(O,20),O,{sw:1.8})+T(bw/2,42,'secret half: 9',{a:'middle',fs:13,w:700})+rect(rx+1,22,bw-2,30,mix(B,16),B,{sw:1.8})+T(rx+bw/2,42,'public half: 5, 69',{a:'middle',fs:13,w:700});
    const cell=(x,y,on,a,z,c,nw)=>'<g'+(nw?' class="rd-new"':'')+'>'+rect(x+1,y,bw-2,42,on?mix(c,10):'none',on?c:L,{d:!on})+(on?T(x+bw/2,y+17,a,{a:'middle',fs:12.5,fill:M})+T(x+bw/2,y+35,z,{a:'middle',fs:14,w:700}):'')+'</g>';
    b+=cell(0,66,s.n,'"blue" as a number','10',M,i===1)+cell(0,122,s.s,'10, nine times','43',O,i===2);if(s.s)b+=arr(bw/2,109,bw/2,120,O);
    const bad=s.sent===2,w=bad?'"pink"':'"blue"';
    b+=cell(rx,66,s.c,w+' as a number',bad?'20':'10',bad?X:M,i>2)+cell(rx,122,s.c,'43, five times','10',B,i===3);
    b+=rect(1,180,W-2,34,s.sent?mix(bad?X:M,10):'none',s.sent?(bad?X:M):L,{d:!s.sent})+T(W/2,202,s.sent?'on the line: '+w.replace(/"/g,'')+', 43':'',{a:'middle',fs:14,w:700});
    if(s.sent)b+=arr(bw/2,166,bw/2,178,O,i===3)+arr(rx+bw/2,178,rx+bw/2,166,bad?X:B,i>2);
    const q=say(W,226,s.note,s.ok);return svg(W,226+q.h+2,b+q.b,s.note)}

  // ---- the certificate as a card
  fig('l7-card',W=>{const R=[['name','chat.test',''],['public half','65 bytes','of the service'],['valid','16 Dec 2026 to 30 Jan 2027',''],['may sign for others','no',''],['signed by','World Issuing CA','']],h=34;let b=rect(1,1,W-2,R.length*h+18,mix(V,9),V,{rx:10,sw:2});
    R.forEach(([k,v],i)=>{const y=i*h+31;b+=T(13,y,k,{fs:12.5,fill:M})+T(W-13,y,v,{a:'end',fs:13,w:700});if(i)b+=line(12,y-21,W-12,y-21,L)});let y=R.length*h+19;
    b+=arr(W/2,y+2,W/2,y+24,V)+T(W/2+12,y+17,'hashed, then signed',{fs:12,fill:M});y+=28;b+=rect(1,y,W-2,36,mix(V,30),V,{sw:2})+T(W/2,y+23,'signature of World Issuing CA',{a:'middle',fs:13,w:700});y+=52;
    b+=rect(1,y,W-2,44,mix(O,10),O,{d:1,sw:1.4})+T(W/2,y+18,'the service’s signing key',{a:'middle',fs:13,w:700})+T(W/2,y+35,'not in the file; stays on the server',{a:'middle',fs:12,fill:M});return svg(W,y+46,b,'The certificate: name chat.test, public half, valid from 16 December 2026 to 30 January 2027, may not sign for others, signed by World Issuing CA. Below it the signature. The signing key is not in the file')});

  // ---- the chain, from the bottom up
  fig('l7-chain',W=>{const h=60,g=42,x=1,w=W-2;let b='';const card=(y,t,s1,s2,c,d)=>rect(x,y,w,h,mix(c,12),c,{sw:2,rx:9,d})+T(W/2,y+19,t,{a:'middle',fs:13.5,w:700})+T(W/2,y+36,s1,{a:'middle',fs:12,fill:M})+T(W/2,y+52,s2,{a:'middle',fs:12,fill:M});
    const up=(y,t)=>arr(W/2-70,y+g-2,W/2-70,y+2,V)+T(W/2-58,y+25,t,{fs:12.5,w:600});
    b+=T(1,13,'on the laptop, since before',{fs:12.5,w:700});let y=20;b+=card(y,'World Root CA','on the list of 149','signed by itself; the list is what counts',G);y+=h;b+=up(y,'"who says so?"');y+=g;b+=line(1,y-8,W,y-8,M,1.2,1);b+=T(1,y+9,'sent by the server',{fs:12.5,w:700});y+=16;
    b+=card(y,'World Issuing CA','certificate 1, may sign for others','signed by World Root CA',V);y+=h;b+=up(y,'"who says so?"');y+=g;b+=card(y,'chat.test','certificate 0, may not sign for others','signed by World Issuing CA',B);return svg(W,y+h+2,b,'chat.test is signed by World Issuing CA, which is signed by World Root CA, which is on the laptop’s list')});

  // ---- animation B: the copy and the four questions
  const Q4=['name','date','chain','proof'],S4=[{note:'a new hello, with new numbers'},{cert:1,ok:3,note:'the copy is as good as the original'},{cert:1,ok:3,sig:1,note:'he signs with the only key he has'},{cert:1,ok:3,sig:1,bad:1,note:'bad signature: this is not the holder of the key',f:-1},{cert:1,ok:3,sig:1,bad:1,end:1,note:'no question was sent',f:-1}];
  function sceneB(W,s,i){const g=W<420?62:92,bw=(W-g)/2,rx=bw+g,mx=bw+g/2;let b=T(bw/2,13,'Ana’s laptop',{a:'middle',fs:13,w:700})+T(rx+bw/2,13,'the impostor',{a:'middle',fs:13,w:700});
    Q4.forEach((q,k)=>{const y=22+k*32,done=k<3?s.ok:s.bad,good=k<3;b+=rect(1,y,bw-2,26,done?mix(good?G:X,16):'none',done?(good?G:X):L,{d:!done})+T(12,y+18,q+'?',{fs:13,w:600});if(done)b+='<g'+((k<3&&i===1)||(k===3&&i===3)?' class="rd-new"':'')+'>'+mark(bw-15,y+13,good)+'</g>'});
    b+=rect(rx+1,22,bw-2,58,mix(V,16),V,{sw:1.8})+T(rx+bw/2,43,'certificate',{a:'middle',fs:13,w:700})+T(rx+bw/2,61,'of chat.test (copy)',{a:'middle',fs:12,fill:M});
    b+=rect(rx+1,90,bw-2,58,mix(O,16),O,{sw:1.8})+T(rx+bw/2,111,'signing key',{a:'middle',fs:13,w:700})+T(rx+bw/2,129,'his own',{a:'middle',fs:12,fill:M});
    if(i===0)b+=arr(bw+4,35,rx-4,35,B,1)+T(mx,28,'hello',{a:'middle',fs:12.5,w:600});if(s.cert)b+=arr(rx-4,51,bw+4,51,V,i===1)+T(mx,44,'copy',{a:'middle',fs:12.5,w:600});if(s.sig)b+=arr(rx-4,131,bw+4,131,O,i===2)+T(mx,124,'signature',{a:'middle',fs:12.5,w:600});
    const y=160;b+=rect(1,y,W-2,34,s.end?mix(X,10):'none',s.end?X:L,{d:!s.end})+T(W/2,y+22,s.end?'the laptop ends the connection':'the question waits',{a:'middle',fs:13,w:700});const q=say(W,206,s.note,s.f);return svg(W,206+q.h+2,b+q.b,s.note)}

  const play=(k,Q,f,label,ms)=>{const el=$('l7-dr-'+k);if(!el)return;const a=RD.anim({card:'l7-fig-'+k,ctl:'l7-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i],i)},ms:ms||5500,label,list:'l7-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,sceneA,'Step of the signature',7000);play('b',S4,sceneB,'Step of the check');

  // ---- four faults
  fig('l7-four',W=>{const g=16,w=(W-2-2*g)/3,h=42,R=[['run out',['chat.test','until 23 Dec',X],['Issuing CA','',G],['Root CA','on the list',G],''],['other name',['shop.test','not chat.test',X],['Issuing CA','',G],['Root CA','on the list',G],''],['middle missing',['chat.test','',G],['?','not sent',X],['Root CA','on the list',G],''],['authority unknown',['chat.test','',G],['Stranger','Issuing CA',G],['Stranger Root','not on the list',X],'']];let b='',y=0;
    R.forEach(([n,...P],i)=>{b+=T(1,y+13,(i+1)+'. '+n,{fs:12.5,w:700});P.slice(0,3).forEach(([t,s,c],k)=>{const x=1+k*(w+g),bad=c===X;b+=rect(x,y+21,w,h,bad?mix(X,18):mix(M,7),bad?X:M,{sw:bad?2.2:1.1,d:t==='?'})+T(x+w/2,y+21+(s?18:26),t,{a:'middle',fs:12.5,w:700})+(s?T(x+w/2,y+21+34,s,{a:'middle',fs:12,fill:M}):'');if(k)b+=line(x-g+2,y+21+h/2,x-2,y+21+h/2,i===2?L:M,2,i===2)});y+=h+36});
    return svg(W,y-10,b,'Run out: chat.test until 23 December. Other name: shop.test. Middle missing: Issuing CA was not sent. Authority unknown: Stranger Root CA is not on the list')});

  // ---- with and without the check
  fig('l7-offf',W=>{const bw=Math.min(104,(W-68)/3),g=(W-3*bw)/2;let b='';const row=(y,t,off)=>{b+=T(1,y+13,t,{fs:12.5,w:700});const yy=y+22;b+=box(1,yy,bw-1,46,'laptop','',B)+box(bw+g,yy,bw,46,'impostor',off?'reads all':'reads nothing',off?X:M,off?22:8)+box(2*(bw+g),yy,bw-1,46,'service','',off?B:M,off?16:6);
      if(off){b+=arr(bw+3,yy+23,bw+g-3,yy+23,V)+arr(2*bw+g+3,yy+23,2*(bw+g)-3,yy+23,V);const q=NTW.wrap('ana-demo-key-not-real, "What colour is the sky?"',W-20,12.5);b+=line(bw+g+bw/2,yy+47,bw+g+bw/2,yy+58,X,2)+rect(1,yy+58,W-2,q.length*17+10,mix(X,12),X,{rx:7})+q.map((s,i)=>T(W/2,yy+76+i*17,s,{a:'middle',fs:12.5,w:600})).join('');return yy+58+q.length*17+12}
      b+=line(bw+2,yy+23,bw+g-14,yy+23,V,2.4)+mark(bw+g-10,yy+23,0);return yy+52};
      const y1=row(0,'as usual: the laptop refuses his certificate',0),y2=row(y1+14,'verify=False: it accepts any',1);return svg(W,y2,b,'As usual the laptop refuses the impostor. With verify=False the laptop talks to the impostor, who reads the key and the question and passes them on')});

  // ---- ACME, and the lifetimes
  fig('l7-acme',W=>NTW.ladder({who:['server of chat.test','authority'],times:false,scale:1.05,messages:[{from:0,to:1,at:0,text:'I want chat.test'},{from:1,to:0,at:48,text:'put this text there'},{from:0,to:1,at:96,text:'ready'},{from:1,to:0,at:144,text:'fetches it, like a visitor',kind:'question'},{from:0,to:1,at:192,text:'the text',kind:'question'},{from:0,to:1,at:240,text:'my public half'},{from:1,to:0,at:288,text:'the certificate',kind:'key'}],width:W,aria:'The server asks for a certificate, the authority names a text to publish, fetches it from the server like a visitor, and sends the certificate'}));
  const bars=(W,R,max,l)=>{const lw=W<380?112:128,k=(W-lw-46)/max;let b='';R.forEach(([n,d,t,on],i)=>{const y=2+i*32;b+=T(lw-8,y+17,n,{a:'end',fs:12.5,w:on?700:500})+rect(lw,y,Math.max(3,d*k),24,mix(on===2?X:on?B:M,on?55:30),on===2?X:on?B:M,{rx:3})+T(lw+Math.max(3,d*k)+6,y+17,t,{fs:12.5,w:700})});return svg(W,R.length*32,b,l)};
  fig('l7-life',W=>bars(W,[['until Mar 2026',398,'398'],['today',200,'200',1],['from Mar 2027',100,'100'],['from Mar 2029',47,'47']],398,'Longest life of a public certificate: 398 days until March 2026, 200 today, 100 from March 2027, 47 from March 2029'));
  fig('l7-thief',W=>bars(W,[['398 days',398,'398',2],['200 days, today',200,'200',2],['47 days',47,'47',2],['160 hours',6.7,'6.7',2]],398,'The time a stolen key works: 398, 200, 47 and 6.7 days'));

  // ---- two doors
  fig('l7-two',W=>{const R=[['nothing',0,0],['front.test',1,1],['notebook.test',1,0]],a=Math.min(104,W*.3),x1=a+(W-a)*.3,x2=a+(W-a)*.68,h=48;let b=T(x1,14,'who are you?',{a:'middle',fs:12.5,w:700})+T(x2,14,'may you?',{a:'middle',fs:12.5,w:700})+T(W-1,14,'app',{a:'end',fs:12.5,w:700})+rect(x1-4,24,8,3*h,mix(V,50),V,{rx:2})+rect(x2-4,24,8,3*h,mix(O,50),O,{rx:2})+rect(W-26,24,25,3*h,mix(B,14),B);
    R.forEach(([n,p,q],i)=>{const y=24+i*h+h/2;b+=rect(1,y-15,a-2,30,C,M)+T(a/2,y+5,n,{a:'middle',fs:12.5,w:600});const end=!p?x1-14:!q?x2-14:W-28;b+=p&&q?arr(a+3,y,end,y,G):line(a+3,y,end,y,X,2.4);if(p)b+=mark(x1,y,1);else b+=mark(x1-12,y,0);if(p)b+=q?mark(x2,y,1):mark(x2-12,y,0)});
    return svg(W,24+3*h+3,b,'Without a certificate the client fails at the first door. front.test passes both. notebook.test passes the first and fails at the second')});

  // ---- the live box: every combination was recorded
  (function(){const s=[0,1,2,3,4].map(i=>$('l7-b'+i)),o=$('l7-br');if(!o)return;const D=L7D,name=['no fault','chain','name','proof','date'];
    const kind=t=>/hello from/.test(t)?0:/issuer/.test(t)?1:/name matches|mismatch, cert/.test(t)?2:/signature/.test(t)?3:/expired|not yet/.test(t)?4:-1;
    function go(){const [n,d,c,t,k]=s.map(e=>e.value),r=D.box[[n,d,c,t,k].join(' ')].map(i=>D.texts[i]),q=r.map(kind),bad=[];if(c==='leaf'||t==='lacks')bad.push('chain');if(n!=='chat.test')bad.push('name');if(d!=='valid')bad.push('date');if(k==='no')bad.push('proof');
      const ln=(p,x,i)=>'<div class="l7-ln'+(q[i]?'':' win')+'"><div class="h"><span>'+p+'</span><b>'+(q[i]?'stops at: '+name[q[i]]:'accepts')+'</b></div><span class="l7-bits">'+RD.esc(x)+'</span></div>';
      o.innerHTML=ln('curl',r[0],0)+ln('Python',r[1],1)+'<p class="say'+(bad.length?' bad':'')+'">'+(bad.length?(bad.length===1?'One thing is wrong: the '+bad[0]+'.':'Wrong: '+bad.slice(0,-1).join(', ')+' and '+bad[bad.length-1]+'. '+(q[0]===q[1]?'Both programs stop at the '+name[q[0]]+' and do not mention the rest.':'Each program names the first that it meets.')):'All four answers are yes. Now the service says hello.')+'</p>'}
    s.forEach(e=>e.addEventListener('change',go));go()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
