// The figures of lesson 10, 2D: the course's shared drawings (CUW) and 50_js_wk_data.js (WKD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.WKD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=WKD,A='var(--c1)',L='var(--c2)',K='var(--c3)',LI='var(--c4)',H='var(--c5)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num,n0=x=>num(Math.round(x));
  $('wk-strip').innerHTML=CUW.strip({lesson:10});$('wk-place').textContent=CUW.place(10);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1.5)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},K3=['A','B','C'];
  const bars=(id,Q)=>fig(id,W=>CUW.bars({width:W,bars:Q}));

  bars('wk-hero',K3.map(k=>({name:'kernel '+k,us:D.t[k],limit:D.lim})));
  bars('wk-after',K3.flatMap(k=>[{name:k+', before',us:D.t[k],limit:D.lim},{name:k+', repaired',us:D.t[k+'c'],limit:D.lim}]));

  // ---- a stopwatch and the counters
  fig('wk-two',W=>{let b=T(2,16,'the stopwatch',{fs:13,w:700});b+=rect(2,26,W-4,40,mix(M,14),M)+T(W/2,51,n0(D.t.A)+' µs',{a:'middle',fs:15,w:700});
    b+=T(2,98,'the counters of the same kernel',{fs:13,w:700})+rect(2,108,W-4,142,'none',K,{sw:1.6,rx:9});
    [['bytes read',D.bytes.A.toFixed(2)+' GB'],['device memory busy',Math.round(D.busy.A)+' %'],['lanes per instruction',D.lanes.A+' of 32'],['warps on each SM',Math.round(D.warps.A)+' of 48']].forEach(([k,v],i)=>b+=T(14,134+i*31,k,{fs:13})+T(W-14,134+i*31,v,{a:'end',fs:14,w:700})+(i?line(14,113+i*31,W-14,113+i*31,LN,{w:1}):''));
    return CUW.svg(W,254,b,'The stopwatch gives one number, '+n0(D.t.A)+' microseconds. The counters give bytes read, memory busy, lanes per instruction and warps on each SM')});

  // ---- four questions, three kernels
  fig('wk-four',W=>{let y=0,b='';const x0=22,w=W-x0-74;
    [['1. bytes read, GB',D.bytes,2.4,k=>D.bytes[k]>1,v=>v.toFixed(2)],['2. found waiting at a barrier',D.bar,100,k=>D.bar[k]>30,v=>Math.round(v)+' %'],['3. lanes per instruction',D.lanes,32,k=>D.lanes[k]<24,v=>v>31?'32':v.toFixed(1)],['4. warps on each SM',D.warps,48,()=>false,v=>Math.round(v)+'']].forEach(([t,d,mx,bad,f])=>{b+=T(2,y+15,t,{fs:13,w:700});
      K3.forEach((k,i)=>{const yy=y+24+i*22,c=bad(k)?B:G;b+=T(4,yy+13,k,{fs:12.5,w:700})+rect(x0,yy,w,17,'none',LN,{rx:3})+rect(x0,yy,w*d[k]/mx,17,mix(c,bad(k)?70:40),c,{rx:3})+T(x0+w+8,yy+13,f(d[k]),{fs:12.5,w:bad(k)?700:0})});y+=102});
    return CUW.svg(W,y-8,b,'Bytes read: A stands out. Waiting at a barrier: B. Lanes per instruction: C. Warps on each SM: none')});

  // ---- a piece of memory
  fig('wk-piece',W=>{const w=(W-4)/8;let b=T(2,16,'the table: rows 4, 5 and 6',{fs:13,w:700});
    [4,5,6].forEach((r,j)=>{const y=26+j*36;for(let i=0;i<8;i++)b+=rect(2+i*w+1,y,w-2,28,i?'none':mix(r===5?L:K,30),i?LN:r===5?L:K,{sw:i?1:1.6})+T(2+(i+.5)*w,y+18.5,r*8+i,{a:'middle',fs:12.5,w:i?0:700,fill:i?M:I});if(r===5)b+=rect(0.8,y-3,W-1.6,34,'none',L,{d:1,sw:1.6,rx:7})});
    b+=T(2,150,'thread 5 wants 40 and gets 40 to 47: 4 of 32 bytes used',{fs:W<350?11.5:12.5,fill:L,w:600});
    b+=T(2,186,'an array of its own: the first numbers only',{fs:13,w:700});for(let i=0;i<8;i++)b+=rect(2+i*w+1,196,w-2,28,mix(i===5?L:K,30),i===5?L:K,{sw:1.6})+T(2+(i+.5)*w,214.5,i*8,{a:'middle',fs:12.5,w:700});b+=rect(.8,193,W-1.6,34,'none',L,{d:1,sw:1.6,rx:7});
    b+=T(2,248,'threads 0 to 7 share one piece: 32 of 32 bytes used',{fs:W<350?11.5:12.5,fill:G,w:600});return CUW.svg(W,254,b,'In the table a thread uses 4 of the 32 bytes of a piece. In an array of its own eight threads use all 32')});

  // ---- animation A: four warps take turns, one look per turn
  const looks=[2,1,0,1],AS=[0,1,2,3,4].map(i=>({t:i,n:['The look finds warp 2: waits at the barrier.','The look finds warp 1: works.','The look finds warp 0: waits at the barrier.','The look finds warp 1: waits at the barrier. 3 of 4 looks.','12 of 16 boxes wait: 75 %.'][i]}));
  function sceneA(W,s){const x0=62,w=(W-x0-4)/4,h=40;let b='';for(let c=0;c<4;c++)b+=T(x0+(c+.5)*w,15,'turn '+(c+1),{a:'middle',fs:12.5,w:c===s.t?700:0,fill:c>s.t?M:I});
    for(let r=0;r<4;r++){const y=24+r*(h+6);b+=T(2,y+25,'warp '+r,{fs:12.5,w:700});for(let c=0;c<4;c++){const x=x0+c*w+2;if(c>s.t){b+=rect(x,y,w-4,h,'none',LN);continue}const on=r===c,nw=c===s.t;b+=rect(x,y,w-4,h,on?mix(K,45):'none',on?K:M,{d:!on,c:nw?'rd-new':'',sw:1.3})+T(x+w/2-2,y+25,on?'works':'waits',{a:'middle',fs:12,fill:on?I:M,w:on?700:0});
      if(looks[c]===r)b+=rect(x+3,y+3,w-10,h-6,'none',L,{sw:2.6,rx:15,c:nw?'rd-new':''})}}
    const z=say(W,24+4*(h+6)+8,s.n,s.t===4?G:L);b+=z[0];return CUW.svg(W,24+4*(h+6)+62,b,s.n)}

  // ---- animation B: eight lanes
  const need=[1,1,1,5,1,1,1,1],BS=[{u:1,n:'8 of 8 lanes work'},{u:2,n:'1 of 8 lanes works'},{u:4,n:'1 of 8 again, twice'},{u:5,n:'12 of 40 lanes worked: 30 %'},{u:1,o:1,n:'in order: 8 of 8 lanes worked'}];
  function sceneB(W,s){const x0=54,w=(W-x0-4)/8,h=30,nd=s.o?need.map(()=>1):need;let b='';for(let c=0;c<8;c++)b+=T(x0+(c+.5)*w,15,c,{a:'middle',fs:12.5,w:!s.o&&c===3?700:0,fill:!s.o&&c===3?L:I});b+=T(2,15,'lane',{fs:12.5});
    for(let r=0;r<5;r++){const y=24+r*(h+5);b+=T(2,y+20,'step '+(r+1),{fs:12.5,fill:r<s.u?I:M});for(let c=0;c<8;c++){const x=x0+c*w+1.5;if(r>=s.u){if(!s.o)b+=rect(x,y,w-3,h,'none',LN);continue}const on=nd[c]>r;b+=rect(x,y,w-3,h,on?mix(!s.o&&c===3?L:K,45):'none',on?(!s.o&&c===3?L:K):M,{d:!on,sw:1.3,c:r===s.u-1?'rd-new':''})}}
    const z=say(W,24+5*(h+5)+8,s.n,s.u===5?B:s.o?G:M);b+=z[0];return CUW.svg(W,24+5*(h+5)+44,b,s.n)}
  const play=(k,S,f,label)=>{const el=$('wk-dr-'+k),a=RD.anim({card:'wk-fig-'+k,ctl:'wk-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:5200,label:label,list:'wk-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',AS,sceneA,'Step of the four turns');play('b',BS,sceneB,'Step of the eight lanes');

  // ---- reasons as one bar per kernel
  fig('wk-reasons',W=>{const S=[['waits for memory',D.mem,A],['waits at a barrier',D.bar,B],['its own last calculation',D.own,H],['its next instructions',D.next,LI],['does not wait',D.now,K],['everything else',null,M]];let b='';K3.forEach((k,i)=>{const y=2+i*42;let x=24;b+=T(4,y+22,k,{fs:14,w:700});let rest=100;S.forEach(([n,d,c])=>{const v=d?Math.round(d[k]):rest;rest-=v;const w=(W-28)*v/100;b+=rect(x,y,w,32,mix(c,d?55:18),c,{rx:2});if(w>34)b+=T(x+w/2,y+21,Math.round(v)+' %',{a:'middle',fs:12.5,w:700});x+=w})});
    let y=134;S.forEach(([n,d,c],i)=>{const x=W>=420&&i%2?W/2:4,yy=y+(W>=420?Math.floor(i/2):i)*22;b+=rect(x,yy,14,14,mix(c,d?55:18),c,{rx:2})+T(x+20,yy+12,n,{fs:12.5})});return CUW.svg(W,y+(W>=420?3:6)*22,b,K3.map(k=>k+': waits for memory '+Math.round(D.mem[k])+' %, at a barrier '+Math.round(D.bar[k])+' %').join('; '))});

  // ---- the timeline
  fig('wk-gaps',W=>{const end=Math.max(...D.trace.slow.map(q=>q[3])),x0=48,X=t=>x0+t/end*(W-x0-6);let b='',y=0;[['slow','prepare, then launch'],['cured','prepare while the card works']].forEach(([k,t])=>{b+=T(2,y+15,t,{fs:13,w:700})+T(2,y+43,'copy',{fs:12.5})+T(2,y+73,'kernel',{fs:12.5})+line(x0,y+81,W-6,y+81,LN);
      D.trace[k].forEach((q,i)=>{b+=rect(X(q[0]),y+28,X(q[1])-X(q[0]),22,mix(A,55),A,{rx:2})+rect(X(q[2]),y+57,X(q[3])-X(q[2]),22,mix(K,50),K,{rx:2})+(X(q[3])-X(q[2])>18?T((X(q[2])+X(q[3]))/2,y+73,i+1,{a:'middle',fs:12.5,w:700}):'');if(k==='slow'&&i<2){const n=D.trace[k][i+1][0],mx=(X(q[3])+X(n))/2;if(X(n)-X(q[3])>28)b+=T(mx,y+64,'gap',{a:'middle',fs:12.5,fill:B,w:700})}});y+=96});
    b+=T(x0,y+6,'0',{fs:12,fill:M})+T(W-6,y+6,num(end)+' µs',{a:'end',fs:12,fill:M});return CUW.svg(W,y+12,b,'Three batches. Slow: copy, kernel, a gap. Repaired: the next copy follows the kernel at once')});

  // ---- the same repair on four kernels
  fig('wk-steps',W=>{const mx=Math.max(...D.steps.map(s=>s[1])),X=t=>2+t/mx*(W-70);let b='',y=0;D.steps.forEach(([k,p,q,c])=>{b+=T(2,y+15,num(k)+' steps: '+(p/q).toFixed(p/q<1.3?2:1)+' times faster',{fs:13,w:700});[[p,M],[q,K]].forEach(([v,cl],i)=>b+=rect(2,y+23+i*22,X(v)-2,18,mix(cl,38),cl,{rx:2})+T(X(v)+6,y+37+i*22,n0(v),{fs:12.5}));if(c>0)b+=line(X(c),y+19,X(c),y+66,LI,{w:3});y+=80});
    return CUW.svg(W,y-6,b,D.steps.map(s=>s[0]+' steps: '+n0(s[1])+' before, '+n0(s[2])+' after').join('; '))});

  // ---- the live box
  const need1=.268435456,PR={A:'A',Ac:'A repaired',B:'B',C:'C',few:'few warps',at:'8 sums'},val=k=>k==='few'?{s:8,g:1,b:0,l:32,w:1,m:95,d:9}:k==='at'?{s:Math.round(100*need1*1e9/1.7e6/D.atomics[0]),g:1,b:0,l:32,w:D.atomics[3],m:D.atomics[1],d:D.atomics[2]}:{s:Math.round(100*D.lim/D.t[k]),g:r1(D.bytes[k]/need1),b:Math.round(D.bar[k]),l:r1(D.lanes[k]),w:Math.round(D.warps[k]),m:Math.round(D.mem[k]),d:Math.round(D.busy[k])};
  window.WKQ=v=>{if(v.s>=80)return ['stop','Near its limit. Stop here, or change the task.'];const o=[];if(v.g>=1.5)o.push(['bytes','It reads '+v.g+' times the bytes that it needs. Lesson 7.']);if(v.b>=30)o.push(['barrier','Its warps wait for each other. Is the barrier needed? Is the work equal? Lesson 4.']);if(v.l<24)o.push(['lanes',v.l+' of 32 lanes work. Is your thread block a multiple of 32? If not, its warps are not full. If it is, the work inside a warp is unequal: put equal work together. Lessons 2 and 3.']);
    if(!o.length&&v.m>=30)o.push(v.d>=70?['bytes?','The memory is busy, and the bytes look right. Check your bill: does the task need what you think?']:v.w<16?['threads','It waits for memory, the memory has time, and only '+v.w+' warps are on each SM. Too few to hide the wait? Lesson 9.']:['queue','It waits for memory, the memory has time, and '+v.w+' warps are there. More of them would not help. Do they queue for one place, for example with atomic additions? Lesson 4. Or do they ask for the same numbers again and again? Lesson 8.']);
    return o.length?[o.map(x=>x[0]).join('+'),o.map(x=>x[1]).join(' ')]:['none','None of the four questions finds it. Two things are left. Does it request the same numbers again and again (requests to the caches)? Lesson 8. And what did the compiler write? Lesson 11.']};
  let cur='A';const F={s:'wk-l-s',g:'wk-l-g',b:'wk-l-b',l:'wk-l-l',w:'wk-l-w',m:'wk-l-m',d:'wk-l-d'};
  function answer(){const v={};for(const k in F){const e=$(F[k]),x=parseFloat(e.value);if(!isFinite(x)||x<+e.min||(e.max&&x>+e.max)){$('wk-l-o').innerHTML='<p class="say bad">Fill in every field with a number in its range.</p>';return}v[k]=x}const r=WKQ(v);$('wk-l-o').innerHTML='<p class="say'+(r[0]==='stop'?'':' bad')+'">'+r[1]+'</p>'}
  function preset(k){cur=k;const v=val(k);for(const q in F)$(F[q]).value=v[q];seg();answer()}
  function seg(){$('wk-l-p').innerHTML=Object.keys(PR).map(k=>'<button data-m="'+k+'"'+(k===cur?' class="on" aria-pressed="true"':' aria-pressed="false"')+'>'+PR[k]+'</button>').join('')}
  $('wk-l-p').onclick=e=>{const q=e.target.closest('button');if(q)preset(q.dataset.m)};for(const k in F)$(F[k]).addEventListener('input',()=>{cur='';seg();answer()});preset('A');

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
