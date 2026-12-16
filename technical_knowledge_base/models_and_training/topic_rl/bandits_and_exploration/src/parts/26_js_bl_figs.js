// ---- Lesson 1 (Reading tab): the figures on the doors, drawn with the course's world (RLW engine, RLWD drawings; ../../src/world).
// Single runs are recomputed here by the engine from the canonical seeds; the 2,000-run curves come from window.BLD (26_js_bl_0data.js, written by src/lesson_numbers.mjs).
(function(){
if(!window.RLW||!window.RLWD||!window.RD)return;
const R=RLW,D=RLWD,$=id=>document.getElementById(id),M=R.DOORS;
const COL=['var(--c2)','var(--c3)','var(--c4)'];           // door 1, 2, 3
const n2=v=>RD.n(v,2),W=el=>RD.width(el);
const run=(st,r,o)=>R.banditRun(M,1000,st,R.rng(R.hs(1,1,r)),R.rng(R.hs(1,2,r)),Object.assign({keep:true},o||{}));
const cnt=(x,t)=>{const N=[0,0,0];for(let i=0;i<t;i++)N[x.a[i]]++;return N};
const Qat=(x,t)=>t>0?x.history[t-1]:[0,0,0];               // estimates after t steps
const g18=run('greedy',18),e7=run('eps',7),u18=run('ucb',18);
const d1=[];for(let t=0;t<1000&&d1.length<5;t++)if(g18.a[t]===0)d1.push(g18.r[t]);
const inc=[0],a01=[0];d1.forEach((r,i)=>{inc.push(inc[i]+(r-inc[i])/(i+1));a01.push(a01[i]+0.1*(r-a01[i]))});
const ucbAt=t=>{const Q=Qat(u18,t-1),N=cnt(u18,t-1),lt=Math.log(t);return{t,Q,N,bonus:N.map(n=>n?2*Math.sqrt(lt/n):null),score:N.map((n,a)=>n?Q[a]+2*Math.sqrt(lt/n):null),pick:u18.a[t-1],paid:u18.r[t-1]}};
window.BLX={g18,e7,u18,d1,inc,a01,ucbAt};                  // for src/check_lesson.mjs
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,c,sw,da)=>'<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+c+'" stroke-width="'+(sw||1)+'"'+(da?' stroke-dasharray="'+da+'"':'')+'/>';
const C=(x,y,r,f,s,cls)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="2"':'')+(cls?' class="'+cls+'"':'')+'/>';
function arrow(x1,y,x2,c){const s=x2>x1?1:-1,h=7;if(Math.abs(x2-x1)<h+2)return '';return L(x1,y,x2-s*h*.8,y,c,2.5)+'<path d="M'+x2.toFixed(1)+' '+y.toFixed(1)+'L'+(x2-s*h).toFixed(1)+' '+(y-4.5).toFixed(1)+'L'+(x2-s*h).toFixed(1)+' '+(y+4.5).toFixed(1)+'Z" fill="'+c+'"/>'}

// ---- Fig 1: the doors and their payout curves (static) ----
(function(){const el=$('bl-f1'),ed=$('bl-f1d');if(!el)return;
  function draw(){const w=W(el);if(ed)ed.innerHTML=D.doors({width:Math.min(w,360),label:'The three doors in a1'});
    const h=Math.round(Math.min(230,Math.max(190,w*.42))),pl=12,pr=12,pt=34,pb=34,x0=-2.4,x1=4,X=v=>pl+(v-x0)/(x1-x0)*(w-pl-pr),pk=.3989,Y=v=>h-pb-v/pk*(h-pb-pt);
    let b=L(pl,h-pb,w-pr,h-pb,'var(--line)');
    for(let v=-2;v<=4;v++){b+=L(X(v),h-pb,X(v),h-pb+4,'var(--line)')+T(X(v),h-pb+17,RD.n(v,0),{fs:11,fill:'var(--mute)'})}
    b+=T((pl+w-pr)/2,h-4,'payout',{fs:11,fill:'var(--mute)'});
    M.forEach((m,d)=>{let p='';for(let i=0;i<=120;i++){const v=x0+(x1-x0)*i/120,y=Math.exp(-(v-m)*(v-m)/2)/Math.sqrt(2*Math.PI);p+=(i?'L':'M')+X(v).toFixed(1)+' '+Y(y).toFixed(1)}
      b+='<path d="'+p+'" fill="none" stroke="'+COL[d]+'" stroke-width="2.2"/>'+L(X(m),Y(pk),X(m),h-pb,COL[d],1.2,'4 4')});
    // legend on the figure (short labels)
    const lw=(w-pl-pr)/3;M.forEach((m,d)=>{const lx=pl+d*lw+4;b+=L(lx,12,lx+16,12,COL[d],3)+T(lx+21,16,'door '+(d+1)+', mean '+RD.n(m,1),{fs:w<420?11:12,a:'start'})});
    // run 18's first two payouts, on their curves
    [[1,g18.r[0]],[0,g18.r[1]]].forEach(([d,v],k)=>{const y=Math.exp(-(v-M[d])*(v-M[d])/2)/Math.sqrt(2*Math.PI);
      b+=C(X(v),Y(y),6,COL[d],'var(--card)')+L(X(v),Y(y)+6,X(v),h-pb,COL[d],1,'2 3')+T(X(v)+(k?10:-10),Y(y)-10,'door '+(d+1)+': '+n2(v),{fs:12,w:700,a:k?'start':'end',fill:COL[d]})});
    el.innerHTML=RD.svg(w,h,b,'Payout curves of the three doors (normal, means 0.4, 1.0, 0.7, standard deviation 1), with run 18\'s first two payouts')}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- Fig 2: the incremental update on a number line (stepper) ----
(function(){const el=$('bl-f2');if(!el)return;const cap=$('bl-f2c');
  const fr=['1/1','1/2','1/3','1/4','1/5'];
  function svg(w,i){const pl=18,pr=18,x0=-0.4,x1=1.85,X=v=>pl+(v-x0)/(x1-x0)*(w-pl-pr),two=i===6,h=two?262:202,ya=74,yq=130,yc=208;
    let b=L(pl,ya,w-pr,ya,'var(--line)');
    for(let v=0;v<=1.5;v+=.5)b+=L(X(v),ya-3,X(v),ya+3,'var(--line)')+T(X(v),ya+16,RD.n(v,1),{fs:11,fill:'var(--mute)'});
    b+=T(pl,14,'door 1\'s payouts (×)',{fs:12,a:'start',fill:'var(--mute)'});
    d1.forEach((r,k)=>{const cur=k===i-1||(two),past=k<i-1,op=cur?1:past?.45:.18,x=X(r),y=ya-16,s=cur&&!two?7:5;
      b+='<g opacity="'+op+'">'+L(x-s,y-s,x+s,y+s,'var(--c2)',2.4)+L(x-s,y+s,x+s,y-s,'var(--c2)',2.4)+T(x,y-11-(k%2)*12,n2(r),{fs:11,fill:'var(--c2)',w:cur?700:400})+'</g>'});
    // estimate track, alpha = 1/n
    const row=(y,vals,lab,col,k)=>{let s=L(pl,y,w-pr,y,'var(--line)',1,'2 4')+T(pl,y-14,lab,{fs:12,a:'start',w:600,fill:col});
      for(let j=0;j<k;j++)s+=C(X(vals[j]),y,3.2,col);
      if(k>=1){const o=vals[k-1],nw=vals[k];s+=C(X(o),y,6,'var(--card)',col)+arrow(X(o),y,X(nw),col)+C(X(nw),y,7,col,'var(--card)','rd-new')+T(X(nw),y+22,n2(nw),{fs:12,w:700,fill:col})}
      else s+=C(X(vals[0]),y,7,col,'var(--card)')+T(X(vals[0]),y+22,n2(vals[0]),{fs:12,w:700,fill:col});
      return s};
    const k=Math.min(i,5);
    b+=row(yq,inc,i===0?'estimate Q(1), before any payout':i<=5?'α = '+fr[i-1]+':  Q = '+n2(inc[i-1])+' + '+fr[i-1]+' × ('+n2(d1[i-1])+' − '+n2(inc[i-1])+') = '+n2(inc[i]):'α = 1/n: the average, '+n2(inc[5]),'var(--acc)',k);
    if(two)b+=row(yc,a01,'α = 0.1 throughout: '+a01.slice(1).map(n2).join(', '),'var(--c5)',5);
    return RD.svg(w,h,b,'The incremental update on door 1\'s first five payouts')}
  const caps=['Q(1) = 0; payouts 1.61, 0.65, 0.32, −0.19, 0.47'].concat(d1.map((r,k)=>'payout '+(k+1)+': '+n2(r)+', α = '+fr[k]+', Q(1) '+n2(inc[k])+' → '+n2(inc[k+1]))).concat(['α = 1/n gives '+n2(inc[5])+'; α = 0.1 gives '+n2(a01[5])]);
  const an=RD.anim({card:'bl-f2k',ctl:'bl-f2n',n:7,ms:5200,list:'sx-f2',label:'Step',draw:i=>{el.innerHTML=svg(W(el),i);cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();

// ---- doors steppers: greedy (run 18) and epsilon-greedy (run 7) ----
function doorsStep(elId,capId,ctl,card,list,x,ts,o){const el=$(elId);if(!el)return;const cap=$(capId);
  const st=ts.map(t=>{if(t===0)return{t,Q:[0,0,0],N:[0,0,0]};return{t,Q:Qat(x,t),N:cnt(x,t),pick:x.a[t-1],paid:x.r[t-1]}});
  const draw=i=>{const s=st[i],w=W(el),last=i===st.length-1&&o.reveal;
    el.innerHTML=D.doors({width:Math.min(w,420),Q:s.Q,N:s.N,pick:s.pick,reward:s.paid,showMeans:last,best:last?1:undefined,label:'The doors at step '+s.t});
    cap.textContent=(s.t?'step '+s.t.toLocaleString('en-GB')+(s.pick!==undefined?': door '+(s.pick+1)+' paid '+n2(s.paid):''):'before step 1')+' · Q = '+s.Q.map(n2).join(', ')+' · N = '+s.N.join(', ')};
  const an=RD.anim({card,ctl,n:st.length,ms:o.ms||5000,list,label:'Step',draw});RD.onResize(()=>an.redraw())}
doorsStep('bl-f3','bl-f3c','bl-f3n','bl-f3k','sx-f3',g18,[0,1,2,3,20,1000],{reveal:true});
doorsStep('bl-f4','bl-f4c','bl-f4n','bl-f4k','sx-f4',e7,[0,10,84,85,100,1000],{reveal:true,ms:5600});

// ---- line charts: share of runs on door 2 (Fig 4b), regret (Fig 5, Fig 6b) ----
function lines(el,o){const w=W(el),h=o.h||220,pl=46,pr=o.pr||70,pt=14,pb=36,X=v=>pl+v/o.xmax*(w-pl-pr),Y=v=>h-pb-Math.min(v,o.ymax)/o.ymax*(h-pb-pt);
  let b='';o.yt.forEach(v=>{b+=L(pl,Y(v),w-pr,Y(v),'var(--line)',1,v?'2 4':'')+T(pl-6,Y(v)+4,o.yf(v),{fs:11,a:'end',fill:'var(--mute)'})});
  o.xt.forEach(v=>{b+=L(X(v),h-pb,X(v),h-pb+4,'var(--line)')+T(X(v),h-pb+17,v.toLocaleString('en-GB'),{fs:11,fill:'var(--mute)'})});
  b+=T((pl+w-pr)/2,h-3,o.xl,{fs:11,fill:'var(--mute)'});
  (o.extra||[]).forEach(e=>{b+=L(X(0),Y(e.y),X(o.xmax),Y(e.y),'var(--mute)',1,'5 4')+T(X(o.xmax)+4,Y(e.y)+4,e.lab,{fs:11,a:'start',fill:'var(--mute)'})});
  o.series.forEach(s=>{let p='',clip=null;s.pts.forEach(([x,y],i)=>{if(clip)return;if(y>o.ymax){clip=[x,y];const[xa,ya]=s.pts[i-1];const xc=xa+(o.ymax-ya)/(y-ya)*(x-xa);p+='L'+X(xc).toFixed(1)+' '+Y(o.ymax).toFixed(1);clip=[xc];return}p+=(i?'L':'M')+X(x).toFixed(1)+' '+Y(y).toFixed(1)});
    b+='<path d="'+p+'" fill="none" stroke="'+s.col+'" stroke-width="2.4" stroke-linejoin="round"/>';
    if(clip)b+=T(X(clip[0])+6,Y(o.ymax)+14,s.clipLab,{fs:12,a:'start',w:700,fill:s.col});
    else{const[x,y]=s.pts[s.pts.length-1];b+=T(X(x)+5,Y(y)+4+(s.dy||0),s.lab,{fs:12,a:'start',w:700,fill:s.col})}});
  el.innerHTML=RD.svg(w,h,b,o.label)}
(function(){const el=$('bl-f4b');if(!el||!window.BLD)return;const F=BLD.bestFrac;
  const pts=a=>a.map((v,i)=>[(i+1)*50,100*v]);
  const draw=()=>lines(el,{h:200,xmax:1000,ymax:100,yt:[0,25,50,75,100],yf:v=>v+'%',xt:[0,250,500,750,1000],xl:'step',pr:64,extra:[{y:93.33,lab:'93.3%'}],
    series:[{pts:pts(F.greedy),col:'var(--mute)',lab:'greedy'},{pts:pts(F.eps),col:'var(--c5)',lab:'ε-greedy',dy:10}],label:'Share of runs on door 2 per step, greedy against epsilon-greedy'});
  RD.onRender(draw);RD.onResize(draw);draw()})();
function regret(elId,keys){const el=$(elId);if(!el||!window.BLD)return;const B=BLD.regret,e=BLD.every;
  const S={greedy:{col:'var(--mute)',lab:'greedy',clipLab:'greedy: 2,271 at step 10,000 ↑'},eps:{col:'var(--c5)',lab:'ε-greedy 330'},ucb:{col:'var(--acc)',lab:'UCB 135'}};
  const draw=()=>lines(el,{h:230,xmax:10000,ymax:400,yt:[0,100,200,300,400],yf:v=>String(v),xt:[0,2500,5000,7500,10000],xl:'step',pr:88,
    series:keys.map(k=>Object.assign({pts:B[k].map((v,i)=>[i*e,v])},S[k])),label:'Regret against the step, averaged over 2,000 runs'});
  RD.onRender(draw);RD.onResize(draw);draw()}
regret('bl-f5',['greedy','eps']);
regret('bl-f6b',['greedy','eps','ucb']);

// ---- Fig 6: UCB on run 18, estimate plus bonus (stepper) ----
(function(){const el=$('bl-f6');if(!el)return;const cap=$('bl-f6c');
  const close=s=>s.score&&Math.max(...s.score)-Math.min(...s.score)<0.02,ns=(s,v)=>close(s)?RD.n(v,3):n2(v);
  const st=[{t:0,Q:[null,null,null],N:[0,0,0]},{t:3,Q:Qat(u18,3),N:cnt(u18,3),paid3:u18.r.slice(0,3),order:u18.a.slice(0,3)}].concat([4,6,7,100,1000].map(ucbAt));
  function svg(w,i){const s=st[i],h=250,pl=40,pr=10,pt=26,pb=46,y0=-0.5,y1=4.3,Y=v=>h-pb-(v-y0)/(y1-y0)*(h-pb-pt),cw=(w-pl-pr)/3,bw=Math.min(46,cw*.36);
    let b='';[0,1,2,3,4].forEach(v=>{b+=L(pl,Y(v),w-pr,Y(v),'var(--line)',1,v?'2 4':'')+T(pl-6,Y(v)+4,String(v),{fs:11,a:'end',fill:'var(--mute)'})});
    for(let d=0;d<3;d++){const cx=pl+cw*(d+.5),q=s.Q[d],pk=s.pick===d;
      b+=T(cx,h-pb+18,'door '+(d+1),{fs:12,w:pk?700:600,fill:pk?'var(--acc)':'var(--ink)'})+T(cx,h-pb+34,'N '+s.N[d],{fs:11,fill:'var(--mute)'});
      if(q===null){b+=T(cx,Y(1),'?',{fs:16,fill:'var(--mute)'});continue}
      b+='<rect x="'+(cx-bw/2).toFixed(1)+'" y="'+Math.min(Y(q),Y(0)).toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+Math.max(1.5,Math.abs(Y(q)-Y(0))).toFixed(1)+'" fill="'+COL[d]+'" opacity=".85" rx="2"/>';
      b+=T(cx-bw/2-4,Y(q)+(q<0.25?-6:4),'Q '+n2(q),{fs:11,a:'end',fill:COL[d],w:600});
      if(s.bonus&&s.bonus[d]!==null){const tip=s.score[d];b+=L(cx,Y(q),cx,Y(tip),pk?'var(--acc)':'var(--mute)',2.5)+L(cx-9,Y(tip),cx+9,Y(tip),pk?'var(--acc)':'var(--mute)',2.5);
        b+=T(cx+bw/2+3,(Y(q)+Y(tip))/2+4,'+'+n2(s.bonus[d]),{fs:11,a:'start',fill:'var(--mute)'})+T(cx,Y(tip)-7,ns(s,tip),{fs:12,w:700,fill:pk?'var(--acc)':'var(--ink)'})}}
    if(s.t===3)b+=T(pl+4,14,'steps 1 to 3: one opening each (order: door '+s.order.map(a=>a+1).join(', door ')+')',{fs:12,a:'start',fill:'var(--mute)'});
    else if(s.t)b+=T(pl+4,14,'step '+s.t.toLocaleString('en-GB')+': highest score opens door '+(s.pick+1),{fs:12,a:'start',w:600,fill:'var(--acc)'});
    else b+=T(pl+4,14,'no door opened yet',{fs:12,a:'start',fill:'var(--mute)'});
    return RD.svg(w,h,b,'UCB scores on the three doors')}
  const caps=st.map(s=>!s.t?'Q unknown, N = 0, 0, 0':s.t===3?'after 3 steps · Q = '+s.Q.map(n2).join(', ')+' · N = 1, 1, 1':'step '+s.t.toLocaleString('en-GB')+' · bonus = '+s.bonus.map(n2).join(', ')+' · score = '+s.score.map(v=>ns(s,v)).join(', ')+' · opens door '+(s.pick+1));
  const an=RD.anim({card:'bl-f6k',ctl:'bl-f6n',n:st.length,ms:5600,list:'sx-f6',label:'Step',draw:i=>{el.innerHTML=svg(W(el),i);cap.textContent=caps[i]}});
  RD.onResize(()=>an.redraw())})();
})();
