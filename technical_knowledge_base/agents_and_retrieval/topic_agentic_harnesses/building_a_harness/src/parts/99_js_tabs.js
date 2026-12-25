// ---- Tabs ----
(function(){
  const bar=document.getElementById('tabs');const btns=[...bar.querySelectorAll('button')];
  const shown={};
  function show(id,save){
    btns.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id?'true':'false'));
    document.querySelectorAll('.tab').forEach(t=>{t.hidden=t.id!==id});
    // charts in a newly shown tab measure their width now
    (window.TAB_RENDER&&window.TAB_RENDER[id]||[]).forEach(f=>{try{f()}catch(e){}});
    shown[id]=1;dispatchEvent(new Event('resize'));
    if(save){try{localStorage.setItem('hb-tab',id)}catch(e){}}
  }
  btns.forEach(b=>b.addEventListener('click',()=>show(b.dataset.t,true)));
  bar.addEventListener('keydown',e=>{const i=btns.findIndex(b=>b.getAttribute('aria-selected')==='true');
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const n=btns[(i+(e.key==='ArrowRight'?1:btns.length-1))%btns.length];n.focus();show(n.dataset.t,true)}});
  // links inside the reading tab that point at other tabs
  document.querySelectorAll('a[data-tab]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.tab,true);const to=a.dataset.to&&document.getElementById(a.dataset.to);(to||bar).scrollIntoView({block:'start'})}));
  let start='t-read';try{const v=localStorage.getItem('hb-tab');if(v&&btns.some(b=>b.dataset.t===v))start=v}catch(e){}
  // a link may name a tab in the URL (page/#t-kv): open it
  // any other id in the URL (page/#hb-s6, and the old tab #t-edit): open the tab that holds it and go there
  function hash(){let e=null;try{e=document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch(x){}
    const t=e&&e.closest('.tab');if(!t)return null;if(t===e){show(e.id,false);return e}
    show(t.id,false);for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;
    requestAnimationFrame(()=>e.scrollIntoView({block:'start'}));return e}
  if(!hash())show(start,false);addEventListener('hashchange',hash);
})();
