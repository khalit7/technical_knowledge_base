// ---- Lesson 5 figures (Reading tab): the most repeated texts, where copies go, the six-page walk, memorization bars and one example.
// Data: window.L5 (26_js_l5_data.js, written by lesson/make_l5.py from lesson/out/*.json). Static figures; redrawn on resize.
(function(){
  const L=window.L5,$=id=>document.getElementById(id);if(!L)return;
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt=x=>Math.round(x).toLocaleString('en-GB');
  const FATE={url:'URL filter',language:'language ID',rules:'rule filters','reached exact dedup':'reach stage 5'};
  function top(){const el=$('l5-top');if(!el)return;
    el.innerHTML='<div class="l5-top">'+L.pool_top.map(t=>{const f=Object.entries(t.fates).sort((a,b)=>b[1]-a[1])[0][0];
      return '<div class="it"><span class="n">'+fmt(t.pages)+'</span> pages <span class="m">from '+fmt(t.hosts)+' hosts; removed by '+FATE[f]+'</span><pre>'+esc(t.start.replace(/\n/g,' / '))+'</pre></div>'}).join('')+'</div>'}
  function fates(){const el=$('l5-fates');if(!el)return;const order=['language','rules','url','reached exact dedup'],max=Math.max(...order.map(k=>L.fates[k]));
    el.innerHTML='<div class="l5-bars">'+order.map(k=>{const v=L.fates[k],c=k==='reached exact dedup'?'var(--c1)':'var(--mute)';
      return '<div class="row'+(k==='reached exact dedup'?' hl':'')+'"><span class="nm">'+FATE[k]+'</span><span class="track"><span class="fill" style="width:'+Math.max(.6,100*v/max).toFixed(2)+'%;background:'+c+'"></span></span><span class="val">'+fmt(v)+'</span></div>'}).join('')+'</div>'}
  function walk(){const el=$('l5-walk');if(!el)return;const seen={},col={},C=['var(--c1)','var(--c6)','var(--c4)'];let n=0;
    const host=u=>u.split('/')[2];
    el.innerHTML='<table class="l5-walk"><tr><th>Step, page</th><th>Host, start of text</th><th>Hash</th><th>Result</th></tr>'+L.walk.map((w,i)=>{const h=w.hash.slice(0,8);
      if(!(h in col))col[h]=C[n++%3];const dup=h in seen;if(!dup)seen[h]=w.doc;
      return '<tr><td>'+(i+1)+'. '+w.doc+'</td><td>'+esc(host(w.url))+'<br><span class="m" style="color:var(--mute)">'+esc((w.start.split('\n').find(l=>l.length>15)||w.start).slice(0,40))+'</span></td><td><code style="background:color-mix(in srgb,'+col[h]+' 22%,transparent)">'+h+'</code></td><td>'+(dup?'<span class="rm">&#10007; removed</span><br><span style="color:var(--mute)">same text as '+seen[h]+'</span>':'<span class="kp">&#10003; kept</span>')+'</td></tr>'}).join('')+'</table>'}
  function memo(){const el=$('l5-memo-fig');if(!el)return;const R=L.memo_rows;if(!R){el.innerHTML='<p class="l5-cap">(runs pending)</p>';return}
    const w=Math.max(280,Math.min(560,el.clientWidth||460)),G=R.groups,rowH=42,h=30+G.length*rowH+24,lx=118,rx=w-14,X=v=>lx+(rx-lx)*v/100;
    let g='';for(let v=0;v<=100;v+=25){g+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="22" y2="'+(h-22)+'" stroke="var(--line)"/><text x="'+X(v)+'" y="'+(h-8)+'" font-size="11" text-anchor="middle" fill="var(--mute)">'+v+'</text>'}
    G.forEach((gr,i)=>{const y0=30+i*rowH;g+='<text x="'+(lx-8)+'" y="'+(y0+17)+'" font-size="12" text-anchor="end" fill="var(--ink)">'+esc(gr.label)+'</text>';
      [['dedup','var(--mute)',0],['copies','var(--c1)',1]].forEach(([k,c,j])=>{const v=gr[k],m=(v[0]+v[1])/2,y=y0+j*15;
        g+='<rect x="'+lx+'" y="'+y+'" width="'+Math.max(1,X(m)-lx).toFixed(1)+'" height="12" rx="2" fill="'+c+'" opacity=".75"/>';
        v.forEach(s=>{g+='<circle cx="'+X(s).toFixed(1)+'" cy="'+(y+6)+'" r="3" fill="var(--ink)"/>'});
        g+='<text x="'+Math.min(rx-2,X(m)+8).toFixed(1)+'" y="'+(y+10)+'" font-size="11" fill="var(--ink)"'+(X(m)+40>rx?' text-anchor="end"':'')+'>'+v.join(', ')+'</text>'})});
    g+='<rect x="'+lx+'" y="6" width="10" height="10" fill="var(--mute)" opacity=".75"/><text x="'+(lx+14)+'" y="15" font-size="11" fill="var(--ink)">deduplicated set</text><rect x="'+(lx+130)+'" y="6" width="10" height="10" fill="var(--c1)" opacity=".75"/><text x="'+(lx+144)+'" y="15" font-size="11" fill="var(--ink)">set with copies</text>';
    el.innerHTML='<svg viewBox="0 0 '+w+' '+h+'" width="100%" role="img" aria-label="Pages memorized out of 100 per group, for each training set">'+g+'</svg>';
    const E=L.example,ex=$('l5-memo-ex');if(E&&ex)ex.innerHTML='<div class="l5-ttl" style="margin-top:14px">'+esc(E.title)+'</div>'+E.rows.map(r=>'<div class="l5-ex"><b style="font-family:var(--sans,inherit)">'+esc(r[0])+', '+r[2]+' of 50 right</b>\n<span class="l5-pp">'+esc(E.prompt)+'</span><span class="l5-ww">'+esc(r[1])+'</span></div>').join('')+'<p class="l5-cap">'+E.cap+'</p>'}
  function all(){[top,fates,walk,memo].forEach(f=>{try{f()}catch(e){window.__jsErr&&__jsErr('l5 fig: '+e.message)}})}
  all();let t=0;addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(memo,80)});
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-read']=window.TAB_RENDER['t-read']||[]).push(memo);
})();
