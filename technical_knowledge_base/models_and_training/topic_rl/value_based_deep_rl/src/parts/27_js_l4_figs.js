// ---- Lesson 4 (Reading tab): the figures on the big room. The room and its true values come from the course's world
// engine (RLW, RLWD; ../../src/world); every network number comes from window.L4D (src/make_data.py, from big_room_dqn.py). ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD||!window.L4D)return;
const R=RLW,D=RLWD,L=L4D,$=id=>document.getElementById(id),W=el=>RD.width(el);
// the big room: stage 5 built from the same wall list as big_room_dqn.py (identical to RLW.stage5() since the engine's fix)
const walls=[];for(let r=1;r<=15;r++)walls.push('f'+r);for(let r=6;r<=20;r++)walls.push('k'+r);for(let r=1;r<=15;r++)walls.push('p'+r);
const G=R.makeGrid({name:'5. The big room',w:20,h:20,start:'a1',terminals:{t20:-1},walls});
const VI=R.valueIteration(G,1,1e-9),Vs=VI.V;
const ix=n=>R.cidx(G,n);
// arrays over all 400 cells from the data's lists over the 354 free cells
const over=vals=>{const a=new Array(G.n).fill(0);L.cells.forEach((c,i)=>{a[ix(c)]=vals[i]});return a};
window.L4X={G,Vs,sweeps:VI.sweeps};     // for src/check_lesson.mjs
const fmt=(v,d)=>{const s=(+v).toFixed(d==null?2:d);return s.replace(/^-/,'−')};
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' fill="'+(o.fill||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' class="halo"':'')+'>'+s+'</text>'};
const svg=(w,h,b,lab)=>'<svg class="rlwd" viewBox="0 0 '+w.toFixed(1)+' '+h.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" role="img" aria-label="'+(lab||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
function arrow(x1,y1,x2,y2,col,sw){const a=Math.atan2(y2-y1,x2-x1),h=8;
  return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x2-Math.cos(a)*h*.7).toFixed(1)+'" y2="'+(y2-Math.sin(a)*h*.7).toFixed(1)+'" stroke="'+col+'" stroke-width="'+(sw||2)+'" stroke-linecap="round"/>'+
    '<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-h*Math.cos(a-.45)).toFixed(1)+' '+(y2-h*Math.sin(a-.45)).toFixed(1)+'L'+(x2-h*Math.cos(a+.45)).toFixed(1)+' '+(y2-h*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/>'}
// marked cells on a room grid: where RLWD writes numbers in cells (cells of 26 px and more), only the marked cells keep
// their number and get a frame; in smaller cells a small tag above the cell carries it
function marked(w,o,list){const Lo=D.layout(G,{width:w,maxCell:30});
  if(Lo.c>=26){const text={},hl={};for(const s of G.live)text[R.cname(G,s)]='';for(const [nm,txt,col] of list){text[nm]=txt;hl[nm]=col||'var(--ink)'}
    return room(w,Object.assign({},o,{text,hl}))}
  let b='';for(const [nm,txt,col] of list){const s=ix(nm),x=Lo.L+(s%G.w)*Lo.c+Lo.c/2,y=Lo.T+Math.floor(s/G.w)*Lo.c+Lo.c/2;
    b+='<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="3.2" fill="'+(col||'var(--ink)')+'"/>'+T(x,y-6,txt,{a:'middle',fs:12,w:700,fill:col||'var(--ink)',halo:1})}
  return room(w,o).replace(/<\/svg>$/,b+'</svg>')}
const room=(w,o)=>D.grid(G,Object.assign({width:w,maxCell:30,names:false},o||{}));

