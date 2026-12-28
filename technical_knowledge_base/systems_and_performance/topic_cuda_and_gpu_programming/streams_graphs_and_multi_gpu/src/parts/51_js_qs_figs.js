// The figures of lesson 21, 2D: the course's shared drawings (CUW) and 50_js_qs_data.js (QSD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.QSD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=QSD,C='var(--c1)',G='var(--c3)',P='var(--c4)',M='var(--mute)',X_='var(--bad)',LN='var(--line)',I='var(--ink)',X='var(--bad)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('qs-strip').innerHTML=CUW.strip({lesson:21});$('qs-place').textContent=CUW.place(21);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?2:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(s||LN)+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const arrow=(x1,x2,y,c)=>line(x1,y,x2-7,y,c,{w:3})+'<polygon points="'+r1(x2)+','+y+' '+r1(x2-10)+','+(y-6)+' '+r1(x2-10)+','+(y+6)+'" fill="'+c+'"/>';

  // ---- ten starts, eight batches
  fig('qs-hero',W=>{const x0=62,c=(W-x0-2)/8,h=20;let b=T(1,13,'batch',{fs:12.5,fill:M});for(let k=0;k<8;k++)b+=T(x0+c*(k+.5),13,String(k+1),{a:'middle',fs:12.5});
    D.starts.forEach((r,i)=>{const y=20+i*(h+5);b+=T(1,y+14.5,'start '+(i+1),{fs:12.5});r.forEach((w,k)=>{b+=rect(x0+c*k+1.5,y,c-3,h,mix(G,12),LN)+(w?rect(x0+c*k+1.5,y,Math.max(2,(c-3)*w/D.n),h,X):'')})});
    return CUW.svg(W,20+D.starts.length*(h+5),b,D.starts.map((r,i)=>'start '+(i+1)+': '+r.map((w,k)=>w?'batch '+(k+1)+' '+num(w)+' wrong':'').filter(Boolean).join(', ')).join('; '))});

  // ---- on paper
  const one=(c,k,n)=>{const S=[];for(let i=0;i<n;i++){const t=i*(c+k);S.push({row:0,from:t,to:t+c,text:String(i+1),kind:'copy'},{row:1,from:t+c,to:t+c+k,text:String(i+1),kind:'kernel'})}return S};
  const two=(c,k,n)=>{const S=[],E=[];let ce=0,ke=0;for(let i=0;i<n;i++){const a=Math.max(ce,i>1?E[i-2]:0);ce=a+c;const s=Math.max(ke,ce);ke=s+k;E.push(ke);S.push({row:0,from:a,to:ce,text:String(i+1),kind:'copy'},{row:1,from:s,to:ke,text:String(i+1),kind:'kernel'})}return S};
  window.QST={one,two};
  fig('qs-p1',W=>CUW.timeline({width:W,title:'One stream',rows:['copy','kernel'],segments:one(5,8,3),end:40}));
  fig('qs-p2',W=>CUW.timeline({width:W,title:'Two streams, no agreement',rows:['copy','kernel'],segments:[0,1,2].flatMap(i=>[{row:0,from:5*i,to:5*i+5,text:String(i+1),kind:'copy'},{row:1,from:8*i,to:8*i+8,text:String(i+1),kind:i<2?'wrong':'kernel'}]),end:40,note:'Orange: started before its batch had arrived.'}));

  // ---- ordinary and pinned
  function pin(W,s){const bw=W*.62,cx=W-W*.24,cw=W*.24-2,y0=22,h=196;let b=T(1,14,'the processor’s memory',{fs:13,w:700})+T(cx,14,'the card',{fs:13,w:700})+rect(1,y0,bw,h,'none',LN,{rx:8})+rect(cx,y0,cw,h,mix(G,8),G,{rx:8});const o=s<2,by=o?y0+14:y0+30;
    b+=rect(12,by,bw-24,40,mix(C,22),C,{rx:5})+T(bw/2,by+25,o?'your numbers, ordinary':'your numbers, pinned',{a:'middle',fs:W<400?12:13});
    if(o){b+=rect(bw*.42,y0+128,bw*.58-12,46,mix(P,s===0?14:26),P,{rx:5})+T(bw*.71-6,y0+148,'driver’s',{a:'middle',fs:12})+T(bw*.71-6,y0+164,'pinned area',{a:'middle',fs:12});b+=line(bw*.71-6,by+42,bw*.71-6,y0+118,P,{w:3})+'<polygon points="'+r1(bw*.71-6)+','+(y0+127)+' '+r1(bw*.71-12)+','+(y0+116)+' '+r1(bw*.71)+','+(y0+116)+'" fill="'+P+'"/>'+T(bw*.71-16,y0+92,'a core copies',{a:'end',fs:12.5,w:s===0?700:0});if(s===1)b+=arrow(bw+1,cx-2,y0+151,C)}
    else b+=arrow(bw+1,cx-2,by+20,C);
    if(s===3)b+=rect(12,y0+128,bw-24,46,mix(G,18),G,{rx:5})+T(bw/2,y0+155,'a core: free for other work',{a:'middle',fs:W<400?12:13});
    if(s>0)b+=rect(cx+8,o?y0+128:by,cw-16,o?46:40,mix(C,s===1?18:30),C,{rx:5,c:'rd-new'})+T(cx+cw/2,o?y0+155:by+25,'x',{a:'middle',fs:13});
    const N=['Copy one, by a core of the processor.','Copy two, by the copy engine.','One copy only, by the copy engine.','The processor does something else.'][s];b+=T(W/2,y0+h+22,N,{a:'middle',fs:13,w:600});return CUW.svg(W,y0+h+30,b,N)}

  // ---- the live box
  function live(){const c=+$('qs-lc').value,k=+$('qs-lk').value,n=+$('qs-lb').value,a=n*(c+k),t=Math.min(c,k)+n*Math.max(c,k),W=RD.width($('qs-live'));$('qs-lcv').textContent=c;$('qs-lkv').textContent=k;$('qs-lbv').textContent=n;
    $('qs-live').innerHTML=CUW.timeline({width:W,title:'One stream: '+a+' µs',rows:['copy','kernel'],segments:one(c,k,n),end:a})+CUW.timeline({width:W,title:'Two streams: '+t+' µs',rows:['copy','kernel'],segments:two(c,k,n),end:a});
    $('qs-lsay').textContent='One stream: '+n+' × ('+c+' + '+k+') = '+a+'. Two: '+Math.min(c,k)+' + '+n+' × '+Math.max(c,k)+' = '+t+'. Saved: '+(a-t)+' µs, '+Math.round(100*(a-t)/a)+' %.'+(n===1?' With one batch there is nothing to overlap.':'')}
  ['qs-lc','qs-lk','qs-lb'].forEach(id=>$(id).addEventListener('input',live));stat.push(live);

  // ---- measured
  const seg=r=>r.flatMap((v,i)=>[{row:0,from:v[0],to:v[1],text:String(i+1),kind:'copy'},{row:1,from:v[2],to:v[3],text:String(i+1),kind:'kernel'}]),last=Math.max(...D.t1.map(v=>v[3]));
  fig('qs-m1',W=>CUW.timeline({width:W,title:'One stream',rows:['copy','kernel'],segments:seg(D.t1),end:last}));fig('qs-m2',W=>CUW.timeline({width:W,title:'Two streams',rows:['copy','kernel'],segments:seg(D.t2),end:last}));

  // ---- two queues and their marks
  function ev(W,s){const w=W/2-6,x=[1,W/2+5],rh=42;let b=T(x[0],14,'stream copies',{fs:13,w:700})+T(x[1],14,'stream kernels',{fs:13,w:700});
    const Q=[[['copy 1 to place 0','mark: arrived 0',C],['copy 2 to place 1','mark: arrived 1',C],['wait for done 0','',M],['copy 3 to place 0','mark: arrived 0',C]],[['wait for arrived 0','',M],['kernel 1, place 0','mark: done 0',G],['wait for arrived 1','',M],['kernel 2, place 1','mark: done 1',G],['wait for arrived 0','',M],['kernel 3, place 0','mark: done 0',G]]],at=[[0,0],[0,0],[1,1],[2,1],[3,3]][s],fs=W<400?11.5:12.5;
    Q.forEach((q,c)=>q.slice(at[c]).forEach((o,i)=>{const y=22+i*(rh+5),wt=!o[1],hd=i===0&&s>0;b+=rect(x[c],y,w,rh,wt?'none':mix(o[2],hd?50:16),hd&&wt?X:o[2],{rx:6,d:wt,sw:hd?2.2:1})+T(x[c]+w/2,y+(wt&&!hd?26:18),o[0],{a:'middle',fs,w:hd?700:0});if(!wt||hd)b+=T(x[c]+w/2,y+34,hd?(wt?'stands still here':'runs now'):o[1],{a:'middle',fs:11.5,fill:hd?I:M})}));
    const y=22+6*(rh+5)+8,L=[['zeros','zeros'],['batch 1 arrives','zeros'],['batch 1','batch 2 arrives'],['batch 1','batch 2'],['batch 3 arrives','batch 2']][s],R=[[0,0],[0,0],[1,0],[1,0],[0,1]][s];
    [0,1].forEach(k=>{const z=L[k]==='zeros',a=/arrives/.test(L[k]);b+=rect(x[k],y,w,52,z?'none':mix(C,a?14:32),z?LN:C,{rx:6,d:a})+T(x[k]+w/2,y+20,'place '+k,{a:'middle',fs:12.5,w:700})+T(x[k]+w/2,y+39,L[k]+(R[k]?', being read':''),{a:'middle',fs:11.5})});
    return CUW.svg(W,y+54,b,'copies: '+Q[0].slice(at[0]).map(o=>o[0]).join(', ')+'; kernels: '+Q[1].slice(at[1]).map(o=>o[0]).join(', ')+'; place 0 '+L[0]+', place 1 '+L[1])}

  // ---- the first wait alone: copy 1 runs, the kernels stand still
  fig('qs-w1',W=>{const w=W/2-6,x=[1,W/2+5],rh=42,fs=W<400?11.5:12.5;let b=T(x[0],14,'stream copies',{fs:13,w:700})+T(x[1],14,'stream kernels',{fs:13,w:700});
    [[['copy 1 to place 0','runs now',C,1],['copy 2 to place 1','mark: arrived 1',C]],[['wait for arrived 0','stands still here',M,1],['kernel 1, place 0','',G],['wait for arrived 1','',M],['kernel 2, place 1','',G]]].forEach((q,c)=>q.forEach((o,i)=>{const y=22+i*(rh+5),wt=o[2]===M,hd=!!o[3];b+=rect(x[c],y,w,rh,wt?'none':mix(o[2],hd?50:16),hd&&wt?X:o[2],{rx:6,d:wt,sw:hd?2.2:1})+T(x[c]+w/2,y+(o[1]?18:26),o[0],{a:'middle',fs,w:hd?700:0})+(o[1]?T(x[c]+w/2,y+34,o[1],{a:'middle',fs:11.5,fill:hd?I:M}):'')}));
    return CUW.svg(W,22+4*(rh+5),b,'copies: copy 1 to place 0 runs now, then the mark arrived 0, copy 2 to place 1, the mark arrived 1; kernels: stands still at the wait for arrived 0, then kernel 1, the wait for arrived 1, kernel 2')});

  // ---- the race along the array: place on the horizontal axis, time upwards
  const RCAP=['The first eighth of the array. Line: when copy 1 fills each place. Dots: when a thread block of kernel 1 starts and reads its 256 numbers (every 16th block, measured). A dot below the line came too early. Drawn with the kernel starting '+D.delay+' µs after the copy, which fits the start shown in the strip; how far apart they start was not measured. Strip: how much was wrong there in that start.',
    'The whole array. Copy 1 is below kernel 1 everywhere: it came first. Copy 3 starts before kernel 1 ends, at the front. The kernel is almost at the back by then. The strip is right everywhere.',
    'The same with the longer kernel. Copy 3 crosses the line of kernel 1. Behind the crossing the kernel comes second and reads threes. The strip shows what was wrong in a real run. Lines drawn from the times of one copy and one kernel.'];let race=1;
  function drawRace(W,race){const x0=50,pw=W-x0-10,ph=230,y0=24,z=race===0,X=p=>x0+pw*p/(z?.125:1),tm=z?380:9000,Y=t=>y0+ph*(1-t/tm);let b=T(0,12,'time, µs',{fs:12,fill:M});(z?[0,100,200,300]:[0,2000,4000,6000,8000]).forEach(t=>b+=line(x0,Y(t),W-10,Y(t))+T(x0-6,Y(t)+4,num(t),{a:'end',fs:12,fill:M}));
    const L=(p,q,t,u,c,w)=>'<line x1="'+r1(X(p))+'" y1="'+r1(Y(t))+'" x2="'+r1(X(q))+'" y2="'+r1(Y(u))+'" stroke="'+c+'" stroke-width="'+(w||3)+'"/>',hl=s=>'<g class="hl">'+s+'</g>';
    if(z){D.k16.forEach((t,k)=>{const p=(16*k+8)/65536,v=t+D.delay;b+='<circle cx="'+r1(X(p))+'" cy="'+r1(Y(v))+'" r="1.9" fill="'+(v<D.copy*p?X_:G)+'"/>'});b+=L(0,.125,0,D.copy/8,C)+hl(T(X(.066),Y(D.copy*.066)+44,'kernel 1 (dots)',{fs:13,w:700,fill:G})+T(X(.058),Y(D.copy*.058)-26,'copy 1',{a:'end',fs:13,w:700,fill:C}))}
    else{const k=race===1?D.k8:D.k20,s=D.copy,c=2*D.copy,cr=D.longw.findIndex(v=>v>0)/64;b+=L(0,1,0,s,C);if(race===1)b+=L(0,1,s,s+k,G);else b+=L(0,cr,s,s+k*cr,G)+L(cr,1,s+k*cr,s+k,X_);b+=L(0,1,c,c+s,C);
      b+=hl(T(X(.6),Y(s*.6)+20,'copy 1',{fs:13,w:700,fill:C})+(race===1?T(X(.52),Y(s+k*.52)+20,'kernel 1',{fs:13,w:700,fill:G})+T(X(.3),Y(c+s*.3)-12,'copy 3',{a:'end',fs:13,w:700,fill:C}):T(X(.14),Y(s+k*.14)+24,'kernel 1',{fs:13,w:700,fill:G})+T(X(.2),Y(c+s*.2)-12,'copy 3',{a:'end',fs:13,w:700,fill:C})))}
    const y=y0+ph+12,n=z?8:64,w=z?D.front:race===2?D.longw:Array(64).fill(0);for(let j=0;j<n;j++){const h=w[j]/262144;b+=rect(x0+pw*j/n,y,pw/n+.4,18,mix(G,22),'none',{rx:0})+(h?rect(x0+pw*j/n,y+18*(1-h),pw/n+.4,18*h,X_,'none',{rx:0}):'')}
    b+=T(x0-6,y+13.5,'result',{a:'end',fs:12,fill:M})+T(x0,y+36,'front of the array',{fs:12,fill:M})+T(W-10,y+36,z?'12.5 %':'back',{a:'end',fs:12,fill:M});$(race?'qs-race2-cap':'qs-race-cap').textContent=RCAP[race];return CUW.svg(W,y+42,b,RCAP[race])}
  fig('qs-race',W=>drawRace(W,0));fig('qs-race2',W=>drawRace(W,race));$('qs-race-seg').addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;race=+q.dataset.m;$('qs-race-seg').querySelectorAll('button').forEach(o=>o.classList.toggle('on',o===q));$('qs-race2').innerHTML=drawRace(RD.width($('qs-race2')),race)});

  // ---- the source changes too early
  fig('qs-s1',W=>{const x0=2,w=W-4;let b=T(x0,14,'the processor',{fs:13,w:700});b+=rect(x0,22,w*.2,34,mix(P,30),P,{rx:4})+T(x0+w*.1,44,'order',{a:'middle',fs:12.5})+rect(x0+w*.24,22,w*.36,34,mix(X,24),X,{rx:4})+T(x0+w*.42,44,'last number: 0',{a:'middle',fs:12.5});
    b+=T(x0,82,'the copy engine',{fs:13,w:700});const s=x0+w*.22,z=w*.78,n=6;for(let i=0;i<n;i++){const l=i===n-1;b+=rect(s+z*i/n+1,90,z/n-2,34,mix(l?X:C,l?30:26),l?X:C,{rx:3})+T(s+z*(i+.5)/n,112,l?'0':'5',{a:'middle',fs:13,w:l?700:0})}
    b+=T(s,142,'first number',{fs:12,fill:M})+T(W-2,142,'last number',{a:'end',fs:12,fill:M})+arrow(x0,W-2,160,M)+T(x0,178,'time',{fs:12,fill:M});return CUW.svg(W,184,b,'The processor gives the order and then sets the last number to 0. The copy engine reads the last number later and finds 0.')});

  // ---- the pool
  function pool(W,s){const w=W/2-6,x2=W/2+5,ok=s===4;let b=T(1,14,'memory on the card',{fs:13,w:700})+T(x2,14,'the main stream',{fs:13,w:700});const bad=s===2||s===3,A=[['1','x, batch 1'],['1','free for the next'],['2','x, batch 2'],['2','x, batch 2'],['1','taken until work is done']][s];
    b+=rect(1,24,w,74,mix(bad?X:C,s===1?8:24),bad?X:C,{rx:7,d:s===1,sw:bad?2:1.2,c:s===2?'rd-new':''})+T(1+w/2,56,A[0],{a:'middle',fs:24,w:700})+T(1+w/2,84,A[1],{a:'middle',fs:W<400?11.5:12.5});
    b+=rect(1,106,w,74,ok?mix(C,24):'none',ok?C:LN,{rx:7,d:!ok,c:ok?'rd-new':''})+T(1+w/2,ok?138:148,ok?'2':'another place',{a:'middle',fs:ok?24:12.5,w:ok?700:0,fill:ok?I:M})+(ok?T(1+w/2,166,'x, batch 2',{a:'middle',fs:12.5}):'');
    const run=s===3;b+=rect(x2,24,w,74,mix(G,run?48:16),run?X:G,{rx:7,sw:run?2.2:1})+T(x2+w/2,52,'work, batch 1',{a:'middle',fs:13,w:700})+T(x2+w/2,76,run?'reads 2, expected 1':ok?'will read 1':'has not started',{a:'middle',fs:W<400?11.5:12.5});
    const N=['work will read this place later.','Nobody in Python holds x any more.','The copy of batch 2 overwrites batch 1.','Wrong, and no error.','With record_stream: right.'][s];b+=T(W/2,204,N,{a:'middle',fs:13,w:600});return CUW.svg(W,212,b,N)}

  // ---- nine streams, eight queues
  fig('qs-q9',W=>{const x0=92,c=(W-x0-2)/6,h=24;let b='';for(let q=0;q<8;q++){const y=2+q*(h+5);b+=T(1,y+16.5,'connection '+(q+1),{fs:12.5});for(let k=0;k<(q?3:6);k++){const n=k>2,l=k===3;b+=rect(x0+c*k+1.5,y,c-3,h,mix(n?X:G,l?40:n?14:k?14:44),n?X:G,{rx:4,sw:l?2.2:1})+T(x0+c*(k+.5),y+16.5,'S'+(n?9:q+1)+' '+(k%3+1),{a:'middle',fs:W<400?11.5:12.5,w:l||!k?700:0})}}return CUW.svg(W,8*(h+5)+1,b,'Connection 1 holds the three kernels of stream 1 and behind them the three of stream 9; connections 2 to 8 hold one stream each')});

  [['pin',4,pin],['ev',5,ev],['pool',5,pool]].forEach(([k,n,f])=>{const el=$('qs-dr-'+k);const an=RD.anim({card:'qs-fig-'+k,ctl:'qs-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:5200,label:'Step',list:'qs-sx-'+k});RD.onResize(()=>an.redraw())});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
