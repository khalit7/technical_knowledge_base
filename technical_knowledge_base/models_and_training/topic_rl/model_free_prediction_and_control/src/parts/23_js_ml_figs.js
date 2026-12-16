// ---- Lesson 3 (Reading tab): the figures on the hidden-model floor (stage 3) and the cliff (stage 4), drawn by the course's world
// (RLW engine, RLWD drawings; ../../src/world). Every number is computed here by the engine; src/check_lesson.mjs checks the prose against it. ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD)return;
const R=RLW,D=RLWD,$=id=>document.getElementById(id),W=el=>RD.width(el),f2=v=>D.fmt(v,2);
const MAXC=96;
// ---- shared results ----
// Part 1: the route policy (right until column d, then down) on the slippery floor with the model hidden; five walks, seed 2026
const g3=R.stage3(),i3=n=>R.cidx(g3,n),rt={};for(const s of g3.live)rt[s]=s%4<3?3:1;
const pol=R.detPolicy(g3,rt),Vt=R.evalExact(g3,pol,1);
const rng=R.rng(2026),walks=[];for(let k=0;k<5;k++)walks.push(R.episode(g3,pol,rng));
const mc=R.mcPredict(g3,walks,1,0.1),td=R.td0(g3,walks,1,0.1),ns2=R.nstepTD(g3,walks,2,1,0.1);
const rng2=R.rng(2027),walks100=[];for(let k=0;k<100;k++)walks100.push(R.episode(g3,pol,rng2));
const mc100=R.mcPredict(g3,walks100,1,0.1,false,mc.V),td100=R.td0(g3,walks100,1,0.1,td.V);
// Part 2: the cliff; optimal values by value iteration (with the model, for the worked moves); epsilon 0.1, alpha 0.5
const g4=R.stage4(),i4=n=>R.cidx(g4,n),V4=R.valueIteration(g4,1,1e-9).V,gr4=R.greedy(g4,V4,1),Qs=gr4.Q;
const qS=Qs[i4('b3')][3],qDown=Qs[i4('c3')][1],sarsaT=-1+qDown,sarsaNew=qS+0.5*(sarsaT-qS),qMax=Math.max(...Qs[i4('c3')]),qT=-1+qMax;
// the spread of the two targets for V(a1) (Fig 4): the return's standard deviation from E[G^2] (sweeps; the chain is absorbing), and the one-move TD target's
function returnSD(g,pi,V,s){const M=R.zeros(g);for(let k=0;k<20000;k++){let d=0;for(const x of g.live){let m=0;for(let a=0;a<4;a++)if(pi[x][a]>0)for(const o of R.outcomes(g,x,a)){const vn=o[3]?0:V[o[1]],mn=o[3]?0:M[o[1]];m=m+pi[x][a]*o[0]*(o[2]*o[2]+2*o[2]*vn+mn)}
  d=Math.max(d,Math.abs(m-M[x]));M[x]=m}if(d<1e-12)break}return Math.sqrt(M[s]-V[s]*V[s])}
const tdOuts=R.outcomes(g3,i3('a1'),3).map(o=>({p:o[0],v:o[2]+Vt[o[1]]})),tdMean=tdOuts.reduce((x,o)=>x+o.p*o.v,0);
const sdMC=returnSD(g3,pol,Vt,i3('a1')),sdTD=Math.sqrt(tdOuts.reduce((x,o)=>x+o.p*(o.v-tdMean)*(o.v-tdMean),0));
window.MLX={g3,Vt,walks,mc,td,ns2,mc100,td100,g4,Qs,sarsaT,sarsaNew,qT,sdMC,sdTD};   // for src/check_lesson.mjs
let ctl=null;   // the 100 runs of 500 walks, computed when first needed (about 0.1 s)
function control(){if(ctl)return ctl;ctl={};
  for(const m of ['sarsa','q']){const curve=new Array(500).fill(0),rows={},paths={};let last=0,falls=0;
    for(let run=0;run<100;run++){const o=R.tdControl(g4,m,500,0.5,0.1,1,R.hs(4,1,run));
      for(let e=0;e<500;e++)curve[e]=curve[e]+o.sums[e];for(let e=400;e<500;e++){last=last+o.sums[e];falls=falls+o.falls[e]}
      const p=R.greedyPath(g4,o.Q),key=p.join(' '),row=p[p.length-1]!=='f4'?'loops':'row '+p.find(c=>c[0]==='d')[1];
      rows[row]=(rows[row]||0)+1;paths[key]=(paths[key]||0)+1}
    const blocks=[];for(let b=0;b<500;b+=10){let x=0;for(let e=b;e<b+10;e++)x=x+curve[e];blocks.push(x/1000)}
    const top=Object.entries(paths).sort((a,b)=>b[1]-a[1])[0];
    ctl[m]={blocks,rows,top:top[0].split(' '),topN:top[1],last:last/10000,falls:falls/10000}}
  window.MLX.ctl=ctl;return ctl}
window.MLX.control=control;

