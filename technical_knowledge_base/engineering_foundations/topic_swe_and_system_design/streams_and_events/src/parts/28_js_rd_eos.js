// ---- Advanced A4: what a Kafka transaction covers (static diagram) ----
(function(){
  const $=id=>document.getElementById(id);
  const T=RD.t;
  const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="7" fill="'+(o.fill||'var(--soft)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/>'};
  const defs='<defs><marker id="rvar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';
  const arr=(x1,y1,x2,y2,c)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(c||'var(--mute)')+'" stroke-width="1.6" marker-end="url(#rvar)"/>';

  // ---------- Kafka transaction scope ----------
  function eos(){const el=$('rd-eos');if(!el)return;const W=Math.max(300,Math.min(860,RD.width(el)));const wide=W>=640;let b=defs;
    if(wide){const y=34,h=46;
      b+=box(1,y+40,150,h)+T(10,y+60,'input topic A',{fs:12,w:600})+T(10,y+76,'offset 41 read',{fs:11,fill:'var(--mute)'});
      b+=box(190,y+40,170,h,{stroke:'var(--acc)',sw:2})+T(200,y+60,'stream processor',{fs:12,w:600})+T(200,y+76,'read, compute, write',{fs:11,fill:'var(--mute)'});
      const tx=400,tw=W-tx-2;
      b+=box(tx,y-26,tw,150,{fill:'none',stroke:'var(--good)',sw:1.6,dash:1})+T(tx+10,y-10,'one Kafka transaction: visible together or not at all',{fs:11.5,w:600,fill:'var(--good)'});
      b+=box(tx+12,y+2,tw-24,40)+T(tx+22,y+20,'output topic B: records',{fs:12,w:600})+T(tx+22,y+35,'idempotent producer: (producer id, seq)',{fs:11,fill:'var(--mute)'});
      b+=box(tx+12,y+54,tw-24,40)+T(tx+22,y+72,'__consumer_offsets: "A at 42"',{fs:12,w:600})+T(tx+22,y+87,'sendOffsetsToTransaction',{fs:11,fill:'var(--mute)'});
      b+=box(tx,y+138,tw,44,{stroke:'var(--bad)'})+T(tx+10,y+156,'send e-mail, write Postgres: outside',{fs:12,w:600,fill:'var(--bad)'})+T(tx+10,y+172,'at-least-once: deduplicate on an id',{fs:11,fill:'var(--mute)'});
      b+=arr(152,y+63,188,y+63)+arr(362,y+55,tx+10,y+22)+arr(362,y+70,tx+10,y+74)+arr(362,y+80,tx-2,y+158,'var(--bad)');
      el.innerHTML=RD.svg(W,y+186,b,'What a Kafka transaction covers')}
    else{const x=1,w=W-2;let y=2;
      b+=box(x,y,w,40)+T(x+10,y+17,'input topic A',{fs:12,w:600})+T(x+10,y+33,'offset 41 read',{fs:11,fill:'var(--mute)'});y+=40;b+=arr(40,y+2,40,y+18);y+=20;
      b+=box(x,y,w,40,{stroke:'var(--acc)',sw:2})+T(x+10,y+17,'stream processor',{fs:12,w:600})+T(x+10,y+33,'read, compute, write',{fs:11,fill:'var(--mute)'});y+=40;b+=arr(40,y+2,40,y+18);y+=20;
      b+=box(x,y,w,128,{fill:'none',stroke:'var(--good)',sw:1.6,dash:1})+T(x+10,y+16,'one Kafka transaction',{fs:11.5,w:600,fill:'var(--good)'});
      b+=box(x+10,y+24,w-20,44)+T(x+20,y+42,'output topic B: records',{fs:12,w:600})+T(x+20,y+58,'idempotent: (producer id, seq)',{fs:11,fill:'var(--mute)'});
      b+=box(x+10,y+76,w-20,44)+T(x+20,y+94,'__consumer_offsets: "A at 42"',{fs:12,w:600})+T(x+20,y+110,'sendOffsetsToTransaction',{fs:11,fill:'var(--mute)'});y+=136;
      b+=box(x,y,w,44,{stroke:'var(--bad)'})+T(x+10,y+18,'e-mail, Postgres: outside',{fs:12,w:600,fill:'var(--bad)'})+T(x+10,y+35,'at-least-once: deduplicate on an id',{fs:11,fill:'var(--mute)'});y+=46;
      el.innerHTML=RD.svg(W,y,b,'What a Kafka transaction covers')}}

  RD.onRenderAdv(eos);RD.onResizeAdv(eos);eos();
})();
