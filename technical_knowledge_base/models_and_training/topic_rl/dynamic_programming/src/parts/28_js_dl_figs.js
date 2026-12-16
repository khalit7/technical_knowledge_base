// ---- Lesson 2 (Reading tab): the figures on the room, drawn by the course's world (RLW engine, RLWD drawings; ../../src/world). Every number is computed here by the engine. ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD)return;
const R=RLW,D=RLWD,$=id=>document.getElementById(id);
const g1=R.stage1(),g2=R.stage2(),ix=(g,n)=>R.cidx(g,n);
const MAXC=96;
// shared results
const uni=R.uniform(g1);
const Vrand=R.evalExact(g1,uni,1);                       // the random policy's values (exact)
const pe=R.policyEval(g1,uni,1,{theta:1e-6});              // sweeps of policy evaluation from V = 0
const route={};for(const s of g1.live)route[s]=s%4<3?3:1;  // right until column d, then down
const piRoute=R.detPolicy(g1,route),Vroute=R.evalExact(g1,piRoute,1);
const grR=R.greedy(g1,Vrand,1),pi1=grR.pi,V1=R.evalExact(g1,pi1,1);
const vi1=R.valueIteration(g1,1,1e-6),vi2=R.valueIteration(g2,1,1e-6);
window.DLX={Vrand,pe,Vroute,grR,V1,vi1,vi2};               // for src/check_lesson.mjs
// geometry of a grid drawn by RLWD at width w, and extra marks inserted before </svg>
function geo(g,w){const Lo=D.layout(g,{width:w,maxCell:MAXC});return{c:Lo.c,ctr:n=>{const s=typeof n==='string'?ix(g,n):n;return[Lo.L+(s%g.w)*Lo.c+Lo.c/2,Lo.T+Math.floor(s/g.w)*Lo.c+Lo.c/2]}}}
const ins=(svg,extra)=>svg.replace(/<\/svg>$/,extra+'</svg>');
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'" font-weight="'+(o.w||600)+'" class="halo">'+s+'</text>'};
function arrow(x1,y1,x2,y2,col,sw){const a=Math.atan2(y2-y1,x2-x1),h=8;
  return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x2-Math.cos(a)*h*.7).toFixed(1)+'" y2="'+(y2-Math.sin(a)*h*.7).toFixed(1)+'" stroke="'+col+'" stroke-width="'+(sw||2.5)+'" stroke-linecap="round"/>'+
    '<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-h*Math.cos(a-.45)).toFixed(1)+' '+(y2-h*Math.sin(a-.45)).toFixed(1)+'L'+(x2-h*Math.cos(a+.45)).toFixed(1)+' '+(y2-h*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/>'}
// a move from cell `from` to cell `to`, with a label. A bump into the wall on side d (from === to) is a short arrow
// ending on the wall with a bar; horizontal arrows run above the cell's centre line, so the value printed there stays clear
function move(G,from,to,d,lab,col){const[x,y]=G.ctr(from),c=G.c;col=col||'var(--c2)';const L=(lx,ly,a)=>lab?T(lx,ly,lab,{fill:col,fs:12,a:a||'middle'}):'';
  if(from===to){if(d==='U'||d==='D'){const s=d==='U'?-1:1,x0=x-c*.06,y0=y+s*c*.2,y1=y+s*(c*.5-3);
      return arrow(x0,y0,x0,y1,col)+'<line x1="'+(x0-7).toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x0+7).toFixed(1)+'" y2="'+y1.toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+L(x0-6,(y0+y1)/2+4,'end')}
    const s=d==='L'?-1:1,yy=y-c*.26,x0=x+s*c*.08,x1=x+s*(c*.5-3);
    return arrow(x0,yy,x1,yy,col)+'<line x1="'+x1.toFixed(1)+'" y1="'+(yy-7).toFixed(1)+'" x2="'+x1.toFixed(1)+'" y2="'+(yy+7).toFixed(1)+'" stroke="'+col+'" stroke-width="3"/>'+L((x0+x1)/2,yy+15)}
  const[u,v]=G.ctr(to),hz=v===y,oy=hz?-c*.26:0,sx=x+(u-x)*.2,sy=y+oy+(v-y)*.22,ex=x+(u-x)*.8,ey=y+oy+(v-y)*.78;
  return arrow(sx,sy,ex,ey,col)+(hz?L((sx+ex)/2,sy-6):L(sx+9,(sy+ey)/2+4,'start'))}