// ---- drawing helpers: geometry of an RLWD grid, extra marks inserted before </svg> ----
function geo(g,w){const Lo=D.layout(g,{width:w,maxCell:MAXC});return{c:Lo.c,L:Lo.L,T:Lo.T,ctr:n=>{const s=typeof n==='string'?R.cidx(g,n):n;return[Lo.L+(s%g.w)*Lo.c+Lo.c/2,Lo.T+Math.floor(s/g.w)*Lo.c+Lo.c/2]}}}
const ins=(svg,extra)=>svg.replace(/<\/svg>$/,extra+'</svg>');
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'" font-weight="'+(o.w||600)+'" class="halo">'+s+'</text>'};
function arrow(x1,y1,x2,y2,col,sw){const a=Math.atan2(y2-y1,x2-x1),h=8;
  return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x2-Math.cos(a)*h*.7).toFixed(1)+'" y2="'+(y2-Math.sin(a)*h*.7).toFixed(1)+'" stroke="'+col+'" stroke-width="'+(sw||2.5)+'" stroke-linecap="round"/>'+
    '<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-h*Math.cos(a-.45)).toFixed(1)+' '+(y2-h*Math.sin(a-.45)).toFixed(1)+'L'+(x2-h*Math.cos(a+.45)).toFixed(1)+' '+(y2-h*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/>'}
// a move from one cell to another with a label; a bump into the wall on side d is a short arrow ending on the wall with a bar
function move(G,from,to,d,lab,col){const[x,y]=G.ctr(from),c=G.c;col=col||'var(--c2)';const L=(lx,ly,a)=>lab?T(lx,ly,lab,{fill:col,fs:12,a:a||'middle'}):'';
  if(from===to){if(d==='U'||d==='D'){const s=d==='U'?-1:1,x0=x+c*.12,y0=y+s*c*.18,y1=y+s*(c*.5-3);
      return arrow(x0,y0,x0,y1,col)+'<line x1="'+(x0-7).toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x0+7).toFixed(1)+'" y2="'+y1.toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+L(x0+6,(y0+y1)/2+4,'start')}
    const s=d==='L'?-1:1,yy=y-c*.26,x0=x+s*c*.08,x1=x+s*(c*.5-3);
    return arrow(x0,yy,x1,yy,col)+'<line x1="'+x1.toFixed(1)+'" y1="'+(yy-7).toFixed(1)+'" x2="'+x1.toFixed(1)+'" y2="'+(yy+7).toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+L((x0+x1)/2,yy+15)}
  const[u,v]=G.ctr(to),hz=v===y,oy=hz?-c*.26:0,ox=hz?0:c*.18,sx=x+ox+(u-x)*.2,sy=y+oy+(v-y)*.22,ex=x+ox+(u-x)*.8,ey=y+oy+(v-y)*.78;
  return arrow(sx,sy,ex,ey,col)+(hz?L((sx+ex)/2,sy-6):L(sx+8,(sy+ey)/2+4,'start'))}
// a path as a polyline through cell centres, offset by (dx, dy)
function path(G,cells,col,dx,dy,sw){const p=cells.map(n=>{const[x,y]=G.ctr(n);return(x+dx).toFixed(1)+','+(y+dy).toFixed(1)});
  return '<polyline points="'+p.join(' ')+'" fill="none" stroke="'+col+'" stroke-width="'+(sw||3)+'" stroke-linejoin="round" stroke-linecap="round" opacity=".9"/>'}
// one cell's four action values, drawn as RLWD draws Q, with a chosen number of decimals (used where a value is not a whole number)
function qcell(G,cell,q,col){const[cx,cy]=G.ctr(cell),c=G.c,x=cx-c/2,y=cy-c/2,nar=c<70;let bm=Math.max(...q),b='';
  const pos=[[x+c/2,y+c*0.2+4,'middle'],[x+c/2,y+c*0.8+4,'middle'],nar?[x+3,y+c/2+4,'start']:[x+c*0.22,y+c/2+4,'middle'],nar?[x+c-3,y+c/2+4,'end']:[x+c*0.78,y+c/2+4,'middle']];
  b+='<rect x="'+(x+1)+'" y="'+(y+1)+'" width="'+(c-2)+'" height="'+(c-2)+'" fill="var(--card)"/>';
  b+='<path d="M'+x+' '+y+'L'+(x+c)+' '+(y+c)+'M'+(x+c)+' '+y+'L'+x+' '+(y+c)+'" stroke="var(--line)" stroke-width="1"/>';
  for(let a=0;a<4;a++){const v=q[a],s=Number.isInteger(v)?D.fmt(v,0):D.fmt(v,1);
    b+=T(pos[a][0],pos[a][1],s,{a:pos[a][2],fs:11,w:v>=bm-1e-9?700:400,fill:col&&col[a]?col[a]:(v>=bm-1e-9?'var(--ink)':'var(--mute)')})}
  return b}

