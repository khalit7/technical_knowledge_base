// The figures of lesson 6, 2D: the course's shared drawings (CUW) and 50_js_mk_data.js (MKD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.MKD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=MKD,A='var(--c1)',B='var(--c2)',G='var(--c3)',P='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('mk-strip').innerHTML=CUW.strip({lesson:6});$('mk-place').textContent=CUW.place(6);
  const N=268435456,MEM=1.70e12,L2=7e12,CAL=121e12,LB=N*8/MEM*1e6;
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?2:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(s||LN)+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const poly=(p,s,o)=>{o=o||{};return '<polyline points="'+p.map(q=>r1(q[0])+','+r1(q[1])).join(' ')+'" fill="none" stroke="'+s+'" stroke-width="'+(o.w||2.4)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const dot=(x,y,r,f,s)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="1.6"':'')+'/>',hl=s=>'<g class="hl">'+s+'</g>';
  const us=v=>v>=100?num(Math.round(v)):v>=10?v.toFixed(1):v>=1?v.toFixed(2).replace(/0$/,''):v>=.01?v.toFixed(2):v>=.001?v.toFixed(3):'under 0.001';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the bill of a kernel: start, bytes, calculations, one bar each on one scale; below a line the measured time. q: {s,b,c,m,open: {s: 'section 8'}}
  function bill(W,q){const R=[['s','start the thread blocks',B],['b','move the bytes',A],['c','calculate',P]],max=Math.max(...['s','b','c','m'].map(k=>q[k]||0)),top=['s','b','c'].reduce((a,k)=>(q[k]||0)>(q[a]||0)?k:a,'s'),full=!q.open||!Object.keys(q.open).length;let y=0,b='';
    const row=(k,name,col,strong)=>{const v=q[k],w=v===undefined?0:Math.max(2,(W-3)*v/max),t=v===undefined?q.open[k]:us(v)+' µs'+(full&&k===top?', the longest':''),len=CUW.textWidth?CUW.textWidth(t,13)*1.12:t.length*7.6;b+=T(1,y+13,name,{fs:13})+(v===undefined?rect(1,y+19,W-3,23,'none',LN,{rx:3,d:1}):rect(1,y+19,w,23,mix(col,strong?55:26),col,{rx:3,sw:strong?2:1}))+'<g data-k="'+k+'">'+T(v===undefined||w>len+18?10:w+8,y+35,t,{fs:13,w:v===undefined?0:700,fill:v===undefined?M:I})+'</g>';y+=51};
    R.forEach(r=>row(r[0],r[1],r[2],full&&r[0]===top));if(q.m){b+=line(0,y+1,W,y+1,M);y+=9;row('m','measured',G,0)}
    return CUW.svg(W,y-6,b,'Bill: '+R.map(r=>r[1]+' '+(q[r[0]]===undefined?'open':us(q[r[0]])+' µs')).join('; ')+(q.m?'; measured '+us(q.m)+' µs':''))}
  const CB=N/CAL*1e6,C1=+CB.toFixed(1);
  fig('mk-bill3',W=>bill(W,{b:LB,m:D.t[2],open:{s:'open: section 8',c:'open: section 4'}}));fig('mk-bill4',W=>bill(W,{b:LB,c:C1,m:D.t[2],open:{s:'open: section 8'}}));
  fig('mk-bill5',W=>bill(W,{b:LB,c:2048*CB,m:D.ladder.find(z=>z[0]===2048)[1],open:{s:'open: section 8'}}));

  // ---- one kernel, three readings
  fig('mk-hero',W=>{const Q=[['A. around the launch',D.t[0],B],['B. launch and wait, others still in the queue',D.t[1],B],['C. two marks on the card',D.t[2],G]];let y=0,b='';Q.forEach(q=>{const w=Math.max(2,(W-4)*q[1]/D.t[1]);b+=T(1,y+14,q[0],{fs:13})+rect(1,y+21,w,24,mix(q[2],42),q[2],{rx:3});const s=(q[1]<10?q[1].toFixed(1):num(Math.round(q[1])))+' µs';b+=T(w>90?10:w+9,y+37.5,s,{fs:13,w:700});y+=60});return CUW.svg(W,y-8,b,Q.map(q=>q[0]+': '+q[1]+' µs').join('; '))});

  // ---- the two marks, step by step
  const el=$('mk-dr-a'),te=num(Math.round(D.t[2]));
  function sceneA(W,s){const lw=W*.5-10,x2=W*.5+10,rh=44,ord=[['mark a',P],['kernel: squares',G],['mark b',P]],inQ=s===1?[0,1,2]:s===2?[1,2]:[],done=s===2?[0]:s>=3?[0,1,2]:[];let b=T(1,14,'the queue',{fs:13,w:700})+T(x2,14,'the events on the card',{fs:13,w:700});
    for(let k=0;k<3;k++){const y=24+k*(rh+6),q=inQ.includes(k),dn=done.includes(k),run=s===2&&k===1;b+=rect(1,y,lw,rh,q?mix(ord[k][1],run?55:24):'none',q?ord[k][1]:LN,{rx:7,d:!q,sw:run?2:1.2,c:s===1?'rd-new':''})+T(lw/2,y+(run?20:27),q||dn?ord[k][0]:'',{a:'middle',fs:W<400?12:13,w:q?700:0,fill:q?I:M});if(run)b+=T(lw/2,y+36,'running now',{a:'middle',fs:12});if(dn&&!q)b+=T(lw/2,y+40,'done',{a:'middle',fs:11.5,fill:M})}
    [['a',s>=2?'0 µs':'empty',s===2],['b',s>=3?te+' µs':'empty',s===3]].forEach((e,k)=>{const y=24+k*75,on=e[1]!=='empty';b+=rect(x2,y,W-x2-1,69,on?mix(P,18):'none',on?P:LN,{rx:7,d:!on,c:e[2]?'rd-new':''})+T(x2+10,y+22,'event '+e[0],{fs:12.5,w:600})+T(x2+10,y+50,e[1],{fs:on?19:13,w:on?700:0,fill:on?I:M})});
    const N_=['Two empty events. The queue is empty.','Three orders wait. The processor goes on.','Mark a has its time. The kernel runs.','Mark b has its time, '+te+' µs later.',te+' − 0 = '+te+' µs, in ms: '+(D.t[2]/1000).toFixed(3)][s];b+=rect(1,182,W-2,30,s===4?mix(G,22):mix(M,10),s===4?G:LN,{rx:7})+T(W/2,202,N_,{a:'middle',fs:W<380?12:13,w:600});return CUW.svg(W,214,b,N_)}
  const an=RD.anim({card:'mk-fig-a',ctl:'mk-ctl-a',n:5,draw:i=>{el.innerHTML=sceneA(RD.width(el),i)},ms:5200,label:'Step of the timing',list:'mk-sx-a'});RD.onResize(()=>an.redraw());

  // ---- 301 launches in a row
  fig('mk-scat',W=>{const Z=D.scatter,H=240,x0=34,y0=22,pw=W-x0-8,ph=H-y0-36,mx=Math.ceil(Math.max(...Z)+.5),X=i=>x0+pw*i/(Z.length-1),Y=v=>y0+ph*(1-v/mx);let b=T(0,12,'µs',{fs:12,fill:M});
    for(let v=0;v<=mx;v+=2)b+=line(x0,Y(v),W-8,Y(v))+T(x0-6,Y(v)+4,String(v),{a:'end',fs:12,fill:M});Z.forEach((v,i)=>b+=dot(X(i),Y(v),2.2,mix(A,75)));
    b+=line(x0,Y(D.scatmid),W-8,Y(D.scatmid),B,{w:2})+hl(T(W-10,Y(D.scatmid)+Math.min(66,ph*.36),'the middle: '+D.scatmid.toFixed(1)+' µs',{a:'end',fs:13,w:700,fill:B}));[1,100,200,301].forEach(k=>b+=T(X(k-1),y0+ph+16,String(k),{a:k===301?'end':'middle',fs:12,fill:M}));b+=T(x0+pw/2,H-3,'launch',{a:'middle',fs:12.5});return CUW.svg(W,H,b,'301 times between '+Math.min(...Z)+' and '+Math.max(...Z)+' µs, the middle is '+D.scatmid)});

  // ---- three speeds
  fig('mk-bw',W=>{const Q=[['the data sheet',1.792,M],['the most that we measured, reading only',1.70,A],['the square kernel',D.sqbw,G]];let y=0,b='';Q.forEach(q=>{const w=(W-3)*q[1]/1.8;b+=T(1,y+14,q[0],{fs:13})+rect(1,y+21,w,24,mix(q[2],38),q[2],{rx:3})+T(10,y+37.5,q[1].toFixed(2)+' TB per second',{fs:13,w:700});y+=58});return CUW.svg(W,y-6,b,Q.map(q=>q[0]+' '+q[1].toFixed(2)).join('; '))});

  // ---- the units: 170 SMs, one opened
  fig('mk-units',W=>{const cols=34,c=(W-2)/cols,h=Math.max(12,Math.min(16,c));let b=T(1,13,'the card: 170 SMs',{fs:13,w:700});for(let i=0;i<170;i++)b+=rect(1+(i%cols)*c+.7,20+Math.floor(i/cols)*(h+1.5),c-1.4,h,i===70?B:mix(A,26),i===70?I:'none',{rx:1.5});let y=20+5*(h+1.5)+22;b+=T(1,y,'one SM: 4 groups of 32 units',{fs:13,w:700});y+=8;const u=(W-2)/32;for(let g=0;g<4;g++)for(let k=0;k<32;k++)b+=rect(1+k*u+.5,y+g*22,u-1,17,mix(G,42),'none',{rx:1.5});y+=4*22+16;
    [['one SM','128 units × 2 = 256 calculations at each tick'],['the card','170 × 256 = 43,520 at each tick']].forEach(r=>{b+=T(1,y,r[0]+':',{fs:13,w:700})+T(70,y,r[1],{fs:W<380?12:13});y+=20});return CUW.svg(W,y-10,b,'170 SMs, each with 128 units; 43,520 calculations at one tick')});

  // ---- time against the calculations per number
  fig('mk-cross',W=>{const Z=D.ladder,H=300,x0=48,y0=22,pw=W-x0-12,ph=H-y0-42,X=v=>x0+pw*v/2100,Y=v=>y0+ph*(1-v/5500),lc=v=>N*v/CAL*1e6;let b=T(0,12,'µs',{fs:12,fill:M});
    for(let v=0;v<=5000;v+=1000)b+=line(x0,Y(v),W-12,Y(v))+T(x0-6,Y(v)+4,num(v),{a:'end',fs:12,fill:M});[0,570,1000,1500,2000].forEach(v=>b+=T(X(v),y0+ph+16,num(v),{a:'middle',fs:12,fill:v===570?I:M,w:v===570?700:0}));b+=T(x0+pw/2,H-5,'calculations per number',{a:'middle',fs:12.5});
    const k=CAL/MEM*8;b+=line(X(k),Y(LB),X(k),y0+ph,I,{d:1})+poly([[X(0),Y(LB)],[X(2100),Y(LB)]],A,{w:2})+poly([[X(0),Y(0)],[X(2100),Y(lc(2100))]],P,{w:2})+poly([[X(0),Y(LB)],[X(k),Y(LB)]],A,{w:5})+poly([[X(k),Y(LB)],[X(2100),Y(lc(2100))]],P,{w:5});
    Z.forEach(z=>b+=dot(X(z[0]),Y(z[1]),5,'var(--card)',I));b+=hl(T(X(2090),Y(LB)+18,'limit by bytes: 1,263 µs',{a:'end',fs:12.5,w:700,fill:A})+T(X(1230),Y(lc(1230))-24,'limit by calculations',{a:'end',fs:12.5,w:700,fill:P}));
    return CUW.svg(W,H,b,'Measured: '+Z.map(z=>z[0]+' calculations '+Math.round(z[1])+' µs').join('; '))});

  fig('mk-shares',W=>CUW.bars({width:W,bars:[{name:'thread blocks of 256',us:D.shapes[0],limit:LB},{name:'thread blocks of 32',us:D.shapes[1],limit:LB}]}));

  // ---- two memories
  fig('mk-l2',W=>{const cx=W/2,bw=Math.min(W-2,330),x=(W-bw)/2;const box=(y,h,c,a,t)=>rect(x,y,bw,h,mix(c,16),c,{rx:9})+T(cx,y+21,a,{a:'middle',fs:13.5,w:700})+T(cx,y+40,t,{a:'middle',fs:12.5});
    const ar=(y1,y2,w,c)=>'<path d="M'+r1(cx-w/2)+' '+(y1+12)+'L'+r1(cx-w/2-7)+' '+(y1+12)+'L'+cx+' '+y1+'L'+r1(cx+w/2+7)+' '+(y1+12)+'L'+r1(cx+w/2)+' '+(y1+12)+'L'+r1(cx+w/2)+' '+(y2-12)+'L'+r1(cx+w/2+7)+' '+(y2-12)+'L'+cx+' '+y2+'L'+r1(cx-w/2-7)+' '+(y2-12)+'L'+r1(cx-w/2)+' '+(y2-12)+'Z" fill="'+mix(c,50)+'" stroke="'+c+'"/>';
    const b=box(1,52,G,'the threads','on the 170 SMs')+ar(56,112,56,P)+T(cx+46,88,'7.0 TB per second',{fs:12.5,w:700})+box(116,52,P,'L2 cache, on the chip','100.7 MB: what was used lately')+ar(171,227,13.6,A)+T(cx+46,203,'1.70 TB per second',{fs:12.5,w:700})+box(231,52,A,'device memory','32 GB: all your arrays');return CUW.svg(W,285,b,'The threads get bytes from the L2 cache at 7.0 TB per second; what is not there comes from device memory at 1.70')});

  // ---- the times over the size, both axes in steps of ten
  fig('mk-sizes',W=>{const Z=D.sizes.filter(z=>z[0]>=1000),H=320,x0=46,y0=22,pw=W-x0-14,ph=H-y0-42,lg=Math.log10,X=v=>x0+pw*(lg(v)-3)/(lg(4e8)-3),Y=v=>y0+ph*(1-(lg(v)+1)/(lg(3000)+1));let b=T(0,12,'µs',{fs:12,fill:M});
    [.1,1,10,100,1000].forEach(v=>b+=line(x0,Y(v),W-14,Y(v))+T(x0-6,Y(v)+4,num(v),{a:'end',fs:12,fill:M}));[[1e3,'1,000'],[1e4,'10,000'],[1e5,'100,000'],[1e6,'1 million'],[1e7,'10 M'],[1e8,'100 M']].forEach(([v,t],i)=>{if(W>=430||i!==1)b+=T(X(v),y0+ph+16,W<430&&i===2?'100 k':W<430&&i===3?'1 M':t,{a:'middle',fs:12,fill:M})});b+=T(x0+pw/2,H-5,'numbers (M: million)',{a:'middle',fs:12.5});
    const lim=n=>8*n/(8*n<88e6?L2:MEM)*1e6,q=[];for(let e=5;e<=lg(N)+1e-9;e+=.02)q.push([X(10**e),Y(lim(10**e))]);b+=poly(q,A,{w:2,d:1});[[2,B],[1,G]].forEach(([c,s])=>{b+=poly(Z.map(z=>[X(z[0]),Y(z[c])]),s,{w:1.6})+Z.map(z=>dot(X(z[0]),Y(z[c]),c===1?4.6:3,s)).join('')});
    b+=hl(T(X(2.6e8),Y(42),'nothing',{a:'end',fs:13,w:700,fill:B})+T(X(6e7),Y(900),'the squares',{a:'end',fs:13,w:700,fill:G})+T(X(9e5),Y(.32),'limit by bytes',{fs:13,w:700,fill:A}));return CUW.svg(W,H,b,'Time of the squares and of a kernel that does nothing: '+Z.map(z=>z[0]+' numbers '+z[1]+' and '+z[2]+' µs').join('; '))});

  // ---- four bills of the squares
  const Z8=n=>D.sizes.find(z=>z[0]===n),E8=[['268 million',{s:Z8(N)[2],b:LB,c:C1,m:D.t[2]},'1,048,576 thread blocks of 256 threads. The bytes are the longest entry.'],['the same in 32s',{s:D.empty32,b:LB,c:C1,m:D.shapes[1]},'8,388,608 thread blocks of 32 threads. The start is the longest entry; bytes and calculations have not changed.'],['10 million',{s:Z8(1e7)[2],b:8e7/L2*1e6,c:1e7/CAL*1e6,m:Z8(1e7)[1]},'39,063 thread blocks of 256 threads, bytes from the L2 cache. The start is the longest entry.']];let k8=0;
  const d8=()=>{$('mk-b8').innerHTML=E8.map((e,i)=>'<button data-m="'+i+'"'+(i===k8?' class="on"':'')+'>'+e[0]+'</button>').join('');$('mk-bill8').innerHTML=bill(RD.width($('mk-bill8')),E8[k8][1]);$('mk-b8say').textContent=E8[k8][2]};$('mk-b8').addEventListener('click',e=>{const q=e.target.closest('button');if(q){k8=+q.dataset.m;d8()}});stat.push(d8);

  // ---- the live box
  const CA=[...Array(49)].map((_,i)=>i<49?Math.round(2**(i/4)):0),NU=[...Array(25)].map((_,i)=>Math.round(Number((10**(3+i/4)).toPrecision(2)))),S={by:8,ca:0,nu:22};NU[22]=N;
  const start=n=>{const Z=D.sizes;if(n<=Z[0][0])return Z[0][2];for(let i=1;i<Z.length;i++)if(n<=Z[i][0]){const p=Z[i-1],q=Z[i],f=(n-p[0])/(q[0]-p[0]);return p[2]+f*(q[2]-p[2])}const z=Z[Z.length-1];return z[2]*n/z[0]};
  const MEAS=[{name:'the squares',bytes:8*N,calculations:N,us:D.ladder[0][1]},{name:'512 calculations for each number',bytes:8*N,calculations:512*N,us:D.ladder.find(z=>z[0]===512)[1]},{name:'2,048 calculations for each number',bytes:8*N,calculations:2048*N,us:D.ladder.find(z=>z[0]===2048)[1]},{name:'the squares, thread blocks of 32',bytes:8*N,calculations:N,us:D.shapes[1],kind:'wrong'},{name:'matmul of 4,096, a first kernel (lesson 8)',bytes:3*4096*4096*4,calculations:2*4096**3,us:D.matmul[0],kind:'wrong'},{name:'the same matmul by NVIDIA’s library',bytes:3*4096*4096*4,calculations:2*4096**3,us:D.matmul[1],kind:'kernel'}];
  window.MKL=(by,ca,n)=>{const bytes=by*n,small=bytes<88e6,mid=!small&&bytes<250e6,b=bytes/(small?L2:MEM)*1e6,c=ca*n/CAL*1e6;return {bytes,small,mid,b,c,s:start(n),least:Math.max(b,c)}};
  function live(){const ca=CA[S.ca],n=NU[S.nu],r=MKL(S.by,ca,n);$('mk-cav').textContent=num(ca);$('mk-nuv').textContent=num(n);
    const who=r.s>r.least?'The start is the longest entry. Look at the number of thread blocks ('+num(Math.ceil(n/256))+') before you look at the kernel.':r.b>=r.c?'The bytes are the longest entry. Fewer calculations would not help.':'The calculations are the longest entry. Fewer bytes would not help.';
    $('mk-res').innerHTML='<p class="say'+(r.s>r.least?' bad':'')+'">'+who+(r.mid?' (Between 88 and 250 MB a part may come from the cache, and the kernel can be faster than this.)':'')+'</p><p class="small" style="margin:8px 0 0">All bytes together: <b class="all">'+(r.bytes>=1e9?(r.bytes/1e9).toFixed(2)+' GB':r.bytes>=1e6?(r.bytes/1e6).toFixed(1)+' MB':num(r.bytes))+'</b>, from '+(r.small?'the L2 cache, if they were used just before':r.mid?'device memory and in part from the L2 cache':'device memory')+'.</p>';
    $('mk-bill').innerHTML=bill(RD.width($('mk-bill')),{s:r.s,b:r.b,c:r.c});
    const el=$('mk-roof'),W=RD.width(el),lg=Math.log10,H=Math.max(230,Math.min(330,W*.6)),px=54+(lg(ca/S.by)-lg(.05))/(lg(2000)-lg(.05))*(W-64);el.innerHTML=CUW.limits({width:W,memory:r.small?L2:MEM,from:.05,to:2000,points:r.small?[]:MEAS,note:r.small?'Your arrays fit into the L2 cache, so the rising line is the one of the cache. The measured kernels are left out: theirs do not fit.':''}).replace(/<\/svg>\s*$/,line(px,22,px,22+H,I,{w:2})+hl(T(px>W-60?px-6:px+6,33,'yours',{a:px>W-60?'end':'start',fs:13,w:700}))+'</svg>')}
  const by=$('mk-by'),dby=()=>{by.innerHTML=[4,8,12,16].map(v=>'<button data-m="'+v+'"'+(v===S.by?' class="on"':'')+'>'+v+'</button>').join('')};dby();by.addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;S.by=+q.dataset.m;dby();live()});
  $('mk-ca').addEventListener('input',e=>{S.ca=+e.target.value;live()});$('mk-nu').addEventListener('input',e=>{S.nu=+e.target.value;live()});stat.push(live);$('mk-roofbox').addEventListener('toggle',live);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
