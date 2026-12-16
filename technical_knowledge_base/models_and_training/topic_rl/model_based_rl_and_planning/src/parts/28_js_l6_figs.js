// ---- Lesson 6 (Reading tab): the figures on the slippery room, drawn by the course's world (RLW engine, RLWD drawings; ../../src/world)
// and computed live by this lesson's engine (L6E, 22_js_l6_engine.js); the 100-run curves come from L6D (21_js_l6_0data.js, written by src/lesson_numbers.mjs). ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD||!window.L6E)return;
const R=RLW,D=RLWD,E=L6E,$=id=>document.getElementById(id);
const g=R.stage2(),g1=R.stage1(),ix=n=>R.cidx(g,n),nm=s=>R.cname(g,s),ACTN=['up','down','left','right'];
const MAXC=96,W=el=>RD.width(el),f2=v=>D.fmt(v,2),f1=v=>D.fmt(v,1);
const h=R.valueIteration(g1,1).V;                                  // the guess: the dry room's values
const Vs=R.valueIteration(g,1).V;
window.L6X={h,Vs};                                                 // for src/check_lesson.mjs
// ---- drawing helpers ----
function geo(w){const Lo=D.layout(g,{width:w,maxCell:MAXC});return{c:Lo.c,ctr:n=>{const s=typeof n==='string'?ix(n):n;return[Lo.L+(s%g.w)*Lo.c+Lo.c/2,Lo.T+Math.floor(s/g.w)*Lo.c+Lo.c/2]}}}
const ins=(svg,extra)=>svg.replace(/<\/svg>$/,extra+'</svg>');
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'" font-weight="'+(o.w||600)+'" class="halo">'+esc(s)+'</text>'};
function arrow(x1,y1,x2,y2,col,sw,dash){const a=Math.atan2(y2-y1,x2-x1),hd=8;
  return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x2-Math.cos(a)*hd*.7).toFixed(1)+'" y2="'+(y2-Math.sin(a)*hd*.7).toFixed(1)+'" stroke="'+col+'" stroke-width="'+(sw||2.5)+'" stroke-linecap="round"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>'+
    '<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-hd*Math.cos(a-.45)).toFixed(1)+' '+(y2-hd*Math.sin(a-.45)).toFixed(1)+'L'+(x2-hd*Math.cos(a+.45)).toFixed(1)+' '+(y2-hd*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/>'}
// a move from cell `from` towards `to` with a label; a bump into the wall on side d (from === to) ends on the wall with a bar
function move(G,from,to,d,lab,col,dash){const[x,y]=G.ctr(from),c=G.c;col=col||'var(--c2)';const L=(lx,ly,a)=>lab?T(lx,ly,lab,{fill:col,fs:12,a:a||'middle'}):'';
  if(from===to){if(d==='U'||d==='D'){const s=d==='U'?-1:1,x0=x+c*.18,y0=y+s*c*.18,y1=y+s*(c*.5-3);
      return arrow(x0,y0,x0,y1,col,2.5,dash)+'<line x1="'+(x0-7).toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x0+7).toFixed(1)+'" y2="'+y1.toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+L(x0+8,(y0+y1)/2+4,'start')}
    const s=d==='L'?-1:1,yy=y-c*.26,x0=x+s*c*.08,x1=x+s*(c*.5-3);
    return arrow(x0,yy,x1,yy,col,2.5,dash)+'<line x1="'+x1.toFixed(1)+'" y1="'+(yy-7).toFixed(1)+'" x2="'+x1.toFixed(1)+'" y2="'+(yy+7).toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+L((x0+x1)/2,yy+15)}
  const[u,v]=G.ctr(to),hz=v===y,oy=hz?-c*.26:c*0,ox=hz?0:c*.2,sx=x+ox+(u-x)*.2,sy=y+oy+(v-y)*.22,ex=x+ox+(u-x)*.8,ey=y+oy+(v-y)*.78;
  return arrow(sx,sy,ex,ey,col,2.5,dash)+(hz?L((sx+ex)/2,sy+16):L(sx+8,(sy+ey)/2+4,'start'))}
