// The figures of lesson 9, 2D: the course's shared drawings (OSW) and 40_js_pf_data.js (PFD, recorded runs and the world's fork).
(function(){
  if(!window.OSW||!window.RD||!window.PFD)return;const $=id=>document.getElementById(id),T=OSW.text,D=PFD,P='var(--c1)',W0='var(--c5)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',N='var(--c2)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('pf-strip').innerHTML=OSW.strip({lesson:9});$('pf-place').textContent=OSW.place(9);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.2});
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o)),num=OSW.num;

  // ---- promised against used, four moments
  fig('pf-hero',W=>{const X=v=>2+v/10300*(W-4),Q=['at the start','10 GB asked for','500 MB written','1,000 MB written'];let b=T(X(2097)+6,14,'may use 2,097 MB',{fill:R,w:600}),y=24;
    D.ten.forEach(([s,r],i)=>{b+=T(2,y+14,Q[i],{fs:13,w:700});y+=20;b+=rect(2,y,X(s)-2,30,C,P,{rx:3})+rect(2,y,Math.max(2,X(r)-2),30,mix(P,60),P,{rx:3})+line(X(2097),y-4,X(2097),y+34,R,2,1);b+=T(2,y+46,'promised '+num(s)+' MB',{})+T(W-2,y+46,'in frames '+num(r)+' MB',{a:'end',w:700});y+=62});
    return svg(W,y,b,'Promised and in frames, in MB: '+D.ten.map((q,i)=>Q[i]+' '+q[0]+' and '+q[1]).join('; '))});

  // ---- the notes against the table
  const TB={trainer:{0:5,1:6,2:4},evaluator:{0:3,1:0},notebook:{0:1,1:7}};
  const notes=(W,y,lit)=>{const w=(W-2)/4;let b=T(1,y+12,'the kernel\'s notes: promised to the trainer',{fs:13,w:700});y+=20;for(let p=0;p<4;p++)b+=rect(1+p*w,y,w-4,38,mix(K,lit===p?44:14),K,{rx:4,sw:lit===p?2.6:1.1})+mid(1+p*w+(w-4)/2,y+16,'page '+p,{w:lit===p?700:400})+mid(1+p*w+(w-4)/2,y+31,(p*100)+' to '+(p*100+99),{fill:M,fs:11.5});return {b:b,y:y+44}};
  fig('pf-notes',W=>{const n=notes(W,0,3);let y=n.y+24,b=n.b+T(1,y,'the trainer\'s page table',{fs:13,w:700}),w=Math.min(190,W*.52);y+=8;
    for(let p=0;p<4;p++){const f=TB.trainer[p],no=f===undefined;b+=rect(1,y,w,26,no?'none':mix(P,18),no?R:P,{rx:4,d:no,sw:no?1.8:1.1})+T(10,y+17.5,'page '+p,{w:600})+T(w-9,y+17.5,no?'no entry':'frame '+f,{a:'end',w:600,fill:no?R:I});y+=30}
    const x=w+22,q=para(x,y-106,'Frame 2 is still free. Nothing has been given yet.',W-x-2);b+=q.b;
    return svg(W,y+2,b,'Promised: pages 0 to 3. Page table: pages 0, 1, 2 in frames 5, 6, 4; page 3 has no entry')});

  // ---- the first touch, step by step
  const FA=[['the trainer','has pages 0, 1 and 2; page 3 is only promised',P],['the CPU','address 320 = page 3, place 20: no entry. It enters the kernel',M],['the kernel','is 320 promised? yes: page 3, 300 to 399',K],['the kernel','takes frame 2 and fills it with zeros',K],['the kernel','writes the entry: page 3 lies in frame 2',K],['the CPU','tries again: frame 2, place 20, so byte 220. The 7 is written',M]];
  const dA=i=>{const el=$('pf-dr-a'),W=RD.width(el),[who,t,c]=FA[i],q=para(12,40,t,W-26);let b=rect(1,1,W-2,64,mix(c,16),c,{sw:1.6,c:'rd-new'})+T(12,20,who,{fs:13.5,w:700})+q.b;const n=notes(W,76,i===2?3:-1);b+=n.b;
    const tb=JSON.parse(JSON.stringify(TB));if(i>3)tb.trainer[3]=2;const o={tables:tb,frames:8,width:W,what:i<3?{2:'free'}:i===3?{2:'zeros'}:i===4?{2:'trainer: zeros'}:{2:'trainer: 7'}};if(i>3)o.lit={who:'trainer',page:3};if(i===3)o.copied=[];if(i===5){o.address=320;o.bytes=100}
    el.innerHTML=svg(W,n.y+6,b,who+': '+t)+OSW.pages(o)};
  const aA=RD.anim({card:'pf-fig-a',ctl:'pf-ctl-a',n:6,ms:5200,label:'Step of the first touch',list:'pf-sx-a',draw:dA});

  // ---- three sources
  fig('pf-three',W=>{const w=(W-2)*.36,x2=W-w-1,h=62;let b='',y=1;const row=(src,sub,c,mv,kind,kc)=>{b+=T(1,y+13,kind,{fs:13,w:700,fill:kc});y+=20;b+=rect(1,y,w,h,mix(c,16),c)+rect(x2,y,w,h,mix(P,20),P);const a=OSW.wrap(src,w-14,12.5);a.forEach((s,i)=>b+=mid(1+w/2,y+h/2+4+(i-(a.length-1)/2)*16,s,{w:600}));b+=mid(x2+w/2,y+27,'the page table',{w:600})+mid(x2+w/2,y+44,'names the frame',{});
      b+=arr(w+3,y+h-15,x2-2,y+h-15,c,2.4);const m=OSW.wrap(mv,W-2*w-14,12);m.forEach((s,i)=>b+=mid(W/2,y+h-24-(m.length-1-i)*14,s,{fs:12}));y+=h+16};
    row('a free frame','',G,'filled with zeros','new memory: minor',I);row('content in memory','',K,'nothing moves','a file, in memory: minor',I);row('content on the disk','',N,'fetched into a frame','a file, on the disk: major',R);
    b+=rect(1,y-6,W-2,30,mix(R,14),R)+mid(W/2,y+14,'meanwhile the process sleeps',{w:600});
    return svg(W,y+27,b,'New memory: a free frame filled with zeros, minor. A file in memory: its frame is entered, minor. A file on the disk: fetched, major, the process sleeps')});

  // ---- read against map
  fig('pf-two',W=>{const lw=(W-2)*.36,x2=W-lw-1,ch=27;let b='',y=1;const col=(x,t,s,c,ent)=>{b+=T(x,y+13,t,{fs:13,w:700})+T(x,y+29,s,{fill:M});ent.forEach((e,i)=>{b+=rect(x,y+36+i*(ch+3),lw,ch,e===null?'none':mix(c,24),e===null?L:c,{rx:4,d:e===null})+(e===null?mid(x+lw/2,y+54+i*(ch+3),'no entry',{fill:M}):mid(x+lw/2,y+54+i*(ch+3),e,{w:600}))})};
    const F=['page 0','page 1','page 2','page 3'],yy=i=>y+36+i*(ch+3)+ch/2;
    b+=T(1,y+13,'read',{fs:15,w:700,fill:P});y+=22;col(1,'the program','its own memory',P,['copy of 0','copy of 1','copy of 3']);col(x2,'the kernel','content of the file',K,F);[[0,0],[1,1],[3,2]].forEach(([f,t])=>{b+=arr(x2-2,yy(f),lw+4,yy(t),P)});b+=mid(W/2,y+29,'copies',{w:600});y+=36+4*(ch+3)+14;b+=line(0,y,W,y,L,1,1);y+=12;
    b+=T(1,y+13,'map',{fs:15,w:700,fill:K});y+=22;col(1,'the program','its page table',P,['entry 0','entry 1',null,'entry 3']);col(x2,'the kernel','content of the file',K,F);[0,1,3].forEach(f=>{b+=arr(lw+4,yy(f),x2-2,yy(f),K)});b+=mid(W/2,y+29,'names',{w:600});y+=36+4*(ch+3);
    return svg(W,y,b,'read: three pages are copied from the kernel into the program. map: three entries of the page table name the kernel\'s frames; page 2 has no entry yet')});

  // ---- shared, private: after the write
  fig('pf-who',W=>{const w=(W-2)*.31,x2=1+(W-2)*.37,fx=W-(W-2)*.42-1,fw=(W-2)*.42;let b='',y=1;const row=(t,sh)=>{b+=T(1,y+14,t,{fs:14,w:700});y+=24;const bx=(yy,n,c)=>rect(1,yy,w+10,40,mix(c,20),c)+T(10,yy+17,n,{fs:13,w:700})+T(10,yy+33,sh?'finds 22':n==='trainer'?'finds 11':'finds 22',{w:600});b+=bx(y,'trainer',P)+bx(y+50,'worker 0',W0);
      const fr=(yy,v,s,c)=>rect(fx,yy,fw,40,mix(c,24),c,{sw:1.8})+mid(fx+20,yy+26,v,{fs:16,w:700})+OSW.wrap(s,fw-46,12).map((q,i,a)=>T(fx+40,yy+24+(i-(a.length-1)/2)*15,q,{fs:12})).join('');
      if(sh){b+=fr(y+25,'22','the file\'s frame',K)+arr(w+13,y+20,fx-2,y+40,P)+arr(w+13,y+70,fx-2,y+50,W0)}else b+=fr(y,'11','the file\'s frame',K)+fr(y+50,'22','own copy',W0)+arr(w+13,y+20,fx-2,y+20,P)+arr(w+13,y+70,fx-2,y+70,W0);y+=108};
    row('shared mapping: the file holds 22',true);row('private mapping: the file holds 11',false);return svg(W,y-8,b,'Shared: trainer and worker 0 use the same frame, both find 22, the file holds 22. Private: the trainer finds 11 in the file\'s frame, worker 0 finds 22 in its own copy')});

  // ---- fork and copy-on-write by hand
  const F0=D.fork.rows,S=[{t:{trainer:F0[0].tables.trainer},w:{trainer:[0,1,2,3]},n:4,say:'before the fork'},{t:F0[0].tables,w:{},n:4,say:'after fork: no write marks'},{t:F0[1].tables,w:{'worker 0':[1]},n:5,cp:0,lit:['worker 0',1],say:'worker 0 wrote 134: copied'},{t:F0[2].tables,w:{'worker 0':[1],trainer:[1]},n:5,lit:['trainer',1],say:'trainer wrote 134: no copy'},{t:F0[3].tables,w:{'worker 0':[1],trainer:[1,3]},n:6,cp:1,lit:['trainer',3],say:'trainer wrote 334: copied'},{t:F0[4].tables,w:{'worker 0':[1,3],trainer:[1,3]},n:6,lit:['worker 0',3],say:'worker 0 wrote 334: no copy'}];
  window.PF_FORK=S;
  const dB=i=>{const el=$('pf-dr-b'),W=RD.width(el),s=S[i],g=14,w=(W-g-2)/2,use=f=>Object.keys(s.t).filter(n=>Object.values(s.t[n]).includes(f)),col=n=>n==='trainer'?P:W0;let b=T(1,15,s.say,{fs:14,w:700})+T(W-1,15,s.n+' frames in use',{a:'end',w:700,fs:13}),y=28;
    ['trainer','worker 0'].forEach((n,k)=>{const x=1+k*(w+g),t=s.t[n];b+=T(x,y+12,n,{fs:13,w:700})+T(x+w,y+12,t?'page table':'not there yet',{a:'end',fill:M});for(let p=0;p<4;p++){const yy=y+20+p*28;if(!t){b+=rect(x,yy,w,25,'none',L,{rx:4,d:1});continue}const f=t[p],two=use(f).length>1,on=s.lit&&s.lit[0]===n&&s.lit[1]===p,c=two?K:col(n),wm=(s.w[n]||[]).includes(p);
        b+=rect(x,yy,w,25,mix(c,on?46:18),c,{rx:4,sw:on?2.8:1.1,c:on?'rd-new':''})+T(x+8,yy+17,'page '+p,{w:600})+T(x+w-34,yy+17,(w<170?'':'frame ')+f,{a:'end',w:600})+rect(x+w-26,yy+4,18,17,wm?mix(G,40):'none',wm?G:M,{rx:3,d:!wm})+(wm?mid(x+w-17,yy+17,'w',{w:700}):'')}});
    y+=20+4*28+22;b+=T(1,y-4,'the eight frames',{fs:13,w:700});y+=6;const cw=(W-2)/4;for(let f=0;f<8;f++){const u=use(f),x=1+(f%4)*cw,yy=y+Math.floor(f/4)*48,c=u.length>1?K:u.length?col(u[0]):L,nw=s.cp===f;b+=rect(x,yy,cw-5,43,nw?'var(--hl)':u.length?mix(c,22):'none',c,{rx:4,d:!u.length,sw:nw?2.8:1.3,c:nw?'rd-new':''})+T(x+8,yy+17,f,{w:700,fs:13})+T(x+8,yy+34,nw?'new copy':u.length>1?'both':u[0]||'free',{fill:u.length?I:M,fs:12})}
    el.innerHTML=svg(W,y+94,b,s.say+'; '+Object.keys(s.t).map(n=>n+': '+Object.entries(s.t[n]).map(([p,f])=>'page '+p+' in frame '+f).join(', ')).join('; ')+'; '+s.n+' frames in use')};
  const aB=RD.anim({card:'pf-fig-b',ctl:'pf-ctl-b',n:6,ms:5600,label:'Step of the fork',list:'pf-sx-b',draw:dB});

  // ---- the workers' own memory
  fig('pf-grow',W=>{const x0=36,x9=W-10,H=224,y0=H-40,X=v=>x0+v/1000*(x9-x0),Y=v=>12+(1-v/150)*(y0-12);let b='';[0,50,100,150].forEach(v=>{b+=line(x0,Y(v),x9,Y(v),L)+T(x0-6,Y(v)+4,v,{a:'end',fill:M})});[0,250,500,750,1000].forEach(v=>{b+=mid(Math.min(X(v),W-18),y0+17,num(v),{fill:M})});
    [['list',N],['array',G]].forEach(([k,c])=>{const q=D.grow[k];b+='<path d="'+q.map((d,i)=>(i?'L':'M')+r1(X(d[0]))+' '+r1(Y(d[1]))).join('')+'" fill="none" stroke="'+c+'" stroke-width="2.6"/>'+q.map(d=>'<circle cx="'+r1(X(d[0]))+'" cy="'+r1(Y(d[1]))+'" r="4" fill="'+c+'"/>').join('')});
    b+=T(x9,Y(133)+22,'names in a list: 133 MB',{a:'end',w:600})+T(x9,Y(52)-10,'names in one array: 52 MB',{a:'end',w:600})+T(x0+4,Y(150)+13,'MB',{fill:M})+mid((x0+x9)/2,H-5,'batches delivered',{fill:M});
    return svg(W,H,b,'Own memory of worker 0 in MB. List: '+D.grow.list.map(d=>d[1]+' after '+d[0]).join(', ')+'. Array: '+D.grow.array.map(d=>d[1]+' after '+d[0]).join(', '))});

  fig('pf-objs',W=>{const g=18,w=(W-g-2)/2;let b='';const x2=1+w+g;b+=T(1,13,'a list',{fs:13,w:700})+T(x2,13,'an array',{fs:13,w:700});
    for(let p=0;p<3;p++){const y=22+p*48;b+=rect(1,y,w,42,mix(N,12),N,{rx:4});for(let k=0;k<4;k++){const u=(w-10)/4,x=6+k*u;b+=rect(x,y+7,u-4,28,C,L,{rx:3})+rect(x+2,y+9,(u-4)*.42,24,mix(N,70),'none',{rx:2})}
      b+=rect(x2,y,w,42,mix(G,12),G,{rx:4});for(let k=0;k<8;k++){const u=(w-10)/8,x=x2+5+k*u;b+=p===0&&k===0?rect(x,y+7,u-3,28,mix(N,70),'none',{rx:2}):rect(x,y+7,u-3,28,mix(G,34),'none',{rx:2})}}
    const y=180;b+=rect(1,y,12,12,mix(N,70),'none',{rx:2})+T(19,y+10.5,'a count')+T(1,y+30,'written on every page',{w:600})+rect(x2,y,12,12,mix(G,34),'none',{rx:2})+T(x2+18,y+10.5,'a number')+T(x2,y+30,'written once',{w:600});
    return svg(W,y+36,b,'A list: every object on every page carries a count. An array: one count in front, then only numbers')});

  // ---- mapped weights
  fig('pf-load',W=>{const Q=['loaded','layer 0 used','all four used','layer 1 changed'],X=v=>v/210*(W-4);let b='',y=1;D.load.forEach(([o,f],i)=>{b+=T(1,y+13,Q[i],{fs:13,w:700});y+=19;b+=rect(1,y,W-2,26,'none',L,{rx:3,d:1});if(o>1)b+=rect(1,y,X(o),26,mix(P,45),P,{rx:2});b+=rect(1+(o>1?X(o):0),y,Math.max(2,X(f)),26,mix(K,36),K,{rx:2});
      if(o>20)b+=mid(1+X(o)/2,y+17.5,o,{w:700});b+=f>20?mid(1+(o>1?X(o):0)+X(f)/2,y+17.5,f,{w:700}):T(X(f)+10,y+17.5,'nearly nothing',{fill:M});y+=38});
    b+=rect(1,y,12,12,mix(P,45),P,{rx:2})+T(19,y+10.5,'its own')+rect(90,y,12,12,mix(K,36),K,{rx:2})+T(108,y+10.5,'frames of files');return svg(W,y+16,b,'Mapped weights in MB, own and of files: '+D.load.map((q,i)=>Q[i]+' '+q[0]+' and '+q[1]).join('; '))});

  fig('pf-rows',W=>{const Q=[['wanted',1024000,G],['mapped',D.rows.map,N],['mapped, MADV_RANDOM',D.rows.told,P],['read',D.rows.read,P]],X=v=>v/D.rows.map*(W-4);let b='',y=1;Q.forEach(([n,v,c])=>{b+=T(1,y+13,n,{fs:13,w:700})+T(W-1,y+13,num(r1(v/1e6))+' MB',{a:'end',w:700,fs:13});y+=19;b+=rect(1,y,Math.max(2,X(v)),20,mix(c,46),c,{rx:2});y+=32});
    return svg(W,y-6,b,Q.map(q=>q[0]+' '+num(q[1])+' bytes').join('; '))});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
