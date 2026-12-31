// ---- Reading tab: measured charts, tables and inline numbers (all from window.VM_DATA) ----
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

  set('vm-minfree',fmt(+D.env.min_free_kbytes));
  // sections 9, 10
  { const c=$('vm-commit');if(c)c.textContent=D.commit_txt; }
  set('vm-cl',fmt(D.commit.CommitLimit_kb));

  // section 12: scenario summary and oom_score
  const CG=D.cg,mib=k=>fmt(k/1024);
  const peak=(s,i)=>Math.max(...CG[s].samples.map(x=>x[i]));
  const sc=[['pagecache','Write then read a 768 MiB file','page cache filled to the limit and was recycled'],['anon_oom','A process grows 32 MiB at a time, no swap','page cache dropped first, then the process was killed'],['swap','A process needs 640 MiB, swap allowed','alive, ~'+mib((a=>a[a.length>>1])(CG.swap.samples.filter(x=>x[2]>300*1024).map(x=>x[5]).sort((p,q)=>p-q)))+' MiB in swap (median while walking), passes of 4 to 5 s'],['shm','320 MiB in /dev/shm, then a 320 MiB process','killed; the /dev/shm file outlived it']];
  { const e=$('vm-cgsum');if(e)e.innerHTML='<thead><tr><th>Run</th><th class="num">peak anon</th><th class="num">peak file</th><th class="num">max events</th><th class="num">oom_kill</th><th>Outcome</th></tr></thead><tbody>'+sc.map(r=>'<tr><td><a href="#cg-card" data-sc="'+r[0]+'">'+r[1]+'</a></td><td class="num">'+mib(peak(r[0],2))+' MiB</td><td class="num">'+mib(peak(r[0],3))+' MiB</td><td class="num">'+fmt(CG[r[0]].events.max)+'</td><td class="num">'+CG[r[0]].events.oom_kill+'</td><td>'+r[2]+'</td></tr>').join('')+'</tbody>';
    if(e)e.addEventListener('click',ev=>{const a=ev.target.closest('a[data-sc]');if(!a)return;ev.preventDefault();if(window.VMCG)VMCG.pick(a.dataset.sc);const c=$('cg-card');if(c)c.scrollIntoView({block:'start'})}); }
  const O=D.oom,tot=Math.floor(O.memtotal_kb/4)+Math.floor(O.swaptotal_kb/4);
  const memcgTot=262144;
  { const e=$('vm-oom');if(e)e.innerHTML='<thead><tr><th>Process</th><th class="num">rss pages</th><th class="num">page tables</th><th class="num">adj</th><th class="num">formula</th><th class="num">kernel</th><th class="num">points in the 1 GiB cgroup OOM</th></tr></thead><tbody>'+O.procs.map((p,i)=>{
      const base=p.rss_pages+Math.floor(p.vmswap_kb/4)+Math.floor(p.vmpte_kb*1024/4096);const bad=base+p.oom_score_adj*Math.floor(tot/1000);
      const pred=Math.floor((1000+Math.floor(bad*1000/tot))*2/3);const cgp=base+p.oom_score_adj*Math.floor(memcgTot/1000);
      return '<tr><td>'+['A, holds 100 MiB','B, holds 300 MiB','C, holds 200 MiB','D, holds 100 MiB'][i]+'</td><td class="num">'+fmt(p.rss_pages)+'</td><td class="num">'+fmt(p.vmpte_kb)+' KiB</td><td class="num">'+p.oom_score_adj+'</td><td class="num">'+pred+'</td><td class="num">'+p.oom_score+(pred===p.oom_score?' <span class="pill ok">=</span>':' <span class="pill bad">!=</span>')+'</td><td class="num">'+fmt(cgp)+'</td></tr>'}).join('')+'</tbody>'; }
  set('vm-oom-note','totalpages for /proc = MemTotal + SwapTotal = '+fmt(tot)+' pages of the whole VM, so the 1 GiB limit plays no part in oom_score, and adj 500 adds 500 x '+fmt(Math.floor(tot/1000))+' points. In the cgroup OOM, totalpages = 262,144 (1 GiB, no swap): adj 500 adds only 131,000, but that is still half the limit, so C would be chosen before B, which holds more. D tried to set -500 and was refused. Raw: src/raw/oomscore.txt.');

  // section 13: RSS, PSS, USS of the job
  const J=D.job;
  { const e=$('vm-pss');if(e){const mx=Math.max(...J.map(p=>p.rss));
    const seg=(p)=>[['Shared_Clean',p.sc,'var(--c6)'],['Shared_Dirty',p.sd,'var(--c1)'],['Private_Clean',p.pc,'var(--c5)'],['Private_Dirty',p.pd,'var(--c2)']];
    e.innerHTML='<div class="leg">'+seg(J[0]).map(s=>'<span style="--sw:'+s[2]+'">'+s[0]+'</span>').join('')+'</div>'+J.map((p,i)=>'<div class="split" style="grid-template-columns:minmax(0,6.5em) minmax(0,1fr)"><div class="small"><b>'+(i?'worker '+i:'main')+'</b></div><div><div class="sb" style="width:'+(100*p.rss/mx).toFixed(1)+'%">'+seg(p).map(s=>'<span title="'+s[0]+' '+mib(s[1])+' MiB" style="width:'+(100*s[1]/p.rss).toFixed(1)+'%;background:'+s[2]+'"></span>').join('')+'</div><div class="small mute">RSS '+mib(p.rss)+' MiB, PSS '+mib(p.pss)+' MiB, USS '+mib(p.uss)+' MiB</div></div></div>').join('');}}
  const sum=k=>J.reduce((s,p)=>s+p[k],0);
  set('vm-pss-note','Sums over the three processes: RSS '+mib(sum('rss'))+' MiB, PSS '+mib(sum('pss'))+' MiB, USS '+mib(sum('uss'))+' MiB. Bar length is RSS. Sampled 1.8 s into a 300-step run with 2 fork-started workers. Raw: src/raw/job_mem.txt.');
})();
