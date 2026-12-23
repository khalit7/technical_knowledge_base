// ---- Reading tab: measured figures (durability, the optimistic recording, contention benchmark) ----
(function(){
  const X=TXD.extras,esc=RD.esc,$=id=>document.getElementById(id);
  const fmt=n=>Number(n).toLocaleString('en-US');
  // durability bars
  const D=X.durability;
  const rows=[['Default flush (open_datasync), synchronous_commit on','default_on','var(--c1)'],['Default flush, synchronous_commit off','default_off','var(--c3)'],
    ['fsync_writethrough (drive cache flushed), on','writethrough_on','var(--c2)'],['fsync_writethrough, synchronous_commit off','writethrough_off','var(--c3)']];
  const drawD=()=>{if($('rd-dur'))TXF.hbars($('rd-dur'),[{title:'Commits per second, one client',rows:rows.map(r=>({label:r[0],v:D[r[1]].commits_per_s,col:r[2],txt:fmt(D[r[1]].commits_per_s),hl:r[1]==='writethrough_on'}))}],{label:'Commits per second at four durability settings'})};
  drawD();RD.onRender(drawD);RD.onResize(drawD);
  // the provenance note under the chart is static HTML (20_read_b.html)
  if($('rd-opt'))TX.render($('rd-opt'),X.traces.optimistic.tr);
  // contention benchmark
  const B=TXD.bench;let pool='hot',met='tps';
  const MODE={rc_naive:['Read committed, read then write (wrong)','var(--bad)','Naive read, write'],rc_atomic:['Read committed, one atomic UPDATE','var(--c3)','Atomic UPDATE'],rc_for_update:['Read committed, FOR UPDATE','var(--c1)','FOR UPDATE'],ser_retry:['Serializable with the retry loop','var(--c4)','Serializable + retry']};
  const MET={tps:['commits_per_s','commits per second',v=>fmt(v)],retry:['retries_per_commit','retries per commit',v=>v.toFixed(3)],p99:['p99_ms','p99 latency, ms',v=>v.toFixed(1)],lost:['lost_updates','updates lost (messages saved minus credits charged)',v=>fmt(v)]};
  function drawB(){const box=$('rd-bench');if(!box)return;
    const rs=B.runs.filter(r=>r.contention===pool),m=MET[met];
    const mx=Math.max(1e-9,...rs.map(r=>r[m[0]]||0));
    TXF.hbars(box,[2,8,32].map(n=>({title:n+' clients: '+m[1],rows:Object.keys(MODE).map(k=>{const r=rs.find(x=>x.mode===k&&x.clients===n);const v=r?(r[m[0]]||0):0;
      return {label:MODE[k][0],v,col:MODE[k][1],txt:m[2](v)}})})),{max:mx,label:'Contention benchmark: '+m[1]});
  }
  if($('rd-bench')){RD.seg($('rd-bench-pool'),v=>{pool=v;drawB()});RD.seg($('rd-bench-met'),v=>{met=v;drawB()});drawB();RD.onRender(drawB);RD.onResize(drawB)}
})();
