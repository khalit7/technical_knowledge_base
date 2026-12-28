// ---- Dedup lab: semantic dedup (the Bloom, across-crawl and cost blocks are lesson 5's)
(function(){
  const D=window.DD,X=window.DDX,$=X.$;if(!D||!$('t-dedup'))return;
  // ---- semantic
  const SE=D.sem;const cos={};SE.pairs_cos.forEach(p=>{cos[p[0]+','+p[1]]=p[2]});
  const jac={};D.pairs.forEach(p=>{jac[p[0]+','+p[1]]=p[2]});
  const eps=SE.sweep.map(s=>s.eps);
  $('dd-se-time').textContent=D.semSeconds;
  function se(){const k=+$('dd-se-e').value,sw=SE.sweep[k],e=sw.eps;$('dd-se-ev').textContent=e;
    const el=$('dd-se-chart'),W=X.width(el),H=Math.min(300,Math.max(220,W*0.5)),L=42,R=10,T=10,B2=34;
    const x=X.lin(0,1,L,W-R),y=X.lin(0.3,1,H-B2,T);let g='';
    [0.4,0.6,0.8,1].forEach(v=>{g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+X.t(L-5,y(v)+4,v.toFixed(1),{a:'end',fill:'var(--mute)'})});
    [0,0.2,0.4,0.6,0.8,1].forEach(v=>{g+=X.t(x(v),H-B2+15,v.toFixed(1),{a:'middle',fill:'var(--mute)'})});
    g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(1-e)+'" y2="'+y(1-e)+'" stroke="var(--bad)" stroke-dasharray="4 3"/>';
    SE.pairs_cos.forEach(p=>{const c=p[2];if(c<0.3)return;g+='<circle cx="'+x(jac[p[0]+','+p[1]]||0).toFixed(1)+'" cy="'+y(c).toFixed(1)+'" r="2.6" fill="var(--c2)" opacity=".55"/>'});
    D.semExtra.forEach(p=>{g+='<circle cx="'+x(p[3]).toFixed(1)+'" cy="'+y(p[2]).toFixed(1)+'" r="3.4" fill="var(--c4)" opacity=".85"/>'});
    g+=X.t((L+W-R)/2,H-3,'true Jaccard of the pair',{a:'middle',fill:'var(--mute)',fs:10.5});g+=X.t(L+4,T+10,'cosine of the embeddings',{fill:'var(--mute)',fs:10.5});
    el.innerHTML=X.svg(W,H,g,'Cosine similarity against Jaccard similarity for document pairs');
    $('dd-se-out').innerHTML=X.stat('removed, k-means 20',sw.removed_k20,'of '+X.fmt(SE.n)+' documents')+X.stat('removed, all pairs',sw.removed_exact,'no clustering')+X.stat('also in a MinHash cluster',sw.removed_k20_in_minhash_clusters+' of '+sw.removed_k20,(sw.removed_k20-sw.removed_k20_in_minhash_clusters)+' only semantic dedup finds');}
  $('dd-se-e').max=eps.length-1;$('dd-se-e').value=eps.indexOf(0.1);$('dd-se-e').addEventListener('input',se);se();X.onRender(se);
  const SF=D.semFw,SE2=D.semFwEdu;
  if(SF){const ed={};(SE2||[]).forEach(r=>ed[r.eps]=r.removed);
    $('dd-sefw-tab').innerHTML='<thead><tr><th class="num">&epsilon;</th><th class="num">cosine cut</th><th class="num">FineWeb: removed</th><th class="num">of them with a MinHash candidate</th><th class="num">FineWeb-Edu (child page): removed</th></tr></thead><tbody>'+
      SF.sweep.map(r=>'<tr><td class="num">'+r.eps+'</td><td class="num">'+(1-r.eps).toFixed(2)+'</td><td class="num">'+X.fmt(r.removed)+' ('+X.pct(r.removed/SF.n,2)+')</td><td class="num">'+X.fmt(r.with_minhash_candidate)+'</td><td class="num">'+(ed[r.eps]!=null?X.fmt(ed[r.eps])+' ('+X.pct(ed[r.eps]/SF.n,2)+')':'')+'</td></tr>').join('')+'</tbody>';
    $('dd-sefw-note').innerHTML='<span class="lbl me">measured</span> '+X.fmt(SF.n)+' random FineWeb rows of CC-MAIN-2024-30 (already deduplicated per crawl by MinHash), embedded on the Mac\u2019s GPU (MPS, float32, batch 32) with the same arctic-embed-m encoder, 512 tokens, k-means 100 and the same rule as above'+(SF.embed_seconds?' in about '+X.fmt(SF.embed_seconds)+' s (rough, shared machine)':'')+'. Only '+X.fmt(SF.minhash_docs_in_candidates)+' of these rows are in any MinHash 14 \u00d7 8 candidate pair inside the sample, so nearly everything semantic dedup removes here is what per-crawl MinHash leaves. The last column is the {{deduplication child page|n:3f95c17b0d0d8171ac17e43ab5ea276f}}\u2019s run on 50,000 FineWeb-Edu rows with the same encoder and rule. NeMo Curator\u2019s default encoder, embeddinggemma-300m, is gated on Hugging Face and was not run.';}
  const lo=SE.sweep.find(s=>s.eps===0.15);$('dd-se-loose').textContent=lo.removed_k20+' documents, '+(lo.removed_k20-lo.removed_k20_in_minhash_clusters)+' of them outside every MinHash cluster';

})();
