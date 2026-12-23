// ---- Tabs ---- (the template's, with one addition: a link to an id inside a closed tab opens that tab)
(function(){
  const bar=document.getElementById('tabs');const btns=[...bar.querySelectorAll('button')];
  const shown={};
  function show(id,save){
    btns.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id?'true':'false'));
    document.querySelectorAll('.tab').forEach(t=>{t.hidden=t.id!==id});
    // charts in a newly shown tab measure their width now
    (window.TAB_RENDER&&window.TAB_RENDER[id]||[]).forEach(f=>{try{f()}catch(e){}});
    shown[id]=1;dispatchEvent(new Event('resize'));
    if(save){try{localStorage.setItem('mlmap-tab',id)}catch(e){}}
  }
  btns.forEach(b=>b.addEventListener('click',()=>show(b.dataset.t,true)));
  bar.addEventListener('keydown',e=>{const i=btns.findIndex(b=>b.getAttribute('aria-selected')==='true');
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const n=btns[(i+(e.key==='ArrowRight'?1:btns.length-1))%btns.length];n.focus();show(n.dataset.t,true)}});
  // links inside the reading tab that point at other tabs
  document.querySelectorAll('a[data-tab]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.tab,true);const to=a.dataset.to&&document.getElementById(a.dataset.to);(to||bar).scrollIntoView({block:'start'})}));
  let start='t-read';try{const v=localStorage.getItem('mlmap-tab');if(v&&document.getElementById(v))start=v}catch(e){}
  // a link may name a tab in the URL (page/#t-kv): open it
  try{const h=decodeURIComponent(location.hash.slice(1));if(h.startsWith('t-')&&document.getElementById(h))start=h}catch(e){}
  // a link may name a place in a tab that is not open (page/#stg-tr, from the course's lesson 0): open its tab and go there
  const hop=()=>{let h='';try{h=decodeURIComponent(location.hash.slice(1))}catch(e){}const e=h&&!h.startsWith('t-')&&document.getElementById(h),t=e&&e.closest('.tab');if(!t)return '';for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;return [t.id,e]};
  const at=hop();if(at)start=at[0];
  show(start,false);if(at)setTimeout(()=>at[1].scrollIntoView({block:'start'}),60);
  addEventListener('hashchange',()=>{const a=hop();if(a&&a[1].offsetParent===null){show(a[0],false);a[1].scrollIntoView({block:'start'})}});
})();
