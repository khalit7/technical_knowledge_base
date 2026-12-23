// ---- Lesson 5 (Reading tab): the figures on the fog and the doors. Grids are drawn by the course's world (RLW engine, RLWD drawings; ../../src/world);
// the numbers and curves come from window.PGL (40_js_l5_0data.js, written from src/fog_pg.json). Every call passes the tab 't-read' explicitly,
// because 21_js_rd_common.js sets the default tab of the older scripts to the Advanced tab. ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD||!window.PGL)return;
const R=RLW,D=RLWD,P=PGL,$=id=>document.getElementById(id),TAB='t-read';
const g6=R.stage6(),MAXC=92,W=el=>RD.width(el);
const mi=s=>String(s).replace(/-/g,'−');
const f2=v=>mi((Math.round(v*100)/100).toFixed(2)),f1=v=>mi((Math.round(v*10)/10).toFixed(1));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'" font-weight="'+(o.w||400)+'"'+(o.halo?' class="halo"':'')+'>'+s+'</text>'};
const svg=(w,h,b,l)=>'<svg class="rlwd" viewBox="0 0 '+w.toFixed(0)+' '+h.toFixed(0)+'" width="'+w.toFixed(0)+'" height="'+h.toFixed(0)+'" role="img" aria-label="'+l+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
function arrow(x1,y1,x2,y2,col,sw,op){const a=Math.atan2(y2-y1,x2-x1),h=Math.min(8,Math.hypot(x2-x1,y2-y1)*.6);if(Math.hypot(x2-x1,y2-y1)<1.5)return '';op=op===undefined?1:op;
  return '<g opacity="'+op+'"><line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+(x2-Math.cos(a)*h*.7).toFixed(1)+'" y2="'+(y2-Math.sin(a)*h*.7).toFixed(1)+'" stroke="'+col+'" stroke-width="'+(sw||2.5)+'" stroke-linecap="round"/>'+
    '<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-h*Math.cos(a-.45)).toFixed(1)+' '+(y2-h*Math.sin(a-.45)).toFixed(1)+'L'+(x2-h*Math.cos(a+.45)).toFixed(1)+' '+(y2-h*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/></g>'}
const cells=g=>{const o={};for(const s of g.live)o[R.cname(g,s)]=s;return o};
const C6=cells(g6),OBS={a1:0,b1:1,c1:2,d1:1,e1:3};
// an observation policy (4 rows of 4 probabilities, up down left right) as RLWD's per-cell policy
function cellPol(rows){const p=new Array(g6.n).fill(null);for(const n in C6)p[C6[n]]=rows[OBS[n]];return p}
const reg=f=>{RD.onRender(f,TAB);RD.onResize(f,TAB);f()};