const svg=(w,hh,body,label)=>'<svg class="rlwd" viewBox="0 0 '+w.toFixed(1)+' '+hh.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+hh.toFixed(1)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+body+'</svg>';
// a line chart: o {series:[{ys, col, lab, dash}], x0, x1, y0, y1, xt:[v], yt:[v], xlab, ylab, hl:{y,lab}, label}
function chart(el,o){const w=W(el),H=Math.min(260,Math.max(200,w*.5)),l=40,r=12,t=14,b=34;
  const X=v=>l+(w-l-r)*(v-o.x0)/(o.x1-o.x0),Y=v=>t+(H-t-b)*(o.y1-Math.max(o.y0,Math.min(o.y1,v)))/(o.y1-o.y0);let s='';
  o.yt.forEach(v=>{s+='<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(l-5,Y(v)+4,o.yfmt?o.yfmt(v):String(v),{a:'end',fs:11,w:400,fill:'var(--mute)'})});
  o.xt.forEach(v=>{s+=T(X(v),H-b+15,String(v),{fs:11,w:400,fill:'var(--mute)'})});
  s+=T((l+w-r)/2,H-4,o.xlab,{fs:11.5,w:400,fill:'var(--mute)'});
  if(o.hl)s+='<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(o.hl.y).toFixed(1)+'" y2="'+Y(o.hl.y).toFixed(1)+'" stroke="var(--ink)" stroke-dasharray="5 4" opacity=".7"/>'+T(l+(w-l-r)*.45,Y(o.hl.y)+14,o.hl.lab,{a:'start',fs:11,w:400});
  o.series.forEach(se=>{const pts=se.ys.map((y,i)=>X((se.x0||0)+i).toFixed(1)+','+Y(y).toFixed(1)).join(' ');
    s+='<polyline fill="none" stroke="'+se.col+'" stroke-width="2.2" stroke-linejoin="round"'+(se.dash?' stroke-dasharray="'+se.dash+'"':'')+' points="'+pts+'"/>'});
  if(o.ylab)s+=T(l+4,t+2,o.ylab,{a:'start',fs:11.5,w:400,fill:'var(--mute)'});
  el.innerHTML=svg(w,H,s,o.label)}
const legend=(el,series)=>{el.innerHTML=series.map(s=>'<span><i style="background:'+s.col+'"></i>'+s.lab+'</span>').join('')};

// ---- Fig 1: counting where "right from a1" lands (stepper) ----
(function(){const el=$('l6-f1');if(!el)return;const cap=$('l6-f1c');
  const mk=k=>E.modelFromWalks(g,k,R.rng(R.hs(6,3,0))).M,Ms={3:mk(3),10:mk(10),100:mk(100)};
  const lab=(M,cell)=>{const m=M[0][3];return(m.next[ix(cell)]||0)+'/'+m.n};
  // the three outcomes of "right from a1": labels in the landing cells, arrows from a1's centre to b1 and a2, a ring for staying
  function fig(w,l,lab){const G=geo(w),c=G.c,[x,y]=G.ctr('a1'),[u]=G.ctr('b1'),[,v]=G.ctr('a2'),col='var(--c2)';
    const ar=arrow(x+c*.12,y,u-c*.22,y,col,3)+arrow(x,y+c*.12,x,v-c*.22,col,3)+'<circle cx="'+(x-c*.18).toFixed(1)+'" cy="'+(y-c*.16).toFixed(1)+'" r="'+(c*.11).toFixed(1)+'" fill="none" stroke="'+col+'" stroke-width="2.5"/>';
    return ins(D.grid(g,{width:w,maxCell:MAXC,hl:{a1:'var(--acc)'},text:{b1:l[0],a1:'',a2:l[2]},label:lab}),ar+T(x-c*.18,y+c*.3,l[1],{fs:15,fill:col})+T(x-c*.18,y+c*.44,'stays',{fs:11,w:400,fill:col}))}
  const steps=[
    w=>fig(w,['0.8','0.1','0.1'],'Right from a1: 0.8 to b1, 0.1 stays (wall above), 0.1 to a2'),
    w=>fig(w,[lab(Ms[3],'b1'),lab(Ms[3],'a1'),lab(Ms[3],'a2')],'After 3 walks'),
    w=>fig(w,[lab(Ms[10],'b1'),lab(Ms[10],'a1'),lab(Ms[10],'a2')],'After 10 walks'),
    w=>fig(w,[lab(Ms[100],'b1'),lab(Ms[100],'a1'),lab(Ms[100],'a2')],'After 100 walks'),
    w=>{const M=Ms[3],text={},fill={};for(const s of g.live){let k=0;for(let a=0;a<4;a++)if(M[s][a].n)k++;text[nm(s)]=k+' of 4';if(k<4)fill[nm(s)]='var(--c4)'}
      return D.grid(g,{width:w,maxCell:MAXC,text,fill,label:'After 3 walks: how many of the four moves each cell has tried'})}];
  const caps=['The truth (hidden from the agent): where "right from a1" lands','Landings out of tries, after 3 walks (128 moves)','After 10 walks (372 moves)','After 100 walks (5,807 moves)','After 3 walks: moves tried at least once, per cell (tinted: some never tried)'];
  const an=RD.anim({card:'l6-f1k',ctl:'l6-f1n',n:steps.length,ms:5200,list:'sx-l6f1',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 2: one real move and five planning updates (stepper), and the 100-run chart ----
(function(){const el=$('l6-f2');if(!el)return;const cap=$('l6-f2c');
  const run=E.dyna(g,5,3,{rReal:R.rng(R.hs(6,1,0)),rPlan:R.rng(R.hs(6,2,0)),traceEp:2,keep:true}),tr=run.trace[0],V0=run.snaps[1];
  const V1=tr.Q.map(q=>Math.max(q[0],q[1],q[2],q[3]));window.L6X.dyna=run;
  const real=tr.real,plans=tr.plans,circ=['①','②','③','④','⑤'];
  const realArrow=w=>{const G=geo(w);return move(G,nm(real[0]),nm(real[2]),R.ACT[real[1]],'real','var(--c2)')};
  const planArrows=w=>{const G=geo(w);return plans.map((p,i)=>move(G,nm(p[0]),nm(p[2]),R.ACT[p[1]],circ[i],'var(--c4)','5 4')).join('')};
  const base=(w,V,hl,lab)=>D.grid(g,{width:w,maxCell:MAXC,V,vDigits:2,range:[-3,0],hl,label:lab});
  const steps=[
    w=>base(w,V0,null,'Dyna-Q, start of episode 3: max Q per cell'),
    w=>ins(base(w,V0,{a1:'var(--c2)'},'The real move: right from a1 to b1'),realArrow(w)),
    w=>ins(base(w,V0,{a1:'var(--c2)',b1:'var(--c2)'},'The model counts the move'),realArrow(w)),
    w=>ins(base(w,V1,Object.fromEntries(plans.map(p=>[nm(p[0]),'var(--c4)'])),'Five planning updates'),realArrow(w)+planArrows(w))];
  const caps=['Numbers: max over moves of Q, the agent’s current value guesses (2 decimals)','Orange: the real move; Q(a1, right) goes from '+f2(real[6])+' to '+f2(real[7]),'The tally for "right from a1" gains one landing in b1','Purple dashed: the five replayed moves ①–⑤; numbers after all six updates'];
  const an=RD.anim({card:'l6-f2k',ctl:'l6-f2n',n:steps.length,ms:5600,list:'sx-l6f2',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw());
  const ch=$('l6-f2b');if(!ch||!window.L6D)return;
  const S=[{ys:L6D.dyna[0],col:'var(--c1)',lab:'n = 0 (Q-learning)'},{ys:L6D.dyna[5],col:'var(--c3)',lab:'n = 5'},{ys:L6D.dyna[50],col:'var(--c2)',lab:'n = 50'}].map(s=>Object.assign(s,{x0:1}));
  const drawC=()=>chart(ch,{series:S,x0:1,x1:30,y0:0,y1:60,xt:[1,10,20,30],yt:[0,20,40,60],xlab:'episode',ylab:'moves per episode',hl:{y:7.40,lab:'best policy: 7.40'},label:'Moves per episode for n = 0, 5 and 50 planning updates'});
  legend($('l6-f2l'),S);RD.onRender(drawC);RD.onResize(drawC);drawC()})();

// ---- Fig 3: forward search from c1 (stepper): the guess, the tree, the backup, deeper ----
(function(){const el=$('l6-f3');if(!el)return;const cap=$('l6-f3c');
  const c1=ix('c1'),one=E.search(g,c1,1,h),deep=[1,2,3,4,5,6].map(d=>({d,x:E.search(g,c1,d,h),leaves:E.leaves(g,c1,d)}));
  window.L6X.search=deep;
  function tree(w,stage){const H=250,yR=26,yA=104,yL=184,best=one.Q.indexOf(Math.max(...one.Q));let s='';
    const ax=i=>w*(i+.5)/4,lx=(i,j)=>w*(i*3+j+.5)/12;
    for(let a=0;a<4;a++){const os=R.outcomes(g,c1,a);
      s+='<line x1="'+(w/2).toFixed(1)+'" y1="'+(yR+14)+'" x2="'+ax(a).toFixed(1)+'" y2="'+(yA-15)+'" stroke="'+(stage>=3&&a===best?'var(--acc)':'var(--line)')+'" stroke-width="'+(stage>=3&&a===best?3:1.6)+'"/>';
      os.forEach((o,j)=>{const x=lx(a,j);s+='<line x1="'+ax(a).toFixed(1)+'" y1="'+(yA+15)+'" x2="'+x.toFixed(1)+'" y2="'+(yL-16)+'" stroke="var(--line)" stroke-width="1.4"/>';
        s+=T(x,yL-2,nm(o[1]),{fs:12})+T(x,yL+14,o[0]===0.8?'0.8':'0.1',{fs:11,w:400,fill:'var(--mute)'});
        if(stage>=2)s+=T(x,yL+31,f1(o[2]+h[o[1]]),{fs:12,fill:'var(--c2)'})});
      const on=stage>=3&&a===best;
      s+='<rect x="'+(ax(a)-Math.min(44,w/9)).toFixed(1)+'" y="'+(yA-15)+'" width="'+(2*Math.min(44,w/9)).toFixed(1)+'" height="30" rx="7" fill="var(--card)" stroke="'+(on?'var(--acc)':'var(--line)')+'" stroke-width="'+(on?2.5:1.2)+'"/>';
      s+=T(ax(a),yA+(stage>=3?-1:5),ACTN[a],{fs:12})+(stage>=3?T(ax(a),yA+12,f1(one.Q[a]),{fs:11.5,fill:on?'var(--acc)':'var(--ink)'}):'')}
    s+='<circle cx="'+(w/2).toFixed(1)+'" cy="'+yR+'" r="15" fill="var(--card)" stroke="var(--acc)" stroke-width="2.5"/>'+T(w/2,yR+4,'c1',{fs:12.5});
    s+=T(8,yA+4,'moves',{a:'start',fs:11,w:400,fill:'var(--mute)'});
    s+=T(8,H-6,stage>=2?'leaves: cell, probability, −1 + guess':'leaves: cell, probability',{a:'start',fs:11,w:400,fill:'var(--mute)'});
    return svg(w,H,s,'The search tree one move deep from c1')}
  function bars(w){const H=250,l=46,r=10,t=26,b=34,n=deep.length,bw=(w-l-r)/n,Y=v=>t+(H-t-b)*(1-Math.log10(v)/7);let s='';
    [1,100,1e4,1e6].forEach(v=>{s+='<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(l-5,Y(v)+4,v>=1e6?(v/1e6)+'M':v>=1e4?(v/1e3)+'k':String(v),{a:'end',fs:11,w:400,fill:'var(--mute)'})});
    deep.forEach((d,i)=>{const x=l+i*bw+bw*.18,q=d.x.Q,pick=q.indexOf(Math.max(...q)),ok=pick===1;
      s+='<rect x="'+x.toFixed(1)+'" y="'+Y(d.leaves).toFixed(1)+'" width="'+(bw*.64).toFixed(1)+'" height="'+(Y(1)-Y(d.leaves)).toFixed(1)+'" fill="'+(ok?'var(--c2)':'var(--c1)')+'" opacity=".75"/>';
      s+=T(x+bw*.32,Y(d.leaves)-6,ACTN[pick],{fs:11.5,fill:ok?'var(--c2)':'var(--c1)'})+T(x+bw*.32,H-b+15,String(d.d),{fs:11,w:400,fill:'var(--mute)'})});
    s+=T((l+w-r)/2,H-4,'depth of the search',{fs:11.5,w:400,fill:'var(--mute)'})+T(l+4,12,'leaves (log scale); above each bar, the move picked',{a:'start',fs:11.5,w:400,fill:'var(--mute)'});
    return svg(w,H,s,'Leaves of the search tree by depth, and the move picked')}
  const steps=[w=>D.grid(g,{width:w,maxCell:MAXC,text:Object.fromEntries(g.live.map(s=>[nm(s),f1(h[s])])),hl:{c1:'var(--acc)'},label:'The guess h: the dry room values'}),
    w=>tree(w,1),w=>tree(w,2),w=>tree(w,3),w=>bars(w)];
  const caps=['Numbers: the guess h(s), minus the moves to d4 on a dry floor','12 leaves: each move’s intended outcome (0.8) and two slips (0.1 each)','Each leaf: −1 for the move plus the guess of where it lands','Each move: the leaves averaged by probability; right is best, −4.1','Leaves grow 12 times per level; the pick is down from depth 3'];
  const an=RD.anim({card:'l6-f3k',ctl:'l6-f3n',n:steps.length,ms:5600,list:'sx-l6f3',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 4: Monte Carlo tree search from c1 (stepper over simulations) ----
(function(){const el=$('l6-f4');if(!el)return;const cap=$('l6-f4c');
  const c1=ix('c1'),run=k=>E.mcts(g,c1,k,h,{c:2,r:R.rng(R.hs(6,4,0)),keep:true});
  const ks=[0,4,5,6,10,50,200],snaps=ks.map(k=>{const m=run(k);return{k,t:E.treeData(m.root,1),last:k?m.trace[k-1]:null,nodes:m.nodes}});
  window.L6X.mcts=snaps;
  function draw(w,sn){const H=270,yR=26,yA=100,yC=184,yD=240;let s='';const t=sn.t,last=sn.last,path=last&&(sn.k===5||sn.k===6)?last.steps:[];
    const ax=i=>w*(i+.5)/4,maxN=Math.max(1,...t.A.map(e=>e.N));
    for(let a=0;a<4;a++){const e=t.A[a],onP=path.length&&path[0].a===a,col=onP?'var(--c2)':'var(--line)';
      if(e.N)s+='<line x1="'+(w/2).toFixed(1)+'" y1="'+(yR+14)+'" x2="'+ax(a).toFixed(1)+'" y2="'+(yA-16)+'" stroke="'+(onP?'var(--c2)':'var(--c1)')+'" stroke-opacity="'+(onP?1:.55)+'" stroke-width="'+(1.5+5*e.N/maxN).toFixed(1)+'"/>';
      else s+='<line x1="'+(w/2).toFixed(1)+'" y1="'+(yR+14)+'" x2="'+ax(a).toFixed(1)+'" y2="'+(yA-16)+'" stroke="var(--line)" stroke-dasharray="4 4"/>';
      const kids=e.kids,n=kids.length,span=w/4*.86;
      kids.forEach((k,j)=>{const x=ax(a)-span/2+span*(j+.5)/Math.max(n,1),onK=onP&&path[0].to===k.s;
        s+='<line x1="'+ax(a).toFixed(1)+'" y1="'+(yA+16)+'" x2="'+x.toFixed(1)+'" y2="'+(yC-15)+'" stroke="'+(onK?'var(--c2)':'var(--line)')+'" stroke-width="'+(onK?2.5:1.3)+'"/>';
        s+='<circle cx="'+x.toFixed(1)+'" cy="'+yC+'" r="14" fill="var(--card)" stroke="'+(onK?'var(--c2)':'var(--line)')+'" stroke-width="'+(onK?2.5:1.3)+'"/>'+T(x,yC+4,nm(k.s),{fs:11.5});
        s+=onK&&path.length>1?T(x+8,yC+30,'×'+k.landed,{a:'start',fs:11,w:400,fill:'var(--mute)'}):T(x,yC+30,'×'+k.landed,{fs:11,w:400,fill:'var(--mute)'});
        if(onK&&path.length>1){const p2=path[1],sub=k.A[p2.a];s+='<line x1="'+x.toFixed(1)+'" y1="'+(yC+14)+'" x2="'+x.toFixed(1)+'" y2="'+(yD-12)+'" stroke="var(--c2)" stroke-width="2.5"/>'+
          '<rect x="'+(x-38).toFixed(1)+'" y="'+(yD-12)+'" width="76" height="24" rx="6" fill="var(--card)" stroke="var(--c2)" stroke-width="2"/>'+T(x,yD+4,ACTN[p2.a]+' → '+nm(p2.to),{fs:11})}});
      const on=sn.k>=200&&a===1,bw=Math.min(46,w/8.6);
      s+='<rect x="'+(ax(a)-bw).toFixed(1)+'" y="'+(yA-16)+'" width="'+(2*bw).toFixed(1)+'" height="32" rx="7" fill="var(--card)" stroke="'+(on?'var(--acc)':onP?'var(--c2)':'var(--line)')+'" stroke-width="'+(on||onP?2.5:1.2)+'"/>';
      s+=T(ax(a),yA-2,ACTN[a]+(e.N?' N '+e.N:''),{fs:11.5})+(e.N?T(ax(a),yA+12,'Q '+f2(e.Q),{fs:11,w:400}):'')}
    s+='<circle cx="'+(w/2).toFixed(1)+'" cy="'+yR+'" r="15" fill="var(--card)" stroke="var(--acc)" stroke-width="2.5"/>'+T(w/2,yR+4,'c1',{fs:12.5})+T(w/2+22,yR+4,'N '+t.N,{a:'start',fs:11,w:400,fill:'var(--mute)'});
    s+=T(8,H-6,sn.k?'after '+sn.k+' simulation'+(sn.k>1?'s':'')+' · '+sn.nodes+' nodes':'the tree before any simulation',{a:'start',fs:11.5,w:400,fill:'var(--mute)'});
    return svg(w,H,s,'The MCTS tree from c1')}
  const caps=['Moves from the root: N tries and Q average return; under each, landing cells × times','Each move tried once; returns −5, −4, −6, −4','Simulation 5: UCB picks down; lands in c2 (new node)','Simulation 6: right → d1, then up at d1 (new node); return −5 backed up','After 10 simulations','After 50 simulations','After 200: down most visited (89 of 200)'];
  const an=RD.anim({card:'l6-f4k',ctl:'l6-f4n',n:snaps.length,ms:5600,list:'sx-l6f4',label:'Step',draw:i=>{el.innerHTML=draw(W(el),snaps[i]);cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 5: AlphaZero's loop (static) ----
(function(){const el=$('l6-f5');if(!el)return;
  function draw(){const w=Math.min(W(el),560),H=330,bx=Math.min(210,w*.46),bh=60;let s='';
    const box=(x,y,t1,t2,col)=>'<rect x="'+(x-bx/2).toFixed(1)+'" y="'+(y-bh/2)+'" width="'+bx.toFixed(1)+'" height="'+bh+'" rx="10" fill="var(--card)" stroke="'+col+'" stroke-width="2"/>'+T(x,y-6,t1,{fs:12.5,fill:col})+T(x,y+12,t2,{fs:11.5,w:400});
    const L=w*.27,Rr=w*.73,y1=55,y2=H-60;
    s+=box(L,y1,'network','outputs p and v','var(--c4)')+box(Rr,y1,'search (MCTS)','PUCT with p; v at new nodes','var(--c2)');
    s+=box(Rr,y2,'self-play game','every move searched','var(--c1)')+box(L,y2,'training','p → π, v → z','var(--c3)');
    s+=arrow(L+bx/2+2,y1,Rr-bx/2-4,y1,'var(--ink)',2)+arrow(Rr,y1+bh/2+2,Rr,y2-bh/2-4,'var(--ink)',2)+arrow(Rr-bx/2-2,y2,L+bx/2+4,y2,'var(--ink)',2)+arrow(L,y2-bh/2-2,L,y1+bh/2+4,'var(--ink)',2);
    s+=T(w/2,y1-14,'guides',{fs:11,w:400,fill:'var(--mute)'});
    s+=T(Math.min(w-4,Rr+bx/2),(y1+y2)/2-6,'visit shares π',{a:'end',fs:11.5});
    s+=T(Math.min(w-4,Rr+bx/2),(y1+y2)/2+10,'c1: .16 .445 .07 .325',{a:'end',fs:11,w:400,fill:'var(--mute)'});
    s+=T(w/2,y2+bh/2+18,'positions, π and the result z',{fs:11,w:400,fill:'var(--mute)'});
    s+=T(Math.max(4,L-bx/2),(y1+y2)/2+4,'a better network',{a:'start',fs:11.5});
    el.innerHTML=svg(w,H,s,'AlphaZero loop: network guides search, search plays games, games train network')}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 6: planning in a model learned from 3 walks (stepper), and the compounding chart ----
(function(){const el=$('l6-f6');if(!el)return;const cap=$('l6-f6c');
  const M=E.modelFromWalks(g,3,R.rng(R.hs(6,3,0))).M,hg=E.learnedGrid(g,M),P=E.planInModel(hg,1),Vr=R.evalExact(g,P.piT,1);
  window.L6X.err={P,Vr};
  const cnt=(cell,a)=>{const m=M[ix(cell)][a];return m.n?Object.keys(m.next).map(k=>nm(+k)+' '+m.next[k]).join(', '):'never tried'};
  const steps=[
    w=>D.grid(g,{width:w,maxCell:MAXC,V:P.V,vDigits:2,range:[-13,0],pi:P.piT,label:'The plan in the learned model and the values it promises'}),
    w=>D.grid(g,{width:w,maxCell:MAXC,V:P.V,vDigits:2,range:[-13,0],pi:P.piT,hl:{a1:'var(--acc)',a2:'var(--acc)',a3:'var(--acc)',b3:'var(--acc)',b4:'var(--acc)',c4:'var(--acc)'},label:'The plan\'s route from a1, in the model'}),
    w=>D.grid(g,{width:w,maxCell:MAXC,V:Vr,vDigits:2,range:[-13,0],pi:P.piT,label:'The same plan walked in the real room'}),
    w=>{const G=geo(w);return ins(D.grid(g,{width:w,maxCell:MAXC,V:Vr,vDigits:2,range:[-13,0],pi:P.piT,hl:{a4:'var(--bad)'},label:'At a4 the plan moves down into the wall'}),'')},
    w=>D.grid(g,{width:w,maxCell:MAXC,V:P.V,vDigits:2,range:[-13,0],pi:P.piT,hl:{a3:'var(--c4)',b3:'var(--c4)',a4:'var(--bad)'},label:'Lucky counts on the route'})];
  const caps=['Arrows: the plan; numbers: values the learned model promises, V̂ (a1 '+f2(P.V[0])+')','Route a1, a2, a3, b3, b4, c4, d4; promised a2 '+f2(P.V[ix('a2')])+', a3 '+f2(P.V[ix('a3')])+', b4 '+f2(P.V[ix('b4')])+'; off the route a4 '+f2(P.V[ix('a4')]),'Numbers: what the same plan really earns (a1 '+f2(Vr[0])+'; best possible −7.40)','a4, down: '+cnt('a4',1)+'; right: '+cnt('a4',3),'Right from a3: '+cnt('a3',3)+'; down from b3: '+cnt('b3',1)];
  const an=RD.anim({card:'l6-f6k',ctl:'l6-f6n',n:steps.length,ms:5600,list:'sx-l6f6',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw());
  const ch=$('l6-f6b');if(!ch||!window.L6D)return;
  const S=[{ys:L6D.tv[3],col:'var(--c1)',lab:'3 walks'},{ys:L6D.tv[10],col:'var(--c3)',lab:'10 walks'},{ys:L6D.tv[100],col:'var(--c2)',lab:'100 walks'}];
  const drawC=()=>chart(ch,{series:S,x0:0,x1:12,y0:0,y1:0.6,xt:[0,3,6,9,12],yt:[0,0.2,0.4,0.6],yfmt:v=>v.toFixed(1),xlab:'moves predicted ahead',ylab:'error (total variation)',label:'Prediction error by moves ahead, for models from 3, 10 and 100 walks'});
  legend($('l6-f6l'),S);RD.onRender(drawC);RD.onResize(drawC);drawC()})();

// ---- generalised policy iteration, this lesson's version ----
(function(){const el=$('l6-gpi');if(!el)return;
  function draw(){const w=Math.min(420,W(el)),H=210,x0=14,x1=w-40,ym=H*.5,yt=H*.14,yb=H*.86;let b='';
    const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
    const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0)),Pp=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)Pp.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);
    b+='<line x1="'+x0+'" y1="'+yt+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c1)" stroke-width="2.5"/><line x1="'+x0+'" y1="'+yb+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c2)" stroke-width="2.5"/>';
    b+=T(x0,yt-6,'evaluation: + planning updates',{a:'start',fill:'var(--c1)',fs:12});
    b+=T(x0,yb+17,'improvement: by search (AlphaZero)',{a:'start',fill:'var(--c2)',fs:12});
    for(let i=0;i<8;i++)b+=arrow(Pp[i][0],Pp[i][1],Pp[i+1][0],Pp[i+1][1],i%2===0?'var(--c1)':'var(--c2)',2);
    b+='<circle cx="'+Pp[0][0]+'" cy="'+Pp[0][1]+'" r="5" fill="var(--ink)"/><circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>'+T(x1+26,ym+24,'V*, π*',{a:'end',fill:'var(--acc)',fs:13,w:700});
    el.innerHTML=svg(w,H,b,'Generalised policy iteration: evaluation helped by planning, improvement by search')}
  RD.onRender(draw);RD.onResize(draw);draw()})();
})();
