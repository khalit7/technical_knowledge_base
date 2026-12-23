// ---- Reading tab: static figures drawn at the measured width (SSI pivot, outbox; the snapshot, lock queue, deadlock and long-transaction figures moved to lesson 10 on 2026-12-23) ----
// Values are the recorded ones (src/inputs/*.json, via TXD) or labels; nothing moves until the reader acts.
window.TXF=(function(){
  const esc=RD.esc;
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' font-size="'+(o.fs||11.5)+'"'+(o.fill?' fill="'+o.fill+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.mono?' font-family="ui-monospace,Menlo,Consolas,monospace"':'')+'>'+esc(s)+'</text>'};
  const R=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+(o.fill||'var(--soft)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};
  let mk=0;
  // an arrow from (x1,y1) to (x2,y2); optional curve offset c (perpendicular bulge)
  function A(x1,y1,x2,y2,o){o=o||{};const id='txm'+(++mk),col=o.col||'var(--mute)';
    let d;if(o.c){const mx=(x1+x2)/2,my=(y1+y2)/2,dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy)||1;d='M'+x1+' '+y1+' Q'+(mx-dy/L*o.c).toFixed(1)+' '+(my+dx/L*o.c).toFixed(1)+' '+x2+' '+y2}
    else d='M'+x1+' '+y1+' L'+x2+' '+y2;
    return '<defs><marker id="'+id+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="'+col+'"/></marker></defs>'+
      '<path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="'+(o.sw||1.5)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+' marker-end="url(#'+id+')"/>'};
  const svg=(w,h,body,label)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(label||'')+'">'+body+'</svg>';
  // horizontal bars, label on its own line above each bar (wraps nothing, fits any width)
  // groups: [{title, rows:[{label, v, col, txt, hl}]}], opts {max}
  function hbars(el,groups,opts){opts=opts||{};const w=RD.width(el);const vw=58;
    const gmax=opts.max||Math.max(1e-9,...groups.flatMap(g=>g.rows.map(r=>r.v)));
    let y=4,b='';
    groups.forEach(g=>{const mx=opts.perGroup?Math.max(1e-9,...g.rows.map(r=>r.v)):gmax;if(g.title){b+=T(0,y+12,g.title,{w:600,fill:'var(--mute)',fs:11.5});y+=20}
      const wide=w>=640,lw=wide?Math.min(w*0.45,12+6.4*Math.max(...g.rows.map(r=>r.label.length))):0;
      g.rows.forEach(r=>{b+=T(0,y+12,r.label,{fs:11.5,w:r.hl?600:400});if(!wide)y+=16;else y+=2;
        const tw=w-vw-4-lw,bw=Math.max(2,tw*r.v/mx);b+=R(lw,y,tw,12,{fill:'var(--soft)',stroke:'none',rx:3})+R(lw,y,bw,12,{fill:r.col,stroke:'none',rx:3})+T(w,y+10.5,r.txt,{a:'end',fs:11.5,w:600});y+=wide?18:20});
      y+=4});
    el.innerHTML=svg(w,y,b,opts.label);
  }
  return {T,R,A,svg,hbars};
})();
// ---- section 4: SSI's dangerous structure on the read-only anomaly ----
(function(){
  const el=document.getElementById('tx-ssi');if(!el)return;
  function draw(){const w=Math.max(280,RD.width(el)),{T,R,A,svg}=TXF;
    const nw=Math.min(140,(w-80)/3),nh=44,y=18,gapx=(w-3*nw)/2;
    const xs=[0,nw+gapx,2*(nw+gapx)];
    const N=w<470?[['C report','read-only'],['A purchase','pivot'],['B close','batch 1']]:[['C','report (read-only)'],['A','purchase: pivot'],['B','close batch 1']];
    let b='';
    N.forEach(([k,s],i)=>{const pv=i===1;b+=R(xs[i],y,nw,nh,pv?{fill:'var(--acc2)',stroke:'var(--acc)',sw:2}:{})+T(xs[i]+nw/2,y+18,k,{a:'middle',w:600,fs:12.5})+T(xs[i]+nw/2,y+34,s,{a:'middle',fs:11.5,fill:pv?'var(--acc)':'var(--mute)',w:pv?600:400})});
    b+=A(xs[0]+nw,y+nh/2,xs[1]-2,y+nh/2,{col:'var(--bad)',sw:2})+T((xs[0]+nw+xs[1])/2,y+nh/2-6,'rw',{a:'middle',fill:'var(--bad)',w:600});
    b+=A(xs[1]+nw,y+nh/2,xs[2]-2,y+nh/2,{col:'var(--bad)',sw:2})+T((xs[1]+nw+xs[2])/2,y+nh/2-6,'rw',{a:'middle',fill:'var(--bad)',w:600});
    b+=A(xs[2]+nw/2,y+nh+2,xs[0]+nw/2,y+nh+2,{c:-34,col:'var(--mute)'})+T(w/2,y+nh+40,'wr: C saw B’s close',{a:'middle',fill:'var(--mute)'});
    b+=T(w/2,y+nh+58,'C before A before B before C: a cycle, so Postgres aborts the pivot A (40001)',{a:'middle',fs:11.5,w:600,fill:'var(--ink)'});
    el.innerHTML=svg(w,y+nh+66,b,'Dependency cycle C to A to B to C with A as the pivot');
    // the last line is too long at phone width: shorten it
    if(w<470){el.innerHTML=svg(w,y+nh+66,b.replace('C before A before B before C: a cycle, so Postgres aborts the pivot A (40001)','A cycle: Postgres aborts the pivot A (40001)'),'Dependency cycle C to A to B to C with A as the pivot')}
  }
  draw();RD.onRender(draw);RD.onResize(draw);
})();
// ---- section 11: the transactional outbox ----
(function(){
  const el=document.getElementById('tx-outbox');if(!el)return;
  function draw(){const w=Math.max(280,RD.width(el)),{T,R,A,svg}=TXF;let b='';
    const tx=['UPDATE credits ... - 10','INSERT INTO messages ...','INSERT INTO outbox (event)'];
    const relay=['SELECT ... FROM outbox','FOR UPDATE SKIP LOCKED','publish, then mark sent'];
    const q=['queue','consumers must be','idempotent (at least once)'];
    const boxes=[['One transaction: BEGIN ... COMMIT',tx,'var(--acc)'],['Relay process',relay,'var(--line)'],['Queue',q,'var(--line)']];
    if(w>=640){const bw=(w-60)/3,bh=86;boxes.forEach(([h,ls,c],i)=>{const x=i*(bw+30);b+=R(x,4,bw,bh,{fill:i?'var(--soft)':'var(--acc2)',stroke:c,sw:i?1:1.5})+T(x+8,20,h,{w:600,fs:11.5});
        ls.forEach((l,j)=>b+=T(x+8,40+j*16,l,{fs:11.5,mono:i<2}));if(i)b+=A(x-28,4+bh/2,x-2,4+bh/2,{col:'var(--mute)'})});
      el.innerHTML=svg(w,bh+10,b,'Outbox: one transaction, a relay, a queue')}
    else{const bh=80,g=26;let y=4;boxes.forEach(([h,ls,c],i)=>{b+=R(0,y,w,bh,{fill:i?'var(--soft)':'var(--acc2)',stroke:c,sw:i?1:1.5})+T(8,y+16,h,{w:600,fs:11.5});
        ls.forEach((l,j)=>b+=T(8,y+34+j*15,l,{fs:11.5,mono:i<2}));if(i)b+=A(w/2,y-g+1,w/2,y-1,{col:'var(--mute)'});y+=bh+g});
      el.innerHTML=svg(w,y-g+4,b,'Outbox: one transaction, a relay, a queue')}
  }
  draw();RD.onRender(draw);RD.onResize(draw);
})();
