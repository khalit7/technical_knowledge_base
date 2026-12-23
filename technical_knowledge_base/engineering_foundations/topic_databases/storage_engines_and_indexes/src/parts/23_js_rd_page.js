// ---- BARS and FMT: shared drawing helpers of the Advanced tab ----
window.BARS=function(el,rows,o){o=o||{};const mx=o.max||Math.max(...rows.map(r=>r.v));
  el.innerHTML=(o.title?'<div class="small" style="font-weight:600;margin:4px 0">'+o.title+'</div>':'')+rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><span class="nm" title="'+RD.esc(r.n)+'">'+r.n+'</span><span class="track"><span class="fill" style="width:'+Math.max(0.6,100*r.v/mx).toFixed(2)+'%;background:'+(r.c||'var(--acc)')+'"></span></span><span class="val">'+r.l+'</span></div>').join('')};
window.FMT={
  b:v=>v>=1e9?(v/1e9).toFixed(2)+' GB':v>=1e6?(v/1e6).toFixed(v>=1e8?0:1)+' MB':v>=1e3?(v/1e3).toFixed(v>=1e5?0:1)+' kB':v+' B',
  n:v=>Math.round(v).toLocaleString('en-US')};
