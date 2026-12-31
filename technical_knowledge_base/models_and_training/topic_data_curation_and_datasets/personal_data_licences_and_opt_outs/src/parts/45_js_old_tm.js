// written by src/old/make_old.py from the topic root's Tool map, 36_js_tm_3line.js (the licence table; helpers as in 36_js_tm_1core.js) at commit 8af9c10ea; draws in the Advanced tab; do not edit by hand
(function(){
  const D=window.TM_DATA,esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),$=id=>document.getElementById(id);
  const link=(t,u)=>'<a href="'+esc(u)+'" target="_blank" rel="noopener noreferrer">'+esc(t)+'</a>';
  const toolLink=id=>{const t=D.tools.find(x=>x.id===id);return esc(t?t.name:id)};   // the Tool map's tool cards are not on this page: plain names
  const C=D.corpora;
  const now=c=>c.avail==='data-removed'||c.avail==='unreachable'?['gone','Not downloadable at its address','var(--mute)']
    :c.avail==='gated'?['gated','Gated: accept terms first','var(--bad)']
    :c.lc==='permissive'?['perm','Open, permissive compilation licence','var(--good)']:['terms','Open, under terms or per-subset licences','var(--c4)'];
  // licence table
  let lf='';
  function lic(){const L=C.filter(c=>!lf||now(c)[0]===lf||(lf==='custom'&&now(c)[0]==='terms')||(lf==='permissive'&&now(c)[0]==='perm'));
    $('tm-lictab').innerHTML='<thead><tr><th>Corpus</th><th>Licence (card metadata, verbatim)</th><th>Gated</th><th>Status today</th><th>Read before use</th></tr></thead><tbody>'+
      L.map(c=>{const h=c.h||{};return '<tr><td>'+esc(c.name)+'</td><td>'+esc(c.lic)+(h.license_name?' ('+esc(h.license_name)+')':'')+'</td><td>'+(h.gated?esc(h.gated):'no')+'</td><td>'+now(c)[1]+'</td><td>'+c.src.slice(0,1).map(s=>link(s[0],s[1])).join('')+'</td></tr>'}).join('')+'</tbody>'}
  $('tm-licf').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;lf=b.dataset.v;$('tm-licf').querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));lic()});
  lic();
  $('tm-traps').innerHTML='<b>1. Model files carry their own licence.</b> '+toolLink('lid176')+'\'s code is MIT but its model is CC-BY-SA 3.0; '+toolLink('nllb_lid')+' is CC-BY-NC 4.0 (non-commercial); NVIDIA\'s classifiers use the NVIDIA Open Model License. '+
    '<b>2. Gated means a contract.</b> Nemotron-CC v2 asks you to accept the NVIDIA Data Agreement for Model Training and to use the data for model training only; The Stack v2 asks you to honour each file\'s original licence and attribution. '+
    '<b>3. A compilation licence is not a content licence.</b> ODC-By and CC-BY on FineWeb, Dolma or DCLM-baseline cover the dataset as a compilation; the pages inside keep their copyright, which is why licence-clean corpora (Common Corpus, Common Pile) exist.';
})();
