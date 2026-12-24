// ---- Reading tab, part 3 (2026-10-24 rebuild): similarity example (the smaller-vectors slider moved to lesson 6, 2026-12-24; the hero and the batch matrix became the 3D stages Fig. 1 and Fig. 3, 2026-11-06) ----
(function(){
  const E=window.EMB,esc=RD.esc;
  const draws=[];const reg=f=>{draws.push(f);RD.onRender(f,'t-adv')};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}),'t-adv');
  // ---------- similarity worked example
  reg(function(){const el=document.getElementById('emb-sim-svg');if(!el)return;
    const W=Math.max(280,Math.min(RD.width(el),520)),pad=30,sx=(W-2*pad)/2.3,H=Math.round(1.12*sx+pad+24);
    const X=v=>pad+(v+0.1)*sx,Y=v=>H-pad-(v+0.05)*sx;let s='';
    s+='<line x1="'+X(-0.1)+'" y1="'+Y(0)+'" x2="'+X(2.2)+'" y2="'+Y(0)+'" stroke="var(--line)"/><line x1="'+X(0)+'" y1="'+Y(-0.05)+'" x2="'+X(0)+'" y2="'+Y(1.15)+'" stroke="var(--line)"/>';
    let arc='';for(let a=0;a<=90;a+=3){const r=a*Math.PI/180;arc+=(a?' L':'M')+X(Math.cos(r)).toFixed(1)+','+Y(Math.sin(r)).toFixed(1)}
    s+='<path d="'+arc+'" fill="none" stroke="var(--mute)" stroke-dasharray="3 3"/>'+RD.t(X(0.87)+6,Y(0.5),'length 1',{fs:11,fill:'var(--mute)'});
    const vec=(x,y,c,w)=>{const a=Math.atan2(-(Y(y)-Y(0)),X(x)-X(0)),ex=X(x),ey=Y(y),hx=ex-9*Math.cos(a),hy=ey+9*Math.sin(a);
      return '<line x1="'+X(0)+'" y1="'+Y(0)+'" x2="'+hx.toFixed(1)+'" y2="'+hy.toFixed(1)+'" stroke="'+c+'" stroke-width="'+(w||2)+'"/><path d="M'+ex.toFixed(1)+','+ey.toFixed(1)+' L'+(hx-4.5*Math.sin(a)).toFixed(1)+','+(hy-4.5*Math.cos(a)).toFixed(1)+' L'+(hx+4.5*Math.sin(a)).toFixed(1)+','+(hy+4.5*Math.cos(a)).toFixed(1)+' Z" fill="'+c+'"/>'};
    s+=vec(2,0,'var(--c2)',3)+vec(1,0,'var(--c3)',2)+vec(0,1,'var(--c4)',2)+vec(0.6,0.8,'var(--acc)',2.5);
    s+=RD.t(X(0.6)+6,Y(0.8)-4,'q (0.6, 0.8)',{fs:12,w:600,fill:'var(--acc)'});
    s+=RD.t(X(0)+6,Y(1)-6,'d₂: dot 0.8, cos 0.8',{fs:11.5,fill:'var(--c4)'});
    s+=RD.t(X(1),Y(0)+16,'d₁: dot 0.6, cos 0.6',{fs:11.5,a:'middle',fill:'var(--c3)'});
    s+=RD.t(X(2),Y(0)-8,'d₃: dot 1.2, cos 0.6',{fs:11.5,a:'end',fill:'var(--c2)'});
    el.innerHTML=RD.svg(W,H,s,'dot product against cosine on three documents')});
})();