// ---- a line chart: series [{ys, x0, dx, color, dash, w, band:[lo,hi], label}], x and y ranges, a floor below which values are drawn at the floor ----
function chart(el,o){const w=Math.min(W(el),620),h=Math.max(200,Math.min(280,w*.55)),L=40,Rm=20,Tp=o.legend?30:12,B=34;
  const X=x=>L+(x-o.xr[0])/(o.xr[1]-o.xr[0])*(w-L-Rm),Y=y=>Tp+(o.yr[1]-Math.max(o.yr[0],Math.min(o.yr[1],y)))/(o.yr[1]-o.yr[0])*(h-Tp-B);let b='';
  for(const t of o.yt){b+='<line x1="'+L+'" x2="'+(w-Rm)+'" y1="'+Y(t).toFixed(1)+'" y2="'+Y(t).toFixed(1)+'" stroke="var(--line)" stroke-width="1"/>'+T(L-5,Y(t)+4,mi(t),{a:'end',fill:'var(--mute)',fs:11})}
  for(const t of o.xt)b+=T(X(t),h-B+15,t.toLocaleString('en-GB'),{fill:'var(--mute)',fs:11});
  b+=T((L+w-Rm)/2,h-4,o.xlabel,{fill:'var(--mute)',fs:11.5});b+=T(12,Tp+4,'J',{fill:'var(--mute)',fs:12,w:600,a:'start'});
  for(const hl of o.hl||[])b+='<line x1="'+L+'" x2="'+(w-Rm)+'" y1="'+Y(hl.y).toFixed(1)+'" y2="'+Y(hl.y).toFixed(1)+'" stroke="var(--mute)" stroke-dasharray="5 4" stroke-width="1.2"/>'+T(w-Rm-2,Y(hl.y)-4,hl.label,{a:'end',fill:'var(--mute)',fs:11,halo:1});
  for(const s of o.series){const pt=(v,i)=>X(s.x0+i*s.dx).toFixed(1)+' '+Y(v).toFixed(1);
    if(s.band){const lo=s.band[0],hi=s.band[1];b+='<path d="M'+hi.map(pt).join('L')+'L'+lo.map(pt).reverse().join('L')+'Z" fill="'+s.color+'" fill-opacity=".14"/>'}
    b+='<path d="M'+s.ys.map(pt).join('L')+'" fill="none" stroke="'+s.color+'" stroke-width="'+(s.w||2.2)+'"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' stroke-linejoin="round"/>'}
  if(o.legend){let x=L;for(const s of o.series){if(!s.label)continue;b+='<line x1="'+x+'" x2="'+(x+18)+'" y1="11" y2="11" stroke="'+s.color+'" stroke-width="3"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+'/>'+T(x+22,15,s.label,{a:'start',fs:11.5});x+=26+s.label.length*6.4+10}}
  for(const p of o.pts||[])b+='<circle cx="'+X(p.x).toFixed(1)+'" cy="'+Y(p.y).toFixed(1)+'" r="4" fill="'+(p.color||'var(--acc)')+'"/>'+T(X(p.x)+(p.dx||0),Y(p.y)+(p.dy||-8),p.label,{fs:11.5,w:600,halo:1,a:p.a||'middle'});
  el.innerHTML=svg(w,h,b,o.aria)}

// ---- Fig 1: the fog, what the agent sees, a fixed move and the coin toss (stepper) ----
(function(){const el=$('pg-f1');if(!el)return;const cap=$('pg-f1c');
  const obsTxt={a1:'UL',b1:'UD',c1:'U',d1:'UD',e1:'UR'};
  const det=cellPol([[0,1,0,0],[0,0,1,0],[0,1,0,0],[0,0,1,0]]),sto=cellPol([[0,0,0,1],[0,0,.5,.5],[0,1,0,0],[0,0,1,0]]);
  const steps=[
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,label:'The fog: a corridor a1 to e1 over two pits, a goal and two wall cells'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,text:obsTxt,hl:['b1','d1'],label:'Each cell labelled with what the agent sees; b1 and d1 both see UD'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,pi:det,walk:['e1','d1','c1','c2'],text:{a1:'−10',e1:'+8'},label:'A fixed move, left, in the aliased cells: +8 from e1, −10 from a1'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,pi:sto,text:{a1:'6',e1:'6'},hl:['b1','d1'],label:'A coin toss in the aliased cells: 6 from either corner'})];
  const caps=['The fog: thick lines are the walls each cell feels','Labels: what the agent sees in each cell; b1 and d1 (outlined) are aliased','Arrows: a deterministic policy; numbers: the return from each corner; line: the walk from e1','Arrows: the coin toss (thinner = probability 1/2); numbers: the value from each corner'];
  const an=RD.anim({tab:TAB,card:'pg-f1k',ctl:'pg-f1n',n:steps.length,ms:5600,list:'sx-f1',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw(),TAB)})();
(function(){const el=$('pg-f1b');if(!el)return;
  reg(()=>chart(el,{xr:[0,1],yr:[-12,8],xt:[0,.25,.5,.75,1],yt:[-10,-5,0,5],xlabel:'p, the probability of moving right in the aliased cells',aria:'Value of the start against p',
    series:[{ys:P.scan.map(x=>x[1]),x0:.01,dx:.01,color:'var(--c1)'}],hl:[{y:-1,label:'best fixed: −1'}],
    pts:[{x:.5,y:6,label:'6'},{x:.25,y:4.667,label:'4.67',dx:-14},{x:.75,y:4.667,label:'4.67',dx:14},{x:.1,y:-1.111,label:'−1.11',dx:-6,dy:16},{x:.9,y:-1.111,label:'−1.11',dx:6,dy:16}]}))})();

// ---- the doors: arrows of a gradient's three components, one column per door ----
function doorsSVG(w,o){const k=3,L0=36,colW=(w-L0)/k,top=48,mid=top+86,S=Math.min(120,colW*.9),h=mid+86;let b='';
  for(const v of [-.5,-.25,.25,.5])b+='<line x1="34" x2="'+(w-6)+'" y1="'+(mid-v*S).toFixed(1)+'" y2="'+(mid-v*S).toFixed(1)+'" stroke="var(--line)" stroke-dasharray="2 4"/>'+T(30,mid-v*S+4,(v>0?'+':'')+mi(v),{a:'end',fill:'var(--mute)',fs:11});
  b+='<line x1="34" x2="'+(w-6)+'" y1="'+mid+'" y2="'+mid+'" stroke="var(--mute)"/>'+T(30,mid+4,'0',{a:'end',fill:'var(--mute)',fs:11})+T(4,mid-S*.62,'more likely',{a:'start',fill:'var(--mute)',fs:11})+T(4,mid+S*.62+10,'less likely',{a:'start',fill:'var(--mute)',fs:11});
  for(let d=0;d<k;d++){const cx=L0+colW*(d+.5),pk=o.pick===d;
    b+='<rect x="'+(cx-colW*.42).toFixed(1)+'" y="4" width="'+(colW*.84).toFixed(1)+'" height="38" rx="8" fill="'+(pk?'var(--acc2)':'var(--soft)')+'" stroke="'+(pk?'var(--acc)':'var(--line)')+'" stroke-width="'+(pk?2:1)+'"/>';
    b+=T(cx,20,'Door '+(d+1),{w:600,fs:12.5})+T(cx,36,(colW<110?'':'avg ')+P.doors.means[d].toFixed(1)+(colW<110?' avg':' · π = 1/3'),{fill:'var(--mute)',fs:11});
    const sets=o.sets,n=sets.length;
    sets.forEach((st,j)=>{const v=st.vals[d],x=cx+(n===1?0:(j-(n-1)/2)*Math.min(26,colW/(n+1))),y2=mid-v*S;
      b+=arrow(x,mid,x,y2,st.color,st.sw||3,st.op);
      if(st.lab!==false)b+=T(x+(n===1?0:(j-(n-1)/2)*4),v>=0?y2-6:y2+15,(v>0?'+':'')+f2(v),{fs:11.5,w:600,fill:st.color,halo:1})})}
  if(o.note)b+=T(w/2,h-6,o.note,{fs:12,fill:'var(--mute)'});
  return svg(w,h,b,o.aria||'Door gradients')}
// J as an area (2026-12-23): each door a block, width = its probability, height = its average reward; the areas add up to J
function areaSVG(w,th,o){const e=th.map(Math.exp),Z=e.reduce((a,b)=>a+b),p=e.map(x=>x/Z),m=P.doors.means,J=p.reduce((a,x,i)=>a+x*m[i],0),L=34,Rm=70,Tp=14,H=170,base=Tp+H,PW=w-L-Rm,Y=v=>base-v/1.1*H;let b='',x=L;
  for(const v of [0,.5,1])b+='<line x1="'+L+'" x2="'+(L+PW)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(L-5,Y(v)+4,v,{a:'end',fill:'var(--mute)',fs:11});
  p.forEach((q,i)=>{const bw=q*PW,cx=x+bw/2,y=Y(m[i]);
    b+='<rect x="'+(x+1).toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+(bw-2).toFixed(1)+'" height="'+(base-y).toFixed(1)+'" fill="'+['var(--c4)','var(--c2)','var(--c3)'][i]+'" fill-opacity=".28" stroke="'+['var(--c4)','var(--c2)','var(--c3)'][i]+'"/>';
    b+=T(cx,base-(base-y)/2-4,f2(q)+' × '+m[i].toFixed(1),{fs:bw<76?11:12.5})+T(cx,base-(base-y)/2+13,'= '+f2(q*m[i]),{w:600,fs:bw<76?11:12.5})+T(cx,base+17,'Door '+(i+1),{w:600,fs:12});x+=bw});
  if(o.was)b+='<line x1="'+L+'" x2="'+(L+PW)+'" y1="'+Y(o.was).toFixed(1)+'" y2="'+Y(o.was).toFixed(1)+'" stroke="var(--mute)" stroke-dasharray="2 4"/>'+T(L+PW+5,Y(o.was)+10,'was '+o.was,{a:'start',fill:'var(--mute)',fs:11});
  b+='<line x1="'+L+'" x2="'+(L+PW)+'" y1="'+Y(J).toFixed(1)+'" y2="'+Y(J).toFixed(1)+'" stroke="var(--acc)" stroke-width="2.5" stroke-dasharray="7 4"/>'+T(L+PW+5,Y(J)+(o.was?-2:4),'J = '+(Math.round(J*100)/100),{a:'start',fill:'var(--acc)',w:700,fs:12.5});
  b+=T(L+PW/2,base+36,'width: probability π(a) · height: average reward',{fill:'var(--mute)',fs:11.5})+T(L+PW/2,base+54,o.note,{fill:'var(--mute)',fs:12});
  return svg(w,base+62,b,o.aria)}
const DC=['var(--c4)','var(--c2)','var(--c3)'];
(function(){const el=$('pg-f2');if(!el)return;const cap=$('pg-f2c');const dd=P.doors,s=dd.sample;
  const exact={vals:dd.grad,color:'var(--ink)',sw:3.5};
  const steps=[
    w=>areaSVG(w,[0,0,0],{note:'θ = (0, 0, 0)',aria:'J as an area: three doors of width 1/3 and heights 0.4, 1.0 and 0.7; J = 0.7'}),
    w=>areaSVG(w,[0,1,0],{was:.7,note:'θ = (0, 1, 0)',aria:'With theta 2 raised to 1, door 2 is wider and J rises to 0.81'}),
    w=>doorsSVG(w,{sets:[exact],note:'the true gradient ∂J/∂θ',aria:'The true gradient'}),
    w=>doorsSVG(w,{sets:[{vals:dd.grad,color:'var(--mute)',sw:2,op:.6,lab:false},{vals:s.est,color:'var(--acc)'}],pick:s.door-1,note:'door 2 paid '+f2(s.reward)+': estimate = '+f2(s.reward)+' × score',aria:'One try of door 2 and its estimate'}),
    w=>doorsSVG(w,{sets:dd.expected_per_door.map((v,i)=>({vals:v,color:DC[i],sw:2,op:.7,lab:false})).concat([exact]),note:'thin: each door\'s average estimate; thick: their average',aria:'The three doors\' average estimates and their average'})];
  const caps=['Areas: probability × average reward; together they make J (dashed line)','Same heights, new widths: J rises from 0.7 to 0.81','Black arrows, one per logit: the true gradient (−0.1, +0.1, 0)','Blue: one try\'s estimate (−0.31, +0.62, −0.31); grey: the true gradient','Thin, by colour: the average estimate when door 1 (purple), 2 (orange) or 3 (green) is tried; black: their average'];
  const an=RD.anim({tab:TAB,card:'pg-f2k',ctl:'pg-f2n',n:steps.length,ms:5600,list:'sx-f2',label:'Step',draw:i=>{el.innerHTML=steps[i](Math.min(W(el),520));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw(),TAB)})();
(function(){const el=$('pg-f4');if(!el)return;const cap=$('pg-f4c');const dd=P.doors;
  const per=(arr)=>arr.map((v,i)=>({vals:v,color:DC[i],sw:2.5,lab:false}));
  const steps=[
    w=>doorsSVG(w,{sets:per(dd.expected_per_door),note:'no baseline: each door pushes itself up',aria:'Average estimate per door without a baseline'}),
    w=>doorsSVG(w,{sets:per(dd.expected_per_door_b),note:'baseline b = 0.7: door 1 down, door 2 up, door 3 nothing',aria:'Average estimate per door with baseline 0.7'}),
    w=>doorsSVG(w,{sets:per(dd.expected_per_door_b).map(s=>Object.assign(s,{op:.45,sw:2})).concat([{vals:dd.grad,color:'var(--ink)',sw:3.5}]),note:'average over doors: (−0.1, +0.1, 0), as before',aria:'The same average gradient'}),
    w=>doorsSVG(w,{sets:[{vals:dd.grad,color:'var(--ink)',sw:3.5}],note:'variance of one try: '+f2(dd.var_b0)+' without, '+f2(dd.var_bJ)+' with b = 0.7',aria:'Same mean, less variance'})];
  const caps=['Each column: one door\'s logit. Arrow colour: the door tried (1 purple, 2 orange, 3 green), its average update','The same, with the baseline 0.7 subtracted from every reward','Black: the average of the three, unchanged by the baseline','Variance of a single try: 1.01 without a baseline, 0.69 with it'];
  const an=RD.anim({tab:TAB,card:'pg-f4k',ctl:'pg-f4n',n:steps.length,ms:5600,list:'sx-f4',label:'Step',draw:i=>{el.innerHTML=steps[i](Math.min(W(el),520));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw(),TAB)})();

// ---- Fig 3: one episode of the random policy and its REINFORCE step (stepper) ----
(function(){const el=$('pg-f3');if(!el)return;const cap=$('pg-f3c');const ep=P.episode;
  const uni=cellPol([[.25,.25,.25,.25],[.25,.25,.25,.25],[.25,.25,.25,.25],[.25,.25,.25,.25]]),after=cellPol(ep['probs_after_0.1']);
  const walk=ep.cells.concat([ep.next[ep.next.length-1]]);
  const steps=[
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,pi:uni,agent:'e1',label:'The random policy; the walk starts in e1'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,walk:walk,walkUpto:1,label:'Step 0: a bump, still in e1'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,walk:walk,label:'The whole walk: e1, e1, d1, c1, goal'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,walk:walk,text:{e1:'7, 8',d1:'9',c1:'10'},label:'The return from each step'}),
    w=>D.grid(g6,{width:w,maxCell:MAXC,sides:true,pi:after,text:{b1:'L .45',d1:'L .45',c1:'D .48',e1:'L .36'},label:'The policy after one REINFORCE step'})];
  const caps=['Arrows: the random policy, 1/4 each. Dot: the agent in e1','Ring: a bump into the wall (reward −1)','Line: the walk, −1, −1, −1, then +10','Numbers: G at each step (e1 twice: 7 then 8)','Arrows: the policy after the step (α = 0.1); labels: the largest probability'];
  const an=RD.anim({tab:TAB,card:'pg-f3k',ctl:'pg-f3n',n:steps.length,ms:5600,list:'sx-f3',label:'Step',draw:i=>{el.innerHTML=steps[i](W(el));cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw(),TAB)})();
(function(){const el=$('pg-f3b');if(!el)return;const c=P.curves,dx=c.every;
  reg(()=>chart(el,{xr:[0,c.episodes],yr:[-12,8],xt:[0,500,1000,1500,2000],yt:[-10,-5,0,5],xlabel:'episodes',aria:'REINFORCE learning curves on the fog',legend:true,
    series:[{ys:c.rf_mean,band:[c.rf_p10,c.rf_p90],x0:0,dx,color:'var(--c1)',label:'α = 0.01 (mean)'},{ys:c.big_median,x0:0,dx,color:'var(--c2)',label:'α = 0.03 (median)'}],
    hl:[{y:6,label:'best: 6'},{y:-1,label:'best fixed: −1'}]}))})();

// ---- Fig 5: a TD error on the exact values, and three learners ----
(function(){const el=$('pg-f5a');if(!el)return;const V=new Array(g6.n).fill(0);for(const n in C6)V[C6[n]]=P.uniformV[n];
  reg(()=>{el.innerHTML=D.grid(g6,{width:W(el),maxCell:MAXC,sides:true,V,vDigits:1,hl:['a1','b1'],label:'Values V of the random policy (outlined: the move a1 right to b1)'})})})();
(function(){const el=$('pg-f5b');if(!el)return;const c=P.curves,dx=c.every,n=51;
  reg(()=>chart(el,{xr:[0,500],yr:[-12,8],xt:[0,100,200,300,400,500],yt:[-10,-5,0,5],xlabel:'episodes (the first 500 of 2,000)',aria:'Three learners on the fog',legend:true,
    series:[{ys:c.rf_mean.slice(0,n),x0:0,dx,color:'var(--c1)',label:'REINFORCE'},{ys:c.base_mean.slice(0,n),x0:0,dx,color:'var(--c5)',label:'with baseline',dash:'6 3'},{ys:c.ac_mean.slice(0,n),x0:0,dx,color:'var(--c2)',label:'actor-critic'}],
    hl:[{y:6,label:'best: 6'}]}))})();

// ---- Fig 6: GAE tables ----
(function(){const t1=$('pg-gae-t1'),t2=$('pg-gae-t2');if(!t1||!t2)return;const ep=P.episode;
  const row=(lam,v)=>'<tr><td>'+lam+'</td>'+v.map(x=>'<td class="n">'+f2(x)+'</td>').join('')+'</tr>';
  for(const l of ['0','0.5','0.95','1']){t1.insertAdjacentHTML('beforeend',row(l,ep.gae[l]));t2.insertAdjacentHTML('beforeend',row(l,ep.gae0[l]))}})();

// ---- Fig 7: the clipped objective, and PPO on the fog ----
(function(){const el=$('pg-f7a');if(!el)return;
  function panel(w,A,x0){const h=170,L=x0+30,Rw=w-36,Tp=14,B=28,X=r=>L+r/2*Rw,ymin=-1.3,ymax=1.3,Y=v=>Tp+(ymax-v)/(ymax-ymin)*(h-Tp-B);let b='';
    b+='<line x1="'+L+'" x2="'+(L+Rw)+'" y1="'+Y(0).toFixed(1)+'" y2="'+Y(0).toFixed(1)+'" stroke="var(--line)"/>';
    for(const r of [0,.8,1,1.2,2]){b+='<line x1="'+X(r).toFixed(1)+'" x2="'+X(r).toFixed(1)+'" y1="'+Tp+'" y2="'+(h-B)+'" stroke="var(--line)" stroke-dasharray="'+(r===.8||r===1.2?'3 3':'0')+'" opacity="'+(r===0||r===2?0:1)+'"/>'+T(X(r),h-B+14,String(r),{fill:'var(--mute)',fs:11})}
    b+=T(L+Rw/2,h-2,'ratio r',{fill:'var(--mute)',fs:11});
    const un=[],cl=[];for(let i=0;i<=100;i++){const r=i/50;un.push(X(r).toFixed(1)+' '+Y(r*A).toFixed(1));const c=Math.max(.8,Math.min(1.2,r));cl.push(X(r).toFixed(1)+' '+Y(Math.min(r*A,c*A)).toFixed(1))}
    b+='<path d="M'+un.join('L')+'" fill="none" stroke="var(--mute)" stroke-dasharray="5 4" stroke-width="1.5"/>';
    b+='<path d="M'+cl.join('L')+'" fill="none" stroke="var(--acc)" stroke-width="3"/>';
    b+=T(L+4,Tp+10,'Â = '+(A>0?'+':'')+mi(A),{a:'start',fs:12,w:600});
    if(A>0)b+='<circle cx="'+X(1.5).toFixed(1)+'" cy="'+Y(.72).toFixed(1)+'" r="4" fill="var(--acc)"/>'+T(X(1.5),Y(.72)-8,'0.72',{fs:11.5,w:600,halo:1});
    return b}
  reg(()=>{const w=Math.min(W(el),560),pw=w/2;el.innerHTML=svg(w,170,panel(pw,.6,0)+panel(pw,-.6,pw),'The clipped objective for a good and a bad move')})})();
(function(){const el=$('pg-f7b');if(!el)return;const p=P.ppo;
  reg(()=>chart(el,{xr:[0,150],yr:[-12,8],xt:[0,50,100,150],yt:[-10,-5,0,5],xlabel:'batches of 16 episodes',aria:'PPO on the fog',legend:true,
    series:[{ys:p.one_epoch,x0:0,dx:1,color:'var(--c1)',label:'1 epoch'},{ys:p.ten_unclipped,x0:0,dx:1,color:'var(--c2)',label:'10, unclipped',dash:'6 3'},{ys:p.ten_clipped,x0:0,dx:1,color:'var(--good)',label:'10, clipped'}],
    hl:[{y:6,label:'best: 6'},{y:-1,label:'−1'}]}))})();

// ---- generalised policy iteration, this lesson's version ----
(function(){const el=$('pg-gpi');if(!el)return;
  function draw(){const w=Math.min(420,W(el)),H=210,x0=14,x1=w-40,ym=H*.5,yt=H*.14,yb=H*.86;let b='';
    const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
    const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0)),Pp=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)Pp.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);
    b+='<line x1="'+x0+'" y1="'+yt+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c1)" stroke-width="2.5"/><line x1="'+x0+'" y1="'+yb+'" x2="'+x1+'" y2="'+ym+'" stroke="var(--c2)" stroke-width="2.5"/>';
    b+=T(x0,yt-6,'critic: V ≈ Vπ (TD errors)',{a:'start',fill:'var(--c1)',fs:12});
    b+=T(x0,yb+17,'actor: a gradient step on θ',{a:'start',fill:'var(--c2)',fs:12});
    for(let i=0;i<8;i++)b+=arrow(Pp[i][0],Pp[i][1],Pp[i+1][0],Pp[i+1][1],i%2===0?'var(--c1)':'var(--c2)',2);
    b+='<circle cx="'+Pp[0][0]+'" cy="'+Pp[0][1]+'" r="5" fill="var(--ink)"/><circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>'+T(x1+26,ym+24,'V*, π*',{a:'end',fill:'var(--acc)',fs:13,w:700});
    el.innerHTML=svg(w,H,b,'Generalised policy iteration: a critic evaluates, an actor improves by gradient steps')}
  reg(draw)})();
})();
