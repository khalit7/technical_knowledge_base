// ---- The Advanced tab's figures (moved from the old Reading tab) register with RD.onRender and RD.onResize, which the
// template ties to the Reading tab. From here on (this part loads after the Reading tab's own scripts), both are tied to
// the Advanced tab instead, so those figures draw at the right width when it opens.
(function(){
  if(!window.RD)return;
  RD.onRender=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
  RD.onResize=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};
})();
