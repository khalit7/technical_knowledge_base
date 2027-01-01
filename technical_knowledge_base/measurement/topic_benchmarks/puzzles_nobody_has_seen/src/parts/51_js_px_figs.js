// The figures and tools of lesson 5, 2D: the course's shared drawings (BMW, world_draw.js), the invented card (BM_CARD) and 40_js_px_data.js (PXD: real public puzzles, leaderboard rows, our 216 chains).
(function(){
  if(!window.BMW||!window.RD||!window.PXD)return;const $=id=>document.getElementById(id),T=BMW.text,D=PXD,B='var(--c1)',O='var(--c4)',G='var(--good)',R='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',S='var(--soft)',r1=x=>Math.round(x*10)/10,f1=v=>(Math.round(v*10+1e-7)/10).toFixed(1);
  $('px-strip').innerHTML=BMW.strip({lesson:5});$('px-place').textContent=BMW.place(5);
  $('px-row1').innerHTML=BMW.row({card:BM_CARD,row:5,upTo:1});$('px-row3').innerHTML=BMW.row({card:BM_CARD,row:5,upTo:3});
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect'+(o.k?' class="'+o.k+'"':'')+' x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.3)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,c,r,o)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||5)+'" fill="'+c+'"'+(o?' fill-opacity="'+o+'"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(RD.width(el),720))})};
  // ---- bars on one scale. rows: [{t: label, v, c: colour}]
  function bars(W,rows,label){const x0=4,x1=W-62,X=v=>x0+v/100*(x1-x0);let y=4,b='';
    rows.forEach(r=>{b+=T(x0,y+13,r.t,{fs:13,w:600});y+=19;b+=rect(x0,y,x1-x0,22,S,L)+rect(x0,y,X(r.v)-x0,22,mix(r.c,62),r.c)+T(x1+6,y+16,f1(r.v)+'%',{fs:13,w:700});y+=32});
    for(let i=0;i<5;i++){const v=i*25;b+=line(X(v),y-4,X(v),y+2,M)+T(X(v),y+16,v+(i===4?'%':''),{a:i?i===4?'end':'middle':'start',fill:M})}
    return BMW.svg(W,y+22,b,label||rows.map(r=>r.t+' '+f1(r.v)+'%').join('; '))}
  fig('px-hero',W=>bars(W,[{t:'standard program: drops the thinking',v:17.5,c:B},{t:"the lab's program: keeps it",v:98,c:O}]));
  fig('px-cardfig',W=>bars(W,[{t:'Marram, public evaluation set',v:110/1.2,c:M},{t:'Marram, semi-private set',v:88/1.2,c:B},{t:'Osier, semi-private set',v:85,c:'var(--c3)'},{t:'Sedge, semi-private set',v:97/1.2,c:O}]));
  // ---- our puzzle
  const fall=g=>{const n=g.map(r=>r.map(()=>0));g[0].forEach((_,j)=>{let k=g.length-1;for(let i=g.length-1;i>=0;i--)if(g[i][j])n[k--][j]=g[i][j]});return n},P=s=>s.split(' ').map(r=>[...r].map(Number)),OWN=['020 021 000','300 004 010','102 000 300'].map(s=>[P(s),fall(P(s))]);
  const own=()=>BMW.draw($('px-own'),'grid',{pairs:OWN,test:[P('401 020 300'),null],tag:'Our own puzzle, not one of ARC'});stat.push(own);

  // ---- ARC's colours and grids
  const ARC=['#000000','#0074D9','#FF4136','#2ECC40','#FFDC00','#AAAAAA','#F012BE','#FF851B','#7FDBFF','#870C25'],ARCN=['black','blue','red','green','yellow','grey','magenta','orange','sky blue','maroon'];
  const cells=(g,cs,x,y,o)=>{o=o||{};let b='';g.forEach((r,i)=>r.forEach((v,j)=>{const no=v===null||v===undefined;b+='<rect'+(o.nw&&o.nw(i,j)?' class="rd-new"':'')+' x="'+r1(x+j*cs+.5)+'" y="'+r1(y+i*cs+.5)+'" width="'+r1(cs)+'" height="'+r1(cs)+'" fill="'+(no?'var(--soft)':ARC[v])+'" stroke="#777" stroke-width=".5"/>'}));
    if(o.bad)g.forEach((r,i)=>r.forEach((v,j)=>{if(o.bad(i,j))b+='<path d="M'+r1(x+j*cs+3)+' '+r1(y+i*cs+3)+'l'+r1(cs-6)+' '+r1(cs-6)+'m0 -'+r1(cs-6)+'l-'+r1(cs-6)+' '+r1(cs-6)+'" stroke="#fff" stroke-width="4"/><path d="M'+r1(x+j*cs+3)+' '+r1(y+i*cs+3)+'l'+r1(cs-6)+' '+r1(cs-6)+'m0 -'+r1(cs-6)+'l-'+r1(cs-6)+' '+r1(cs-6)+'" stroke="#d3134f" stroke-width="2"/>'}));return b};
  const arc=(g,cs,label,bad)=>BMW.svg(g[0].length*cs+1,g.length*cs+1,cells(g,cs,0,0,{bad}),label);

  // ---- rule A and rule B on 007bbfb7
  const TK=D.tasks.find(t=>t.id==='007bbfb7').train[0],IN=TK.input,KEY=TK.output;let rule='b';
  const val=(i,j)=>{const v=IN[i/3|0][j/3|0];return v?(rule==='a'?IN[i%3][j%3]:v):0};
  function drawA(i){const el=$('px-dr-a'),W=Math.min(RD.width(el),640),side=W>=430,cs=side?Math.min(26,Math.floor((W-120)/12)):Math.min(26,Math.floor((W-4)/9)),c2=Math.min(cs,22);let b='';
    const ox=side?3*c2+64:1,oy=side?22:3*c2+48,rows=i===0?0:i===1?3:9,my=KEY.map((r,a)=>r.map((_,c)=>a<rows?val(a,c):null)),show=i===3?KEY:my;
    b+=T(1,14,'input',{fs:13,w:600})+cells(IN,c2,1,22)+(side?BMW.arrow(3*c2+12,22+1.5*c2,3*c2+52,22+1.5*c2):BMW.arrow(3*c2+12,22+1.5*c2,3*c2+52,22+1.5*c2))+(side?'':T(3*c2+62,26+1.5*c2,'output, 9 \u00d7 9',{fs:13}));
    b+=T(ox,oy-8,i===3?'the key: the real output':'output by rule '+rule.toUpperCase(),{fs:13,w:600});
    const bad=(a,c)=>i===4&&val(a,c)!==KEY[a][c];b+=cells(show,cs,ox,oy,{bad,nw:a=>i===1?a<3:i===2?a>2:i===3});
    for(let k=1;k<3;k++)b+=line(ox+3*k*cs,oy,ox+3*k*cs,oy+9*cs,'#fff',1.6)+line(ox,oy+3*k*cs,ox+9*cs,oy+3*k*cs,'#fff',1.6);
    let ok=0;KEY.forEach((r,a)=>r.forEach((v,c)=>{if(val(a,c)===v)ok++}));const y=oy+9*cs+22,full=ok===81;
    if(i===4)b+=T(ox,y,ok+' of 81 cells right',{fs:14,w:600})+rect(ox,y+10,118,28,full?G:R,full?G:R,{rx:14,k:'rd-new'})+T(ox+59,y+29,'score '+(full?1:0),{a:'middle',fs:15,w:700,fill:C});
    el.innerHTML=BMW.svg(W,y+44,b,'Rule '+rule.toUpperCase()+', step '+(i+1)+' of 5'+(i===4?': '+ok+' of 81 cells right, score '+(full?1:0):''))}
  const A=RD.anim({card:'px-fig-a',ctl:'px-ctl-a',n:5,ms:4200,label:'Step of the rule',list:'px-sx-b',draw:drawA});
  RD.seg($('px-a-rule'),m=>{rule=m;$('px-sx-a').hidden=m!=='a';$('px-sx-b').hidden=m!=='b';$('px-a-ttl').textContent=m==='a'?'The right rule gets 81 of 81 cells, and scores 1':'A wrong rule gets 67 of 81 cells right, and scores 0';A.reset(5,'px-sx-'+m)});

  // ---- 216 chains
  fig('px-sfig',W=>{const n=W>=440?27:18,c=Math.min(18,(W-2)/n);let b='',y=0;const F=[S,mix(O,35),mix(O,75),G];
    D.fits.forEach(([name,s],k)=>{const a=[...s].map(Number),hit=a.indexOf(3);b+=T(1,y+14,'Puzzle '+name+': '+(hit<0?'no chain fits all three':'chain '+(hit+1)+' is the first that fits'),{fs:13,w:600});y+=22;
      a.forEach((v,i)=>{b+=rect(1+(i%n)*c,y+(i/n|0)*c,c-2,c-2,F[v],i===hit?'var(--ink)':v?'none':L,{rx:2,sw:i===hit?2.4:1})});y+=Math.ceil(216/n)*c+14});
    let x=1;[['none',0],['1',1],['2',2],['all 3',3]].forEach(([t,v])=>{b+=rect(x,y,13,13,F[v],L,{rx:2})+T(x+18,y+11,t);x+=t.length*7+34});b+=T(x,y+11,'right');
    return BMW.svg(W,y+20,b,D.fits.map(([m,s])=>'Puzzle '+m+': '+[...s].filter(v=>v==='3').length+' of 216 chains fit all three examples').join('; '))});
  // ---- the sets
  fig('px-setfig',W=>{const V=[['ARC-AGI-1, 2019: puzzles',[['public, training',400,M],['public, evaluation',400,M],['semi-private',100,O],['private',100,B]]],['ARC-AGI-2, 2025: puzzles',[['public, training',1000,M],['public, evaluation',120,M],['semi-private',120,O],['private',120,B]]],['ARC-AGI-3, 2026: games',[['public',25,M],['semi-private',55,O],['private',55,B]]]];let b='',y=0;const l=122,w=W-l-46;
    V.forEach(([t,r],k)=>{b+=T(1,y+14,t,{fs:13,w:700});y+=22;const mx=k===2?55:1000;r.forEach(([n,v,c])=>{b+=T(1,y+13,n,{fs:12.5})+rect(l,y+2,Math.max(3,w*(k===2?.25:1)*v/mx),14,mix(c,60),c,{rx:3})+T(l+Math.max(3,w*(k===2?.25:1)*v/mx)+6,y+14,BMW.num(v),{w:600});y+=21});y+=10});
    return BMW.svg(W,y,b,V.map(([t,r])=>t+': '+r.map(x=>x[0]+' '+x[1]).join(', ')).join('; '))});
  // ---- cost
  const CK=window.PX_COST={a:['Claude Fable 5 (Max)',98.5,2.1102],b:['GPT-6.1 Sol (High)',98.5,.0593],lo:['o3 preview',75.7,26.8],hi:['o3 preview, more tries',87.5,4560]};
  fig('px-costfig',W=>{const x0=40,x1=W-14,t0=30,H=Math.min(300,Math.max(230,W*.6)),X=c=>x0+(Math.log10(c)+3)/7*(x1-x0),Y=v=>t0+(100-v)/100*H;let b='';
    [0,25,50,75,100].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-5,Y(v)+4,v+(v===100?'%':''),{a:'end',fill:M})});[.001,.01,.1,1,10,100,1000,10000].forEach((c,i)=>{b+=line(X(c),t0+H,X(c),t0+H+5,M);if(W>430||i%2)b+=T(X(c),t0+H+19,'$'+BMW.num(c).replace('0.001','.001'),{a:i===7?'end':'middle',fill:M})});
    D.cost.forEach(([n,s,c])=>{if(c>0)b+=dot(X(c),Y(s),M,3,.45)});b+=line(X(CK.b[2]),Y(98.5),X(CK.a[2]),Y(98.5),B,2)+line(X(26.8),Y(75.7),X(4560),Y(87.5),O,2);
    [[CK.a,B],[CK.b,B],[CK.lo,O],[CK.hi,O]].forEach(([p,c])=>{b+=dot(X(p[2]),Y(p[1]),c,5.5)});
    b+=T(X(.0593),t0-12,'$0.059',{a:'middle',w:600,fill:B})+T(X(2.11),t0-12,'$2.11',{a:'middle',w:600,fill:B})+T(X(26.8),Y(75.7)+20,'$26.80',{a:'middle',w:600,fill:O,halo:1})+T(X(4560),Y(87.5)+20,'$4,560',{a:'middle',w:600,fill:O,halo:1})+T(X(350),Y(75.7)+40,'o3 preview, Dec. 2024',{a:'middle',fill:O,halo:1})+T((x0+x1)/2,t0+H+37,'cost per puzzle',{a:'middle',fill:M});
    return BMW.svg(W,t0+H+42,b,'Score against cost per puzzle on ARC-AGI-1. Claude Fable 5 98.5% at $2.11; GPT-6.1 Sol 98.5% at $0.059; o3 preview 75.7% at $26.80 and 87.5% at $4,560')});

  // ---- the game: player, yellow cell, door, goal. One simulation serves the stepper and the playable version
  const MAP=['...#...','.P.#...','...D.G.','...#...','K..#...'],RN=5,CN=7;
  const fresh=()=>{const s={n:0,open:false,won:false,trail:[]};MAP.forEach((r,i)=>[...r].forEach((c,j)=>{if(c==='P')s.p=[i,j]}));s.trail.push(s.p);return s};
  const step=(s,d)=>{if(s.won)return 'won';s.n++;const q=[s.p[0]+d[0],s.p[1]+d[1]],c=(MAP[q[0]]||'')[q[1]];if(c===undefined||c==='#'||(c==='D'&&!s.open)){s.trail.push(s.p);return 'blocked'}s.p=q;s.trail.push(q);if(c==='K'&&!s.open){s.open=true;return 'key'}if(c==='G'){s.won=true;return 'goal'}return 'moved'};
  const DIR={A:[1,0],B:[0,-1],C:[-1,0],D:[0,1]},LOG='ABCD'+'ADD'+'AABB'+'CCDDDDD',AT=[0,4,7,11,18],SAY=['18 moves: none yet','moves 1 to 4: what do the buttons do?','moves 5 to 7: blocked','moves 8 to 11: the yellow cell opens the wall','moves 12 to 18: level won'];
  function board(s,W,from){const cs=Math.min(44,Math.floor((W-2)/CN));let b='';
    for(let i=0;i<RN;i++)for(let j=0;j<CN;j++){const c=MAP[i][j];b+=rect(1+j*cs,1+i*cs,cs,cs,c==='#'?mix(M,75):c==='D'&&!s.open?'var(--c4)':c==='G'?G:c==='K'&&!s.open?'#f2c200':S,L,{rx:0,sw:.8})}
    if(from!==undefined){const t=s.trail.slice(from),X=p=>1+(p[1]+.5)*cs,Y=p=>1+(p[0]+.5)*cs;if(t.length>1)b+='<polyline points="'+t.map(p=>r1(X(p))+','+r1(Y(p))).join(' ')+'" fill="none" stroke="'+B+'" stroke-width="3" stroke-dasharray="2 5" stroke-linecap="round"/>'}
    b+=rect(1+s.p[1]*cs+5,1+s.p[0]*cs+5,cs-10,cs-10,B,'var(--ink)',{rx:5,sw:1.5,k:'rd-new'});return [b,RN*cs+2,cs*CN+2]}
  const replay=n=>{const s=fresh();[...LOG].slice(0,n).forEach(k=>step(s,DIR[k]));return s};
  window.PX_GAME={fresh,step,replay,LOG,DIR,AT,direct:()=>{const s=fresh();[...'AAAB'+'CCDDDDD'].forEach(k=>step(s,DIR[k]));return s}};
  function drawG(i){const el=$('px-dr-g'),W=Math.min(RD.width(el),420),s=replay(AT[i]),[b,h]=board(s,W,i?AT[i-1]:0),n=LOG.length,bw=(W-2)/n;let y=h+20,x=b+T(1,y,i?SAY[i]:'no move made yet',{fs:13,w:600});y+=8;
    [...LOG].forEach((k,j)=>{const on=j<AT[i],now=on&&i&&j>=AT[i-1];x+=rect(1+j*bw,y,bw-2,24,on?mix(j<4?O:B,now?60:25):'none',on?(j<4?O:B):L,{rx:3,d:!on})+(on?T(1+j*bw+(bw-2)/2,y+16,k,{a:'middle',w:600,fs:12}):'')});y+=30;x+=T(1,y+12,AT[i]+' of 18 moves',{fill:M});
    el.innerHTML=BMW.svg(W,y+20,x,'The game after '+AT[i]+' moves. '+SAY[i])}
  const GA=RD.anim({card:'px-fig-g',ctl:'px-ctl-g',n:5,ms:5200,label:'Step of the game',list:'px-sx-g',draw:drawG});
  // playable, with the buttons mixed anew
  (function(){const ks=['A','B','C','D'];let s,map,last;const new_=()=>{const d=Object.values(DIR).slice();for(let i=3;i>0;i--){const j=Math.floor(Math.random()*(i+1));[d[i],d[j]]=[d[j],d[i]]}map=d;s=fresh();last='No move yet. Find out what the buttons do.';show()};
    const show=()=>{const W=Math.min(RD.width($('px-play')),340),[b,h,w]=board(s,W);$('px-pl-g').innerHTML=BMW.svg(w,h,b,'The game board, '+s.n+' moves made');$('px-pl-s').textContent='Moves: '+s.n+'. '+last};
    $('px-pl-k').innerHTML=ks.map((k,i)=>'<button data-k="'+i+'">'+k+'</button>').join('')+'<button data-k="n">Start again</button>';
    $('px-pl-k').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.k==='n')return new_();const r=step(s,map[+b.dataset.k]);if(r==='won')return;
      last={moved:'',blocked:'Nothing moved. It counts as a move.',key:'Something changed.',goal:'Level won. Without having to find out anything, 11 moves are enough: '+(s.n>11?'finding out cost you '+(s.n-11)+'.':'you lost none.')}[r];show()});
    new_();$('px-play-det').addEventListener('toggle',show);RD.onResize(show)})();

  // ---- two players on six levels
  fig('px-xyfig',W=>{const x0=38,w=(W-x0-4)/21,H=92;let b='',y=0;
    [['Player X: wins all, twice the moves',[.25,.25,.25,.25,.25,.25],O],['Player Y: as fast as the person, stuck after 3',[1,1,1,0,0,0],B]].forEach(([t,v,c])=>{b+=T(1,y+14,t,{fs:13,w:600});y+=24;let x=x0,sum=0;b+=T(x0-4,y+9,'100%',{a:'end',fs:11,fill:M})+T(x0-4,y+H,'0',{a:'end',fs:11,fill:M});
      v.forEach((s,i)=>{const bw=w*(i+1);sum+=(i+1)*s;b+=rect(x,y,bw-2,H,S,L,{rx:2})+(s?rect(x,y+H*(1-s),bw-2,H*s,mix(c,62),c,{rx:2}):'')+T(x+bw/2-1,y+H+15,i+1,{a:'middle',fill:M});x+=bw});y+=H+22;b+=T(x0,y+10,'filled: '+sum+' of 21 = '+f1(100*sum/21)+'%',{fs:14,w:700});y+=32});
    b+=T(x0,y-6,'1 to 6: number of the level',{fill:M});return BMW.svg(W,y+2,b,'Player X: six levels at 25% each, score 25.0%. Player Y: levels 1 to 3 at 100%, the rest 0, score 28.6%')});
  // ---- ten people
  fig('px-tenfig',W=>{const won=[14,17,19,22,25,31],q=Math.min(30,(W-90)/36*1);let b='',y=0;const x0=4,x1=W-44,X=v=>x0+v/36*(x1-x0);b+=T(1,13,'moves of those who won the level',{fs:13,w:600});y=22;
    won.forEach((v,i)=>{const m=i===3;b+=rect(x0,y,X(v)-x0,18,mix(m?G:B,m?75:35),m?G:B,{rx:3})+T(X(v)+6,y+14,v+(m&&W>420?'  the yardstick: 100%':''),{w:m?700:400,fs:13});y+=23});
    if(W<=420){b+=T(1,y+12,'green: the yardstick, 22 moves = 100%',{fs:13,w:600});y+=20}y+=10;b+=T(1,y+12,'gave up: not counted',{fs:13,w:600});y+=20;for(let i=0;i<4;i++){b+=rect(x0,y,X(36)-x0,14,'none',M,{rx:3,d:1});y+=19}
    return BMW.svg(W,y+2,b,'Six people won the level, with 14, 17, 19, 22, 25 and 31 moves; the yardstick is 22. Four gave up and are not counted')});
  // ---- three versions over time
  fig('px-linefig',W=>{const yr=s=>{const d=new Date(s);return d.getUTCFullYear()+(d.getUTCMonth()+d.getUTCDate()/31)/12},x0=40,x1=W-10,t0=30,H=Math.min(300,Math.max(230,W*.62)),a=2019.8,z=2027.05,X=t=>x0+(t-a)/(z-a)*(x1-x0),Y=v=>t0+(100-v)/100*H;let b='';
    [0,25,50,75,100].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-5,Y(v)+4,v+(v===100?'%':''),{a:'end',fill:M})});for(let t=2020;t<=2027;t++)b+=line(X(t),t0+H,X(t),t0+H+5,M)+(W>430||t%2?T(Math.min(X(t),x1-12),t0+H+19,t,{a:'middle',fill:M}):'');
    const st=(P,c,d)=>{let p='M'+r1(X(yr(P[0][0])))+' '+r1(Y(P[0][1]));P.slice(1).forEach(q=>{p+='H'+r1(X(yr(q[0])))+'V'+r1(Y(q[1]))});p+='H'+r1(X(2027));b+='<path d="'+p+'" fill="none" stroke="'+c+'" stroke-width="2.6"'+(d?' stroke-dasharray="5 4"':'')+'/>'};
    const v3=D.lines.v3.map((p,i)=>i?p:['2026-03-25',p[1]]),v3s=D.lines.v3s.map((p,i)=>i?p:['2026-03-25',p[1]]);
    st(D.lines.v1,B);st(D.lines.v2,O);st(v3s,'var(--c3)',1);st(v3,'var(--c3)');
    [['ARC-AGI-1',B],['ARC-AGI-2',O],['ARC-AGI-3','var(--c3)']].forEach(([t,c],i)=>{b+=line(x0+i*100,10,x0+i*100+18,10,c,3)+T(x0+i*100+23,14,t,{w:700,fill:c})});
    return BMW.svg(W,t0+H+26,b,'Best scores: ARC-AGI-1 from 17% in 2020 to 98.5% in June 2026; ARC-AGI-2 from 2025 to 95.8% in November 2026; ARC-AGI-3 from 0.51% in March 2026 to 100% in November 2026')});

  // ---- calculator for the score of a game
  (function(){const PRE={hand:[[10,20,30],[5,40,30],3],two:[[10,15,20,25,30,35],[20,30,40,50,60,70],6],stop:[[10,15,20,25,30,35],[10,15,20,25,30,35],3],fast:[[10,15,20,25,30,35],[5,8,10,13,15,18],6]},tb=$('px-rh-t'),out=$('px-rh-out');
    const calc=()=>{const g=k=>[...tb.querySelectorAll('[data-k="'+k+'"]')],h=g('h').map(x=>+x.value),a=g('a').map(x=>+x.value),d=g('d').map(x=>x.checked);let W=0,sum=0,cap=0,go=true;
      h.forEach((x,i)=>{const w=i+1;W+=w;if(!d[i])go=false;const over=a[i]>5*x,ok=go&&a[i]>0&&x>0&&!over;if(!ok)go=false;const s=ok?Math.min(1.15,(x/a[i])**2):0;if(ok)cap+=w;sum+=w*s;$('px-rh-s'+i).textContent=ok?s.toFixed(2):over&&d[i]?'0 (stopped)':'0'});
      const e=Math.min(sum,cap)/W;out.innerHTML='<b>Score of this game: '+f1(100*e)+'%</b>'+(sum>cap+1e-9?' (without the cap by levels won it would be '+f1(100*sum/W)+'%)':'')+'. Levels won count '+cap+' of '+W+'.';};
    const load=m=>{const [h,a,n]=PRE[m];tb.innerHTML='<tr><th>level</th><th>person</th><th>model</th><th>won</th><th>score</th></tr>'+h.map((x,i)=>'<tr><td>'+(i+1)+'</td><td><input type="number" min="1" value="'+x+'" data-k="h" aria-label="person, moves on level '+(i+1)+'"></td><td><input type="number" min="1" value="'+a[i]+'" data-k="a" aria-label="model, moves on level '+(i+1)+'"></td><td><input type="checkbox" data-k="d"'+(i<n?' checked':'')+' aria-label="level '+(i+1)+' won"></td><td id="px-rh-s'+i+'"></td></tr>').join('');calc()};
    tb.addEventListener('input',calc);RD.seg($('px-rh-pre'),load);load('hand')})();

  // ---- solve five real puzzles
  (function(){const tb=$('px-sv-task'),ORD=['25ff71a9','3c9b0459','d4f3cd78','007bbfb7','28a6681f'].map(id=>D.tasks.find(t=>t.id===id)),pal=$('px-sv-pal'),box=$('px-sv-ed'),R_=$('px-sv-r'),C_=$('px-sv-c'),res=$('px-sv-res'),ans=$('px-sv-ans');let t,ed,tries,done,col=1,cur=0,paint=false;
    tb.innerHTML=ORD.map((x,i)=>'<button data-m="'+i+'"'+(i?'':' class="on"')+'>'+(i+1)+(i===4?' (hard)':'')+'</button>').join('');
    pal.innerHTML=ARC.map((c,i)=>'<button data-c="'+i+'" style="background:'+c+'" aria-label="'+ARCN[i]+'" title="'+ARCN[i]+'"'+(i===1?' class="on"':'')+'></button>').join('');
    pal.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;col=+b.dataset.c;pal.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b))});
    const wid=()=>RD.width($('px-solver')),cs=(r,c)=>Math.max(9,Math.min(30,Math.floor(Math.min(330,wid()-8)/Math.max(r,c))));
    const draw=()=>{box.innerHTML=arc(ed,cs(ed.length,ed[0].length),'your output grid');box.firstChild.classList.add('px-ed')};
    const size=(r,c)=>{r=Math.max(1,Math.min(30,r|0));c=Math.max(1,Math.min(30,c|0));ed=Array.from({length:r},(_,i)=>Array.from({length:c},(_,j)=>ed&&ed[i]&&ed[i][j]!==undefined?ed[i][j]:0));R_.value=r;C_.value=c;draw()};
    const show=()=>{const mx=Math.max(...t.train.flatMap(p=>[p.input[0].length+p.output[0].length])),d=Math.max(4,Math.min(15,Math.floor((Math.min(wid(),420)-60)/mx)));
      $('px-sv-demos').innerHTML=t.train.map((p,j)=>'<div class="p">'+arc(p.input,d,'example '+(j+1)+', input')+'<span class="ar">&rarr;</span>'+arc(p.output,d,'example '+(j+1)+', output')+'</div>').join('');const ti=t.test[0].input;$('px-sv-in').innerHTML=arc(ti,Math.min(22,cs(ti.length,ti[0].length)),'test input')};
    const load=i=>{cur=i;t=ORD[i];tries=0;done=false;res.textContent='';ans.innerHTML='';$('px-sv-meta').textContent=(t.v==='arc1'?'ARC-AGI-1, public training set, ':'ARC-AGI-2, public evaluation set, ')+t.id+', '+t.train.length+' examples. Two tries.';show();ed=null;size(3,3)};
    const at=e=>{const s=box.firstChild;if(!s||done)return;const r=s.getBoundingClientRect(),x=Math.floor((e.clientX-r.left)/r.width*ed[0].length),y=Math.floor((e.clientY-r.top)/r.height*ed.length);if(ed[y]&&ed[y][x]!==undefined&&ed[y][x]!==col){ed[y][x]=col;draw()}};
    box.addEventListener('pointerdown',e=>{paint=true;at(e)});addEventListener('pointerup',()=>paint=false);box.addEventListener('pointermove',e=>{if(paint)at(e)});
    const rs=()=>{if(!done)size(+R_.value,+C_.value)};R_.addEventListener('change',rs);C_.addEventListener('change',rs);
    $('px-sv-copy').addEventListener('click',()=>{if(done)return;ed=t.test[0].input.map(r=>r.slice());size(ed.length,ed[0].length)});$('px-sv-clr').addEventListener('click',()=>{if(done)return;ed=ed.map(r=>r.map(()=>0));draw()});
    $('px-sv-sub').addEventListener('click',()=>{if(done)return;const k=t.test[0].output,sz=ed.length===k.length&&ed[0].length===k[0].length;let w=0;if(sz)k.forEach((r,i)=>r.forEach((v,j)=>{if(ed[i][j]!==v)w++}));tries++;
      if(sz&&!w){done=true;res.textContent='Right on try '+tries+': score 1.'}else if(tries<2)res.textContent='Not right. One try left. ARC does not say which cell is wrong, and the size counts too.';
      else{done=true;res.textContent='Not solved in two tries. '+(sz?w+(w>1?' cells':' cell')+' wrong':'The size is wrong: '+k.length+' rows and '+k[0].length+' columns')+'. The answer:';ans.innerHTML=arc(k,Math.min(22,cs(k.length,k[0].length)),'the answer',(i,j)=>sz&&ed[i][j]!==k[i][j])}});
    RD.seg(tb,m=>load(+m));load(0);const again=()=>{show();draw()};$('px-sv-det').addEventListener('toggle',again);RD.onResize(again)})();

  const all=()=>stat.forEach(f=>f());RD.onRender(all);all();RD.onResize(()=>{all();A.redraw();GA.redraw()});
})();
