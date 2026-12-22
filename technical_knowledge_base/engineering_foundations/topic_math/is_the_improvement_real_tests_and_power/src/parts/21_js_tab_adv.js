// The Advanced tab's figures (kept from the page's first version) draw when that tab opens and when the window changes while it is open.
RD.onAdv=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
RD.onAdvResize=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden)return;clearTimeout(t);t=setTimeout(f,60)})};
