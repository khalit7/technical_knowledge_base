// ---- GPU simulator (t-sim): the scheduler model, a pure function. ----
// A line-by-line port of latency_sim in src/sim/code/reference.py; src/sim/code/check_js.mjs checks it against out/expected.json.
window.SIMC=(function(){
  // ---------- latency hiding ----------
  function latencySim(warps,compute,lat,ilp,cycles,trace){
    ilp=ilp||1;cycles=cycles||4000;trace=trace||0;
    const body=ilp*(compute+1);
    const readyAt=new Array(warps).fill(0),pc=new Array(warps).fill(0),rows=[];
    for(let w=0;w<warps;w++)rows.push([]);
    let last=0,issued=0;
    for(let t=0;t<cycles;t++){
      let pick=-1;
      if(readyAt[last]<=t&&issued)pick=last;
      else for(let w=0;w<warps;w++)if(readyAt[w]<=t&&(pick<0||readyAt[w]<readyAt[pick]))pick=w;
      if(t<trace)for(let w=0;w<warps;w++)rows[w].push(w===pick?(pc[w]<ilp?'L':'I'):(readyAt[w]<=t?'r':'w'));
      if(pick>=0){issued++;last=pick;pc[pick]++;
        readyAt[pick]=t+1+(pc[pick]===ilp?lat:0);
        if(pc[pick]===body)pc[pick]=0}
    }
    const out={util:issued/cycles,model:Math.min(1,warps*body/(body+lat))};
    if(trace)out.trace=rows.map(r=>r.join(''));
    return out;
  }
  return {latencySim};
})();
