// The earlier version's widgets now live in the Advanced tab (t-adv) and the Real telemetry tab (t-real): draw them when their tab
// opens, redraw on resize while it is visible, and when a closed block around them is opened.
RD.seg=RD.seg||((el,f)=>el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;el.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f(b.dataset.m)}));
RD.onRenderAdv=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
RD.onResizeAdv=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};
document.addEventListener('toggle',e=>{const d=e.target;if(d&&d.closest&&d.closest('#t-adv')&&d.open)dispatchEvent(new Event('resize'))},true);
