// The figures of lesson 22, 2D: the course's shared drawings (CUW) and 50_js_gr_data.js (GRD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.GRD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=GRD,C='var(--c1)',G='var(--c3)',P='var(--c4)',M='var(--mute)',LN='var(--line)',X='var(--bad)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('gr-strip').innerHTML=CUW.strip({lesson:22});$('gr-place').textContent=CUW.place(22);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?2:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,w)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(s||LN)+'" stroke-width="'+(w||1)+'"/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},arr=(x1,y1,x2,y2,c)=>CUW.arrow(x1,y1,x2,y2,{c,w:2});

  // ---- the kernels of one character, recorded
  fig('gr-hero',W=>{const end=D.line[D.line.length-1][1],k=(W-4)/end,rows=[['one launch after the other',D.line],['the same kernels, started with one call',D.graph]];let b='',y=0;
    rows.forEach(([n,S])=>{b+=T(1,y+14,n,{fs:13,w:700})+rect(2,y+22,W-4,40,'none',LN);S.forEach(([a,z])=>{b+=rect(2+a*k,y+22,Math.max(.8,(z-a)*k),40,G,'none',{rx:0})});const l=S[S.length-1][1];b+=line(2+l*k,y+18,2+l*k,y+68,'var(--c2)',2)+T(Math.min(W-2,2+l*k+(l*k<W/2?5:0)),y+81,'done at '+Math.round(l)+' µs',{fs:12.5,a:l*k<W/2?'start':'end'});y+=94});
    return CUW.svg(W,y,b,'Upper row: '+D.line.length+' kernels with gaps, done at '+Math.round(end)+' µs. Lower row: the same kernels close together, done at '+Math.round(D.graph[D.graph.length-1][1])+' µs.')});

  // ---- ten microseconds to scale
  const zoom=(id,ti,step)=>fig(id,W=>{const S=[];for(let t=0;t<10;t+=step)S.push({row:0,from:r1(t*10)/10,to:Math.min(10,t+D.kw),text:'',kind:'kernel'});return CUW.timeline({width:W,title:ti,rows:['kernel'],segments:S,end:10})});
