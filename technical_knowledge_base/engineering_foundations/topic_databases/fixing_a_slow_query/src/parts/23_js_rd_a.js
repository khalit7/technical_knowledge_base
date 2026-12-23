// ---- Reading tab: static visuals drawn from QPD (measured data) ----
(function(){
const Q=window.QPD,E=RD.esc,$=id=>document.getElementById(id);
const f=(x,d)=>Number(x).toLocaleString('en-GB',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const ms=x=>x>=100?f(x):x>=10?f(x,1):x>=1?f(x,2):f(x,3);
window.QPF={f,ms};
// bars: rows [{nm,v,lab,c,hl}], log scale optional
function bars(el,rows,o){o=o||{};QPG.hbars(el,[{rows:rows.map(r=>({label:r.nm,v:r.v,txt:r.lab,col:r.c,hl:r.hl}))}],{log:o.log,label:o.label||''})}
window.QPB=bars;
// 6. log lines
(function(){const w=Q.workload,clip=s=>(s||'').split('\n').slice(0,9).map(l=>l.replace(/^\d{4}-\d\d-\d\d (\d\d:\d\d:\d\d)\.\d+ \w+ \[\d+\]/,'$1')).join('\n');
  $('rd-loglines').textContent=clip(w.log_duration)+'\n'+clip(w.log_plan)})();
// 7. application patterns
function app(m){const a=Q.app,el=$('rd-app'),cap=$('rd-app-cap');
  if(m==='nplus1'){const n=a.nplus1;bars(el,[{nm:'21 queries (N+1)',v:n.nplus1.median_ms,lab:ms(n.nplus1.median_ms)+' ms',c:'var(--bad)'},{nm:'1 query (LATERAL join)',v:n.joined.median_ms,lab:ms(n.joined.median_ms)+' ms',c:'var(--good)'}]);
    cap.textContent='Median time to build one sidebar (a user\u2019s 20 latest chats with each one\u2019s last message), over '+f(n.nplus1.n)+' page loads for '+n.users+' users, warm cache, loopback TCP: '+(n.nplus1.median_ms/n.joined.median_ms).toFixed(1)+' times slower as N+1. 90th percentile: '+ms(n.nplus1.p90_ms)+' against '+ms(n.joined.p90_ms)+' ms.'}
  else{const b=a.batch.ms,nm={autocommit_each:'one INSERT per row, each committed',one_tx_each:'one INSERT per row, one transaction',executemany:'executemany (pipelined)',multirow_1000:'INSERT of 1,000 rows at a time',unnest_arrays:'one INSERT from arrays (unnest)',copy:'COPY'};
    bars(el,Object.keys(nm).map(k=>({nm:nm[k],v:b[k],lab:ms(b[k])+' ms',c:k==='copy'?'var(--good)':k==='autocommit_each'?'var(--bad)':'var(--c1)'})),{log:true});
    cap.textContent='10,000 rows into a 6-column table, best of three, logarithmic bars. Committing each row waits for the log to be flushed every time (fsync on, synchronous_commit on); COPY streams all rows in one command: '+f(b.autocommit_each/b.copy)+' times faster than row by row.'}}
RD.seg($('rd-app-seg'),app);app('nplus1');const appCur=()=>(($('rd-app-seg').querySelector('.on')||{}).dataset||{}).m||'nplus1';RD.onRender(()=>app(appCur()));RD.onResize(()=>app(appCur()));
// 8. spills
function spill(m){const rows=Q.spill[m],el=$('rd-spill'),cap=$('rd-spill-cap');const best=Math.min(...rows.map(r=>r.ms));
  bars(el,rows.map(r=>{const sp=(r.temp_written||0)>0;return {nm:'work_mem '+r.work_mem,v:r.ms,lab:f(r.ms)+' ms',c:sp?'var(--bad)':'var(--good)',hl:r.work_mem==='4MB'}}));
  const d=rows.find(r=>r.work_mem==='4MB'),big=rows[rows.length-1],mem=rows.find(r=>!(r.temp_written>0));
  const what=m==='sort'?'Sort Method: '+d.method+', '+f(d.space_kb)+' kB on disk at 4 MB; '+big.method+' using '+f(big.space_kb)+' kB of memory at '+big.work_mem+' (in memory the rows take more room than in the compact temporary files)':
    m==='hashjoin'?'Hash Batches '+d.batches+' at 4 MB, peak '+f(d.peak_kb)+' kB; 1 batch from '+mem.work_mem+', peak '+f(mem.peak_kb)+' kB':'HashAggregate Batches '+d.batches+' and '+f(d.disk_kb)+' kB of disk at 4 MB; 1 batch from '+mem.work_mem+', '+f(mem.peak_kb)+' kB of memory';
  cap.innerHTML='Red: spilled to temporary files. <code>'+E(Q.spill_sql[m])+'</code>. '+E(what)+'. Default 4 MB against the fastest setting: '+(d.ms/best).toFixed(2)+' times.'}
RD.seg($('rd-spill-seg'),spill);spill('sort');const spCur=()=>(($('rd-spill-seg').querySelector('.on')||{}).dataset||{}).m||'sort';RD.onRender(()=>spill(spCur()));RD.onResize(()=>spill(spCur()));
// 9. parallel workers
function par(){const el=$('rd-par'),rows=Q.parallel,W=RD.width(el),H=200,L=46,R=12,T=14,B=34,t0=rows[0].ms;
  const xs=w=>L+(W-L-R)*w/8,ym=Math.max(...rows.map(r=>r.ms))*1.05,y=v=>T+(H-T-B)*(1-v/ym);let b='';
  [0,500,1000,1500].forEach(v=>{b+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-5,y(v)+4,f(v),{a:'end',fs:10.5,fill:'var(--mute)'})});
  for(let w=0;w<=8;w++)b+=RD.t(xs(w),H-B+15,w,{a:'middle',fs:10.5,fill:'var(--mute)'});
  b+=RD.t((L+W-R)/2,H-4,'max_parallel_workers_per_gather',{a:'middle',fs:11,fill:'var(--mute)'})+RD.t(4,10,'ms',{fs:10.5,fill:'var(--mute)'});
  const ideal=[];for(let w=0;w<=8;w+=.25)ideal.push(xs(w).toFixed(1)+','+y(t0/(1+w)).toFixed(1));
  b+='<polyline points="'+ideal.join(' ')+'" fill="none" stroke="var(--dim)" stroke-width="1.5" stroke-dasharray="4 4"/>';
  b+='<polyline points="'+rows.map(r=>xs(r.workers)+','+y(r.ms)).join(' ')+'" fill="none" stroke="var(--c1)" stroke-width="2"/>'+rows.map(r=>'<circle cx="'+xs(r.workers)+'" cy="'+y(r.ms)+'" r="3" fill="var(--c1)"><title>'+r.workers+' allowed, '+r.launched+' launched: '+r.ms+' ms</title></circle>'+RD.t(xs(r.workers)+(r.workers===8?-4:4),y(r.ms)-6,f(r.ms),{a:r.workers===8?'end':'start',fs:10,fill:'var(--ink)'})).join('');
  el.innerHTML='<div class="hmleg"><span><i style="display:inline-block;width:14px;height:3px;background:var(--c1);margin-right:4px"></i>measured</span><span><i style="display:inline-block;width:14px;height:0;border-top:2px dashed var(--dim);margin-right:4px"></i>perfect scaling (leader plus workers)</span></div><div class="rd-svg">'+RD.svg(W,H,b,'time by parallel workers')+'</div>';
  const best=rows.reduce((a,r)=>r.ms<a.ms?r:a);
  $('rd-par-cap').innerHTML='<code>'+E(Q.parallel_sql)+'</code> over 10,000,000 rows, warm cache, best of three. Serial: '+f(t0)+' ms; best: '+f(best.ms)+' ms with '+best.launched+' workers launched ('+(t0/best.ms).toFixed(1)+' times). Allowing 6 or 8 still launched 5: the size rule gives this table 5. The default allows 2: '+f(rows[2].ms)+' ms. The curve flattens because the leader must combine the workers\u2019 partial results and the laptop has 8 fast cores and 2 slow ones.'}
RD.onRender(par);RD.onResize(par);
// 10. generic plan sequence
function gen(m){const g=Q.generic,s=g[m],el=$('rd-gen'),lab=$('rd-gen-lab'),mx=Math.log10(10000),mn=Math.log10(0.3);
  el.innerHTML=s.map((r,i)=>{const h=Math.max(2,100*(Math.log10(r.ms)-mn)/(mx-mn));return '<div style="height:'+h.toFixed(1)+'%;background:'+(r.generic?'var(--bad)':'var(--c1)')+'" title="call '+(i+1)+': '+r.ms+' ms"><span>'+ms(r.ms)+'</span></div>'}).join('');
  lab.innerHTML=g.seq.map((o,i)=>'<div>'+(i+1)+'<br>'+(o===1?'<b>enterprise</b>':'org '+o)+'<br>'+(s[i].generic?'generic':'custom')+'</div>').join('');
  const t={auto:'Blue: custom plan; red: generic plan. Bars on a log scale, ms. Calls 7 and 8 reused the generic plan: the enterprise took '+f(s[6].ms)+' ms instead of '+f(s[5].ms)+' ms.',
   force_custom:'Every call planned for its own value: the enterprise took '+f(s[5].ms)+' and '+f(s[6].ms)+' ms, the small organisations under 1 ms. Planning cost about a millisecond per call.',
   hint:'Pinned with /*+ HashJoin(e c) SeqScan(e) */: every call runs a hash join over all chats. Small organisations: '+f(Math.min(...s.slice(0,5).map(r=>r.ms)))+' to '+f(Math.max(...s.slice(0,5).map(r=>r.ms)))+' ms instead of under 1 ms; the enterprise '+f(s[6].ms)+' ms.'};
  $('rd-gen-cap').textContent=t[m]+' Each bar is the best of three identical sessions.'}
RD.seg($('rd-gen-seg'),gen);gen('auto');
})();