// ---- a line chart. o: {w,h,x:[lo,hi],y:[lo,hi],log,xt,yt,xf,yf,xl,yl,series:[{pts,col,dash,sw,dots,op}],hl:[{y,lab}]} ----
function chart(o){const w=o.w,h=o.h,l=o.ml||52,r=12,t=12,bt=o.xl?40:24,pw=w-l-r,ph=h-t-bt;
  const Y=v=>o.log?Math.log10(Math.max(v,o.y[0])):v,y0=Y(o.y[0]),y1=Y(o.y[1]);
  const sx=x=>l+(x-o.x[0])/(o.x[1]-o.x[0])*pw,sy=v=>t+ph-(Math.min(Math.max(Y(v),y0),y1)-y0)/(y1-y0)*ph;let b='';
  for(const v of o.yt){b+='<line x1="'+l+'" x2="'+(l+pw)+'" y1="'+sy(v).toFixed(1)+'" y2="'+sy(v).toFixed(1)+'" stroke="var(--line)" stroke-width="1"/>'+T(l-5,sy(v)+4,o.yf?o.yf(v):v,{a:'end',fs:11,fill:'var(--mute)'})}
  for(const v of o.xt)b+=T(sx(v),t+ph+15,o.xf?o.xf(v):v,{a:'middle',fs:11,fill:'var(--mute)'});
  if(o.xl)b+=T(l+pw/2,h-5,o.xl,{a:'middle',fs:12,fill:'var(--mute)'});
  if(o.yl)b+=T(l,t-1+0,'',{});
  for(const H of o.hl||[]){b+='<line x1="'+l+'" x2="'+(l+pw)+'" y1="'+sy(H.y).toFixed(1)+'" y2="'+sy(H.y).toFixed(1)+'" stroke="var(--ink)" stroke-width="1.2" stroke-dasharray="5 4" opacity=".6"/>'+(H.lab?T(l+pw-4,sy(H.y)-5,H.lab,{a:'end',fs:11,fill:'var(--mute)',halo:1}):'')}
  for(const S of o.series){const p=S.pts.filter(q=>q[1]!==null&&isFinite(q[1]));if(!p.length)continue;
    if(!S.dotsOnly)b+='<path d="'+p.map((q,i)=>(i?'L':'M')+sx(q[0]).toFixed(1)+' '+sy(q[1]).toFixed(1)).join('')+'" fill="none" stroke="'+S.col+'" stroke-width="'+(S.sw||2)+'"'+(S.dash?' stroke-dasharray="'+S.dash+'"':'')+(S.op?' opacity="'+S.op+'"':'')+' stroke-linejoin="round"/>';
    if(S.dots)for(const q of p)b+='<circle cx="'+sx(q[0]).toFixed(1)+'" cy="'+sy(q[1]).toFixed(1)+'" r="'+(S.r||3.5)+'" fill="'+S.col+'"/>';
    if(S.lab){const f=S.labFirst,q=f?p[0]:p[p.length-1];b+=T(sx(q[0])+(f?10:-4),sy(q[1])+(S.labDy||-7),S.lab,{a:f?'start':'end',fs:12,w:600,fill:S.col,halo:1})}}
  b+='<line x1="'+l+'" x2="'+l+'" y1="'+t+'" y2="'+(t+ph)+'" stroke="var(--mute)" stroke-width="1"/>';
  if(o.yl)b+=T(4,t+ph/2,'',{});
  return {svg:svg(w,h,b,o.label||'chart'),sx,sy}}
const pow10=v=>v>=1e3?'10<tspan dy="-5" font-size="9">'+Math.round(Math.log10(v))+'</tspan>':String(v);

