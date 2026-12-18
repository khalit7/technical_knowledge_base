// ---- Roofline lab: the bench's measured rooflines (RTX 5090, December 2026), drawn by the course's world figures (HWWD) from HWW_FIG ----
(function(){
  const el=document.getElementById('roof-bench-plot'),F=window.HWW_FIG,H=window.HWWD;if(!el||!F||!H||!F.roofs)return;
  function draw(){const w=Math.max(260,Math.min(720,el.clientWidth||RD.width(el)));
    const pts=F.roof_tensor.map(p=>({ai:p[0],tflops:p[1],roof:0})).concat(F.roof_cuda.map(p=>({ai:p[0],tflops:p[1],roof:1})));
    const one=F.roof_tensor[0];pts.push({ai:one[0],tflops:one[1],roof:0,big:1,label:'1 input row (decode)'});
    H.draw(el,'roofline',{width:w,roofs:[{name:'tensor cores, bf16',tflops:F.roofs.tensor[0],gbps:F.roofs.tensor[1],c:'var(--c1)'},{name:'CUDA cores, fp32',tflops:F.roofs.cuda[0],gbps:F.roofs.cuda[1],c:'var(--c2)'}],
      points:pts,xRange:[0.2,4000],yRange:[0.3,400],label:'The bench\'s measured rooflines'})}
  RD.onRender(draw,'t-roof');RD.onResize(draw,'t-roof');
})();
