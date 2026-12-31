// ---- Advanced tab: measured charts, tables and inline numbers (all from window.VM_DATA) ----
(function(){
  const D=window.VM_DATA,$=id=>document.getElementById(id),esc=RD.esc;
  const fmt=(x,d)=>Number(x).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
  const set=(id,v)=>{const e=$(id);if(e)e.textContent=v};
  // HTML bar rows: rows [{n (label), v (value), c (colour), t (text)}]; log: logarithmic scale
  function bars(id,rows,o){o=o||{};const el=$(id);if(!el)return;
    const max=o.max||Math.max(...rows.map(r=>r.v));const lg=!!o.log,lo=o.lo||1;
    const w=v=>lg?Math.max(1,100*Math.log10(Math.max(v,lo)/lo)/Math.log10(max/lo)):Math.max(0.5,100*v/max);
    el.innerHTML='<div class="bars">'+rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><div class="nm" title="'+esc(r.n)+'">'+r.n+'</div><div class="track"><div class="fill" style="width:'+w(r.v).toFixed(1)+'%;background:'+(r.c||'var(--c1)')+'"></div></div><div class="val">'+r.t+'</div></div>').join('')+'</div>'+(o.cap?'<p class="small mute" style="margin:4px 0 0">'+o.cap+'</p>':'');}
  window.VMB=bars;

  // section 4: fault table and inline numbers
  const F=D.first_write,Z=D.zero_page,RF=D.root_faults;
  const med=a=>{const s=a.map(x=>x.ms).sort((x,y)=>x-y);return s[(s.length-1)>>1]};
  const coldRun=RF.cold.slice().sort((a,b)=>a.ms-b.ms)[1],warmMs=med(RF.warm);
  const rows=[['First write, fresh anonymous memory (64 MiB)',F['4k'].faults,0,F['4k'].ms_median,'do_anonymous_page'],
    ['First read, fresh anonymous (shared zero page)',Z.read_faults,0,Z.read_ms,'do_anonymous_page, zero page'],
    ['Write after that read',Z.write_faults,0,Z.write_ms,'do_wp_page (zero page is read-only)'],
    ['Write after fork (copy-on-write), 256 MiB',D.cow_write['4k'].faults,0,D.cow_write['4k'].ms,'do_wp_page, wp_page_copy'],
    ['Read of the dataset, warm (root, 8 MiB)',RF.warm[0].minor,0,warmMs,'do_read_fault + fault-around'],
    ['Read of the dataset, cold (root, 8 MiB)',coldRun.minor,coldRun.major,coldRun.ms,'filemap_fault, readahead, I/O']];
  { const e=$('vm-flt-tbl');if(e)e.innerHTML='<thead><tr><th>Case <span class="meas">measured</span></th><th class="num">minor</th><th class="num">major</th><th class="num">ms</th><th class="num">us / fault</th><th>kernel path</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+r[0]+'</td><td class="num">'+fmt(r[1])+'</td><td class="num">'+fmt(r[2])+'</td><td class="num">'+fmt(r[3],2)+'</td><td class="num">'+fmt(r[3]*1000/(r[1]+r[2]),2)+'</td><td><code>'+r[4]+'</code></td></tr>').join('')+'</tbody>'; }
  set('vm-zr',fmt(Z.read_faults));set('vm-pop',fmt(D.populate.mmap_ms,1));set('vm-pop2',fmt(F['4k'].ms_median,1));

  // section 5: random rows and loading weights
  const R=D.rows,useful=20000*1028/1048576;
  const rr=[['pread, cold','pread_cold','var(--c2)'],['mmap, cold','mmap_cold','var(--c1)'],['mmap RANDOM, cold','mmap_random_cold','var(--c4)'],['pread, warm','pread_warm','var(--c2)'],['mmap, warm','mmap_warm','var(--c1)'],['mmap RANDOM, warm','mmap_random_warm','var(--c4)']];
  { const e=$('vm-rows');if(e){e.innerHTML='<div id="vm-rows-a"></div><div id="vm-rows-b" style="margin-top:10px"></div>';
    bars('vm-rows-a',rr.map(r=>({n:r[0],v:R[r[1]].us,c:r[2],t:fmt(R[r[1]].us,1)+' us'})),{cap:'Microseconds per row (median of 2 runs).'});
    bars('vm-rows-b',rr.slice(0,3).map(r=>({n:r[0],v:R[r[1]].read_mib,c:r[2],t:fmt(R[r[1]].read_mib,0)+' MiB'})),{max:260,cap:'Read from storage for the cold runs; the 20,000 rows hold '+fmt(useful,1)+' MiB. Amplification: '+rr.slice(0,3).map(r=>r[0]+' '+fmt(R[r[1]].read_mib/useful,1)+'x').join(', ')+'.'});}}
  set('vm-rows-note','Major faults, cold: mmap '+fmt(R.mmap_cold.majflt)+', mmap + MADV_RANDOM '+fmt(R.mmap_random_cold.majflt)+' (pread reads count as I/O, not faults). "mmap RANDOM" is the mapping after madvise(MADV_RANDOM). Its faster warm time was not investigated; warm times are dominated by Python indexing. Cold here means evicted from the VM\'s page cache; the VM\'s disk is itself a file cached by macOS, so a real disk is slower. Raw: src/raw/ of lesson 8, mmapread.txt.');
  { const e=$('vm-load');if(e)e.innerHTML='<thead><tr><th>Load 256 MiB, cold <span class="meas">measured</span></th><th class="num">call returns</th><th class="num">RSS after return</th><th class="num">then read every tensor</th><th class="num">RSS after reading</th></tr></thead><tbody>'+D.load.map(l=>'<tr><td><code>'+esc(l.name)+'</code></td><td class="num">'+fmt(l.return_ms,1)+' ms</td><td class="num">'+fmt(l.rss_return,0)+' MiB</td><td class="num">'+fmt(l.read_ms,1)+' ms</td><td class="num">'+fmt(l.rss_all,0)+' MiB</td></tr>').join('')+'</tbody>'; }

  // section 7: fork and copy-on-write
  const FK=D.fork,fk=(k,m)=>FK.find(x=>x.kind===k&&x.mib===m).us;
  bars('vm-fork',[0,256,1024].flatMap(m=>[{n:m+' MiB resident, 4 KiB pages',v:fk('4k',m),c:'var(--c2)',t:(fk('4k',m)>=1000?fmt(fk('4k',m)/1000,1)+' ms':fmt(fk('4k',m))+' us')},{n:m+' MiB resident, THP',v:fk('thp',m),c:'var(--c3)',t:(fk('thp',m)>=1000?fmt(fk('thp',m)/1000,1)+' ms':fmt(fk('thp',m))+' us')}]),{cap:'fork + child exit + wait, best of 5.'});
  set('vm-fork-note','4 KiB pages: ('+fmt(fk('4k',1024))+' - '+fmt(fk('4k',0))+') us / 1,024 MiB = '+fmt((fk('4k',1024)-fk('4k',0))/1024,1)+' us per resident MiB. THP at 1 GiB: '+fmt(fk('4k',1024)/fk('thp',1024),1)+'x faster. Raw: src/raw/ of lesson 8, vmlab.txt.');
  set('vm-cow4k',fmt(D.cow_write['4k'].ns_per_page));set('vm-cowthp',fmt(D.cow_write.thp.ns_per_page));
  const G=D.cow_gc;
  bars('vm-cowgc',[['child reads every list (reference counts)','touch','var(--c2)'],['child runs gc.collect() only','collect','var(--c2)'],['gc.freeze() in the parent, then gc.collect()','collect_frozen','var(--c3)'],['same data as one NumPy array, child sums it','numpy','var(--c3)']].map(r=>({n:r[0],v:G[r[1]],c:r[2],t:fmt(G[r[1]])+' pages'})),{max:17000});

})();
