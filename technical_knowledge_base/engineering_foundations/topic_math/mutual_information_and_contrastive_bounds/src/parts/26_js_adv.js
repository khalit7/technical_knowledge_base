// ---- Advanced: the InfoNCE ceiling for five correlations (A2) and the counted mutual information of two unrelated variables (A3), copied from lesson 14's page ----
(function(){
  const T=RD.t;
  // generic line chart: series [{pts:[[x,y]], col, dash, dots, label}], log2 x option
  function chart(el,o){const W=Math.min(RD.width(el),o.maxW||720),H=o.h||230,l=40,r=o.r||12,t=14,b=34,pw=W-l-r,ph=H-t-b;
    const xl=o.logx?(x=>Math.log2(x)):(x=>x),x0=xl(o.x0),x1=xl(o.x1);
    const X=x=>l+(xl(x)-x0)/(x1-x0)*pw,Y=y=>t+(1-(y-o.y0)/(o.y1-o.y0))*ph;let s='';
    o.yt.forEach(y=>{s+='<line x1="'+l+'" y1="'+Y(y)+'" x2="'+(W-r)+'" y2="'+Y(y)+'" stroke="var(--line)"/>'+T(l-5,Y(y)+4,String(y),{a:'end',fs:10.5,fill:'var(--mute)'})});
    o.xt.forEach(x=>{s+=T(X(x),H-18,String(x),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    s+=T(l+pw/2,H-3,o.xlab,{a:'middle',fs:10.5,fill:'var(--mute)'});
    o.series.forEach(se=>{let d='';se.pts.forEach((p,i)=>{d+=(i?'L':'M')+X(p[0]).toFixed(1)+','+Y(Math.max(o.y0,Math.min(o.y1,p[1]))).toFixed(1)});
      if(se.line!==false)s+='<path d="'+d+'" fill="none" stroke="'+se.col+'" stroke-width="'+(se.w||2)+'"'+(se.dash?' stroke-dasharray="5 4"':'')+'/>';
      if(se.dots)se.pts.forEach(p=>{s+='<circle cx="'+X(p[0])+'" cy="'+Y(p[1])+'" r="3.4" fill="'+se.col+'"/>'});
      if(se.label){const p=se.pts[se.lab!=null?se.lab:se.pts.length-1];s+=T(X(p[0])+(se.dx||0),Y(p[1])+(se.dy||-6),se.label,{a:se.a||'end',fs:11,w:600,fill:se.col})}});
    el.innerHTML=RD.svg(W,H,s,o.aria||'chart')}

  // s9: InfoNCE estimate against N
  const nce=document.getElementById('it-nce');let rhoI=4;const RHO=[0.5,0.9,0.99,0.999,0.99999],NN=[2,4,8,16,32,64,128,256,512,1024];const cache={};
  function drawNce(){if(!nce)return;const rho=RHO[rhoI],I=-0.5*Math.log(1-rho*rho);
    const est=cache[rhoI]||(cache[rhoI]=NN.map(N=>IT.infonce(rho,N,2048,7)));
    chart(nce,{logx:true,x0:2,x1:1024,y0:0,y1:7,yt:[0,1,2,3,4,5,6,7],xt:[2,8,32,128,512],xlab:'N, candidates per anchor (log scale)',aria:'InfoNCE estimate against batch size',
      series:[{pts:NN.map(N=>[N,Math.log(N)]),col:'var(--mute)',dash:true},
        {pts:[[2,I],[1024,I]],col:'var(--c3)',label:'true I = '+I.toFixed(3),lab:0,a:'start',dx:4,dy:I>6?14:-6},
        {pts:NN.map((N,i)=>[N,est[i]]),col:'var(--c2)',dots:true}]});
    document.getElementById('it-nce-tab').innerHTML='<table class="mini"><tr><th>N</th>'+NN.map(N=>'<th>'+N+'</th>').join('')+'</tr><tr><td>ln N</td>'+NN.map(N=>'<td class="num">'+Math.log(N).toFixed(2)+'</td>').join('')+'</tr><tr><td>estimate</td>'+est.map(v=>'<td class="num">'+v.toFixed(2)+'</td>').join('')+'</tr></table>'}
  if(nce){RD.seg(document.getElementById('it-nce-seg'),m=>{rhoI=+m;drawNce()});RD.onAdv(drawNce);RD.onAdvResize(drawNce)}

  const mt=document.getElementById('it-mib-tab');
  if(mt){const NN=[50,100,200,500,1000,5000];const est=NN.map(N=>IT.miSim(10,N,200,13));
    mt.innerHTML='<tr><th>samples N</th>'+NN.map(N=>'<th>'+N.toLocaleString('en-US')+'</th>').join('')+'</tr><tr><td>plug-in I, nats</td>'+est.map(v=>'<td class="num">'+v.toFixed(3)+'</td>').join('')+'</tr><tr><td>81 / (2N)</td>'+NN.map(N=>'<td class="num">'+(81/(2*N)).toFixed(3)+'</td>').join('')+'</tr>'}
})();
