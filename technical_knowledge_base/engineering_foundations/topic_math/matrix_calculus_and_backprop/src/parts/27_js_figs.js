// ---- Advanced figures: the gradient-product slider (M10) and the finite-difference error chart (M11). Drawn at the measured width and redrawn on resize. ----
(function(){
  const M2=window.MC2,D=window.MCD;if(!M2)return;
  const T=RD.t;

  // ---------- section 10: the gradient is a product (slider: per-layer gain g) ----------
  const vs=document.getElementById('mc-van-svg'),vr=document.getElementById('mc-van-g');
  function drawVan(){if(!vs)return;const g=+vr.value,r=M2.vanish(g),n=M2.VN;
    document.getElementById('mc-van-gv').textContent=g.toFixed(2);
    const w=RD.width(vs),h=240,ml=46,mr=12,mt=10,mb=34,lo=-10,hi=10;
    const X=k=>ml+k/n*(w-ml-mr),Y=v=>mt+(1-(Math.log10(Math.max(v,1e-300))-lo)/(hi-lo))*(h-mt-mb);
    let s='';
    for(let e=lo;e<=hi;e+=5){s+='<line x1="'+ml+'" x2="'+(w-mr)+'" y1="'+Y(10**e)+'" y2="'+Y(10**e)+'" stroke="var(--line)"/>'+T(ml-4,Y(10**e)+4,e===0?'1':'1e'+e,{a:'end',fs:10.5,fill:'var(--mute)'})}
    [0,10,20,30].forEach(k=>{s+=T(X(k),h-mb+14,String(k),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    s+=T(ml+(w-ml-mr)/2,h-4,'layer k (the loss’s gradient enters at layer 30)',{a:'middle',fs:11,fill:'var(--mute)'});
    const path=(arr,col,dash)=>'<path d="'+arr.map((v,k)=>(k?'L':'M')+X(k).toFixed(1)+' '+Math.max(mt,Math.min(h-mb,Y(v))).toFixed(1)).join('')+'" fill="none" stroke="'+col+'" stroke-width="2"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
    const ref=Array.from({length:n+1},(_,k)=>g**(n-k));
    s+=path(ref,'var(--mute)',1)+path(r.linear,'var(--c4)')+path(r.tanh,'var(--acc)');
    vs.innerHTML=RD.svg(w,h,s,'Gradient norm by layer')+'<div class="mem-legend"><span><i style="background:var(--c4)"></i>linear layers: the product of the Wᵀ</span><span><i style="background:var(--acc)"></i>tanh layers: each factor also times 1 − h²</span><span><i style="border:1px dashed var(--mute)"></i>g to the power of the layers crossed</span></div>';
    const e=v=>v>=1e4||v<1e-3?v.toExponential(2).replace('e','e').replace('-','−'):v.toPrecision(3);
    document.getElementById('mc-van-cnt').innerHTML=RD.stat('Gradient at layer 0, linear',e(r.linear[0]),'started at 1 at layer 30')+RD.stat('Gradient at layer 0, tanh',e(r.tanh[0]),'')+RD.stat('g to the 30th',e(g**n),'the product’s typical size');
  }
  if(vr)vr.addEventListener('input',drawVan);

  // ---------- section 11: finite-difference error against h ----------
  function drawFd(){const el=document.getElementById('mc-fd');if(!el||!D.fd)return;
    const hs=Object.keys(D.fd).map(Number).sort((a,b)=>a-b);
    const w=RD.width(el),h=210,ml=46,mr=12,mt=10,mb=34;
    const X=v=>ml+(Math.log10(v)+4.2)/3.4*(w-ml-mr),Y=v=>mt+(1-(Math.log10(v)+11)/9)*(h-mt-mb);
    let s='';
    [-10,-8,-6,-4,-2].forEach(e=>{s+='<line x1="'+ml+'" x2="'+(w-mr)+'" y1="'+Y(10**e)+'" y2="'+Y(10**e)+'" stroke="var(--line)"/>'+T(ml-4,Y(10**e)+4,'1e'+e,{a:'end',fs:10.5,fill:'var(--mute)'})});
    hs.forEach(v=>{s+=T(X(v),h-mb+14,String(v),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    s+=T(ml+(w-ml-mr)/2,h-4,'step h',{a:'middle',fs:11,fill:'var(--mute)'});
    const ln=(key,col,lab)=>{const pts=hs.map(v=>[X(v),Y(D.fd[String(v)][key])]);
      let o='<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('')+'" fill="none" stroke="'+col+'" stroke-width="2"/>';
      pts.forEach(p=>{o+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="3.2" fill="'+col+'"/>'});
      const q=pts[0];o+=T(q[0]+8,q[1]+(key==='err_forward'?-10:18),lab,{fs:11,fill:col,w:600});return o};
    s+=ln('err_forward','var(--c4)','one-sided: ×10 per decade')+ln('err_central','var(--acc)','central: ×100 per decade');
    el.innerHTML=RD.svg(w,h,s,'Finite-difference error against step')}

  const all=()=>{drawVan();drawFd()};
  RD.onAdv(all);RD.onAdvResize(all);all();
})();
// charts inside closed details have no width until opened: redraw everything when one opens
document.addEventListener('toggle',e=>{if(e.target.open)dispatchEvent(new Event('resize'))},true);
