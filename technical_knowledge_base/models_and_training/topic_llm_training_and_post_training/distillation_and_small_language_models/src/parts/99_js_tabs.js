// ---- Tabs ---- (storage key dsl-tab: this page remembers its own last tab; the explainer-page template)
(function(){
  const bar=document.getElementById('tabs');const btns=[...bar.querySelectorAll('button')];
  const shown={};
  function show(id,save){
    btns.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id?'true':'false'));
    document.querySelectorAll('.tab').forEach(t=>{t.hidden=t.id!==id});
    // charts in a newly shown tab measure their width now
    (window.TAB_RENDER&&window.TAB_RENDER[id]||[]).forEach(f=>{try{f()}catch(e){}});
    shown[id]=1;dispatchEvent(new Event('resize'));
    if(save){try{localStorage.setItem('dsl-tab',id)}catch(e){}}
  }
  btns.forEach(b=>b.addEventListener('click',()=>show(b.dataset.t,true)));
  bar.addEventListener('keydown',e=>{const i=btns.findIndex(b=>b.getAttribute('aria-selected')==='true');
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const n=btns[(i+(e.key==='ArrowRight'?1:btns.length-1))%btns.length];n.focus();show(n.dataset.t,true)}});
  // links inside the reading tab that point at other tabs
  document.querySelectorAll('a[data-tab]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.tab,true);const to=a.dataset.to&&document.getElementById(a.dataset.to);(to||bar).scrollIntoView({block:'start'})}));
  // a link to a section in another tab (#s-..., #ds-...) opens that tab first
  document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href^="#"]:not([data-tab])');if(!a)return;
    const el=document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));const tab=el&&el.closest('.tab');
    if(tab&&tab.hidden){e.preventDefault();show(tab.id,true);el.scrollIntoView({block:'start'})}});
  let start='t-read';try{const v=localStorage.getItem('dsl-tab');if(v&&document.getElementById(v))start=v}catch(e){}
  // a link may name a tab in the URL (page/#t-kv): open it
  try{const h=decodeURIComponent(location.hash.slice(1));if(h.startsWith('t-')&&document.getElementById(h))start=h}catch(e){}
  show(start,false);
})();
