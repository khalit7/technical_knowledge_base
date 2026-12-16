// ---- Reading tab figures: the unified view (section 1), the one-walk targets (section 2), the GPI small multiples (section 3).
// Every number comes from the RL course's world engine (RLW, RLWD: ../../src/world); src/check_numbers.mjs checks the prose against it. ----
(function(){
if(!window.RLW||!window.RLWD||!window.RD)return;
const R=RLW,D=RLWD,$=id=>document.getElementById(id),W=el=>RD.width(el);
const fm=(v,d)=>D.fmt(v,d===undefined?2:d),sg=(v,d)=>(v>0?'+':'')+fm(v,d);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" text-anchor="'+(o.a||'middle')+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.tr?' transform="'+o.tr+'"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.sw||1.4)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
const svg=(w,h,b,label)=>'<svg viewBox="0 0 '+w.toFixed(0)+' '+h.toFixed(0)+'" width="'+w.toFixed(0)+'" height="'+h.toFixed(0)+'" role="img" aria-label="'+esc(label)+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';

// ---- shared results: lesson 3's setting (stage 3: the slippery room, model hidden; policy right along row 1, then down column d; gamma 1) ----
const g3=R.stage3(),ix=n=>R.cidx(g3,n),rt={};for(const s of g3.live)rt[s]=s%4<3?3:1;
const pol=R.detPolicy(g3,rt),Vt=R.evalExact(g3,pol,1),V0=R.zeros(g3);
const rng=R.rng(2026),walks=[];for(let k=0;k<5;k++)walks.push(R.episode(g3,pol,rng));
const a1=ix('a1');
// the model's expectation for a1 (one full backup of "right" with the true values)
const dpA1=R.qBackup(g3,Vt,a1,3,1);
// the two standard deviations of lesson 3 (the return from a1, and TD(0)'s target for a1)
function returnSD(g,pi,V,s){const M=R.zeros(g);for(let k=0;k<20000;k++){let d=0;for(const x of g.live){let m=0;for(let a=0;a<4;a++)if(pi[x][a]>0)for(const o of R.outcomes(g,x,a)){const vn=o[3]?0:V[o[1]],mn=o[3]?0:M[o[1]];m=m+pi[x][a]*o[0]*(o[2]*o[2]+2*o[2]*vn+mn)}
  d=Math.max(d,Math.abs(m-M[x]));M[x]=m}if(d<1e-12)break}return Math.sqrt(M[s]-V[s]*V[s])}
const tdOuts=R.outcomes(g3,a1,3).map(o=>({p:o[0],v:o[2]+(o[3]?0:Vt[o[1]]),to:R.cname(g3,o[1])})),tdMean=tdOuts.reduce((x,o)=>x+o.p*o.v,0);
const sdMC=returnSD(g3,pol,Vt,a1),sdTD=Math.sqrt(tdOuts.reduce((x,o)=>x+o.p*(o.v-tdMean)*(o.v-tdMean),0));
// every target for V(a1) from one walk, with estimates V and blend lam
function targets(ep,V,lam){const r=ep.r,s=ep.s,T=r.length,G=R.returns(ep,1);
  const nstep=n=>{let x=0;for(let i=0;i<Math.min(n,T);i++)x=x+r[i];if(n<T)x=x+V[s[n]];return x};
  const lr=R.lambdaReturns(ep,V,1,lam)[0];
  return{td:nstep(1),n2:nstep(2),n3:nstep(3),lam:lr,mc:G[0],dp:R.qBackup(g3,V,a1,3,1),adv:G[0]-V[a1],delta:r[0]+V[s[1]]-V[a1],gae:lr-V[a1]}}
// the language-model bridge's group of four routes (GRPO advantages)
const bridge=R.groupAdv([0,0,1,0]);
// numbers quoted in the prose, for src/check_numbers.mjs
window.WFX={g3,Vt,walks,dpA1,sdMC,sdTD,tdOuts,targets,bridge};

// ---- section 1: the unified view, four corners with their backup trees for V(a1) ----
(function(){const el=$('wf-uvf');if(!el)return;
  function node(x,y,kind){if(kind==='s')return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="6.5" fill="var(--card)" stroke="var(--ink)" stroke-width="1.5"/>';
    if(kind==='g')return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="6.5" fill="var(--acc2)" stroke="var(--acc)" stroke-width="1.5"/>';
    if(kind==='t')return '<rect x="'+(x-5).toFixed(1)+'" y="'+(y-5).toFixed(1)+'" width="10" height="10" fill="var(--ink)"/>';
    if(kind==='ss')return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="4" fill="var(--card)" stroke="var(--ink)" stroke-width="1.2"/>';
    return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="3.2" fill="var(--ink)"/>'}
  function draw(){const w=Math.min(W(el),640),sm=w<480,mL=sm?20:24,mT=sm?24:24,gap=8,qw=(w-mL-gap)/2,qh=sm?196:186,h=mT+2*qh+gap+2,fs=sm?11:12;let b='';
    b+=T(mL+qw/2,13,sm?'Sampled':'Sampled: one next state',{fs,w:600,fill:'var(--c2)'})+T(mL+qw+gap+qw/2,13,sm?'Full width':'Full: every next state',{fs,w:600,fill:'var(--c1)'});
    const yA=mT+qh/2,yB=mT+qh+gap+qh/2;
    b+=T(12,yA,'Shallow',{fs,w:600,fill:'var(--mute)',tr:'rotate(-90 12 '+yA.toFixed(1)+')'})+T(12,yB,'Deep',{fs,w:600,fill:'var(--mute)',tr:'rotate(-90 12 '+yB.toFixed(1)+')'});
    const box=(x,y,title,val,note,col)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+qw.toFixed(1)+'" height="'+qh.toFixed(1)+'" rx="10" fill="var(--card)" stroke="'+col+'" stroke-width="1.4"/>'+
      T(x+qw/2,y+17,title,{fs:12.5,w:700})+T(x+qw/2,y+qh-24,val,{fs:12.5,w:700,fill:'var(--acc)'})+T(x+qw/2,y+qh-9,note,{fs:11,fill:'var(--mute)'});
    const X0=mL,X1=mL+qw+gap,Y0=mT,Y1=mT+qh+gap;
    // TD: a1, right, the one cell reached, its guess
    b+=box(X0,Y0,'TD',fm(-1+Vt[ix('b1')]),'one move, then V(b1)','var(--c2)');
    {const cx=X0+qw/2,y=Y0+40;b+=L(cx,y,cx,y+24)+L(cx,y+24,cx,y+52)+node(cx,y,'s')+node(cx,y+24,'a')+node(cx,y+52,'g');
      b+=T(cx-12,y+4,'a1',{fs:11,a:'end'})+T(cx+10,y+28,'right',{fs:11,a:'start',fill:'var(--mute)'})+T(cx-12,y+56,'b1',{fs:11,a:'end'})+T(cx+12,y+56,'V '+fm(Vt[ix('b1')]),{fs:11,a:'start',fill:'var(--acc)'})+T(cx,y+78,'reward −1',{fs:11,fill:'var(--mute)'})}
    // DP: a1, right, all three outcomes with their probabilities and guesses
    b+=box(X1,Y0,'Dynamic programming',fm(dpA1),'all outcomes, then V','var(--c1)');
    {const cx=X1+qw/2,y=Y0+40,sp=Math.min(56,qw/3.4),out=[['b1',0.8],['a1',0.1],['a2',0.1]];b+=L(cx,y,cx,y+24)+node(cx,y,'s')+node(cx,y+24,'a')+T(cx-12,y+4,'a1',{fs:11,a:'end'});
      out.forEach((o,k)=>{const x=cx+(k-1)*sp;b+=L(cx,y+24,x,y+52)+node(x,y+52,'g')+T(x,y+72,o[0],{fs:11})+T(x,y+86,String(o[1]),{fs:11,fill:'var(--mute)'})})}
    // MC: the whole walk to the end, no guess
    b+=box(X0,Y1,'Monte Carlo',fm(R.returns(walks[0],1)[0],0)+' (walk 1)','every move, no guess','var(--c2)');
    {const cx=X0+qw/2,y=Y1+34,n=6,dy=(qh-82)/n;b+=L(cx,y,cx,y+n*dy);b+=node(cx,y,'s')+T(cx-12,y+4,'a1',{fs:11,a:'end'});
      for(let k=1;k<=n;k++){b+=node(cx,y+(k-.5)*dy,'a');b+=k<n?node(cx,y+k*dy,'ss'):node(cx,y+k*dy,'t')}
      b+=T(cx+12,y+n*dy+4,'d4, the end',{fs:11,a:'start'})+T(cx+12,y+n*dy/2,'6 moves',{fs:11,a:'start',fill:'var(--mute)'})}
    // exhaustive search: every outcome of every move, to the end
    b+=box(X1,Y1,'Exhaustive search',fm(Vt[a1]),'every outcome, to the end','var(--c1)');
    {const cx=X1+qw/2,y=Y1+34,sp1=Math.min(48,qw/3.6),sp2=sp1/3.2;b+=node(cx,y,'s')+T(cx-12,y+4,'a1',{fs:11,a:'end'})+L(cx,y,cx,y+16)+node(cx,y+16,'a');
      for(let i=0;i<3;i++){const x=cx+(i-1)*sp1;b+=L(cx,y+16,x,y+38)+node(x,y+38,'ss')+L(x,y+38,x,y+52)+node(x,y+52,'a');
        for(let j=0;j<3;j++){const xx=x+(j-1)*sp2;b+=L(x,y+52,xx,y+72,{sw:1})+node(xx,y+72,'ss');b+=L(xx,y+76,xx,y+90,{sw:1,dash:'2 3'})}}
      b+=T(cx,y+106,'… to every end',{fs:11,fill:'var(--mute)'})}
    el.innerHTML=svg(w,h,b,'The unified view: four ways to back up the value of a1, by width and depth')}
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- section 2: one walk, every target for V(a1) (a widget the reader drives; it never plays by itself) ----
(function(){const gEl=$('wf-one-grid'),lEl=$('wf-one-line'),tb=$('wf-one-tab');if(!gEl||!lEl||!tb)return;
  const st={k:0,est:'true',lam:0.5};
  // the walk drawn lighter, so the estimates under it stay readable
  const fade=x=>x.replace(/stroke="var\(--rlw-walk\)"/g,'stroke="var(--rlw-walk)" stroke-opacity=".5"').replace(/fill="var\(--rlw-walk\)"/g,'fill="var(--rlw-walk)" fill-opacity=".6"');
  const ROWS=[['td','TD(0)'],['n2','Two-step'],['n3','Three-step'],['lam','λ-return'],['mc','Monte Carlo'],['dp','DP (model)']];
  function draw(){const ep=walks[st.k],V=st.est==='true'?Vt:V0,t=targets(ep,V,st.lam),nm=s=>R.cname(g3,s),r=ep.r,s=ep.s;
    const w=W(gEl);gEl.innerHTML=fade(D.grid(g3,{width:Math.min(w,420),maxCell:96,V,vDigits:2,shade:st.est==='true',walk:ep.s,hl:[a1],label:'Walk '+(st.k+1)+' on the slippery room: '+ep.s.map(nm).join(' ')}));
    // the dot plot: one row per target, the true value dashed
    const lw=Math.min(W(lEl),520),lab=lw<400?78:96,x0=lab+6,x1=lw-12,lo=-10,hi=0,X=v=>x0+(v-lo)/(hi-lo)*(x1-x0),rh=21,top=8,h=top+ROWS.length*rh+26;let b='';
    for(let v=lo;v<=hi;v+=2){b+=L(X(v),top-2,X(v),top+ROWS.length*rh,{c:'var(--line)',sw:1})+T(X(v),top+ROWS.length*rh+15,fm(v,0),{fs:11,fill:'var(--mute)'})}
    b+=L(X(Vt[a1]),top-4,X(Vt[a1]),top+ROWS.length*rh+2,{c:'var(--good)',sw:2,dash:'4 3'});
    ROWS.forEach((rw,i)=>{const y=top+i*rh+rh/2,v=t[rw[0]];b+=T(lab,y+4,rw[0]==='lam'?'λ-return ('+st.lam+')':rw[1],{fs:11.5,a:'end'});
      b+=L(x0,y,X(v),y,{c:'var(--line)',sw:1})+'<circle cx="'+X(v).toFixed(1)+'" cy="'+y.toFixed(1)+'" r="5.5" fill="'+(rw[0]==='dp'?'var(--c1)':'var(--c2)')+'"/>'});
    lEl.innerHTML=svg(lw,h,b,'Every target for V(a1) on a line from −10 to 0; the true value −7.52 dashed');
    // the table: what each target is made of, with the numbers plugged in
    const Vs=c=>fm(V[c]),n1=nm(s[1]),n2=nm(s[2]),n3=nm(s[3]),G=t.mc;
    const rows=[['TD(0)','r₁ + V('+n1+') = '+fm(r[0],0)+' + '+Vs(s[1]),t.td],
      ['Two-step','r₁ + r₂ + V('+n2+') = '+fm(r[0]+r[1],0)+' + '+Vs(s[2]),t.n2],
      ['Three-step','r₁ + r₂ + r₃ + V('+n3+') = '+fm(r[0]+r[1]+r[2],0)+' + '+Vs(s[3]),t.n3],
      ['λ-return, λ = '+st.lam,'the n-step targets weighted (1 − λ)λ<sup>n−1</sup>, the full return the rest',t.lam],
      ['Monte Carlo','all '+r.length+' rewards: the return',G],
      ['DP (needs the model)','−1 + 0.8 V(b1) + 0.1 V(a1) + 0.1 V(a2), the same for every walk',t.dp],
      ['REINFORCE weight','G − V(a1) = '+fm(G,0)+' − ('+Vs(a1)+')',t.adv],
      ['Actor-critic weight','δ = r₁ + V('+n1+') − V(a1)',t.delta],
      ['GAE weight, λ = '+st.lam,'λ-return − V(a1)',t.gae]];
    tb.querySelector('tbody').innerHTML=rows.map((x,i)=>'<tr'+(i===6?' style="border-top:2px solid var(--line)"':'')+'><td>'+x[0]+'</td><td>'+x[1]+'</td><td class="n">'+(i>=6?sg(x[2]):fm(x[2]))+'</td></tr>').join('')}
  RD.seg($('wf-one-walk'),m=>{st.k=+m;draw()});
  RD.seg($('wf-one-est'),m=>{st.est=m;draw()});
  const sl=$('wf-one-lam');sl.addEventListener('input',()=>{st.lam=+sl.value;$('wf-one-lv').textContent=sl.value;draw()});
  RD.onRender(draw);RD.onResize(draw);draw()})();

// ---- section 3: generalised policy iteration, one small sketch per method (lesson 2's two lines) ----
(function(){const box=$('wf-gpis');if(!box)return;
  const E={full:1,part:.55,tiny:.3},I={full:1,part:.55,grad:.45,search:.75};
  function mini(w,ev,im){const H=104,x0=8,x1=w-30,ym=H*.5,yt=H*.14,yb=H*.86,up=x=>yt+(ym-yt)*(x-x0)/(x1-x0),lo=x=>yb-(yb-ym)*(x-x0)/(x1-x0),at=(x,f)=>lo(x)+(up(x)-lo(x))*f;let b='';
    b+=L(x0,yt,x1,ym,{c:ev==='none'?'var(--mute)':'var(--c1)',sw:2,dash:ev==='none'?'4 4':''})+L(x0,yb,x1,ym,{c:'var(--c2)',sw:2});
    b+=T(x0,yt-4,'V = Vπ',{fs:11,a:'start',fill:ev==='none'?'var(--mute)':'var(--c1)'})+T(x0,yb+13,'π = greedy(V)',{fs:11,a:'start',fill:'var(--c2)'});
    const arrow=(xa,ya,xb,yb2,c)=>{const a=Math.atan2(yb2-ya,xb-xa),s=6;return L(xa,ya,xb,yb2,{c,sw:1.8})+'<path d="M'+xb.toFixed(1)+' '+yb2.toFixed(1)+'L'+(xb-s*Math.cos(a-.5)).toFixed(1)+' '+(yb2-s*Math.sin(a-.5)).toFixed(1)+'L'+(xb-s*Math.cos(a+.5)).toFixed(1)+' '+(yb2-s*Math.sin(a+.5)).toFixed(1)+'Z" fill="'+c+'"/>'};
    let x=x0+10,f=.3,y=at(x,f);const start=[x,y];
    if(ev==='none'){const goal=im==='copy'?[x0+(x1-x0)*.62,at(x0+(x1-x0)*.62,.3)]:[x1,ym],n=4;
      for(let k=1;k<=n;k++){const xn=x+(goal[0]-x)/(n-k+1),yn=y+(goal[1]-y)/(n-k+1)+(k<n?(k%2?-4:4):0);b+=arrow(x,y,xn,yn,'var(--c2)');x=xn;y=yn}
      if(im==='copy')b+='<circle cx="'+goal[0].toFixed(1)+'" cy="'+goal[1].toFixed(1)+'" r="5" fill="var(--mute)"/>'+T(goal[0],goal[1]-8,'expert',{fs:11,fill:'var(--mute)'})}
    else{const dx=(x1-x-6)/8;for(let k=0;k<8;k++){const evs=k%2===0,xn=x+dx;f=evs?f+(1-f)*E[ev]:f*(1-I[im]);const yn=at(xn,f);b+=arrow(x,y,xn,yn,evs?'var(--c1)':'var(--c2)');x=xn;y=yn}}
    b+='<circle cx="'+start[0].toFixed(1)+'" cy="'+start[1].toFixed(1)+'" r="3.5" fill="var(--ink)"/>';
    b+='<circle cx="'+x1.toFixed(1)+'" cy="'+ym.toFixed(1)+'" r="5" fill="var(--acc)"/>'+T(x1+4,ym+18,'V*, π*',{fs:11,a:'end',fill:'var(--acc)',w:600});
    return svg(w,H+6,b,'Generalised policy iteration sketch')}
  function draw(){box.querySelectorAll('.wf-gl').forEach(el=>{const w=Math.max(160,Math.min(320,W(el)));el.innerHTML=mini(w,el.dataset.ev,el.dataset.im)})}
  RD.onRender(draw);RD.onResize(draw);draw()})();
})();
