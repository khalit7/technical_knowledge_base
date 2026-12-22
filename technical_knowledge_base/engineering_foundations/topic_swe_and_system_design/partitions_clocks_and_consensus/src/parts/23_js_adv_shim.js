// The earlier version's widgets now live in the Advanced tab (t-adv): draw them when their tab
// opens, redraw on resize while it is visible, and when a closed block around them is opened.
RD.seg=RD.seg||((el,f)=>el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;el.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f(b.dataset.m)}));
RD.onRenderAdv=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
RD.onResizeAdv=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};
document.addEventListener('toggle',e=>{const d=e.target;if(d&&d.closest&&d.closest('#t-adv')&&d.open)dispatchEvent(new Event('resize'))},true);
// a link to a place inside a closed Advanced block opens the block first
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('#t-adv a[href^="#rd-"]');if(!a)return;const t=document.getElementById(a.getAttribute('href').slice(1));if(!t)return;e.preventDefault();
  for(let p=t;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;t.scrollIntoView({block:'start'})});
// the same for the Raft lab tab (t-lab)
RD.onRenderLab=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-lab']=window.TAB_RENDER['t-lab']||[]).push(f)};
RD.onResizeLab=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-lab');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};
