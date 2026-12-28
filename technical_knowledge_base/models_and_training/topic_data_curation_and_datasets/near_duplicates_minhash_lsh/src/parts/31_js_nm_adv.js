// ---- Advanced tab, this lesson's own sections (A6, A7). Data: window.NMD ----
(function(){
  if(!window.NMD)return;const N=window.NMD,$=id=>document.getElementById(id),fmt=n=>Number(n).toLocaleString('en-GB');
  const t=$('adv-set-tab');
  if(t){const S=N.lsh.settings,ks=Object.keys(S).sort((a,b)=>S[a].threshold-S[b].threshold);
    t.innerHTML='<tr><th>Bands &times; rows</th><th class="n">Steep point</th><th class="n">P at 0.6</th><th class="n">P at 0.75</th><th class="n">P at 0.8</th><th class="n">Pages removed</th></tr>'+
      ks.map(k=>{const s=S[k],P=x=>(1-Math.pow(1-Math.pow(x,s.rows),s.bands)).toFixed(3);return '<tr'+(k==='14x8'?' class="on"':'')+'><td>'+s.bands+' &times; '+s.rows+(k==='14x8'?' (FineWeb)':'')+'</td><td class="n">'+s.threshold.toFixed(3)+'</td><td class="n">'+P(.6)+'</td><td class="n">'+P(.75)+'</td><td class="n">'+P(.8)+'</td><td class="n">'+fmt(s.removed)+'</td></tr>'}).join('')}
  const c=$('adv-cand-list');if(c){const B=N.lsh.candidate_jaccard_bins;c.textContent=Object.keys(B).sort().filter(k=>+k>=0.2).map(k=>k+' to '+(+k+0.1).toFixed(1)+': '+fmt(B[k])).join('; ')}
  const sp=$('adv-sp-tab');
  if(sp){if(!N.sp){sp.innerHTML='<p class="small">The runs had not finished when this page was built.</p>'}
    else{const R=N.sp.runs,M=N.sp.measures;
      sp.innerHTML='<div class="tw"><table class="nm-t"><tr><th>Run</th>'+M.map(m=>'<th class="n">'+m.label+'</th>').join('')+'</tr>'+
        R.map(r=>'<tr><td>'+r.label+', seed '+r.seed+'</td>'+M.map(m=>'<td class="n">'+r.final[m.key].toFixed(m.digits)+'</td>').join('')+'</tr>').join('')+'</table></div>'+
        '<p class="small">Final evaluation of each run (after 160M tokens). Recipe sizes: '+Object.keys(N.sp.recipes).map(k=>N.sp.recipes[k].label+' '+(N.sp.recipes[k].recipe_tokens/1e6).toFixed(1)+'M tokens, '+N.sp.recipes[k].epochs.toFixed(2)+' epochs').join('; ')+'. The probability of the right answer for each test is in <code>src/data/out/sparrow.json</code> (<code>pc</code>).</p>'}}
})();
