// The figures of lesson 1, 2D: the course's shared drawings (CUW) and 50_js_fk_data.js (FKD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.FKD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=FKD,A='var(--c1)',L='var(--c2)',K='var(--c3)',H='var(--c5)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('fk-strip').innerHTML=CUW.strip({lesson:1});$('fk-place').textContent=CUW.place(1);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>'<g'+(o&&o.c?' class="'+o.c+'"':'')+'>'+CUW.arrow(x1,y1,x2,y2,{c:c,w:2.2})+'</g>';
  // a row of boxes with a name in front
  const row=(x,y,w,vals,o)=>{o=o||{};const cw=w/vals.length;return vals.map((v,i)=>{const f=o.fill?o.fill(i,v):mix(A,14),s=o.stroke?o.stroke(i,v):A;return rect(x+i*cw+1,y,cw-2,28,f,s,{sw:o.lit===i?2.4:1.1,rx:4,d:v==='?',c:o.fresh?'rd-new':''})+T(x+(i+.5)*cw,y+18.5,String(v),{a:'middle',fs:13,w:o.lit===i||o.bold?700:0,fill:o.ink?o.ink(i,v):I})}).join('')};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the puzzle: wanted and got
  fig('fk-hero',W=>{const x0=W<420?74:120,w=W-x0-2,x=[0,.5,1,1.5,2,2.5],R=[['number',x,A],['its square',x.map(v=>v*v),G],['our result',x.map(()=>0),B]];let b='';
    R.forEach(([n,v,c],k)=>{const y=6+k*42;b+=T(2,y+18.5,n,{fs:13,w:600})+row(x0,y,w,v,{fill:i=>mix(k===2&&i===0?G:c,k===0?12:24),stroke:i=>k===2&&i===0?G:c,bold:k>0})});
    return CUW.svg(W,130,b,'Numbers 0, 0.5, 1, 1.5, 2, 2.5. Their squares are 0, 0.25, 1, 2.25, 4, 6.25. The program gave 0 for all six')});

  // ---- a pointer and the row of boxes
  let pi=5;const seg=$('fk-ptrseg');seg.innerHTML=D.addr.map((_,i)=>'<button data-m="'+i+'"'+(i===pi?' class="on"':'')+'>p['+i+']</button>').join('');
  const short=a=>'...'+a.slice(-3);
  const ptr=()=>{const el=$('fk-ptrfig'),W=RD.width(el),n=6,cw=(W-4)/n,y=96;let b=rect(2,4,W<420?150:176,48,mix(L,16),L,{sw:1.6})+T(12,23,'p',{fs:14,w:700})+T(12,42,'holds '+short(D.addr[0]),{fs:12.5});
    D.vals.forEach((v,i)=>{const on=i===pi;b+=rect(2+i*cw+1,y,cw-2,38,mix(on?L:A,on?34:13),on?L:A,{sw:on?2.6:1.1})+T(2+(i+.5)*cw,y+24,String(v),{a:'middle',fs:14,w:on?700:0})+T(2+(i+.5)*cw,y+56,short(D.addr[i]),{a:'middle',fs:W<380?11.5:12,w:on?700:0,fill:on?I:M})});
    b+=arr(2+cw/2,53,2+cw/2,y-3,L);if(pi){const x1=2+cw/2,x2=2+(pi+.5)*cw;b+='<path d="M'+r1(x1+8)+' '+(y-10)+'H'+r1(x2)+'" stroke="'+L+'" stroke-width="2" fill="none" stroke-dasharray="4 3"/>'+arr(x2,y-11,x2,y-2,L)+T(W-3,y-20,pi+' × 4 = '+pi*4+' bytes further',{a:'end',fs:12.5,w:600})}
    const t=CUW.wrap('p + '+pi+' is the address '+short(D.addr[pi])+'. p['+pi+'] is what lies there: '+D.vals[pi]+'.',W-8,13);b+=t.map((s,i)=>T(2,y+82+i*17,s,{fs:13,w:600})).join('');
    el.innerHTML=CUW.svg(W,y+88+t.length*17,b,'p holds '+D.addr[0]+'. Six floats, 4 bytes apart. p + '+pi+' is '+D.addr[pi]+' and holds '+D.vals[pi])};
  stat.push(ptr);seg.addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;pi=+q.dataset.m;seg.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===q));ptr()});

  // ---- animation A: two memories
  const X=[1,1.5,2,2.5],Y=X.map(v=>v*v),Q=['?','?','?','?'];
  const AS=[{y:Q,note:'the processor has made its numbers'},{y:Q,cx:Q,cy:Q,f:'c',note:'two places of 4,000 bytes on the card'},{y:Q,cx:X,cy:Q,go:'down',f:'cx',note:'4,000 bytes copied to the card'},{y:Q,cx:X,cy:Y,go:'kernel',f:'cy',note:'the threads read at cx and write at cy'},{y:Y,cx:X,cy:Y,go:'up',f:'y',note:'4,000 bytes copied back: y has the squares'}];
  function sceneA(W,s){const nx=34,w=W-nx-16,h1=100,y2=h1+62,W2=W-2;let b=rect(1,1,W2,h1,mix(H,7),H,{rx:10,sw:1.4})+T(12,20,'host memory (the processor)',{fs:13,w:700})+rect(1,y2,W2,h1,mix(K,7),K,{rx:10,sw:1.4})+T(12,y2+20,'device memory (the card)',{fs:13,w:700});
    const R=(n,y,v,c,fr)=>T(11,y+18.5,n,{fs:13,w:700})+(v?row(nx,y,w,v,{fill:(i,q)=>q==='?'?'none':mix(c,22),stroke:(i,q)=>q==='?'?M:c,ink:(i,q)=>q==='?'?M:I,fresh:fr}):T(nx+4,y+18.5,'not reserved yet',{fs:12.5,fill:M}));
    b+=R('x',30,X,A)+R('y',64,s.y,G,s.f==='y')+R('cx',y2+30,s.cx,A,s.f==='c'||s.f==='cx')+R('cy',y2+64,s.cy,G,s.f==='c'||s.f==='cy');
    const m=h1+31;if(s.go==='down')b+=arr(W*.2,h1+4,W*.2,y2-3,A,{c:'rd-new'})+T(W*.2+12,m+4,'cudaMemcpy, HostToDevice',{fs:12.5,w:600});else if(s.go==='up')b+=arr(W*.2,y2-3,W*.2,h1+4,G,{c:'rd-new'})+T(W*.2+12,m+4,'cudaMemcpy, DeviceToHost',{fs:12.5,w:600});else if(s.go==='kernel')b+=T(W/2,m+4,'launch: square<<<4, 256>>>(cx, cy, n)',{a:'middle',fs:W<380?12:12.5,w:600});
    const t=CUW.wrap(s.note,W-20,12.5),ty=y2+h1+10;b+=rect(1,ty,W2,t.length*17+10,mix(M,10),LN,{rx:7})+t.map((q,i)=>T(W/2,ty+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('');
    return CUW.svg(W,ty+t.length*17+12,b,s.note)}

  // ---- animation B: one thread goes through the kernel (10 numbers, thread blocks of 4)
  const V=[0,.5,1,1.5,2,2.5,3,3.5,4,4.5],BS=[{l:-1,lit:[],note:'12 threads for 10 numbers'},{l:0,lit:[6],me:1,note:'1 × 4 + 2 = 6: my number is 6'},{l:1,lit:[6],me:1,note:'6 < 10: yes'},{l:2,lit:[6],me:1,w:[6],note:'3 × 3 = 9'},{l:1,lit:[11],me:2,w:[6],note:'2 × 4 + 3 = 11, and 11 < 10: no'},{l:-1,lit:[],w:V.map((_,i)=>i),note:'10 squares written, 2 threads without work'}];
  const CL=['int i = blockIdx.x * blockDim.x + threadIdx.x;','if (i < n)','y[i] = x[i] * x[i];'],neg=v=>String(v).replace('-','−');
  function sceneB(W,s){let y=2,b='';CL.forEach((c,i)=>{const on=s.l===i;b+=rect(1,y,W-2,22,on?mix(L,26):mix(M,6),on?L:'none',{rx:4,sw:1.6})+T(9,y+15.5,c,{fs:W<400?11.5:12.5,mono:1,w:on?700:0});y+=25});y+=6;
    const per=W>=560?3:W>=330?2:1,g=8,bw=(W-2-(per-1)*g)/per,cw=bw/4;
    for(let k=0;k<3;k++){const x=1+(k%per)*(bw+g),yy=y+Math.floor(k/per)*104;b+=T(x+1,yy+13,'thread block '+k,{fs:12.5,w:s.me===k?700:600,fill:s.me===k||!s.me?I:M});
      for(let j=0;j<4;j++){const i=k*4+j,in_=i<10,on=s.lit.includes(i),wr=s.w&&s.w.includes(i),cx=x+j*cw;b+=rect(cx+1,yy+18,cw-2,26,in_?mix(on?L:A,on?36:14):'none',on?L:in_?A:M,{sw:on?2.4:1,d:!in_,rx:3})+(in_?T(cx+cw/2,yy+35.5,neg(V[i]),{a:'middle',fs:12.5,w:on?700:0}):'')+T(cx+cw/2,yy+57,String(i),{a:'middle',fs:11.5,fill:on?I:M,w:on?700:0})+rect(cx+1,yy+62,cw-2,26,wr?mix(G,26):'none',wr?G:M,{d:!wr,rx:3,c:s.l===2&&i===6?'rd-new':''})+(wr?T(cx+cw/2,yy+79.5,String(V[i]*V[i]),{a:'middle',fs:bw/4<44?11:12,w:600}):'')}}
    y+=Math.ceil(3/per)*104;b+=T(2,y+6,'top: x, middle: number i, below: y',{fs:12,fill:M});y+=14;b+=rect(1,y,W-2,28,mix(s.lit[0]===11?B:M,10),s.lit[0]===11?B:LN,{rx:7})+T(W/2,y+18.5,s.note,{a:'middle',fs:12.5,w:700});return CUW.svg(W,y+30,b,s.note)}

  const play=(k,S,f,label)=>{const el=$('fk-dr-'+k),a=RD.anim({card:'fk-fig-'+k,ctl:'fk-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:5200,label:label,list:'fk-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',AS,sceneA,'Step of the four steps');play('b',BS,sceneB,'Step of the kernel');

  // ---- the live box: the rule of lesson1/blocks.cu
  window.FKB=(n,per,test)=>{const blocks=Math.floor((n+per-1)/per),started=blocks*per,idle=started-n,down=Math.floor(n/per);return {blocks,started,idle,first:n,last:started-1,past:test?0:idle,missed:n-down*per}};
  const S={n:1000,per:256,test:true},P=[32,64,128,256,512,1024],btn=(el,A,cur,f)=>{el.innerHTML=A.map(([v,t])=>'<button data-m="'+v+'"'+(String(v)===String(cur)?' class="on"':'')+'>'+t+'</button>').join('');el.onclick=e=>{const q=e.target.closest('button');if(q)f(q.dataset.m)}};
  function live(){const r=FKB(S.n,S.per,S.test),res=$('fk-res'),pl=(k,w)=>num(k)+' '+w+(k===1?'':'s');
    btn($('fk-npre'),[[10,'10'],[257,'257'],[1000,'1,000'],[1024,'1,024'],[1000000,'1,000,000']],S.n,v=>{S.n=+v;$('fk-n').value=v;live()});btn($('fk-per'),P.map(p=>[p,num(p)]),S.per,v=>{S.per=+v;live()});btn($('fk-if'),[['y','with if (i < n)'],['n','without it']],S.test?'y':'n',v=>{S.test=v==='y';live()});
    const say=!r.idle?'Every thread has a number. The <code>if</code> has nothing to do.':S.test?'The threads of the numbers '+(r.idle>1?num(r.first)+' to '+num(r.last):num(r.first))+' fail the test and do nothing.':'<b>Wrong:</b> '+pl(r.idle,'thread')+(r.idle>1?' write':' writes')+' behind the end of y, at '+(r.idle>1?'y['+num(r.first)+'] to y['+num(r.last)+']':'y['+num(r.first)+']')+': '+num(r.idle*4)+' bytes that do not belong to y. Often no error.';
    res.innerHTML='<div class="fk-big"><div><div class="k">thread blocks: ('+num(S.n)+' + '+num(S.per-1)+') / '+num(S.per)+'</div><div class="v">'+num(r.blocks)+'</div></div><div><div class="k">threads started: '+num(r.blocks)+' × '+num(S.per)+'</div><div class="v">'+num(r.started)+'</div></div><div><div class="k">without work</div><div class="v">'+num(r.idle)+'</div></div></div><p class="say'+(!S.test&&r.idle?' bad':'')+'">'+say+'</p><p class="say">'+(r.blocks===1&&r.missed?'Rounded down there would be no thread block at all, and '+pl(r.missed,'number')+' untouched.':r.missed?'Rounded down, '+num(r.blocks-1)+(r.blocks===2?' thread block':' thread blocks')+' would leave '+pl(r.missed,'number')+' untouched.':'Here '+num(S.n)+' / '+num(S.per)+' has no rest: rounding up changes nothing.')+'</p>';
    const el=$('fk-last'),W=RD.width(el),cols=S.per>=512?64:32,rows=S.per/cols,cw=(W-2)/cols,ch=Math.min(12,cw),lo=(r.blocks-1)*S.per;let b='';for(let i=0;i<S.per;i++){const w=lo+i<S.n,c=w?K:S.test?M:B;b+=rect(1+(i%cols)*cw+.5,1+Math.floor(i/cols)*ch+.5,cw-1,ch-1,w?mix(K,55):S.test?'none':mix(B,45),c,{rx:1,sw:.8})}
    const y=rows*ch+8,k=W<430?1:2,key=[[mix(K,55),K,pl(S.n-lo,'thread')+' with work']].concat(r.idle?[[S.test?'none':mix(B,45),S.test?M:B,S.test?pl(r.idle,'thread')+' without':num(r.idle)+' past the end']]:[]);key.forEach(([f,s,t],i)=>{const x=k===2?2+i*W/2:2,yy=y+(k===2?0:i*18);b+=rect(x,yy+2,12,12,f,s,{rx:2})+T(x+18,yy+12.5,t,{fs:12.5})});
    el.innerHTML=CUW.svg(W,y+(k===2?1:key.length)*18+2,b,'The last thread block: '+(S.n-lo)+' threads with work, '+r.idle+' without')}
  $('fk-n').addEventListener('input',e=>{const v=Math.round(+e.target.value);if(v>=1&&v<=1000000){S.n=v;live()}});stat.push(live);

  // ---- who works when
  fig('fk-time',W=>CUW.timeline({width:W,rows:['processor','card'],unit:'µs',segments:[{row:0,from:0,to:D.t.back,kind:'host'},{row:0,from:D.t.back,to:Math.round(D.t.done),text:W<420?'waits':'waits (free for other work)',kind:'wait'},{row:1,from:D.t.back,to:Math.round(D.t.done),text:'the kernel',kind:'kernel'}],marks:[{at:Math.round(D.t.back*10)/10,text:'the launch has returned'}],aria:'The launch returns after '+D.t.back+' µs, the kernel is done after '+Math.round(D.t.done)+' µs'}));

  // ---- the error codes of the puzzle's calls
  fig('fk-codes',W=>{const Z=[['cudaMalloc(&cx, ...)','no error'],['cudaMalloc(&cy, ...)','no error'],['cudaMemcpy(cx, x, ...)','no error'],['square<<<4, 256>>>(...)','has no result'],['cudaGetLastError()',D.ptx],['cudaMemcpy(y, cy, ...)','no error']];let y=2,b='';
    Z.forEach(([c,a],i)=>{const bad=i===4,nx=i===3,t=CUW.wrap(a,W-(W<440?24:W*.52)-24,12.5),st=W<440||bad,tt=st?CUW.wrap(a,W-34,12.5):t,h=st?26+tt.length*17:30;b+=rect(1,y,W-2,h,bad?mix(B,12):nx?mix(L,14):mix(G,10),bad?B:nx?L:G,{sw:bad?2:1.1,d:bad,rx:7})+T(11,y+19,c,{fs:12.5,mono:1,w:600});b+=tt.map((q,k)=>T(st?22:W*.56,y+(st?37:19)+k*17,q,{fs:12.5,w:bad?700:0})).join('');y+=h+6});
    b+=CUW.wrap('Dashed: the question that square.cu does not ask. Only square_checked.cu does.',W-6,12.5).map((q,i)=>T(2,y+13+i*17,q,{fs:12.5,fill:M})).join('');return CUW.svg(W,y+38,b,Z.map(z=>z.join(': ')).join('; '))});

  // ---- the wrong memory
  fig('fk-bars',W=>CUW.bars({width:W,bars:[{name:'1. address on the card',us:D.t.card,kind:'calculate'},{name:'2. copy, then the kernel',us:D.t.copy,kind:'copy'},{name:'3. address of the processor',us:D.t.proc,kind:'wrong'}]}));

  // ---- two tensors, one row
  fig('fk-tensor',W=>{const w=(W-12)/2,h=92,sh=a=>'0x...'+a.slice(-5);let b='';[['x',D.tensor,'(1000,)',A],['x[5:]',D.slice,'(995,)',L]].forEach(([n,a,s,c],i)=>{const x=1+i*(w+10);b+=rect(x,1,w,h,mix(c,10),c,{rx:9,sw:1.5})+T(x+10,20,n,{fs:14,w:700})+T(x+10,40,'shape '+s,{fs:12.5})+T(x+10,58,'type float32',{fs:12.5})+T(x+10,80,sh(a),{fs:12.5,w:700})});
    const y=150,n=W<430?8:10,cw=(W-4)/n;b+=rect(0.5,y-20,W-1,88,mix(K,7),K,{rx:9,sw:1.3});for(let i=0;i<n;i++)b+=rect(3+i*(cw-.2)+1,y,cw-2.6,30,mix(i>=5?L:A,20),i>=5?L:A,{rx:3})+T(3+(i+.5)*(cw-.2),y+19.5,String(i*.5),{a:'middle',fs:12.5});
    b+=arr(1+w*.12,h+2,3+cw*.5,y-2,A)+arr(1+w+10+w*.3,h+2,3+cw*5.5,y-2,L)+T(10,y+54,'device memory: 1,000 floats',{fs:12.5,w:600});return CUW.svg(W,y+70,b,'Two tensor objects, x and x[5:], hold addresses 20 bytes apart in one row of numbers on the card')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
