// The figures of lesson 1, 2D: the course's shared drawings (BMW, world_draw.js), the invented card (BM_CARD) and 40_js_lb_data.js (LBD: dated scores and our runs).
(function(){
  if(!window.BMW||!window.RD||!window.LBD)return;const $=id=>document.getElementById(id),T=BMW.text,D=LBD,B='var(--c1)',G='var(--good)',R='var(--bad)',M='var(--mute)',L='var(--line)',I='var(--ink)',C='var(--card)',P='var(--c4)',r1=x=>Math.round(x*10)/10;
  $('lb-strip').innerHTML=BMW.strip({lesson:1});$('lb-place').textContent=BMW.place(1);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const poly=(p,c,w)=>'<polyline points="'+p.map(q=>r1(q[0])+','+r1(q[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(w||2.6)+'" stroke-linejoin="round"/>';
  const dot=(x,y,c,r)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||4.5)+'" fill="'+c+'"/>';
  const svg=(W,H,b,l)=>BMW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const day=s=>Date.parse(s+'T00:00:00Z')/864e5,year=s=>{const d=new Date(s+'T00:00:00Z'),y=d.getUTCFullYear();return y+(d-Date.UTC(y,0,1))/(Date.UTC(y+1,0,1)-Date.UTC(y,0,1))},f1=v=>(Math.round(v*10)/10).toFixed(1);

  // ---- the card's row, at the start and at the end
  $('lb-row1').innerHTML=BMW.row({card:BM_CARD,row:1,upTo:1});$('lb-row3').innerHTML=BMW.row({card:BM_CARD,row:1,upTo:3});

  // ---- hero: GPQA, people and a model, two question sets
  fig('lb-hero1',W=>BMW.axis({width:W,chance:25,items:[{name:'Skilled people from other fields',v:34,kind:'plain'},{name:'Experts in the field',v:65,kind:'plain'}],real:'Rein et al., GPQA, November 2023'}));
  fig('lb-hero2',W=>BMW.axis({width:W,chance:25,ceiling:97.5,items:[{name:'GPT-6.2 Astra',v:96.8,kind:'Marram'}],real:'Epoch AI, own run and review'}));

  // ---- stepper A: the life of MMLU
  const NM=['GPT-3','Gopher','Chinchilla','Flan-PaLM','GPT-4','Gemini Ultra','Gemini 1.5 Pro','o1 models'];
  const dA=i=>{const el=$('lb-dr-a'),W=RD.width(el),x0=30,x1=W-8,a=2020.3,z=2025.7,X=t=>x0+(t-a)/(z-a)*(x1-x0),t0=44,H=262,Y=v=>t0+(100-v)/100*H;let b='';
    const S=[[2020.68,2021.94,'hard',B],[2021.94,2023.2,'useful years',G],[2023.2,2024.7,'learned',P],[2024.7,z,'full',R]];
    S.forEach((s,k)=>{const on=k===0?i>=1:k===1?i>=2:k===2?i>=3:i>=4,x=X(s[0]),w=X(s[1])-x;if(on)b+='<g'+(i===k+1?' class="rd-new"':'')+'>'+rect(x,t0,w,H,mix(s[3],13),'none',{rx:0})+T(x+w/2,t0-10,w<86&&k===1?'useful':s[2],{a:'middle',w:700,fs:13})+'</g>'});
    b+=rect(x0,Y(25),x1-x0,Y(0)-Y(25),mix(M,20),'none',{rx:0})+rect(x0,Y(100),x1-x0,Y(97)-Y(100),mix(R,45),'none',{rx:0});
    [0,25,50,75,100].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-5,Y(v)+4,v,{a:'end',fill:M})});
    b+=line(x0,Y(97),x1,Y(97),R,1.6,1)+line(x0,Y(25),x1,Y(25),I,1.4,1)+T(x0+5,Y(25)+17,'guessing: 25%');
    b+=T(x0+5,Y(97)+16,'ceiling 97%',{halo:1});
    if(i===0)b+=dot(X(2020.68),Y(34.5),M)+T(X(2020.68)+10,Y(34.5)+4,'online workers 34.5%',{halo:1});
    const n=[0,1,4,7,8,8][i],pt=D.mmlu.slice(0,n).map(p=>[X(year(p[0])),Y(p[1])]);if(n>1)b+=poly(pt,B);
    pt.forEach((p,k)=>{const end=k===4||k===7,low=k===5,g=k===6;if(low)b+=line(p[0],p[1],p[0],p[1]+24,B,1.2);b+=dot(p[0],p[1],B,k===n-1&&i<5?6:4.5)+T(g?(W<460?W-2:pt[5][0]+7):p[0]+(k===0?8:end?-9:low?-10:10),p[1]+(k===0?17:end?-7:low?35:g?23:16),NM[k]+' '+f1(D.mmlu[k][1]),{a:end||g&&W<460?'end':undefined,w:600,halo:1})});
    if(i===4)b+='<g class="rd-new">'+T(X(z)-6,Y(64),'room: about 5',{a:'end',w:700,halo:1})+'</g>';
    if(i===5)b+='<g class="rd-new">'+[['MMLU-Pro',2024.42,43],['Humanity\'s Last Exam',2025.07,31]].map(([s,t,v])=>line(X(t),Y(v)+6,X(t),Y(0),I,1.6)+dot(X(t),Y(v)+2,I,5)+T(Math.min(X(t),x1-4),Y(v)-8,s,{a:'end',w:700,halo:1})).join('')+'</g>';
    for(let y=2021;y<=2025;y++)b+=line(X(y),Y(0),X(y),Y(0)+5,M)+T(X(y),Y(0)+19,y,{a:'middle',fill:M});
    el.innerHTML=svg(W,t0+H+26,b,['The empty scale: guessing 25, ceiling about 97, online workers 34.5','Born hard: GPT-3 43.9 in September 2020','Useful years: 60.0, 67.5, 75.2','Learned: GPT-4 86.4, Gemini Ultra 90.0, Gemini 1.5 Pro 91.7','Full: o1 models 92.3, room about 5','Replaced: MMLU-Pro in June 2024, Humanity\'s Last Exam in January 2025'][i])};
  RD.anim({card:'lb-fig-a',ctl:'lb-ctl-a',n:6,draw:dA,ms:4600,label:'Step of the life of MMLU',list:'lb-sx-a'});

  // ---- room left
  fig('lb-roomfig',W=>{const x=v=>1+v/100*(W-2);let b='',y=0;[['March 2022: Chinchilla',67.5,29.5],['September 2024: o1 models',92.3,4.7]].forEach(([n,v,r])=>{b+=T(1,y+14,n,{w:700,fs:13.5});const t=y+22;b+=rect(x(0),t,x(v)-x(0),44,mix(B,30),B,{rx:0})+rect(x(v),t,x(97)-x(v),44,mix(G,38),G,{rx:0})+rect(x(97),t,x(100)-x(97),44,R,R,{rx:0});
      b+=T(x(v/2),t+27,'best score '+f1(v),{a:'middle',w:600,fs:13})+(r>12?T(x(v+r/2),t+27,'room '+f1(r),{a:'middle',w:700,fs:13}):T(x(97),t+61,'room '+f1(r),{a:'end',w:700,fs:13}));y=t+74});
    [0,25,50,75,100].forEach((v,k)=>{b+=line(x(v),y-4,x(v),y+1,M)+T(x(v),y+15,v+(v===100?'%':''),{a:k===0?'start':k===4?'end':'middle',fill:M})});
    return svg(W,y+20,b,'Room left: 29.5 points above Chinchilla in March 2022, 4.7 points above the o1 models in September 2024')});

  // ---- Llama 2: two groups, one average
  fig('lb-contfig',W=>{const x0=34,x1=W-6,t0=30,H=210,lo=70,hi=95,Y=v=>t0+(hi-v)/(hi-lo)*H,w=x1-x0,w1=w*7391/10042;let b='';[70,75,80,85,90,95].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-5,Y(v)+4,v,{a:'end',fill:M})});
    b+=rect(x0,Y(80),w1-1.5,Y(lo)-Y(80),mix(B,32),B,{rx:0})+rect(x0+w1+1.5,Y(89.5),w-w1-1.5,Y(lo)-Y(89.5),mix(P,36),P,{rx:0});
    b+=T(x0+w1/2,Y(80)+22,'clean: 80.0%',{a:'middle',w:700,fs:13.5})+T(x0+w1/2,Y(80)+40,'7,391 questions',{a:'middle'})+T(x0+w1+(w-w1)/2,Y(89.5)+22,'89.5%',{a:'middle',w:700,fs:13.5})+T(x0+w1+(w-w1)/2,Y(89.5)+40,'2,651',{a:'middle'})+T(x1,Y(89.5)-8,'partly seen',{a:'end',w:600});
    b+=line(x0,Y(82.5),x1,Y(82.5),I,2,1)+T(x0+6,Y(82.5)-7,'all questions: 82.5%',{w:700,fs:13,halo:1});
    return svg(W,t0+H+22,b+T(x0,t0+H+17,'The scale begins at 70%, not at 0.',{fill:M}),'Clean questions 7,391 at 80.0 percent; the others 2,651 at 89.5; all 82.5')});

  // ---- stepper B: 100 questions, 3 wrong keys
  const K=[23,58,86],MB=41;
  const dB=i=>{const el=$('lb-dr-b'),W=RD.width(el),gap=22,bw=Math.min(190,(W-gap)/2),c=bw/10,ox=(W-2*bw-gap)/2;let b='';
    const grid=(x,who)=>{let g='';for(let q=0;q<100;q++){const k=K.includes(q),cx=x+(q%10)*c,cy=34+Math.floor(q/10)*c;let st='none';if(who==='A'&&i>=1)st=k?'bad':'ok';if(who==='B'&&i>=2)st=q===MB||q===K[2]?'bad':'ok';
        g+=rect(cx+1,cy+1,c-2,c-2,st==='ok'?mix(G,45):st==='bad'?mix(R,45):mix(M,14),k?I:'none',{rx:2,sw:2.4});if(st==='bad')g+=line(cx+4,cy+4,cx+c-4,cy+c-4,R,2)+line(cx+c-4,cy+4,cx+4,cy+c-4,R,2)}return g};
    const y=34+bw;[['A','Model A',1,'97','knows everything'],['B','Model B',2,'98','knows less']].forEach(([w,n,s,v,t],k)=>{const x=ox+k*(bw+gap),on=i>=s;b+=T(x+bw/2,18,n,{a:'middle',w:700,fs:14})+grid(x,w)+T(x+bw/2,y+19,on?t:'not run yet',{a:'middle',fill:M});
      b+=rect(x+bw/2-44,y+30,88,38,i===3&&w==='B'?'var(--hl)':C,on?(w==='B'?P:B):L,{rx:8,sw:i===3&&w==='B'?2.4:1.3})+T(x+bw/2,y+56,on?v:'?',{a:'middle',w:700,fs:20})});
    b+=T(W/2,y+90,['Three keys are wrong','A loses the three framed squares','B loses one good square and one framed one','The better model stands second'][i],{a:'middle',w:600,fs:13});
    el.innerHTML=svg(W,y+98,b,['The test: 100 questions, 3 with a wrong key','Model A knows everything and gets 97','Model B misses one good question, agrees with two wrong keys and gets 98','The table: B 98, A 97'][i])};
  RD.anim({card:'lb-fig-b',ctl:'lb-ctl-b',n:4,draw:dB,ms:5200,label:'Step of the test with 100 questions',list:'lb-sx-b'});

  // ---- two roads after a full test
  fig('lb-newfig',W=>{const m=W/2,w=W/2-7,x2=W-w-1;let b=rect(m-82,1,164,46,mix(R,16),R,{rx:8})+T(m,20,'MMLU',{a:'middle',w:700,fs:14})+T(m,38,'full, and public',{a:'middle'});
    b+=BMW.arrow(m-30,49,1+w/2,84,{c:M})+BMW.arrow(m+30,49,x2+w/2,84,{c:M});
    const two=(x,y,a,t,c,h)=>rect(x,y,w,h||56,mix(c,14),c,{rx:8})+T(x+w/2,y+22,a,{a:'middle',w:700,fs:13})+t.map((s,k)=>T(x+w/2,y+40+k*16,s,{a:'middle',fs:12})).join('');
    b+=T(1+w/2,102,'harder sister',{a:'middle',w:700,fs:14})+T(x2+w/2,102,'another design',{a:'middle',w:700,fs:14});
    b+=two(1,114,'MMLU-Pro',['gives room'],B)+BMW.arrow(1+w/2,172,1+w/2,196,{c:M})+two(1,198,'learned, filled',['and the next one?'],R);
    b+=two(x2,114,'secret questions',['stop: learning'],G)+two(x2,178,'always new',['stop: learning'],G)+two(x2,242,'a world that answers',['gives room'],G);
    return svg(W,302,b,'Two roads after MMLU. Harder sister: MMLU-Pro gives room, then is learned and filled again. Another design: secret questions and always new ones stop learning; a world that answers back gives room')});

  // ---- two lives on one axis
  fig('lb-fastfig',W=>{const x0=34,x1=W-10,z=1600,t0=14,H=270,lo=20,X=d=>x0+d/z*(x1-x0),Y=v=>t0+(100-v)/(100-lo)*H;let b=rect(x0,Y(25),x1-x0,Y(lo)-Y(25),mix(M,20),'none',{rx:0});[20,40,60,80,100].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-5,Y(v)+4,v,{a:'end',fill:M})});
    const m0=day('2020-09-07'),g0=day('2023-11-20'),mm=D.mmlu.map(p=>[day(p[0])-m0,p[1]]),gg=D.gpqa.map(p=>[Math.max(0,day(p[0])-g0),p[1]]).filter((p,k,a)=>!(p[0]===0&&a[k+1]&&a[k+1][0]===0));
    b+=poly(mm.map(p=>[X(p[0]),Y(p[1])]),B)+poly(gg.map(p=>[X(p[0]),Y(p[1])]),P)+mm.map(p=>dot(X(p[0]),Y(p[1]),B,4)).join('')+gg.map(p=>dot(X(p[0]),Y(p[1]),P,3)).join('');
    [[491,83.8,P,'day 491'],[918,86.4,B,'day 918']].forEach(([d,v,c,s])=>{b+=line(X(d),Y(v),X(d),Y(lo),c,1.4,1)+dot(X(d),Y(v),c,6.5)+T(X(d)+6,Y(32),s,{w:700,halo:1})});
    b+=T(x0+4,Y(21.3),'days since the start',{fill:M})+T(X(330),Y(93),'GPQA Diamond',{a:'middle',w:700,fs:13,fill:P,halo:1})+T(X(1010),Y(74),'MMLU',{w:700,fs:13,fill:B,halo:1})+T(x1-2,Y(21.3),'guessing',{a:'end',fill:M});
    [0,400,800,1200,1600].forEach((d,k)=>{b+=T(X(d),t0+H+17,k===4?'1,600':BMW.num(d),{a:k===4?'end':'middle',fill:M})});
    return svg(W,t0+H+24,b,'Scores by days since launch: MMLU from 43.9 (largest GPT-3) to 86.4 in 918 days, GPQA Diamond from 42.4 to 83.8 in 491 days')});

  // ---- exits from one index
  fig('lb-outfig',W=>{const E=[['Aug 2025','v2.1','MATH-500, AIME 2024'],['Jan 2026','v4.0','MMLU-Pro, AIME 2025, LiveCodeBench'],['Jun 2026','v4.1','IFBench'],['Sep 2026','v4.2','GPQA Diamond'],['Sep 2026','v4.3','τ³-Banking'],['Oct 2026','v5.0','Humanity\'s Last Exam and three others'],['Dec 2026','v5.1','CritPt']],h=44;let b=line(8,12,8,12+h*(E.length-1),M,2);
    E.forEach(([d,v,t],k)=>{const y=12+k*h,on=k===1||k===3;b+=dot(8,y,on?R:M,5.5)+T(24,y+4,d,{w:700,fs:13})+T(92,y+4,v,{fill:M,fs:12.5})+T(24,y+21,t,{fs:13,w:on?700:400})});return svg(W,12+h*(E.length-1)+28,b,'Tests taken out: '+E.map(e=>e[0]+' '+e[1]+': '+e[2]).join('; '))});

  // ---- three small models on MMLU
  fig('lb-smallfig',W=>BMW.axis({width:W,chance:25,ceiling:97,items:D.small.slice().reverse().map(s=>({name:s.name.replace(' Instruct',''),v:s.v,lo:r1(s.v-s.pm),hi:r1(s.v+s.pm),kind:'Marram'})),real:'our own runs, 300 questions of MMLU'}));

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
