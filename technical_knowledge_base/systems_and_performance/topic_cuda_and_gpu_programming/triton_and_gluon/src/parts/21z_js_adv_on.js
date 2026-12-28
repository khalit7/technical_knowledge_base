// What the scripts of the old page (22 to 42, except the tabs 31 and 32) register for the Reading tab belongs to the Advanced tab now: 49_js_adv_off.js moves it.
(function(){const T=window.TAB_RENDER=window.TAB_RENDER||{};T['t-read']=T['t-read']||[];window.TGW={n:T['t-read'].length,resize:RD.onResize};
  RD.onResize=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden)return;clearTimeout(t);t=setTimeout(f,60)})}})();
