// ---- Reading tab: measured figures (durability, lock recordings, contention benchmark, long transaction) ----
(function(){
  const X=TXD.extras,esc=RD.esc,$=id=>document.getElementById(id);
  const fmt=n=>Number(n).toLocaleString('en-US');
  // recorded lock traces with a mode switch
  function traceSeg(segId,boxId){const seg=$(segId),box=$(boxId);if(!seg||!box)return;
    const draw=k=>{TX.render(box,X.traces[k].tr)};RD.seg(seg,draw);draw(seg.querySelector('button.on').dataset.m)}
  traceSeg('rd-jobs-mode','rd-jobs');traceSeg('rd-lq-mode','rd-lq');traceSeg('rd-dl-mode','rd-dl');
  // long transaction tiles
  const L=X.long_tx;
  if($('rd-long')){
    const pages=b=>Math.round(b/8192);
    $('rd-long').innerHTML=
      RD.stat('Table size, nothing held open',fmt(L.control.size)+' B',pages(L.control.size)+' page after '+fmt(L.updates)+' updates')+
      RD.stat('Table size, one idle transaction open',fmt(L.size_held)+' B',pages(L.size_held)+' pages after the same updates')+
      RD.stat('VACUUM while it was open','removed '+fmt(L.vacuum_held.removed),fmt(L.vacuum_held.dead_not_removable)+' dead but not yet removable')+
      RD.stat('VACUUM after it ended','removed '+fmt(L.vacuum_after.removed),'file size unchanged: '+fmt(L.size_after)+' B')+
      RD.stat('20,000 updates took',L.update_s_held+' s','against '+L.control.update_s+' s with nothing held')+
      RD.stat('Reading Ines\'s one row (median)',Math.round(L.lat_held_us)+' &micro;s','against '+Math.round(L.control.lat_us)+' &micro;s, and '+Math.round(L.lat_after_us)+' &micro;s after VACUUM');
    // the note is static HTML (20_read_h.html)
  }
})();
