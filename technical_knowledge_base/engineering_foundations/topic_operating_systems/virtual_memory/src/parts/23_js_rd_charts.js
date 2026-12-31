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

  // section 1: the job's address space (root's recording)
  const T=D.root_maps.totals,names={anon:'anonymous (allocators, 1 GiB reservation)',anon_res:'anonymous, resident-heavy',torch:'torch libraries (.so)',heap:'[heap] (brk)',numpy:'numpy libraries',clib:'C libraries',dataset:'dataset file (mmap)',exe:'python3.11 executable',pyext:'Python extension modules',file:'other files',stack:'[stack]',shm:'/dev/shm (batches, semaphores)',vdso:'[vdso] [vvar]'};
  const as=Object.keys(T).map(k=>({k,n:names[k]||k,cnt:T[k][0],kb:T[k][1]})).sort((a,b)=>b.kb-a.kb);
  bars('vm-as',as.map((r,i)=>({n:r.n,v:r.kb,c:'var(--c'+(1+i%6)+')',t:(r.kb>=10240?fmt(r.kb/1024)+' MiB':fmt(r.kb)+' KiB')})),{log:true,lo:8,cap:'Address space by kind of mapping (sum of VMA sizes, log scale). Reserved, not necessarily resident.'});
  set('vm-as-note',D.root_maps.n+' VMAs in the main process, '+fmt(as.reduce((s,r)=>s+r.kb,0)/1024)+' MiB of address space in total.');{const e=$('vm-as-cnt');if(e)e.textContent='VMAs per kind: '+as.map(r=>r.k+' '+r.cnt).join(', ')+'.';}
  { const e=$('vm-maps');if(e)e.textContent=D.root_maps.sample.filter((l,i)=>i<10||/stack|vvar/.test(l)).join('\n'); }

  set('vm-macpg',fmt(D.macos_pagesize));set('vm-pte4k',fmt(D.pte['4k']));

  // section 3: shootdowns
  bars('vm-shoot',D.shoot.map(r=>({n:r.threads+' other thread'+(r.threads===1?'':'s')+' running',v:r.ns,c:'var(--c1)',t:fmt(r.ns)+' ns'})).concat([{n:'page never touched (nothing to flush)',v:D.shoot_untouched_ns,c:'var(--c3)',t:fmt(D.shoot_untouched_ns)+' ns'}]),{max:2200,cap:'Time per mprotect call that changes a resident page (so the TLB entry must be invalidated everywhere), with 0 to 3 other threads of the process spinning on other CPUs. arm64, 4 CPUs of the VM, best of 5 runs of 40,000 calls.'});
  set('vm-shoot-note','Flat: on arm64 the broadcast TLBI costs the same whether or not other CPUs hold the address space. The same program on a multi-socket x86 server would grow with the CPU count (not run here). Raw: src/raw/vmlab.txt.');

  // section 4: huge pages
  const F=D.first_write;
  set('vm-k1',fmt(+D.env.pages_to_scan));set('vm-k2',D.env.max_ptes_none);
  set('vm-bl4',fmt(D.bloat['4k']));set('vm-blh',fmt(D.bloat.thp));set('vm-blr',fmt(D.bloat.thp/D.bloat['4k']));
  set('vm-thp0',fmt(F.thp.ms_runs[0],1));set('vm-thp2',fmt(F.thp.ms_runs[2],1));set('vm-ptethp',fmt(D.pte.thp));

  // section 5: locked memory
  { const e=$('vm-mlock');if(e)e.textContent=D.mlock_txt; }
})();
