// ---- Advanced A4: the chord figure (from lesson 10) ----
(function(){
  const T=CO.T,$=id=>document.getElementById(id);
  const reg=f=>{RD.onAdv(f);RD.onAdvResize(f);try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}};
  const stat=(k,v,d)=>RD.stat(k,v,d);
  const M=CO.minus;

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

})();
