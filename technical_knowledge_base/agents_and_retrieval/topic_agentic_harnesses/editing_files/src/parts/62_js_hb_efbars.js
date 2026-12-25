// ---- Advanced, A4: correct at the first attempt, per format and model ----
(function(){
  const H=window.HB,B=H&&H.bench,el=document.getElementById('hb-ef-bars'); if(!B||!el)return; const esc=RD.esc;
  const F=['exact','sr','udiff','whole','patch'],FN={exact:'Exact replace',sr:'SEARCH/REPLACE',udiff:'Unified diff (git apply)',whole:'Whole file',patch:'apply_patch'};
  const col=['var(--c1)','var(--c6)','var(--c4)','var(--c3)'];
  const ms=B.models.filter(m=>B.runs[m.id]);
  const SH=m=>m.backend==='local'?'Qwen3 4B, local':(m.label.includes('Sonnet')?'Sonnet':'Haiku')+(m.label.includes('thinking on')?', thinking':'');
  const rows=[];F.forEach(f=>{rows.push({head:FN[f]});ms.forEach((m,i)=>{let c=0,n=0;B.tasks.forEach(t=>{const a=(B.runs[m.id][t.id]||{})[f];if(!a)return;n++;if(a[0].res[B.primary[f]][1])c++});
    rows.push({label:SH(m),segs:[{v:n?c/n:0,c:col[i],t:c+' of '+n}],right:c+' of '+n})})});
  HBV.hbars(el,rows,{max:1,label:'Correct at the first attempt, by format and model'});
  document.getElementById('hb-ef-cap').innerHTML='Correct at the first attempt, by format; bars per model, top to bottom: '+ms.map((m,i)=>'<span style="color:'+col[i]+'">&#9632;</span> '+esc(m.label)).join('; ')+'. Some models ran a subset of the edits (n shown). <span class="meas">MEASURED</span>';
})();
