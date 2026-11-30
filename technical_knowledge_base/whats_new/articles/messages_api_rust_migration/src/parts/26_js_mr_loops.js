// Section 5: the web-search bug through the three nested loops, seven steps (step list sx-loops in 20_read_d.html).
// Redrawn from the article's Figures 10 to 14; positions are schematic, the events and their order are the article's.
(function(){
  const el=document.getElementById('mr-loops-svg');if(!el)return;
  const cap=document.getElementById('mr-loops-cap');
  const NAMES=['A new kind of record','Inner loop: reproduce','Inner loop: make them match','The seam: review','Memory loop: a note','Outer loop: production decides','Memory loop: permanent checks'];
  // where the bug's marker sits: m memory, o outer, i inner, s seam; and what the card says at that step
  const AT=['o','i','i','s','m','o','m'];
  const NOTE=[['new fingerprint → coordinator → worker','neutral'],['input check under 1 s: differs as recorded','neutral'],['copied text: prompts match, check passes','good'],['rejected: throwaway code','bad'],['note: decision, reason, right fix','neutral'],['fix deployed: fingerprint gone?','good'],['CLAUDE.md rules, drift tests, lints, merge check','good']];
  function draw(i){
    const W=RD.width(el),narrow=W<480,H=narrow?330:320,pad=narrow?10:16;
    // bands: the memory loop's own strip at the bottom (below the outer loop), the outer loop's strip below the inner loop
    const oy=44,oh=H-oy-46,iy=oy+48,ih=oy+oh-iy-62;
    const R=[{k:'m',x:0,y:0,w:W,h:H,l:'Memory loop',d:narrow?'rules every agent reads':'corrections become rules, checks, tests'},
             {k:'o',x:pad,y:oy,w:W-2*pad,h:oh,l:'Outer loop',d:narrow?'shadowed traffic, hours':'shadowed live traffic, hours or days'},
             {k:'i',x:2*pad,y:iy,w:W-4*pad,h:ih,l:'Inner loop',d:narrow?'sandbox, under 1 s':'sandbox, local checks under a second'}];
    const act=AT[i];let s='';
    R.forEach(r=>{const a=act===r.k||(act==='s'&&r.k==='i');
      s+='<rect x="'+(r.x+1)+'" y="'+(r.y+1)+'" width="'+(r.w-2)+'" height="'+(r.h-2)+'" rx="14" fill="'+(a?'var(--acc)':'var(--card)')+'" fill-opacity="'+(a?.1:1)+'" stroke="'+(a?'var(--acc)':'var(--line)')+'" stroke-width="'+(a?2:1)+'"'+(r.k==='i'&&act==='s'?' stroke-dasharray="6 4"':'')+'/>';
      s+=RD.t(r.x+12,r.y+19,r.l,{fs:12.5,w:600,fill:a?'var(--acc)':'var(--ink)'})+RD.t(r.x+12,r.y+35,r.d,{fs:11.5,fill:'var(--mute)'})});
    const seamY=iy+ih;
    s+=RD.t(W/2,seamY+(act==='s'?38:17),'seam: pull-request review',{a:'middle',fs:11.5,fill:act==='s'?'var(--bad)':'var(--mute)',w:act==='s'?600:400});
    // the tag's line: inner centre, on the seam, the outer strip, the memory strip
    const ty={i:iy+ih/2+18,s:seamY+8,o:oy+oh-14,m:H-15}[act];
    const n=NOTE[i],col=n[1]==='bad'?'var(--bad)':n[1]==='good'?'var(--good)':'var(--ink)';
    const tw=Math.min(W-40,n[0].length*(narrow?6.2:6.7)+24),tx=W/2-tw/2+8;
    s+='<g class="rd-new"><circle cx="'+(tx-10)+'" cy="'+(ty-4)+'" r="7" fill="var(--bad)"/>';
    s+='<rect x="'+tx+'" y="'+(ty-16)+'" width="'+tw+'" height="24" rx="12" fill="var(--card)" stroke="'+col+'"/>'+RD.t(tx+tw/2,ty,n[0],{a:'middle',fs:narrow?11:12,fill:col,w:600})+'</g>';
    el.innerHTML=RD.svg(W,H,s,'Three nested loops, step '+(i+1)+' of 7: '+NAMES[i]);
    cap.textContent='Step '+(i+1)+' of 7: '+NAMES[i]+'.';
  }
  const A=RD.anim({card:'mr-loops',ctl:'mr-loops-ctl',n:7,draw:draw,ms:4500,label:'Loop step',list:'sx-loops'});
  RD.onResize(()=>A.redraw());
})();
