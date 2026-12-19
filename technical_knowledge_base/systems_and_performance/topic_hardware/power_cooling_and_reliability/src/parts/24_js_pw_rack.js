// ---- Reading section 1: rack power density, one bar per system (window.PW.l12.racks, written by src/recompute.py); and the zoom ladder in the opening ----
(function(){
  const P=window.PW,$=id=>document.getElementById(id);
  if(!P||!P.l12)return;
  function rack(){const el=$('pw-rack');if(!el)return;const R=P.l12.racks,mx=180;
    const col={bench:'var(--good)',vendor:'var(--c1)',derived:'var(--c5)',over:'var(--c4)'};
    el.innerHTML=R.map(r=>{const kw=r[1],per=kw/r[2];const v=(r[3]==='over'?'over ':'')+(kw<10?kw.toFixed(3).replace(/0+$/,''):kw<100?kw.toFixed(1):kw.toFixed(0))+' kW';
      return '<div class="row'+(r[0].indexOf('GB200')===0?' hl':'')+'"><div class="nm">'+r[0]+'<span class="ml" style="display:block;font-size:11.5px;color:var(--mute)">'+r[2]+' GPUs, '+(r[3]==='over'?'over ':'')+per.toFixed(per<1?3:2)+' kW per GPU</span></div><div class="track"><div class="fill" style="width:'+Math.max(0.8,100*kw/mx).toFixed(1)+'%;background:'+col[r[3]]+'"></div></div><div class="val">'+v+'</div></div>'}).join('')}
  function zoom(){const el=$('pw-zoom');if(!el||!window.HWWD)return;HWWD.draw(el,'zoomLadder',{hl:'building',width:RD.width(el)})}
  function zoom2(){const el=$('pw-zoom2');if(!el||!window.HWWD)return;HWWD.draw(el,'zoomLadder',{hl:'building',width:RD.width(el)})}
  function all(){rack();zoom();zoom2()}
  RD.onRender(all);RD.onResize(all);all();
})();
