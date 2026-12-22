// ---- Advanced A3: the logistic-regression race (from lesson 10) ----
(function(){
  const $=id=>document.getElementById(id),T=CO.T,D=CO.D;
  const regA=f=>{RD.onAdv(f);RD.onAdvResize(f);try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}};
  const LR=[['gd','Gradient descent, η = 1/β','var(--mute)','one gradient'],['gd_armijo','Gradient descent, line search','var(--c5)','one gradient plus loss evaluations'],['nesterov','Nesterov','var(--c3)','one gradient'],['adam','Adam (lr 1.0)','var(--c4)','one gradient'],['lbfgs','L-BFGS (m = 10)','var(--c1)','one or two gradients, 4mn extra'],['newton','Newton','var(--c2)','one gradient, one Hessian, one 31x31 solve']];
  let xm='it';
  const firstBelow=(a,t)=>{for(let i=0;i<a.length;i++)if(a[i]<t)return i;return null};
  window.CO_LR={firstBelow};
  function lrc(){const el=$('rd-lrc-svg');if(!el)return;const W=Math.min(680,RD.width(el));
    const xmax=xm==='it'?300:300;
    const series=LR.map(q=>{const a=D.lr[q[0]];let xs=a.map((_,i)=>i);
      if(xm==='fe'){if(q[0]==='lbfgs')xs=D.lr.lbfgs_nfev;else if(q[0]==='gd_armijo')xs=D.lr.gd_armijo_nfev}
      return {pts:a.map((v,i)=>[xs[i],Math.max(v,1e-15)]).filter(p=>p[0]<=xmax),col:q[2],w:q[0]==='lbfgs'||q[0]==='newton'?2.4:1.8}});
    const c=CO.chart({id:'lrc',w:W,h:260,logy:true,x:[0,xmax],y:[1e-14,1],xt:[0,50,100,150,200,250,300],yt:[1e-14,1e-10,1e-6,1e-2,1],ytf:CO.pow10,ml:46,
      xl:xm==='it'?'iteration':'evaluations of the loss or its gradient (Newton: plus one Hessian each)',series,
      extra:(sx,sy)=>'<line x1="'+sx(0)+'" x2="'+sx(xmax)+'" y1="'+sy(1e-6)+'" y2="'+sy(1e-6)+'" style="stroke:var(--bad);stroke-dasharray:3 3"/>'+T(sx(xmax)-4,sy(1e-6)-4,'gap 10⁻⁶','end',10,'var(--bad)')});
    el.innerHTML=c.svg;$('rd-lrc-leg').innerHTML=LR.map(q=>'<span style="--sw:'+q[2]+'">'+q[1]+'</span>').join('');
    $('rd-lrc-tab').innerHTML=LR.map(q=>{const i=firstBelow(D.lr[q[0]],1e-6);let extra='';if(q[0]==='lbfgs'&&i!=null)extra=' ('+D.lr.lbfgs_nfev[i]+' evaluations)';
      return '<tr><td>'+q[1]+'</td><td class="num" data-k="'+q[0]+'">'+(i==null?'not within '+(D.lr[q[0]].length-1):i+extra)+'</td><td>'+q[3]+'</td></tr>'}).join('')}
  RD.seg($('rd-lrc-x'),m=>{xm=m;lrc()});regA(lrc);

})();
