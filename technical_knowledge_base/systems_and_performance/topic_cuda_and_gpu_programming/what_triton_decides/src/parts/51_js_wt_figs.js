// The figures of lesson 19, 2D: the course's shared drawings (CUW) and 50_js_wt_data.js (WTD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.WTD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=WTD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('wt-strip').innerHTML=CUW.strip({lesson:19});$('wt-place').textContent=CUW.place(19);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o)),arr=(x1,y1,x2,y2,c)=>CUW.arrow(x1,y1,x2,y2,{c:c,w:2.2});
  // a box with wrapped, centred lines; returns [svg, height]
  const box=(x,y,w,lines,c,o)=>{o=o||{};const t=[];lines.forEach((s,i)=>CUW.wrap(s,w-14,12.5).forEach(q=>t.push([q,i===0&&o.head!==false])));const h=Math.max(o.h||0,t.length*17+12);return [rect(x,y,w,h,mix(c,o.p===undefined?14:o.p),c,o)+t.map(([q,b],i)=>mid(x+w/2,y+(h-t.length*17)/2+13+i*17,q,{fs:12.5,w:b?700:0})).join(''),h]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const play=(k,n,f,label,ms)=>{const el=$('wt-dr-'+k),q=RD.anim({card:'wt-fig-'+k,ctl:'wt-ctl-'+k,n:n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||5200,label:label,list:'wt-sx-'+k});RD.onResize(()=>q.redraw())};
  const us=v=>v>=100?num(Math.round(v)):v.toFixed(2);

  // ---- the opening
  fig('wt-hero',W=>CUW.bars({width:W,bars:[{name:'tiles of 16 × 16',us:D.hero[0],limit:535,kind:'wait'},{name:'tiles of 64 × 128',us:D.hero[1],limit:535,kind:'calculate'}]}));

  // ---- 1: the result cut up, one program
  fig('wt-cfg',W=>{const w=Math.min(W-4,380),x0=(W-w)/2,h=w,cw=w/32,ch=h/64;let q=rect(x0,2,w,h,mix(A,7),A,{rx:2});for(let i=1;i<32;i++)q+='<line x1="'+r1(x0+i*cw)+'" x2="'+r1(x0+i*cw)+'" y1="2" y2="'+r1(2+h)+'" stroke="var(--line)" stroke-width=".7"/>';for(let i=1;i<64;i++)q+='<line x1="'+r1(x0)+'" x2="'+r1(x0+w)+'" y1="'+r1(2+i*ch)+'" y2="'+r1(2+i*ch)+'" stroke="var(--line)" stroke-width=".7"/>';
    q+=rect(x0+9*cw,2+20*ch,cw,ch,L,L,{rx:0});let y=h+20;q+=mid(W/2,y,'32 tiles across, 64 down: 2,048 programs',{fs:12.5,w:600});y+=14;q+=arr(x0+9.5*cw,2+21*ch+2,x0+9.5*cw,2+h-3,L);
    [['one tile','64 × 128 = 8,192 results',L],['4 warps','128 threads, 64 results each',K],['64 turns','K = 64 products of each sum',A],['3 stages','2 pairs wait: 49,152 bytes',O]].forEach(([a,b,c],i)=>{const g=8,bw=(W-g-2)/2;const bh=bw<230?66:50;q+=box(1+(i%2)*(bw+g),y+Math.floor(i/2)*(bh+8),bw,[a,b],c,{p:16,h:bh})[0];if(i===3)y+=2*bh+10});return CUW.svg(W,y,q,'The result of 4,096 by 4,096 numbers, cut into tiles of 64 rows and 128 columns for 2,048 programs; one program has 4 warps, 64 turns and 3 stages')});

  // ---- 2: relative times
  fig('wt-two',W=>{const lw=82,cap=2.6,sc=(W-lw-46)/cap;let q='',y=2;q+=rect(2,y,12,12,mix(A,45),A,{rx:2})+T(20,y+11,'large matmul',{fs:12.5});q+=rect(W/2,y,12,12,mix(L,45),L,{rx:2})+T(W/2+18,y+11,'small matmul',{fs:12.5});y+=24;
    D.search.forEach(([t,b,s])=>{q+=T(1,y+20,t,{fs:12.5});[[b,A],[s,L]].forEach(([v,c],i)=>{const w=Math.min(v,cap)*sc,yy=y+i*15,best=v<1.0005;q+=rect(lw,yy,w,13,mix(c,best?85:35),c,{rx:2})+T(lw+w+5,yy+11,v.toFixed(v>10?0:1),{fs:12,w:best?700:0});if(v>cap)q+='<path d="M'+r1(lw+w*.86)+' '+(yy-1)+'l5 15M'+r1(lw+w*.86+6)+' '+(yy-1)+'l5 15" stroke="var(--card)" stroke-width="3"/>'});y+=38});
    return CUW.svg(W,y,q,D.search.map(([t,b,s])=>t+': '+b.toFixed(2)+' and '+s.toFixed(2)+' times the best').join('; '))});

  // ---- 3: 19 launches
  fig('wt-layer',W=>{const S=[['k','0','LayerNorm'],['m',2,'matmul for q, k, v'],['k','1, 2','bias, order: q and k'],['m',1,'matmul q × k'],['k','3','scale, mask, softmax'],['k','4','bias, order: v'],['m',1,'matmul × v'],['k','5','order'],['m',2,'matmul'],['k','6','bias, residual, LayerNorm'],['m',2,'matmul, wider'],['k','7','bias, GELU'],['m',2,'matmul, back'],['k','8','bias, two sums']];let q='',y=1;const w=Math.min(W-2,420),x=(W-w)/2;
    S.forEach(([k,n,t],i)=>{const c=k==='k'?G:O,on=n==='3';if(i)y+=3;q+=rect(x,y,w,24,mix(c,on?42:16),c,{rx:5,sw:on?2.2:1})+T(x+10,y+16.5,k==='k'?'kernel '+n:n+(n===1?' launch':' launches'),{fs:12.5,w:700})+T(x+108,y+16.5,t,{fs:12.5});y+=24});return CUW.svg(W,y+3,q,S.map(s=>(s[0]==='k'?'kernel '+s[1]:'library, '+s[1])+': '+s[2]).join('; '))});

  // ---- 4: the first call
  const P=[['reading',A],['fingerprints',M],['writing',G],['a launcher',O],['translating',K],['trying',L]],end=D.first.reduce((a,b)=>a+b,0),at=i=>D.first.slice(0,i).reduce((a,b)=>a+b,0);
  play('a',6,(W,s)=>{const lw=88,X=t=>lw+t/end*(W-lw-4);let q='',y=4;P.forEach(([n,c],i)=>{const on=i===s;q+=T(1,y+19,n,{fs:12.5,w:on?700:0,fill:i<=s?I:M});q+='<line x1="'+lw+'" x2="'+(W-4)+'" y1="'+(y+29)+'" y2="'+(y+29)+'" stroke="var(--line)"/>';if(i<=s){const x=X(at(i)),w=Math.max(3,X(at(i+1))-x),t=D.first[i].toFixed(2)+' s',r=x+w+44<W;q+=rect(x,y+3,w,22,mix(c,on?60:28),c,{rx:3,sw:on?2:1,c:on?'rd-new':''})+T(r?x+w+5:x-5,y+19,t,{fs:12.5,w:on?700:0,a:r?'':'end'})}y+=33});
    for(let t=0;t<=end;t+=.5)q+='<line x1="'+r1(X(t))+'" x2="'+r1(X(t))+'" y1="'+y+'" y2="'+(y+5)+'" stroke="var(--mute)"/>'+T(X(t),y+18,t===0?'0 s':String(t),{fs:12,fill:M,a:t===0?'':'middle'});y+=30;
    const note=['your Python becomes a list of operations','does the folder still fit?','the list becomes the text of one kernel','a small C program that launches kernels','three times: tiles of 1, 8 and 32 rows','the three race on your data; one stays'][s];const [b,h]=box(1,y,W-2,[note],P[s][1],{p:12,head:false});return CUW.svg(W,y+h+2,q+b,P[s][0]+': '+D.first[s]+' s, '+note)},'Part of the first call');

  // ---- 5: the candidates
  fig('wt-cand',W=>{let q='',y=2;const mx=Math.max(...D.cand.map(([r,t])=>Math.max(t,2097152/r/2180)));D.cand.forEach(([r,t])=>{const p=2097152/r/2180,k=(W-6)/mx,c=r===8?G:M;q+=T(2,y+13,r+(r===1?' row':' rows')+': measured '+num(Math.round(t))+' µs, start '+num(Math.round(p))+' µs'+(r===8?', kept':''),{fs:12.5,w:r===8?700:0});y+=20;q+=rect(3,y,t*k,20,'none',c,{rx:3,sw:r===8?2:1})+rect(3,y+5,p*k,10,mix(L,55),L,{rx:2});y+=32});return CUW.svg(W,y-4,q,D.cand.map(([r,t])=>r+' rows: '+Math.round(t)+' µs, start of the programs '+Math.round(2097152/r/2180)+' µs').join('; '))});

  // ---- 5 and 7: two kernels, each with its search and its file
  const pair=(o)=>W=>{const g=12,w=(W-g-2)/2,x2=w+g+1;let q='',m=0;const col=(x,L4,c,hot)=>{let y=1;L4.forEach((l,i)=>{if(i){q+=arr(x+w/2,y+1,x+w/2,y+17,c);y+=19}const on=hot&&i>=2;const [z,h]=box(x,y,w,l,on?hot:c,{p:on?30:12,h:i===3?100:66});q+=z;y+=h});m=Math.max(m,y)};
    col(1,o[0],A,null);col(x2,o[1],A,o[2]);return CUW.svg(W,m+3,q,'Left: '+o[0].map(l=>l.join(' ')).join('; ')+'. Right: '+o[1].map(l=>l.join(' ')).join('; '))};
  fig('wt-pair',pair([[['first call','32 rows'],['kernel 1','for exactly 32 rows'],['its search and its file','3 tiles tried with 32 rows, the winner in a .best_config'],['made for','32 rows, in this start and the next']],[['first new number','64 rows'],['kernel 2','for any number of rows'],['its search and its file','3 tiles tried with 64 rows, the winner in a .best_config'],['made for','every later number from 2 on, in this start and the next: 4,096, 2,097,152, ...']],L]));
  fig('wt-pair2',pair([[['first call','a test, 32 rows'],['kernel 1','for exactly 32 rows'],['its file','"XBLOCK": 8, chosen with 32 rows'],['the large tensor','never comes here']],[['second call','a test, 64 rows'],['kernel 2','for any number of rows'],['its file','"XBLOCK": 1, chosen with 64 rows'],['the large tensor','2,097,152 rows come here: 2,097,152 programs, 940 µs']],B]));

  // ---- 6: two roads
  fig('wt-fma',W=>{const g=12,w=(W-g-2)/2,x2=w+g+1;let q='',m=0;[[1,'two instructions',[['multiply','1.23 × 1.23 = 1.5129'],['round','1.51'],['subtract','1.51 − 1.51'],['result','0']],A],[x2,'one instruction',[['multiply','1.23 × 1.23 = 1.5129'],['do not round','1.5129'],['subtract','1.5129 − 1.51'],['round: result','0.0029']],L]].forEach(([x,t,S,c])=>{let y=14;q+=mid(x+w/2,y,t,{w:700});y+=10;S.forEach(([a,b],i)=>{if(i){q+=arr(x+w/2,y+1,x+w/2,y+17,c);y+=19}const [z,h]=box(x,y,w,[a,b],c,{p:i===1||i===3?34:12,h:62});q+=z;y+=h});m=Math.max(m,y)});return CUW.svg(W,m+3,q,'Two instructions round 1.5129 to 1.51 and give 0; one instruction keeps 1.5129 and gives 0.0029')});

  // ---- 7: two sizes
  fig('wt-size',W=>{let q='',y=2;[['64 rows (what the search saw)',D.tried,A],['2,097,152 rows (the real work)',D.large,L]].forEach(([t,v,c])=>{q+=T(1,y+12,t,{fs:13,w:700});y+=22;const mx=Math.max(...v.map(x=>x[1]));v.forEach(([r,u])=>{const w=u/mx*(W-150);q+=T(1,y+15,r+(r===1?' row':' rows'),{fs:12.5})+rect(64,y,w,20,mix(c,30),c,{rx:3})+T(64+w+6,y+15,us(u)+' µs',{fs:12.5});y+=26});y+=12});return CUW.svg(W,y-8,q,'At 64 rows: '+D.tried.map(x=>x.join(' rows ')+' µs').join(', ')+'. At 2,097,152 rows: '+D.large.map(x=>x.join(' rows ')+' µs').join(', '))});

  stat.forEach(f=>{f();RD.onRender(f);RD.onResize(f)});
})();
