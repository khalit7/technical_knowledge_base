// ---- Lesson 8 (Reading tab): the figures. The room and routes are drawn by the course's world (RLW engine, RLWD drawings; ../../src/world);
// the bridge's numbers come from window.L8 (40_js_l8_0data.js, written from src/l8_numbers.json), the real answers from window.LLD (23_js_data.js).
// Every call passes the tab 't-read' explicitly, because 21_js_rd_common.js sets the default tab of the older scripts to the Advanced tab. ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD||!window.L8)return;
const R=RLW,D=RLWD,P=L8,$=id=>document.getElementById(id),TAB='t-read';
const W=el=>RD.width(el),mi=s=>String(s).replace(/-/g,'−');
const fx=(v,d)=>mi((+v).toFixed(d===undefined?2:d));
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'" font-weight="'+(o.w||400)+'"'+(o.halo?' class="halo"':'')+'>'+s+'</text>'};
const svg=(w,h,b,l)=>'<svg class="rlwd" viewBox="0 0 '+w.toFixed(0)+' '+h.toFixed(0)+'" width="'+w.toFixed(0)+'" height="'+h.toFixed(0)+'" role="img" aria-label="'+esc(l)+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const rect=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.rx===undefined?3:o.rx)+'" fill="'+(o.fill||'none')+'"'+(o.op!==undefined?' fill-opacity="'+o.op+'"':'')+(o.stroke?' stroke="'+o.stroke+'" stroke-width="'+(o.sw||1.5)+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.w||1.5)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
function arrow(x1,y1,x2,y2,col,sw){const a=Math.atan2(y2-y1,x2-x1),h=8;
  return line(x1,y1,x2-Math.cos(a)*h*.7,y2-Math.sin(a)*h*.7,col,{w:sw||2})+'<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+(x2-h*Math.cos(a-.45)).toFixed(1)+' '+(y2-h*Math.sin(a-.45)).toFixed(1)+'L'+(x2-h*Math.cos(a+.45)).toFixed(1)+' '+(y2-h*Math.sin(a+.45)).toFixed(1)+'Z" fill="'+col+'"/>'}
const reg=f=>{RD.onRender(f,TAB);RD.onResize(f,TAB);f()};

// ---- a line chart: series [{ys, x0, dx, color, dash, w, band:[lo,hi], label}], ranges, ticks; bars [{x0,x1,y,color}] on a right axis 0..1 ----
function chart(el,o){const w=Math.min(W(el),620),L=40,Rm=o.right?40:16,B=34;
  let rows=1;if(o.legend){let x=L;for(const s of o.series.concat(o.legendExtra||[])){if(!s.label)continue;const lw=26+s.label.length*6.2+10;if(x+lw>w-4){x=L;rows++}x+=lw}}
  const Tp=o.legend?12+rows*15+8:12,h=Math.max(210,Math.min(290,w*.58))+(rows-1)*15;
  const X=x=>L+(x-o.xr[0])/(o.xr[1]-o.xr[0])*(w-L-Rm),Y=y=>Tp+(o.yr[1]-Math.max(o.yr[0],Math.min(o.yr[1],y)))/(o.yr[1]-o.yr[0])*(h-Tp-B);let b='';
  for(const t of o.yt){b+=line(L,Y(t),w-Rm,Y(t),'var(--line)',{w:1})+T(L-5,Y(t)+4,o.yfmt?o.yfmt(t):mi(t),{a:'end',fill:'var(--mute)',fs:11})}
  if(o.right)for(const t of [0,.5,1])b+=T(w-Rm+5,Y(t)+4,Math.round(t*100)+'%',{a:'start',fill:'var(--c5)',fs:11});
  for(const t of o.xt)b+=T(X(t),h-B+15,String(t),{fill:'var(--mute)',fs:11});
  b+=T((L+w-Rm)/2,h-4,o.xlabel,{fill:'var(--mute)',fs:11.5});
  for(const br of o.bars||[])b+=rect(X(br.x0)+1,Y(br.y),X(br.x1)-X(br.x0)-2,Y(0)-Y(br.y),{fill:br.color,op:.28,rx:1});
  for(const s of o.series){const pt=(v,i)=>X(s.x0+i*s.dx).toFixed(1)+' '+Y(v).toFixed(1);
    if(s.band){const lo=s.band[0],hi=s.band[1];b+='<path d="M'+hi.map(pt).join('L')+'L'+lo.map(pt).reverse().join('L')+'Z" fill="'+s.color+'" fill-opacity=".16"/>'}
    b+='<path d="M'+s.ys.map(pt).join('L')+'" fill="none" stroke="'+s.color+'" stroke-width="'+(s.w||2.2)+'"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' stroke-linejoin="round"/>'}
  if(o.legend){let x=L,y=12;for(const s of o.series.concat(o.legendExtra||[])){if(!s.label)continue;const lw=26+s.label.length*6.2+10;if(x+lw>w-4){x=L;y+=15}
    b+=(s.box?rect(x,y-6,18,9,{fill:s.color,op:.35,rx:1}):'<line x1="'+x+'" x2="'+(x+18)+'" y1="'+y+'" y2="'+y+'" stroke="'+s.color+'" stroke-width="3"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+'/>')+T(x+22,y+4,s.label,{a:'start',fs:11.5});x+=lw}}
  for(const p of o.pts||[])b+='<circle cx="'+X(p.x).toFixed(1)+'" cy="'+Y(p.y).toFixed(1)+'" r="3.5" fill="'+(p.color||'var(--acc)')+'"/>'+(p.label?T(X(p.x)+(p.dx||0),Y(p.y)+(p.dy||-8),p.label,{fs:11.5,w:600,halo:1,a:p.a||'middle'}):'');
  el.innerHTML=svg(w,h,b,o.aria)}

// ---- Fig 1: an answer as an episode (stepper), on the bridge ----
(function(){const el=$('l8-f1'),tb=$('l8-f1t');if(!el||!$('l8-f1n'))return;
  const toks=['R','R','R','D','D','D','END'],pr={U:.1,D:.3,L:.1,R:.3,END:.2},upto=[0,1,3,6,7,7];let i=0;
  function table(k,last){if(k===0){tb.innerHTML='<table class="l8-pt"><tr><th>token</th><th>U</th><th>D</th><th>L</th><th>R</th><th>END</th></tr><tr><td>probability</td><td>0.1</td><td>0.3</td><td>0.1</td><td>0.3</td><td>0.2</td></tr></table>';return}
    let h='<table class="l8-pt"><tr><th>step</th>';for(let j=0;j<7;j++)h+='<th>'+(j+1)+'</th>';h+='<th>sum</th></tr><tr><td>token</td>';
    for(let j=0;j<7;j++)h+='<td'+(j<k?'':' style="opacity:.3"')+'>'+(j<k?toks[j]:'·')+'</td>';h+='<td></td></tr><tr><td>π</td>';
    for(let j=0;j<7;j++)h+='<td>'+(j<k?pr[toks[j]]:'')+'</td>';h+='<td></td></tr><tr><td>ln π</td>';let s=0;
    for(let j=0;j<7;j++){if(j<k)s+=Math.log(pr[toks[j]]);h+='<td>'+(j<k?fx(Math.log(pr[toks[j]]),3):'')+'</td>'}
    h+='<td><b>'+fx(s,3)+'</b></td></tr>';
    if(last)h+='<tr><td>return</td>'+toks.map(()=>'<td><b>1</b></td>').join('')+'<td></td></tr>';
    tb.innerHTML=h+'</table>'}
  function draw(){const w=W(el);el.innerHTML=D.route({width:Math.min(w,460),tokens:toks,upto:upto[i],maxCell:60});table(upto[i],i===5)}
  RD.anim({card:'l8-f1k',ctl:'l8-f1n',n:6,ms:4600,list:'sx-f1',tab:TAB,draw:k=>{i=k;draw()}});
  RD.onResize(draw,TAB)})();

// ---- Fig 2: the reward model's 16 scores on problem 3 ----
(function(){const el=$('l8-f2');if(!el||!window.LLD)return;const g=LLD.groups.find(x=>+x.pid===3);if(!g)return;
  function draw(){const w=Math.min(W(el),600),h=170,L=22,Rm=22,lo=-4,hi=10,X=v=>L+(v-lo)/(hi-lo)*(w-L-Rm);let b='';const y0=92;
    b+=line(L,y0,w-Rm,y0,'var(--line)',{w:1.5});for(let t=-4;t<=10;t+=2)b+=line(X(t),y0-4,X(t),y0+4,'var(--mute)',{w:1})+T(X(t),y0+19,mi(t),{fill:'var(--mute)',fs:11});
    b+=T((L+w-Rm)/2,y0+36,'reward-model score',{fill:'var(--mute)',fs:11.5});
    const ord=g.rm.map((v,j)=>j).sort((a,c)=>g.rm[a]-g.rm[c]),lane={};let lastX=[-99,-99,-99];
    for(const j of ord){const x=X(g.rm[j]);let k=0;while(k<2&&x-lastX[k]<11)k++;lastX[k]=x;lane[j]=k}
    for(const j of ord){const x=X(g.rm[j]),y=y0-12-lane[j]*13,ok=g.r[j]===1;
      b+='<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="5.5" fill="'+(ok?'var(--good)':'var(--card)')+'" stroke="'+(ok?'var(--good)':'var(--ink)')+'" stroke-width="1.6"/>'}
    const mark=(j,lab,up)=>{const x=X(g.rm[j]),y=y0-12-lane[j]*13,tw=lab.length*6.6,a=x+tw/2>w-2?'end':x-tw/2<2?'start':'middle',tx=a==='end'?Math.min(x+8,w-2):a==='start'?Math.max(x-8,2):x;return line(x,y-7,x,up,'var(--acc)',{w:1.2})+T(tx,up-5,lab,{fs:12,w:600,fill:'var(--acc)',halo:1,a})};
    b+=mark(0,'answer 1 (right): '+fx(g.rm[0]),26)+mark(6,'answer 7 (wrong): '+fx(g.rm[6]),48);
    b+=T(w-Rm,h-8,'σ('+fx(g.rm[0])+' − '+fx(g.rm[6])+') = '+fx(1/(1+Math.exp(-(g.rm[0]-g.rm[6]))))+'',{a:'end',fs:12});
    b+='<circle cx="'+(L+6)+'" cy="'+(h-12)+'" r="5" fill="var(--good)"/>'+T(L+15,h-8,'correct',{a:'start',fs:11.5})+'<circle cx="'+(L+80)+'" cy="'+(h-12)+'" r="5" fill="var(--card)" stroke="var(--ink)" stroke-width="1.5"/>'+T(L+89,h-8,'wrong',{a:'start',fs:11.5});
    el.innerHTML=svg(w,h,b,'The reward model scores of the 16 answers to problem 3, correct and wrong mixed')}
  reg(draw)})();

// ---- Fig 3a: the four networks of RLHF ----
(function(){const el=$('l8-f3a');if(!el)return;
  function draw(){const w=Math.min(W(el),560),narrow=w<430,h=narrow?300:250;let b='';
    const bw=narrow?(w-48)/2:(w-40)/3,bh=54;
    const box=(x,y,t1,t2,trained)=>rect(x,y,bw,bh,{fill:trained?'color-mix(in srgb,var(--c1) 14%,var(--card))':'var(--soft)',stroke:trained?'var(--c1)':'var(--mute)',dash:trained?'':'4 3',rx:8})+T(x+bw/2,y+22,t1,{fs:12.5,w:700})+T(x+bw/2,y+40,t2,{fs:11.5,fill:'var(--mute)'});
    let pol,ans,ref,rmx,cri,upd;
    if(!narrow){pol=[14,14];ans=[w/2-bw/2,14];rmx=[w-14-bw,14];ref=[w/2-bw/2,108];cri=[14,108];upd=[w-14-bw,108]}
    else{pol=[10,10];ans=[w-10-bw,10];rmx=[w-10-bw,96];ref=[10,96];cri=[10,182];upd=[w-10-bw,182]}
    b+=box(pol[0],pol[1],'policy π_θ','trained','t'.length)+box(ref[0],ref[1],'reference π_ref','frozen',0)+box(rmx[0],rmx[1],'reward model r_φ','frozen',0)+box(cri[0],cri[1],'critic V_ψ','trained',1);
    b+=rect(ans[0],ans[1],bw,bh,{fill:'none',stroke:'var(--ink)',rx:8})+T(ans[0]+bw/2,ans[1]+22,'answer y',{fs:12.5,w:700})+T(ans[0]+bw/2,ans[1]+40,'tokens y₁ ... y_T',{fs:11.5,fill:'var(--mute)'});
    b+=rect(upd[0],upd[1],bw,bh,{fill:'color-mix(in srgb,var(--acc) 10%,var(--card))',stroke:'var(--acc)',rx:8})+T(upd[0]+bw/2,upd[1]+22,'PPO update',{fs:12.5,w:700,fill:'var(--acc)'})+T(upd[0]+bw/2,upd[1]+40,'policy and critic',{fs:11.5,fill:'var(--mute)'});
    const c=(p,dx,dy)=>[p[0]+bw*dx,p[1]+bh*dy];
    if(!narrow){b+=arrow(...c(pol,1,.5),...c(ans,0,.5),'var(--ink)')+arrow(...c(ans,1,.5),...c(rmx,0,.5),'var(--ink)')+arrow(...c(ans,.5,1),...c(ref,.5,0),'var(--ink)')+arrow(...c(ans,.25,1),...c(cri,.8,0),'var(--ink)')+arrow(...c(rmx,.5,1),...c(upd,.5,0),'var(--c5)')+arrow(...c(ref,1,.5),...c(upd,0,.5),'var(--c5)');
      b+=T(w/2,h-50,'scores at the end (r_φ), log-ratios per token (π_ref) and values per prefix (V_ψ)',{fs:11.5,fill:'var(--mute)'})+T(w/2,h-32,'give each token its reward and advantage; PPO moves the two trained networks',{fs:11.5,fill:'var(--mute)'})+T(w/2,h-12,'solid: trained     dashed: frozen',{fs:11.5,fill:'var(--mute)'})}
    else{const gx=w/2;b+=arrow(...c(pol,1,.5),...c(ans,0,.5),'var(--ink)')+arrow(...c(ans,.5,1),...c(rmx,.5,0),'var(--ink)')+line(gx,c(ans,0,.5)[1],gx,c(cri,1,.5)[1],'var(--ink)',{w:2})+line(c(ans,0,.5)[0],c(ans,0,.5)[1]+12,gx,c(ans,0,.5)[1]+12,'var(--ink)',{w:2})+arrow(gx,c(ref,1,.5)[1],...c(ref,1,.5),'var(--ink)')+arrow(gx,c(cri,1,.5)[1],...c(cri,1,.5),'var(--ink)')+arrow(...c(rmx,.5,1),...c(upd,.5,0),'var(--c5)');
      b+=T(w/2,h-14,'solid: trained     dashed: frozen',{fs:11.5,fill:'var(--mute)'})}
    el.innerHTML=svg(w,h,b.replace(/π_θ/g,'π<tspan baseline-shift="sub" font-size="9">θ</tspan>').replace(/π_ref/g,'π<tspan baseline-shift="sub" font-size="9">ref</tspan>').replace(/r_φ/g,'r<tspan baseline-shift="sub" font-size="9">φ</tspan>').replace(/V_ψ/g,'V<tspan baseline-shift="sub" font-size="9">ψ</tspan>').replace(/y_T/g,'y<tspan baseline-shift="sub" font-size="9">T</tspan>'),'The four networks of RLHF: policy and critic trained, reference and reward model frozen')}
  reg(draw)})();

// ---- Fig 3b: the per-token KL penalty on the bridge ----
(function(){const el=$('l8-f3b');if(!el)return;const K=P.kl,n=K.tokens.length;
  function draw(){const w=Math.min(W(el),600),L=70,Rm=10,cw=(w-L-Rm)/n,h=316;let b='';
    const y1=18,h1=70,y2=y1+h1+40,h2=50,y3=y2+h2+34,h3=60;
    b+=T(4,y1+10,'probability',{a:'start',fs:11,fill:'var(--mute)'})+T(4,y2+8,'penalty',{a:'start',fs:11,fill:'var(--mute)'})+T(4,y3+8,'return',{a:'start',fs:11,fill:'var(--mute)'});
    for(let j=0;j<n;j++){const x=L+j*cw,bw=Math.min(16,cw*.3),p=K.p[j],q=K.p_ref[j];
      b+=rect(x+cw/2-bw-1,y1+h1*(1-p),bw,h1*p,{fill:'var(--c1)',rx:1})+rect(x+cw/2+1,y1+h1*(1-q),bw,h1*q,{fill:'var(--c1)',op:.3,rx:1});
      b+=T(x+cw/2,y1+h1+16,'<tspan font-family="ui-monospace,Menlo,monospace" font-weight="600">'+(K.tokens[j]==='END'&&cw<40?'E':K.tokens[j])+'</tspan>',{fs:12});
      const pen=K.penalty[j],ph=Math.abs(pen)/0.12*h2;b+=rect(x+cw/2-bw/2,y2,bw,ph,{fill:'var(--bad)',op:.75,rx:1})+(cw>=44?T(x+cw/2,y2+ph+12,fx(pen,3),{fs:11,fill:'var(--mute)'}):'')}
    b+=line(L,y1+h1,w-Rm,y1+h1,'var(--line)',{w:1})+line(L,y2,w-Rm,y2,'var(--line)',{w:1});
    const Yr=v=>y3+h3*(1-v),pts=K.returns.map((v,j)=>(L+j*cw+cw/2).toFixed(1)+' '+Yr(v).toFixed(1));
    b+=line(L,Yr(1),w-Rm,Yr(1),'var(--mute)',{w:1,dash:'4 3'})+T(w-Rm,Yr(1)-4,'1 (the checker, at the end)',{a:'end',fs:11,fill:'var(--mute)'})+line(L,Yr(0),w-Rm,Yr(0),'var(--line)',{w:1})+T(L-4,Yr(0)+4,'0',{a:'end',fs:11,fill:'var(--mute)'});
    b+='<path d="M'+pts.join('L')+'" fill="none" stroke="var(--acc)" stroke-width="2.2"/>';
    K.returns.forEach((v,j)=>{b+='<circle cx="'+(L+j*cw+cw/2).toFixed(1)+'" cy="'+Yr(v).toFixed(1)+'" r="3" fill="var(--acc)"/>'});
    // the critic: the exact value V(s_t) of each prefix (dashed), and the advantage G_t − V(s_t) per token
    const vp=K.values.map((v,j)=>(L+j*cw+cw/2).toFixed(1)+' '+Yr(v).toFixed(1));
    b+='<path d="M'+vp.join('L')+'" fill="none" stroke="var(--c2)" stroke-width="2" stroke-dasharray="5 3"/>';
    K.values.forEach((v,j)=>{b+='<circle cx="'+(L+j*cw+cw/2).toFixed(1)+'" cy="'+Yr(v).toFixed(1)+'" r="2.6" fill="var(--c2)"/>'});
    b+=T(4,y3+22,'G (solid)',{a:'start',fs:10.5,fill:'var(--acc)'})+T(4,y3+36,'V (dashed)',{a:'start',fs:10.5,fill:'var(--c2)'});
    const ya=y3+h3+26;b+=T(4,ya,'Â = G − V',{a:'start',fs:11,fill:'var(--mute)'});
    K.adv.forEach((v,j)=>{b+=T(L+j*cw+cw/2,ya,fx(v,2),{fs:cw<40?10:11.5,w:600})});
    el.innerHTML=svg(w,h,b,'Per-token probabilities, penalties and returns of the route D R D R D D R END')}
  reg(draw)})();

// ---- Fig 4: GRPO on the world's group of 4 (stepper) ----
(function(){const el=$('l8-f4'),cap=$('l8-f4c');if(!el||!$('l8-f4n'))return;const g1=R.stage1(),G=P.group;let i=0;
  const caps=['Four routes sampled for one prompt; each map shows the walk from a1.','The checker: 1 if the walk stops on d4.','The group mean, 0.25, is the baseline.','The spread: standard deviation 0.433.','Advantages: (reward − 0.25) / 0.433.','The first token\'s probabilities, before (light) and after (dark) one step.'];
  function draw(){const w=Math.min(W(el),560),cols=w<380?2:4,mw=Math.floor((w-(cols-1)*8)/cols);let h='<div style="display:grid;grid-template-columns:repeat('+cols+',minmax(0,1fr));gap:8px">';
    for(let j=0;j<4;j++){const rw=G.rewards[j],toks=G.routes[j].split(' ');
      h+='<div style="text-align:center">'+D.grid(g1,{width:mw,maxCell:Math.floor(mw/4.3),walk:G.cells[j],names:false,coords:false,label:'Route '+(j+1)+': '+G.routes[j]})+
        '<div style="font:600 11.5px ui-monospace,Menlo,monospace;margin:3px 0;line-height:1.35;word-break:break-word">'+toks.join(' ')+'</div>'+
        (i>=1?'<div style="font-size:12.5px">reward <b>'+rw+'</b></div>':'')+(i>=4?'<div style="font-size:12.5px;color:'+(P.adv[j]>0?'var(--good)':'var(--bad)')+'"><b>Â = '+(P.adv[j]>0?'+':'')+fx(P.adv[j],3)+'</b></div>':'')+'</div>'}
    h+='</div>';
    // the bar strip: rewards and mean (2,3,4), or the first token's probabilities (5)
    const bw=Math.min(w,460),bh=130;let b='';
    if(i>=2&&i<=4){const L=30,X=j=>L+j*(bw-L)/4+(bw-L)/8,Y=v=>14+(1-v)*86;b+=line(L,Y(0),bw,Y(0),'var(--line)',{w:1})+T(L-4,Y(0)+4,'0',{a:'end',fs:11,fill:'var(--mute)'})+T(L-4,Y(1)+4,'1',{a:'end',fs:11,fill:'var(--mute)'});
      for(let j=0;j<4;j++){b+=rect(X(j)-12,Y(G.rewards[j]),24,Y(0)-Y(G.rewards[j]),{fill:'var(--c1)',op:.6,rx:2});b+=T(X(j),Y(0)+15,'route '+(j+1),{fs:11,fill:'var(--mute)'})}
      b+=line(L,Y(.25),bw,Y(.25),'var(--acc)',{w:2,dash:'5 3'})+T(bw-2,Y(.25)-5,'mean 0.25',{a:'end',fs:12,w:600,fill:'var(--acc)',halo:1});
      if(i>=3)b+=rect(L,Y(.25+.433),bw-L,Y(.25-.433>0?.25-.433:0)-Y(.25+.433),{fill:'var(--acc)',op:.08,rx:0})+T(L+4,Y(.683)+12,'± one standard deviation (0.433)',{a:'start',fs:11,fill:'var(--acc)'});
      el.innerHTML=h+'<div style="margin-top:8px">'+svg(bw,bh,b,'The group rewards and their mean')+'</div>'}
    else if(i===5){const L=30,names=['U','D','L','R','END'],X=j=>L+j*(bw-L)/5+(bw-L)/10,Y=v=>12+(0.45-v)/0.45*96;
      b+=line(L,Y(0),bw,Y(0),'var(--line)',{w:1});for(const t of [0,.2,.4])b+=T(L-4,Y(t)+4,String(t),{a:'end',fs:11,fill:'var(--mute)'});
      for(let j=0;j<5;j++){const a=P.first_before[j],c=P.first_after[j];b+=rect(X(j)-15,Y(a),13,Y(0)-Y(a),{fill:'var(--c1)',op:.3,rx:1})+rect(X(j)+2,Y(c),13,Y(0)-Y(c),{fill:'var(--c1)',rx:1,cls:'rd-new'});
        b+=T(X(j),Y(0)+14,'<tspan font-family="ui-monospace,Menlo,monospace" font-weight="600">'+names[j]+'</tspan>',{fs:12})+T(X(j)+8,Y(c)-4,fx(c,2),{fs:11,fill:'var(--ink)'})}
      el.innerHTML=h+'<div style="margin-top:8px">'+svg(bw,bh,b,'First-token probabilities before and after one GRPO step')+'</div>'}
    else el.innerHTML=h;
    cap.textContent=caps[i]}
  RD.anim({card:'l8-f4k',ctl:'l8-f4n',n:6,ms:5200,list:'sx-f4',tab:TAB,draw:k=>{i=k;draw()}});
  RD.onResize(draw,TAB)})();

// ---- Fig 5: GRPO training on the bridge ----
(function(){const el=$('l8-f5');if(!el)return;const t=P.train;
  function draw(){const ys=t.succ,se=t.se,bars=t.uniform_blocks20.map((v,j)=>({x0:j*20,x1:j*20+20,y:v,color:'var(--c5)'}));
    chart(el,{xr:[0,200],yr:[0,1],yt:[0,.25,.5,.75,1],xt:[0,50,100,150,200],xlabel:'GRPO steps (one group of 8 routes each)',aria:'GRPO training curve on the bridge',right:true,legend:true,
      series:[{ys,x0:0,dx:1,color:'var(--c1)',band:[ys.map((v,j)=>v-se[j]),ys.map((v,j)=>v+se[j])],label:'success (left axis)'}],
      legendExtra:[{label:'groups all equal (right axis)',color:'var(--c5)',box:true}],bars,
      pts:[{x:0,y:ys[0],label:'0.044',dy:-8,a:'start',dx:4},{x:50,y:ys[50],label:fx(ys[50],3),dy:-8},{x:100,y:ys[100],label:fx(ys[100],3),dx:-6,a:'end'},{x:200,y:ys[200],label:fx(ys[200],3),dy:16,a:'end'}]})}
  reg(draw)})();

// ---- Fig 6: three checkers ----
(function(){const el=$('l8-f6');if(!el)return;
  function draw(){const w=Math.min(W(el),520),rows=[['strict (boxed)',37],['last number',43],['lenient (anywhere)',66]],L=w<380?112:130,h=112;let b='';
    rows.forEach((r,j)=>{const y=10+j*32,bw=(w-L-40)*r[1]/160;b+=T(L-8,y+16,r[0],{a:'end',fs:12})+rect(L,y+2,bw,20,{fill:j===2?'var(--bad)':'var(--c1)',op:.7,rx:2})+T(L+bw+6,y+17,String(r[1]),{a:'start',fs:12,w:600})});
    b+=T(L,h-4,'answers passed, out of 160',{a:'start',fs:11,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,b,'Three checkers pass 37, 43 and 66 of the same 160 answers')}
  reg(draw)})();

// ---- Fig 7: R1-Zero and R1 ----
(function(){const el=$('l8-f7');if(!el)return;
  function draw(){const w=Math.min(W(el),600),narrow=w<470;let b='';
    const st=(x,y,bw,t1,t2,kind)=>{const col=kind==='rl'?'var(--c1)':kind==='sft'?'var(--c4)':kind==='base'?'var(--mute)':'var(--c5)';
      return rect(x,y,bw,46,{fill:'color-mix(in srgb,'+col+' 14%,var(--card))',stroke:col,rx:7})+T(x+bw/2,y+19,t1,{fs:12,w:700})+T(x+bw/2,y+36,t2,{fs:11,fill:'var(--mute)'})};
    if(!narrow){const bw=(w-20-4*14)/5,x=k=>10+k*(bw+14);
      b+=T(10,14,'R1-Zero',{a:'start',fs:12.5,w:700});b+=st(x(0),22,bw,'V3-Base','pretrained','base')+arrow(x(0)+bw+1,45,x(1)-2,45,'var(--ink)')+st(x(1),22,bw*3+28,'GRPO, rule rewards','accuracy + format, 10,400 steps','rl')+arrow(x(3)+bw+1,45,x(4)-2,45,'var(--ink)')+st(x(4),22,bw,'R1-Zero','AIME 77.9%','out');
      b+=T(10,98,'R1',{a:'start',fs:12.5,w:700});const y=106;
      b+=st(x(0),y,bw,'(1) cold start','SFT, thousands','sft')+arrow(x(0)+bw+1,y+23,x(1)-2,y+23,'var(--ink)')+st(x(1),y,bw,'(2) RL','+ language','rl')+arrow(x(1)+bw+1,y+23,x(2)-2,y+23,'var(--ink)')+st(x(2),y,bw,'(3) rejection','800K, SFT','sft')+arrow(x(2)+bw+1,y+23,x(3)-2,y+23,'var(--ink)')+st(x(3),y,bw,'(4) RL, all','RMs last 400','rl')+arrow(x(3)+bw+1,y+23,x(4)-2,y+23,'var(--ink)')+st(x(4),y,bw,'R1','readable','out');
      b+=line(x(2)+bw/2,y+47,x(2)+bw/2,y+80,'var(--c4)',{w:1.5,dash:'4 3'})+arrow(x(2)+bw/2,y+80,x(3)+bw*.2,y+80,'var(--c4)')+st(x(3),y+58,bw*2+14,'smaller models: SFT on the 800K','Qwen2.5-32B: AIME 72.6%','sft');
      el.innerHTML=svg(w,y+112,b,'R1-Zero and R1 pipelines')}
    else{const bw=w-20;let y=0;const add=(t1,t2,k)=>{b+=st(10,y,bw,t1,t2,k);y+=46;b+=arrow(w/2,y+1,w/2,y+13,'var(--ink)');y+=14};
      b+=T(10,12,'R1-Zero',{a:'start',fs:12.5,w:700});y=18;add('V3-Base','pretrained','base');b+=st(10,y,bw,'GRPO, rule rewards: R1-Zero','accuracy + format; AIME 77.9%','rl');y+=64;
      b+=T(10,y,'R1',{a:'start',fs:12.5,w:700});y+=8;add('(1) cold start','SFT on thousands of long answers','sft');add('(2) reasoning RL','+ language consistency','rl');add('(3) rejection sampling','800K samples, SFT of a fresh base','sft');add('(4) RL for all prompts','reward models only in the last 400 steps','rl');
      b+=st(10,y,bw,'R1 (and SFT of smaller models on the 800K)','Qwen2.5-32B: AIME 72.6%','out');y+=50;
      el.innerHTML=svg(w,y,b,'R1-Zero and R1 pipelines')}}
  reg(draw)})();

// ---- Fig 8: reward hacking with the lenient checker ----
(function(){const el=$('l8-f8');if(!el)return;const le=P.lenient,t=P.train;
  function draw(){const band=(m,s)=>[m.map((v,j)=>v-s[j]),m.map((v,j)=>v+s[j])];
    chart(el,{xr:[0,200],yr:[0,1],yt:[0,.25,.5,.75,1],xt:[0,50,100,150,200],xlabel:'GRPO steps (groups of 8)',aria:'Reward hacking on the bridge',legend:true,
      series:[{ys:le.checker,x0:0,dx:1,color:'var(--c2)',band:band(le.checker,le.checker_se),label:'lenient checker\'s reward'},
              {ys:le.true,x0:0,dx:1,color:'var(--c2)',dash:'6 4',band:band(le.true,le.true_se),label:'its true success'},
              {ys:t.succ,x0:0,dx:1,color:'var(--c1)',band:band(t.succ,t.se),label:'trained with the strict checker'}],
      pts:[{x:200,y:le.checker[200],label:fx(le.checker[200],3),a:'end',dy:-8,color:'var(--c2)'},{x:200,y:le.true[200],label:fx(le.true[200],3),a:'end',dy:16,color:'var(--c2)'},{x:200,y:t.succ[200],label:fx(t.succ[200],3),a:'end',dy:18,dx:-36,color:'var(--c1)'}]})}
  reg(draw)})();

// ---- the course's recurring picture: generalised policy iteration ----
(function(){const el=$('l8-gpi');if(!el)return;
  function draw(){const w=Math.min(420,W(el)),H=210,x0=14,x1=w-40,ym=H*.5,yt=H*.14,yb=H*.86;let b='';
    const up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0);
    const xs=[0,.13,.29,.44,.58,.7,.8,.88,.95].map(f=>x0+f*(x1-x0)),Pp=[[x0+10,ym+(yb-ym)*.25]];for(let i=1;i<xs.length;i++)Pp.push([xs[i],i%2?up(xs[i]):lo(xs[i])]);
    b+=line(x0,yt,x1,ym,'var(--c1)',{w:2.5})+line(x0,yb,x1,ym,'var(--c2)',{w:2.5});
    b+=T(x0,yt-6,'evaluate: a critic, or the group\'s mean',{a:'start',fill:'var(--c1)',fs:12});
    b+=T(x0,yb+17,'improve: a clipped policy-gradient step',{a:'start',fill:'var(--c2)',fs:12});
    for(let i=0;i<8;i++)b+=arrow(Pp[i][0],Pp[i][1],Pp[i+1][0],Pp[i+1][1],i%2===0?'var(--c1)':'var(--c2)',2);
    b+='<circle cx="'+Pp[0][0]+'" cy="'+Pp[0][1]+'" r="5" fill="var(--ink)"/><circle cx="'+x1+'" cy="'+ym+'" r="7" fill="var(--acc)"/>';
    el.innerHTML=svg(w,H,b,'Generalised policy iteration in this lesson: a critic or the group mean evaluates; a clipped gradient step improves')}
  reg(draw)})();
})();