// ---- Fig 0: what DP read from the rulebook is now unknown (static) ----
(function(){const el=$('ml-f0');if(!el)return;
  const pi=pol.slice();pi[i3('a1')]=null;
  function draw(){const w=W(el),G=geo(g3,w),c=G.c,[x,y]=G.ctr('a1'),[u]=G.ctr('b1'),[,v]=G.ctr('a2'),col='var(--c2)',fs=c>=70?13:11.5;
    let s=D.grid(g3,{width:w,maxCell:MAXC,pi,hl:{a1:'var(--acc)'},label:'The slippery floor with its model hidden: the route policy, and the three places a move right from a1 can end, with unknown probabilities'});
    let e=arrow(x+c*.05,y,u-c*.2,y,col)+T(x+c*.3,y-8,'0.8 ?',{fill:col,fs});
    const yt=y-c/2+3;e+=arrow(x-c*.22,y-c*.05,x-c*.22,yt,col)+'<line x1="'+(x-c*.22-7).toFixed(1)+'" y1="'+yt.toFixed(1)+'" x2="'+(x-c*.22+7).toFixed(1)+'" y2="'+yt.toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+T(x-c*.22+6,y-c*.22,'0.1 ?',{a:'start',fill:col,fs});
    e+=arrow(x-c*.22,y+c*.12,x-c*.22,v-c*.15,col)+T(x-c*.22+6,y+c*.42,'0.1 ?',{a:'start',fill:col,fs});
    el.innerHTML=ins(s,e)}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 1: Monte Carlo on the five walks (stepper) ----
(function(){const el=$('ml-f1');if(!el)return;const cap=$('ml-f1c');
  const Z=R.zeros(g3),cells=k=>walks[k].s.map(s=>R.cname(g3,s));
  const retText=k=>{const G=R.returns(walks[k],1),t={};walks[k].s.slice(0,-1).forEach((s,j)=>{const n=R.cname(g3,s);t[n]=t[n]===undefined?D.fmt(G[j],0):t[n]+', '+D.fmt(G[j],0)});return t};
  // a walk with the return after each visit printed below the line
  const walkRet=(w,k,label)=>{const G=geo(g3,w),t=retText(k);let x='';for(const n in t){const[a,b]=G.ctr(n);x+=T(a,b+G.c*0.3,t[n],{fs:G.c>=70?14:12,w:700})}
    return ins(D.grid(g3,{width:w,maxCell:MAXC,walk:cells(k),agent:null,label}),x)};
  const hlw=k=>{const h={};walks[k].s.slice(0,-1).forEach(s=>h[R.cname(g3,s)]='var(--acc)');return h};
  const steps=[
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:Z,shade:false,pi:pol,label:'Estimates all 0, the route policy'}),
    w=>walkRet(w,0,'Walk 1 and the return from each cell'),
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:mc.history[0].V,vDigits:2,shade:false,hl:hlw(0),label:'Estimates after walk 1'}),
    w=>walkRet(w,1,'Walk 2, with a slip in b1, and the returns'),
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:mc.history[1].V,vDigits:2,shade:false,hl:hlw(1),label:'Estimates after walk 2'}),
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:mc.history[4].V,vDigits:2,shade:false,label:'Estimates after five walks'}),
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:Vt,vDigits:2,shade:false,hl:{a1:'var(--good)',d1:'var(--good)'},label:'The true values, from the model'})];
  const caps=['Numbers: the estimates V(s), all 0','Line: walk 1; numbers: the return that followed each visit','Numbers: the estimates after walk 1 (outlined: updated)','Line: walk 2 (ring: stayed in b1); numbers: returns','Numbers: the estimates after walk 2','Numbers: the estimates after five walks','Numbers: the true values Vπ(s), from DP with the model'];
  const an=RD.anim({card:'ml-f1k',ctl:'ml-f1n',n:steps.length,ms:5200,list:'sx-f1',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 3: TD(0) on the same walks (stepper), and the timeline of which cells change ----
(function(){const el=$('ml-f3');if(!el)return;const cap=$('ml-f3c');
  const Z=R.zeros(g3);
  // V after the first k updates of walk e (e counted from 0)
  const Vpart=(e,k)=>{const V=(e===0?Z:td.history[e-1].V).slice();td.history[e].updates.slice(0,k).forEach(u=>{V[u.s]=u.new});return V};
  const mv=(G,k,from,to)=>{let x='';for(let t=from;t<to;t++)x+=move(G,R.cname(g3,walks[k].s[t]),R.cname(g3,walks[k].s[t+1]),R.ACT[walks[k].d[t]],'');return x};
  const hl6=k=>{const h={};walks[k].s.slice(0,-1).forEach(s=>h[R.cname(g3,s)]='var(--acc)');return h};
  const steps=[
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:Z,shade:false,pi:pol,label:'Estimates all 0, the route policy'}),
    w=>{const G=geo(g3,w);return ins(D.grid(g3,{width:w,maxCell:MAXC,V:Vpart(0,1),vDigits:2,shade:false,hl:{a1:'var(--acc)',b1:'var(--good)'},label:'Walk 1, move 1: a1 updated'}),move(G,'a1','b1','R','−1'))},
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:td.history[0].V,vDigits:2,shade:false,hl:hl6(0),label:'After walk 1: six cells at -0.1'}),
    w=>{const G=geo(g3,w);return ins(D.grid(g3,{width:w,maxCell:MAXC,V:Vpart(1,1),vDigits:2,shade:false,hl:{a1:'var(--acc)',b1:'var(--good)'},label:'Walk 2, move 1'}),move(G,'a1','b1','R','−1'))},
    w=>{const G=geo(g3,w);return ins(D.grid(g3,{width:w,maxCell:MAXC,V:Vpart(1,3),vDigits:2,shade:false,hl:{b1:'var(--acc)'},label:'Walk 2: the slip in b1, then on to c1'}),mv(G,1,1,3))},
    w=>D.grid(g3,{width:w,maxCell:MAXC,V:td.history[4].V,vDigits:2,shade:false,label:'TD estimates after five walks'})];
  const caps=['Numbers: the estimates V(s), all 0','Target for a1: −1 + V(b1) = −1; a1 becomes −0.1','After walk 1: each move updated the cell it left (outlined)','Target for a1: −1 + V(b1) = −1.1; a1 becomes −0.2','Arrows: the slip in b1, then on to c1; b1 updated twice, to \u22120.2 then \u22120.29','Numbers: the TD(0) estimates after five walks'];
  const an=RD.anim({card:'ml-f3k',ctl:'ml-f3n',n:steps.length,ms:5200,list:'sx-f3',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();
(function(){const el=$('ml-f3t');if(!el)return;
  const names=walks[0].s.slice(0,-1).map(s=>R.cname(g3,s)),n=names.length;
  function draw(){const w=Math.min(W(el),560),lab=w<420?62:96,cw=(w-lab-4)/n,rh=34,top=22,h=top+rh+10+rh*1.0+n*0+8+rh;let b='';
    for(let k=0;k<n;k++)b+=T(lab+cw*k+cw/2,14,(w<420?'':'move ')+(k+1),{fs:11,fill:'var(--mute)',w:400});
    const y1=top,y2=top+rh+10;
    b+=T(lab-6,y1+rh/2+4,'TD(0)',{a:'end',fs:12.5});b+=T(lab-6,y2+rh/2+4,'Monte',{a:'end',fs:12.5})+T(lab-6,y2+rh/2+18,'Carlo',{a:'end',fs:12.5});
    for(let k=0;k<n;k++){const x=lab+cw*k+2;
      b+='<rect x="'+x.toFixed(1)+'" y="'+y1+'" width="'+(cw-4).toFixed(1)+'" height="'+rh+'" rx="5" fill="var(--c1)" fill-opacity=".28" stroke="var(--c1)"/>'+T(x+(cw-4)/2,y1+rh/2+4,names[k],{fs:12})}
    for(let k=0;k<n-1;k++){const x=lab+cw*k+2;b+='<rect x="'+x.toFixed(1)+'" y="'+y2+'" width="'+(cw-4).toFixed(1)+'" height="'+rh+'" rx="5" fill="none" stroke="var(--line)" stroke-dasharray="4 4"/>'}
    const xl=lab+cw*(n-1)+2,hh=rh*2;
    b+='<rect x="'+xl.toFixed(1)+'" y="'+y2+'" width="'+(cw-4).toFixed(1)+'" height="'+hh+'" rx="5" fill="var(--c2)" fill-opacity=".28" stroke="var(--c2)"/>';
    const per=w<420?2:3;for(let r=0;r<Math.ceil(n/per);r++)b+=T(xl+(cw-4)/2,y2+15+r*14,names.slice(r*per,r*per+per).join(' '),{fs:11,w:500});
    const H=y2+hh+6;
    b+=T(lab+(cw*(n-1))/2,y2+rh/2+4,'waiting for the end of the walk',{fs:11.5,fill:'var(--mute)',w:400});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+H+'" width="'+w+'" height="'+H+'" role="img" aria-label="Which cells change at each move of walk 1: TD(0) one per move, Monte Carlo all six at the end" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>'}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 4: three targets for V(a1) on one axis (static) ----
(function(){const el=$('ml-f4');if(!el)return;
  const a1=i3('a1'),rets=walks.map(e=>R.returns(e,1)[0]);
  const outs=tdOuts,t1=td.history[0].V,tdNow=-1+t1[i3('b1')];
  function draw(){const w=W(el),L=14,Rr=w-14,lo=-10,hi=0,X=v=>L+(v-lo)/(hi-lo)*(Rr-L),rows=[62,132,202],H=246;let b='';
    // axis
    b+='<line x1="'+L+'" y1="'+(H-20)+'" x2="'+Rr+'" y2="'+(H-20)+'" stroke="var(--line)"/>';
    for(let v=lo;v<=hi;v++){b+='<line x1="'+X(v).toFixed(1)+'" y1="'+(H-24)+'" x2="'+X(v).toFixed(1)+'" y2="'+(H-16)+'" stroke="var(--line)"/>';if(v%2===0||w>520)b+=T(X(v),H-4,D.fmt(v,0),{fs:11,fill:'var(--mute)',w:400})}
    const tv=Vt[a1];b+='<line x1="'+X(tv).toFixed(1)+'" y1="14" x2="'+X(tv).toFixed(1)+'" y2="'+(H-20)+'" stroke="var(--good)" stroke-width="2" stroke-dasharray="5 4"/>'+T(X(tv)+4,12,'true '+f2(tv),{a:'start',fs:12,fill:'var(--good)'});
    const lab=(y,s)=>T(L,y-26,s,{a:'start',fs:12.5});
    // Monte Carlo row
    b+=lab(rows[0],'Monte Carlo: the returns from a1');
    b+='<rect x="'+X(tv-sdMC).toFixed(1)+'" y="'+(rows[0]-7)+'" width="'+(X(tv+sdMC)-X(tv-sdMC)).toFixed(1)+'" height="14" rx="7" fill="var(--c2)" fill-opacity=".14"/>';
    const seen={};rets.forEach(v=>{const k=seen[v]=(seen[v]||0)+1;b+='<circle cx="'+X(v).toFixed(1)+'" cy="'+(rows[0]+(k-1)*-12).toFixed(1)+'" r="5.5" fill="var(--c2)"/>'});
    Object.keys(seen).forEach(v=>{b+=T(X(+v),rows[0]+18,D.fmt(+v,0),{fs:11,w:400})});
    b+=T(X(tv+sdMC)+4,rows[0]-10,'spread (sd) '+f2(sdMC),{a:'start',fs:11,fill:'var(--c2)',w:400});
    // TD with the true values
    b+=lab(rows[1],'TD target with the true values');
    b+='<rect x="'+X(tv-sdTD).toFixed(1)+'" y="'+(rows[1]-7)+'" width="'+(X(tv+sdTD)-X(tv-sdTD)).toFixed(1)+'" height="14" rx="7" fill="var(--c1)" fill-opacity=".18"/>';
    outs.forEach(o=>{b+='<circle cx="'+X(o.v).toFixed(1)+'" cy="'+rows[1]+'" r="'+(3+9*Math.sqrt(o.p)).toFixed(1)+'" fill="var(--c1)" fill-opacity=".75"/>'});
    b+=T(X(tv+sdTD)+16,rows[1]+4,'sd '+f2(sdTD),{a:'start',fs:11,fill:'var(--c1)',w:400});
    // TD with the agent's estimates after walk 1
    b+=lab(rows[2],'TD target the agent used after walk 1');
    b+='<circle cx="'+X(tdNow).toFixed(1)+'" cy="'+rows[2]+'" r="6" fill="var(--bad)"/>'+T(X(tdNow),rows[2]+20,f2(tdNow),{fs:11.5});
    b+='<line x1="'+X(tv).toFixed(1)+'" y1="'+rows[2]+'" x2="'+(X(tdNow)-9).toFixed(1)+'" y2="'+rows[2]+'" stroke="var(--bad)" stroke-dasharray="3 4"/>'+T((X(tv)+X(tdNow))/2,rows[2]-8,'bias',{fs:11.5,fill:'var(--bad)'});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+H+'" width="'+w+'" height="'+H+'" role="img" aria-label="Three targets for the value of a1 on one axis" style="display:block;max-width:100%">'+b+'</svg>'}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 5: the lambda dial on walk 1 from a1 (slider widget) ----
(function(){const el=$('ml-f5');if(!el)return;const sl=$('ml-f5s'),out=$('ml-f5v'),rd=$('ml-f5r');
  const e1=walks[0],T1=e1.r.length,G=[];for(let n=1;n<=T1;n++){let x=0;for(let i=0;i<n;i++)x=x+e1.r[i];if(n<T1)x=x+Vt[e1.s[n]];G.push(x)}
  window.MLX.Gn=G;
  function wts(l){const w=[];for(let n=1;n<T1;n++)w.push((1-l)*Math.pow(l,n-1));w.push(Math.pow(l,T1-1));return w}
  function draw(){const l=+sl.value,w=W(el),ws=wts(l),gl=ws.reduce((a,x,i)=>a+x*G[i],0);out.textContent=l.toFixed(2);
    const lr=R.lambdaReturns(e1,Vt,1,l)[0];
    rd.innerHTML='λ = '+l.toFixed(2)+': λ-return <b>'+f2(lr)+'</b> (λ = 0 gives TD(0)’s '+f2(G[0])+', λ = 1 the return '+D.fmt(G[T1-1],0)+')';
    const L=18,Rr=w-12,bw=(Rr-L)/T1,bh=110,top=18;let b='';
    for(let n=0;n<T1;n++){const x=L+n*bw+bw*0.15,h=bh*ws[n];
      b+='<rect x="'+x.toFixed(1)+'" y="'+(top+bh-h).toFixed(1)+'" width="'+(bw*0.7).toFixed(1)+'" height="'+Math.max(0.5,h).toFixed(1)+'" fill="'+(n===T1-1?'var(--c2)':'var(--c1)')+'" fill-opacity=".8"/>';
      b+=T(x+bw*0.35,top+bh-h-4,ws[n]<0.0005?'0':ws[n].toFixed(ws[n]<0.1?3:2),{fs:11,w:400});
      b+=T(x+bw*0.35,top+bh+15,n===T1-1?'all':'G('+(n+1)+')',{fs:11.5})}
    b+=T(L,12,'weight of each target',{a:'start',fs:11.5,fill:'var(--mute)',w:400});
    // number line
    const y=top+bh+62,lo=-7.8,hi=-5.8,X=v=>L+(v-lo)/(hi-lo)*(Rr-L-6);
    b+='<line x1="'+L+'" y1="'+y+'" x2="'+(Rr-6)+'" y2="'+y+'" stroke="var(--line)"/>';
    for(let v=-7.5;v<=-5.9;v+=0.5)b+='<line x1="'+X(v).toFixed(1)+'" y1="'+(y-3)+'" x2="'+X(v).toFixed(1)+'" y2="'+(y+3)+'" stroke="var(--line)"/>'+T(X(v),y+30,D.fmt(v,1),{fs:11,fill:'var(--mute)',w:400});
    const tv=Vt[i3('a1')];b+='<line x1="'+X(tv).toFixed(1)+'" y1="'+(y-22)+'" x2="'+X(tv).toFixed(1)+'" y2="'+(y+10)+'" stroke="var(--good)" stroke-width="2" stroke-dasharray="4 3"/>'+T(X(tv),y-26,'true',{fs:11,fill:'var(--good)'});
    G.forEach((v,n)=>{b+='<circle cx="'+X(v).toFixed(1)+'" cy="'+y+'" r="'+(3+6*Math.sqrt(ws[n])).toFixed(1)+'" fill="'+(n===T1-1?'var(--c2)':'var(--c1)')+'" fill-opacity=".7"/>'+T(X(v),y+16,n===T1-1?'all':String(n+1),{fs:11,w:400})});
    const xd=X(lr);b+='<path d="M'+xd.toFixed(1)+' '+(y-14)+'l7 7l-7 7l-7-7z" fill="var(--acc)"/>';
    const H=y+36;el.innerHTML='<svg viewBox="0 0 '+w+' '+H+'" width="'+w+'" height="'+H+'" role="img" aria-label="The weights of the n-step targets and the lambda-return for walk 1 from a1" style="display:block;max-width:100%">'+b+'</svg>'}
  sl.addEventListener('input',draw);RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 6: the cliff and three ways to the goal (static) ----
const EDGE=['a4','a3','b3','c3','d3','e3','f3','f4'],ROW2=['a4','a3','a2','b2','c2','d2','e2','f2','f3','f4'],ROW1=['a4','a3','a2','a1','b1','c1','d1','e1','f1','f2','f3','f4'];
(function(){const el=$('ml-f6');if(!el)return;
  function draw(){const w=W(el),G=geo(g4,w),o=Math.max(3,G.c*0.06);let s=D.grid(g4,{width:w,maxCell:MAXC,names:true,label:'The cliff: start a4, goal f4, cliff b4 to e4, and three paths'});
    let x='';x+=path(G,ROW1,'var(--c4)',-o,-o)+path(G,ROW2,'var(--c1)',0,0)+path(G,EDGE,'var(--c2)',o,o);
    const lb=(cells,t,col,dy)=>{const[a,b]=G.ctr(cells[0]),[c2,d2]=G.ctr(cells[1]);return T((a+c2)/2,(b+d2)/2+dy,t,{fs:12,fill:col})};
    x+=lb(['c3','d3'],'7 moves','var(--c2)',-8+o)+lb(['c2','d2'],'9','var(--c1)',-8)+lb(['c1','d1'],'11','var(--c4)',-8-o);
    el.innerHTML=ins(s,x)}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 7: one SARSA update (stepper) ----
function cliffQ(w,o){o=o||{};const G=geo(g4,w),Q=Qs.map(q=>q?q.slice():q);if(o.b3!==undefined)Q[i4('b3')][3]=o.b3;
  const Qd=Q.map((q,s)=>s===i4('b3')?null:q);   // b3 drawn by qcell so a non-whole value keeps its decimal
  let s=D.grid(g4,{width:w,maxCell:MAXC,Q:Qd,hl:o.hl,label:o.label||'The cliff with action values'});
  let x=qcell(G,'b3',Q[i4('b3')],o.b3col);
  if(o.hl&&o.hl.b3)x+=(()=>{const[cx,cy]=G.ctr('b3'),c=G.c;return '<rect x="'+(cx-c/2+2)+'" y="'+(cy-c/2+2)+'" width="'+(c-4)+'" height="'+(c-4)+'" fill="none" stroke="'+o.hl.b3+'" stroke-width="3" rx="3"/>'})();
  if(o.mv)x+=move(G,'b3','c3','R','R = −1','var(--c2)');
  if(o.down){const[cx,cy]=G.ctr('c3'),c=G.c;x+=arrow(cx+c*.18,cy+c*.12,cx+c*.18,cy+c*.62,'var(--bad)')+T(cx+c*.18+5,cy+c*.62+12,'A′',{a:'start',fs:12,fill:'var(--bad)'})}
  return ins(s,x)}
(function(){const el=$('ml-f7');if(!el)return;const cap=$('ml-f7c');
  const steps=[
    w=>cliffQ(w,{label:'The cliff with the optimal action values'}),
    w=>cliffQ(w,{hl:{b3:'var(--acc)',c3:'var(--good)'},mv:true,label:'The move: b3, right, to c3'}),
    w=>cliffQ(w,{hl:{b3:'var(--acc)',c3:'var(--good)'},mv:true,down:true,label:'The next move chosen: down'}),
    w=>cliffQ(w,{hl:{b3:'var(--acc)'},b3:sarsaNew,b3col:[null,null,null,'var(--acc)'],label:'After SARSA’s update'})];
  const caps=['Numbers: Q(s, a) at each edge (up, down, left, right); bold: the best','b3, right: reward −1, lands in c3','In c3 the next move A′ is down (Q = '+D.fmt(qDown,0)+')','Q(b3, right): '+D.fmt(qS,0)+' → '+D.fmt(sarsaNew,1)];
  const an=RD.anim({card:'ml-f7k',ctl:'ml-f7n',n:steps.length,ms:5200,list:'sx-f7',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 8: Q-learning's update, then 500 walks of both (stepper) ----
function curves(w,c){const L=44,Rr=w-10,top=20,H=Math.min(300,Math.max(220,w*0.55)),bot=H-34,lo=-40,hi=-10,n=c.sarsa.blocks.length;
  const X=i=>L+(i+0.5)/n*(Rr-L),Y=v=>top+(hi-Math.max(lo,Math.min(hi,v)))/(hi-lo)*(bot-top);let b='';
  for(let v=lo;v<=hi;v+=10)b+='<line x1="'+L+'" y1="'+Y(v).toFixed(1)+'" x2="'+Rr+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)" stroke-width=".7"/>'+T(L-6,Y(v)+4,D.fmt(v,0),{a:'end',fs:11,fill:'var(--mute)',w:400});
  for(const e of [0,100,200,300,400,500])b+=T(L+e/500*(Rr-L),bot+16,String(e),{fs:11,fill:'var(--mute)',w:400});
  b+=T((L+Rr)/2,bot+31,'walk (blocks of 10, averaged over 100 runs)',{fs:11,fill:'var(--mute)',w:400});
  b+=T(L,12,'sum of rewards per walk',{a:'start',fs:11,fill:'var(--mute)',w:400});
  const line=(bl,col)=>'<polyline points="'+bl.map((v,i)=>X(i).toFixed(1)+','+Y(v).toFixed(1)).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="2"/>';
  b+=line(c.sarsa.blocks,'var(--c1)')+line(c.q.blocks,'var(--c2)');
  b+=T(Rr-4,Y(c.sarsa.last)-8,'SARSA '+D.fmt(c.sarsa.last,1),{a:'end',fs:12,fill:'var(--c1)'})+T(Rr-4,Y(c.q.last)+16,'Q-learning '+D.fmt(c.q.last,1),{a:'end',fs:12,fill:'var(--c2)'});
  b+=T(X(0)+4,Y(lo)-6,'first block off the chart: '+D.fmt(c.sarsa.blocks[0],0)+', '+D.fmt(c.q.blocks[0],0),{a:'start',fs:11,fill:'var(--mute)',w:400});
  return '<svg viewBox="0 0 '+w+' '+H+'" width="'+w+'" height="'+H+'" role="img" aria-label="Sum of rewards per walk for SARSA and Q-learning" style="display:block;max-width:100%">'+b+'</svg>'}
(function(){const el=$('ml-f8');if(!el)return;const cap=$('ml-f8c');
  const steps=[
    w=>cliffQ(w,{hl:{b3:'var(--acc)',c3:'var(--good)'},mv:true,down:true,label:'The same move as for SARSA'}),
    w=>cliffQ(w,{hl:{b3:'var(--acc)',c3:'var(--good)'},mv:true,down:true,b3col:[null,null,null,'var(--acc)'],label:'Q-learning’s update: unchanged'}),
    w=>{const G=geo(g4,w);return ins(D.grid(g4,{width:w,maxCell:MAXC,label:'Q-learning’s greedy path after 500 walks'}),path(G,EDGE,'var(--c2)',0,0,4))},
    w=>{const c=control(),G=geo(g4,w);return ins(D.grid(g4,{width:w,maxCell:MAXC,label:'SARSA’s most common greedy path after 500 walks'}),path(G,c.sarsa.top,'var(--c1)',0,0,4))},
    w=>curves(w,control())];
  const caps=()=>{const c=control();return['Next move A′ = down, as for SARSA','Target: −1 + max Q(c3, ·) = '+D.fmt(qT,0)+'; Q(b3, right) stays '+D.fmt(qS,0),
    'Q-learning: this path in '+(c.q.rows['row 3']||0)+' of 100 runs','SARSA after 500 walks: most runs are on row 1 for now (this path in '+c.sarsa.topN+' runs); with many walks it settles on row 2',
    'Last 100 walks: SARSA '+D.fmt(c.sarsa.last,1)+', Q-learning '+D.fmt(c.q.last,1)+' per walk']};
  const an=RD.anim({card:'ml-f8k',ctl:'ml-f8n',n:steps.length,ms:5200,list:'sx-f8',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps()[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 9: importance sampling on the cliff (stepper) ----
(function(){const el=$('ml-f9');if(!el)return;const cap=$('ml-f9c');
  const pb=0.925,rho=1/Math.pow(pb,7),pPath=Math.pow(pb,7);window.MLX.is={pb,rho,pPath};
  const piG=gr4.pi;   // the greedy policy of the optimal values (no ties on the edge path)
  const DEV=['a4','a3','b3','c3','c2','d2','e2','f2','f3','f4'];
  // a walk with a ratio printed under the line in each cell it leaves
  const lab=(w,walk,t,hl,label)=>{const G=geo(g4,w);let x='';for(const n in t){const[a,b]=G.ctr(n);x+=T(a,b+G.c*0.3,t[n],{fs:G.c>=70?13:11.5,w:700,fill:t[n]==='×0'?'var(--bad)':'var(--ink)'})}
    return ins(D.grid(g4,{width:w,maxCell:MAXC,walk,agent:null,hl,label}),x)};
  const steps=[
    w=>D.grid(g4,{width:w,maxCell:MAXC,pi:piG,label:'The target policy: greedy on the optimal values'}),
    w=>{const t={};EDGE.slice(0,-1).forEach(n=>t[n]='×'+(1/pb).toFixed(2));return lab(w,EDGE,t,{},'A walk of b along the path')},
    w=>{const t={a4:'×'+(1/pb).toFixed(2),a3:'×'+(1/pb).toFixed(2),b3:'×'+(1/pb).toFixed(2),c3:'×0'};return lab(w,DEV,t,{c3:'var(--bad)'},'A walk of b that leaves the path at c3')},
    w=>D.grid(g4,{width:w,maxCell:MAXC,walk:EDGE,label:'The weighted average equals the target policy’s value'})];
  const caps=['Arrows: the target policy π (the edge path from a4)','Each move: ratio 1/'+pb+' = '+(1/pb).toFixed(2)+'; whole walk '+rho.toFixed(2)+'; return −7 counts as '+D.fmt(-7*rho,2),'At c3 π never moves up: ratio 0, the whole walk weighs 0',pPath.toFixed(3)+' × ('+D.fmt(-7*rho,2)+') + '+(1-pPath).toFixed(3)+' × 0 = −7'];
  const an=RD.anim({card:'ml-f9k',ctl:'ml-f9n',n:steps.length,ms:5200,list:'sx-f9',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- the GPI picture of the summary (static; lesson 2's two lines, with this lesson's labels) ----
(function(){const el=$('ml-gpi');if(!el)return;
  function draw(){const w=Math.min(420,W(el)),H=200,x0=14,x1=w-40,ym=H*.5,yt=H*.12,yb=H*.88,fs=12;
    const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
    const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0));
    const P=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)P.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);
    let b='<line x1="'+x0+'" y1="'+yt+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c1)" stroke-width="2.5"/><line x1="'+x0+'" y1="'+yb+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c2)" stroke-width="2.5"/>';
    b+=T(x0,yt-8,'Q = Qπ: a TD update per move',{a:'start',fill:'var(--c1)',fs});b+=T(x0,yb+18,'π = ε-greedy(Q)',{a:'start',fill:'var(--c2)',fs});
    for(let i=0;i<8;i++){const a=P[i],z=P[i+1];b+=arrow(a[0],a[1],z[0],z[1],i%2===0?'var(--c1)':'var(--c2)',2)}
    b+='<circle cx="'+P[0][0]+'" cy="'+P[0][1]+'" r="5" fill="var(--ink)"/><circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>'+T(x1+26,ym+24,'Q*, π*',{a:'end',fill:'var(--acc)',fs:13,w:700});
    el.innerHTML='<svg viewBox="0 0 '+w+' '+H+'" width="'+w+'" height="'+H+'" role="img" aria-label="Generalised policy iteration with sampled evaluation and epsilon-greedy improvement" style="display:block;max-width:100%">'+b+'</svg>'}
  RD.onRender(draw);RD.onResize(draw);draw()})();
})();
