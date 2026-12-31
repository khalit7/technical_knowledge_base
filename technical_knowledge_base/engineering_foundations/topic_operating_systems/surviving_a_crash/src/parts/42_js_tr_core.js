// ---- The traced checkpoint: helpers (from the root page's call tracer) ----
window.TR=(function(){
  const D=window.TRDATA, TAB='t-adv';
  const RM=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const $=id=>document.getElementById(id);
  const onRender=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER[TAB]=window.TAB_RENDER[TAB]||[]).push(f)};
  const tab=()=>$(TAB);
  const visible=()=>{const t=tab();return t&&!t.hidden&&t.offsetParent!==null};
  const width=el=>{const w=el&&el.clientWidth;return w&&w>40?w:Math.max(280,Math.min(860,(document.documentElement.clientWidth||900)-40))};
  const fmt=n=>Number(n).toLocaleString('en-GB');
  const ms=s=>(s*1000).toFixed(s<0.1?1:0)+' ms';
  const sec=s=>s>=10?s.toFixed(0)+' s':s.toFixed(s<1?3:2)+' s';
  const med=a=>{const b=[...a].sort((x,y)=>x-y),n=b.length;return n%2?b[(n-1)/2]:(b[n/2-1]+b[n/2])/2};
  const KINDS=['proc','mem','file','ipc','time','other','sig'];
  const KLABEL={proc:'Processes and signals',mem:'Memory',file:'Files and I/O',ipc:'IPC and synchronisation',time:'Time and randomness',other:'Other',sig:'Signal delivered'};
  const KVAR={proc:'--c1',mem:'--c3',file:'--c2',ipc:'--c4',time:'--c5',other:'--mute',sig:'--bad'};
  function color(k){const v=getComputedStyle(tab()).getPropertyValue(KVAR[k]||'--mute').trim();return v||'#888'}
  function cssv(n){return getComputedStyle(tab()).getPropertyValue(n).trim()}
  function kindOf(name,text){
    if(name==='SIGNAL')return 'sig';if(name==='EXIT')return 'proc';if(name==='IMPORT')return 'file';
    if(/\/dev\/shm/.test(text||'')&&/^(openat|unlinkat|ftruncate|mmap|close|fstat|newfstatat|fallocate|fadvise64|linkat|write)$/.test(name))return 'ipc';
    const d=window.TRD[name];return d?d[0]:'other'}
  function chip(k){return '<span class="tr-chip" style="background:var('+KVAR[k]+')">'+esc(KLABEL[k])+'</span>'}
  function legend(el,kinds,onToggle,state){
    el.innerHTML=kinds.map(k=>onToggle?'<label><input type="checkbox" data-k="'+k+'"'+(state[k]!==false?' checked':'')+'><i style="background:var('+KVAR[k]+')"></i>'+KLABEL[k]+'</label>':'<span><i style="background:var('+KVAR[k]+')"></i>'+KLABEL[k]+'</span>').join('');
    if(onToggle)el.addEventListener('change',e=>{const c=e.target.closest('input');if(!c)return;state[c.dataset.k]=c.checked;onToggle()});
  }
  // segmented buttons
  function seg(el,f){el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;el.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f(b.dataset.m)})}
  // step animation (the template RD.anim's rules, 2026-11-06): plays by itself once at least half of its card is on screen in this tab,
  // pauses off screen and resumes on return, stops for good on any reader control or at its last step, never moves by itself under reduced motion;
  // o.list names the ol.sx step list on the left (one item per step, the current one marked, a click jumps to it); reset(n,list) after a mode switch replays.
  function anim(o){
    const card=$(o.card),ctl=$(o.ctl);
    const st={i:0,n:o.n,play:false,timer:0,vis:false,spd:1,user:false,ended:false,lis:[]};
    const p=o.ctl+'-';
    ctl.innerHTML='<button id="'+p+'b" aria-label="Previous step" title="Previous step">&#9664;&#9664;</button>'+
      '<button id="'+p+'p" class="an-play" aria-label="Play">&#9654; Play</button>'+
      '<button id="'+p+'f" aria-label="Next step" title="Next step">&#9654;&#9654;</button>'+
      '<input type="range" id="'+p+'s" min="0" max="'+(st.n-1)+'" value="0" step="1" aria-label="'+(o.label||'Step')+'">'+
      '<label class="small">Speed <select id="'+p+'v"><option value="0.5">0.5x</option><option value="1" selected>1x</option><option value="2">2x</option></select></label>';
    const g=s=>$(p+s);
    function bindList(id){const L=id&&$(id);st.lis=L?[...L.children]:[];
      st.lis.forEach((li,i)=>{li.tabIndex=0;li.setAttribute('role','button');const j=()=>{st.user=true;setPlay(false);st.i=i;show()};li.onclick=j;li.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();j()}}})}
    function show(){const sc=g('s');sc.max=st.n-1;sc.value=st.i;
      st.lis.forEach((li,i)=>{li.classList.toggle('on',i===st.i);li.classList.toggle('done',i<st.i);if(i===st.i)li.setAttribute('aria-current','step');else li.removeAttribute('aria-current')});o.draw(st.i)}
    const live=()=>st.vis&&!document.hidden&&card.offsetParent!==null;
    function tick(){st.timer=0;if(!st.play||!live())return;if(st.i>=st.n-1){st.ended=true;setPlay(false);return}
      st.i++;show();if(st.i>=st.n-1){st.ended=true;setPlay(false);return}st.timer=setTimeout(tick,(o.ms||4000)/st.spd)}
    function kick(){if(st.play&&live()&&!st.timer)st.timer=setTimeout(tick,(o.ms||4000)/st.spd);else if(!live()&&st.timer){clearTimeout(st.timer);st.timer=0}}
    function setPlay(v){st.play=v;g('p').innerHTML=v?'&#10073;&#10073; Pause':'&#9654; Play';g('p').setAttribute('aria-label',v?'Pause':'Play');
      if(v)card.dataset.playing='1';else delete card.dataset.playing;
      if(!v&&st.timer){clearTimeout(st.timer);st.timer=0}if(v&&st.i>=st.n-1){st.i=0;show()}kick()}
    function auto(){if(!RM&&!st.user&&!st.ended&&!st.play&&live())setPlay(true)}
    g('p').addEventListener('click',()=>{st.user=true;setPlay(!st.play)});
    g('f').addEventListener('click',()=>{st.user=true;setPlay(false);st.i=Math.min(st.n-1,st.i+1);show()});
    g('b').addEventListener('click',()=>{st.user=true;setPlay(false);st.i=Math.max(0,st.i-1);show()});
    g('s').addEventListener('input',e=>{st.user=true;setPlay(false);st.i=+e.target.value;show()});
    g('v').addEventListener('change',e=>{st.spd=+e.target.value});
    if('IntersectionObserver' in window){new IntersectionObserver(es=>{const e=es[es.length-1];st.vis=e.isIntersecting&&(e.intersectionRatio>=.5||e.intersectionRect.height>=innerHeight*.5);
      if(st.vis)auto();kick()},{threshold:[0,.25,.5,.75]}).observe(card)}else st.vis=true;
    bindList(o.list);
    document.addEventListener('visibilitychange',kick);
    onRender(()=>{show();kick()});
    return {reset(n,list){setPlay(false);st.n=n;st.i=0;st.ended=false;st.user=false;bindList(list||o.list);show();auto()},
      go(i){st.user=true;setPlay(false);st.i=Math.max(0,Math.min(st.n-1,i));show()},redraw(){o.draw(st.i)},get i(){return st.i}};
  }
  function onResize(f){let t=0;addEventListener('resize',()=>{if(!visible())return;clearTimeout(t);t=setTimeout(f,80)})}
  return {D,RM,esc,$,onRender,visible,width,fmt,ms,sec,med,KINDS,KLABEL,KVAR,color,cssv,kindOf,chip,legend,seg,anim,onResize};
})();
