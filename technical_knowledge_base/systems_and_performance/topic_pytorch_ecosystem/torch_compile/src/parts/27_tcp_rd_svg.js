// ---- Advanced A3: the partitioner trade-off, a static SVG drawn at the measured width (the shape grid and the phase bars went to lesson 17) ----
(function(){
  const {$,esc}=TU,D=TCP;if(!$('t-read'))return;
  const T=RD.t;
  // ---------- partitioner trade-off ----------
  const PK=[['default','default_partition'],['mincut_1.0','min-cut, budget 1.0'],['mincut_0.5','budget 0.5'],['mincut_0.2','budget 0.2'],['mincut_0.0','budget 0.0']];
  function part(){
    const el=$('tcp-part-svg');if(!el)return;const w=Math.min(RD.width(el),760),nar=w<520,B=D.aot.block;
    const L=46,R=nar?14:24,Tp=14,H=nar?220:240,Bt=40,pw=w-L-R,ph=H-Tp-Bt;
    const xmax=9,ymin=80,ymax=140,X=v=>L+pw*v/xmax,Y=v=>Tp+ph*(1-(v-ymin)/(ymax-ymin));let s='';
    for(let v=0;v<=xmax;v+=nar?3:1){s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+Tp+'" y2="'+(Tp+ph)+'" stroke="var(--line)"/>'+T(X(v),Tp+ph+14,String(v),{a:'middle',fs:11,fill:'var(--mute)'})}
    for(let v=ymin;v<=ymax;v+=20){s+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+T(L-6,Y(v)+4,String(v),{a:'end',fs:11,fill:'var(--mute)'})}
    s+=T(L+pw/2,H-6,'activation bytes kept for backward (MB)',{a:'middle',fs:11,fill:'var(--mute)'});
    s+='<text x="12" y="'+(Tp+ph/2)+'" font-size="11" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 12 '+(Tp+ph/2)+')">backward ops</text>';
    const pts=PK.map(([k])=>[X(B[k].saved_bytes_activations/1e6),Y(B[k].bw_ops)]);
    s+='<polyline points="'+pts.map(p=>p.map(v=>v.toFixed(1)).join(',')).join(' ')+'" fill="none" stroke="var(--acc)" stroke-width="1.5" stroke-dasharray="4 3"/>';
    PK.forEach(([k,n],i)=>{const [x,y]=pts[i],m=B[k].saved_bytes_activations/1e6;
      s+='<circle cx="'+x+'" cy="'+y+'" r="5.5" fill="'+(i?'var(--c3)':'var(--c2)')+'" stroke="var(--bg)" stroke-width="1.5"/>';
      const lab=esc(n)+': '+m.toFixed(2)+' MB, '+B[k].bw_ops+' ops';
      const right=x<L+pw*0.55, dy=k==='mincut_0.2'||k==='mincut_1.0'||k==='default'?16:-9;
      s+=T(right?x+9:x-9,y+dy,nar?esc(n.replace('min-cut, ','')):lab,{a:right?'start':'end',fs:11,fill:'var(--ink)'})});
    el.innerHTML=RD.svg(w,H,s,'Bytes saved for backward against backward ops for five partitioner settings on one block');
    $('tcp-part-note').textContent='One block, training, (8, 64, 256), CPU, torch 2.14.1 (exp/aot.py). Bytes of activations kept for backward; parameters and the block input are excluded (kept anyway). Recomputed ops per cut: '+PK.map(([k,n])=>n+' '+B[k].recomputed.length).join(', ')+'.';
  }
  function all(){part()}
  RD.onRender(all);RD.onResize(all);all();
})();
