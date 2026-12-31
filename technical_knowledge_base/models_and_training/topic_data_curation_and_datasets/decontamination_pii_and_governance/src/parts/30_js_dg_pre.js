// ---- The old page's scripts (41_ to 48_, copied by src/lesson/make_adv.py) draw in the Advanced tab: these two hooks replace
// RD.onRender and RD.onResize for them, registered on t-adv instead of t-read ----
RD.onRenderAdv=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
RD.onResizeAdv=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};
