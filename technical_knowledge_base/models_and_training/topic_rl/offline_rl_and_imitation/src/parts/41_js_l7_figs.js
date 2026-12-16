// ---- Lesson 7 (Reading tab): the figures on the cliff. Grids are drawn by the course's world (RLW engine, RLWD drawings; ../../src/world);
// every number comes from window.L7 (40_js_l7_0data.js, written by src/l7_numbers.py). Every call passes the tab 't-read' explicitly,
// because 21_js_rd_common.js sets the default tab of the older scripts (now the Advanced tab) to 't-adv'. ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD||!window.L7)return;
const R=RLW,D=RLWD,P=L7,$=id=>document.getElementById(id),TAB='t-read';
const g=R.stage4(),MAXC=84,W=el=>Math.min(RD.width(el),560);
const mi=s=>String(s).replace(/-/g,'−');
const f2=v=>mi((Math.round(v*100)/100).toFixed(2));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'" font-weight="'+(o.w||400)+'"'+(o.halo?' class="halo"':'')+'>'+s+'</text>'};
const svg=(w,h,b,l)=>'<svg class="rlwd" viewBox="0 0 '+w.toFixed(0)+' '+h.toFixed(0)+'" width="'+w.toFixed(0)+'" height="'+h.toFixed(0)+'" role="img" aria-label="'+l+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const reg=f=>{RD.onRender(f,TAB);RD.onResize(f,TAB);f()};
const MV='UDLR',DATA='var(--c1)';
// a policy given as {cell: 'U'|'D'|'L'|'R'} -> RLWD's per-cell probabilities
function polOf(moves){const p=new Array(g.n).fill(null);for(const n in moves){const s=R.cidx(g,n);p[s]=[0,0,0,0];p[s][MV.indexOf(moves[n])]=1}return p}
const fillOf=(cells,col)=>{const o={};for(const c of cells)o[c]=col||DATA;return o};
const pick=(obj,cells)=>{const o={};for(const c of cells)o[c]=obj[c];return o};
const live=g.live.map(s=>R.cname(g,s));
const grid=(el,o)=>D.grid(g,Object.assign({width:W(el),maxCell:MAXC},o));
// a Q table {cell: [U,D,L,R]} -> RLWD's array by cell index; untried moves (count 0 in log 2) can be replaced
function qArr(Q,untriedAs){const a=new Array(g.n).fill(null),C=P.log2.counts;for(const n in Q){const q=Q[n].slice();
  if(untriedAs!==undefined)for(let k=0;k<4;k++)if(!C[n]||!C[n][k])q[k]=untriedAs;a[R.cidx(g,n)]=q}return a}
// dashed boxes around the numbers of untried moves (same positions as RLWD.grid's Q numbers)
function untriedBoxes(el,cells,col){const Lo=D.layout(g,{width:W(el),maxCell:MAXC}),c=Lo.c,C=P.log2.counts,nar=c<70;let b='';
  for(const n of cells){const s=R.cidx(g,n),x=Lo.L+(s%g.w)*c,y=Lo.T+Math.floor(s/g.w)*c;
    const pos=[[x+c/2,y+c*0.2],[x+c/2,y+c*0.8],nar?[x+11,y+c/2]:[x+c*0.22,y+c/2],nar?[x+c-11,y+c/2]:[x+c*0.78,y+c/2]],bw=Math.min(26,c*0.4);
    for(let k=0;k<4;k++)if(!C[n]||!C[n][k])b+='<rect x="'+(pos[k][0]-bw/2).toFixed(1)+'" y="'+(pos[k][1]-9).toFixed(1)+'" width="'+bw.toFixed(1)+'" height="17" rx="4" fill="none" stroke="'+(col||'var(--c2)')+'" stroke-width="1.6" stroke-dasharray="3 2"/>'}
  return b}
const withOverlay=(s,extra)=>s.replace(/<\/svg>$/,extra+'</svg>');

// ---- Fig. 1: log 1 ----
(function(){const el=$('of-f1');if(!el)return;const cells=P.log1.cells,txt={};for(const c of cells)txt[c]=String(P.log1.walks);
  reg(()=>{el.innerHTML=grid(el,{fill:fillOf(cells),text:txt,pi:polOf(pick(P.expert.moves,cells)),label:'Log 1: the cells the expert walks'})})})();

