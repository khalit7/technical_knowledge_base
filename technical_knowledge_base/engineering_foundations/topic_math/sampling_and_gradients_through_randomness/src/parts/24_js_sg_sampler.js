// ---- Advanced A1 (from lesson 12, section A10): inverse CDF against Gumbel-max on the tiny model ----
(function(){
  const PF=(v,d)=>v.toFixed(d);const $=id=>document.getElementById(id);const box=$('rd-smp-svg');if(!box)return;
  const z=[2,1,0],W3=['cat','dog','sat'];const ez=z.map(Math.exp),Sm=ez.reduce((a,b)=>a+b),p=ez.map(v=>v/Sm);
  const cdf=[p[0],p[0]+p[1],1];
  const STEPS=[0,1,2,3,10,100,1000,10000];
  let mode='inv',cache={};
  function run(m){if(cache[m])return cache[m];const r=MW.rng(2026),cnt=[0,0,0],hist=[[0,0,0]],last=[];
    for(let d=1;d<=10000;d++){let k;
      if(m==='inv'){const u=r();k=u<cdf[0]?0:u<cdf[1]?1:2;if(d<=3)last.push({u,k})}
      else{const us=[r(),r(),r()],g=us.map(u=>-Math.log(-Math.log(u))),s=z.map((v,i)=>v+g[i]);k=s.indexOf(Math.max(...s));if(d<=3)last.push({g,s,k})}
      cnt[k]++;if(STEPS.includes(d))hist.push(cnt.slice())}
    return cache[m]={hist,last}}
  function draw(i){
    const R=run(mode),c=R.hist[i],n=STEPS[i];const W=Math.min(RD.width(box),640),H=170,L=46,Rr=W-60;
    let g='';const bh=34;
    for(let k=0;k<3;k++){const y=12+k*(bh+16),fr=n?c[k]/n:0;
      g+=RD.t(L-6,y+bh/2+4,W3[k],{a:'end'});
      g+='<rect x="'+L+'" y="'+y+'" width="'+(Rr-L)+'" height="'+bh+'" fill="var(--soft)"/>';
      g+='<rect x="'+L+'" y="'+y+'" width="'+((Rr-L)*fr).toFixed(1)+'" height="'+bh+'" fill="'+['var(--c1)','var(--c3)','var(--c2)'][k]+'"/>';
      g+='<line x1="'+(L+(Rr-L)*p[k]).toFixed(1)+'" y1="'+(y-3)+'" x2="'+(L+(Rr-L)*p[k]).toFixed(1)+'" y2="'+(y+bh+3)+'" stroke="var(--ink)" stroke-width="2"/>';
      g+=RD.t(Rr+6,y+bh/2+4,n?PF(fr,3):'',{fs:11})}
    box.innerHTML=RD.svg(W,H,g,'Sample frequencies against the model probabilities');
    let cap=n.toLocaleString('en-US')+' draw'+(n===1?'':'s')+(mode==='inv'?' by inverse CDF':' by Gumbel-max')+': ';
    if(n===0)cap+='none yet; the ticks mark q.';
    else if(n<=3){const e=R.last[n-1];cap+=mode==='inv'?'u = '+PF(e.u,3)+' gives '+W3[e.k]+'.':'z + g = ('+e.s.map(v=>PF(v,2)).join(', ')+') gives '+W3[e.k]+'.'}
    else cap+='frequencies ('+c.map(v=>PF(v/n,3)).join(', ')+') against q = (0.665, 0.245, 0.090).';
    $('rd-smp-cap').innerHTML=cap;box.dataset.freq=c.map(v=>n?PF(v/n,3):'0').join(',');
  }
  const an=RD.anim({card:'rd-smp-card',ctl:'rd-smp-ctl',n:STEPS.length,draw,ms:3800,label:'Draws',list:'sx-smp-inv'});
  RD.seg($('rd-smp-seg'),m=>{mode=m;['inv','gum'].forEach(x=>{$('sx-smp-'+x).hidden=x!==m});an.reset(STEPS.length,'sx-smp-'+m)});RD.onAdv(()=>an.redraw());RD.onAdvResize(()=>an.redraw());
})();
