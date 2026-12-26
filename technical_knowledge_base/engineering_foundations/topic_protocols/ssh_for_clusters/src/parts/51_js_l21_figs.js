// The figures of lesson 21, 2D: the course's shared drawings (NTW) and 45_js_l21_data.js (L21D, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.L21D)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',V='var(--c4)',G='var(--good)',X='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('l21-strip').innerHTML=NTW.strip({lesson:21});$('l21-place').textContent=NTW.place(21);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const cen=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:12.5},o||{}));
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10,c=ok===1?G:ok===-1?X:M;return {h,b:rect(.5,y,W-1,h,mix(c,14),ok?c:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>cen(W/2,y+18+i*17,q,{w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // a program: name, second line, colour (0: plain), filled
  const prog=(x,y,w,h,t,sub,c,o)=>{o=o||{};return rect(x,y,w,h,c?mix(c,o.p||16):C,c||M,{sw:c?2:1.2,d:o.d})+cen(x+w/2,y+(sub?h/2-3:h/2+5),t,{w:700,fs:13,fill:o.d?M:undefined})+(sub?cen(x+w/2,y+h/2+14,sub,{fs:12,fill:M}):'')};
  const port=(x,y,c,on)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="7" fill="'+(on?c:C)+'" stroke="'+c+'" stroke-width="2.6"/>';

  fig('l21-map',W=>NTW.map({show:['laptop','router','middle','jump','cluster'],path:['laptop','router','middle','jump','cluster'],say:{jump:'the only way in from outside',cluster:'training and notebook run here',laptop:'Ana, at home'},width:W}));

  // ---- one connection, three channels
  fig('l21-pipe',W=>{const w=Math.min(92,W*.24),h=150,x1=w+6,x2=W-w-6;let b=prog(1,1,w-2,h,'laptop','ssh',B)+prog(W-w+1,1,w-2,h,'cluster','sshd',B)+rect(x1,8,x2-x1,h-14,mix(V,20),V,{sw:2,rx:14});['a command','a copy','a tunnel'].forEach((t,i)=>{b+=rect(x1+8,18+i*40,x2-x1-16,32,C,M,{rx:16})+cen((x1+x2)/2,38.5+i*40,t,{w:600,fs:13})});return svg(W,h+3,b,'One encrypted connection between laptop and cluster machine with three channels in it: a command, a copy, a tunnel')});
  fig('l21-ten',W=>{const t=L21D.ten,sum=t.reduce((a,c)=>a+c,0),all=10*L21D.login,k=(W-4)/all;let b=T(1,13,'ten logins: '+(all/1000).toFixed(1)+' s',{fs:13,w:700}),x=1;for(let i=0;i<10;i++){b+=rect(x,20,L21D.login*k-1.5,24,mix(O,50),O,{rx:3});x+=L21D.login*k}b+=T(1,68,'one login, ten commands: '+(sum/1000).toFixed(1)+' s',{fs:13,w:700});x=1;t.forEach((v,i)=>{b+=rect(x,75,Math.max(2,v*k-1),24,mix(i?G:O,50),i?G:O,{rx:2});x+=v*k});return svg(W,102,b,'Ten logins take '+(all/1000).toFixed(1)+' seconds; one login and ten commands '+(sum/1000).toFixed(1)+' seconds')});

  // ---- animation A: the tunnel
  const A=[{note:'ssh and the notebook listen, each on its own computer'},{a:1,note:'0.1 ms: the browser is connected, with ssh'},{a:1,c:1,o:1,note:'80 ms: the channel is open, and sshd is connected to the notebook'},{a:1,c:1,g:1,note:'160 ms: question and page have gone through',ok:1},{a:1,c:1,g:1,v:1,note:'to the notebook, sshd is the visitor'}];
  function sceneA(W,s){const g=W<420?64:96,w=(W-g)/2,rx=w+g,p=8,bw=w-2*p-2,H=206;let b='';
    b+=rect(1,20,w-2,H-20,mix(B,6),B,{rx:10})+cen(w/2,13,'laptop',{w:700,fs:13})+rect(rx+1,20,w-2,H-20,mix(B,6),B,{rx:10})+cen(rx+w/2,13,'cluster machine',{w:700,fs:13});
    b+=prog(p+1,32,bw,46,'browser','',s.a?G:0)+prog(p+1,142,bw,54,'ssh','listens: 8888',V)+prog(rx+p+1,32,bw,54,'notebook','listens: 8888',G)+prog(rx+p+1,142,bw,54,'sshd','',s.c?V:0);
    const lx=w/2-14,qx=rx+w/2-14;b+=port(p+13,142,V)+port(rx+p+13,86,G);
    if(s.a)b+=arr(lx,80,lx,140,G,!s.c);b+=T(lx+(s.g?26:8),114,'127.0.0.1',{fs:12,w:600});if(s.g)b+=arr(lx+16,140,lx+16,80,G,!s.v);
    if(s.c){b+=rect(w-6,150,g+12,38,mix(V,22),V,{sw:2,rx:12})+cen(W/2,166,'channel',{w:700,fs:12})+arr(w+6,176,rx-6,176,V)+arr(qx,140,qx,95,G,s.o)}
    b+=T(qx+(s.g?26:8),118,s.v?'visitor:':'127.0.0.1',{fs:12,w:600})+(s.v?T(qx+26,133,'127.0.0.1',{fs:12,w:600}):'');if(s.g)b+=arr(qx+16,95,qx+16,140,G,!s.v);
    const k=say(W,H+10,s.note,s.ok);return svg(W,H+10+k.h+2,b+k.b,s.note)}

  // ---- animation B: whose child
  const S4=[{note:'the training is a child of the channel’s process'},{cut:1,note:'the channel has closed, and the training has ended',ok:-1},{tm:1,note:'the training is a child of the tmux server'},{tm:1,cut:1,note:'the channel has closed, the training goes on',ok:1}];
  function sceneB(W,s,i){const g=22,w=(W-g)/2,x2=w+g,h=48;let b='';const c=s.cut;b+=prog(1,1,w-2,h,'sshd','for this channel',c?0:B,{d:c});
    if(!s.tm){b+=(c?'':arr(w/2,h+3,w/2,h+31,B))+prog(1,h+34,w-2,h,'training',c?'has ended':'python3 train.py',c?0:G,{d:c});b+=T(x2,h/2+4,c?'window closed':'window open',{fs:12.5,fill:c?X:M,w:600})}
    else{b+=(c?'':arr(w/2,h+3,w/2,h+31,B))+prog(1,h+34,w-2,h,'tmux',c?'has ended':'the window into it',c?0:B,{d:c});b+=prog(x2+1,1,w-2,h,'tmux server','child of no channel',V)+arr(x2+w/2,h+3,x2+w/2,h+31,V)+prog(x2+1,h+34,w-2,h,'training','python3 train.py',G);if(!c)b+='<path d="M'+r1(w)+' '+(h+50)+'L'+r1(x2-2)+' '+(h/2+12)+'" stroke="'+M+'" stroke-width="1.6" stroke-dasharray="4 4" fill="none"/>'}
    const k=say(W,2*h+46,s.note,s.ok);return svg(W,2*h+46+k.h+2,b+k.b,s.note)}
  const play=(k,Q,f,label,ms)=>{const el=$('l21-dr-'+k);if(!el)return;const a=RD.anim({card:'l21-fig-'+k,ctl:'l21-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i],i)},ms:ms||6000,label,list:'l21-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,sceneA,'Step of the tunnel');play('b',S4,sceneB,'Step of the ending');

  // ---- a tunnel that leads nowhere
  fig('l21-no',W=>NTW.ladder({who:['curl','ssh, on the laptop','sshd, cluster'],messages:[{from:0,to:1,at:0,took:4,text:'connect: yes',kind:'connection'},{from:1,to:2,at:8,text:'open 127.0.0.1:8888',kind:'connection'},{from:2,to:1,at:50,text:'open failed: refused',kind:'plain'},{from:1,to:0,at:92,took:4,text:'reset',kind:'plain'}],times:false,scale:1.7,width:W}));

  // ---- who reaches 127.0.0.1
  fig('l21-room',W=>{const h=196,w=W*.66,p=10,bw=(w-3*p)/2;let b=rect(1,20,w-2,h-20,mix(B,6),B,{rx:10})+cen(w/2,13,'cluster machine',{w:700,fs:13});b+=prog(p,h-66,w-2*p,56,'Ana’s notebook','127.0.0.1, port 8888',G)+prog(p,32,bw,46,'Ana','',B)+prog(2*p+bw,32,bw,46,'Ben','',O)+arr(p+bw/2,81,p+bw/2,h-69,G)+arr(2*p+bw*1.5,81,2*p+bw*1.5,h-69,G);const ow=W-w-34;b+=cen(W-ow/2-1,h-78,'jump host',{w:700,fs:13})+prog(W-ow-1,h-66,ow,46,'Ben','',O)+arr(W-ow-4,h-43,w+8,h-43,X)+'<path d="M'+r1(w-5)+' '+(h-49)+'l12 12m0 -12l-12 12" stroke="'+X+'" stroke-width="3" fill="none"/>';return svg(W,h+2,b,'On the cluster machine both Ana and Ben reach the notebook at 127.0.0.1. Ben on the jump host is refused')});

  // ---- three directions
  fig('l21-three',W=>{const w=(W-70)/2,rx=W-w,h=52;let b=cen(w/2,13,'laptop',{w:700,fs:13})+cen(rx+w/2,13,'machine',{w:700,fs:13});
    [['-L','listens','program',1],['-R','program','listens',-1],['-D','listens','programs',1]].forEach(([t,a,c,d],i)=>{const y=22+i*(h+12),q=d>0,mid=y+h/2;b+=rect(1,y,w-2,h,q?mix(V,12):mix(G,16),q?V:G,{sw:1.8})+cen(w/2,mid+5,a,{fs:13,w:600})+rect(rx+1,y,w-2,h,q?mix(G,16):mix(V,12),q?G:V,{sw:1.8})+cen(rx+w/2,mid+5,c,{fs:13,w:600});
      b+=cen(W/2,mid-11,t,{w:700,fs:14})+(q?arr(w+11,mid+6,rx-5,mid+6,V):arr(rx-11,mid+6,w+5,mid+6,V))+port(q?w:rx,mid+6,V)});return svg(W,22+3*(h+12)-8,b,'-L: the laptop listens, the program is on the machine. -R: the machine listens, the program is on the laptop. -D: the laptop listens, many programs on the machine’s side')});

  // ---- copying: ask each time, or send in a row
  fig('l21-lad',W=>{const m=[],t=['open file 1','write','set size','close','open file 2'];t.forEach((s,i)=>{m.push({from:0,to:1,at:i*80,text:s,kind:'question'});if(i<4)m.push({from:1,to:0,at:i*80+40,text:'done',kind:'answer'})});
    return NTW.ladder({who:['scp','sshd'],messages:m,width:W,scale:.5})+(()=>{const x1=W*.32,x2=W*.86,H=122;let b=cen(x1,14,'tar',{w:700,fs:13})+cen(x2,14,'tar',{w:700,fs:13})+rect(x1-.8,22,1.6,H-24,M,0,{rx:0})+rect(x2-.8,22,1.6,H-24,M,0,{rx:0});for(let i=0;i<4;i++){const y=30+i*18;b+=arr(x1+2,y,x2-2,y+22,G)+cen((x1+x2)/2,y+15,'file '+(i+1),{fs:12,halo:1})}return svg(W,H,b,'tar sends file 1, 2, 3 and 4 one after the other; no answer comes in between')})()});
  fig('l21-bars',W=>{const max=L21D.bars[0][1],k=(W-84-44)/max;let b='';L21D.bars.forEach(([n,v],i)=>{const y=i*32;b+=T(1,y+18,n,{fs:13,w:600})+rect(84,y+3,v*k,22,mix(i?G:X,45),i?G:X,{rx:3})+T(84+v*k+6,y+19,(v/1000).toFixed(1),{fs:13,w:700})});return svg(W,94,b,L21D.bars.map(([n,v])=>n+': '+(v/1000).toFixed(1)+' s').join(', '))});

  // ---- the morning
  fig('l21-morn',W=>{const w=Math.min(118,W*.3),rx=W-w,H=226,x1=w+4,x2=rx-4,R=[['command',46],['browser',100],['window',154]];let b=cen(w/2,13,'laptop',{w:700,fs:13})+cen(rx+w/2,13,'cluster',{w:700,fs:13})+rect(x1,24,x2-x1,H-52,mix(V,18),V,{sw:2,rx:14})+cen(W/2,H-10,'ends at noon',{w:600,fill:X})+cen(rx+w/2,H-10,'stays',{w:600,fill:G});
    [['rsync','copy','project',B],['browser','tunnel','notebook',G],['attach','window','training',G]].forEach(([a,c,d,col],i)=>{const y=32+i*56;b+=prog(1,y,w-2,44,a,'',B)+rect(x1+7,y+6,x2-x1-14,32,C,M,{rx:16})+cen(W/2,y+27,c,{w:600})+prog(rx+1,y,w-2,44,d,i?'in tmux':'',i?G:B)});return svg(W,H,b,'Over one connection: rsync copies the project, the browser reaches the notebook through a tunnel, a window shows the training. The connection ends at noon; project, notebook and training stay')});

  // ---- the live box: every combination was recorded
  (function(){const s=[0,1,2,3].map(i=>$('l21-b'+i)),o=$('l21-br');if(!o)return;const name={jump:'jump host',cluster:'cluster machine'};
    function go(){const [k,to,ad,p]=s.map(e=>e.value),[cmd,page,ssh]=L21D.box[[k,to,ad,p].join(' ')],err=/^curl/.test(page),good=!err&&page!=='another program',R=k==='d',where={a:'on the cluster machine, at 127.0.0.1',b:'on the cluster machine, at 10.0.0.50',c:'on the jump host, at 127.0.0.1'}[k];let why;
      if(R)why=to==='jump'?'With <code>-R</code> the port is opened where Ana logs in: at the jump host. The cluster machine asks its own 127.0.0.1, port 9000, and nobody listens there.':p==='taken'?'On the cluster machine another program already has port 9000. It answers, and not Ana’s laptop. <code>ssh</code> did not say a word about it.':ad==='127.0.0.1'?'With <code>-R</code> the target is read on the laptop. There the program listens at 127.0.0.1.':'With <code>-R</code> the target is read on the laptop, and the laptop has no way to 10.0.0.50.';
      else if(p==='taken')why='<code>ssh</code> could not listen at 127.0.0.1, port 9000, and only warned. The browser reaches the program that was there before. Take another number on the left.';
      else if(good)why='The '+name[to]+' connects to '+ad+', and the program listens exactly there.';
      else why='The '+name[to]+' connects to '+(ad==='127.0.0.1'?'its own 127.0.0.1':to==='cluster'?'its inside address 10.0.0.50':'10.0.0.50, the cluster machine')+'. But the program listens '+where+'.';
      o.innerHTML='<pre class="l21-code">'+RD.esc(cmd)+'</pre><div class="l21-ln'+(good?' win':'')+'"><div class="h"><span>'+(R?'the cluster machine':'the laptop')+' asks http://127.0.0.1:9000</span><b>'+(good?'the page':RD.esc(page))+'</b></div></div><div class="l21-ln no"><div class="h"><span>the window of ssh</span><b>'+(ssh?RD.esc(ssh):'(nothing)')+'</b></div></div><p class="say'+(good?'':' bad')+'">'+why+'</p>'}
    s.forEach(e=>e.addEventListener('change',go));go()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
