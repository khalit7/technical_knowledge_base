// The figures of lesson 11, 2D: the course's shared drawings (OSW) and 40_js_ma_data.js (MAD, recorded runs and the world's heap).
(function(){
  if(!window.OSW||!window.RD||!window.MAD)return;const $=id=>document.getElementById(id),T=OSW.text,D=MAD,P='var(--c1)',W0='var(--c5)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',N='var(--c2)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('ma-strip').innerHTML=OSW.strip({lesson:11});$('ma-place').textContent=OSW.place(11);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o)),num=OSW.num;
  const COL={weights:P,batch:N,metrics:K,grads:G,names:W0,loss:R,plot:R};

  // ---- the five moments
  fig('ma-hero',W=>{const X=v=>v/440*(W-4),Q=['at the start','200,000 records','nine of ten freed','a block of 200 MB','the block freed'];let y=2,b='';
    D.puzzle.forEach((v,i)=>{b+=T(2,y+13,Q[i],{fs:13,w:700});y+=19;b+=rect(2,y,X(v),26,'none',P,{rx:3,sw:1.6})+rect(2,y,X(D.need[i]),26,mix(P,55),P,{rx:3});b+=T(2,y+42,'in frames '+v+' MB',{w:700})+T(W-2,y+42,'needs '+D.need[i]+' MB',{a:'end'});y+=56});
    return svg(W,y,b,'In frames and still needed, in MB: '+D.puzzle.map((v,i)=>Q[i]+' '+v+' and '+D.need[i]).join('; '))});

  // ---- eight records two ways
  fig('ma-ways',W=>{const g=6,cw=(W-2-3*g)/4,h=34,u=cw/4096;let b='',y=0;const frame=(i,yy)=>rect(1+(i%4)*(cw+g),yy,cw,h,'none',M,{rx:3});
    b+=T(1,13,'one heap: 3 pages',{fs:13,w:700});y=22;for(let i=0;i<3;i++)b+=frame(i,y);for(let k=0;k<8;k++){let a=k*1056,e=a+1040;while(a<e){const p=Math.floor(a/4096),z=Math.min(e,(p+1)*4096);b+=rect(1+p*(cw+g)+(a-p*4096)*u,y+4,(z-a)*u,h-8,mix(P,50),'none',{rx:1.5});a=z}}
    y+=h+26;b+=T(1,y,'a mapping each: 8 pages',{fs:13,w:700});y+=9;for(let i=0;i<8;i++){const yy=y+Math.floor(i/4)*(h+g);b+=frame(i,yy)+rect(1+(i%4)*(cw+g),yy+4,1000*u,h-8,mix(N,60),'none',{rx:1.5})}
    return svg(W,y+2*h+g+2,b,'Eight records of 1,000 bytes: 3 pages side by side on a heap, 8 pages with a mapping for each')});

  // ---- the heap of 28 units: owner of each unit
  const place=o=>{const u=Array(28).fill(null);Object.entries(o).forEach(([n,[a,l]])=>{for(let i=a;i<a+l;i++)u[i]=n});return u},ALL=D.heap.place;
  const holesOf=u=>{const r=[];let i=0;while(i<28){if(u[i]){i++;continue}let j=i;while(j<28&&!u[j])j++;r.push([i,j-i]);i=j}return r};
  const heap=(u,W,y0,per,o)=>{o=o||{};const cw=(W-2)/per,ch=o.h||34;let b='';for(let i=0;i<28;i++){const n=u[i],x=1+(i%per)*cw,y=y0+Math.floor(i/per)*(ch+(o.gap||7)),c=n?COL[n]:L,lit=o.lit&&o.lit(i);b+=rect(x+1,y,cw-2,ch,n?mix(c,30):lit?'var(--hl)':'none',n?c:M,{rx:3,d:!n,sw:lit?2:1.1,c:lit?'rd-new':''})+(o.nr===false?'':mid(x+cw/2,y+ch/2+4,i,{fs:11.5,fill:n?I:M}))}return {b:b,h:Math.ceil(28/per)*(ch+(o.gap||7))}};
  const legend=(ns,W,y)=>{let x=1,b='';ns.forEach(n=>{const w=n.length*7.2+26;if(x+w>W){x=1;y+=19}b+=rect(x,y-10,12,12,n==='free'?'none':mix(COL[n],30),n==='free'?M:COL[n],{rx:2,d:n==='free'})+T(x+17,y,n,{fs:12.5});x+=w});return {b:b,y:y+8}};
  const wo=(...x)=>{const o=Object.assign({},ALL);x.forEach(n=>delete o[n]);return o},SA=[[ALL,[],'the start'],[wo('batch'),[8,5],'free batch'],[Object.assign(wo('batch'),{loss:[8,3]}),[8,3],'take 3 units: loss'],[wo('batch'),[8,5],'free loss'],[wo('batch','metrics'),[8,11],'free metrics'],[Object.assign(wo('batch','metrics'),{plot:[8,7]}),[8,7],'take 7 units: plot']];
  window.MA_LISTS=SA.map(s=>holesOf(place(s[0])));
  const dA=i=>{const el=$('ma-dr-a'),W=RD.width(el),[o,[a,l],t]=SA[i],u=place(o);let b=T(1,14,t,{fs:14,w:700,fill:I}),y=26;const h=heap(u,W,y,7,{lit:k=>l&&k>=a&&k<a+l});b+=h.b;y+=h.h+8;const q=legend(Object.keys(o).concat('free'),W,y+4);b+=q.b;y=112+88;y=Math.max(y,q.y)+20;
    b+=T(1,y,'the free list',{fs:13,w:700});y+=9;let x=1;holesOf(u).forEach(([s,n])=>{const w=82;b+=rect(x,y,w,32,mix(M,10),M,{rx:5,d:1})+mid(x+w/2,y+21,s+': '+n,{fs:14,w:700});x+=w+10});
    el.innerHTML=svg(W,y+36,b,t+'. Free list: '+holesOf(u).map(q=>q.join(': ')).join(', '))};
  const aA=RD.anim({card:'ma-fig-a',ctl:'ma-ctl-a',n:6,ms:5000,label:'Step of the free list',list:'ma-sx-a',draw:dA});

  // ---- holes, pages
  fig('ma-holes',W=>{const u=place(wo('batch','grads')),h=heap(u,W,0,7);let y=h.h+12,b=h.b;const q=legend(['weights','metrics','names','free'],W,y);b+=q.b;y=q.y+14;b+=T(1,y+6,'wanted: 7 in a row',{fs:13,w:700});y+=14;const cw=(W-2)/7;for(let i=0;i<7;i++)b+=rect(2+i*cw,y,cw-2,28,mix(R,20),R,{rx:3});return svg(W,y+31,b,'Weights at 0 to 7, metrics at 13 to 18, names at 23 and 24. Holes of 5, 4 and 3 units; 7 in a row are wanted')});
  fig('ma-pages',W=>{const u=place({names:ALL.names}),cols=W>330?4:2,g=10,pw=(W-2-(cols-1)*g)/cols,cw=pw/4;let b='',H=0;for(let p=0;p<7;p++){const x=1+(p%cols)*(pw+g),y=Math.floor(p/cols)*66,used=p>4;b+=T(x,y+13,'page '+p,{w:700,fill:I})+rect(x,y+19,pw,36,used?'none':mix(G,9),used?W0:G,{rx:4,d:!used,sw:used?2.2:1.1});for(let k=0;k<4;k++)if(u[p*4+k])b+=rect(x+k*cw+3,y+23,cw-6,28,mix(W0,55),W0,{rx:2});if(!used)b+=mid(x+pw/2,y+41,'empty',{fill:M});H=y+58}return svg(W,H,b,'Seven pages of 4 units. Pages 0 to 4 are empty, page 5 holds unit 23 and page 6 unit 24, both of names')});
  fig('ma-keep',W=>{const Q=[[0,'none kept'],[1,'only the last'],[2000,'every 100th'],[20000,'every 10th'],[50000,'every 4th']],x0=98,X=v=>v/225*(W-x0-40);let b='',y=1;Q.forEach(([k,t])=>{const v=D.keep[k];b+=T(1,y+16,t,{fs:12.5,w:k===20000?700:400});b+=rect(x0,y,Math.max(1,X(v[1])),23,'none',P,{rx:3,sw:1.5})+rect(x0,y,Math.max(1,X(v[2])),23,mix(P,55),P,{rx:3})+T(W-2,y+16,v[2],{a:'end',w:700});y+=31});return svg(W,y,b,'In frames after freeing and after malloc_trim: '+Q.map(([k,t])=>t+' '+D.keep[k][1]+' and '+D.keep[k][2]).join('; '))});

  // ---- three blocks of 1,000,000 bytes
  fig('ma-again',W=>{const Q=[['block 1','a mapping from the kernel','goes back',N,246],['block 2','the heap grows','stays on the heap',P,242],['block 3','the same place on the heap','stays on the heap',P,0]];let b='',y=1;
    Q.forEach(([t,s,e,c,f],i)=>{b+=rect(1,y,W-2,74,mix(c,14),c,{rx:6})+T(12,y+20,t,{fs:14,w:700})+T(W-12,y+20,f+' faults',{a:'end',fs:14,w:700})+T(12,y+41,'taken: '+s)+T(12,y+61,'freed: '+e);y+=74;if(i<2){b+=OSW.arrow(20,y+2,20,y+26,{c:M,w:2});b+=T(36,y+18,i?'nothing to fetch':'glibc raises its border',{fill:M});y+=29}});
    return svg(W,y+2,b,'Block 1 is a mapping, 246 faults, given back. Block 2 comes from the heap, 242 faults, stays. Block 3 gets the same place, 0 faults')});

  // ---- arenas with a survivor each
  fig('ma-arena',W=>{const g=14,w=(W-2-g)/2,c=w/8,ch=Math.min(14,c),S=[9,38,3,52];let b='';for(let a=0;a<4;a++){const x=1+(a%2)*(w+g),y=Math.floor(a/2)*(8*ch+34);b+=T(x,y+13,'arena '+(a+1),{w:700});for(let p=0;p<64;p++)b+=rect(x+(p%8)*c+.8,y+20+Math.floor(p/8)*ch+.8,c-1.6,ch-1.6,p===S[a]?W0:'none',p===S[a]?W0:M,{rx:1.5,sw:p===S[a]?1.5:.6})}return svg(W,2*(8*ch+34)-6,b,'Four arenas of 64 pools. In each, one pool holds a survivor, so no arena can go back')});

  // ---- eight heaps or one
  fig('ma-heaps',W=>{let b='',y=1;const bar=(yy,t,marks)=>{const x=74,w=W-x-2;b+=T(1,yy+13,t,{fs:12})+rect(x,yy,w,18,'none',P,{rx:3,d:1});marks.forEach(m=>{b+=rect(x+m*w-5,yy+1.5,4,15,W0,W0,{rx:1})})};
    b+=T(1,y+13,'a heap for each thread',{fs:13,w:700})+T(W-1,y+13,D.threads.many[3]+' MB',{a:'end',fs:13,w:700});y+=22;for(let i=0;i<8;i++){bar(y,'thread '+(i+1),[1]);y+=23}
    y+=16;b+=T(1,y+13,'one heap for all',{fs:13,w:700})+T(W-1,y+13,D.threads.one[3]+' MB',{a:'end',fs:13,w:700});y+=22;bar(y,'threads 1-8',[.93,.94,.95,.96,.97,.98,.99,1].map((v,i)=>.79+.03*i));return svg(W,y+22,b,'Eight heaps with one survivor at the end of each: '+D.threads.many[3]+' MB in frames. One heap with eight survivors: '+D.threads.one[3]+' MB')});

  // ---- the same record in four libraries
  fig('ma-classes',W=>{const B={glibc:D.other.glibc.usable+8,tcmalloc:D.other.tcmalloc.usable,mimalloc:D.other.mimalloc.usable,jemalloc:D.other.jemalloc.usable},X=v=>v/1300*(W-4);let b='',y=1;Object.entries(B).forEach(([k,v])=>{b+=T(1,y+13,k,{fs:13,w:700})+T(W-2,y+13,num(v)+' bytes',{a:'end',w:600});y+=19;b+=rect(1,y,X(v),24,'none',N,{rx:3,sw:1.6})+rect(1,y,X(1033),24,mix(P,45),P,{rx:3});y+=37});return svg(W,y-6,b,'Block for a record of 1,033 bytes: '+Object.entries(B).map(q=>q.join(' ')).join(', '))});

  // ---- the caching allocator, worked by hand
  const SB=[['three tensors of 6 MiB',[[['a',6],['b',6],['c',6],[0,2]]]],['del a, c',[[[0,6],['b',6],[0,8]]]],['a tensor of 9 MiB: a second segment',[[[0,6],['b',6],[0,8]],[['d',9],[0,11]]]],['nothing to give back: b is in the first segment',[[[0,6],['b',6],[0,8]],[['d',9],[0,11]]],1],['del b, d',[[[0,20]],[[0,20]]]],['empty_cache()',[]]];
  window.MA_GPU=SB.map(s=>[s[1].flat().reduce((t,[n,v])=>t+(n?v:0),0),s[1].length*20]);
  const dB=i=>{const el=$('ma-dr-b'),W=RD.width(el),[t,S,x]=SB[i],[al,re]=MA_GPU[i],X=v=>v/40*(W-4),CB={a:P,b:W0,c:G,d:N};let b=T(1,14,t,{fs:13.5,w:700}),y=26;[['allocated',al,mix(P,55),P],['reserved',re,mix(M,22),M]].forEach(([n,v,f,s])=>{b+=T(1,y+12,n,{w:600})+T(W-2,y+12,v+' MiB',{a:'end',w:700});y+=17;b+=rect(1,y,W-2,16,'none',L,{rx:3})+(v?rect(1,y,X(v),16,f,s,{rx:3,c:'rd-new'}):'');y+=25});y+=8;
    for(let k=0;k<2;k++){const s=S[k];b+=T(1,y+13,'segment '+(k+1),{w:700,fill:s?I:M});y+=19;if(!s)b+=rect(1,y,W-2,44,'none',L,{d:1})+mid(W/2,y+27,i===5?'given back to the driver':'not taken',{fill:M});else{let a=0;const u=(W-2)/20;s.forEach(([n,v])=>{b+=rect(1+a*u+1,y,v*u-2,44,n?mix(CB[n],38):x&&k===0?mix(R,12):'none',n?CB[n]:M,{d:!n,rx:4});b+=mid(1+(a+v/2)*u,y+(v*u<52?27:19),n||(v*u<52?v:'free'),{fs:13,w:n?700:400,fill:n?I:M})+(v*u<52?'':mid(1+(a+v/2)*u,y+36,v,{fs:12}));a+=v})}y+=56}
    el.innerHTML=svg(W,y-6,b,t+': allocated '+al+', reserved '+re+' MiB')};
  const aB=RD.anim({card:'ma-fig-b',ctl:'ma-ctl-b',n:6,ms:5200,label:'Step of the GPU memory',list:'ma-sx-b',draw:dB});

  // ---- three programs that grow
  fig('ma-growth',W=>{let b='',y=0;const x0=34,x9=W-52,H=104;[['leak',R],['cache',G],['holes',N]].forEach(([k,c],n)=>{const q=D.service[k],X=v=>x0+v/40*(x9-x0),Y=v=>y+24+(1-v/250)*(H-30);b+=T(x0,y+13,k,{fs:13.5,w:700});[0,100,200].forEach(v=>{b+=line(x0,Y(v),x9,Y(v),L)+T(x0-5,Y(v)+4,v,{a:'end',fill:M,fs:11.5})});
      const path=(j,d)=>'<path d="'+q.map((r,i)=>(i?'L':'M')+r1(X(r[0]))+' '+r1(Y(r[j]))).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(d?1.6:2.8)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';b+=path(1)+path(2,1)+q.map(r=>'<circle cx="'+r1(X(r[0]))+'" cy="'+r1(Y(r[1]))+'" r="3.6" fill="'+c+'"/>').join('');const t=D.trim[k];b+=line(x9+6,Y(t),x9+20,Y(t),I,3)+T(x9+24,Y(t)+4,t,{w:700,fs:12.5});y+=H});
    [5,10,20,30,40].forEach(v=>{b+=mid(x0+v/40*(x9-x0),y+12,v,{fill:M,fs:11.5})});b+=T(1,y+32,'solid: in frames, dashed: alive in Python',{fill:M,fs:12});return svg(W,y+38,b,['leak','cache','holes'].map(k=>k+', in frames and alive: '+D.service[k].map(r=>r[1]+' and '+r[2]+' after '+r[0]).join(', ')+'; after malloc_trim '+D.trim[k]).join('. '))});

  const all=()=>{stat.forEach(f=>f());};all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
