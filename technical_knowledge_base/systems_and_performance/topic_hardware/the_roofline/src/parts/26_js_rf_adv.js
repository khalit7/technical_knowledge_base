// ---- Lesson 4 (Advanced tab): tables and the lanes ceiling, from window.RF ----
(function(){
  const R=window.RF,$=id=>document.getElementById(id),D=window.HWWD;if(!R||!D)return;
  const f0=v=>v==null?'':Math.round(v).toLocaleString('en-US'),fx=(v,d)=>v==null?'':(+v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
  const tab=(id,head,rows)=>{const el=$(id);if(!el)return;el.innerHTML='<tr>'+head.map(h=>'<th'+(h[1]?' class="n"':'')+'>'+h[0]+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(head[i][1]?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>').join('')};
  tab('rf-a2-t',[['Rows'],['Intensity',1],['&micro;s',1],['TFLOP/s',1],['Of roof',1],['Memory floor &micro;s',1],['Math floor &micro;s',1],['MHz',1],['W',1],['Tile'],['Split-K']],
    R.rows.map(r=>[f0(r.rows),fx(r.ai,r.ai<10?2:0),fx(r.us,1),fx(r.tflops,r.tflops<10?2:1),r.pct_roof+'%',fx(r.mem_floor_us,1),fx(r.math_floor_us,1),f0(r.mhz),f0(r.w),r.tile.replace(' x ',' &times; '),r.splitk?'yes':'']));
  tab('rf-a5-t',[['Elements'],['MB moved',1],['From Python &micro;s',1],['GB/s',1],['Graph &micro;s',1],['GB/s',1],['DRAM floor &micro;s',1]],
    R.adds.map(a=>['2<sup>'+Math.round(Math.log2(a.elements))+'</sup>',fx(a.bytes/1e6,a.bytes<1e7?2:0),fx(a.eager_us,2),f0(a.eager_gbps),fx(a.graph_us,2),f0(a.graph_gbps),fx(a.dram_floor_us,a.dram_floor_us<10?3:1)]));
  tab('rf-a6-t',[['Chip'],['bf16 dense TFLOP/s',1],['TB/s',1],['bf16 ridge',1],['fp8 dense TFLOP/s',1],['fp8 ridge',1],['Source']],
    R.ridges.map(r=>[r.chip,fx(r.bf16_tflops,1),fx(r.tbps,r.tbps<3?3:2),f0(r.ridge_bf16),r.fp8_tflops?f0(r.fp8_tflops):'',r.ridge_fp8?fx(r.ridge_fp8,r.ridge_fp8%1?1:0):'',r.src]));
  tab('rf-a8-t',[['Model'],['Batch',1],['Intensity',1],['Floor ms',1],['Graph ms',1],['Of floor',1],['Plain PyTorch ms',1],['Kernels',1]],
    R.decode_all.map(r=>[r.model,r.batch,fx(r.ai,1),fx(r.floor_ms,3),fx(r.graph_ms,r.graph_ms<10?3:2),r.pct_graph+'%',fx(r.eager_ms,r.eager_ms<10?3:2),f0(r.kernels)]));
  const lanes=()=>{const el=$('rf-a4-svg');if(!el)return;
    D.draw(el,'roofline',{roofs:[{name:'tensor cores',tflops:R.peak_tflops,gbps:R.bw_gbps,c:'var(--acc)'},{name:'fp32 lanes',tflops:R.lanes_peak,gbps:R.lanes_bw,c:'var(--c5)'}],
      points:R.lanes_pts.map(p=>({ai:p[0],tflops:p[1],roof:1,c:'var(--c5)'})).concat([{ai:256,tflops:R.lanes_pts[R.lanes_pts.length-1][1],c:'var(--bad)',big:1,label:'1,024 FMAs',la:'end',dy:16}]),
      xRange:[0.2,2000],yRange:[0.2,500],label:'The fp32 lanes ceiling under the tensor-core roofline'})};
  try{lanes()}catch(e){window.__jsErr&&window.__jsErr(String(e))}
  RD.onRender(lanes);RD.onResize(lanes);
})();
