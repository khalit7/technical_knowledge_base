// ---- Lesson 8 (Advanced tab): A3's tables, the measured time at every size against the two models, from window.L8 ----
(function(){const L=window.L8,$=id=>document.getElementById(id);if(!L)return;
  const sz=b=>b>=1073741824?(b/1073741824)+' GiB':b>=1048576?(b/1048576)+' MiB':b>=1024?(b/1024)+' KiB':b+' B';
  const f=v=>v>=1000?Math.round(v).toLocaleString('en-US'):v>=10?v.toFixed(1):v.toFixed(2);
  function table(id,title,rows,ab){const el=$(id);if(!el)return;const a=ab.alpha*1e6,b=ab.beta/1e6,af=ab.alpha_fit*1e6,bf=ab.beta_fit/1e6;
    let h='<tr><th>'+title+'</th><th class="n">measured, µs</th><th class="n">read off the ends, µs</th><th class="n">error</th><th class="n">fitted, µs</th><th class="n">error</th></tr>';
    rows.forEach(r=>{const n=r[0],m=r[1],p=a+n/b,q=af+n/bf,e=x=>Math.round(100*(x-m)/m)+'%';h+='<tr><td>'+sz(n)+'</td><td class="n">'+f(m)+'</td><td class="n">'+f(p)+'</td><td class="n">'+e(p)+'</td><td class="n">'+f(q)+'</td><td class="n">'+e(q)+'</td></tr>'});
    el.innerHTML=h}
  table('l8-a3-copy','Pinned copy, host to GPU 0',L.d.copy.h2d.pinned,L.d.ab_copy);
  table('l8-a3-coll','All-reduce, 2 GPUs (NCCL)',L.d.coll.all_reduce,L.d.ab_coll);
})();
