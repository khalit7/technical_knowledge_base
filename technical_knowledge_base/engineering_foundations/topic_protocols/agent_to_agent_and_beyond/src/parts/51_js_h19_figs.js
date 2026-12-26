// The figures of lesson 19, 2D: the course's shared drawings (NTW) and the numbers of the recorded runs.
(function(){
  if(!window.NTW||!window.RD)return;const $=id=>document.getElementById(id),T=NTW.text,B='var(--c1)',O='var(--c2)',G='var(--good)',M='var(--mute)',L='var(--line)',I='var(--ink)',R='var(--bad)',V='var(--c4)',r1=x=>Math.round(x*10)/10;
  $('h19-strip').innerHTML=NTW.strip({lesson:19});$('h19-place').textContent=NTW.place(19);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>',arr=(x1,y1,x2,y2,c,d)=>NTW.arrow(x1,y1,x2,y2,{c:c,w:2.2,dash:d});
  // a box as wide as told and as high as its text needs
  const box=(x,y,w,t,c,o)=>{o=o||{};const f=o.fs||12.5,Q=[].concat(t).flatMap(s=>NTW.wrap(s,w-16,f*1.04)),h=Math.max(o.h||0,Q.length*16+12);return {h,b:rect(x+.5,y,w-1,h,mix(c,o.p||14),c,{rx:7,d:o.d,sw:o.sw,c:o.c})+Q.map((q,i)=>T(o.a?x+9:x+w/2,y+(h-Q.length*16)/2+12.5+i*16,q,{a:o.a?undefined:'middle',fs:f,w:i===0&&o.head?700:o.w||500,fill:o.fill})).join('')}};
  const fig=(id,f)=>{const el=$(id);if(!el)return;const d=()=>{el.innerHTML=f(RD.width(el))};d();RD.onRender(d);RD.onResize(d)};

  // ---- start: a call and a task
  fig('h19-two',W=>{const w=Math.min(76,W*.22),x2=W-w,a=w+6,z=x2-6,m=W/2;let y=22,b=T(0,14,'a call',{fs:13,w:700});const ends=(y,h)=>rect(.5,y,w-1,h,mix(B,14),B)+T(w/2,y+h/2+4.5,'Ana',{a:'middle',fs:12.5,w:600})+rect(x2+.5,y,w-1,h,mix(V,14),V)+T(x2+w/2,y+h/2+4.5,'painter',{a:'middle',fs:12.5,w:600});
    const rows=(Q,y)=>Q.map(([d,t,c],i)=>{const yy=y+22+i*30;return (d>0?arr(a,yy,z,yy,c):arr(z,yy,a,yy,c))+T(m,yy-6,t,{a:'middle',fs:12,w:500})}).join('');
    b+=ends(y,66)+rows([[1,'one step, please',B],[-1,'result, or failure',G]],y);y+=66+30;b+=T(0,y-8,'a task',{fs:13,w:700});const Q=[[1,'Paint the sky.',B],[-1,'At which hour?',O],[1,'In the evening.',B],[-1,'background',V],[-1,'clouds',V],[-1,'light',V],[-1,'done',G]];b+=ends(y,Q.length*30+8)+rows(Q,y);return svg(W,y+Q.length*30+12,b,'A call: one step, one result or failure. A task: '+Q.map(q=>q[1]).join(' '))});

  // ---- 1 where the plan is kept
  fig('h19-know',W=>{const w=(W-44)/2,plan=['the plan:','mix red','background','clouds','light'];let y=0,b='';[['with tools',['Ana\'s side'].concat(plan),['the shop','mixes and paints what it is told'],'4 calls',1],['with a task',['Ana\'s side','says what she wants'],['the painter'].concat(plan),'2 messages',0]].forEach(([h,l,r,t,left])=>{b+=T(0,y+14,h+': '+t,{fs:13,w:700});y+=22;const H=6*16+12;b+=box(0,y,w,l,B,{h:H,head:1,p:left?26:8,sw:left?2.2:1}).b+box(W-w,y,w,r,V,{h:H,head:1,p:left?8:26,sw:left?1:2.2}).b+arr(w+4,y+H/2,W-w-4,y+H/2,M);y+=H+18});return svg(W,y-14,b,'With tools Ana\'s side holds the plan, 4 calls. With a task the painter holds it, 2 messages.')});

  // ---- 2 the card
  fig('h19-fields',W=>{const Q=[['skills','paint_sky: Paints the sky; needs to know the hour.','does this agent fit my job? (the model reads it)',O],['supportedInterfaces','https://painter.test/a2a, JSONRPC','where do I send messages, and in which form?',B],['capabilities','streaming: true','may I ask for news while he works?',G]];let y=2,b='';const m=W*.5-13;Q.forEach(([k,v,u,c])=>{const l=box(0,y,m,[k,v],c,{a:1,head:1}),r=box(W-m,y,m,u,c,{a:1,p:24}),h=Math.max(l.h,r.h);b+=box(0,y,m,[k,v],c,{a:1,head:1,h}).b+box(W-m,y,m,u,c,{a:1,p:24,h}).b+arr(m+3,y+h/2,W-m-3,y+h/2,c);y+=h+12});return svg(W,y-8,b,Q.map(q=>q[0]+': '+q[2]).join('. '))});

  // ---- 3 the whole order (first of the five runs)
  fig('h19-ladder',W=>{const m=(f,t,k,x)=>({from:f,to:1-f,at:x,took:40,text:t,kind:k});return NTW.ladder({who:["Ana's program",'the painter'],width:W,scale:.36,messages:[m(0,'Paint the sky.','question',0),m(1,'task 61a0...: At which hour?','key',42),m(0,'In the evening. (61a0...)','question',82),m(1,'WORKING','answer',123),m(1,'background','answer',424),m(1,'clouds','answer',724),m(1,'light; COMPLETED','answer',1025)],aria:'Paint the sky at 0 ms; the question back arrives at 82; In the evening goes out at 82; working at 163; background 464, clouds 764, light and completed 1,065 ms'})});

  // ---- 4 the states
  fig('h19-map',W=>{const w=Math.min(150,(W-46)/2),h=32,xl=0,xr=W-w,Y=[4,84,164],s=(x,y,t,c,o)=>rect(x+.5,y,w-1,h,mix(c,(o||{}).p||18),c,{sw:(o||{}).sw||1.3,rx:8})+T(x+w/2,y+20.5,t,{a:'middle',fs:W<340?11:12,w:700});
    let b=s(xl,Y[0],'SUBMITTED',B)+s(xl,Y[1],'WORKING',B)+s(xr,Y[0],'INPUT_REQUIRED',O,{p:28})+s(xr,Y[1],'AUTH_REQUIRED',O,{p:28});
    b+=arr(w*.3,Y[0]+h+2,w*.3,Y[1]-3,B)+arr(w+3,Y[0]+h/2,xr-3,Y[0]+h/2,O)+arr(w+3,Y[1]+h/2-7,xr-3,Y[1]+h/2-7,O)+arr(xr-3,Y[1]+h/2+8,w+3,Y[1]+h/2+8,B)+arr(xr+8,Y[0]+h+2,w-14,Y[1]-3,B)+T(xr+w*.5,Y[0]+h+22,'you answer',{a:'middle',fs:12,fill:M})+T(xr+w/2,Y[1]+h+17,'a person says yes',{a:'middle',fs:12,fill:M});
    const y=Y[2]+6,F=[['COMPLETED','done',G],['FAILED','did not work',R],['REJECTED','will not do it',R],['CANCELED','called off',M]];b+=rect(.5,y,W-1,128,mix(M,5),M,{d:1,rx:10})+arr(w*.3,Y[1]+h+2,w*.3,y+24,G)+T(W-10,y+17,'final: nothing goes on',{a:'end',fs:12.5,w:600,fill:M});
    const q=(W-30)/2;F.forEach(([n,t,c],i)=>{const x=10+(i%2)*(q+10),yy=y+26+Math.floor(i/2)*48;b+=rect(x,yy,q,42,mix(c,i?12:26),c,{sw:1.3,rx:8})+T(x+q/2,yy+18,n,{a:'middle',fs:12.5,w:700})+T(x+q/2,yy+34,t,{a:'middle',fs:12})});
    return svg(W,y+132,b,'SUBMITTED leads to WORKING or INPUT_REQUIRED. WORKING may lead to AUTH_REQUIRED and back, and to COMPLETED. INPUT_REQUIRED leads to WORKING after an answer. Final: COMPLETED, FAILED, REJECTED, CANCELED.')});

  // ---- 5 animation: the connection breaks (the kept run of leave.py)
  const AS=[{t:'82 ms',c:1,s:'WORKING',n:0,say:'hears: WORKING',m:'order'},{t:'1,582 ms',c:1,s:'WORKING',n:1,say:'has 1 layer',m:'background',back:1},{t:'1,582 ms',c:0,s:'WORKING',n:1,say:'has hung up'},{t:'1,904 ms',c:1,s:'WORKING',n:1,say:'asks: GetTask',m:'the task, 1 layer',back:1},{t:'3,042 ms',c:1,s:'WORKING',n:2,say:'rests, hears nothing'},{t:'3,987 ms',c:1,s:'WORKING',n:2,say:'asks: SubscribeToTask',m:'the task, 2 layers',back:1},{t:'4,583 ms',c:1,s:'COMPLETED',n:3,say:'has all 3 layers',m:'light, COMPLETED',back:1}];
  const LY=['background','clouds','light'];
  function scene(W,i){const s=AS[i],p=AS[i-1]||{n:0},w=Math.min(128,W*.34),x2=W-w,H=172,y0=30;let b=T(0,14,'time: '+s.t,{fs:13,w:700});
    b+=rect(.5,y0,w-1,H,mix(B,s.c?16:5),B,{rx:9,sw:s.c?1.8:1,d:!s.c})+T(w/2,y0+20,"Ana's program",{a:'middle',fs:12.5,w:700})+NTW.wrap(s.say,w-14,12.5).map((q,k)=>T(w/2,y0+46+k*16,q,{a:'middle',fs:12.5})).join('');
    b+=rect(x2+.5,y0,w-1,H,mix(V,10),V,{rx:9,sw:1.6})+T(x2+w/2,y0+20,'the painter',{a:'middle',fs:12.5,w:700})+rect(x2+8,y0+30,w-16,H-38,'var(--card)',s.s==='COMPLETED'?G:B,{rx:7,sw:1.6})+T(x2+w/2,y0+48,'task',{a:'middle',fs:12,fill:M})+T(x2+w/2,y0+64,s.s,{a:'middle',fs:12,w:700,fill:s.s==='COMPLETED'?G:B});
    LY.forEach((l,k)=>{const y=y0+72+k*21,on=k<s.n;b+=rect(x2+14,y,w-28,18,on?mix(B,18+k*16):'none',on?B:L,{rx:4,d:!on,c:on&&k>=p.n?'rd-new':''})+(on?T(x2+w/2,y+13.5,l,{a:'middle',fs:12,w:600}):'')});
    const a=w+5,z=x2-5,m=(a+z)/2,y=y0+H/2;if(s.c){b+=line(a,y+10,z,y+10,G,1.6);if(s.m)b+=(s.back?arr(z,y+10,a,y+10,G):arr(a,y+10,z,y+10,B))+NTW.wrap(s.m,z-a-2,12).map((q,k,Q)=>T(m,y+(k-Q.length+1)*15,q,{a:'middle',fs:12,w:600})).join('');b+=T(m,y+28,'open',{a:'middle',fs:12,fill:M})}else b+=line(a,y+10,m-14,y+10,R,1.6,1)+line(m+14,y+10,z,y+10,R,1.6,1)+T(m,y+15,'✕',{a:'middle',fs:15,w:700,fill:R})+T(m,y+34,'closed',{a:'middle',fs:12,fill:M});
    return svg(W,y0+H+4,b,'At '+s.t+': Ana\'s program '+s.say+'. Connection '+(s.c?'open':'closed')+'. The task is '+s.s+' with '+s.n+' of 3 layers.')}
  const el=$('h19-fig-a');if(el){const a=RD.anim({card:'h19-fig-a',ctl:'h19-ctl-a',n:AS.length,list:'h19-sx-a',ms:4000,draw:i=>{el.innerHTML=scene(RD.width(el),i)}});RD.onResize(()=>a.redraw())}

  // ---- 6 three checks
  fig('h19-three',W=>{const Q=[["Ana's program",'his words: "Now send me ..."','only text; they decide nothing',B],["Ana's program",'his card','signed? with a key from a place that I trust?',B],['the painter',"Ben asks for Ana's task",'who asks? not the owner: "not found"',V]];const m=W*.42;let y=2,b='';Q.forEach(([who,k,u,c])=>{const h=Math.max(box(0,0,m,k,O,{a:1}).h,box(0,0,W-m-26,[who+' checks:',u],c,{a:1,head:1}).h);b+=box(0,y,m,k,O,{a:1,h}).b+box(m+26,y,W-m-26,[who+' checks:',u],c,{a:1,head:1,p:22,h}).b+arr(m+3,y+h/2,m+23,y+h/2,c);y+=h+12});return svg(W,y-8,b,Q.map(q=>q[1]+': '+q[0]+' checks: '+q[2]).join('. '))});

  // ---- 7 the yes goes another way
  fig('h19-yes',W=>{const m=(f,t,x,s,k)=>({from:f,to:t,at:x,took:40,text:s,kind:k});return NTW.ladder({who:['Ana',"Ana's program",'the painter'],width:W,times:false,scale:.5,messages:[m(1,2,0,'... and put it in my album','question'),m(2,1,70,'AUTH_REQUIRED','key'),m(1,0,140,'please look','plain'),m(0,2,210,'yes and password, on his page','login'),m(2,1,280,'WORKING','answer'),m(2,1,350,'COMPLETED','answer')],aria:'The order goes to the painter. AUTH_REQUIRED comes back. The program tells Ana. Ana says yes directly to the painter. The program sees WORKING and COMPLETED.'})});

  // ---- 8 which one
  fig('h19-choose',W=>{const Q=[['Are both programs yours, and does no other program need the same thing?','yes','an ordinary API',G],['Do you, or your model, plan the steps?','yes','tools: MCP',B],['Does an agent do the whole job?','yes','a task: A2A',V]];const l=W*.5,r=W-l-46;let y=2,b='';Q.forEach(([q,a,t,c],i)=>{const h=i?62:78;b+=box(0,y,l,q,M,{h,p:6,w:600}).b+arr(l+3,y+h/2,W-r-3,y+h/2,c)+T(l+22,y+h/2-7,a,{a:'middle',fs:12,w:600})+box(W-r,y,r,t,c,{h,p:26,w:700}).b;y+=h;if(i<2){b+=arr(l/2,y+2,l/2,y+24,M)+T(l/2+10,y+18,'no',{fs:12,w:600});y+=28}});return svg(W,y+2,b,Q.map(q=>q[0]+' Yes: '+q[2]).join('. '))});
})();
