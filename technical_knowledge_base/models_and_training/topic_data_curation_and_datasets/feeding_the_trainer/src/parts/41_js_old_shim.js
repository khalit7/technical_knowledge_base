// lesson 19: the older page's scripts (42_ to 48_) register their redraws on the Advanced tab, where their units now sit;
// 49_js_old_unshim.js puts RD back. The scripts themselves are unchanged (src/old/port_old.py).
(function(){
  window.__ftRD={onRender:RD.onRender,onResize:RD.onResize};
  RD.onRender=f=>{(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(f)};
  RD.onResize=f=>{let t=0;addEventListener('resize',()=>{const r=document.getElementById('t-adv');if(!r||r.hidden||r.offsetParent===null)return;clearTimeout(t);t=setTimeout(f,60)})};
})();
