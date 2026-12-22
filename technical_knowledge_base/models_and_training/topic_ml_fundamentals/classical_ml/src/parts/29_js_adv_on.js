// From here to 69_js_adv_off.js the scripts are the older page's. They were written for the Reading tab; their drawings now live in the Advanced tab.
// They register with RD.onRender and RD.onResize as before; 69 moves what they registered to the Advanced tab.
(function(){const R=window.TAB_RENDER=window.TAB_RENDER||{};R['t-read']=R['t-read']||[];window.TB_MARK=R['t-read'].length;window.TB_RESIZE=RD.onResize;
RD.onResize=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden)return;clearTimeout(t);t=setTimeout(f,60)})}})();
