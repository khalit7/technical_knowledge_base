// ---- Reading, section 5: consistency histories and the model ladder. Definitions mirrored in src/histories_def.py ----
window.DSF_H=(function(){
  const o=(p,s,e,f,v)=>({p,s,e,f,v});
  const HIST=[
    {id:'stale',t:'An old value after the write returned',ops:[o(1,0,2,'w',1),o(2,3,4,'r',0),o(2,6,7,'r',1)],
     story:'Ana\'s write has returned. Then Ben reads "New", and only later "Trip". This is section 2\'s stale read.',
     why:{lin:'The write ended before Ben\'s first read began, so that read must return "Trip".'},
     h:{causal:[1,'Ben had seen nothing that depends on the write, so the old title breaks no cause and effect.'],ryw:[1,'Ben wrote nothing, so there is no write of his own to miss.'],ev:[1,'Ben ends on "Trip", like everyone.']}},
    {id:'inversion',t:'New, then old, during a slow write',ops:[o(1,0,7,'w',1),o(2,1,2,'r',1),o(3,4,5,'r',0)],
     story:'The same slow write, but Ben reads "Trip", and after his read has returned, Cy reads "New". Each read alone would be fine.',
     why:{lin:'Ben\'s read of "Trip" ended before Cy\'s read began. So the write had taken effect by then, and Cy must see it.'},
     h:{causal:[1,'Cy knows nothing of Ben\'s read (they did not talk), so Cy may be behind.'],ryw:[1,'Nobody reads after a write of their own.'],ev:[1,'Later reads would all return "Trip".']}},
    {id:'causal',t:'One reader goes back to the older title',ops:[o(1,0,1,'w',1),o(2,2,3,'r',1),o(2,4,5,'w',2),o(3,6,7,'r',2),o(3,8,9,'r',1)],
     story:'Ana sets "Trip". Ben reads "Trip" and changes it to "Rome". Cy sees "Rome", and after that "Trip".',
     why:{lin:'Ben had read "Trip" before he set "Rome". So once "Rome" has been read, "Trip" is the old title.',seq:'Ben read "Trip" before he set "Rome", so "Trip" came first. Cy\'s last read would need "Trip" to be set again.'},
     h:{causal:[0,'Ben had read "Trip" when he set "Rome", so "Trip" could have led to "Rome". Cy sees them the wrong way round.'],ryw:[1,'Nobody reads after a write of their own.'],ev:[2,'Cy ends on "Trip", the others on "Rome". Allowed only if later reads agree.']}},
    {id:'own',t:'Your own write is missing',ops:[o(1,0,1,'w',1),o(1,2,3,'r',0),o(1,5,6,'r',1)],
     story:'Ana sets "Trip", reads "New", and later "Trip". She changed the title, refreshed, and the change was gone.',
     why:{lin:'Her read began after her own write had ended.',seq:'Her read comes after her own write in her own order, so it must return "Trip".'},
     h:{causal:[0,'Your own earlier write always comes before your later read.'],ryw:[0,'This is what read-your-writes forbids.'],ev:[1,'It ends on "Trip", and that is all eventual promises.']}},
    {id:'disagree',t:'Two readers see different orders',ops:[o(1,0,2,'w',1),o(2,0,2,'w',2),o(3,3,4,'r',1),o(3,5,6,'r',2),o(4,3,4,'r',2),o(4,5,6,'r',1)],
     story:'Ana sets "Trip" and Ben sets "Rome" at the same time. Cy sees "Trip", then "Rome". Di sees "Rome", then "Trip".',
     why:{lin:'No single order fits both readers.',seq:'Cy needs "Trip" to be set before "Rome"; Di needs the opposite. One order cannot do both.'},
     h:{causal:[1,'Neither writer had seen the other\'s title, so different readers may see the two in different orders.'],ryw:[1,'The writers read nothing here.'],ev:[2,'Cy and Di still differ. Allowed only if later reads agree.']}},
    {id:'ok',t:'As with one copy',ops:[o(1,0,2,'w',1),o(2,3,4,'r',1),o(3,5,6,'r',1)],
     story:'Ana sets the title to "Trip". Afterwards Ben and Cy both read "Trip".',
     h:{causal:[1,'Nothing is seen out of order.'],ryw:[1,'Nobody reads after a write of their own.'],ev:[1,'Everyone ends on "Trip".']}},
    {id:'overlap',t:'Old, then new, during a slow write',ops:[o(1,0,7,'w',1),o(2,1,2,'r',0),o(3,4,5,'r',1)],
     story:'Ana\'s write is still running. Ben reads "New", then Cy reads "Trip". While a write runs, either answer is allowed.',
     h:{causal:[1,'First the old title, then the new one: in order.'],ryw:[1,'Nobody reads after a write of their own.'],ev:[1,'Later reads would all return "Trip".']}}];
  function legal(seq){let v=0;for(const op of seq){if(op.f==='w')v=op.v;else if(op.v!==v)return false}return true}
  function check(ops,rt){const n=ops.length,used=new Array(n).fill(false),seq=[];let found=null;
    function ok(i){for(let j=0;j<n;j++){if(used[j]||j===i)continue;const a=ops[j],b=ops[i];
        if(a.p===b.p&&a.s<b.s)return false;if(rt&&a.e<b.s)return false}return true}
    (function rec(){if(found)return;if(seq.length===n){if(legal(seq))found=seq.slice();return}
      for(let i=0;i<n;i++){if(used[i]||!ok(i))continue;used[i]=true;seq.push(ops[i]);
        // prune: the prefix must already be legal
        if(legal(seq))rec();seq.pop();used[i]=false;if(found)return}})();
    return found}
  const TT=['New','Trip','Rome'],WHO=['','Ana','Ben','Cy','Di'];
  const lab=op=>(op.f==='w'?'set ':'read ')+TT[op.v];
  function svg(ops,W,o2){o2=o2||{};const ps=[...new Set(ops.map(x=>x.p))].sort(),tmax=Math.max(...ops.map(x=>x.e))+0.5,lx=40,rx=W-8,rh=34,H=ps.length*rh+30;
    const X=t=>lx+(rx-lx)*t/tmax;let g='';
    for(let t=0;t<=Math.floor(tmax);t++)g+='<line x1="'+X(t)+'" y1="4" x2="'+X(t)+'" y2="'+(H-22)+'" stroke="var(--line)" stroke-width="1"/>'+RD.t(X(t),H-8,String(t),{a:'middle',fs:11,fill:'var(--mute)'});
    ps.forEach((p,k)=>{g+=RD.t(4,14+k*rh+12,WHO[p],{fs:11.5,w:600})});
    ops.forEach((op,i)=>{const k=ps.indexOf(op.p),y=10+k*rh,x1=X(op.s),x2=X(op.e),isR=op.f==='r';
      g+='<g'+(isR&&o2.edit?' class="hl-op" data-i="'+i+'" style="cursor:pointer"':'')+'><rect x="'+x1+'" y="'+y+'" width="'+Math.max(8,x2-x1)+'" height="22" rx="5" fill="'+(isR?'var(--acc2)':'var(--open2)')+'" stroke="'+(isR?'var(--acc)':'var(--good)')+'" stroke-width="1.5"/>'+
        RD.t((x1+x2)/2,y+15,(x2-x1)<lab(op).length*6.3+6?TT[op.v]:lab(op),{a:'middle',fs:11.5,w:600})+'</g>'});
    return RD.svg(W,H,g+RD.t(4,H-8,'time',{fs:11,fill:'var(--mute)'}),'Timeline of who set or read the title, and when')}
  return {HIST,check,svg,lab,legal,WHO};
})();
// the history checker and the ladder, inline in Reading section 5 (the old Consistency lab)
(function(){
  const $=id=>document.getElementById(id);if(!$('hl-list'))return;
  const H=DSF_H;let cur=0,ops=null,edited=false;
  $('hl-list').innerHTML=H.HIST.map((h,i)=>'<button data-i="'+i+'">'+(i+1)+'. '+h.t+'</button>').join('');
  const more=()=>$('hl-more').checked;   // histories 5 to 7 and the sequential rung, for the closed box below
  function pick(i){cur=i;ops=H.HIST[i].ops.map(x=>Object.assign({},x));edited=false;
    [...$('hl-list').children].forEach((b,k)=>{b.classList.toggle('on',k===i);b.style.display=k<4||more()?'':'none'});draw()}
  const V=(v,t)=>v===1?'<span class="verd y">allowed</span>':v===0?'<span class="verd n">forbidden</span>':v===2?'<span class="verd q">so far</span>':'<span class="verd q">?</span>';
  function draw(){
    const h=H.HIST[cur],el=$('hl-svg');el.innerHTML=H.svg(ops,Math.min(760,RD.width(el)),{edit:1});
    $('hl-story').innerHTML=(edited?'<b>Edited.</b> You changed what a read returned. The original: ':'')+h.story;
    const lin=H.check(ops,true),seq=H.check(ops,false),why=edited?{}:(h.why||{});
    const ord=s=>s.map(x=>H.WHO[x.p]+' '+H.lab(x).replace(/^set/,'sets').replace(/^read/,'reads')).join('; ');
    const rows=[
      ['Linearizable',lin?1:0,lin?'An order that agrees with the clock exists (below).':(why.lin||'No order agrees with both the clock and what the reads returned.')],
      ['Sequential',seq?1:0,seq?(lin?'It is linearizable, so it is sequential too.':'An order exists if the clock is ignored (below).'):(why.seq||'No single order keeps each person\'s own sequence.')],
      ['Causal',edited?-1:h.h.causal[0],edited?'Worked out by hand for the histories as given only.':h.h.causal[1]],
      ['Read-your-writes',edited?-1:h.h.ryw[0],edited?'Worked out by hand for the histories as given only.':h.h.ryw[1]],
      ['Eventual',edited?-1:h.h.ev[0],edited?'Worked out by hand for the histories as given only.':h.h.ev[1]]];
    $('hl-vt').innerHTML=rows.filter(r=>more()||r[0]!=='Sequential').map(r=>'<div class="rung '+(r[1]===1?'y':r[1]===0?'n':'q')+'"><div><b>'+r[0]+'</b></div><div>'+V(r[1])+'</div><div>'+r[2]+'</div></div>').join('');
    $('hl-ord').innerHTML=(lin?'An order that works: '+ord(lin)+'.':!more()?'All orders were tried; none agrees with both the clock and the reads.':seq?'An order that works if the clock is ignored: '+ord(seq)+'.':'All orders were tried; none works.');
  }
  $('hl-more').addEventListener('change',()=>pick(more()||cur<4?cur:0));
  $('hl-list').addEventListener('click',e=>{const b=e.target.closest('button');if(b)pick(+b.dataset.i)});
  $('hl-svg').addEventListener('click',e=>{const g=e.target.closest('.hl-op');if(!g)return;const op=ops[+g.dataset.i];
    const vals=[0,...new Set(ops.filter(x=>x.f==='w').map(x=>x.v))].sort();op.v=vals[(vals.indexOf(op.v)+1)%vals.length];edited=true;draw()});
  RD.onRender(()=>draw());RD.onResize(draw);
  pick(0);
})();
