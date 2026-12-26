// The figures and the live box of lesson 22: the course's shared drawings (NTW) and 40_js_h22_data.js (H22D, recorded in our network).
(function(){
  if(!window.NTW||!window.RD||!window.H22D)return;const $=id=>document.getElementById(id),T=NTW.text,D=H22D,B='var(--c1)',O='var(--c2)',Q='var(--c3)',P='var(--c4)',G='var(--good)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',X_='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('h22-strip').innerHTML=NTW.strip({lesson:22});$('h22-place').textContent=NTW.place(22);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,r,c,o)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o?' '+o:'')+'/>',cross=(x,y,c)=>'<path d="M'+r1(x-5)+' '+r1(y-5)+'l10 10m0 -10l-10 10" stroke="'+(c||X_)+'" stroke-width="2.6" stroke-linecap="round"/>';
  const env=(x,y,c)=>rect(x-9,y-6,18,12,mix(c,30),c,{rx:2})+'<path d="M'+r1(x-9)+' '+r1(y-6)+'l9 7l9 -7" fill="none" stroke="'+c+'" stroke-width="1.3"/>';
  const svg=(W,H,b,l)=>NTW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  const NAMES=['name','connection','key','request','permission'],KC=['var(--c5)','var(--c1)','var(--c4)','var(--c3)','var(--c6)'];

  fig('h22-map',W=>NTW.map({width:W,show:['laptop','router','middle','resolver','authority','front','app','model'],lit:['laptop','resolver','front','app','model'],say:{laptop:"Ana's",front:'chat.test, the door'}}));

  // ---- the five boxes. s: one letter per station: o worked, x stopped here, c the cause but it "worked", - never tried
  function boxes(W,s,y,h){const g=8,w=(W-2-4*g)/5;let b='';NAMES.forEach((n,i)=>{const x=1+i*(w+g),k=s[i],c=k==='x'?X_:k==='c'?O:k==='o'?KC[i]:M;
      b+=rect(x,y,w,h,k==='-'?C:mix(c,k==='o'?26:30),c,{d:k==='-',sw:k==='x'||k==='c'?2.4:1.3})+T(x+w/2,y+h/2-(k==='-'?-4:4),W<430&&n.length>8?n.slice(0,n==='connection'?7:6)+'.':n,{a:'middle',fs:W<430?11.5:13,w:k==='-'?500:700,fill:k==='-'?M:I});
      if(k!=='-')b+=T(x+w/2,y+h/2+14,k==='x'?'stops':k==='c'?'the fault':'works',{a:'middle',fs:12,fill:k==='o'?I:c,w:k==='o'?500:700});if(i<4)b+=line(x+w,y+h/2,x+w+g,y+h/2,M,1.6)});return b}
  const DAY={mon:['ox---','silence for 5 s','the limit that we gave curl'],tue:['oooox','"no" after 0.32 s','401, from the service'],wed:['cx---','"no" after 0.16 s','refused, by the old address'],thu:['oox--','"no" after 0.24 s','a certificate without its middle'],fri:['ooox-','504 after 60.4 s',"the proxy's limit"]};
  Object.entries(DAY).forEach(([d,[s,t,u]])=>fig('h22-f-'+d,W=>{const y=8;return svg(W,132,boxes(W,s,y,56)+T(1,92,t,{fs:16,w:700,fill:s.includes('x')?X_:I})+T(1,114,u,{fs:13,fill:M}),'Stations: '+NAMES.map((n,i)=>n+' '+({o:'works',x:'stops here',c:'the fault','-':'not reached'})[s[i]]).join(', ')+'. '+t+', '+u)}));

  fig('h22-f-chain',W=>{const g=26,w=(W-2-2*g)/3,N3=[["service's certificate",'chat.test','came',G],['the middle one','World Issuing CA','did not come',X_],['the root','World Root CA',"on Ana's list",G]];let b='';N3.forEach(([t,n,s,c],i)=>{const x=1+i*(w+g);b+=rect(x,2,w,92,i===1?C:mix(c,14),c,{rx:8,d:i===1,sw:1.6});let y=20;NTW.wrap(t,w-10,12.5).forEach(q=>{b+=T(x+w/2,y,q,{a:'middle',fs:12.5,w:700});y+=15});y=54;NTW.wrap(n,w-10,12).forEach(q=>{b+=T(x+w/2,y,q,{a:'middle',fs:12,fill:M});y+=15});b+=T(x+w/2,112,s,{a:'middle',fs:W<430?12:13,w:700,fill:c});if(i<2)b+=NTW.arrow(x+w+2,46,x+w+g-3,46,{c:M})});return svg(W,120,b,"The service's certificate came; the middle one, World Issuing CA, did not come; the root, World Root CA, is on Ana's list")});

  // ---- animation a: a good request, station by station
  const N=D.times.new,Tm=[0,N[0],N[1],N[2],N[3]],St=[['Name','which address?',0,N[0],0],['Connection','may I open?',N[0],N[1],1],['Key','which key, and who are you?',N[1],N[2],2],['Request','the question arrives',N[2],Math.round((N[2]+N[3])/2),3],['Answer','its first byte is back',Math.round((N[2]+N[3])/2),N[3],3]];
  const elA=$('h22-dr-a');function sceneA(W,i){const x0=2,X=t=>x0+(W-10)*t/340,rh=42;let b='';St.forEach(([n,t,a,z,k],j)=>{const y=6+j*rh,on=j<=i;b+=T(x0,y+12,n,{fs:13,w:j===i?700:600,fill:on?I:M})+T(x0+92,y+12,t,{fs:12.5,fill:M})+line(x0,y+27,W-8,y+27,L,1);
      if(on)b+=rect(X(a),y+19,X(z)-X(a),16,mix(KC[k],j===i?52:28),KC[k],{rx:3,c:j===i?'rd-new':''})+(X(z)+54<W?T(X(z)+6,y+31,z+' ms',{fs:12.5,w:j===i?700:500}):T(X(a)-6,y+31,z+' ms',{a:'end',fs:12.5,w:j===i?700:500}))});
    b+=T(x0,234,'0 ms',{fs:12,fill:M})+T(X(170),234,'time since the start',{a:'middle',fs:12,fill:M})+T(W-4,234,'340',{a:'end',fs:12,fill:M});return svg(W,240,b,St.slice(0,i+1).map(s=>s[0]+' done at '+s[3]+' ms').join(', '))}
  const anA=RD.anim({card:'h22-fig-a',ctl:'h22-ctl-a',n:5,draw:i=>{elA.innerHTML=sceneA(RD.width(elA),i)},ms:3600,label:'Step',list:'h22-sx-a'});RD.onResize(()=>anA.redraw());

  // ---- who says it: four computers, three ends
  fig('h22-f-who',W=>{const w=Math.min(84,(W-24)/4),xs=[0,1,2,3].map(i=>1+i*(W-w-2)/3),mid=i=>xs[i]+w/2,H=290;let b='';["Ana's program",'front proxy','service','model'].forEach((n,i)=>{const L2=NTW.wrap(n,w-8,12.5);b+=rect(xs[i],2,w,40,mix([B,M,G,P][i],18),[B,M,G,P][i])+L2.map((q,k)=>T(mid(i),L2.length>1?18+k*16:27,q,{a:'middle',fs:12.5,w:600})).join('')+line(mid(i),42,mid(i),H-6,L,1.4)});
    [[0,0,'an exception, no status','httpx.ReadTimeout: my own limit',X_],[1,2,'504 or 502, in HTML','the front proxy, about the service',M],[2,3,'502, JSON with request-id','the service, about the model',G]].forEach(([from,about,t,u,c],i)=>{const y=74+i*78;
      if(from)b+=NTW.arrow(mid(from)-6,y,mid(0)+8,y,{c})+line(mid(from),y,mid(about)-9,y,c,1.6,1)+cross(mid(about),y,X_);else b+=line(mid(0),y,mid(1)-10,y,M,1.4,1);b+=dot(mid(from),y,6,c);
      b+=rect(1,y+11,W-2,40,C,'none')+T(1,y+27,t,{fs:13.5,w:700})+T(1,y+45,u,{fs:12.5,fill:M})});return svg(W,H,b,'Without a status her own program gave up; HTML comes from the front proxy and is about the service; JSON with a request-id comes from the service and is about the model')});

  const part=t=>[{text:'name',ms:t[0],kind:'name'},{text:'connection',ms:t[1]-t[0],kind:'connection'},{text:'key',ms:t[2]-t[1],kind:'key'}].filter(q=>q.ms>0);
  fig('h22-f-slow',W=>{const n=D.times.new,o=D.times.open,s=D.times.slow;return NTW.timebar({width:W,bars:[{name:'New connection',parts:[...part(n),{text:'question, first byte',ms:n[3]-n[2],kind:'question'}]},{name:'Open connection',parts:[{text:'question, first byte',ms:o[3],kind:'question'}]},{name:'The slow service',parts:[...part(s),{text:'a trip',ms:80,kind:'question'},{text:'the service',ms:s[3]-s[2]-80,kind:'bad'}]}]})});

  fig('h22-f-trips',W=>{const R=[['The first question',[[1,KC[0]],[1,KC[1]],[1,KC[2]]],1,'4 trips'],['The next question',[],1,'1 trip'],['ssh: log in, run one command',[[9,KC[4]]],2,'11 trips'],['One more command, same connection',[],2,'2 trips']],s=Math.min(26,(W-60)/11);let b='';
    R.forEach(([t,A,q,n],j)=>{const y=j*66;let x=1;b+=T(1,y+14,t,{fs:13,w:600});A.forEach(([k,c])=>{for(let i=0;i<k;i++){b+=rect(x,y+23,s-4,24,mix(c,34),c,{rx:3});x+=s}});for(let i=0;i<q;i++){b+=rect(x,y+23,s-4,24,KC[3],KC[3],{rx:3});x+=s}b+=T(x+4,y+40,n,{fs:13,w:700})});return svg(W,254,b,R.map(r=>r[0]+': '+r[3]).join('; '))});

  // ---- who speaks first, and how much
  fig('h22-f-way',W=>{const x0=2,X=f=>x0+(W-6)*f;let b='';const up=(y,a,z,c)=>rect(X(a),y+22,X(z)-X(a),11,mix(c||B,50),c||B,{rx:2}),dn=(y,a,z,c)=>rect(X(a),y+38,X(z)-X(a),11,mix(c||G,50),c||G,{rx:2}),ln=(y,a,z,d)=>line(X(a),y+35.5,X(z),y+35.5,d?L:M,d?1.2:1.2,d);
    const many=(f,y,a,z,n)=>{let s='';for(let i=0;i<n;i++){const w=(z-a)/n;s+=f(y,a+i*w,a+(i+.55)*w)}return s};
    [['request and answer',y=>ln(y,0,.34)+up(y,0,.1)+dn(y,.2,.34)],['events: one question, many pieces',y=>ln(y,0,1)+up(y,0,.1)+many(dn,y,.2,1,11)],['WebSocket: both, whenever they like',y=>ln(y,0,1)+up(y,0,.1)+many(dn,y,.16,.6,6)+up(y,.46,.52)+up(y,.63,.7)+many(dn,y,.74,1,4)],['webhook: later, they call you',y=>ln(y,0,.2)+up(y,0,.1)+dn(y,.13,.2)+ln(y,.8,1)+dn(y,.8,.9)+up(y,.93,1)+T(X(.5),y+40,'nobody on the line',{a:'middle',fs:12,fill:M})],['202: later, you ask again',y=>[0,.42,.84].map((a,i)=>ln(y,a,a+.16)+up(y,a,a+.06)+dn(y,a+.09,a+.16)).join('')]]
      .forEach(([t,f],i)=>{const y=i*62;b+=T(1,y+14,t,{fs:13,w:600})+f(y)});const y=318;b+=rect(1,y,11,11,mix(B,50),B,{rx:2})+T(18,y+10,'your side',{fs:12.5})+rect(96,y,11,11,mix(G,50),G,{rx:2})+T(113,y+10,'the other side',{fs:12.5});return svg(W,336,b,'Who speaks over time: request and answer, events, WebSocket, webhook, and 202 with asking again')});

  // ---- two questions, seven proofs
  fig('h22-f-proof',W=>{const g=8,w=(W-g-2)/2,h=128;let b=T(1+w/2,14,'it is sent itself',{a:'middle',fs:13,w:700})+T(1+w+g+w/2,14,'only a signature',{a:'middle',fs:13,w:700});
    [[0,0,X_,'looked up',['API key','cookie','refresh token'],'a copy works, until struck out'],[1,0,G,'looked up',['SSH key'],'a copy of the signature is useless'],[0,1,O,'checked alone',['access token','ID token'],'a copy works, until its end'],[1,1,G,'checked alone',['certificate'],'a copy of the signature is useless']].forEach(([i,j,c,t,A,u])=>{const x=1+i*(w+g),y=24+j*(h+g);b+=rect(x,y,w,h,mix(c,12),c,{rx:9,sw:1.5})+T(x+9,y+18,t,{fs:12.5,fill:M});A.forEach((a,k)=>{b+=T(x+9,y+38+k*18,a,{fs:14,w:700})});NTW.wrap(u,w-16,12).forEach((q,k,Z)=>{b+=T(x+9,y+h-10-(Z.length-1-k)*15,q,{fs:12,fill:I})})});
    return svg(W,24+2*h+g+2,b,'Sent itself and looked up: API key, cookie, refresh token. Sent itself and checked alone: access token, ID token. Signature and looked up: SSH key. Signature and checked alone: certificate.')});

  // ---- the live box: five days, nine checks, recorded output
  (function(){const day=$('h22-day'),chk=$('h22-chks'),seen=$('h22-seen'),res=$('h22-res'),gs=$('h22-guess'),WHY={mon:['connection','<code>curl</code> meets silence, the ping is answered, and <code>nc</code> is not. A firewall throws away what goes to port 443.'],tue:['permission','A status 401 proves name, connection and key. The access token has run out.'],wed:['name','<code>curl</code> stops at the connection, but the source gives another address than the resolver. The old place refuses.'],thu:['key','The certificate in the middle does not come along; <code>openssl</code> shows only one.'],fri:['request','A 504 in HTML after 60 s: the proxy waited for a service that says nothing until its answer is complete.']},BEST={mon:'four commands from the laptop, and one look on the server',tue:'three commands: this one, and two that show how late it was',wed:'four commands',thu:'five commands: two find the step, three prove the cause',fri:'two commands: this one, and the cure'};
    let d='mon',used=[],tries=0;const esc=RD.esc,name={after:'Ana says'};
    function show(){day.querySelectorAll('button').forEach(b=>{b.classList.toggle('on',b.dataset.m===d);b.setAttribute('aria-pressed',b.dataset.m===d)});chk.querySelectorAll('button').forEach(b=>b.classList.toggle('on',used.includes(b.dataset.k)));
      const n=used.filter(k=>k!=='after').length;seen.innerHTML='<p class="h22-n">'+(used.length?n+(n===1?' command':' commands')+' used'+(used.includes('after')?', and one question to Ana':'')+'. The newest is on top.':'Nothing checked yet. The screen shows only: It does not work.')+'</p>'+used.slice().reverse().map(k=>k==='after'?'<div class="h22-ln"><b>Ana:</b> "It said so after '+(D.days[d].after<1?'less than a second':Math.round(D.days[d].after)+' seconds')+'."</div>':'<pre class="h22-code h22-out">laptop$ '+esc(D.days[d].looks[k].join('\n'))+'</pre>').join('')}
    function fresh(){used=[];tries=0;res.innerHTML='';gs.querySelectorAll('button').forEach(b=>b.classList.remove('on'));show()}
    day.addEventListener('click',e=>{const b=e.target.closest('button');if(b){d=b.dataset.m;fresh()}});chk.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;used=used.filter(k=>k!==b.dataset.k).concat(b.dataset.k);show()});
    gs.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;gs.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));const ok=b.dataset.g===WHY[d][0];tries++;
      res.innerHTML='<p class="say'+(ok?'':' bad')+'">'+(ok?'<b>Yes, the '+WHY[d][0]+'.</b> '+WHY[d][1]+' Section 2 uses '+BEST[d]+'.':'<b>Not there.</b> '+(d==='wed'&&b.dataset.g==='connection'?'It stops there, that is true. But is it the right computer that refuses?':d==='fri'&&b.dataset.g==='connection'?'A status came back, so there was a connection.':'Which steps are proven by what you have seen, and which were never tried?'))+'</p>'});fresh()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
