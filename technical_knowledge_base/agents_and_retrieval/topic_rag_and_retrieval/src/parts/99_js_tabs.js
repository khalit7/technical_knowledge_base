// ---- Tabs ---- (replace rag-tab with the page prefix plus "-tab", e.g. gm-tab, so each page remembers its own last tab)
(function(){
  const bar=document.getElementById('tabs');const btns=[...bar.querySelectorAll('button')];
  const shown={};
  function show(id,save){
    btns.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id?'true':'false'));
    document.querySelectorAll('.tab').forEach(t=>{t.hidden=t.id!==id});
    // charts in a newly shown tab measure their width now
    (window.TAB_RENDER&&window.TAB_RENDER[id]||[]).forEach(f=>{try{f()}catch(e){}});
    shown[id]=1;dispatchEvent(new Event('resize'));
    if(save){try{localStorage.setItem('rag-tab',id)}catch(e){}}
  }
  btns.forEach(b=>b.addEventListener('click',()=>show(b.dataset.t,true)));
  bar.addEventListener('keydown',e=>{const i=btns.findIndex(b=>b.getAttribute('aria-selected')==='true');
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const n=btns[(i+(e.key==='ArrowRight'?1:btns.length-1))%btns.length];n.focus();show(n.dataset.t,true)}});
  // links inside the reading tab that point at other tabs
  document.querySelectorAll('a[data-tab]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.tab,true);const to=a.dataset.to&&document.getElementById(a.dataset.to);(to||bar).scrollIntoView({block:'start'})}));
  let to=null,start='t-read';try{const v=localStorage.getItem('rag-tab');if(v&&document.getElementById(v))start=v}catch(e){}
  // a link may name a tab in the address (page/#t-map), or any element inside a tab (page/#rd-s4, page/#map-s-atlas, both in Advanced since the page became lesson 0): open that tab and go there
  const find=()=>{try{const h=decodeURIComponent(location.hash.slice(1)),e=h&&document.getElementById(h),p=e&&e.closest('.tab');if(p){start=p.id;to=e===p?null:e;return true}}catch(e){}return false};
  // the older Advanced and Tool map tabs moved to the course's last page on 2026-12-24: old addresses go there
  const old=()=>{let h=location.hash.slice(1);try{h=decodeURIComponent(h)}catch(e){}if(h==='rd-s8')location.replace('#l0-course');else if(/^(t-adv|t-map|l0-adv|rd-|map-|stg-|sx-)/.test(h)&&!document.getElementById(h))location.replace('choosing_a_retrieval_design/'+(location.protocol==='file:'?'index.html':'')+'#'+(h==='l0-adv'?'t-adv':h))};
  old();addEventListener('hashchange',old);
  find();
  show(start,false);if(to)to.scrollIntoView({block:'start'});
  addEventListener('hashchange',()=>{if(find()&&document.getElementById(start).hidden){show(start,true);if(to)to.scrollIntoView({block:'start'})}});
})();
