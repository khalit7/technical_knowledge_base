// The figures of lesson 3, 2D: the course's shared strip and text helpers (OSW) and 40_js_fp_data.js (FPD, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.FPD)return;const $=id=>document.getElementById(id),T=OSW.text,D=FPD,P='var(--c1)',W0='var(--c5)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',H='var(--c3)',r1=x=>Math.round(x*10)/10;
  $('fp-strip').innerHTML=OSW.strip({lesson:3});$('fp-place').textContent=OSW.place(3);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4}),neu=s=>'<g class="rd-new">'+s+'</g>';
  const mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o));
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // a process as a box: name, one line of text, and its numbers as chips [[number, colour, dashed, small text]]
  const proc=(x,y,w,h,n,say,c,o)=>{o=o||{};return rect(x,y,w,h,o.gone?'none':mix(c,14),o.gone?M:c,{sw:1.6,d:o.gone})+mid(x+w/2,y+19,n,{fs:13,w:700,fill:o.gone?M:undefined})+(say?mid(x+w/2,y+36,say,{fill:M}):'')};
  const chip=(x,y,w,n,c,o)=>{o=o||{};return rect(x,y,w,24,o.d?'none':mix(c,o.lit?40:16),o.d?M:c,{rx:5,sw:o.lit?2.2:1.2,d:o.d})+mid(x+w/2,y+16.5,n,{w:o.d?400:700,fs:12.5,fill:o.d?M:undefined})};

  // ---- hero: an empty pipe
  fig('fp-hero',W=>{const w=(W-24)/2,m=W/2;let b=proc(1,1,w,66,'worker 0','',W0,{gone:1})+mid(1+w/2,38,'has written',{fill:M})+mid(1+w/2,54,'and has ended',{fill:M})+proc(W-w-1,1,w,66,'trainer','',P)+mid(W-1-w/2,38,'reads again',{})+mid(W-1-w/2,54,'and sleeps',{w:700});
    b+=line(1+w/2,69,1+w/2,118,M,2,true)+rect(1,120,W-2,50,mix(K,14),K,{sw:1.6})+mid(m,141,'the pipe',{fs:13,w:700})+mid(m,159,'empty: 0 bytes')+arr(W-1-w/2,118,W-1-w/2,70,K);
    return svg(W,176,b,'Worker 0 has ended; the pipe is empty; the trainer reads again and sleeps')});

  // ---- one table, twice
  fig('fp-table',W=>{const w=(W-20)/2,N=[['0','keyboard'],['1','screen'],['2','screen']],A=N.concat([['3','rows.txt'],['4','rows.txt']]),B=N.concat([['3','/dev/null'],['4','rows.txt']]);let b='';
    [['f and g are open',A],['f closed, h opened',B]].forEach(([t,L0],i)=>{const x=i?W-w-1:1;b+=mid(x+w/2,15,t,{fs:13,w:700});L0.forEach(([n,s],k)=>{const y=25+k*34,hot=i&&k===3;b+=rect(x,y,w,30,hot?'var(--hl)':mix(k<3?M:P,10),hot?K:k<3?M:P,{rx:5,sw:hot?2.2:1})+T(x+11,y+20,n,{w:700,fs:14})+line(x+28,y+15,x+40,y+15,M,1.6)+T(x+46,y+20,s,{fs:12.5})})});
    b+=mid(W/2,214,'0 input, 1 output, 2 errors: from the shell',{fill:M});
    return svg(W,222,b,'Table of the process: 0 keyboard, 1 and 2 screen, 3 and 4 rows.txt; after the close and the next open, 3 leads to /dev/null')});

  // ---- stepper A: one position
  const dA=i=>{const el=$('fp-dr-a'),W=RD.width(el),w=(W-20)/2,xt=W-w-1,on=k=>i>=k;let b='';const c3=xt+w*.27,c4=xt+w*.73,cw=1+w/2,xa=1+w/2,xb=xt+w/2;
    b+=proc(xt,1,w,74,'trainer','',P)+chip(c3-20,38,40,'3',P,{lit:i===3||i===0});if(on(4))b+=neu(chip(c4-20,38,40,'4',P,{lit:1}));
    if(on(1))b+=(i===1?neu:s=>s)(proc(1,1,w,74,'worker 0','',W0)+chip(cw-20,38,40,'3',W0,{lit:i===2}));
    const p=[0,0,6,12,12][i],op=(x,pos,lit)=>rect(x,130,w,52,mix(K,lit?34:14),K,{sw:lit?2.4:1.4})+mid(x+w/2,150,'open file',{w:700,fs:13})+mid(x+w/2,170,'position '+pos,{fs:13});
    b+=op(1,p,i===2||i===3||i===0);if(on(4))b+=neu(op(xt,6,1)+arr(c4,64,c4,128,P));
    b+=arr(c3,64,Math.min(1+w-14,c3),128,P);if(on(1))b+=arr(cw,64,cw,128,W0);
    // the file: 18 bytes
    const X=q=>8+q*(W-16)/18,y=222;b+=mid(W/2,204,'rows.txt: 18 bytes',{fill:M});['row 0','row 1','row 2'].forEach((s,k)=>{const lit=(i===2&&k===0)||(i===3&&k===1)||(i===4&&k===0);b+=rect(X(k*6),y,X(6)-X(0),30,lit?'var(--hl)':C,lit?K:M,{rx:3,sw:lit?2.2:1})+mid((X(k*6)+X(k*6+6))/2,y+20,s,{w:lit?700:400,fs:13})});
    const tri=(q,c)=>'<polygon points="'+r1(X(q)-6)+',266 '+r1(X(q)+6)+',266 '+r1(X(q))+',255" fill="'+c+'"/>';b+=tri(p,K)+T(X(p)+(p?0:-6),281,String(p),{a:p?'middle':'',w:700});if(on(4))b+=tri(6,K)+mid(X(6),281,'6',{w:700});
    el.innerHTML=svg(W,286,b,['The trainer opens rows.txt: number 3, position 0','After fork worker 0 has a 3 too, for the same open file, position 0','Worker 0 reads row 0: position 6','The trainer reads row 1: position 12','The trainer opens again: number 4, a new open file; it reads row 0, position 6; the first stays at 12'][i])};
  const aA=RD.anim({card:'fp-fig-a',ctl:'fp-ctl-a',n:5,draw:dA,ms:4200,label:'Step of the shared position',list:'fp-sx-a'});

  // ---- redirection: pick a command
  const RC=[{s:[],one:0,two:0,say:'No redirection: both lead to the screen, as the shell left them.'},{s:['> log.txt: 1 goes to the file'],one:1,two:0,say:'Only 1 was changed. Errors still come to the screen.'},{s:['> log.txt: 1 goes to the file','2>&1: 2 goes where 1 leads, the file'],one:1,two:1,say:'Both lead to the same open file, so they share one position and do not overwrite each other.'},{s:['2>&1: 2 goes where 1 leads, the screen','> log.txt: 1 goes to the file'],one:1,two:0,bad:1,say:'2 was sent to the screen, where it was already. Then 1 moved away, and 2 did not follow. The errors are not in the log.'}];
  function pick(){const q=RC[+$('fp-cmd').value],el=$('fp-rd'),W=RD.width(el),w=Math.min(150,W*.4),xr=W-w-1,ty=k=>k?96:14;let b=rect(1,1,w,136,mix(P,12),P,{sw:1.6})+mid(1+w/2,20,'the program',{fs:13,w:700});
    [['1 output',34],['2 errors',84]].forEach(([s,y])=>{b+=rect(9,y,w-16,34,C,P,{rx:5})+mid(1+w/2,y+22,s,{w:700,fs:13})});['screen','log.txt'].forEach((s,k)=>{const off=k&&!q.one;b+=rect(xr,ty(k),w,40,off?'none':mix(k?K:M,16),off?M:k?K:M,{d:off,sw:1.4})+mid(xr+w/2,ty(k)+25,off?'(not made)':s,{fs:13,w:700,fill:off?M:undefined})});
    b+=arr(w,51,xr-3,ty(q.one)+(q.one?13:15),P,3)+arr(w,101,xr-3,ty(q.two)+(q.two?28:30),R,3);
    q.s.forEach((s,k)=>{b+=T(2,164+k*20,(k+1)+'. '+s,{fs:13})});if(!q.s.length)b+=T(2,164,'nothing to do',{fs:13,fill:M});
    el.innerHTML=svg(W,190,b,'1 leads to '+(q.one?'log.txt':'the screen')+', 2 leads to '+(q.two?'log.txt':'the screen'));$('fp-say').textContent=q.say;$('fp-say').classList.toggle('bad',!!q.bad)}
  $('fp-cmd').addEventListener('change',pick);stat.push(pick);

  // ---- stepper B: the pipe fills
  const SB=[{t:0,q:[1,2,3,4],w:'has written 4 batches',r:'training step'},{t:0,q:[1,2,3,4],w:'sleeps',h:5,r:'training step'},{t:1,q:[2,3,4],w:'is woken',h:5,r:'takes batch 1',o:1},{t:1,q:[2,3,4,5],w:'sleeps',h:6,r:'training step'},{t:3,q:[4,5,6,7],w:'done',r:'took batches 2 and 3'},{t:7,q:[],w:'done',r:'took batches 4 to 7'}];
  const dB=i=>{const s=SB[i],el=$('fp-dr-b'),W=RD.width(el),x0=9,sw=(W-18)/4,m=W/2;let b=T(1,14,'second '+s.t,{fs:14,w:700});
    b+=rect(1,24,W-2,46,mix(W0,s.w==='sleeps'?6:16),W0,{sw:1.6,d:s.w==='sleeps'})+T(12,51,'worker 0: '+s.w,{fs:13,w:700});if(s.h)b+=rect(W-92,33,82,28,mix(W0,40),W0,{rx:5})+mid(W-51,51,'batch '+s.h,{w:700});
    b+=rect(1,104,W-2,72,mix(K,12),K,{sw:1.8})+T(9,121,'the pipe: '+OSW.num(s.q.length*16384)+' of 65,536 bytes',{w:700,fs:12.5});
    for(let k=0;k<4;k++){const v=s.q[k],y=130;b+=v?((i===3&&v===5)?neu:z=>z)(rect(x0+k*sw+2,y,sw-4,36,mix(W0,40),W0,{rx:5})+mid(x0+(k+.5)*sw,y+23,(sw>76?'batch ':'')+v,{w:700,fs:13})):rect(x0+k*sw+2,y,sw-4,36,'none',M,{rx:5,d:1})}
    if(i===0||i===3)b+=arr(m,72,m,102,W0,3);if(i===1){b+=line(m-9,78,m+9,96,R,3)+line(m-9,96,m+9,78,R,3)+T(m+18,92,'no room',{w:700})}
    if(i===2||i>=4)b+=arr(m,178,m,208,P,3);
    b+=rect(1,210,W-2,46,mix(P,16),P,{sw:1.6})+T(12,237,'trainer: '+s.r,{fs:13,w:700});if(s.o)b+=rect(W-92,219,82,28,mix(W0,40),W0,{rx:5})+mid(W-51,237,'batch '+s.o,{w:700});
    el.innerHTML=svg(W,260,b,'Second '+s.t+': worker 0 '+s.w+'; the pipe holds '+(s.q.length?'batches '+s.q.join(', '):'nothing')+'; trainer: '+s.r)};
  const aB=RD.anim({card:'fp-fig-b',ctl:'fp-ctl-b',n:6,draw:dB,ms:4000,label:'Step of the pipe',list:'fp-sx-b'});

  // ---- stepper C: who holds the writing end
  const SC=[{t:[1,1],w:null,q:'empty',n:1,ts:'runs'},{t:[1,1],w:[1,1],q:'empty',n:2,ts:'runs'},{t:[1,1],w:[0,0],q:'14 bytes',n:1,ts:'waits for worker 0'},{t:[1,1],w:[0,0],q:'empty',n:1,ts:'sleeps for ever',bad:1},{t:[1,0],w:[0,0],q:'empty',n:0,ts:'reads b"": the end',ok:1}];
  const dC=i=>{const s=SC[i],el=$('fp-dr-c'),W=RD.width(el),w=(W-20)/2,xw=W-w-1,m=W/2;let b='';
    const box=(x,n,say,c,v,gone)=>{const cx=[x+w*.28,x+w*.72];let q=proc(x,1,w,102,n,say,c,{gone:gone});['3 read','4 write'].forEach((t,k)=>{const wide=w*.42;if(!gone)q+=chip(cx[k]-wide/2,52,wide,t,k?R:c,{d:!v[k],lit:k&&v[k]})+(v[k]?arr(cx[k],k?78:138,cx[k],k?138:78,k?R:c,2.4):mid(cx[k],94,'closed',{fill:M}))});return q};
    b+=box(1,'trainer',s.ts,P,s.t);if(s.w)b+=(i===1?neu:z=>z)(box(xw,'worker 0',i===1?'the copy':'has ended',W0,s.w,i>1));
    b+=rect(1,140,W-2,44,mix(K,14),K,{sw:1.6})+mid(m,167,'the pipe: '+s.q,{fs:13,w:700});
    b+=rect(1,198,W-2,40,s.ok?mix(G,20):s.bad?mix(R,18):C,s.ok?G:s.bad?R:L,{sw:1.6})+mid(m,223,'open writing ends: '+s.n+(s.bad?', the trainer\'s own':s.ok?': the end':''),{fs:14,w:700});
    el.innerHTML=svg(W,242,b,'Trainer '+s.ts+'; pipe: '+s.q+'; open writing ends: '+s.n)};
  const aC=RD.anim({card:'fp-fig-c',ctl:'fp-ctl-c',n:5,draw:dC,ms:4400,label:'Step of the end of a pipe',list:'fp-sx-c'});

  // ---- ls | wc
  fig('fp-lswc',W=>{const w=(W-20)/2,xw=W-w-1,m=W/2,A=1+w/2,B=xw+w/2;let b=rect(1,1,W-2,48,mix(P,14),P,{sw:1.6})+mid(m,20,'the parent (python3, or a shell)',{fs:13,w:700})+mid(m,38,'closed 3 and 4 by hand; waits',{fill:M});
    b+=arr(A,51,A,80,M,1.8)+arr(B,51,B,80,M,1.8);[[1,'ls',W0,['0 keyboard','1 writing end','2 screen','3, 4 closed by exec'],1],[xw,'wc -l',H,['0 reading end','1 screen','2 screen','3, 4 closed by exec'],0]].forEach(([x,n,c,L0,hot])=>{b+=rect(x,82,w,144,mix(c,14),c,{sw:1.6})+mid(x+w/2,101,n,{fs:14,w:700});L0.forEach((s,k)=>{b+=rect(x+8,109+k*28,w-16,24,k===3?'none':k===hot?mix(K,34):C,k===hot?K:k===3?M:L,{rx:5,sw:k===hot?2:1,d:k===3})+T(x+15,126+k*28,s,{w:k===hot?700:400,fill:k===3?M:undefined})})});
    b+=arr(A,228,A,260,K,3)+arr(B,260,B,228,K,3)+rect(1,262,W-2,44,mix(K,14),K,{sw:1.6})+mid(m,289,'the pipe',{fs:13,w:700});
    return svg(W,310,b,'The parent has closed both ends; number 1 of ls leads into the pipe, number 0 of wc to its other end')});

  // ---- the leak, counted
  fig('fp-leak',W=>{const x0=46,y0=212,X=t=>x0+(W-x0-12)*t/12,Y=n=>y0-n*(y0-24)/1100;let b='';[0,500,1000].forEach(n=>{b+=line(x0,Y(n),W-12,Y(n),L)+T(x0-6,Y(n)+4,OSW.num(n),{a:'end',fill:M})});[1,3,5,7,9,11].forEach(t=>{b+=mid(X(t),y0+18,String(t),{fill:M})});b+=T(W-12,y0+36,'seconds after the start',{a:'end',fill:M});
    b+=line(x0,Y(1024),W-12,Y(1024),R,2.4)+T(x0+6,Y(1024)+17,'limit 1,024',{w:700,fill:R});const p=[1,3,5].map((t,i)=>[X(t),Y(D.count[i]),D.count[i]]);b+=line(p[0][0],p[0][1],p[2][0],p[2][1],K,2.6)+line(p[2][0],p[2][1],X(D.reach-.5),Y(1024),K,2,true);p.forEach(([x,y,n])=>{b+='<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="4.5" fill="'+K+'"/>'+T(x+9,y+14,n,{w:700})});
    b+=line(X(1),Y(3),X(5),Y(3),G,2.6);[1,3,5].forEach(t=>{b+='<circle cx="'+r1(X(t))+'" cy="'+r1(Y(3))+'" r="4.5" fill="'+G+'"/>'});b+=T(X(5)+9,Y(3)-7,'with "with": 3, 3, 3',{w:700,fill:G});
    return svg(W,y0+42,b,'Numbers in use after 1, 3 and 5 seconds: '+D.count.join(', ')+' and rising to the limit 1,024; with the with statement 3, 3, 3')});

  // ---- two ways for 38.5 MB
  fig('fp-ways',W=>{const w=Math.min(118,W*.29),xr=W-w-1,m=W/2;let b=T(1,14,'through a pipe',{fs:13,w:700});
    const two=(y,h)=>rect(1,y,w,h,mix(W0,14),W0,{sw:1.6})+mid(1+w/2,y+19,'worker 0',{w:700,fs:13})+rect(xr,y,w,h,mix(P,14),P,{sw:1.6})+mid(xr+w/2,y+19,'trainer',{w:700,fs:13});
    const kw=W-2*w-66,kx=w+33;b+=two(24,66)+rect(10,52,w-18,26,mix(W0,44),W0,{rx:4})+mid(1+w/2,69,'38.5 MB',{w:700})+rect(xr+9,52,w-18,26,mix(W0,44),W0,{rx:4})+mid(xr+w/2,69,'38.5 MB',{w:700})+rect(kx,24,kw,66,mix(K,16),K,{sw:1.6})+mid(m,49,'kernel',{w:700,fs:13})+mid(m,69,'65,536',{})+arr(w+3,65,kx-3,65,K,3)+arr(kx+kw+2,65,xr-3,65,K,3)+mid(w+17,54,'1',{w:700})+mid(xr-17,54,'2',{w:700})+mid(m,112,'588 fillings, 2 copies of every byte');
    b+=line(1,130,W-1,130,L)+T(1,153,'through shared memory',{fs:13,w:700})+two(163,40)+arr(w+4,183,xr-3,183,K,2)+mid(m,177,'"ready", 365 bytes',{w:600,fs:W<400?11.5:12.5});
    b+=arr(1+w/2,205,1+w/2,236,W0,2.6)+arr(xr+w/2,236,xr+w/2,205,P,2.6)+rect(1,238,W-2,40,mix(W0,44),W0,{sw:1.6})+mid(m,263,'one piece of memory: 38.5 MB',{w:700,fs:13})+mid(m,298,'no copy at the handover');
    return svg(W,304,b,'Through a pipe: 588 fillings and two copies of every byte. Through shared memory: one piece of memory seen by both, and a message of 365 bytes')});

  // ---- stepper D: the way of a batch
  const dD=i=>{const el=$('fp-dr-d'),W=RD.width(el),w=(W-20)/2,xt=W-w-1,A=1+w/2,B=xt+w/2,m=W/2,on=k=>i>=k;let b='';
    const ws=['makes shared memory','fills it','writes a message','passes the open file','done'][i],ts=['trains','trains','reads the message','gets a new line','sees the batch'][i];
    b+=rect(1,1,w,72,mix(W0,i<4?26:10),W0,{sw:i<4?2.4:1.2})+mid(A,20,'worker 0',{fs:13,w:700})+mid(A,37,ws)+chip(A-24,41,48,'6',W0,{lit:i===0||i===3});
    b+=rect(xt,1,w,72,mix(P,i>1?26:10),P,{sw:i>1?2.4:1.2})+mid(B,20,'trainer',{fs:13,w:700})+mid(B,37,ts)+(on(3)?(i===3?neu:z=>z)(chip(B-24,41,48,'5',P,{lit:1})):'');
    const row=(y,t,lit,s)=>rect(13,y,W-26,34,lit?mix(K,30):'none',lit?K:L,{sw:lit?2:1})+T(22,y+22,t,{w:700,fill:lit?undefined:M})+(s?T(W-22,y+22,s,{a:'end',w:600}):'');
    b+=row(98,'pipe',i===2,i===2?'message: 365 bytes':'')+row(140,'Unix socket',i===3,i===3?'the open file':'');
    if(i===2)b+=arr(A*.45,75,A*.45,96,K,3)+arr(B+w*.36,96,B+w*.36,75,K,3);if(i===3)b+=arr(A*.45,75,A*.45,138,K,2.6)+arr(B+w*.36,138,B+w*.36,75,K,2.6);
    const y=214;b+=rect(1,y,W-2,62,mix(K,12),K,{sw:1.6})+mid(m,y+18,'shared memory, no name any more',{w:700,fs:12.5});const n=16,cw=(W-24)/n;for(let k=0;k<n;k++)b+=rect(12+k*cw+1,y+27,cw-2,24,on(1)?mix(W0,48):'none',on(1)?W0:M,{rx:3,d:!on(1)});
    b+=line(6,75,6,y-2,W0,2.2)+(on(4)?neu(line(W-6,75,W-6,y-2,P,2.2)):'');
    el.innerHTML=svg(W,282,b,['Worker 0 makes shared memory and deletes its name','Worker 0 fills it with 64 pictures','Worker 0 writes a message of 365 bytes into the pipe','The kernel enters the open file into the trainer\'s table','The trainer sees the same memory'][i])};
  const aD=RD.anim({card:'fp-fig-d',ctl:'fp-ctl-d',n:5,draw:dD,ms:4200,label:'Step of the batch',list:'fp-sx-d'});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(()=>{all();[aA,aB,aC,aD].forEach(a=>a.redraw())});all();
})();
