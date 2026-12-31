// ---- Advanced: predict-then-reveal questions, and the raw output of sigqueue.c ----
(function(){
  // Drills: <div class="drill"><div class="q">..</div><div class="opts"><button data-right>..</button>..</div><div class="ans" hidden>..</div></div>
  document.querySelectorAll('#t-adv .drill').forEach(d=>{
    const opts=d.querySelectorAll('.opts button'),ans=d.querySelector('.ans');
    opts.forEach(b=>b.addEventListener('click',()=>{
      opts.forEach(o=>{o.disabled=true;if(o.hasAttribute('data-right'))o.classList.add('right')});
      if(!b.hasAttribute('data-right'))b.classList.add('wrong');
      if(ans)ans.hidden=false;
    }));
  });
  const q=document.getElementById('rd-sigq-out');if(q&&window.PD)q.textContent='$ ./sigqueue 1000\n'+PD.sigq.raw;
})();
