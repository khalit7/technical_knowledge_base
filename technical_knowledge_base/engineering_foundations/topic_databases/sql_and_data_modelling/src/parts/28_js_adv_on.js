// The figures below, up to 63_js_adv_off.js, belong to the Advanced tab (kept from the page's first version): what they register for "the tab opens" and
// "the window changes" is moved from the Reading tab to the Advanced one.
(function(){const T=window.TAB_RENDER=window.TAB_RENDER||{};T['t-read']=T['t-read']||[];window.SQADV={n:T['t-read'].length,resize:RD.onResize};
  RD.onResize=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden)return;clearTimeout(t);t=setTimeout(f,60)})}})();
