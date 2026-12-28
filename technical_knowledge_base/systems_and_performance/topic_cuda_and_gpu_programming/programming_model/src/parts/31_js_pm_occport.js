// ---- Occupancy: port of cuda_occupancy.h and of its suggested block size (used by Fig. 3 and the register slider of Advanced A5) ----
window.PMOCC=(function(){
  const ARCH={sm_80:{cc:80,maxW:64,maxB:32,smemSM:164*1024,smemBlock:163*1024},
    sm_90a:{cc:90,maxW:64,maxB:32,smemSM:228*1024,smemBlock:227*1024},
    sm_100a:{cc:100,maxW:64,maxB:32,smemSM:228*1024,smemBlock:227*1024},
    sm_120:{cc:120,maxW:48,maxB:24,smemSM:100*1024,smemBlock:99*1024}};
  const ru=(x,y)=>Math.ceil(x/y)*y,BIG=1e9;
  function blocks(arch,regs,smem,block,bars,maxT){
    if(block>maxT)return {n:0,lim:'launch bounds'};
    const a=ARCH[arch],wc=Math.ceil(block/32);
    const limW=Math.floor(a.maxW/wc);
    const rpw=ru(regs*32,256);let limR;
    if(rpw*ru(wc,4)>65536||rpw*wc>65536||regs>256)limR=0;else if(rpw>0)limR=Math.floor(Math.floor(16384/rpw)*4/wc);else limR=BIG;
    const per=ru(smem+1024,128);let limS=Math.floor(a.smemSM/per);if(smem>a.smemBlock)limS=0;
    let lims={registers:limR,'shared memory':limS,'warps':limW,'block slots':a.maxB};
    if(bars){const k=(a.cc===80||a.cc===90||a.cc===100)?2:1;lims.barriers=Math.floor(a.maxB*k/bars)}
    let n=BIG,lim='';Object.keys(lims).forEach(k=>{if(lims[k]<n){n=lims[k];lim=k}});
    return {n,lim,lims,wc}}
  function suggest(arch,regs,smem,bars,maxT,sms){const limit=ARCH[arch].maxW*32,top=Math.min(1024,maxT);let best=[0,0,0];
    for(let b=ru(top,32);b>0;b-=32){const bt=Math.min(top,b),r=blocks(arch,regs,smem,bt,bars,maxT).n;
      if(bt*r>best[0])best=[bt*r,bt,r];if(best[0]===limit)break}
    return {block:best[1],minGrid:best[2]*sms}}
  return {ARCH,blocks,suggest};
})();
