// The figures of lesson 17, 2D: the course's shared drawings (NTW) and the numbers of the recorded runs (H17D).
(function(){
  if(!window.NTW||!window.RD||!window.H17D)return;const $=id=>document.getElementById(id),T=NTW.text,D=H17D,B='var(--c1)',O='var(--c2)',G='var(--good)',M='var(--mute)',L='var(--line)',C='var(--card)',I='var(--ink)',R='var(--bad)',V='var(--c4)',r1=x=>Math.round(x*10)/10;
  $('h17-strip').innerHTML=NTW.strip({lesson:17});$('h17-place').textContent=NTW.place(17);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',svg=(W,H,b,l)=>NTW.svg(W,H,b,l),tw=(s,f)=>NTW.textWidth(s,f)*1.06;
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>',arr=(x1,y1,x2,y2,c,d)=>NTW.arrow(x1,y1,x2,y2,{c:c,w:2.2,dash:d});
  // a box as wide as told and as high as its text needs
  const box=(x,y,w,t,c,o)=>{o=o||{};const f=o.fs||12.5,Q=[].concat(t).flatMap(s=>o.mono?mono(w-16,s,f):NTW.wrap(s,w-16,f*1.04)),h=Math.max(o.h||0,Q.length*16+12);return {h,b:rect(x+.5,y,w-1,h,mix(c,o.p||14),c,{rx:7,d:o.d,sw:o.sw,c:o.c})+Q.map((q,i)=>T(o.a?x+9:x+w/2,y+(h-Q.length*16)/2+12.5+i*16,q,{a:o.a?undefined:'middle',fs:f,w:i===0&&o.head?700:o.w||500,mono:o.mono,fill:o.fill})).join('')}};
  const mono=(W,s,f)=>{const m=Math.max(6,Math.floor(W/((f||12)*.605))),o=[];for(let i=0;i<Math.max(1,s.length);i+=m)o.push(s.slice(i,i+m));return o};
  const fig=(id,f)=>{const el=$(id);if(!el)return;const d=()=>{el.innerHTML=f(RD.width(el))};d();RD.onRender(d);RD.onResize(d)};

  // ---- start: 12 lines against 7 plugs
  fig('h17-glue',W=>{const P=['assistant','editor','chat app'],Q=['sky','mail','files','dates'],w=Math.min(100,W*.3),x2=W-w,h=26,H=4*34;let b='',y0=26;
    const pan=(y0,one)=>{const Y=(i,n)=>y0+(H-n*34)/2+i*34;let s='',m=W/2;if(one)s+=rect(m-24,y0,48,H-8,mix(G,16),G,{sw:1.6})+T(m,y0+H/2,'MCP',{a:'middle',fs:13,w:700});
      P.forEach((p,i)=>{const y=Y(i,3)+h/2;if(one)s+=line(w,y,m-24,y,G,2.4)+'<circle cx="'+r1(w+(m-24-w)/2)+'" cy="'+y+'" r="5" fill="'+G+'"/>';else Q.forEach((q,j)=>{s+=line(w,y,x2,Y(j,4)+h/2,O,1.5)})});
      if(one)Q.forEach((q,j)=>{const y=Y(j,4)+h/2;s+=line(m+24,y,x2,y,G,2.4)+'<circle cx="'+r1(x2-(x2-m-24)/2)+'" cy="'+y+'" r="5" fill="'+G+'"/>'});
      P.forEach((p,i)=>{s+=rect(.5,Y(i,3),w-1,h,mix(B,14),B)+T(w/2,Y(i,3)+17.5,p,{a:'middle',fs:12.5,w:600})});Q.forEach((q,j)=>{s+=rect(x2+.5,Y(j,4),w-1,h,mix(V,14),V)+T(x2+w/2,Y(j,4)+17.5,q,{a:'middle',fs:12.5,w:600})});return s};
    b+=T(0,14,'by hand: 3 × 4 = 12',{fs:13,w:700})+pan(y0,0)+T(0,y0+H+22,'one agreement: 3 + 4 = 7',{fs:13,w:700})+pan(y0+H+34,1);return svg(W,y0+2*H+34,b,'Three programs and four tools: twelve lines between them, or with MCP in the middle seven')});

  // ---- 1 who writes, who acts
  fig('h17-does',W=>{const Q=[['model','reads the question and the list',B],['model','writes: look_at_sky, Cairo',B],['program','runs look_at_sky, gets "blue"',O],['model','reads "blue", writes the sentence',B]];let y=2,b='';Q.forEach(([w,t,c],i)=>{const q=box(84,y,W-84,t,c,{a:1,sw:c===O?2.2:1.2,p:c===O?24:12});b+=T(0,y+q.h/2+4.5,w,{fs:13,w:700,fill:c===O?O:I})+q.b;y+=q.h+20;if(i<3)b+=arr(100,y-18,100,y-2,M)});return svg(W,y-18,b,Q.map(q=>q[0]+' '+q[1]).join('; '))});

  // ---- animation A: once round
  const AS=[{lit:['client','server'],ab:'what do you offer?',ba:'look_at_sky'},{lit:['host','model'],up:'question + list of tools'},{lit:['model','host'],down:'call: look_at_sky, Cairo'},{lit:['host','client','server'],ab:'look_at_sky, Cairo'},{lit:['server'],ba:'blue',work:1},{lit:['host','model'],up:'"blue"',down:'the sentence for Ana'}];
  function sceneA(W,i){const s=AS[i],on=n=>s.lit.includes(n),hw=Math.max(96,Math.min(130,W*.33)),x2=W-hw-10,y0=132,H=128;let b=rect(W/2-86,2,172,40,mix(V,on('model')?26:6),V,{sw:on('model')?2.4:1.1,rx:20})+T(W/2,20,'model',{a:'middle',fs:13,w:700})+T(W/2,35,'far away, at its service',{a:'middle',fs:12,fill:M});
    b+=rect(.5,y0-24,W-1,H+34,mix(M,5),M,{d:1,rx:10})+T(W-10,y0+H+3,'laptop',{a:'end',fs:12.5,fill:M,w:600});
    b+=rect(10,y0-10,hw,H,mix(B,on('host')?24:7),B,{sw:on('host')?2.4:1.1,rx:8})+T(10+hw/2,y0+10,'host',{a:'middle',fs:13,w:700})+T(10+hw/2,y0+26,'the assistant',{a:'middle',fs:12,fill:M})+rect(20,y0+54,hw-20,42,mix(O,on('client')?34:10),O,{sw:on('client')?2.4:1.1})+T(10+hw/2,y0+79,'client',{a:'middle',fs:13,w:700});
    b+=rect(x2,y0+34,hw,84,mix(G,on('server')?26:7),G,{sw:on('server')?2.4:1.1,rx:8})+T(x2+hw/2,y0+56,'server',{a:'middle',fs:13,w:700})+T(x2+hw/2,y0+72,'sky_server.py',{a:'middle',fs:12,fill:M})+(s.work?T(x2+hw/2,y0+98,'looks at the sky',{a:'middle',fs:12,w:700,c:'rd-new'}):'');
    const xh=10+hw/2,g0=hw+14,g1=x2-4,gm=(g0+g1)/2,lab=(t,y,c)=>{const Q=NTW.wrap(t,g1-g0+6,12);return Q.map((q,k)=>T(gm,y+(k-Q.length+1)*15,q,{a:'middle',fs:12,w:600,fill:c})).join('')};
    if(s.up)b+=arr(xh,y0-12,W/2-34,44,B)+(s.down?T(Math.max(4,xh-44),66,s.up,{fs:12.5,w:700}):T(W/2+4,72,s.up,{fs:12.5,w:700}));if(s.down)b+=arr(W/2+(s.up?30:-34),44,xh+(s.up?52:0),y0-12,V)+(s.up?T(W/2+34,88,s.down,{fs:12.5,w:700}):T(W/2+4,72,s.down,{fs:12.5,w:700}));
    if(s.ab)b+=arr(g0,y0+70,g1,y0+70,B)+lab(s.ab,y0+63);if(s.ba)b+=arr(g1,y0+84,g0,y0+84,G)+NTW.wrap(s.ba,g1-g0+6,12).map((q,k)=>T(gm,y0+101+k*15,q,{a:'middle',fs:12,w:600})).join('');
    return svg(W,y0+H+14,b,'Lit: '+s.lit.join(', ')+'. '+[s.up,s.down,s.ab,s.ba].filter(Boolean).join('; '))}

  // ---- 3 two questions at once
  fig('h17-num',W=>NTW.ladder({who:['client','server'],width:W,times:false,scale:.32,messages:[{from:0,to:1,at:0,took:60,text:'1: Berlin?',kind:'question'},{from:0,to:1,at:60,took:60,text:'2: Cairo?',kind:'connection'},{from:1,to:0,at:130,took:60,text:'2: blue',kind:'connection'},{from:1,to:0,at:620,took:60,text:'1: grey',kind:'answer'}],waits:[{who:1,from:62,to:618,text:'the camera in Berlin is slow',kind:'wait'}],aria:'The client sends question 1, Berlin, and question 2, Cairo. Answer 2, blue, comes first. Answer 1, grey, comes half a second later.'}));

  // ---- 4 what reaches the model
  fig('h17-form',W=>{const Q=[['name','look_at_sky',1],['description','Look at the sky above a city and say its colour.',1],['inputSchema','an object with city, a string, required',1],['outputSchema','an object with result, a string',0]];let y=24,b=T(0,14,'one entry of the list',{fs:13,w:700});const g=26;Q.forEach(([k,t,m])=>{const q=box(0,y,W-g,[k,t],m?B:M,{a:1,head:1,d:!m,p:m?16:5});b+=q.b;b+=m?line(W-g,y+q.h/2,W-8,y+q.h/2,B,2):'';Q[k]=y+q.h/2;y+=q.h+8});b+=line(W-8,Q.name,W-8,y+22,B,2)+arr(W-8,y+22,W-8,y+34,B);const e=box(0,y+34,W,'the request to the model, with the question',V,{w:700,p:20});b+=e.b+T(2,y+20,'stays with the program: outputSchema',{fs:12,fill:M});return svg(W,y+36+e.h,b,'Name, description and inputSchema go on to the model; outputSchema stays with the program')});

  // ---- 5 who acts
  fig('h17-fail',W=>{const Q=[['no camera in Paris','result, isError: true','the model','tries Cairo',G],['another version','error -32022','the client','asks with a version that both know',O],['unknown method','error -32601','the author of the client','repairs the program',R]];let y=2,b='';Q.forEach(([a,k,w,t,c])=>{const m=W*.5-13,L=box(0,y,m,[a,k],c,{a:1,head:1}),r=box(W-m,y,m,[w,t],c,{a:1,head:1,p:24}),h=Math.max(L.h,r.h);b+=box(0,y,m,[a,k],c,{a:1,head:1,h}).b+box(W-m,y,m,[w,t],c,{a:1,head:1,p:24,h}).b+arr(m+3,y+h/2,W-m-3,y+h/2,c);y+=h+12});return svg(W,y-8,b,Q.map(q=>q[0]+': '+q[1]+'; '+q[2]+' '+q[3]).join('. '))});

  // ---- animation B: the glued line
  const BS=[{q:'{"id":1, "method":"server/discover" ...}',a:['starting ... ','{"id":1, "result": ...}'],bad:1,t:'a moment after the start',s:'cannot read this line'},{t:'up to 10 s',s:'has thrown the line away, waits',wait:1},{q:'{"id":3, "method":"server/discover" ...}',a:['','{"id":3, "result": ...}'],t:'after 10 s',s:'asks again, reads the answer, goes on'}];
  function sceneB(W,i){const s=BS[i],w=W;let b=T(0,14,'time: '+s.t,{fs:13,w:700});const c=s.bad?R:s.wait?O:i===2?G:B,k=box(0,24,w,['client',s.s],c,{head:1,p:16,c:s.bad||i===2?'rd-new':''});b+=k.b;const y=24+k.h,ph=112,pm=y+ph;
    const pipe=(x,t,up)=>rect(x,y+18,w/2-10,ph-22,mix(M,5),L,{rx:4})+T(x+w/4-5,y+12.5,t,{a:'middle',fs:12,fill:M});b+=pipe(0,"server's input",0)+pipe(w/2+10,"server's output",1);
    const cw=w/2-30,txt=(x,L0,cl)=>L0.map((q,j)=>T(x+10,y+40+j*16,q.t,{fs:12,mono:1,fill:q.c,w:q.c?700:500})).join('');
    if(s.q)b+=txt(0,mono(cw,s.q,12).map(t=>({t})))+arr(w/4-5,pm-22,w/4-5,pm-4,B);else b+=T(w/4-5,y+62,'empty',{a:'middle',fs:12.5,fill:M});
    if(s.a){const A=(s.a[0]?mono(cw,s.a[0],12).map(t=>({t,c:R})):[]).concat(mono(cw,s.a[1],12).map(t=>({t})));b+=txt(w/2+10,A)}else b+=T(w*.75+5,y+62,'empty',{a:'middle',fs:12.5,fill:M});
    const e=box(0,pm,w,['server',s.a?'has answered':s.wait?'waits for the next line':'has just started'],V,{head:1,p:12});b+=e.b;return svg(W,pm+e.h+2,b,'Time '+s.t+'. The client '+s.s+'. '+(s.a?'On the output: '+s.a.join(''):''))}

  // ---- 7 from code to the list
  fig('h17-map',W=>{const Q=[['def look_at_sky','name','look_at_sky'],['"""Look at the sky ..."""','description','Look at the sky ...'],['city: str','inputSchema','city: a string'],['-> str','outputSchema','result: a string'],['raise ToolError(...)','isError: true','the text for the model']];const m=W/2-14;let y=24,b=T(0,14,'you write',{fs:13,w:700})+T(W-m,14,'the client gets',{fs:13,w:700});Q.forEach(([a,k,t],i)=>{const c=i===4?O:B,L=box(0,y,m,a,c,{a:1,mono:1,fs:12}),r=box(W-m,y,m,[k,t],c,{a:1,head:1}),h=Math.max(L.h,r.h);b+=box(0,y,m,a,c,{a:1,mono:1,fs:12,h}).b+box(W-m,y,m,[k,t],c,{a:1,head:1,h,p:22}).b+arr(m+3,y+h/2,W-m-3,y+h/2,c);y+=h+9});return svg(W,y-6,b,Q.map(q=>q[0]+' becomes '+q[1]).join('; '))});

  // ---- 8 who decides
  fig('h17-decide',W=>{const Q=[['the model','tool','do something',V],['the program','resource','read something',B],['the person','prompt','start something',O]];let y=2,b='';const m=W*.5-24;Q.forEach(([w,k,t,c])=>{const h=50;b+=box(0,y,m,w,c,{h,p:24,w:700}).b+box(W-m,y,m,[k,t],c,{h,head:1,p:12}).b+arr(m+3,y+25,W-m-3,y+25,c)+T(W/2,y+18,'now',{a:'middle',fs:12,w:600});y+=h+12});return svg(W,y-8,b,Q.map(q=>q[0]+' decides on the '+q[1]).join('; '))});

  // ---- 9 the lines of both generations
  fig('h17-gens',W=>{const mx=Math.max(...D.old.concat(D.new).map(r=>r[1])),nice={'server/discover':'server/discover','notifications/initialized':'ready (no answer)'},side=W<420?128:150,g=W-side-46;let y=0,b='';[['up to 2025-11-25',D.old],['since 2026-07-28',D.new]].forEach(([h,Q])=>{b+=T(0,y+14,h+': '+Q.length+' lines',{fs:13,w:700});y+=24;Q.forEach(([d,n,t])=>{const c=d==='up'?B:G,l=nice[t]||t;b+=T(0,y+13,l,{fs:12.5,fill:d==='up'?I:M})+rect(side,y+1,Math.max(3,n/mx*g),15,mix(c,40),c,{rx:3})+T(side+n/mx*g+6,y+13,String(n),{fs:12.5,w:600});y+=21});y+=12});return svg(W,y-8,b,'Bytes of each line. Older: '+D.old.map(r=>r[2]+' '+r[1]).join(', ')+'. Newer: '+D.new.map(r=>r[2]+' '+r[1]).join(', '))});

  const anim=(k,f,n,ms)=>{const el=$('h17-fig-'+k);if(!el)return;const a=RD.anim({card:'h17-fig-'+k,ctl:'h17-ctl-'+k,n,list:'h17-sx-'+k,ms:ms||4200,draw:i=>{el.innerHTML=f(RD.width(el),i)}});RD.onResize(()=>a.redraw())};
  anim('a',sceneA,AS.length);anim('b',sceneB,BS.length,4600);
})();