const W=el=>RD.width(el);

// ---- Fig 1: the model at a1 (static) ----
(function(){const el=$('dl-f1');if(!el)return;
  function draw(){const w=W(el),G=geo(g1,w);let s=D.grid(g1,{width:w,maxCell:MAXC,names:false,hl:{a1:'var(--acc)'},label:'The room: from a1, up and left bump the wall and stay in a1, down lands in a2, right in b1'});
    s=ins(s,move(G,'a1','a1','U','U')+move(G,'a1','a1','L','L')+move(G,'a1','a2','D','D')+move(G,'a1','b1','R','R'));el.innerHTML=s}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 2: the Bellman equation checked at a1 (stepper) ----
(function(){const el=$('dl-f2');if(!el)return;
  const fv=v=>D.fmt(v,2);
  const steps=[
    w=>D.grid(g1,{width:w,maxCell:MAXC,V:Vroute,pi:piRoute,label:'The route policy and its values'}),
    w=>{const G=geo(g1,w);return ins(D.grid(g1,{width:w,maxCell:MAXC,V:Vroute,names:false,hl:{a1:'var(--acc)',b1:'var(--good)'},label:'a1 reads b1'}),move(G,'a1','b1','R','−1'))},
    w=>D.grid(g1,{width:w,maxCell:MAXC,V:Vrand,vDigits:2,pi:uni,label:'The random policy and its values'}),
    w=>{const G=geo(g1,w);return ins(D.grid(g1,{width:w,maxCell:MAXC,V:Vrand,vDigits:2,names:false,hl:{a1:'var(--acc)',a2:'var(--good)',b1:'var(--good)'},label:'a1 and its four moves'}),
      move(G,'a1','a1','U','¼')+move(G,'a1','a1','L','¼')+move(G,'a1','a2','D','¼')+move(G,'a1','b1','R','¼'))},
    w=>{const G=geo(g1,w);return ins(D.grid(g1,{width:w,maxCell:MAXC,V:Vrand,vDigits:2,names:false,hl:{a1:'var(--acc)'},label:'The average equals V(a1)'}),
      move(G,'a1','a1','U','¼')+move(G,'a1','a1','L','¼')+move(G,'a1','a2','D','¼')+move(G,'a1','b1','R','¼'))}];
  const cap=$('dl-f2c');
  const caps=['Numbers: V(s) under the route policy (moves to d4, negated)','Outlined: a1 and the cell its one move reads, b1','Numbers: V(s) under the random policy, exact, 2 decimals','The four moves from a1, probability ¼ each','The average of the four equals V(a1)'];
  const an=RD.anim({card:'dl-f2k',ctl:'dl-f2n',n:steps.length,ms:5200,list:'sx-f2',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 3: policy evaluation, sweep by sweep (animation) ----
(function(){const el=$('dl-f3');if(!el)return;
  const ks=[0,1,2,3,10,100,pe.sweeps],cap=$('dl-f3c');
  const hl=[null,null,{d3:'var(--acc)'},{a1:'var(--acc)'},{a1:'var(--acc)'},{a1:'var(--acc)'},{a1:'var(--acc)'}];
  const an=RD.anim({card:'dl-f3k',ctl:'dl-f3n',n:ks.length,ms:5200,list:'sx-f3',label:'Sweep',draw:i=>{const V=pe.history[ks[i]];
    el.innerHTML=D.grid(g1,{width:W(el),maxCell:MAXC,V,vDigits:2,hl:hl[i]||undefined,label:'Random policy, values after '+ks[i]+' sweeps'});
    cap.textContent='Numbers: the guesses after '+ks[i]+' sweep'+(ks[i]===1?'':'s')+', 2 decimals'}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 4: greedy improvement (stepper) ----
(function(){const el=$('dl-f4');if(!el)return;const cap=$('dl-f4c');
  const steps=[
    w=>D.grid(g1,{width:w,maxCell:MAXC,V:Vrand,vDigits:2,label:'The random policy values'}),
    w=>D.grid(g1,{width:w,maxCell:MAXC,Q:grR.Q,qDigits:0,hl:{a1:'var(--acc)'},label:'One-step lookahead: Q for every move'}),
    w=>D.grid(g1,{width:w,maxCell:MAXC,V:Vrand,vDigits:2,pi:pi1,label:'Greedy arrows on the random policy values'}),
    w=>D.grid(g1,{width:w,maxCell:MAXC,V:V1,pi:pi1,label:'The new policy and its own values'})];
  const caps=['Random policy: V(s)','Q(s, a) = −1 + V(where a lands), whole numbers; bold = best','New policy: the best move(s) in each cell','The new policy’s own values: V(a1) = '+D.fmt(V1[0],2)];
  const an=RD.anim({card:'dl-f4k',ctl:'dl-f4n',n:steps.length,ms:5200,list:'sx-f4',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 5: generalised policy iteration, Silver's two lines (animation), and a small copy in the summary ----
function gpiSVG(w,k,small){const H=small?200:Math.min(420,Math.max(280,w*.66)),x0=small?14:20,x1=w-(small?40:60),ym=H*.5,yt=H*.12,yb=H*.88,fs=small?12:13.5;
  const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
  // zigzag: start below the lower line's start, then alternate between the lines, closing in
  const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0));
  const P=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)P.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);
  const stepOf=[1,2,3,4,5,5,5,5];let b='';
  b+='<line x1="'+x0+'" y1="'+yt+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c1)" stroke-width="2.5"/>';
  b+='<line x1="'+x0+'" y1="'+yb+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c2)" stroke-width="2.5"/>';
  b+=T(x0,yt-8,small?'V = Vπ':'V = Vπ (V is π’s true value)',{a:'start',fill:'var(--c1)',fs});
  b+=T(x0,yb+18,small?'π = greedy(V)':'π = greedy(V) (π is greedy on V)',{a:'start',fill:'var(--c2)',fs});
  for(let i=0;i<8;i++){if(stepOf[i]>k)continue;const ev=i%2===0,a=P[i],z=P[i+1];b+=arrow(a[0],a[1],z[0],z[1],ev?'var(--c1)':'var(--c2)',2)}
  b+='<circle cx="'+P[0][0]+'" cy="'+P[0][1]+'" r="5" fill="var(--ink)"/>';
  if(!small)b+=T(P[0][0]+4,P[0][1]+20,'start: π0, any V',{a:'start',fill:'var(--mute)',fs:12,w:400});
  if(k>=1&&!small)b+=T((P[0][0]+P[1][0])/2+8,(P[0][1]+P[1][1])/2+4,'evaluate',{a:'start',fill:'var(--c1)',fs:12.5});
  if(k>=2&&!small)b+=T((P[1][0]+P[2][0])/2+8,(P[1][1]+P[2][1])/2+4,'improve',{a:'start',fill:'var(--c2)',fs:12.5});
  if(k>=5){b+='<circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>';b+=T(x1+26,ym+(small?24:28),'V*, π*',{a:'end',fill:'var(--acc)',fs:small?13:15,w:700})}
  return '<svg viewBox="0 0 '+w+' '+H+'" width="'+w+'" height="'+H+'" role="img" aria-label="Generalised policy iteration: evaluation and improvement zigzag between two lines that meet at the optimal value and policy" style="display:block;max-width:100%">'+b+'</svg>'}
(function(){const el=$('dl-f5');if(!el)return;
  const an=RD.anim({card:'dl-f5k',ctl:'dl-f5n',n:6,ms:4600,list:'sx-f5',label:'Step',draw:i=>{el.innerHTML=gpiSVG(W(el),i,false)}});
  RD.onResize(()=>an.redraw())})();
// ---- Fig 5a: policy iteration on the room, as six small grids (static) ----
(function(){const el=$('dl-f5r');if(!el)return;const pr=R.policyIteration(g1,1),h=pr.history;
  const pols=[uni,h[0].pi,h[1].pi],vals=[h[0].V,h[1].V,h[2].V];
  const f2=x=>D.fmt(x,2);
  const cap=['π<sub>0</sub>: random','<i>V</i><sub>π0</sub>: a1 '+f2(vals[0][0]),'π<sub>1</sub>: greedy on <i>V</i><sub>π0</sub>','<i>V</i><sub>π1</sub>: a1 '+f2(vals[1][0]),'π<sub>2</sub>: gains tied moves','<i>V</i><sub>π2</sub>: a1 '+f2(vals[2][0])+', unchanged: stop'];
  function draw(){const w=W(el),cols=w>=520?3:2,cw=Math.floor((w-(cols-1)*8-12)/cols);let s='';
    for(let k=0;k<6;k++){const o={width:cw,maxCell:44,coords:false,names:false};if(k%2===0)o.pi=pols[k/2];else{o.V=vals[(k-1)/2];o.vDigits=0}
      s+='<figure>'+D.grid(g1,o)+'<figcaption>'+cap[k]+'</figcaption></figure>'}
    el.innerHTML=s}
  RD.onRender(draw);RD.onResize(draw);draw()})();
(function(){const el=$('dl-gpi-s');if(!el)return;const d=()=>{el.innerHTML=gpiSVG(Math.min(420,W(el)),5,true)};RD.onRender(d);RD.onResize(d);d()})();

// ---- Fig 6: value iteration on the room (animation) ----
(function(){const el=$('dl-f6');if(!el)return;const cap=$('dl-f6c');
  const n=vi1.history.length;
  const an=RD.anim({card:'dl-f6k',ctl:'dl-f6n',n,ms:4400,list:'sx-f6',label:'Sweep',draw:i=>{const V=vi1.history[i],pi=R.greedy(g1,V,1).pi;
    el.innerHTML=D.grid(g1,{width:W(el),maxCell:MAXC,V,pi,hl:i===2?{a1:'var(--acc)'}:undefined,label:'Value iteration, values after '+i+' sweeps'});
    cap.textContent='Numbers: the values after '+i+' sweep'+(i===1?'':'s')+'; arrows: greedy moves'}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 7: the slippery floor (stepper) ----
(function(){const el=$('dl-f7');if(!el)return;const cap=$('dl-f7c');
  const Vs=vi2.V,gq=R.greedy(g2,Vs,1),f=v=>D.fmt(v,2);
  const out=R.outcomes(g2,ix(g2,'c3'),1);   // move down from c3: [p, next, reward, done, dir]
  const three=(G,lab)=>out.map(o=>move(G,'c3',o[1],null,lab?lab(o):(o[0]===0.8?'0.8':'0.1'),o[0]===0.8?'var(--c2)':'var(--c4)')).join('');
  const steps=[
    w=>{const G=geo(g2,w);return ins(D.grid(g2,{width:w,maxCell:MAXC,names:false,hl:{c3:'var(--acc)'},label:'The slippery floor: moving down from c3'}),three(G))},
    w=>{const G=geo(g2,w);return ins(D.grid(g2,{width:w,maxCell:MAXC,V:Vs,vDigits:2,names:false,hl:{c3:'var(--acc)'},label:'Optimal values of the slippery floor'}),three(G))},
    w=>D.grid(g2,{width:w,maxCell:MAXC,Q:gq.Q,qDigits:2,hl:{c3:'var(--acc)'},label:'Q* on the slippery floor'}),
    w=>D.grid(g2,{width:w,maxCell:MAXC,V:Vs,vDigits:2,pi:gq.pi,label:'Optimal values and moves on the slippery floor'}),
    w=>{const V=vi2.history[6];return D.grid(g2,{width:w,maxCell:MAXC,V,vDigits:2,pi:R.greedy(g2,V,1).pi,label:'Value iteration after 6 sweeps on the slippery floor'})}];
  const caps=['Slippery floor: orange 0.8, purple 0.1 each','Numbers: V*(s) on the slippery floor, 2 decimals','Q*(s, a) for every move, 2 decimals; bold = best','V*(s) and the best moves','Value iteration after 6 of its 30 sweeps: values and greedy moves'];
  const an=RD.anim({card:'dl-f7k',ctl:'dl-f7n',n:steps.length,ms:5200,list:'sx-f7',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();
})();
