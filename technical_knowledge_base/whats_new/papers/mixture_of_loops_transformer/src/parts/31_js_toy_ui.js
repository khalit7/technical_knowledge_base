// ---- Fig. 2: the toy recurrence widget (a widget the reader drives: no autoplay, no step list). Uses window.MOLT (22_js_toy_model.js).
(function(){
  const grid=document.getElementById('mlToyGrid');if(!grid||!window.MOLT)return;
  const st={mode:'kv',scale:1,seed:1,R:10};
  function render(){
    const r=MOLT.run(st.seed,st.scale,st.mode,st.R),T=r.D[0].length;
    let h='<div class="ml-hm" style="grid-template-columns:minmax(0,4.2em) repeat('+T+',minmax(0,1fr))"><div class="h">loop</div>';
    for(let t=0;t<T;t++)h+='<div class="h">t='+t+'</div>';
    let zeros=0,settled=[];for(let t=0;t<T;t++)settled.push(null);
    r.D.forEach((row,i)=>{h+='<div class="h">r = '+(i+1)+'</div>';row.forEach((v,t)=>{
      if(v===0){zeros++;if(settled[t]==null)settled[t]=i+1;h+='<div class="z" title="identical">same</div>'}
      else{const lg=Math.log10(v),a=Math.max(.08,Math.min(.85,(lg+8)/9));h+='<div style="background:color-mix(in srgb,var(--c2) '+Math.round(a*100)+'%,transparent)" title="'+v.toExponential(2)+'">e'+(Math.round(lg)<0?'\u2212'+(-Math.round(lg)):Math.round(lg)===0?'0':'+'+Math.round(lg))+'</div>';if(settled[t]!=null&&settled[t]<=i)settled[t]=null}})});
    grid.innerHTML=h+'</div>';
    const sum=document.getElementById('mlToySum');
    if(st.mode==='kv'){const ok=settled.every((s,t)=>s===t+1);
      sum.innerHTML='Loop KV, weights seed '+st.seed+', scale '+st.scale+': '+zeros+' of '+(T*st.R)+' cells are identical to the 20-loop unroll ("same"); token <i>t</i> is final from loop '+(ok?'<i>t</i> + 1':'(see grid)')+' on (the paper’s bound: <i>t</i> + 2). MoL decoding, one encoder and one decoder pass per token ('+T+' token passes), differs from the 20-loop unroll ('+r.deep*T+' token passes) by '+(r.molGap===0?'exactly 0, bit for bit':'at most '+r.molGap.toExponential(1))+'.'}
    else sum.innerHTML='Loop residual twin, same weights: '+zeros+' of '+(T*st.R)+' cells are identical to the 20-loop unroll. Every loop rewrites each token’s own state, so no position is ever final and there is no single-pass schedule to compare with; decoding must run all loops for every token.';
    window.ML_TOY_LAST={mode:st.mode,scale:st.scale,seed:st.seed,zeros,settled,molGap:r.molGap};
  }
  const seg=(id,f)=>{const el=document.getElementById(id);el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{el.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});f(b.dataset.m);render()}))};
  seg('mlToyM',m=>st.mode=m);seg('mlToyS',m=>st.scale=+m);
  document.getElementById('mlToySeed').addEventListener('click',()=>{st.seed=st.seed%997+7;render()});
  render();
})();
