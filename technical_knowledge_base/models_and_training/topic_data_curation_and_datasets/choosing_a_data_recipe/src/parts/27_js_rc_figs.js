// ---- Reading: Fig. 1 (the pipeline's measured steps, by verdict) and Fig. 2 (the bake-off, one measure at a time) ----
(function(){
  const D=window.RCD;if(!D||!window.RD)return;
  const esc=RD.esc;
  const VC={'better':'var(--good)','worse':'var(--bad)','inflated':'var(--bad)','cannot tell':'var(--mute)','split':'var(--c4)','measured':'var(--c6)','pending':'var(--dim)'};
  const VW={'better':'\u2713 better','worse':'\u2717 worse','inflated':'\u2717 score inflated','cannot tell':'? cannot tell','split':'\u21c6 split','measured':'counted','pending':'pending'};
  // Fig. 1
  const map=document.getElementById('rc-map'),det=document.getElementById('rc-mapd');
  if(map&&det){
    let h='',g='';
    D.steps.forEach((s,i)=>{
      if(s.group!==g){g=s.group;h+='<div class="grp">'+esc(g)+'</div>'}
      h+='<button type="button" data-i="'+i+'" style="--vc:'+VC[s.verdict]+'" aria-label="Lesson '+s.lesson+': '+esc(s.short)+', '+s.verdict+'"><b>Lesson '+s.lesson+'</b>'+esc(s.short)+'<br><i>'+VW[s.verdict]+'</i></button>';
    });
    map.innerHTML=h;
    const show=i=>{const s=D.steps[i];
      map.querySelectorAll('button').forEach(b=>b.classList.toggle('on',+b.dataset.i===i));
      det.innerHTML='<b>Lesson '+s.lesson+': '+esc(s.step)+'</b>'+(s.draft?' <span class="small mute">(lesson in review: numbers may change)</span>':'')+
        '<br><span class="mute">Against:</span> '+esc(s.against)+'<br><span class="mute">Measured:</span> '+esc(s.result)+
        '<br><span class="mute">Verdict:</span> <b style="color:'+VC[s.verdict]+'">'+VW[s.verdict]+'</b>'+(s.note?' ('+esc(s.note)+')':'')};
    map.addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(+b.dataset.i)});
    show(0);
  }
  // Fig. 2
  const host=document.getElementById('rc-bake-svg'),chips=document.getElementById('rc-bake-m'),cap=document.getElementById('rc-bake-cap');
  if(!host||!chips)return;
  let cur='bpb_c4_domains';
  chips.innerHTML=D.meas.map(m=>'<button type="button" data-m="'+m.key+'"'+(m.key===cur?' class="on"':'')+'>'+esc(m.label.replace(' bits per byte',''))+(m.role==='contrast'?' (contrast)':'')+'</button>').join('');
  chips.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;cur=b.dataset.m;chips.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));draw()});
  function draw(){
    const m=D.meas.find(x=>x.key===cur),W=RD.width(host),rowH=30,L=Math.min(150,W*0.36),R=16,T=22;
    const arms=D.arms.filter(a=>a.runs.some(r=>r[cur]!=null));
    if(!arms.length){host.innerHTML='<p class="small mute">No run has this measure yet (pending).</p>';cap.textContent='';return}
    const vs=[].concat(...arms.map(a=>a.runs.map(r=>r[cur]).filter(v=>v!=null)));
    let lo=Math.min(...vs),hi=Math.max(...vs);if(m.chance!=null){lo=Math.min(lo,m.chance)}
    const pad=(hi-lo)*0.08||0.01;lo-=pad;hi+=pad;
    const H=T+arms.length*rowH+30,x=v=>L+(v-lo)/(hi-lo)*(W-L-R);
    const best=D.best[cur]||[];
    let s='';
    const ticks=5;for(let k=0;k<=ticks;k++){const v=lo+(hi-lo)*k/ticks;s+='<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+T+'" y2="'+(H-26)+'" stroke="var(--line)"/>'+RD.t(x(v),H-10,v.toFixed(m.key.startsWith('bpb')?2:3),{a:'middle',fill:'var(--mute)',fs:11})}
    if(m.chance!=null)s+='<line x1="'+x(m.chance)+'" x2="'+x(m.chance)+'" y1="'+(T-8)+'" y2="'+(H-26)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+RD.t(x(m.chance)+3,T-10,'chance '+m.chance,{fill:'var(--mute)',fs:11});
    s+=RD.t(W-R,T-10,m.lower?'\u2190 better (lower)':'better (higher) \u2192',{a:'end',fill:'var(--mute)',fs:11});
    arms.forEach((a,i)=>{
      const y=T+i*rowH+rowH/2,v=a.runs.map(r=>r[cur]).filter(v=>v!=null),mu=v.reduce((p,q)=>p+q,0)/v.length,isB=best.includes(a.key);
      s+=RD.t(L-8,y+4,(isB?'\u2605 ':'')+a.short,{a:'end',fs:12,w:isB?650:400,fill:isB?'var(--good)':'var(--ink)'});
      s+='<line x1="'+x(mu)+'" x2="'+x(mu)+'" y1="'+(y-10)+'" y2="'+(y+10)+'" stroke="'+a.col+'" stroke-width="3"/>';
      v.forEach(q=>{s+='<circle cx="'+x(q)+'" cy="'+y+'" r="4.5" fill="'+a.col+'" fill-opacity=".55" stroke="'+a.col+'"/>'});
    });
    host.innerHTML=RD.svg(W,H,s,'Bake-off: '+m.label+' per training set, one dot per seed');
    const nm=k=>D.arms.find(a=>a.key===k).name;
    cap.innerHTML='<b>'+esc(m.label)+'</b>'+(m.role==='contrast'?' (a contrast, biased toward text like itself)':' (main measure)')+': best mean '+esc(best.length?nm(best[0]):'')+
      (best.length>1?'; cannot be told from it: '+best.slice(1).map(k=>esc(nm(k))).join(', '):'; every other arm is told apart from it')+
      (m.floor==null?'. Floor pending (FineWeb rows need three seeds on this set).':'. Spread floor '+m.floor.toFixed(4)+'.');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();
