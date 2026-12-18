// ---- Lesson 5 (Advanced tab): the tables written from window.L5 ----
(function(){
  const L=window.L5,$=id=>document.getElementById(id);if(!L)return;
  const f0=v=>v==null?'':Math.round(v).toLocaleString('en-US'),f1=v=>v==null?'':(+v).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}),e=RD.esc;
  const tr=(cells,h)=>'<tr>'+cells.map(c=>h?'<th>'+c+'</th>':'<td'+(typeof c==='number'||/^[\d,.%]+$/.test(String(c))?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>';
  const a1=$('nf-a1t');if(a1){let h=tr(['Format','Sustained TFLOP/s','Clock','Board W','pJ per FLOP','Multiply-adds per SM per clock','Datasheet row','Rate run TFLOP/s (clock)','Zeros: per SM per clock (clock, W)','World 5-repeat','Kernel'],1);
    L.fmts.forEach(f=>{h+=tr([e(f.label),f1(f.tflops),f0(f.mhz)+' MHz',f0(f.w),f.pj.toFixed(2),f0(f.ma),f0(f.row_ma)+(f.full_ma?' / '+f0(f.full_ma):''),f1(f.rate_tflops)+' ('+f0(f.rate_mhz)+')',f0(f.z_ma)+' ('+f0(f.z_mhz)+' MHz, '+f0(f.z_w)+' W'+(f.z_capped?', limit':'')+')',f.world==null?'not run':f1(f.world),'<code style="font-size:11px;word-break:break-all">'+e(f.kernel)+'</code>'])});a1.innerHTML=h}
  const a3=$('nf-a3t');if(a3){let h=tr(['Card (chip)','fp16, fp16 sums','fp16, fp32 sums','bf16, fp32 sums','fp8, fp32 sums','fp4'],1);
    L.sheets.forEach(c=>{const p=(t,m)=>t==null?'none':f1(t)+' TFLOP/s = '+f0(m);h+=tr([e(c.card)+' ('+c.chip+')',p(c.fp16_sum16,c.fp16_sum16_ma),p(c.fp16_sum32,c.fp16_sum32_ma),p(c.bf16_sum32,c.bf16_sum32_ma),p(c.fp8_sum32,c.fp8_sum32_ma),p(c.fp4,c.fp4_ma)])});a3.innerHTML=h}
  const a4=$('nf-a4t');if(a4){const P=L.acc.precision,nm={fp8_scaled_mm_out_fp32:'fp8 inputs, fp32 output',fp8_scaled_mm_out_fp32_fastacc:'fp8, fp32 output, "fast accumulation" flag',fp32_matmul_fp32_accumulate:'fp32 matmul',fp16_matmul_fp32_accumulate_out_fp16:'fp16, fp32 sums, fp16 output',fp16_matmul_fp16_accumulate_out_fp16:'fp16, fp16 sums, fp16 output'};
    const s=v=>v===0?'0':v.toExponential(1);let h=tr(['Matmul','Median error','Mean','Max','Exactly equal'],1);
    Object.keys(nm).forEach(k=>{const v=P[k];if(v)h+=tr([nm[k],s(v.median),s(v.mean),s(v.max),v.exact+'%'])});a4.innerHTML=h}
})();
