// ---- Advanced: I-JEPA's masks on the same photograph as the lesson's section 7 (23_js_mask.js) ----
(function(){
  const card=document.getElementById('ij-card');if(!card||!window.CSD)return;
  const M=CSD.mae,IJ=CSD.ij,$=id=>document.getElementById(id),G=14;
  function grid(){let h='';for(let k=1;k<G;k++){const p=(k*100/G).toFixed(3);h+='<line x1="'+p+'%" x2="'+p+'%" y1="0" y2="100%" stroke="#fff" stroke-opacity=".55" stroke-width="0.6"/><line y1="'+p+'%" y2="'+p+'%" x1="0" x2="100%" stroke="#fff" stroke-opacity=".55" stroke-width="0.6"/>'}return h}
  const cell=(i,fill,op,stroke)=>{const r=Math.floor(i/G),c=i%G,s=100/G;return '<rect x="'+(c*s).toFixed(3)+'%" y="'+(r*s).toFixed(3)+'%" width="'+s.toFixed(3)+'%" height="'+s.toFixed(3)+'%" fill="'+fill+'" fill-opacity="'+op+'"'+(stroke?' stroke="'+stroke+'" stroke-width="1.6"':'')+'/>'};
  const TC=['#e8915c','#5fae7b','#b48ce0','#d9bb5f'];
  function vecGlyph(i,col){const r=Math.floor(i/G),c=i%G,s=100/G;let h='';for(let q=0;q<4;q++){const hh=(0.25+0.6*((i*7+q*13)%10)/10)*s;h+='<rect x="'+(c*s+s*(0.12+q*0.2)).toFixed(3)+'%" y="'+(r*s+s-hh-s*0.08).toFixed(3)+'%" width="'+(s*0.14).toFixed(3)+'%" height="'+hh.toFixed(3)+'%" fill="'+col+'"/>'}return h}
  function view(i){
    let ov='';
      const inT=new Set(IJ.targets.flat()),ctx=new Set(IJ.context);
      if(i>=2&&i<=3)for(let k=0;k<G*G;k++)if(!ctx.has(k))ov+=cell(k,'#808080',0.92);
      if(i>=1&&i<=2)IJ.targets.forEach((t,q)=>t.forEach(k=>{ov+=cell(k,TC[q],0.35)}));
      if(i===4)for(let k=0;k<G*G;k++)if(!inT.has(k))ov+=cell(k,'#808080',0.55);
      if(i===4||i===5)IJ.targets.forEach((t,q)=>t.forEach(k=>{ov+=cell(k,TC[q],i===5?0.9:0.3);if(i===5)ov+=vecGlyph(k,'#fff')}));
    $('ij-img').innerHTML='<img src="'+M.original+'" alt="The photograph, a cat, 224 by 224 pixels" style="display:block;width:100%;height:auto"><svg viewBox="0 0 100 100" preserveAspectRatio="none" style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true">'+ov+'</svg><svg style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true">'+grid()+'</svg>';
  }
  function draw(i){view(i);
    const tg=new Set(IJ.targets.flat()).size;$('ij-cnt').innerHTML=RD.stat('tokens into the context encoder',i>=2?IJ.context.length+' of 196':'196','context block minus targets')+RD.stat('target',i>=4?tg+' vectors':'not yet','target-encoder outputs, not pixels')+RD.stat('loss',i>=5?'L2 between vectors':'not yet','in representation space');}
  RD.anim({card:'ij-card',ctl:'ij-ctl',n:6,draw,ms:4200,label:'I-JEPA step',list:'sx-mk-ij'});
})();
