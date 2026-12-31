// ---- Reading tab: recorded outputs, measured charts and tables, drills ----
(function(){
  const D=window.CD,V=D.v,esc=RD.esc;
  // every <b data-k> shows the recorded value (check_embed.py also checks the written fallback)
  document.querySelectorAll('[data-k]').forEach(el=>{const k=el.dataset.k;if(V[k]!==undefined)el.textContent=V[k]});
  // drills: predict, then reveal
  document.querySelectorAll('.drill').forEach(d=>{
    const opts=d.querySelectorAll('.opts button'),ans=d.querySelector('.ans');
    opts.forEach(b=>b.addEventListener('click',()=>{
      opts.forEach(o=>{o.disabled=true;if(o.hasAttribute('data-right'))o.classList.add('right')});
      if(!b.hasAttribute('data-right'))b.classList.add('wrong');
      if(ans)ans.hidden=false;
    }));
  });
  const put=(id,txt)=>{const el=document.getElementById(id);if(el)el.innerHTML=txt};
    const hl=(s,re)=>esc(s).split('\n').map(l=>re.test(l)?'<span class="hl">'+l+'</span>':l).join('\n');
  put('rd-mpfutex','<span class="c">$ strace -f -e trace=futex python3 mp_futex.py</span>\n'+esc(D.raw.mp_futex.trim()));
  put('rd-cv','<span class="c">$ for m in if while onecond; do for r in 1 2 3; do ./condvar $m 200000; done; done</span>\n'+hl(D.raw.condvar.trim(),/HANG|woke_to_empty_slot [1-9]/));
  put('rd-dl','<span class="c">$ sh deadlock.sh   # py-spy and /proc on a running deadlock.py</span>\n'+hl(D.raw.deadlock.trim(),/deadlock\.py:1[3]\)|deadlock\.py:21\)|futex_wait_queue_me/));
  put('rd-dlc',esc(D.raw.deadlock_c.trim()));put('rd-flk',hl(D.raw.forklock.replace(/^###.*\n+/gm,'').trim(),/futex_wait_queue_me|forklock\.py:19|still stuck/));
  // ping-pong table
  (function(){const P=D.pp,r=(c,m)=>P[c]&&P[c][m];
    const row=(c,lab)=>'<tr><td>'+lab+'</td><td class="num">'+r(c,'futex').toFixed(1)+' µs</td><td class="num">'+r(c,'condvar').toFixed(1)+' µs</td><td class="num">'+(c==='1cpu'?(r(c,'spin')/1000).toFixed(1)+' ms':r(c,'spin').toFixed(2)+' µs')+'</td></tr>';
    put('rd-pp-tbl','<thead><tr><th>Where the two threads run</th><th class="num">futex wait/wake</th><th class="num">mutex + condvar</th><th class="num">spin on an atomic</th></tr></thead><tbody>'+row('1cpu','Both on one CPU')+row('2cpu','On two CPUs')+'</tbody>');})();
  // section 10: the job, per torch thread count
  (function(){const el=document.getElementById('rd-job');if(!el)return;
    function show(n){const b=D.job[n]||'';el.innerHTML='<span class="c">$ sh job_threads.sh '+n+'</span>\n'+hl(b.trim(),/^calls: futex|^## strace|x OpenMP/)}
    RD.seg(document.getElementById('rd-job-th'),show);show('2');})();
})();