// ---- Fig. 2: the clone's table ----
(function(){const el=$('of-f2');if(!el)return;const cells=P.log1.cells,txt={};for(const c of live)if(cells.indexOf(c)<0)txt[c]='?';
  reg(()=>{el.innerHTML=grid(el,{fill:fillOf(cells),text:txt,pi:polOf(P.bc.labels),label:'The clone: the logged move in 9 cells, nothing in 10'})})})();

// ---- Fig. 3: one walk of the clone ----
(function(){const el=$('of-f3'),cap=$('of-f3c');if(!el)return;const wk=P.bc.walk.cells,cells=P.log1.cells;
  const up=[0,5,6,8,9,15,21,21],hl=[['a4'],['d2'],['d3'],['b3'],['a4'],['d2'],['f4'],[]];
  const caps=['Shaded: the 9 cells with data (logged move 0.9). White: no data (each move 1/4).','Five logged moves: a4 a3 a2 b2 c2 d2.','A slip: down from d2 to d3, a cell with no data.','Random picks: left to c3, left to b3.','Down from b3: the cliff, −100, back to a4.','a4 a3 (a slip into the wall) a3 a2 b2 c2 d2.','Up to d1 (no data), down to d2, then e2 f2 f3 f4.','21 moves, one fall: return −120 (expert −9).'];
  function draw(i){const w=up[i],sub=i>=5&&i<7?wk.slice(9):wk,k=i>=5&&i<7?w-9:w;
    el.innerHTML=grid(el,{fill:fillOf(cells),walk:sub,walkUpto:k,hl:hl[i],label:'One walk of the clone'});cap.textContent=caps[i]}
  const an=RD.anim({tab:TAB,card:'of-f3k',ctl:'of-f3n',n:up.length,ms:5000,list:'sx-f3',label:'Step',draw});RD.onResize(()=>an.redraw(),TAB)})();

// ---- Fig. 4: DAgger's rounds ----
(function(){const el=$('of-f4'),cap=$('of-f4c');if(!el)return;const Rd=P.dagger.rounds;
  const lab=[Rd[0].labelled,Rd[0].labelled,Rd[1].labelled,Rd[3].labelled,Rd[3].labelled];
  const newc=[[],Rd[0].new_cells,Rd[0].new_cells,Rd[1].new_cells.concat(Rd[2].new_cells),live.filter(c=>Rd[3].labelled.indexOf(c)<0)];
  const caps=['Round 1: 9 labelled cells; the clone averages '+f2(Rd[0].V_start)+'.','Its walks reach '+Rd[0].new_cells.join(', ')+' (outlined), with no label.','The expert labels them: 14 cells, '+f2(Rd[1].V_start)+'.','Rounds 2 and 3 add '+Rd[1].new_cells.concat(Rd[2].new_cells).join(', ')+': 17 cells, '+f2(Rd[3].V_start)+'.','Still unlabelled: '+newc[4].join(' and ')+'. All 19 labelled: '+f2(P.bc.all_cells_labelled.V_start)+'.'];
  function draw(i){const hl={};for(const c of newc[i])hl[c]=i===4?'var(--bad)':'var(--acc)';
    el.innerHTML=grid(el,{fill:fillOf(lab[i]),pi:polOf(pick(P.expert.moves,lab[i])),hl,label:'DAgger round by round'});cap.textContent=caps[i]}
  const an=RD.anim({tab:TAB,card:'of-f4k',ctl:'of-f4n',n:5,ms:5200,list:'sx-f4',label:'Step',draw});RD.onResize(()=>an.redraw(),TAB)})();

// ---- Fig. 5: log 2 and what plain Q-learning makes of it ----
(function(){const el=$('of-f5'),cap=$('of-f5c');if(!el)return;const L2=P.log2,V=new Array(g.n).fill(0);for(const n in L2.visits)V[R.cidx(g,n)]=L2.visits[n];
  const edge=['a4','a3','b3','c3','d3','e3','f3','f4'],loop=P.naive.walk.cells.concat(['b3','a3','b3']);
  const caps=['Visits per cell in log 2: 728 moves, 8 falls, average return −30.40.','The edge path: every move is in the log, from five walks; no walk took it all.','Plain Q-learning: Q(a4, up) = '+mi(P.naive.believed_start)+'. The goal is at least 7 moves away.','Its greedy walk: a4 a3 b3 a3 b3 ... for ever.'];
  function draw(i){let o={V,vDigits:0,label:'Log 2'};
    if(i===1)o=Object.assign(o,{walk:edge});
    if(i===2)o={fill:{a4:'var(--acc)'},text:{a4:'−2'},hl:['a4'],label:'What plain Q-learning believes'};
    if(i===3)o={walk:loop,hl:['a3','b3'],label:'The greedy walk loops'};
    el.innerHTML=grid(el,o);cap.textContent=caps[i]}
  const an=RD.anim({tab:TAB,card:'of-f5k',ctl:'of-f5n',n:4,ms:5200,list:'sx-f5',label:'Step',draw});RD.onResize(()=>an.redraw(),TAB)})();

