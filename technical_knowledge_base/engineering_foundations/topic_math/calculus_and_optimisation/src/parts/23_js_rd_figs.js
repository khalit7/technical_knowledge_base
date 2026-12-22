// ---- Advanced tab: the small interactive figures of the old page (Taylor, rate, chord, XGBoost, noise, SGD) ----
(function(){
  const T=CO.T,$=id=>document.getElementById(id);
  const reg=f=>{RD.onAdv(f);RD.onAdvResize(f);try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}};
  const stat=(k,v,d)=>RD.stat(k,v,d);
  const M=CO.minus;

  // 4. Taylor models of e^x
  function tay(){const el=$('rd-tay-svg');if(!el)return;const a=+$('rd-tay-a').value;$('rd-tay-av').textContent=M(a.toFixed(1));
    const W=Math.min(560,RD.width(el)),ea=Math.exp(a);
    const xs=[...Array(121)].map((_,i)=>-2+i*0.035);
    const c=CO.chart({id:'tay',w:W,h:230,x:[-2,2.2],y:[-1,8],xt:[-2,-1,0,1,2],yt:[0,2,4,6,8],xl:'x',
      series:[{pts:xs.map(x=>[x,Math.exp(x)]),col:'var(--mute)',w:2.4},{pts:xs.map(x=>[x,ea*(1+(x-a))]),col:'var(--c2)',w:1.6,dash:'5 3'},{pts:xs.map(x=>[x,ea*(1+(x-a)+(x-a)*(x-a)/2)]),col:'var(--c1)',w:1.6}],
      extra:(sx,sy)=>'<circle cx="'+sx(a)+'" cy="'+sy(ea)+'" r="4" style="fill:var(--ink)"/><line x1="'+sx(a+0.5)+'" x2="'+sx(a+0.5)+'" y1="'+sy(-1)+'" y2="'+sy(8)+'" style="stroke:var(--dim);stroke-dasharray:3 3"/>'});
    el.innerHTML=c.svg;const tr=Math.exp(a+0.5),o1=ea*1.5,o2=ea*1.625;
    $('rd-tay-out').innerHTML=stat('true f(a + 0.5)','<span id="rd-tay-true">'+tr.toFixed(4)+'</span>','')+stat('order 1','<span id="rd-tay-o1">'+o1.toFixed(4)+'</span>','error '+(tr-o1).toFixed(4))+stat('order 2','<span id="rd-tay-o2">'+o2.toFixed(4)+'</span>','error '+(tr-o2).toFixed(4))}
  $('rd-tay-a').addEventListener('input',tay);reg(tay);

  // 8. rate against step for a quadratic with lambda_min = 1, lambda_max = kappa
  function rate(){const el=$('rd-rate-svg');if(!el)return;const k=+$('rd-rate-k').value;$('rd-rate-kv').textContent=k;
    const lim=2/k,fr=+$("rd-rate-e").value/1000,eta=fr*lim;$('rd-rate-ev').textContent=CO.fmt(eta,4);
    const W=Math.min(620,RD.width(el));const N=200,pts=[[],[],[]];
    for(let i=0;i<=N;i++){const e=i/N*1.1*lim;const a=Math.abs(1-e),b=Math.abs(1-e*k);pts[0].push([i/N*1.1,a]);pts[1].push([i/N*1.1,b]);pts[2].push([i/N*1.1,Math.max(a,b)])}
    const best=2/(k+1),bf=best/lim;
    const c=CO.chart({id:'rate',w:W,h:230,x:[0,1.1],y:[0,1.6],xt:[0,0.25,0.5,0.75,1],xtf:v=>v===1?'2/λmax':v,yt:[0,0.5,1,1.5],xl:'step η as a fraction of the limit 2/λmax',
      series:[{pts:pts[0],col:'var(--c2)'},{pts:pts[1],col:'var(--c1)'},{pts:pts[2],col:'var(--ink)',w:2.6,dash:'1 0'}],
      extra:(sx,sy)=>'<line x1="'+sx(0)+'" x2="'+sx(1.1)+'" y1="'+sy(1)+'" y2="'+sy(1)+'" style="stroke:var(--bad);stroke-dasharray:4 3"/>'+T(sx(1.08),sy(1)-4,'diverges above 1','end',10,'var(--bad)')+
        '<circle cx="'+sx(bf)+'" cy="'+sy((k-1)/(k+1))+'" r="4" style="fill:var(--good)"/><line x1="'+sx(fr)+'" x2="'+sx(fr)+'" y1="'+sy(0)+'" y2="'+sy(1.6)+'" style="stroke:var(--mute);stroke-dasharray:3 3"/>'});
    el.innerHTML=c.svg;const r=Math.max(Math.abs(1-eta),Math.abs(1-eta*k));const steps=r<1?Math.log(1000)/-Math.log(r):Infinity;
    $('rd-rate-out').innerHTML=stat('rate at this step','<span id="rd-rate-r">'+CO.fx(r,4)+'</span>',r<1?'error × this per step':'diverges')+stat('steps for 1000x',isFinite(steps)?'<span id="rd-rate-n">'+Math.ceil(steps)+'</span>':'never','ln 1000 / ln(1/rate)')+stat('best step η*','<span id="rd-rate-b">'+CO.fx(best,4)+'</span>','2/(κ + 1); rate (κ−1)/(κ+1) = <span id="rd-rate-br">'+CO.fx((k-1)/(k+1),4)+'</span>')}
  $('rd-rate-k').addEventListener('input',()=>{const k=+$('rd-rate-k').value;$('rd-rate-e').value=Math.round(1000*k/(k+1));rate()});$('rd-rate-e').addEventListener('input',rate);reg(rate);

  // 13. chord and Jensen
  const CF={sq:x=>x*x,abs:x=>Math.abs(x),lse:x=>CO.softplus(x),sin:x=>x*x/4+Math.sin(2*x)};let cf='sq';
  function chord(){const el=$('rd-chord-svg');if(!el)return;const t=+$('rd-chord-t').value;$('rd-chord-tv').textContent=t.toFixed(2);
    const f=CF[cf],a=-1,b=3,xm=t*a+(1-t)*b,fm=f(xm),cm=t*f(a)+(1-t)*f(b);
    const xs=[...Array(101)].map((_,i)=>-1.5+i*0.05);const ys=xs.map(f);const y0=Math.min(...ys)-0.5,y1=Math.max(...ys)+0.5;
    const W=Math.min(560,RD.width(el));
    const c=CO.chart({id:'chord',w:W,h:220,x:[-1.5,3.5],y:[y0,y1],xt:[-1,0,1,2,3],yt:[],xl:'x',
      series:[{pts:xs.map((x,i)=>[x,ys[i]]),col:'var(--mute)',w:2.4},{pts:[[a,f(a)],[b,f(b)]],col:'var(--c2)',w:1.6}],
      extra:(sx,sy)=>'<circle cx="'+sx(xm)+'" cy="'+sy(fm)+'" r="4.5" style="fill:var(--good)"/><circle cx="'+sx(xm)+'" cy="'+sy(cm)+'" r="4.5" style="fill:var(--c2)"/>'});
    el.innerHTML=c.svg;const ok=fm<=cm+1e-12;
    $('rd-chord-out').innerHTML=stat('function at the mix','<span id="rd-chord-fv">'+CO.fx(fm,3)+'</span>','f(t·(−1) + (1−t)·3)')+stat('chord at the mix','<span id="rd-chord-c">'+CO.fx(cm,3)+'</span>','t f(−1) + (1−t) f(3)')+stat('chord above?',ok?'yes':'<b style="color:var(--bad)">no: not convex</b>','')}
  RD.seg($('rd-chord-f'),m=>{cf=m;chord()});$('rd-chord-t').addEventListener('input',chord);reg(chord);

  // 12. XGBoost leaf: four examples
  const xg={y:[1,1,1,0],split:3};
  function xgb(){const ui=$('rd-xgb-ui');if(!ui)return;const lam=1,g=xg.y.map(v=>0.5-v),h=[0.25,0.25,0.25,0.25];
    let s='<div class="chips" style="align-items:center">';xg.y.forEach((v,i)=>{s+='<button data-i="'+i+'" class="xl'+(v?' on':'')+'" aria-label="label of example '+(i+1)+'">example '+(i+1)+': y = '+v+'</button>';if(i<3)s+='<button data-s="'+(i+1)+'" class="xs'+(xg.split===i+1?' on':'')+'" title="split here">|</button>'});
    s+='</div>';ui.innerHTML=s;
    const sum=a=>a.reduce((p,q)=>p+q,0);const G=sum(g),Hs=sum(h),GL=sum(g.slice(0,xg.split)),HL=sum(h.slice(0,xg.split)),GR=G-GL,HR=Hs-HL;
    const gain=0.5*(GL*GL/(HL+lam)+GR*GR/(HR+lam)-G*G/(Hs+lam));
    $('rd-xgb-out').innerHTML=stat('one leaf: w* = −G/(H + λ)','<span id="rd-xgb-w">'+M(CO.fx(-G/(Hs+lam),3))+'</span>','G = '+M(CO.fx(G,2))+', H = '+CO.fx(Hs,2))+stat('split gain (before γ)','<span id="rd-xgb-gain">'+CO.fx(gain,3)+'</span>','left '+xg.split+', right '+(4-xg.split))+stat('children','<span id="rd-xgb-wl">'+M(CO.fx(-GL/(HL+lam),3))+'</span> and <span id="rd-xgb-wr">'+M(CO.fx(-GR/(HR+lam),3))+'</span>','w_L, w_R')}
  $('rd-xgb-ui').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.i!=null)xg.y[+b.dataset.i]^=1;else xg.split=+b.dataset.s;xgb()});reg(xgb);

  // 16. minibatch noise against batch size, and SGD floors
  function noise(){const el=$('rd-noise-svg');if(!el)return;const W=Math.min(560,RD.width(el));const N=CO.D.noise;const Bs=Object.keys(N).map(Number).sort((a,b)=>a-b);
    const c=CO.chart({id:'noise',w:W,h:230,logx:true,logy:true,x:[0.8,700],y:[5e-4,10],xt:[1,4,16,64,256],yt:[1e-3,1e-2,1e-1,1,10],ytf:CO.pow10,xl:'batch size B (log scale)',ml:46,
      series:[{pts:Bs.map(B=>[B,N[B][1]]),col:'var(--c1)'},{pts:Bs.map(B=>[B,N[B][0]]),col:'var(--c2)',dots:true,dotsOnly:true,r:3.5}]});
    el.innerHTML=c.svg}
  reg(noise);
  const SG=[['const_2','constant 2','var(--c2)'],['const_0.5','constant 0.5','var(--c5)'],['const_0.1','constant 0.1','var(--c3)'],['decay_2','2/(1 + k/500)','var(--c1)']];
  function sgd(){const el=$('rd-sgdfig-svg');if(!el)return;const W=Math.min(620,RD.width(el));const S=CO.D.sgd;
    const c=CO.chart({id:'sgd',w:W,h:240,logy:true,x:[0,150],y:[1e-5,1],xt:[0,50,100,150],yt:[1e-5,1e-4,1e-3,1e-2,1e-1,1],ytf:CO.pow10,xl:'epoch',ml:46,
      series:SG.map(q=>({pts:S[q[0]].map((v,i)=>[i,v]),col:q[2]}))});
    el.innerHTML=c.svg;$('rd-sgdfig-leg').innerHTML=SG.map(q=>'<span style="--sw:'+q[2]+'">'+q[1]+'</span>').join('')}
  reg(sgd);
})();