// ---- Fig 1: function approximation on the big room (stepper) ----
(function(){const el=$('l4-f1');if(!el)return;const cap=$('l4-f1c'),S=L.sup;
  const seen={};S.seen_cells.forEach(c=>seen[c]='var(--c2)');
  const Vnet=over(S.V_net),err=Vs.map((v,i)=>Math.abs(Vnet[i]-v));let emax=0;for(const s of G.live)emax=Math.max(emax,err[s]);
  const rng=[-60,-1];
  const v1=s=>fmt(Vnet[ix(s)],1),e1=s=>fmt(err[ix(s)],1);
  const steps=[
    w=>room(w,{label:'The big room: start a1, goal t20, walls in columns f, k and p'}),
    w=>room(w,{V:Vs,range:rng,label:'The true values V* shaded'}),
    w=>room(w,{fill:seen,label:'The 106 cells whose true value the network is given'}),
    w=>marked(w,{V:Vnet,range:rng,label:"The network's guesses for every cell"},[['a1',v1('a1')],['e5',v1('e5')],['g5',v1('g5')],['j10',v1('j10')]]),
    w=>marked(w,{V:err,range:[0,emax],label:"The size of the network's error in every cell"},[['e5',e1('e5')],['g5',e1('g5')],['j10',e1('j10')]])];
  const caps=['Grey: walls. S: start a1. Green: goal t20.','Shading: V*(s), minus the fewest moves to t20 (stronger shading = closer to the goal).','Orange: the 106 cells given to the network with their true values.','Shading: the network\'s guess for every cell, on the same scale as step 2.','Shading: |guess − V*| (stronger shading = larger error; the largest is '+fmt(emax,1)+').'];
  const an=RD.anim({card:'l4-f1k',ctl:'l4-f1n',n:steps.length,ms:5200,list:'sx-f1',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 2: the label moves (stepper): the move a1 -> a2, then Q and y over ten gradient steps ----
function cells2(w,h,q0,qn,yv){// a1 above a2, the move down, the network's numbers
  const c=Math.min(86,h/2-14),x=12,y=18;let b='';
  b+='<rect x="'+x+'" y="'+y+'" width="'+c+'" height="'+c+'" fill="var(--card)" stroke="var(--acc)" stroke-width="2.5"/>'+T(x+5,y+15,'a1',{fill:'var(--mute)',fs:12});
  b+='<rect x="'+x+'" y="'+(y+c)+'" width="'+c+'" height="'+c+'" fill="var(--card)" stroke="var(--c2)" stroke-width="2.5"/>'+T(x+5,y+c+15,'a2',{fill:'var(--mute)',fs:12});
  b+=arrow(x+c*.5,y+c*.62,x+c*.5,y+c*1.38,'var(--ink)',2)+T(x+c*.5+7,y+c+4,'−1',{fs:12,w:700});
  if(q0!=null)b+=T(x+c+8,y+c*.5-4,'Q(a1, down)',{fs:12,fill:'var(--c2)'})+T(x+c+8,y+c*.5+12,'= '+q0,{fs:12,w:700,fill:'var(--c2)'});
  if(qn)b+=T(x+c+8,y+c*1.5-4,'best Q(a2, ·)',{fs:12,fill:'var(--mute)'})+T(x+c+8,y+c*1.5+12,'= '+qn,{fs:12,w:700,fill:'var(--mute)'});
  if(yv!=null)b+=T(x,y+2*c+20,'label y = −1 + ('+qn+') = '+yv,{fs:12.5,w:700});
  return b}
function chaseChart(w,h,k,frozen){const C=L.chase,F=L.chase_frozen;let lo=Infinity,hi=-Infinity;
  for(const r of C.concat(frozen?F:[])){lo=Math.min(lo,r.Q,r.y);hi=Math.max(hi,r.Q,r.y)}
  lo=Math.floor(lo*10-1)/10;hi=Math.ceil(hi*10+1)/10;const yt=[];for(let v=Math.ceil(lo*5)/5;v<=hi+1e-9;v+=0.2)yt.push(+v.toFixed(1));
  const S=[];const up=a=>a.filter(r=>r.update<=k);
  S.push({pts:up(C).map(r=>[r.update,r.y]),col:'var(--c2)',sw:2.5,lab:frozen?'label, moving':'label y',labDy:frozen?18:-7});
  S.push({pts:up(C).map(r=>[r.update,r.Q]),col:'var(--c2)',dots:1,dotsOnly:1,lab:frozen?'':'dots: Q(a1, down)',labDy:4,labFirst:1});
  if(frozen){S.push({pts:F.map(r=>[r.update,r.y]),col:'var(--c1)',sw:2.5,lab:'label, frozen',labDy:-8});S.push({pts:F.map(r=>[r.update,r.Q]),col:'var(--c1)',dots:1,dotsOnly:1,r:3})}
  return chart({w,h,x:[0,10],y:[lo,hi],xt:[0,2,4,6,8,10],yt,yf:v=>fmt(v,1),xl:'gradient steps on the one move',series:S,label:'Q(a1, down) and its label over ten gradient steps'}).svg}
(function(){const el=$('l4-f2');if(!el)return;const cap=$('l4-f2c'),C=L.chase,r0=C[0];
  const qn=fmt(Math.max.apply(null,r0.Qnext),2);
  const draw=i=>{const w=W(el),wide=w>=560;
    const cw=wide?Math.floor(w*.42):w,ch=230,gw=wide?w-cw-8:w,gh=wide?250:230;
    const left=svg(cw,ch,cells2(cw,ch,i>=1?fmt(r0.Q,2):null,i>=1?qn:null,i>=1?fmt(r0.y,2):null),'The move from a1 down to a2');
    const right=i>=1?chaseChart(gw,gh,i===1?0:i===2?1:10,false):'';
    el.innerHTML='<div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center;align-items:center"><div>'+left+'</div><div>'+right+'</div></div>';
    cap.textContent=['The move: a1, down, reward −1, landing in a2.','Before any step: the dot is Q(a1, down), the line the label.','After one step: the dot moved down towards the label, and the label moved down too.','After ten steps: Q(a1, down) '+fmt(C[10].Q,2)+', label '+fmt(C[10].y,2)+'.'][i]};
  const an=RD.anim({card:'l4-f2k',ctl:'l4-f2n',n:4,ms:5200,list:'sx-f2',label:'Step',draw});
  RD.onResize(()=>an.redraw())})();
// ---- Fig 5: the same move, label moving against label frozen (static chart) ----
(function(){const el=$('l4-f5');if(!el)return;const d=()=>{const w=W(el);el.innerHTML=chaseChart(w,Math.min(300,Math.max(230,w*.55)),10,true)};RD.onRender(d);RD.onResize(d);d()})();

// ---- Fig 3: the deadly triad, two states and one weight, then the big room (stepper) ----
function pair(w,wv,showNum){const h=150,cx1=w*.22,cx2=w*.56,cx3=w*.86,cy=70,rr=Math.min(38,w*.09);let b='';
  b+='<circle cx="'+cx1+'" cy="'+cy+'" r="'+rr+'" fill="var(--card)" stroke="var(--acc)" stroke-width="2.5"/>'+T(cx1,cy+5,'w',{a:'middle',fs:16,w:700});
  b+='<circle cx="'+cx2+'" cy="'+cy+'" r="'+rr+'" fill="var(--card)" stroke="var(--c2)" stroke-width="2.5"/>'+T(cx2,cy+5,'2w',{a:'middle',fs:16,w:700});
  b+='<rect x="'+(cx3-22)+'" y="'+(cy-16)+'" width="44" height="32" rx="6" fill="var(--soft)" stroke="var(--line)"/>'+T(cx3,cy+5,'end',{a:'middle',fs:12,fill:'var(--mute)'});
  b+=arrow(cx1+rr+2,cy,cx2-rr-4,cy,'var(--ink)',2)+T((cx1+cx2)/2,cy-10,'reward 0',{a:'middle',fs:12});
  b+=arrow(cx2+rr+2,cy,cx3-26,cy,'var(--mute)',2)+T((cx2+cx3)/2+4,cy-10,'0',{a:'middle',fs:12,fill:'var(--mute)'});
  b+=T(cx1,cy+rr+18,'feature 1',{a:'middle',fs:11,fill:'var(--mute)'})+T(cx2,cy+rr+18,'feature 2',{a:'middle',fs:11,fill:'var(--mute)'});
  if(showNum)b+=T(w/2,h-4,showNum,{a:'middle',fs:13,w:700});
  return svg(w,h,b,'Two states sharing one weight w')}
(function(){const el=$('l4-f3');if(!el)return;const cap=$('l4-f3c'),Y=L.toy;
  const x=Y.off_policy.map((_,i)=>i);
  const S={off:{pts:Y.off_policy.map((v,i)=>[i,v]),col:'var(--c2)',sw:2.5,dots:1,lab:'off-policy'},
    on:{pts:Y.on_policy.map((v,i)=>[i,v]),col:'var(--c3)',sw:2.5,dots:1,lab:'on-policy',labDy:16},
    mc:{pts:Y.monte_carlo.map((v,i)=>[i,v]),col:'var(--c1)',sw:2.5,dots:1,lab:'Monte Carlo',labDy:-8},
    tb:{pts:Y.table.map((v,i)=>[i,v[0]]),col:'var(--c4)',sw:2.5,dots:1,lab:'table V1',labDy:-8}};
  const toyChart=(w,keys)=>chart({w,h:Math.min(300,Math.max(230,w*.6)),x:[0,10],y:[0,27],xt:[0,2,4,6,8,10],yt:[0,5,10,15,20,25],xl:'updates',series:keys.map(k=>S[k]),label:'The weight w over ten updates'}).svg;
  function room3(w){const R0=L.runs.naive,ys=[];let hi=1;for(const r of R0)for(const v of r.maxabs)if(v>hi)hi=v;
    const top=Math.pow(10,Math.ceil(Math.log10(hi))),yt=[];for(let v=10;v<=top;v*=100)yt.push(v);
    return chart({w,h:Math.min(300,Math.max(230,w*.6)),x:[0,120000],y:[10,top],log:1,xt:[0,40000,80000,120000],xf:v=>v/1000+'k',yt,yf:pow10,xl:'moves (the naive network, 3 seeds)',hl:[{y:61,lab:'61: largest true |Q|'}],
      series:R0.map((r,j)=>({pts:r.step.map((s,i)=>[s,r.maxabs[i]]),col:'var(--c2)',sw:1.6,op:[1,.75,.55][j]})),label:'Largest |Q| of the naive network over training'}).svg}
  const steps=[w=>pair(w,10,'start: w = 10, so the values are 10 and 20'),w=>pair(w,11,'one update: δ = 20 − 10 = 10, w = 10 + 0.1 × 10 = 11'),w=>toyChart(w,['off']),w=>toyChart(w,['off','on']),w=>toyChart(w,['off','on','mc']),w=>toyChart(w,['off','on','mc','tb']),room3];
  const caps=['A guest problem: two states, one shared weight; every true value is 0.','The estimate rose by 1, its label 2w by 2.','×1.1 per update: '+Y.off_policy.slice(0,4).map(v=>fmt(v,2)).join(', ')+', ... '+fmt(Y.off_policy[10],2)+'.','On-policy: '+fmt(Y.on_policy[10],2)+' after 10 updates.','Monte Carlo label: '+fmt(Y.monte_carlo[10],2)+' after 10 updates.','Table: V1 heads for V2 = 20 and stops ('+fmt(Y.table[10][0],2)+' after 10).','The big room: the naive network\'s largest |Q|, log scale.'];
  const an=RD.anim({card:'l4-f3k',ctl:'l4-f3n',n:steps.length,ms:5200,list:'sx-f3',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 4: one minibatch without and with replay (static) ----
(function(){const el=$('l4-f4');if(!el)return;
  const cnt=b=>{const m={};(b||[]).forEach(c=>m[c]=(m[c]||0)+1);return m};
  const d=()=>{const w=W(el),two=w>=560,gw=two?Math.floor((w-12)/2):w;
    const one=(b,t)=>{const m=cnt(b),f={},h={};for(const k in m){f[k]='var(--c2)';h[k]='var(--c2)'}
      return '<figure style="margin:0;text-align:center">'+room(gw,{fill:f,hl:h,label:t})+'<figcaption class="small mute">'+t+' ('+Object.keys(m).length+' different cells)</figcaption></figure>'};
    el.innerHTML='<div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center">'+one(L.batch_naive,'No replay: the latest 32 moves')+one(L.batch_dqn,'Replay: 32 moves drawn from 10,000')+'</div>'};
  RD.onRender(d);RD.onResize(d);d()})();

// ---- Fig 6: DQN's loop (stepper) ----
function loopSVG(w,k){const narrow=w<520,H=narrow?330:270,bw=narrow?(w-30)/2:Math.min(150,(w-60)/4),bh=46;
  // box positions: room, online, buffer, batch, target, loss
  const P=narrow?{room:[10,14],online:[w-10-bw,14],buffer:[10,128],batch:[w-10-bw,128],target:[10,242],loss:[w-10-bw,242]}
    :{room:[12,20],online:[w/2-bw/2,20],buffer:[w-12-bw,20],batch:[w-12-bw,140],target:[w/2-bw/2,200],loss:[12,140]};
  const lab={room:['the big room','−1 per move'],online:['online network θ','(x, y) → 4 Q values'],buffer:['replay buffer 𝒟','last 10,000 moves'],batch:['minibatch','32 moves'],target:['target network θ⁻','frozen copy'],loss:['loss (y − q̂)²','one Adam step']};
  const on={0:['room','online','buffer','target'],1:['room','online'],2:['buffer'],3:['buffer','batch'],4:['batch','target'],5:['online','loss'],6:['online','target']}[k];
  const c=n=>[P[n][0]+bw/2,P[n][1]+bh/2];let b='';
  const edge=(a,z,txt,act)=>{const[x1,y1]=c(a),[x2,y2]=c(z),dx=x2-x1,dy=y2-y1,L0=Math.hypot(dx,dy),ux=dx/L0,uy=dy/L0;
    const fx=Math.abs(ux)*bh>Math.abs(uy)*bw?bw/2/Math.abs(ux):bh/2/Math.abs(uy);
    const col=act?'var(--acc)':'var(--line)';return arrow(x1+ux*fx,y1+uy*fx,x2-ux*(fx+2),y2-uy*(fx+2),col,act?2.6:1.6)+(txt&&act&&!narrow?T((x1+x2)/2,(y1+y2)/2-6,txt,{a:'middle',fs:12,w:600,fill:'var(--acc)',halo:1}):'')};
  const E=[['online','room','act',1],['room','buffer','store',2],['buffer','batch','sample 32',3],['batch','target','s′',4],['target','loss','label y',4],['batch','loss','s, a',5],['online','loss','q̂(s, a)',5],['online','target','copy every C',6]];
  for(const[a,z,t,s]of E)b+=edge(a,z,t,k===s);
  for(const n in P){const[x,y]=P[n],act=on.includes(n);
    b+='<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+bh+'" rx="8" fill="'+(act?'var(--acc2)':'var(--card)')+'" stroke="'+(act?'var(--acc)':'var(--line)')+'" stroke-width="'+(act?2.4:1.2)+'"'+(act?'':' opacity=".55"')+'/>';
    b+=T(x+bw/2,y+19,lab[n][0],{a:'middle',fs:12.5,w:700})+T(x+bw/2,y+36,lab[n][1],{a:'middle',fs:11.5,fill:'var(--mute)'})}
  return svg(w,H,b,"DQN's training loop")}
(function(){const el=$('l4-f6'),tb=$('l4-f6t');if(!el||!tb)return;const cap=$('l4-f6c'),w=L.walk,mi=s=>String(s).replace('-','−'),f=(v,k)=>mi((+v).toFixed(k)),sg=(v,k)=>(+(+v).toFixed(k)>0?'+':'')+f(v,k);
  const st=document.createElement('style');st.textContent='#l4-f6t table{border-collapse:separate;border-spacing:0;width:100%;font-size:12.5px;font-variant-numeric:tabular-nums;margin:8px 0 0}'+
    '#l4-f6t th,#l4-f6t td{padding:4px 5px;text-align:right;border:0;border-bottom:1px solid var(--line);white-space:nowrap}#l4-f6t th{font-weight:600;font-size:12px;background:none}'+
    '#l4-f6t .g th{text-align:center;color:var(--mute);font-size:11.5px;font-weight:500}#l4-f6t .l{text-align:left}#l4-f6t .b{border-left:2px solid var(--line)}#l4-f6t .off{opacity:.3}#l4-f6t .c{color:var(--mute)}'+
    '#l4-f6t td.now,#l4-f6t th.now{background:color-mix(in srgb,var(--acc) 11%,transparent)}';document.head.appendChild(st);
  const ROWS=[1,2,3,6,13,15,19,25];
  //      loopSVG's step, column groups filled (1 the stored row, 2 label, 3 prediction, 4 after the step), group new at this step
  const S=[{k:0,f:0,n:0},{k:1,f:0,n:0},{k:2,f:0,n:0},{k:3,f:1,n:1},{k:4,f:2,n:2},{k:5,f:3,n:3},{k:5,f:4,n:4},{k:6,f:4,n:0}];
  const caps=['The four parts of DQN; the table will hold the sampled rows','Act: in j20, θ rates down highest; it bumps into the edge','Store: (j20, down, −1, j20, done 0) overwrites the oldest row','Sample: 32 rows at random, eight shown; "ago" counts moves since the row was stored','Label: r + the largest of θ⁻\'s four outputs at s′','Loss: the mean of the 32 squares = '+f(w.loss,4),'One Adam step on θ; the last column is the prediction after it','Copy: θ⁻ ← θ; the labels and predictions are thrown away'];
  function table(i){const s=S[i],c=(g,v,cls)=>'<td class="'+(cls||'')+(s.n===g?' now':'')+'">'+(s.f>=g?v:'<span style="visibility:hidden" aria-hidden="true">'+v+'</span>')+'</td>',h=(g,v,cls)=>'<th class="'+(cls||'')+(s.f<g?' off':'')+(s.n===g?' now':'')+'">'+v+'</th>';
    let t='<table><tr class="g"><th></th>'+h(1,'a stored row, drawn from 𝒟').replace('<th','<th colspan="6"')+h(2,'label, from θ⁻','b').replace('<th','<th colspan="2"')+h(3,'prediction, from θ','b').replace('<th','<th colspan="3"')+h(4,'after','b')+'</tr>'+
      '<tr><th class="l"></th>'+h(1,'ago')+h(1,'<i>s</i>','l')+h(1,'<i>a</i>','l')+h(1,'<i>r</i>')+h(1,'<i>s′</i>','l')+h(1,'done')+h(2,'max','b')+h(2,'<i>y</i>')+h(3,'q̂','b')+h(3,'<i>y</i> − q̂')+h(3,'square')+h(4,'q̂','b')+'</tr>';
    for(const n of ROWS){const j=n-1;t+='<tr><td class="l c">'+n+'</td>'+c(1,w.age[j].toLocaleString('en-US'),'c')+c(1,w.s[j],'l')+c(1,w.a[j],'l')+c(1,f(w.r[j],0))+c(1,w.s2[j],'l')+c(1,w.done[j])+c(2,f(w.max[j],2),'b')+c(2,'<b>'+f(w.y[j],2)+'</b>')+
      c(3,f(w.q[j],2),'b')+c(3,sg(w.err[j],2))+c(3,f(w.sq[j],3))+c(4,f(w.q1[j],2),'b')+'</tr>'}
    tb.innerHTML=t+'</table>'}
  const an=RD.anim({card:'l4-f6k',ctl:'l4-f6n',n:8,ms:8000,list:'sx-f6',label:'Step',draw:i=>{el.innerHTML=loopSVG(W(el),S[i].k);table(i);cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Fig 6b: the ablation on the big room (chart with a metric toggle) ----
const ARMS=[['naive','Neither (naive)','var(--c2)'],['replay','Replay only','var(--c5)'],['target','Target network only','var(--c4)'],['dqn','Both: DQN','var(--c1)']];
(function(){const el=$('l4-f6b');if(!el)return;let m='rms';
  $('l4-f6bL').innerHTML=ARMS.map(a=>'<span><i style="background:'+a[2]+'"></i>'+a[1]+'</span>').join('');
  const d=()=>{const w=W(el);let hi=1;for(const a of ARMS)for(const r of L.runs[a[0]])for(const v of r[m])if(v>hi)hi=v;
    const lo=m==='rms'?0.1:1,top=Math.pow(10,Math.ceil(Math.log10(hi))),yt=[];for(let v=lo;v<=top*1.0001;v*=(m==='rms'?100:100))yt.push(+v.toPrecision(1));
    const S=[];for(const a of ARMS)L.runs[a[0]].forEach((r,j)=>S.push({pts:r.step.map((s,i)=>[s,r[m][i]]),col:a[2],sw:a[0]==='dqn'?2.4:1.5,op:[1,.75,.55][j]}));
    el.innerHTML=chart({w,h:Math.min(320,Math.max(240,w*.62)),x:[0,120000],y:[lo,top],log:1,xt:[0,40000,80000,120000],xf:v=>v/1000+'k',yt,yf:v=>v>=1e3?pow10(v):String(v),xl:'moves',ml:46,
      hl:m==='rms'?[]:[{y:61,lab:'61'}],series:S,label:m==='rms'?'RMS error against Q* during training, four versions':'Largest |Q| during training, four versions'}).svg};
  RD.seg($('l4-f6bM'),v=>{m=v;d()});RD.onRender(d);RD.onResize(d);d()})();

// ---- Fig 7: overestimation (stepper): the expected max of m noisy estimates (lesson_numbers.py), Double's estimate, then the big room ----
(function(){const el=$('l4-f7');if(!el)return;const cap=$('l4-f7c'),E=L.emax;
  function bars(w,k){const h=Math.min(290,Math.max(230,w*.58)),l=44,r=12,t=16,bt=40,pw=w-l-r,ph=h-t-bt,bw=pw/10,sy=v=>t+ph-(v+.2)/1.9*ph;let b='';
    for(const v of [0,.5,1,1.5])b+='<line x1="'+l+'" x2="'+(w-r)+'" y1="'+sy(v).toFixed(1)+'" y2="'+sy(v).toFixed(1)+'" stroke="var(--line)"/>'+T(l-5,sy(v)+4,v===0?'0':'+'+v,{a:'end',fs:11,fill:'var(--mute)'});
    for(let m=1;m<=10;m++){const x=l+(m-1)*bw;b+=T(x+bw/2,t+ph+15,String(m),{a:'middle',fs:11,fill:'var(--mute)'});
      if(k>=1){const v=E[m-1],y=sy(v);b+='<rect x="'+(x+bw*.18).toFixed(1)+'" y="'+Math.min(y,sy(0)).toFixed(1)+'" width="'+(bw*.64).toFixed(1)+'" height="'+Math.abs(sy(0)-y).toFixed(1)+'" fill="var(--c2)" opacity="'+(m===4?1:.7)+'"/>';
        if(m===2||m===4||m===10)b+=T(x+bw/2,y-5,'+'+fmt(v,2),{a:'middle',fs:11.5,w:700,fill:'var(--c2)',halo:1})}}
    b+='<line x1="'+l+'" x2="'+(w-r)+'" y1="'+sy(0).toFixed(1)+'" y2="'+sy(0).toFixed(1)+'" stroke="var(--good)" stroke-width="'+(k>=2?3:1.5)+'"/>';
    b+=T(l+4,sy(0)-6,k>=2?'pick with one set, score with another: 0':'the truth',{fs:12,w:600,fill:'var(--good)',halo:1});
    b+=T(l+pw/2,h-5,'number of moves m (all truly worth 0)',{a:'middle',fs:12,fill:'var(--mute)'});
    return svg(w,h,b,'Average amount by which the largest of m noisy estimates exceeds the truth')}
  function biasChart(w){const S=[];for(const[a,c]of[['dqn','var(--c1)'],['double','var(--c3)']])L.runs[a].forEach((r,j)=>S.push({pts:r.step.map((s,i)=>[s,r.bias[i]]),col:c,sw:1.5,op:[1,.75,.55][j]}));
    return chart({w,h:Math.min(300,Math.max(230,w*.6)),x:[0,120000],y:[-8,30],xt:[0,40000,80000,120000],xf:v=>v/1000+'k',yt:[-5,0,10,20,30],yf:v=>(v>0?'+':'')+v,xl:'moves (blue DQN, green Double DQN, 3 runs each)',hl:[{y:0,lab:'no bias'}],series:S,label:'Mean over the room of max Q minus V* during training'}).svg}
  const steps=[w=>bars(w,0),w=>bars(w,1),w=>bars(w,2),biasChart];
  const caps=['m moves, all truly worth 0; each estimate off by a random error of standard deviation 1.','Orange: the average excess of the largest estimate over the truth.','Green: choose with one set, value with an independent set: right on average.','The big room: average of max Q − V* over the 354 cells.'];
  const an=RD.anim({card:'l4-f7k',ctl:'l4-f7n',n:4,ms:5600,list:'sx-f7',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- Summary: generalised policy iteration, the course's recurring picture (from lesson 2) ----
function gpiSVG(w){const H=200,x0=14,x1=w-40,ym=H*.5,yt=H*.12,yb=H*.88,fs=12;
  const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
  const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0));
  const P=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)P.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);let b='';
  b+='<line x1="'+x0+'" y1="'+yt+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c1)" stroke-width="2.5"/>';
  b+='<line x1="'+x0+'" y1="'+yb+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c2)" stroke-width="2.5"/>';
  b+=T(x0,yt-8,'Q = Qπ: regress q̂ onto labels from θ⁻',{a:'start',fill:'var(--c1)',fs});
  b+=T(x0,yb+18,'π = greedy(Q): the max, ε-greedy acting',{a:'start',fill:'var(--c2)',fs});
  for(let i=0;i<8;i++){const a=P[i],z=P[i+1];b+=arrow(a[0],a[1],z[0],z[1],i%2===0?'var(--c1)':'var(--c2)',2)}
  b+='<circle cx="'+P[0][0]+'" cy="'+P[0][1]+'" r="5" fill="var(--ink)"/><circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>'+T(x1+26,ym+24,'Q*, π*',{a:'end',fill:'var(--acc)',fs:13,w:700});
  return svg(w,H+8,b,'Generalised policy iteration: evaluation by regression, improvement by the max')}
(function(){const el=$('l4-gpi');if(!el)return;const d=()=>{el.innerHTML=gpiSVG(Math.min(440,W(el)))};RD.onRender(d);RD.onResize(d);d()})();
})();