// ---- Fig. 6: the learned Q table, read back from b3 ----
(function(){const el=$('of-f6'),cap=$('of-f6c');if(!el)return;const Q=qArr(P.naive.Q);
  const unt=live.filter(n=>{const c=P.log2.counts[n];return !c||c.indexOf(0)>=0});
  const hl=[[],['b3'],['a3','b3'],['a4','a3','b3'],{c3:'var(--bad)'}];
  const caps=['Q after Q-learning on log 2; dashed: the 16 moves the log never tried.','Q(b3, left): never tried, still 0, the largest in b3.','Q(a3, right) = −1 + max Q(b3) = −1 + 0 = −1.','Q(a4, up) = −1 + max Q(a3) = −1 + (−1) = −2.','Every untried move sits at 0; c3 down is the cliff, really −107.'];
  function draw(i){const s=grid(el,{Q,hl:hl[i],label:'Q-learning on log 2'});el.innerHTML=withOverlay(s,untriedBoxes(el,i===1?['b3']:i===4||i===0?unt:[]));cap.textContent=caps[i]}
  const an=RD.anim({tab:TAB,card:'of-f6k',ctl:'of-f6n',n:5,ms:5200,list:'sx-f6',label:'Step',draw});RD.onResize(()=>an.redraw(),TAB)})();

// ---- Fig. 7: the constrained learner ----
(function(){const el=$('of-f7');if(!el)return;const Q=qArr(P.constrained.Q,-Infinity);
  reg(()=>{el.innerHTML=grid(el,{Q,hl:P.constrained.walk.cells.slice(0,-1),label:'Q-learning on log 2 with the max over logged moves only'}).replace(/>−∞</g,'>×<')})})();

