// The figures of lesson 2, 2D: the course's shared drawings (NTW), the recorded runs (CND, 46_js_cn_data.js) and the live box's rules (CNL, 45_js_cn_loss.js).
(function(){
  if(!window.NTW||!window.RD||!window.CND||!window.CNL)return;const $=id=>document.getElementById(id),T=NTW.text,D=CND,B='var(--c1)',O='var(--c2)',G='var(--good)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',BAD='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('cn-strip').innerHTML=NTW.strip({lesson:2});$('cn-place').textContent=NTW.place(2);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const cross=(x,y)=>'<path d="M'+r1(x-7)+' '+r1(y-7)+'l14 14m0 -14l-14 14" stroke="'+BAD+'" stroke-width="3" stroke-linecap="round"/>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the map
  fig('cn-map',W=>{const N=[['laptop','192.168.1.20',"Ana's; the program that asks",1],['home router','192.168.1.1',"Ana's; its way out",0],['middle router','198.51.100.1',W<380?'here the question was lost':'belongs to a provider; here the question was lost',0],['server','203.0.113.10','chat.test, the chat service',1]],h=52,g=30,x=20,w=W-40;let b='',y=2;
    N.forEach(([n,a,s,on],i)=>{b+=rect(x,y,w,h,on?mix(B,18):C,on?B:M,{sw:on?2:1.1})+T(x+12,y+21,n,{fs:14,w:700})+T(x+w-12,y+21,a,{a:'end',fs:12.5,mono:1})+T(x+12,y+40,s,{fs:12.5,fill:M});if(i<3)b+=line(W/2,y+h,W/2,y+h+g,i===1?B:M,i===1?4:1.6)+(i===1?T(W/2+12,y+h+20,(W<380?'long line, 40 ms':'the long line: 40 ms one way'),{fs:12.5,w:600}):'');if(i===2)b+=cross(x+w-18,y+37);y+=h+g});
    return svg(W,y-g+2,b,"Ana's laptop 192.168.1.20, the home router 192.168.1.1, the long line of 40 ms, the middle router 198.51.100.1, where the question was lost, and the server 203.0.113.10")});

  // ---- two connections
  fig('cn-ports',W=>{const lw=Math.min(136,W*.36),rx=W-lw-1,[p,q]=D.ports;let b=rect(1,1,lw,206,mix(B,5),B,{sw:1.6,rx:10})+rect(rx,1,lw,206,mix(B,5),B,{sw:1.6,rx:10})+T(1+lw/2,21,'laptop',{a:'middle',fs:14,w:700})+T(1+lw/2,38,'192.168.1.20',{a:'middle',fs:12,fill:M})+T(rx+lw/2,21,'server',{a:'middle',fs:14,w:700})+T(rx+lw/2,38,'203.0.113.10',{a:'middle',fs:12,fill:M});
    const bx=(x,y,h,t,u,c)=>rect(x+8,y,lw-16,h,mix(c,22),c,{sw:1.6})+T(x+lw/2,y+h/2-3,t,{a:'middle',fs:12.5,w:700})+T(x+lw/2,y+h/2+14,u,{a:'middle',fs:12.5});
    b+=NTW.arrow(1+lw-7,79,rx+7,95,{c:G,w:2.6})+NTW.arrow(1+lw-7,155,rx+7,120,{c:O,w:2.6})+bx(1,54,50,'tab 1','port '+p,G)+bx(1,130,50,'tab 2','port '+q,O)+bx(rx,76,62,'the service','port 443',B)+rect(rx+8,154,lw-16,42,C,L,{d:1})+T(rx+lw/2,172,'another program',{a:'middle',fs:lw<120?11:12,fill:M})+T(rx+lw/2,188,'port 80',{a:'middle',fs:12,fill:M});
    let y=222;[[p,G,'1'],[q,O,'2']].forEach(([n,c,k])=>{b+=rect(1,y,W-2,42,mix(c,10),c,{rx:8})+T(10,y+17,'connection '+k,{fs:12,fill:M})+T(10,y+34,'192.168.1.20 : '+n,{fs:12.5,w:700})+T(W-10,y+34,'203.0.113.10 : 443',{a:'end',fs:12.5,w:700});y+=48});
    return svg(W,y-4,b,'Tab 1: 192.168.1.20 port '+p+' to 203.0.113.10 port 443. Tab 2: 192.168.1.20 port '+q+' to the same address and port')});

  // ---- which bytes, which confirmations
  fig('cn-bytes',W=>{const P=[[1,1448],[1449,2896],[2897,4199]],k=(W-14)/4199,X=n=>4+(n-1)*k,cs=[42,26,14];let b=T(2,14,'the laptop sends',{fs:12.5,w:600});
    P.forEach(([a,z],i)=>{b+=rect(X(a),24,(z-a+1)*k-2,46,mix(G,cs[i]),G,{rx:4})+T((X(a)+X(z))/2,43,'packet '+(i+1),{a:'middle',fs:12.5,w:700})+T((X(a)+X(z))/2,60,NTW.num(a)+' to '+NTW.num(z),{a:'middle',fs:12})});
    b+=T(2,98,'the server confirms',{fs:12.5,w:600});P.forEach(([a,z],i)=>{const y=108+i*36,x=X(z+1)-1;b+=rect(4,y,x-4,24,mix(B,16),B,{rx:4})+line(x,72,x,y+24,B,2,1);const t='"I expect '+NTW.num(z+1)+'"';b+=T(Math.max(12,x-10),y+16.5,t,{a:'end',fs:12.5,w:700})});
    return svg(W,214,b,'Packets with bytes 1 to 1,448, 1,449 to 2,896 and 2,897 to 4,199; confirmations 1,449, 2,897 and 4,200')});

  // ---- the reads
  const cuts=(W,y,name,P,c)=>{const n=P.join('').length,k=(W-4)/n;let x=2,b=T(2,y+12,name,{fs:12.5,w:600});P.forEach(p=>{const w=p.length*k;b+=rect(x+1,y+19,w-3,30,mix(c,24),c,{rx:4,sw:1.6})+T(x+w/2,y+39,p.trim(),{a:'middle',fs:12.5,mono:1});x+=w});return b};
  fig('cn-reads',W=>{const a='What colour ',z='is the sky?';return svg(W,176,cuts(W,0,'two sends',[a,z],G)+cuts(W,62,'read at once: two pieces',[a,z],B)+cuts(W,124,'read 0.3 s later: one piece',[a+z],B),'Two sends are read as two pieces when the reader is quick, and as one piece 0.3 s later')});
  fig('cn-short',W=>{const k=(W-4)/3078,w=1024*k;return svg(W,56,rect(2,2,w-1,32,mix(B,28),B,{rx:4})+T(2+w/2,22,'1,024 read',{a:'middle',fs:12.5,w:700})+rect(2+w+1,2,W-5-w,32,mix(BAD,14),BAD,{rx:4,d:1})+T(2+w+(W-4-w)/2,22,'2,054 not read',{a:'middle',fs:12.5,w:700})+T(2,51,'1,024 = 5 for the line with the length + 1,019',{fs:12,fill:M}),'Of 3,078 bytes the read took 1,024; 2,054 were left')});

  // ---- many packets, one row each, so that every label can be read; times of leaving and arriving at the sides. m: {from, at, text, kind, lost, gap: [text, colour]: a stretch of waiting before it}
  const KC={question:G,connection:B,again:O};
  function rows(W,Q,n,clock){const l=W<420?(clock?62:34):clock?92:70,x1=l,x2=W-l,sl=13;let y=44,b=T(x1,16,'laptop',{a:'middle',fs:13,w:700})+T(x2,16,'server',{a:'middle',fs:13,w:700}),q='',lastFrom=0;
    Q.forEach((m,i)=>{if(i&&m.from!==lastFrom)y+=10;lastFrom=m.from;if(m.gap){if(i<n)q+=rect(x1-5,y-4,10,46,mix(M,45),M,{rx:3})+T(x1+14,y+23,m.gap,{fs:12.5,w:600});y+=54}
      if(i<n){const a=m.from?x2:x1,z=m.from?x1:x2,c=m.lost?BAD:KC[m.kind],f=m.lost?(W<420?.93:.8):1,xe=a+(z-a)*f,s=Math.sign(z-a),cut=m.lost||m.kind==='again';q+=NTW.arrow(a+s*3,y,xe-(m.lost?s*10:s*3),y+sl*f,{c,w:2,dash:cut})+(m.lost?cross(xe,y+sl*f):'')+T((x1+x2)/2,y+sl/2+4,m.text,{a:'middle',fs:12.5,w:i===n-1?700:500,halo:1});
        if(clock)q+=T(m.from?x2+12:x1-12,y+4,Math.round(m.at)+' ms',{a:m.from?'start':'end',fs:12,fill:m.kind==='again'?I:M,w:m.kind==='again'?700:400})}
      y+=25});
    b+=line(x1,26,x1,y+2,M,1.6)+line(x2,26,x2,y+2,M,1.6);return svg(W,y+4,b+q,Q.slice(0,n).map(m=>(clock?Math.round(m.at)+' ms, ':'')+(m.from?'server':'laptop')+': '+m.text+(m.lost?', lost':'')).join('; '))}
  // ---- closing, UDP
  fig('cn-fin',W=>rows(W,[[1,D.good[5][0]-40,'the answer','question'],[0,D.good[7][0],'FIN: I am done','connection'],[1,D.good[8][0]-40,'FIN: so am I','connection'],[0,D.good[9][0],'ACK: heard','connection']].map(([from,at,text,kind])=>({from,at,text,kind})),4,1));
  fig('cn-udpf',W=>rows(W,[1,2,3,4,5].map(n=>({from:0,at:0,text:'piece '+n,kind:'question',lost:n===3})),5));

  // ---- the three animations
  const say=(W,y,t,c)=>{const Q=NTW.wrap(t,W-20,13),h=Q.length*17+11;return {h,b:rect(.5,y,W-1,h,mix(c||B,14),c||B,{rx:7})+Q.map((q,i)=>T(W/2,y+19+i*17,q,{a:'middle',fs:13,w:600})).join('')}};
  const scene=(o,S)=>(W,i)=>{const s=S[i];return '<div class="rd-new">'+NTW.ladder(Object.assign({width:W},o,{upTo:s.n,waits:s.wait||[]}))+'</div>'+(()=>{const q=say(W,0,s.say,s.c);return svg(W,q.h+1,q.b,s.say)})()};
  const up=[{from:0,to:1,at:0,text:'SYN: this is my number 0',kind:'connection'},{from:1,to:0,at:40,text:'SYN, ACK: mine too; I expect 1',kind:'connection'},{from:0,to:1,at:80,text:'ACK: I expect 1',kind:'connection'}];
  const A=scene({who:['laptop','server'],scale:1.1,messages:up.concat([{from:0,to:1,at:80,text:'the question, bytes 1 to 137',kind:'question'}])},[{n:0,say:'neither side has notes'},{n:1,say:'the server knows: somebody wants to talk'},{n:2,say:'the laptop knows: it is heard'},{n:3,say:'the server will know at 120 ms: it is heard too',c:G},{n:4,say:'one trip of waiting, then the question',c:G}]);
  const g=D.lost,t0=g[3][0],t1=g[4][0],t2=g[5][0],t3=g[6][0];
  const BM=[{from:0,to:1,at:0,text:'SYN',kind:'connection'},{from:1,to:0,at:40,text:'SYN, ACK',kind:'connection'},{from:0,to:1,at:t0,text:'bytes 1 to 137',kind:'question',lost:true},{from:0,to:1,at:t1,text:'again: 1 to 137',kind:'again'},{from:1,to:0,at:t2-40,text:'I expect 138',kind:'connection'},{from:1,to:0,at:t3-40,text:'the answer',kind:'answer'}],wt=q=>[{who:0,from:t0+2,to:q,text:'the timer runs',kind:'wait'}];
  const BS=scene({who:['laptop','server'],scale:.42,messages:BM},[{n:2,say:'open at 80 ms'},{n:3,say:'the question is lost, and nobody reports it',c:BAD},{n:3,wait:wt(160),say:'160 ms: a confirmation should be here',c:O},{n:4,wait:wt(t1-2),say:Math.round(t1)+' ms: the time is up, send again',c:O},{n:5,wait:wt(t1-2),say:'confirmed: the timer stops',c:G},{n:6,wait:wt(t1-2),say:'the program gets its answer and has noticed nothing',c:G}]);
  const five=r=>{const F=r.msgs.map(m=>({from:m.from,at:m.at,lost:m.lost,text:m.from===0?(m.again?'again: ':'')+'packet '+m.k:'I expect '+NTW.num(m.n),kind:m.again?'again':m.from===0?'question':'connection'}));const a=F.find(m=>m.kind==='again');if(a&&r.why==='timer')a.gap='the timer runs';return F};
  const CM=five(CNL.run({kind:'data',k:2})),CQ=[[5,'packet 2, bytes 1,001 to 2,000, is lost',BAD],[6,'the first 1,000 bytes are there'],[7,'repeated confirmation 1: something came, but not 1,001',O],[9,'repeated confirmations 2 and 3',O],[10,'84 ms: that was the third; send packet 2 again',O],[11,'the gap is filled: everything before 5,001 is there',G]];
  const CS=(W,i)=>{const [n,t,c]=CQ[i],q=say(W,0,t,c);return '<div class="rd-new">'+rows(W,CM,n,1)+'</div>'+svg(W,q.h+1,q.b,t)};
  const play=(k,n,f,label,ms)=>{const el=$('cn-dr-'+k);if(!el)return;const a=RD.anim({card:'cn-fig-'+k,ctl:'cn-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||4800,label,list:'cn-sx-'+k});RD.onResize(()=>a.redraw(),'t-read')};
  play('a',5,A,'Step of the handshake');play('b',6,BS,'Step of the repair',5200);play('c',6,CS,'Step of the fast repair',5200);

  // ---- the live box
  (function(){const ld=$('cn-ld'),lc=$('cn-lc'),out=$('cn-ls'),el=$('cn-lf');if(!ld)return;let cur={kind:'data',k:5};const N=[1,2,3,4,5];
    ld.innerHTML='<button data-k="0">none</button>'+N.map(k=>'<button data-k="'+k+'">'+k+'</button>').join('');lc.innerHTML=N.map(k=>'<button data-k="'+k+'">'+k+'</button>').join('');
    function go(){[[ld,'data'],[lc,'conf']].forEach(([s,q])=>s.querySelectorAll('button').forEach(b=>{const on=+b.dataset.k===cur.k&&(cur.kind===q||(cur.k===0&&q==='data'));b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)}));
      const r=CNL.run(cur.k?cur:{}),t=r.again===null?null:Math.round(r.again);let s;
      if(!cur.k)s='<b>Nothing is lost, nothing is sent again.</b> The last confirmation is back at '+r.done+' ms.';
      else if(t===null)s='<b>Nothing is sent again.</b> A later confirmation says everything that number '+cur.k+' said.';
      else s='<b>Packet '+r.packet+' is sent again at '+t+' ms.</b> '+(r.why==='repeats'?'Three repeated confirmations showed the gap.':r.why==='few'?'Only '+(r.repeats===1?'one repeated confirmation':'two repeated confirmations')+' came, so the laptop waited until a trip and a quarter, 100 ms, had passed since the packet left.':cur.kind==='conf'?'The bytes had arrived. But no later confirmation follows, so only the timer is left: 280 ms after the last new confirmation. The server throws the second copy away.':'No later packet follows, so no confirmation is repeated, and only the timer is left: 280 ms after the last new confirmation.')+' The laptop has the last confirmation at '+Math.round(r.done)+' ms.';
      out.innerHTML=s;out.classList.toggle('bad',r.why==='timer');el.innerHTML=rows(RD.width(el),five(r),99,1)}
    ld.addEventListener('click',e=>{const b=e.target.closest('button');if(b){cur={kind:'data',k:+b.dataset.k};go()}});lc.addEventListener('click',e=>{const b=e.target.closest('button');if(b){cur={kind:'conf',k:+b.dataset.k};go()}});stat.push(go)})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all,'t-read');RD.onResize(all,'t-read');
})();
