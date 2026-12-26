// The figures of lesson 20, 2D: the course's shared drawings (NTW) and 45_js_l20_data.js (L20D, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.L20D)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',V='var(--c4)',G='var(--good)',X='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('l20-strip').innerHTML=NTW.strip({lesson:20});$('l20-place').textContent=NTW.place(20);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10,c=ok===1?G:ok===-1?X:M;return {h,b:rect(.5,y,W-1,h,mix(c,14),ok?c:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,t,sub,c,p)=>rect(x,y,w,h,c?mix(c,p||16):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+5),t,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12,fill:M}):'');
  const mark=(x,y,ok)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="8.5" fill="'+(ok?G:X)+'"/>'+(ok?'<path d="M'+r1(x-4)+' '+r1(y)+'l3 3.4l5.4 -6.4" fill="none" stroke="var(--card)" stroke-width="2.2"/>':'<path d="M'+r1(x-3.4)+' '+r1(y-3.4)+'l6.8 6.8m0 -6.8l-6.8 6.8" fill="none" stroke="var(--card)" stroke-width="2.2"/>');

  const cen=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:12.5},o||{}));
  // a box with a heading and rows; a row: [text, colour or 0, filled]
  const comp=(x,y,w,t,rows,on)=>{let b=T(x+w/2,y+13,t,{a:'middle',fs:13,w:700});rows.forEach(([s,c,hot,s2],i)=>{const yy=y+22+i*50;b+=rect(x,yy,w,43,c?mix(c,hot?34:10):'none',c||L,{sw:hot?2.4:1.1})+T(x+w/2,yy+(s2?18:26),s,{a:'middle',fs:12.5,w:hot?700:600})+(s2?T(x+w/2,yy+35,s2,{a:'middle',fs:12,fill:M}):'')});return b};

  fig('l20-map',W=>NTW.map({show:['laptop','router','middle','jump','cluster'],path:['laptop','router','middle','jump','cluster'],say:{jump:'jump.test, open to the internet',cluster:'the graphics cards',laptop:'Ana, at home'},width:W}));

  // ---- animation A: one login
  const A=[{t:'the connection',c:B,n:1,note:'step 1: a connection to port 22'},{t:'two public halves',c:V,both:1,note:'step 2: the same secret on both sides, never sent'},{t:'signature with the host key',c:V,back:1,hl:[1,0],note:'step 3: this is the machine I remember. Encryption goes on'},{t:'signature with Ana’s key',c:V,hl:[0,1],note:'step 4: this key may log in as ana',},{t:'hostname',c:V,ans:'jump',note:'step 5: the work',ok:1}];
  function sceneA(W,s,i){const g=W<420?14:26,w=(W-g)/2,rx=w+g,q=s.hl;let b='';
    b+=comp(1,0,w-2,'Ana’s laptop',[['known_hosts',B,q&&q[1]===0,'the jump host’s public half'],['id_ed25519',O,q&&q[1]===1,'Ana’s secret half']]);
    b+=comp(rx+1,0,w-2,'the jump host',[['host key',O,q&&q[1]===0,'its secret half'],['authorized_keys',B,q&&q[1]===1,'Ana’s public half']]);
    const y=138,enc=i>0,soon=i===1||i===2;b+=rect(1,y,W-2,s.ans||s.both?74:46,enc?mix(V,soon?8:20):mix(M,8),enc?V:M,{d:!enc||soon,sw:1.6})+T(10,y+17,i<3?'readable':'encrypted',{fs:12,fill:M});
    const l=(yy,t,back,c,nw)=>'<g'+(nw?' class="rd-new"':'')+'>'+cen(W/2,yy-6,t,{fs:13,w:700})+(back?arr(W-14,yy+3,14,yy+3,c):arr(14,yy+3,W-14,yy+3,c))+'</g>';
    if(s.both)b+=l(y+38,'a public half',0,V,1)+l(y+64,'a public half',1,V,1);else if(s.ans)b+=l(y+38,s.t,0,V,1)+l(y+64,s.ans,1,V,1);else b+=l(y+38,s.t,s.back,s.c,1);
    const k=say(W,222,s.note,s.ok);return svg(W,222+k.h+2,b+k.b,s.note)}

  // ---- animation B: one signature, two conversations
  const s1=L20D.s1+'...',S4=[{n:1,note:'conversation 1 has its own number'},{n:1,sig:1,note:'the signature fits: she is let in',ok:1},{n:1,sig:1,two:1,note:'a new conversation, a new number'},{n:1,sig:1,two:1,rep:1,note:'the old signature does not fit here',ok:-1}];
  function sceneB(W,s,i){const h=112,bw=Math.min(112,(W-20)*.3);let b='';
    const row=(y,on,a,c,num,t,col,ok,nw)=>{let r='<g'+(nw?' class="rd-new"':'')+'>'+rect(1,y,W-2,h,on?mix(col,8):'none',on?col:L,{d:!on,sw:1.8,rx:10});if(on){r+=cen(W/2,y+20,num,{w:700,fs:13})+rect(10,y+34,bw,46,C,M)+cen(10+bw/2,y+62,a,{w:700})+rect(W-10-bw,y+34,bw,46,C,M);const L2=NTW.wrap(c,bw-8,12.5);r+=L2.map((q,k)=>cen(W-10-bw/2,y+(L2.length>1?53:62)+k*16,q,{w:700})).join('')}return r+'</g>'+(t?'<g class="rd-new">'+arr(14+bw,y+66,W-14-bw,y+66,ok<0?X:O)+cen(W/2,y+58,'signature',{w:700})+cen(W/2,y+98,t,{fs:12.5,w:600,fill:ok<0?X:M})+'</g>':'')};
    b+=row(1,1,'Ana','false machine','session number '+s1,s.sig?'made for '+s1+': fits':'',V,1,i===0);
    b+=row(h+16,s.two,'the stranger','real jump host','another session number',s.rep?'made for '+s1+': does not fit':'',B,-1,i===2);
    const k=say(W,2*h+28,s.note,s.ok);return svg(W,2*h+28+k.h+2,b+k.b,s.note)}
  const play=(k,Q,f,label,ms)=>{const el=$('l20-dr-'+k);if(!el)return;const a=RD.anim({card:'l20-fig-'+k,ctl:'l20-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i],i)},ms:ms||5500,label,list:'l20-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,sceneA,'Step of the login');play('b',S4,sceneB,'Step of the signature',6000);

  // ---- what a listener sees
  fig('l20-see',W=>{const R=[['connection','addresses, port 22',0],['versions, methods','readable',0],['public halves, host key','readable',0],['who logs in','only sizes and times',1],['command and output','only sizes and times',1]],h=40;let b='';R.forEach(([a,c,e],i)=>{const y=i*(h+6)+(i>2?20:0);b+=rect(1,y+1,W-2,h,e?mix(V,20):mix(M,8),e?V:M,{sw:1.3})+T(12,y+26,a,{fs:13,w:700})+T(W-12,y+26,c,{a:'end',fs:12.5,fill:e?'var(--ink)':M})});const y=3*(h+6);b+=line(1,y+7,W-1,y+7,V,2,1)+cen(W/2,y+11,'encryption starts',{w:700,halo:1});return svg(W,y+20+2*(h+6),b,'Readable: addresses and port, versions and methods, public halves and host key. Encrypted: who logs in, the command and its output')});

  // ---- what ssh does with a host key
  fig('l20-hk',W=>{const R=[['no line for this name','asks you','compare the fingerprint',O],['the same key','goes on, says nothing','',G],['another key','large warning, stops','ask the owner first',X]],g=30,w=(W-g)/2,h=58;let b=cen(w/2,13,'in known_hosts',{fs:13,w:700})+cen(w+g+w/2,13,'ssh',{fs:13,w:700});
    R.forEach(([a,c,d,col],i)=>{const y=24+i*(h+12);b+=rect(1,y,w-2,h,mix(M,7),M)+NTW.wrap(a,w-14,13).map((q,k,z)=>cen(w/2,y+h/2+5-(z.length-1)*8+k*17,q,{fs:13,w:600})).join('')+arr(w+3,y+h/2,w+g-3,y+h/2,col)+rect(w+g+1,y,w-2,h,mix(col,16),col,{sw:2});const Q=NTW.wrap(c,w-14,13);b+=Q.map((q,k)=>cen(w+g+w/2,y+(d?20:33)-(Q.length>1&&!d?8:0)+k*15,q,{fs:12.5,w:700})).join('');if(d&&(Q.length<2||1))b+=cen(w+g+w/2,y+(Q.length>1?51:41),d,{fs:12,fill:M})});return svg(W,24+3*(h+12)-10,b,'No line for this name: ssh asks you, compare the fingerprint. The same key: it goes on. Another key: large warning, it stops; ask the owner first')});

  // ---- which half lies where
  fig('l20-files',W=>{const g=16,w=(W-g)/2,rx=w+g;let b=comp(1,0,w-2,'laptop, ~/.ssh',[['id_ed25519',O,1,'secret, locked'],['id_ed25519.pub',B,0,'public'],['known_hosts',B,0,'host keys I know']])+comp(rx+1,0,w-2,'jump host',[['authorized_keys',B,0,'who may log in'],['host key',O,1,'secret'],['host key, .pub',B,0,'public']]);
    const y=186;b+=rect(1,y,w-2,43,mix(V,14),V,{d:1})+cen(w/2,y+18,'key agent',{w:700})+cen(w/2,y+35,'opened key, in memory',{fs:12,fill:M});b+=T(rx+4,y+18,'.pub goes over once,',{fs:12.5})+T(rx+4,y+35,'before the first login',{fs:12.5});
    b+=arr(w+1,93,rx-1,44,B)+arr(rx-1,143,w+1,143,B);return svg(W,y+46,b,'On the laptop: the secret half, locked; the public half; known_hosts; the key agent with the opened key in memory. On the jump host: authorized_keys with Ana’s public half, and the host key, secret and public')});

  // ---- ProxyJump and agent forwarding
  fig('l20-two',W=>{const n=3,g=W<420?18:34,w=(W-(n-1)*g)/n,x=i=>i*(w+g);let b='';
    const row=(y,t,mid,col,sub)=>{b+=T(1,y+13,t,{fs:13,w:700});['laptop','jump host','cluster'].forEach((s,i)=>{b+=rect(x(i)+1,y+22,w-2,54,i===1?mix(col,16):mix(B,8),i===1?col:B,{sw:i===1?2:1.2})+cen(x(i)+w/2,y+44,s,{w:700,fs:13})+cen(x(i)+w/2,y+63,[sub[0],mid,sub[1]][i],{fs:12,fill:M})})};
    row(0,'-J: through it','passes bytes',M,['signs','checks']);let y=88;b+=rect(6,y,W-12,30,mix(V,22),V,{sw:2,rx:15})+cen(W/2,y+20,'second login, encrypted from end to end',{w:700});
    const y2=140;row(y2,'-A: the agent is lent out','asks back',X,['signs','checks']);y=y2+88;const m=x(1)+w/2;b+=arr(m-14,y+8,w/2,y+8,X)+arr(m+14,y+8,W-w/2,y+8,X)+cen(m-(w+g)/2,y+27,'"sign this"',{w:600})+cen(m+(w+g)/2,y+27,'in as ana',{w:600});
    const k=say(W,y+40,'whoever controls the jump host can ask, too',-1);return svg(W,y+40+k.h+2,b+k.b,'With -J a second login goes encrypted from the laptop to the cluster machine through the jump host. With -A the jump host asks the laptop for signatures and is let in to the cluster machine as ana')});

  // ---- the config file at work
  fig('l20-cfg',W=>{const R=[['ssh cluster hostname','what Ana types',B],['Host cluster','to 10.0.0.50, through jump',V],['Host jump','to jump.test',V],['Host *','as ana, with id_ed25519 only',V]],h=46;let b='',y=1;R.forEach(([a,c,col],i)=>{b+=rect(1,y,W-2,h,mix(col,12),col)+T(12,y+20,a,{fs:13,w:700,mono:1})+T(12,y+38,c,{fs:12.5,fill:M});if(i<3)b+=arr(W/2,y+h+1,W/2,y+h+15,V);y+=h+17});
    b+=arr(W/2,y-16,W/2,y-2,G);b+=rect(1,y,W-2,66,mix(G,12),G,{sw:2})+T(12,y+18,'1. log in: ana@jump.test, port 22',{fs:12.5,w:600})+T(12,y+37,'2. ask it for 10.0.0.50, port 22',{fs:12.5,w:600})+T(12,y+56,'3. log in through it: ana@10.0.0.50',{fs:12.5,w:600});return svg(W,y+68,b,'ssh cluster hostname: Host cluster says 10.0.0.50 through jump; Host jump says jump.test; Host * says as ana with id_ed25519 only. So: log in to jump.test, ask it for 10.0.0.50, log in through it')});

  // ---- three doors
  fig('l20-doors',W=>{const R=[['1','Is anybody there?',['Connection refused','Connection timed out']],['3','Is it the right machine?',['Host key verification failed']],['4','May you come in?',['Permission denied (publickey)']]],h=70;let b='';R.forEach(([n,q,m],i)=>{const y=i*(h+18);b+=rect(1,y+1,W-2,h,mix(X,7),M)+rect(1,y+1,8,h,G,G,{rx:3})+T(20,y+20,q,{fs:13,w:700})+T(W-10,y+20,'step '+n,{a:'end',fs:12.5,fill:M})+m.map((s,k)=>T(20,y+(m.length>1?40:47)+k*18,'no: '+s,{fs:12.5,fill:X,w:600})).join('')+arr(16,y+h+2,16,y+h+17,G)+T(28,y+h+14,i<2?'yes':'yes: you are in',{fs:12,w:600})});return svg(W,3*(h+18)+2,b,'Step 1, is anybody there? No: connection refused or timed out. Step 3, is it the right machine? No: host key verification failed. Step 4, may you come in? No: permission denied (publickey)')});

  // ---- the clock of one login
  fig('l20-time',W=>{const S=L20D.steps,max=S[S.length-1][3],r=22,k=(W-r-4)/max,h=42;let b='<defs><pattern id="l20-str" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="'+mix(O,14)+'"/><rect width="3" height="7" fill="'+O+'"/></pattern></defs>';
    for(let t=0;t<=800;t+=200)b+=line(1+t*k,18,1+t*k,20+S.length*h,L,1)+(t||1?cen(Math.max(8,1+t*k),12,String(t),{fs:12,fill:M}):'');
    S.forEach(([a,n,s,e,w],i)=>{const y=22+i*h,last=i===S.length-1,x=1+s*k,ww=(e-s)*k,tx=NTW.width?0:0,right=x+a.length*7.2>W-r;b+=T(right?1+e*k:x,y+12,a,{fs:12.5,w:600,a:right?'end':undefined,halo:1})+rect(x,y+17,ww,16,w?'url(#l20-str)':mix(last?G:V,last?55:42),w?O:last?G:V,{rx:3})+T(W-1,y+30,String(n),{a:'end',fs:13,w:700})});
    return svg(W,24+S.length*h,b,'One login in ms: '+S.map(([a,n,s,e])=>a+' until '+Math.round(e)).join(', '))});

  // ---- the live box: every combination was recorded
  (function(){const s=[0,1,2].map(i=>$('l20-b'+i)),o=$('l20-br');if(!o)return;
    function go(){const [h,m,a]=s.map(e=>e.value),[f,g,ana]=L20D.box[[h,m,a].join(' ')],his=m!=='genuine';
      const why=[];if(f)why.push('He has the secret half itself. Nothing else matters: to every machine, he is Ana. Her passphrase would have stopped him here.');
      if(g)why.push((f?'And he':'He')+' finds the way to her agent on '+(m==='broken'?'the jump host':'his machine')+' and has a signature made for his own login. He needs no key at all.');
      if(!f&&!g){why.push(h==='nothing'?'He has nothing to sign with.':h==='public'?'The public half can only check signatures.':'The file is encrypted, and his guess at the passphrase was wrong.');
        if(m==='false-known')why.push('Ana’s laptop noticed the false machine and went no further'+(a==='on'?', so her agent was never passed on.':'.'));
        else if(his&&a==='off')why.push((m==='broken'?'The jump host':'His machine')+' saw one signature of hers, for that conversation only.');else if(m==='genuine'&&a==='on')why.push('Her agent can be reached from the jump host, but he does not control that machine.')}
      o.innerHTML='<div class="l20-ln'+(f||g?'':' win')+'"><div class="h"><span>the stranger, at the cluster machine</span><b>'+(f||g?'is in, as ana':'Permission denied (publickey)')+'</b></div></div><div class="l20-ln no"><div class="h"><span>Ana types <code>ssh '+(a==='on'?'-A ':'')+'jump hostname</code> and sees</span><b>'+RD.esc(ana)+'</b></div></div><p class="say'+(f||g?' bad':'')+'">'+why.join(' ')+(m==='false-first'?' Ana sees <code>middle</code>: she is on his machine, and he reads what she types there.':'')+'</p>'}
    s.forEach(e=>e.addEventListener('change',go));go()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
