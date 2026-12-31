// ---- Static figure: section 5, pageable against pinned copy ----
(function(){
  const $=id=>document.getElementById(id);
  const W=el=>Math.min(860,RD.width(el));
  // section 5: one host-to-GPU copy, pageable against pinned
  function pin(){const el=$('vm-pin');if(!el)return;const w=W(el),nar=w<560,m=2;
    let b='<defs><marker id="vmp-ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
    const bw=nar?(w-2*m)*.215:(w-2*m)*.22,gap=((w-2*m)-3*bw)/2,bh=40;
    const box=(x,y,l1,l2,c,dim)=>'<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+bw.toFixed(1)+'" height="'+bh+'" rx="4" fill="'+c+'" fill-opacity="'+(dim?.06:.22)+'" stroke="'+c+'"'+(dim?' stroke-dasharray="4 3"':'')+'/>'+RD.t((x+bw/2).toFixed(1),y+17,l1,{a:'middle',fs:nar?10.5:11.5,w:600,fill:'var(--ink)'})+RD.t((x+bw/2).toFixed(1),y+32,l2,{a:'middle',fs:10.5,fill:'var(--mute)'});
    const arr=(x1,x2,y,l)=>'<line x1="'+x1.toFixed(1)+'" y1="'+y+'" x2="'+x2.toFixed(1)+'" y2="'+y+'" stroke="var(--mute)" stroke-width="1.5" marker-end="url(#vmp-ar)"/>'+RD.t(((x1+x2)/2).toFixed(1),y-6,l,{a:'middle',fs:10.5,fill:'var(--ink)'});
    const X=k=>m+k*(bw+gap);
    b+=RD.t(m,14,nar?'Pageable (default): two copies':'Pageable tensor (default): two copies, the call waits',{fs:11.5,w:600,fill:'var(--bad)'});
    b+=box(X(0),22,'tensor',nar?'pageable':'pageable RAM','var(--c3)')+arr(X(0)+bw+2,X(1)-2,42,nar?'memcpy':'CPU memcpy')+box(X(1),22,'staging',nar?'pinned':'pinned, driver-owned','var(--c4)')+arr(X(1)+bw+2,X(2)-2,42,'DMA')+box(X(2),22,'GPU','memory','var(--c1)');
    const y2=100;
    b+=RD.t(m,y2-8,nar?'Pinned (pin_memory=True): one copy':'Pinned tensor (pin_memory=True): one DMA, can overlap compute',{fs:11.5,w:600,fill:'var(--good)'});
    b+=box(X(0),y2,'tensor',nar?'pinned':'pinned RAM','var(--c4)')+arr(X(0)+bw+2,X(2)-2,y2+20,nar?'DMA, async':'DMA, non_blocking=True')+box(X(2),y2,'GPU','memory','var(--c1)');
    el.innerHTML=RD.svg(w,y2+bh+6,b,'Pageable memory is copied to a pinned staging buffer before DMA; pinned memory is copied by DMA directly');}
  pin();RD.onRender(pin,'t-adv');RD.onResize(pin,'t-adv');
})();
