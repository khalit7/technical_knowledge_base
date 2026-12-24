// ---- Reading sections 10 and 11: attention memory and backends, FlexAttention notes, torchao ----
(function(){
  const D=window.FST,U=window.FU,$=U.$,esc=RD.esc;
  // ---- attention memory ----
  const SV=D.attn.saved;
  U.seg($('fst-attmem-seg'),[['cpu','CPU'],['mps','MPS']],dev=>{
    const rows=[];const mx=Math.max(...SV.filter(s=>s.device===dev).map(s=>s.saved_bytes))/1e6;
    [256,1024,2048].forEach(T=>['sdpa','manual'].forEach(h=>{const s=SV.find(x=>x.device===dev&&x.T===T&&x.how===h);
      rows.push({nm:'T = '+U.comma(T)+', '+(h==='sdpa'?'SDPA':'written out'),ml:s.saved_shapes.map(x=>'('+x.join(' &times; ')+')').join(' + '),v:s.saved_bytes/1e6,txt:U.f1(s.saved_bytes/1e6)+' MB',col:h==='sdpa'?'var(--c3)':'var(--c2)'})}));
    U.bars($('fst-attmem-bars'),rows,mx)},'cpu');
  const sv=(d,T,h)=>SV.find(x=>x.device===d&&x.T===T&&x.how===h).saved_bytes;
  // ---- SDPA table ----
  const C=D.attn.cases;
  const short=o=>o?o.replace('aten::',''):'';
  U.seg($('fst-sdpa-seg'),[['cpu','CPU'],['mps','MPS']],dev=>{
    let h='<table class="rd-tbl tbl-sm"><thead><tr><th>Inputs</th><th>Kernel that ran</th><th>Error vs float64</th><th>Forcing FLASH</th><th>Forcing EFFICIENT</th></tr></thead><tbody>';
    C.filter(c=>c.device===dev).forEach(c=>{
      const lab=c.dtype+', ('+c.shape.join(', ')+')'+(c.mask?', '+c.mask+' mask':c.is_causal?', is_causal':'')+(c.dropout?', dropout '+c.dropout:'')+(c.requires_grad?', requires_grad':'');
      const f=k=>{const v=c.forced[k]||'';return v.startsWith('error')?'<span class="ann">raises</span>':short(v)};
      h+='<tr><td>'+lab+'</td><td><code>'+short(c.default_ops[c.default_ops.length-1])+'</code></td><td>'+(c.max_abs_err_vs_f64!=null?c.max_abs_err_vs_f64.toExponential(1):'(random dropout)')+'</td><td>'+f('FLASH_ATTENTION')+'</td><td>'+f('EFFICIENT_ATTENTION')+'</td></tr>'});
    $('fst-sdpa-tbl').innerHTML=h+'</tbody></table>'},'cpu');
  const ef=C.find(c=>c.device==='cpu'&&!c.mask&&!c.dropout&&!c.requires_grad&&c.dtype==='float32').forced.EFFICIENT_ATTENTION;
  // ---- FlexAttention summary ----
  const F=D.flex,bm=(T,m)=>F.block_masks.find(b=>b.T===T&&b.mask===m);
  const mpsr=F.runs.filter(r=>r.device==='mps'&&r.compiled_max_abs_err_vs_f64!=null);
  const maxe=Math.max(...mpsr.map(r=>r.compiled_max_abs_err_vs_f64));
  const TF=D.time_flex&&D.time_flex.results;
  let tx='';
  if(TF){const t=(T,m,i)=>{const r=TF.find(x=>x.device==='mps'&&x.T===T&&x.mask===m&&x.impl===i);return r?r.median_ms:NaN};
    tx=' Timed on MPS at 4,096 positions (inference, float32, bench lock), FlexAttention did not win: sliding window '+U.ms(t(4096,'sliding_window','flex compiled'))+' against '+U.ms(t(4096,'sliding_window','sdpa dense mask'))+' for SDPA with the same mask as a dense boolean tensor (a tie), four documents '+U.ms(t(4096,'document_causal','flex compiled'))+' against '+U.ms(t(4096,'document_causal','sdpa dense mask'))+', causal '+U.ms(t(4096,'causal','flex compiled'))+' against '+U.ms(t(4096,'causal','sdpa is_causal'))+' for SDPA with is_causal. Its cost tracks the tiles it visits (sliding window visits fewest), so block sparsity works as designed; the per-tile kernel is just slower than Apple\'s fused SDPA here. The 2.13 release notes claim "up to ~12x speedup over SDPA on sparse patterns" on MPS <span class="vend">vendor</span>; that did not reproduce on this M1 Pro in float32 (other chips, dtypes and sizes not tried).';}
  const VL=D.varlen;
  const first=m=>m.split('. ')[0]+'.';
})();
