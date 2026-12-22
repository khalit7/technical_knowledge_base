// Advanced A3 and A4: the two paths and their variances (from lesson 12, section A11), the optimiser on this lesson's own task, the ELBO's variances by dimension (exact, compute.py).
(function(){
  if(!window.MWD||!window.MW)return;const $=id=>document.getElementById(id),T=(x,y,s,o)=>RD.t(x,y,s,Object.assign({fill:'var(--ink)'},o||{}));
  const box=(x,y,w,h,s,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+w.toFixed(1)+'" height="'+h+'" rx="6" fill="'+(o.fill||'var(--soft)')+'" stroke="'+(o.stroke||'var(--line)')+'"/>'+T((x+w/2).toFixed(1),y+h/2+4,s,{a:'middle',fs:o.fs||12})};
  function rep(){const el=$('rd-rep');if(!el)return;
    const W=Math.min(RD.width(el),720),cw=(W-16)/3,bw=Math.min(150,cw-22),cx=k=>8+cw*k+cw/2;let g='';
    const arrow=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1+'" x2="'+(x2-6).toFixed(1)+'" y2="'+y2+'" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.sw||1.6)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/><path d="M'+x2.toFixed(1)+' '+y2+' l-7 -4 v8 z" fill="'+(o.c||'var(--mute)')+'"/>'};
    // row A: score function
    g+=T(8,14,'Score function: no path through the sample',{fill:'var(--bad)',w:600,fs:12});
    g+=box(cx(0)-bw/2,24,bw,28,'μ',{fs:11})+box(cx(1)-bw/2,24,bw,28,'x ~ N(μ, 1)',{fs:11})+box(cx(2)-bw/2,24,bw,28,'f(x) = x²',{fs:11});
    g+=arrow(cx(0)+bw/2,38,cx(1)-bw/2,38,{dash:true})+T((cx(0)+cx(1))/2,64,'✕ no derivative',{a:'middle',fill:'var(--bad)',fs:11})+arrow(cx(1)+bw/2,38,cx(2)-bw/2,38,{});
    g+=T(8,84,'estimate f(x) · ∂ln q/∂μ: uses only f\'s value',{fill:'var(--mute)',fs:11});
    // row B: pathwise
    const yb=112;
    g+=T(8,yb,'Pathwise: x = μ + ε, the noise is an input',{fill:'var(--good)',w:600,fs:12});
    g+=box(cx(0)-bw/2,yb+12,bw,28,'ε ~ N(0, 1)',{fs:11})+box(cx(0)-bw/2,yb+48,bw,28,'μ',{fs:11})+box(cx(1)-bw/2,yb+30,bw,28,'x = μ + ε',{fill:'var(--acc2)',stroke:'var(--acc)',fs:11})+box(cx(2)-bw/2,yb+30,bw,28,'f(x) = x²',{fs:11});
    g+=arrow(cx(0)+bw/2,yb+26,cx(1)-bw/2,yb+40,{})+arrow(cx(0)+bw/2,yb+62,cx(1)-bw/2,yb+50,{})+arrow(cx(1)+bw/2,yb+44,cx(2)-bw/2,yb+44,{});
    g+=T(8,yb+96,'gradient ∂f/∂x · ∂x/∂μ = 2x: uses f\'s slope',{fill:'var(--acc)',fs:11,w:600});
    // variance bars, to scale
    const y0=yb+118,L=8,Rr=W-40,lab=[['pathwise',4,'var(--good)'],['score function, baseline 2',18,'var(--c4)'],['score function',30,'var(--bad)']];
    g+=T(L,y0,'variance of one-sample estimates (truth: 2)',{fill:'var(--mute)',fs:11});
    lab.forEach(([n,v,c],k)=>{const y=y0+8+k*30;g+=T(L,y+11,n,{fs:11})+'<rect x="'+L+'" y="'+(y+15)+'" width="'+((Rr-L)*v/30).toFixed(1)+'" height="10" rx="2" fill="'+c+'"/>'+T(L+(Rr-L)*v/30+6,y+24,v,{fs:11,w:600})});
    el.innerHTML=RD.svg(W,y0+8+3*30+4,g,'Score-function against reparameterised gradient: computation paths and variances 30, 18 and 4');
  }
  function dims(){const el=$('vi-est-svg');if(!el)return;const W=RD.width(el),vals=[['pathwise','var(--good)',[6.25,6.25,6.25]],['with baseline','var(--c4)',SG.vi.base],['score function','var(--bad)',SG.vi.score]];
    el.innerHTML=MWD.plot({width:W,height:Math.min(300,Math.max(240,W*.6)),xr:[.8,130],yr:[1,1e6],logX:true,logY:true,xTicks:[1,10,100],yTicks:[1,100,10000,1000000],xLabel:'latent dimensions d',yLabel:'variance of one draw',lines:vals.map(v=>({pts:v[2].map((y,k)=>[[1,10,100][k],y]),color:v[1],dots:true})),label:'Variance of three estimators at 1, 10 and 100 dimensions'})+'<div class="leg">'+vals.map(v=>'<span style="--sw:'+v[1]+'">'+v[0]+': '+v[2].map(x=>x===6.25?'6.25':(x<100?x.toFixed(1):Math.round(x).toLocaleString('en-US'))).join(', ')+'</span>').join('')+'</div>'}
  let mode='path',seed=1;
  function opt(){const el=$('sa-opt-svg');if(!el)return;const n=+$('sa-ns').value,lr=+$('sa-lr').value,r=MW.rng(seed);let m=2;const pts=[[0,2]];
    const gauss=()=>Math.sqrt(-2*Math.log(1-r()))*Math.cos(2*Math.PI*r());
    for(let t=1;t<=300;t++){let g=0;for(let j=0;j<n;j++){const e=gauss(),x=m+e;g+=mode==='path'?2*x:(x*x-(mode==='base'?m*m+1:0))*e}m-=lr*g/n;pts.push([t,m])}
    const lo=Math.min(-1,...pts.map(p=>p[1])),hi=Math.max(2.2,...pts.map(p=>p[1])),l=pts.slice(101).map(p=>p[1]),mean=l.reduce((a,b)=>a+b)/l.length,sd=Math.sqrt(l.reduce((a,b)=>a+(b-mean)**2,0)/l.length);
    el.innerHTML=MWD.plot({width:RD.width(el),height:240,xr:[0,300],yr:[Math.floor(lo),Math.ceil(hi)],xTicks:[0,100,200,300],xLabel:'updates',yLabel:'mean μ',lines:[{pts,color:{path:'var(--good)',base:'var(--c4)',score:'var(--bad)'}[mode]}],hlines:[{y:0,color:'var(--mute)'}],label:'The mean during 300 updates'});
    $('sa-opt-out').textContent='After update 100 the mean wanders around '+mean.toFixed(2).replace('-','−')+' with a standard deviation of '+sd.toFixed(2)+'.';window.SG_OPT={mode,n,lr,sd,mean}}
  if($('sa-est')){RD.seg($('sa-est'),m=>{mode=m;opt()});$('sa-ns').onchange=opt;$('sa-lr').onchange=opt;$('sa-run').onclick=()=>{seed++;opt()}}
  const all=()=>{rep();dims();opt()};RD.onAdv(all);RD.onAdvResize(all);
})();
