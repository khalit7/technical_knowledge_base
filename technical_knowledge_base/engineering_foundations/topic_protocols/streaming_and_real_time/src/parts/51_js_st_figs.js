// The figures of lesson 13, 2D: the course's shared drawings (NTW) and 40_js_st_data.js (STD, recorded).
(function(){
  if(!window.NTW||!window.RD||!window.STD)return;const $=id=>document.getElementById(id),T=NTW.text,D=STD,B='var(--c1)',O='var(--c2)',G='var(--good)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',Y='var(--c3)',R='var(--bad)',P='var(--c5)',r1=x=>Math.round(x*10)/10;
  $('st-strip').innerHTML=NTW.strip({lesson:13});$('st-place').textContent=NTW.place(13);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,c,r)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||6)+'" fill="'+c+'" stroke="var(--card)" stroke-width="1.5"/>',cross=(x,y,z)=>{z=z||6;return line(x-z,y-z,x+z,y+z,R,3)+line(x-z,y+z,x+z,y-z,R,3)},svg=(W,H,b,l)=>NTW.svg(W,H,b,l.replace(/"/g,'&quot;'));
  const say=(W,y,t,c)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10;return {h,b:rect(.5,y,W-1,h,mix(c||M,14),c||L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const WORDS=['The','sky','is','blue','.'];

  // ---- the computers, from the screen to the model
  fig('st-map',W=>{const N=[["Ana's laptop",'192.168.1.20','asks, and shows the words',O],['resolver','192.0.2.53','finds the address behind a name (lesson 4)',M],["the colleague's proxy (new)",'203.0.113.15','takes the request and hands it to the front proxy',P],['front proxy','203.0.113.10','hands requests to the service behind it',B],['service','10.0.0.11','asks the model and writes the answer',G],['model','10.0.0.12','first word after 200 ms, then one every 50 ms',Y]];let y=1,b='';const at=[];
    N.forEach(([n,a,t,c],i)=>{const ind=i===1?22:0,Q=NTW.wrap(t,W-ind-24,12.5),h=28+Q.length*16;if(i===2)y+=26;at.push([y,h]);b+=rect(1+ind,y,W-2-ind,h,mix(c,i===2?24:i===1?6:12),c,{sw:i===2?2.4:1.4,d:i===1})+T(ind+12,y+18,n,{fs:13,w:700})+T(W-12,y+18,a,{a:'end',fs:12.5})+Q.map((q,k)=>T(ind+12,y+35+k*16,q,{fs:12.5,fill:M})).join('');y+=h+12});
    let l='';[[0,2],[2,3],[3,4],[4,5]].forEach(([p,q])=>{l+=line(10,at[p][0]+at[p][1],10,at[q][0],p?M:B,p?2:3.5)});l+=line(10,at[1][0]+20,23,at[1][0]+20,M,1.6)+T(26,at[2][0]-10,'the long line: 40 ms one way',{fs:12.5,w:600});
    return svg(W,y-10,l+b,'From top to bottom: '+N.map(n=>n[0]+' '+n[1]+', '+n[2]).join('; '))});

  // ---- the puzzle: when the words come
  fig('st-when',W=>{const X=t=>12+t/680*(W-28);let b='';[['before',D.before,G],["with the colleague's proxy",D.after,R]].forEach(([n,V,c],i)=>{const y=14+i*66;b+=T(1,y,n,{fs:13,w:700})+line(12,y+30,W-14,y+30,L,2);if(i)V.forEach((t,k)=>b+=dot(X(t)-0,y+30-(k-2)*7,c,5));else V.forEach(t=>b+=dot(X(t),y+30,c));b+=T(X(V[0])-10,y+34,(i?'all at ':'first at ')+V[0],{a:'end',fs:12.5,w:600,halo:1})});
    [0,200,400,600].forEach(t=>b+=line(X(t),134,X(t),139,M,1.2)+T(X(t),153,t+(t?'':' ms'),{a:t?'middle':'start',fs:12,fill:M}));b+=line(12,134,W-14,134,M,1.2);return svg(W,158,b,'Before: words at '+D.before.join(', ')+' ms. With the new proxy: all at '+D.after[0]+' ms')});

  // ---- the parts
  fig('st-bytes',W=>NTW.bytes({width:W,numbers:false,fields:[{value:'30',name:'length, base 16',bytes:2,kind:'connection',lit:true},{value:'CR LF',name:'line end',bytes:2,kind:'plain'},{value:'id: msg_2/1',name:'12 with its line end',bytes:12,kind:'answer'},{value:'event: piece',name:'13 with its line end',bytes:13,kind:'answer'},{value:'data: {"text": "The"}',name:'22 with its line end',bytes:22,kind:'answer'},{value:'LF',name:'empty line',bytes:1,kind:'answer'},{value:'CR LF',name:'line end',bytes:2,kind:'plain'}],note:'2 + 2 + 48 + 2 = 54 bytes. The 48 in the middle are 12 + 13 + 22 + 1.'}));
  fig('st-last',W=>NTW.bytes({width:W,numbers:false,fields:[{value:'0',name:'length 0',bytes:1,kind:'connection',lit:true},{value:'CR LF',name:'line end',bytes:2,kind:'plain'},{value:'CR LF',name:'empty line',bytes:2,kind:'plain'}]}));

  // ---- animation A: collect until the empty line
  const AL=D.cutA.split('\n'),BL=D.cutB.split('\n');
  const AS=[{read:null,store:[],out:'... no air. There',note:'75 events are printed, the store is empty'},{read:AL,store:AL,out:'... no air. There',note:'no empty line in the store: do nothing'},{read:BL.slice(0,1).concat('(the empty line)'),store:[AL[0],AL[1],AL[2]+BL[0],'(the empty line)'],join:1,out:'... no air. There',note:'the store now holds the whole event'},{read:null,store:[],out:'... no air. There the',note:'empty line found: the event is taken out, its word is printed',ok:1}];
  function sceneA(W,s){const box=(y,t,Q,c,n,o)=>{let b=T(1,y+13,t,{fs:13,w:700})+rect(.5,y+20,W-1,n*17+12,mix(c,o?16:7),c,{rx:8,sw:o?2:1.2,d:!Q.length});(Q.length?Q:['(nothing)']).forEach((q,i)=>b+=T(11,y+38+i*17,NTW.wrap(q.replace(/ /g,'\u00a0'),9999,13)[0],{mono:Q.length&&q[0]!=='(',fs:13,fill:q[0]==='('?M:I}));return b+(o?'<g class="rd-new"></g>':'')};
    let b=box(0,'this read brings',s.read||[],P,3,s.read)+box(98,'the store: rest',s.store,B,4,s.join)+box(216,'on the screen',[s.out],G,1,s.ok);const q=say(W,276,s.note,s.ok||s.join?G:M);return svg(W,276+44,b+q.b,'This read: '+(s.read||['nothing']).join(' / ')+'. Store: '+(s.store.join(' / ')||'empty')+'. Screen: '+s.out)}

  // ---- deltas add up
  fig('st-delta',W=>{const xs=Math.min(150,W*.4),Q=['The',' sky',' is',' blue','.'];let b=T(1,14,'the event',{fs:13,w:700})+T(xs+34,14,'the text so far',{fs:13,w:700}),a='';Q.concat(null).forEach((q,i)=>{const y=24+i*38,e=q===null;if(!e)a+=q;b+=rect(.5,y,xs,28,mix(e?G:Y,e?30:16),e?G:Y,{sw:e?2:1.2})+T(10,y+18.5,e?'done: 5 pieces':'piece: "'+q.replace(' ','\u00a0')+'"',{fs:13,w:600})+NTW.arrow(xs+5,y+14,xs+28,y+14,{c:M,w:1.8})+T(xs+36,y+18.5,e?'complete':a,{fs:13.5,w:e?700:500,fill:e?G:I})});return svg(W,24+6*38,b,'The events piece The, sky, is, blue and full stop add up to: The sky is blue. The done event says that five pieces were sent')});

  // ---- animation B: the proxy that collects
  const BS=[{t:0,n:0,a:0,note:'the question passes at once'},{t:240,n:1,a:0,note:'the first word goes into the buffer'},{t:390,n:4,a:0,note:'four words wait; the screen is empty'},{t:440,n:5,e:1,a:0,note:'the end is here: pass everything on'},{t:480,n:0,a:5,note:'five words at once, no later than the last would have come'}];
  function sceneB(W,s){const chips=(x,y,w,n,c)=>{const cw=(w-16-4*4)/5;let b='';for(let i=0;i<5;i++)b+=rect(x+8+i*(cw+4),y,cw,28,i<n?mix(c,34):'none',i<n?c:L,{rx:5,d:i>=n,c:i<n?'rd-new':''})+(i<n?T(x+8+i*(cw+4)+cw/2,y+18.5,WORDS[i],{a:'middle',fs:W<340?12:13,w:600}):'');return b};
    const st=[['model and service','one word every 50 ms',s.t<240?0:s.n||5,Y],["the colleague's proxy: its buffer",'',s.n,P],["Ana's screen",'',s.a,G]];let b=T(1,15,'time: '+s.t+' ms',{fs:14,w:700});
    st.forEach(([n,t,k,c],i)=>{const y=28+i*92;b+=rect(.5,y,W-1,66,mix(c,8),c,{rx:9,sw:i===1?2:1.3})+T(10,y+19,n,{fs:13,w:700})+chips(0,y+28,W,k,c)});
    const go=s.t===0?null:s.a?[1,2]:[0,1];b+=s.t===0?NTW.arrow(W/2,28+184-2,W/2,28+158+2,{c:B,w:2.4})+T(W/2+12,205,'the question',{fs:12.5,w:600})+NTW.arrow(W/2,28+92-2,W/2,28+66+2,{c:B,w:2.4}):NTW.arrow(W/2,28+go[0]*92+68,W/2,28+go[1]*92-2,{c:s.a?G:Y,w:2.4})+T(W/2+12,28+go[0]*92+84,s.a?'all together':s.e?'the last word, and the end':'word by word',{fs:12.5,w:600});
    const q=say(W,288,s.note,s.a?G:M);return svg(W,288+44,b+q.b,'At '+s.t+' ms: '+s.n+' words in the buffer, '+s.a+' on the screen. '+s.note)}
  const play=(k,Q,f,label,ms)=>{const el=$('st-dr-'+k);if(!el)return;const a=RD.anim({card:'st-fig-'+k,ctl:'st-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i])},ms:ms||5200,label,list:'st-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',AS,sceneA,'Step of the reader');play('b',BS,sceneB,'Step of the proxy');

  // ---- four endings
  fig('st-ends',W=>{const Q=[['nothing broke',['The','sky','...','done','0'],'finished',G],['A: the model breaks off',['The','sky','error','0'],'a fragment, and the service says so',R],['B: the service dies',['The','sky','cut'],'a fragment, and HTTP notices: no 0',R],["C: the same, colleague's proxy",['The','sky','0'],'a fragment, and nobody says so',R]],cw=Math.min(64,(W-10-4*6)/5);let b='';Q.forEach(([n,X,t,c],i)=>{const y=i*92;b+=T(1,y+14,n,{fs:13,w:700});X.forEach((w,k)=>{const x=1+k*(cw+6),sp={done:G,error:R,0:B}[w];if(w==='cut'){b+=cross(x+14,y+38,8);return}b+=rect(x,y+24,cw,28,sp?mix(sp,34):mix(Y,18),sp||Y,{rx:5,sw:sp?2:1.2})+T(x+cw/2,y+42.5,w,{a:'middle',fs:13,w:sp?700:500})});b+=T(1,y+70,t,{fs:12.5,w:600,fill:c})});return svg(W,92*4-14,b,Q.map(q=>q[0]+': '+q[1].join(', ')+': '+q[2]).join('; '))});

  // ---- case C: from the service, which stops, down to Ana, who is told that all is well
  fig('st-chain',W=>{const N=[['service','1. It stops. The 0 was never sent.',G,1],['front proxy','2. It misses the 0, and writes that into its own log.',B],["the colleague's proxy",'5. It takes the closed connection for the normal end.',P],["Ana's laptop",'Two words, a proper 0, status 200: no error.',O]],
      E=[['HTTP/1.1: parts with lengths','closed, and the 0 is missing',R],['HTTP/1.0: no parts, so no 0','3. Nothing can be missing here. 4. Closed.',R],['HTTP/1.1: parts with lengths','the two words, and then a proper 0',G]];let y=1,b='';
    N.forEach(([n,t,c,dead],i)=>{const Q=NTW.wrap(t,W-26,13),h=30+Q.length*17;b+=rect(1,y,W-2,h,mix(c,12),c,{sw:i===2?2.2:1.4,d:dead})+T(12,y+19,n,{fs:13,w:700})+(dead?cross(W-20,y+15,6):'')+Q.map((q,k)=>T(12,y+38+k*17,q,{fs:13})).join('');y+=h;
      if(E[i]){const [u,v,k]=E[i],A=NTW.wrap(u,W-56,12.5),V=NTW.wrap(v,W-56,12.5),g=(A.length+V.length)*17+16;b+=NTW.arrow(22,y+3,22,y+g-3,{c:k,w:2.6});[...A.map(q=>[q,M,500]),...V.map(q=>[q,k,700])].forEach(([q,f,w],j)=>b+=T(42,y+20+j*17,q,{fs:12.5,w,fill:f}));y+=g}});
    return svg(W,y+2,b,'From the service to Ana: '+N.map((n,i)=>n[0]+': '+n[1]+(E[i]?' Then, '+E[i][0]+': '+E[i][1]:'')).join('. '))});

  // ---- the proxy's clock during 90 s of thinking
  fig('st-quiet-fig',W=>{const x0=34,X=t=>x0+t/95*(W-x0-8);let b='';[['nothing is sent',[],60],['a comment every 15 s',D.signs,D.word]].forEach(([n,S0,end],i)=>{const y0=i*186,Yy=v=>y0+132-v/66*96;b+=T(1,y0+14,n,{fs:13,w:700})+line(x0,Yy(60),W-8,Yy(60),R,1.4,1)+T(W-8,Yy(60)-6,'limit: 60 s',{a:'end',fs:12,w:600,fill:R})+line(x0,Yy(0),W-8,Yy(0),M,1.3)+T(x0-6,Yy(60)+4,'60',{a:'end',fs:12,fill:M})+T(x0-6,Yy(0)+4,'0',{a:'end',fs:12,fill:M});
      let p=0;S0.concat(end).forEach(t=>{b+=line(X(p),Yy(0),X(t),Yy(t-p),B,2.4)+line(X(t),Yy(t-p),X(t),Yy(0),B,1.2,1);p=t});if(i)S0.forEach(t=>b+=dot(X(t),Yy(0),P,5));if(i)b+=dot(X(end),Yy(0),G,6);else b+=cross(X(60),Yy(60),7)+T(X(60)+10,Yy(60)+24,'closed',{fs:12.5,w:700,fill:R});
      [0,30,60,90].forEach(t=>b+=T(X(t),y0+152,t+(t?' s':''),{a:'middle',fs:12,fill:M}));if(i)b+=T(X(end),y0+170,'the first word',{a:'end',fs:12.5,w:600,fill:G})});return svg(W,362,b,'Without comments the clock reaches 60 s and the connection is closed. With comments at '+D.signs.join(', ')+' s it never passes about 15 s, and the first word comes at '+D.word+' s')});

  // ---- resume
  fig('st-go-fig',W=>{const x=1,cw=(W-2-4*6)/5,X=i=>x+i*(cw+6);let b=T(1,14,'kept by the service, message msg_1',{fs:13,w:700});WORDS.forEach((w,i)=>{b+=rect(X(i),24,cw,46,mix(Y,i<2?12:36),Y,{sw:i<2?1.1:2})+T(X(i)+cw/2,43,'event '+(i+1),{a:'middle',fs:12,fill:M})+T(X(i)+cw/2,61,w,{a:'middle',fs:13.5,w:700})});
    b+=T(1,104,'first connection',{fs:13,w:700});[0,1].forEach(i=>b+=rect(X(i),114,cw,30,mix(B,26),B)+T(X(i)+cw/2,133.5,WORDS[i],{a:'middle',fs:13.5,w:600}));b+=cross(X(2)+12,129,8)+T(X(2)+28,133.5,'cut',{fs:12.5,w:700,fill:R});
    b+=T(1,176,'second connection: "I have up to msg_1/2"',{fs:13,w:700});[2,3,4].forEach(i=>b+=rect(X(i),186,cw,30,mix(G,30),G)+T(X(i)+cw/2,205.5,WORDS[i],{a:'middle',fs:13.5,w:600}));b+=NTW.arrow(X(1)+cw/2,201,X(2)-4,201,{c:G,w:2.2});return svg(W,222,b,'The service kept events 1 to 5. The first connection brought 1 and 2 and was cut. The second, asking for everything after msg_1/2, brought 3, 4 and 5')});

  // ---- stop
  fig('st-stop-fig',W=>{const per=20,g=2,cw=(W-2-(per-1)*g)/per,row=(y,n,f)=>{let b='';for(let i=0;i<n;i++)b+=rect(1+(i%per)*(cw+g),y+Math.floor(i/per)*18,cw,14,f(i)[0],f(i)[1],{rx:2});return b};let b=T(1,14,'reached Ana: 11 words',{fs:13,w:700})+row(24,11,()=>[mix(G,40),G]);b+=T(1,72,'written, if the service stops the model: 14',{fs:13,w:700})+row(82,14,i=>i<11?[mix(Y,34),Y]:[mix(P,60),P]);b+=T(1,130,'written, if it does nothing: 40',{fs:13,w:700})+row(140,40,i=>i<11?[mix(Y,34),Y]:[mix(R,34),R]);
    const k=[[Y,'read'],[P,'on the way when she left'],[R,'for nobody']];let x=1,y=196;k.forEach(([c,t])=>{const w=NTW.textWidth(t,12.5)*1.08+26;if(x+w>W){x=1;y+=20}b+=rect(x,y-10,12,12,mix(c,36),c,{rx:2})+T(x+17,y,t,{fs:12.5});x+=w+6});return svg(W,y+8,b,'11 words reached Ana. The model had written 14 when the service noticed. If the service does nothing, the model writes all 40')});

  // ---- the live box: cut the recorded bytes, and let both readers read
  (function(){const tx=$('st-txt'),rs=$('st-res');if(!tx)return;const A=D.box,cuts=new Set();
    const wrong=RS=>{const got=[];for(const p of RS)for(const l of p.split('\n'))if(l.startsWith('data: ')){try{const v=JSON.parse(l.slice(6)).text;got.push(v===undefined?'':v)}catch(e){got.push('ERROR');return got}}return got};   // ask_wrong.py
    const fields=ev=>{const f={};for(const l of ev.split('\n')){const k=l.indexOf(':'),n=k<0?l:l.slice(0,k);let v=k<0?'':l.slice(k+1).replace(/^ /,'');if(!n)continue;if(n==='data'&&'data' in f)v=f.data+'\n'+v;f[n]=v}return f};   // sse.py
    const right=RS=>{const got=[];let rest='';for(const p of RS){rest=(rest+p).replace(/\r\n/g,'\n');let i;while((i=rest.indexOf('\n\n'))>=0){const ev=rest.slice(0,i);rest=rest.slice(i+2);const f=fields(ev);if('data' in f){const v=JSON.parse(f.data).text;got.push(v===undefined?'':v)}}}return got};   // ask_right.py
    const reads=c=>{const q=[0,...[...c].sort((a,b)=>a-b),A.length];return q.slice(1).map((e,i)=>A.slice(q[i],e))};window.ST_BOX={wrong:c=>wrong(reads(c)),right:c=>right(reads(c)),n:A.length};
    tx.innerHTML=[...A].map((c,i)=>'<button data-i="'+i+'" tabindex="-1"'+(c==='\n'?' class="nl" aria-label="line end">&#8629;</button><br>':'>'+RD.esc(c)+'</button>')).join('');
    const nm=v=>v==='ERROR'?'<b style="color:var(--bad)">JSONDecodeError</b>':v===''?'the done event':'the word <code>'+RD.esc(JSON.stringify(v))+'</code>';
    function show(){tx.querySelectorAll('button').forEach(b=>b.classList.toggle('cut',cuts.has(+b.dataset.i)));const Q=reads(cuts),w=wrong(Q),r=right(Q),bad=w.includes('ERROR'),same=JSON.stringify(w)===JSON.stringify(r),k=r.length-w.length,one=(t,g,ok,s)=>'<div class="'+(ok?'ok':'no')+'"><b>'+t+'</b>'+g.map(nm).join('<br>')+'<br><span class="small mute">'+s+'</span></div>';
      rs.innerHTML='<p class="small">'+(Q.length===1?'No cut: one read of '+A.length+' bytes.':Q.length+' reads: '+Q.map(q=>q.length).join(' + ')+' bytes.')+'</p><div class="st-two">'+one("Ben's program",w,same,same?'all three':bad?'crashed':k===1?'one event lost, no error':k+' events lost, no error')+one('The right program',r,true,'all three')+'</div>'}
    tx.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.dataset.i==='0')return;const i=+b.dataset.i;cuts.has(i)?cuts.delete(i):cuts.add(i);show()});
    $('st-pre').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;cuts.clear();if(b.dataset.c)cuts.add(+b.dataset.c);show()});cuts.add(34);show()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