// ---- Fig. 8: CQL and IQL on number lines ----
(function(){const el=$('of-f8'),cap=$('of-f8c');if(!el)return;const NQ=P.naive.Q.b3,CQ=P.cql.runs['0.1'].Q.b3,IQ=P.iql['0.9'],ca=P.log2.counts.a3;
  const MN=['up','down','left','right'],COL=['var(--c1)','var(--rlw-cliff)','var(--c2)','var(--c4)'],H=215,L=70,Rm=18;
  const anc=(x,w)=>x>w-50?'end':x<L+40?'start':'middle';
  function axis(w,y,lo,hi,ticks){const X=v=>L+(v-lo)/(hi-lo)*(w-L-Rm);let b='';for(const t of ticks)b+=T(X(t),y,mi(t),{fs:11,fill:'var(--mute)'});return b}
  function line(w,y,lo,hi,vals,lab,untried,sizes){const X=v=>L+(Math.max(lo,Math.min(hi,v))-lo)/(hi-lo)*(w-L-Rm);let b='';
    b+='<line x1="'+L+'" x2="'+(w-Rm)+'" y1="'+y+'" y2="'+y+'" stroke="var(--line)" stroke-width="1.5"/>'+T(L-8,y+4,lab,{a:'end',fs:12,w:600});
    const order=vals.map((v,k)=>k).sort((p,q)=>vals[p]-vals[q]);
    // labels: each next to its dot, above the line first, then below, then further out, never over another label
    const LV=[-13,21,-27,35],placed=[];
    order.forEach((k,j)=>{const v=vals[k],off=v<lo,x=X(v),r=sizes?3+Math.sqrt(sizes[k])*1.6:6;
      b+='<circle cx="'+x.toFixed(1)+'" cy="'+y+'" r="'+r.toFixed(1)+'" fill="'+COL[k]+'" fill-opacity="'+(sizes?.75:1)+'"'+(untried===k?' stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="2 2"':'')+'/>';
      const t=MN[k]+(sizes?' ×'+sizes[k]:'')+' '+f2(v)+(off?' (off scale)':''),a=off?'start':anc(x,w),tw=t.length*6.3;
      const x0=a==='start'?x:a==='end'?x-tw:x-tw/2;let lv=0;
      if(sizes)lv=j%2?1:0;else while(lv<LV.length-1&&placed.some(q=>q.lv===lv&&x0<q.x1+6&&q.x0<x0+tw+6))lv++;
      placed.push({lv,x0,x1:x0+tw});
      const yy=sizes?(lv?y+r+14:y-r-6):y+LV[lv];
      b+=T(x,yy,t,{fs:11.5,a,halo:1,w:untried===k?700:400})});
    return b}
  function draw(i){const w=W(el);let b='';
    if(i<2){b+=line(w,80,-16,0,NQ,'plain',2);if(i===1)b+=line(w,170,-16,0,CQ,'CQL',2);b+=axis(w,H-6,-16,0,[-16,-12,-8,-4,0]);
      el.innerHTML=svg(w,H,b,'The four values of b3');}
    else{const lo=-12.5,hi=-8,X=v=>L+(v-lo)/(hi-lo)*(w-L-Rm),y=105,mean=P.iql_a3_mean;
      b+='<line x1="'+X(mean).toFixed(1)+'" x2="'+X(mean).toFixed(1)+'" y1="'+(y-40)+'" y2="'+(y+30)+'" stroke="var(--mute)" stroke-dasharray="4 3"/>'+T(X(mean),y+44,'average '+f2(mean),{fs:11,fill:'var(--mute)',a:anc(X(mean),w)});
      b+='<line x1="'+X(IQ.V.a3).toFixed(1)+'" x2="'+X(IQ.V.a3).toFixed(1)+'" y1="'+(y-52)+'" y2="'+(y+30)+'" stroke="var(--acc)" stroke-width="2.5"/>'+T(X(IQ.V.a3),y-58,'V(a3) = '+f2(IQ.V.a3),{fs:12,fill:'var(--acc)',w:700,halo:1,a:'end'});
      b+=line(w,y,lo,hi,IQ.Q.a3,'IQL, a3',-1,ca);b+=axis(w,H-6,lo,hi,[-12,-11,-10,-9,-8]);
      el.innerHTML=svg(w,H,b,'IQL at a3: the expectile of the logged values')}
    cap.textContent=['b3 under plain Q-learning: left (dashed ring) was never tried and is still 0.','CQL (α_CQL = 0.1): left pushed down to '+f2(CQ[2])+'; up '+f2(CQ[0])+', right '+f2(CQ[3])+'.','IQL (τ = 0.9) at a3: V = '+f2(IQ.V.a3)+' from the logged moves only; their average '+f2(P.iql_a3_mean)+'.'][i]}
  const an=RD.anim({tab:TAB,card:'of-f8k',ctl:'of-f8n',n:3,ms:5600,list:'sx-f8',label:'Step',draw});RD.onResize(()=>an.redraw(),TAB)})();

// ---- generalised policy iteration, this lesson's version ----
(function(){const el=$('of-gpi');if(!el)return;
  function arrow(x1,y1,x2,y2,col){const a=Math.atan2(y2-y1,x2-x1),h=7;return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x2-Math.cos(a)*h*.7).toFixed(1)+'" y2="'+(y2-Math.sin(a)*h*.7).toFixed(1)+'" stroke="'+col+'" stroke-width="2" stroke-linecap="round"/><path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-h*Math.cos(a-.45)).toFixed(1)+' '+(y2-h*Math.sin(a-.45)).toFixed(1)+'L'+(x2-h*Math.cos(a+.45)).toFixed(1)+' '+(y2-h*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/>'}
  function draw(){const w=Math.min(440,RD.width(el)),H=220,x0=14,x1=w-40,ym=H*.5,yt=H*.16,yb=H*.84;let b='';
    const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
    const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0)),Pp=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)Pp.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);
    b+='<line x1="'+x0+'" y1="'+yt+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c1)" stroke-width="2.5"/><line x1="'+x0+'" y1="'+yb+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c2)" stroke-width="2.5"/>';
    b+=T(x0,yt-8,'evaluate: Q from logged moves only',{a:'start',fill:'var(--c1)',fs:12});
    b+=T(x0,yb+18,'improve: greedy among logged moves',{a:'start',fill:'var(--c2)',fs:12});
    for(let i=0;i<8;i++)b+=arrow(Pp[i][0],Pp[i][1],Pp[i+1][0],Pp[i+1][1],i%2===0?'var(--c1)':'var(--c2)');
    b+='<circle cx="'+Pp[0][0]+'" cy="'+Pp[0][1]+'" r="5" fill="var(--ink)"/><circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>'+T(x1+26,ym+24,'best within the log',{a:'end',fill:'var(--acc)',fs:12,w:700});
    el.innerHTML=svg(w,H,b,'Generalised policy iteration on a fixed log')}
  reg(draw)})();
})();
