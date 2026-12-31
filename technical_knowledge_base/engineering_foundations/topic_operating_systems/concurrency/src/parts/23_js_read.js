// ---- Reading tab: recorded outputs, measured charts and tables, drills ----
(function(){
  const D=window.CD,V=D.v,esc=RD.esc;
  // every <b data-k> shows the recorded value (check_embed.py also checks the written fallback)
  document.querySelectorAll('[data-k]').forEach(el=>{const k=el.dataset.k;if(V[k]!==undefined)el.textContent=V[k]});
  const put=(id,txt)=>{const el=document.getElementById(id);if(el)el.innerHTML=txt};
  const lines=(s,f)=>s.split('\n').filter(f).join('\n');
  const hl=(s,re)=>esc(s).split('\n').map(l=>re.test(l)?'<span class="hl">'+l+'</span>':l).join('\n');
  // section 1: clone recipe (the last three system calls) and TLS addresses
  const thr=D.raw.threads;
  const tr=thr.split('## strace -f of creating one thread')[1]||'';
  const tl=tr.split('\n').filter(l=>/MAP_STACK|8388608|clone\(|exit\(0\)/.test(l));
  put('rd-clone','<span class="c">$ strace -f -e trace=clone,clone3,mmap,mprotect,munmap,exit ./threads one   (last lines)</span>\n'+hl(tl.join('\n'),/clone\(/));
  put('rd-tls','<span class="c">$ ./threads</span>\n'+esc(lines(thr.split('## strace')[0],l=>/^thread|^default/.test(l))));
  // section 2: Peterson
  put('rd-peterson','<span class="c">$ for r in 1 2 3 4 5; do ./peterson plain 20000000; done; ... seqcst ...</span>\n'+hl(D.raw.peterson.trim(),/plain .* lost [1-9]/));
  put('rd-peterson-note','With plain variables the lock failed in every run: <b>'+V['pt.plain.lost']+'</b> increments lost out of 40 million, so two threads were inside together that many times (the <code>overlaps_seen</code> check catches only the rare cases where the overlap is still visible when the second thread looks). With sequentially consistent atomics: <b>'+V['pt.seqcst.lost']+'</b> lost in '+V['pt.runs']+' runs. Rare, timing-dependent, and real; on a quiet machine it fails more often, on a busy one less.');
})();

// ---- Section 1: one process, three threads (static picture, drawn at the measured width) ----
(function(){const el=document.getElementById('rd-thr-svg');if(!el)return;
  const t=RD.t,box=(x,y,w,h,fill,stroke)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="6" fill="'+fill+'" stroke="'+stroke+'"/>';
  const L=['registers, program counter','its own stack (8 MiB reserved)','thread-local storage (errno)','thread id; scheduled separately'];
  function draw(){const W=Math.min(760,RD.width(el)),wide=W>=600;let s='',H;
    s+=t(10,18,'one process: one address space',{w:600,fs:12});
    s+=box(10,26,W-20,wide?44:58,'var(--soft)','var(--line)');
    if(wide){s+=t(20,44,'shared by every thread: code, global variables, heap (tensors, Python objects),',{fs:11.5})+t(20,60,'open file descriptors, signal handlers, current directory, memory mappings',{fs:11.5})}
    else{s+=t(18,42,'shared by every thread: code, globals,',{fs:11.5})+t(18,57,'heap (tensors, Python objects), open files,',{fs:11.5})+t(18,72,'signal handlers, memory mappings',{fs:11.5})}
    const y0=wide?82:96;
    if(wide){const cw=(W-20-16)/3;['main thread','thread 1','thread 2'].forEach((n,i)=>{const x=10+i*(cw+8);
        s+=box(x,y0,cw,108,'var(--bg)','var(--c'+(i+1)+')')+t(x+10,y0+18,n,{w:600,fs:12,fill:'var(--c'+(i+1)+')'});
        L.forEach((l,k)=>s+=t(x+10,y0+38+k*18,l,{fs:11}))});H=y0+116}
    else{['main thread','thread 1','thread 2'].forEach((n,i)=>{const y=y0+i*62;
        s+=box(10,y,W-20,56,'var(--bg)','var(--c'+(i+1)+')')+t(18,y+16,n,{w:600,fs:12,fill:'var(--c'+(i+1)+')'});
        s+=t(18,y+32,'registers, PC, its own stack (8 MiB)',{fs:11})+t(18,y+48,'thread-local storage; own thread id',{fs:11})});H=y0+3*62}
    el.innerHTML=RD.svg(W,H,s,'One process with three threads');}
  RD.onRender(draw,'t-adv');RD.onResize(draw,'t-adv');draw();})();

// ---- Section 3: seven locks, four situations (measured) ----
(function(){const el=document.getElementById('rd-lk-chart');if(!el)return;const L=window.CD.locks;
  const names={spin:'Spinlock (xchg)',yield:'Spin + sched_yield',sysc:'Wake on every unlock',futex:'Futex, hand-built',mutex:'pthread_mutex_t',adaptive:'Adaptive mutex',atomic:'Atomic add, no lock',spin1:'1 thread alone (baseline)'};
  const cols={spin:'var(--c2)',yield:'var(--c5)',sysc:'var(--c4)',futex:'var(--c3)',mutex:'var(--c1)',adaptive:'var(--c6)',atomic:'var(--mute)',spin1:'var(--dim)'};
  const caps={S1:'One thread, 10 million acquisitions, nothing inside the lock: the pure cost of lock() plus unlock().',
    S2:'Four threads on four CPUs, 500,000 acquisitions each; about 15 ns of work inside the lock and 60 ns outside.',
    S3:'Four threads on four CPUs, nothing inside or outside: maximum contention. Lower is not fairer (see text).',
    S4:'Four threads on ONE CPU, 20,000 acquisitions each; about 600 ns inside the lock, 30 ns outside: the holder is often preempted inside.'};
  let sc='S1',me='wall';
  function draw(){const d=L[sc]||{};const keys=Object.keys(names).filter(k=>d[k]);
    const W=RD.width(el),lw=Math.min(170,W*0.38),bw=W-lw-70,rh=22,H=keys.length*rh+24;
    const mx=Math.max(...keys.map(k=>Math.max(...(me==='wall'?d[k].runs:d[k].cpuruns))));
    let s='';keys.forEach((k,i)=>{const y=6+i*rh,v=d[k][me],runs=me==='wall'?d[k].runs:d[k].cpuruns;
      s+=RD.t(lw-6,y+14,names[k],{a:'end',fs:11.5});
      s+='<rect x="'+lw+'" y="'+(y+3)+'" width="'+Math.max(1,v/mx*bw)+'" height="'+(rh-8)+'" rx="2" fill="'+cols[k]+'"/>';
      const lo=Math.min(...runs),hi=Math.max(...runs);s+='<line x1="'+(lw+lo/mx*bw)+'" x2="'+(lw+hi/mx*bw)+'" y1="'+(y+rh/2+1)+'" y2="'+(y+rh/2+1)+'" stroke="var(--ink)" stroke-width="1"/>';
      s+=RD.t(lw+v/mx*bw+6,y+14,v.toFixed(1)+' ns',{fs:11});});
    el.innerHTML=RD.svg(W,H-14,s,'Lock cost by implementation');
    document.getElementById('rd-lk-cap').textContent='Nanoseconds per acquisition ('+(me==='wall'?'wall-clock time':'CPU time of all threads')+'); bar = median of 3 runs, line = range. '+caps[sc]+' Raw: src/runs/out/locks.txt.';}
  RD.seg(document.getElementById('rd-lk-sc'),m=>{sc=m;draw()});RD.seg(document.getElementById('rd-lk-me'),m=>{me=m;draw()});
  RD.onRender(draw,'t-adv');RD.onResize(draw,'t-adv');draw();})();

// ---- Section 5: GIL latency (measured) ----
(function(){const el=document.getElementById('rd-gil-chart');if(!el)return;const G=window.CD.gil;
  function draw(){const rows=G.slice().sort((a,b)=>b.iv-a.iv||a.n-b.n);const W=RD.width(el),lw=Math.min(210,W*0.45),bw=W-lw-80,rh=24,H=rows.length*rh+24;
    const mx=Math.max(...rows.map(r=>r.p99));let s='';
    rows.forEach((r,i)=>{const y=6+i*rh;s+=RD.t(lw-6,y+14,(r.n===0?'no busy thread':r.n+' busy thread'+(r.n>1?'s':''))+', interval '+r.iv+' ms',{a:'end',fs:11.5});
      s+='<rect x="'+lw+'" y="'+(y+3)+'" width="'+Math.max(1,r.med/mx*bw)+'" height="'+(rh-9)+'" rx="2" fill="'+(r.iv<1?'var(--c3)':'var(--c2)')+'"/>';
      s+='<line x1="'+(lw+r.med/mx*bw)+'" x2="'+(lw+r.p99/mx*bw)+'" y1="'+(y+rh/2)+'" y2="'+(y+rh/2)+'" stroke="var(--mute)" stroke-dasharray="2 2"/>';
      s+=RD.t(lw+r.p99/mx*bw+5,y+14,r.med.toFixed(1)+' ms',{fs:11});});
    el.innerHTML=RD.svg(W,H-14,s,'GIL wake-up delay');
    document.getElementById('rd-gil-cap').textContent='How late a 2 ms sleep wakes: bar = median, dashes reach the 99th percentile. Median of three runs of 300 sleeps each; raw: src/runs/out/gil.txt. With no busy thread the delay is the VM\'s own timer and wake-up latency.';}
  RD.onRender(draw,'t-adv');RD.onResize(draw,'t-adv');draw();})();
