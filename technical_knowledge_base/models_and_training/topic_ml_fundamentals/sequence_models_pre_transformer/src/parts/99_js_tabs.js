// ---- Tabs ---- (storage key sq-tab: this page remembers its own last tab)
(function(){
  const bar=document.getElementById('tabs');const btns=[...bar.querySelectorAll('button')];
  const shown={};
  function show(id,save){
    btns.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id?'true':'false'));
    document.querySelectorAll('.tab').forEach(t=>{t.hidden=t.id!==id});
    // charts in a newly shown tab measure their width now
    (window.TAB_RENDER&&window.TAB_RENDER[id]||[]).forEach(f=>{try{f()}catch(e){}});
    shown[id]=1;dispatchEvent(new Event('resize'));
    if(save){try{localStorage.setItem('sq-tab',id)}catch(e){}}
  }
  btns.forEach(b=>b.addEventListener('click',()=>show(b.dataset.t,true)));
  bar.addEventListener('keydown',e=>{const i=btns.findIndex(b=>b.getAttribute('aria-selected')==='true');
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const n=btns[(i+(e.key==='ArrowRight'?1:btns.length-1))%btns.length];n.focus();show(n.dataset.t,true)}});
  // links inside the reading tab that point at other tabs
  document.querySelectorAll('a[data-tab]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.tab,true);const to=a.dataset.to&&document.getElementById(a.dataset.to),box=to&&to.closest('details');if(box)box.open=true;(to||bar).scrollIntoView({block:'start'})}));
  // the 3D figure stands in a closed box: it measures its width when the box opens
  document.querySelectorAll('details').forEach(d=>d.addEventListener('toggle',()=>{if(d.open&&d.querySelector('[id^=stg-]'))dispatchEvent(new Event('resize'))}));
  let to=null,start='t-read';try{const v=localStorage.getItem('sq-tab');if(v&&document.getElementById(v))start=v}catch(e){}
  // a link may name a tab in the URL (page/#t-more): open it
  try{const h=decodeURIComponent(location.hash.slice(1));const t=h&&document.getElementById(h);
    // or any element inside a tab (page/#stg-lstm): open that tab and go there
    // (the ids of the page before the course, rd-... and stg-..., are on the Advanced tab: a deep link to one opens it there)
    if(t){for(let d=t.closest('details');d;d=d.parentElement.closest('details'))d.open=true;const p=t.closest('.tab');if(p){start=p.id;if(p!==t)to=t}}}catch(e){}
  show(start,false);if(to)to.scrollIntoView({block:'start'});
})();
