// ---- Lesson, section 7: hide and predict on one real photograph (MAE). The I-JEPA half of the older figure is 25_js_ijepa.js, on the Advanced tab ----
(function(){
  const card=document.getElementById('mk-card');if(!card||!window.CSD)return;
  const M=CSD.mae,IJ=CSD.ij,$=id=>document.getElementById(id),G=14;
  const st={r:'0.75'};
  function grid(){let h='';for(let k=1;k<G;k++){const p=(k*100/G).toFixed(3);h+='<line x1="'+p+'%" x2="'+p+'%" y1="0" y2="100%" stroke="#fff" stroke-opacity=".55" stroke-width="0.6"/><line y1="'+p+'%" y2="'+p+'%" x1="0" x2="100%" stroke="#fff" stroke-opacity=".55" stroke-width="0.6"/>'}return h}
  const cell=(i,fill,op,stroke)=>{const r=Math.floor(i/G),c=i%G,s=100/G;return '<rect x="'+(c*s).toFixed(3)+'%" y="'+(r*s).toFixed(3)+'%" width="'+s.toFixed(3)+'%" height="'+s.toFixed(3)+'%" fill="'+fill+'" fill-opacity="'+op+'"'+(stroke?' stroke="'+stroke+'" stroke-width="1.6"':'')+'/>'};
  // the five steps: the photograph cut up, three quarters hidden, only the rest goes in, the network's guesses, the squares that are scored
  function view(i){
    const R=M.ratios[st.r],mask=R.mask,img=i===0?M.original:i<3?R.visible:R.recon;let ov='';
    if(i===1)mask.forEach((m,k)=>{if(m)ov+=cell(k,'#000',0.08)});
    if(i===4)mask.forEach((m,k)=>{if(m)ov+=cell(k,'#e8915c',0.22)});
    $('mk-img').innerHTML='<img src="'+img+'" alt="A photograph of a cat, '+['cut into 196 squares','with '+Math.round(100*st.r)+'% of the squares hidden','only the visible squares','with the hidden squares filled in by the network, a little blurred','with the filled-in squares marked'][i]+'" style="display:block;width:100%;height:auto"><svg viewBox="0 0 100 100" preserveAspectRatio="none" style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true">'+ov+'</svg><svg style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true">'+grid()+'</svg>';
  }
  // the step lists' numbers: static spans (75% by default) refreshed for the chosen ratio
  function spans(){const R=M.ratios[st.r],nv=R.nvis,F={pct:String(Math.round(100*(+st.r))),nh:String(196-nv),nv:String(nv),tok:(100*nv/196).toFixed(0),att:(100*nv*nv/196/196).toFixed(0),
      loss:R.loss.toFixed(4),tg:String(new Set(IJ.targets.flat()).size),ctx:String(IJ.context.length)};
    document.querySelectorAll('[data-mk]').forEach(e=>{if(F[e.dataset.mk]!=null)e.textContent=F[e.dataset.mk]})}
  window.CS_MK=spans;
  function draw(i){view(i);const R=M.ratios[st.r],nv=R.nvis;
    $('mk-cnt').innerHTML=RD.stat('squares the network sees',i>=1?nv+' of 196':'196')+RD.stat('squares it must fill in',i>=1?String(196-nv):'none yet')+RD.stat('loss, on those only',i>=4?R.loss.toFixed(3):'not yet')}
  spans();
  const A=RD.anim({card:'mk-card',ctl:'mk-ctl',n:5,draw,ms:4200,label:'Hide and predict, step',list:'sx-mk'});
  $('mk-r').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;st.r=b.dataset.v;[...$('mk-r').querySelectorAll('button')].forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});spans();A.redraw()});
})();
