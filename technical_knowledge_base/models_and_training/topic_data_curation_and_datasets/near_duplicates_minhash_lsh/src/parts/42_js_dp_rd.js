// ---- Advanced tab (units from the older deduplication page, its 24_js_rd.js trimmed to A1 to A5): charts, calculator, predict-then-reveal ----
(function(){
  const U=DPU,$=id=>document.getElementById(id),esc=U.esc;
  // predict-then-reveal
  document.querySelectorAll('#t-adv .pr').forEach(pr=>{pr.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{
    pr.querySelectorAll('.opts button').forEach(x=>x.classList.remove('right','wrong'));b.classList.add(b.dataset.k===pr.dataset.ans?'right':'wrong');
    pr.querySelector('.opts button[data-k="'+pr.dataset.ans+'"]').classList.add('right');pr.querySelector('.ans').hidden=false}))});
  RD.tabLinks($('t-adv'));

  function variance(){const el=$('rd-var'),w=Math.min(720,RD.width(el)),h=230,S=DP.seeds;
    const F=U.frame(w,h,[0.25,1],[0,0.14],{xt:[0.3,0.4,0.5,0.6,0.7,0.8,0.9,1],xf:v=>v.toFixed(1),yt:[0,0.04,0.08,0.12],yf:v=>v.toFixed(2),xl:'true Jaccard of the pair',yl:'sd of the estimate'});
    let g=F.g;const ks=[[16,'var(--bad)'],[112,'var(--acc)'],[1024,'var(--good)']];
    ks.forEach(([k,c])=>{const pts=[];for(let i=25;i<=100;i++){const s=i/100;pts.push([F.X(s),F.Y(Math.sqrt(s*(1-s)/k))])}g+='<path d="'+U.path(pts)+'" fill="none" stroke="'+c+'" stroke-width="1.5"/>';
      S.pairs.forEach(p=>{g+='<circle cx="'+F.X(p.j).toFixed(1)+'" cy="'+F.Y(p.sd[String(k)]).toFixed(1)+'" r="3.5" fill="'+c+'"><title>k '+k+', J '+p.j+': sd '+p.sd[String(k)]+'</title></circle>'});
      g+=RD.t(F.X(0.27),F.Y(Math.sqrt(0.27*0.73/k))-6,'k = '+U.fmt(k),{fs:10.5,fill:c})});
    el.innerHTML=RD.svg(w,h,g,'Standard deviation of the MinHash estimate against Jaccard for three signature sizes')}
  // SimHash: Hamming distance against Jaccard for pairs with J >= 0.01, plus recall by k
  function sim(){const el=$('rd-sim-plot'),w=Math.min(720,RD.width(el)),h=240,S=DP.sim;
    const F=U.frame(w,h,[0,1],[0,40],{xt:[0,0.2,0.4,0.6,0.8,1],xf:v=>v.toFixed(1),yt:[0,3,8,16,24,32,40],xl:'true Jaccard',yl:'Hamming distance (bits)'});
    let g=F.g;g+='<rect x="'+F.m.l+'" y="'+F.Y(3)+'" width="'+(w-F.m.l-F.m.r)+'" height="'+(F.Y(0)-F.Y(3))+'" fill="var(--good)" opacity=".12"/>'+RD.t(F.m.l+6,F.Y(3)-3,'k &le; 3 (Manku et al.)',{fs:10.5,fill:'var(--good)'});
    g+='<line x1="'+F.X(0.8)+'" x2="'+F.X(0.8)+'" y1="'+F.m.t+'" y2="'+(h-F.m.b)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>';
    S.pts.forEach(p=>{g+='<circle cx="'+F.X(p[0]).toFixed(1)+'" cy="'+F.Y(Math.min(40,p[2])).toFixed(1)+'" r="2.6" fill="var(--acc)" opacity=".55"/>'});
    el.innerHTML=RD.svg(w,h,g,'SimHash Hamming distance against Jaccard similarity');
    const r=S.rows;$('rd-sim-note').innerHTML='<span class="lbl me">measured</span> '+U.fmt(S.pts.length)+' pairs with Jaccard &ge; 0.01 (dots overlap: 143 identical sets sit at 1, 0 bits). Pairs with J &ge; 0.8 found ('+S.pairs_ge08+' in all): '+[0,3,5,8,11,16].map(k=>'k = '+k+': '+r[k].hit08).join('; ')+'.'}
  // suffix arrays: repeated-span share against scope, and four corpora
  function sem(){const el=$('rd-sem-plot'),S=DP.sem,w=Math.min(720,RD.width(el)),h=220;
    const F=U.frame(w,h,[0,0.16],[40,100],{xt:[0.01,0.05,0.1,0.15],xf:v=>v,yt:[40,60,80,100],xl:'&epsilon; (remove if cosine &ge; 1 &minus; &epsilon;)',yl:'documents removed'});
    let g=F.g;const C={arctic:'var(--acc)',bge:'var(--bad)',minilm:'var(--good)'},N={arctic:'arctic-embed-m',bge:'bge-small',minilm:'MiniLM-L6'};
    Object.keys(C).forEach((k,i)=>{const pts=S.sweep[k].map(r=>[F.X(r.eps),F.Y(r.removed)]);g+='<path d="'+U.path(pts)+'" fill="none" stroke="'+C[k]+'" stroke-width="2"/>';
      pts.forEach(p=>{g+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="3" fill="'+C[k]+'"/>'});g+=RD.t(F.m.l+8,F.m.t+14+i*14,N[k],{fs:10.5,fill:C[k]})});
    const ag=S.agree;g+='';
    el.innerHTML=RD.svg(w,h,g,'Documents removed by SemDeDup for three encoders');
    $('rd-sem-note').innerHTML='<span class="lbl me">measured</span> 2,692 filtered documents, 20 k-means clusters. Removed by all three encoders / by any: '+['0.01','0.05','0.1','0.15'].map(e=>'&epsilon; '+e+': '+ag[e].all3+' / '+ag[e].any).join('; ')+'.'}
  // scale calculator
  function scale(){const n=+$('rd-sc-n').value,b=+$('rd-sc-b').value,k=+$('rd-sc-k').value,d=+$('rd-sc-d').value;
    const ptr=Math.ceil(Math.log2(n*b)/8),rows=[
      ['Text itself','documents &times; bytes',n*b],
      ['Exact: set of 64-bit document hashes','8 bytes per document (a hash table 1.5 to 2&times; more)',n*8],
      ['Exact: Bloom filter, 0.1% false positives','14.4 bits per document',n*14.4/8],
      ['Paragraph Bloom filter, 1%','9.6 bits per paragraph, 39 non-blank lines per document (run0 extracted, measured)',n*39*9.6/8],
      ['MinHash signatures','documents &times; '+k+' &times; 8 bytes',n*k*8],
      ['Union-find in a Python dict (datatrove)','about 140 bytes per duplicated document (measured, tracemalloc)',n*d*140],
      ['Union-find in an int64 array','8 bytes per document',n*8],
      ['Suffix array on disk','text &times; '+ptr+'-byte pointers (smallest width that addresses the text)',n*b*ptr],
      ['Suffix array, RAM while building one shard','7 to 15 bytes per text byte (measured on 13 to 162 MB); here per 700 GB shard',700e9*7],
      ['Embeddings for semantic dedup','768 dimensions &times; 2 bytes (fp16)',n*768*2]];
    $('rd-sc-tab').innerHTML='<thead><tr><th>State</th><th>Formula</th><th class="num">Size</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+r[0]+'</td><td class="small">'+r[1]+'</td><td class="num">'+U.bytes(r[2])+'</td></tr>').join('')+'</tbody>'}
  ['rd-sc-n','rd-sc-b','rd-sc-k','rd-sc-d'].forEach(id=>$(id).addEventListener('change',scale));scale();
  const all=()=>{variance();sim();sem()};
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(all);addEventListener('resize',()=>{const a=document.getElementById('t-adv');if(a&&!a.hidden)all()});all();
})();
// ---- D4 / SemDeDup on 50,000 FineWeb-Edu rows (GPU run): table when the result is embedded ----
(function(){const el=document.getElementById('rd-d4fw'),R=DP.d4fw,U=DPU;if(!el||!R)return;const pd=document.getElementById('rd-d4pend');if(pd)pd.hidden=true;
  el.innerHTML='<div class="tw"><table><thead><tr><th>SemDeDup &epsilon;</th>'+R.sweep.map(s=>'<th class="num">'+s.eps+'</th>').join('')+'</tr></thead><tbody><tr><td>removed of '+U.fmt(R.n)+'</td>'+R.sweep.map(s=>'<td class="num">'+U.fmt(s.removed)+' ('+U.pct(s.removed/R.n)+')</td>').join('')+'</tr></tbody></table></div>'+
  '<div class="tw"><table><thead><tr><th>D4, share kept</th><th class="num">median score kept</th><th class="num">median score pruned</th><th class="num">score &ge; 3 kept</th><th class="num">score &ge; 3 pruned</th></tr></thead><tbody>'+
  R.d4.map(d=>'<tr><td>'+U.pct(d.keep,0)+'</td><td class="num">'+d.score_median_kept.toFixed(2)+'</td><td class="num">'+(d.score_median_pruned==null?'n/a':d.score_median_pruned.toFixed(2))+'</td><td class="num">'+U.fmt(d.score3_kept)+'</td><td class="num">'+U.fmt(d.score3_pruned)+'</td></tr>').join('')+'</tbody></table></div>'+
  '<p class="small mute"><span class="lbl me">measured</span> on the Mac\'s GPU ('+R.device+', '+R.dtype+' weights, embedding '+U.fmt(R.embed_seconds)+' s, rough); k-means 100 clusters on CPU. Score: the rows\' own FineWeb-Edu classifier score (0 to 5).</p>'})();
// a chart inside a closed block measures its width when the block opens
document.querySelectorAll('#t-adv details').forEach(d=>d.addEventListener('toggle',()=>{if(d.open)dispatchEvent(new Event('resize'))}));
