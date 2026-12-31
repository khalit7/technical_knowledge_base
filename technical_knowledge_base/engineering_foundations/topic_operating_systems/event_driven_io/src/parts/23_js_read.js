// ---- Advanced tab: recorded outputs, measured chart and tables of October 2026 (copied from the threads page) ----
(function(){
  const D=window.CD,V=D.v,esc=RD.esc;
  document.querySelectorAll('[data-k]').forEach(el=>{const k=el.dataset.k;if(V[k]!==undefined)el.textContent=V[k]});
  const put=(id,txt)=>{const el=document.getElementById(id);if(el)el.innerHTML=txt};
  const hl=(s,re)=>esc(s).split('\n').map(l=>re.test(l)?'<span class="hl">'+l+'</span>':l).join('\n');
  put('rd-el','<span class="c">$ ./edge_level</span>\n'+hl(D.raw.edge_level.trim(),/-&gt; 0 ready/));
  put('rd-ur','<span class="c">$ ./uring x probe; ./uring f.bin pread; ./uring f.bin uring 32; ...   (64 MiB file in the page cache, 4 KiB blocks)</span>\n'+hl(D.raw.uring.trim(),/probe failed|not permitted|io_uring_enter|pread64/));
  // section 9: connections table
  (function(){const C=D.conns,t=C.threads,a=C.asyncio;if(!t||!a)return;
    const row=(k,x,y,f)=>'<tr><td>'+k+'</td><td class="num">'+f(x)+'</td><td class="num">'+f(y)+'</td></tr>';
    put('rd-conn-tbl','<thead><tr><th>2,000 waiting connections</th><th class="num">a thread each</th><th class="num">one asyncio loop</th></tr></thead><tbody>'+
      row('OS threads',t.threads,a.threads,x=>x.toLocaleString('en-US'))+
      row('Virtual memory (VmSize)',t.vsz,a.vsz,x=>Math.round(x).toLocaleString('en-US')+' MiB')+
      row('Resident memory added',t.rss_added,a.rss_added,x=>Math.round(x)+' MiB')+
      row('Time to start serving',t.setup,a.setup,x=>Math.round(x)+' ms')+
      row('One round: every client sends a byte, waits for the echo',t.round,a.round,x=>x.toFixed(1)+' ms')+'</tbody>');})();
})();

// ---- Section 9: cost per readiness question (measured, log-log) ----
(function(){const el=document.getElementById('rd-ev-chart');if(!el)return;const E=window.CD.ev;
  function draw(){const W=RD.width(el),H=230,l=52,r=12,t=10,b=34,pw=W-l-r,ph=H-t-b;
    const lx=v=>l+(Math.log10(v))/4*pw,ly=v=>t+ph-(Math.log10(v)-2)/(6-2)*ph;let s='';
    [1,10,100,1000,10000].forEach(v=>{s+='<line x1="'+lx(v)+'" x2="'+lx(v)+'" y1="'+t+'" y2="'+(t+ph)+'" stroke="var(--line)"/>'+RD.t(lx(v),H-18,v.toLocaleString('en-US'),{a:v===10000?'end':'middle',fs:10.5})});
    [[100,'100 ns'],[1000,'1 µs'],[10000,'10 µs'],[100000,'100 µs'],[1000000,'1 ms']].forEach(([v,lab])=>{s+='<line x1="'+l+'" x2="'+(l+pw)+'" y1="'+ly(v)+'" y2="'+ly(v)+'" stroke="var(--line)"/>'+RD.t(l-4,ly(v)+4,lab,{a:'end',fs:10.5})});
    s+=RD.t(l+pw/2,H-3,'descriptors watched (one of them ready)',{a:'middle',fs:10.5,fill:'var(--mute)'});
    [['select','var(--c2)'],['poll','var(--c4)'],['epoll','var(--c3)']].forEach(([k,c])=>{const pts=E.filter(e=>e[k]!=null);
      s+='<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+pts.map(e=>lx(e.n)+','+ly(e[k])).join(' ')+'"/>';
      pts.forEach(e=>s+='<circle cx="'+lx(e.n)+'" cy="'+ly(e[k])+'" r="3" fill="'+c+'"/>');
      const last=pts[pts.length-1];s+=RD.t(lx(last.n)-4,ly(last[k])-7,k,{a:'end',fs:11.5,w:600,fill:c});});
    s+='<line x1="'+(lx(512))+'" x2="'+lx(512)+'" y1="'+t+'" y2="'+(t+ph)+'" stroke="var(--c2)" stroke-dasharray="3 3"/>'+RD.t(lx(512)-4,t+12,'select limit',{a:'end',fs:10.5,fill:'var(--c2)'});
    el.innerHTML=RD.svg(W,H,s,'Cost per call against descriptors watched');
    const a=E.find(e=>e.n===10000);document.getElementById('rd-ev-cap').textContent='Best of three batches per point; one CPU; raw: src/runs/out/evloop.txt. At 10,000 descriptors poll takes '+(a.poll/1000).toFixed(0)+' µs per call, epoll '+a.epoll+' ns. The dashed line: select cannot go further, because with N pipes open the descriptor numbers reach 2N and select cannot watch descriptor 1024 or higher (it stopped at 500 pipes, descriptor 1001).';}
  RD.onRender(draw,'t-adv');RD.onResize(draw,'t-adv');draw();})();