zoom('gr-b2','One stream, no waiting',D.s1);
  // on paper: work 1, pause 1, an order takes o
  const paper=(id,ti,o,end)=>fig(id,W=>{const S=[];let free=0;for(let k=1;k<5;k++){const st=Math.max(k*o,free);S.push({row:0,from:(k-1)*o,to:k*o,text:String(k),kind:'host'},{row:1,from:st,to:st+1,text:String(k),kind:'kernel'});free=st+2}return CUW.timeline({width:W,title:ti,rows:['order','kernel'],segments:S,end})});
  paper('gr-q1','An order takes 1 µs: done at 8',1,14);paper('gr-q2','An order takes 3 µs: done at 13',3,14);

  // ---- how the card's part is measured (not to scale)
  fig('gr-q3',W=>{const L=W<400?70:78,w=W-L-4,x=f=>L+f*w,fs=W<400?11:12,h=28;let b=T(1,42,'processor',{fs:12.5,w:600})+T(1,92,'card',{fs:12.5,w:600});
    b+=rect(x(0),24,w*.05,h,mix(C,30),C)+rect(x(.09),24,w*.3,h,mix(C,14),C)+T(x(.24),42,'5 launches',{a:'middle',fs})+T(x(.42),42,'all orders given',{fs});
    b+=rect(x(.05),74,w*.45,h,mix(M,14),M)+T(x(.275),92,'long kernel',{a:'middle',fs});
    for(let i=0;i<5;i++)b+=rect(x(.53+i*.09),74,w*.045,h,mix(G,36),G);
    for(const [f,t,a] of [[.515,'mark 1','middle'],[.955,'mark 2','end']])b+=line(x(f),66,x(f),112,'var(--c2)',2)+T(a==='end'?W-2:x(f),126,t,{a,fs});
    b+=line(x(.515),136,x(.955),136,'var(--c2)',2)+T(x(.735),152,'measured: '+D.q100+' µs for 100',{a:'middle',fs,w:600});return CUW.svg(W,158,b,'The processor launches a long kernel, then 5 small ones while the long one works. The card passes mark 1 after the long kernel, runs the small kernels with pauses, and passes mark 2.')});

  // ---- recording, step by step
  function rec(W,s){const lw=Math.min(150,W*.36),lx=(W-lw)/2,cw=Math.min(96,W*.25),fs=W<400?11.5:12.5,h=26;let b=T(1,14,'processor',{fs:13,w:700})+T(W/2,14,s?'the list':'',{fs:13,w:700,a:'middle'})+T(W-1,14,'card',{fs:13,w:700,a:'end'});
    const N=['launch 1','launch 2','launch 3','...','launch 100'],y=i=>26+i*(h+6),go=s>2;
    b+=rect(W-cw,26,cw,h*5+24,go?mix(G,30):'none',G,{rx:7,sw:go?2.2:1,d:!go});
    if(s===0){b+=T(1,52,'launch',{fs})+T(1,72,'launch',{fs})+T(1,92,'launch ...',{fs})+arr(cw-14,60,W-cw-6,60,C)+arr(cw-14,86,W-cw-6,86,C)+T(W/2,48,'one order each',{fs,a:'middle'})}
    else{N.forEach((t,i)=>{b+=rect(lx,y(i),lw,h,mix(P,s===1?12:26),P,{rx:5,d:s===1,c:s===1?'rd-new':''})+T(W/2,y(i)+17,t,{a:'middle',fs})});
      if(s===1)b+=T(1,52,'launch',{fs})+T(1,72,'launch',{fs})+T(1,92,'launch ...',{fs})+(lx>cw*.55?arr(Math.min(58,lx-22),68,lx-5,68,C):'');
      if(s===2)b+=T(1,60,'checked,',{fs})+T(1,78,'prepared',{fs});
      if(go)b+=T(1,60,'one call',{fs,w:700})+arr(Math.min(56,lx-22),76,lx-5,76,C)+arr(lx+lw+3,y(2)+13,W-cw-4,y(2)+13,C)}
    b+=T(W-cw/2,92,go?'working':s?'nothing':'works,',{a:'middle',fs})+T(W-cw/2,110,go?'':s?'to do':'pauses',{a:'middle',fs});const v=[0,0,0,100,200][s],yy=26+5*(h+6)+22;b+=T(W/2,yy,'x[5] = '+v,{a:'middle',fs:15,w:700});return CUW.svg(W,yy+8,b,['Orders go one by one from the processor to the card','Each launch is written on the list; the card has nothing to do','The list of 100 launches is ready','One call; the card works through the list','One more call'][s]+'; x[5] is '+v)}

  // ---- the live box: the rule of the lesson
  const f0=v=>v>=100?num(Math.round(v)):String(Math.round(v*10)/10);
  function live(){const k=+$('gr-lk').value,w=+$('gr-lw').value,p=+$('gr-lp').value,a=k*Math.max(w+1.5,p),g=k*(w+.2),el=$('gr-live');$('gr-lkv').textContent=k;
    el.innerHTML=CUW.bars({width:RD.width(el),bars:[{name:'line by line',us:a,kind:'wait'},{name:'one graph',us:g,kind:'kernel'}]});
    $('gr-lsay').textContent='Line by line, '+(p>w+1.5?'the processor is the slower side: '+k+' × '+p:'the card is the slower side: '+k+' × ('+w+' + 1.5)')+' = '+f0(a)+' µs. As a graph: '+k+' × ('+w+' + 0.2) = '+f0(g)+' µs. Saved: '+(100*(a-g)/a<1?'under 1':Math.round(100*(a-g)/a))+' %.'}
  ['gr-lk','gr-lw','gr-lp'].forEach(id=>$(id).addEventListener('input',live));stat.push(live);

  // ---- one entry and what it points to
  fig('gr-e1',W=>{const w=W*.47,x2=W*.6,w2=W-x2-1,R=[['kernel: times',0],['16 thread blocks',0],['256 threads each',0],['x: address 81920',1],['y: address 98304',2],['a: 3',0],['n: 4096',0]],h=25,fs=W<400?11.5:12.5;let b=T(1,14,'the entry',{fs:13,w:700})+T(x2,14,'memory of the card',{fs:13,w:700});
    R.forEach(([t],i)=>{b+=rect(1,22+i*h,w,h-3,mix(P,20),P,{rx:4})+T(9,38+i*h,t,{fs})});const box=(y,n,t,c)=>rect(x2,y,w2,46,mix(c,22),c,{rx:6})+T(x2+w2/2,y+19,n,{a:'middle',fs,w:700})+T(x2+w2/2,y+37,t,{a:'middle',fs:11.5});
    b+=box(60,'81920','2 2 2 2 ...',C)+box(122,'98304','results',G)+arr(w+3,33+3*h,x2-3,88,C)+arr(w+3,33+4*h,x2-3,140,G);return CUW.svg(W,22+7*h,b,'The entry holds: '+R.map(r=>r[0]).join(', ')+'. The two addresses point to places in the memory of the card.')});

  // ---- where the three launches went
  fig('gr-o1',W=>{const w=W*.4,x2=W-w-1,fs=W<400?11.5:12.5,h=34;let b=T(1,14,'your lines',{fs:13,w:700})+T(x2,14,'where they went',{fs:13,w:700});[['add 1, in s','the list, entry 1',P],['add 10, no stream','runs at once, one time',X],['add 100, in s','the list, entry 2',P]].forEach(([a,t,c],i)=>{const y=24+i*(h+12);b+=rect(1,y,w,h,mix(C,14),C,{rx:6})+T(1+w/2,y+21,a,{a:'middle',fs})+arr(w+4,y+h/2,x2-3,y+h/2,c)+rect(x2,y,w,h,mix(c,24),c,{rx:6})+T(x2+w/2,y+21,t,{a:'middle',fs:W<400?11:fs})});
    const y=24+3*(h+12)+8;b+=T(1,y+8,'recording: + 10',{fs:12.5})+T(1,y+27,'each start: + 1 + 100 = + 101',{fs:12.5});return CUW.svg(W,y+34,b,'add 1 and add 100 are entries of the list; add 10 ran at once, a single time')});

  // ---- the overwritten output
  function trap(W,s){const fs=W<400?11.5:12.5,cl=s===3,L=['n','␣',':',':'],w=W*.42,x2=W-w-1,h=32;let b=T(1,14,'the list kept',{fs:13,w:700})+T(x2,14,cl?'places on the card':'the output place',{fs:13,w:700});const E=['kept[0]','kept[1]','...','kept[39]'],m=[1,2,4,4][s];
    E.forEach((e,i)=>{const y=24+i*(h+8);if(i>=m)return;b+=rect(1,y,w,h,mix(C,16),C,{rx:6,c:i===m-1&&s<3?'rd-new':''})+T(1+w/2,y+20,e,{a:'middle',fs});if(cl)b+=rect(x2,y,w,h,mix(G,26),G,{rx:6,c:'rd-new'})+T(x2+w/2,y+21,['n','␣','...',':'][i],{a:'middle',fs:15,w:700});if(!(i===2&&!cl))b+=arr(w+4,y+h/2,x2-4,cl?y+h/2:84+(i-1.5)*7,cl?G:C)});
    if(!cl)b+=rect(x2,54,w,60,mix(s===2?X:G,26),s===2?X:G,{rx:7,sw:2,c:'rd-new'})+T(x2+w/2,92,L[s],{a:'middle',fs:24,w:700});const N=['One entry, one place.','Two entries, the same place.','40 entries, one place: 40 colons.','40 entries, 40 places: the text.'][s];b+=T(W/2,204,N,{a:'middle',fs:13,w:600});return CUW.svg(W,212,b,N)}

  // ---- five texts in the graph for eight; memory
  fig('gr-p1',W=>{const x0=26,c=Math.min(38,(W-x0-2)/8),h=24;let b='';[1,2,4,8].forEach((n,r)=>{const y=2+r*(h+7),on=n===8;b+=T(1,y+16.5,String(n),{fs:13,w:on?700:0});for(let i=0;i<n;i++)b+=rect(x0+c*i+1.5,y,c-3,h,on?(i<5?mix(G,44):'none'):mix(M,10),on?(i<5?G:M):LN,{rx:4,d:on&&i>4})+(on?T(x0+c*(i+.5),y+16.5,i<5?String(i+1):'–',{a:'middle',fs:12.5}):'')});b+=T(1,4*(h+7)+14,'16 and 32: not drawn',{fs:12,fill:M});return CUW.svg(W,4*(h+7)+20,b,'Graphs for 1, 2, 4 and 8 texts. Five texts fill five places of the graph for eight; three stay empty.')});
  fig('gr-p2',W=>{const N=[32,16,8,4,2,1],mx=D.mem[0].reduce((a,b)=>a+b),k=(W-4)/mx;let b='';[['a pool for each',D.mem[0]],['one pool, the largest first',D.mem[1]]].forEach(([t,v],r)=>{const y=r*62,s=v.reduce((a,b)=>a+b);b+=T(1,y+14,t+': '+Math.round(s/1e6)+' MB',{fs:13,w:600});let x=2;v.forEach((m,i)=>{if(!m)return;const w=m*k;b+=rect(x+.5,y+22,w-1,28,mix(P,i%2?18:34),P,{rx:2})+(w>17?T(x+w/2,y+40.5,String(N[i]),{a:'middle',fs:12.5}):'');x+=w})});b+=T(1,136,'The number in a piece: the size of its graph.',{fs:12,fill:M});return CUW.svg(W,142,b,'A pool for each graph: '+Math.round(mx/1e6)+' MB together; one shared pool: '+Math.round(D.mem[1].reduce((a,b)=>a+b)/1e6)+' MB')});

  // ---- the share that is saved
  fig('gr-n1',W=>{let b='',x0=78,w=W-x0-50;D.batch.forEach(([n,a,g],i)=>{const y=i*34,q=(a-g)/a;b+=T(1,y+18,num(n)+(n===1?' text':' texts'),{fs:12.5})+rect(x0,y+3,w,22,mix(G,18),LN)+rect(x0+w*(1-q),y+3,Math.max(1.5,w*q),22,mix(P,60),P)+T(W-2,y+18,q<.1?(100*q).toFixed(1)+' %':Math.round(100*q)+' %',{a:'end',fs:12.5,w:600})});return CUW.svg(W,D.batch.length*34,b,D.batch.map(([n,a,g])=>n+' texts: '+(100*(a-g)/a).toFixed(1)+' % saved').join('; '))});

  const an=[['rec',5,rec],['trap',4,trap]].map(([k,n,f])=>{const el=$('gr-dr-'+k);return RD.anim({card:'gr-fig-'+k,ctl:'gr-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:4200,label:'Step',list:'gr-sx-'+k})});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();an.forEach(a=>a.redraw())});
})();
