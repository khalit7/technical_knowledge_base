// ---- section 5: error-message experiment bars ----
(function(){
  const H=window.HB, el=document.getElementById('hb-aci-bars'); if(!H||!H.aci||!el)return; const esc=RD.esc;
  const rows=H.aci.haiku_nothink||[]; if(!rows.length)return;
  const n=rows.length, lv=[['terse','"Edit failed."','var(--c2)'],['native','the applier\'s own message','var(--c5)'],['instructive','our diagnosis','var(--c3)']];
  HBV.hbars(el,lv.map(([k,lab,c])=>{const v=rows.filter(r=>r[k]).length;return {label:k+' ('+lab+')',segs:[{v:v/n,c,t:v+' of '+n}],right:v+' of '+n}}),{max:1,label:'Failed edits repaired by one retry, by error wording'});
  const ex=rows.find(r=>r.instructive&&!r.native&&r.format==='udiff');
  const note=document.getElementById('hb-aci-note');
  if(ex&&note)note.innerHTML='<details class="drill"><summary><b>One case, three messages</b> ('+esc(ex.task)+', unified diff): only the instructive one led to a patch that applied.</summary><div><p><b>native:</b> <code>'+esc(ex.native_msg)+'</code></p><p><b>instructive:</b></p><pre class="hb-code">'+esc(ex.instructive_msg)+'</pre></div></details>';
})();
// ---- SWE-agent, Table 3 ----
(function(){
  const aci=document.getElementById('hb-aci-paper');
  if(aci){const rows=[['Default SWE-agent',18.0,1],['Edit without the linter',15.0],['No edit command (shell only)',10.3],['Viewer shows 30 lines',14.3],['Viewer shows the whole file',12.7],['Iterative search',12.0],['No search command',15.7]];
    HBV.hbars(aci,rows.map(r=>({label:r[0],segs:[{v:r[1],c:r[2]?'var(--acc)':'var(--c2)',t:r[1]+'% resolved'}],right:r[1].toFixed(1)+'%'})),{max:20,label:'SWE-agent ablations: resolved share'});}
})();
