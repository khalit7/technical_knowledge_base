// the Advanced tab's own render hooks (the shared ones belong to the Reading tab)
window.ADV={onRender:f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)},onResize:f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden)return;clearTimeout(t);t=setTimeout(f,60)})}};
