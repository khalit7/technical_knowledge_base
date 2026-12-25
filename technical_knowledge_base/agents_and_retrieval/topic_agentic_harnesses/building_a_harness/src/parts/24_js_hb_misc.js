// ---- A7: error-message experiment bars ----
(function(){
  const H=window.HB, el=document.getElementById('hb-aci-bars'); if(!H||!H.aci||!el)return; const esc=RD.esc;
  const rows=H.aci.haiku_nothink||[]; if(!rows.length)return;
  const n=rows.length, lv=[['terse','"Edit failed."','var(--c2)'],['native','the applier\'s own message','var(--c5)'],['instructive','our diagnosis','var(--c3)']];
  HBV.hbars(el,lv.map(([k,lab,c])=>{const v=rows.filter(r=>r[k]).length;return {label:k+' ('+lab+')',segs:[{v:v/n,c,t:v+' of '+n}],right:v+' of '+n}}),{max:1,label:'Failed edits repaired by one retry, by error wording'});
  const ex=rows.find(r=>r.instructive&&!r.native&&r.format==='udiff');
  const note=document.getElementById('hb-aci-note');
  if(ex&&note)note.innerHTML='<details class="drill"><summary><b>One case, three messages</b> ('+esc(ex.task)+', unified diff): only the instructive one led to a patch that applied.</summary><div><p><b>native:</b> <code>'+esc(ex.native_msg)+'</code></p><p><b>instructive:</b></p><pre class="hb-code">'+esc(ex.instructive_msg)+'</pre></div></details>';
})();
// ---- A9: what one retry recovered, per model ----
(function(){
  const H=window.HB,B=H&&H.bench,el=document.getElementById('hb-rec-bars'); if(!B||!el)return; const esc=RD.esc;
  const F=['exact','sr','udiff','whole','patch'];
  const ms=B.models.filter(m=>B.runs[m.id]);
  HBV.hbars(el,ms.map(m=>{let ref=0,rec=0;B.tasks.forEach(t=>F.forEach(f=>{const a=(B.runs[m.id][t.id]||{})[f];if(!a)return;const r1=a[0].res[B.primary[f]];if(!r1[0]){ref++;if(a[a.length-1].res[B.primary[f]][1])rec++}}));
    return {label:m.label.split(',')[0]+(m.label.includes('thinking on')?' (thinking on)':''),segs:[{v:ref?rec/ref:0,c:'var(--c3)',t:rec+' of '+ref}],right:rec+' of '+ref}}),{max:1,label:'Refusals repaired by one retry, per model'});
})();
// ---- A12: stop numbers, computed from the runs ----
(function(){
  const H=window.HB,R=H&&H.stop,el=document.getElementById('hb-stop-stats'); if(!R||!el)return;
  const pass=R.filter(r=>r.passed).length;
  const early=R.filter(r=>!r.passed&&r.turns.length&&!r.turns[r.turns.length-1].calls.length).length;
  const by=rule=>R.filter(r=>r.rule===rule&&r.temp>0);
  el.innerHTML=RD.stat('runs','16'.replace('16',String(R.length)),'local model, three rules')+RD.stat('passing at the end',pass+' of '+R.length,'')+
    ['naive','careful','verify'].map(k=>RD.stat(k+' rule',by(k).filter(r=>r.passed).length+' of '+by(k).length+' pass','temperature 0.7, seeds 1 to 5')).join('');
})();
