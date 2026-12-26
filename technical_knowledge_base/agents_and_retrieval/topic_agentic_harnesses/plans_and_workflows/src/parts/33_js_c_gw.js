// ---- Production stack (t-ops): architecture picture, values in the prose ----
(function(){
  const D=window.OPS,U=window.OPU,esc=U.esc;if(!D||!U)return;
  const G=D.gw;
  // ---------- values used in the prose ----------
  const V=window.OPS_V=window.OPS_V||{};
  V.date="5 to 6 October 2026";V.litellm=D.litellm;V.emdash=String((D.redaction||{}).emdash_replaced||0);
  // ---------- architecture picture ----------
  function arch(){
    const el=document.getElementById('ops-arch');if(!el)return;const W=U.width(el),narrow=W<600;
    const bx=(x,y,w,h,t,s,col)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="7" fill="var(--soft)" stroke="'+(col||'var(--line)')+'" stroke-width="1.5"/>'+
      '<text x="'+(x+w/2)+'" y="'+(y+h/2-(s?3:-4))+'" text-anchor="middle" font-size="12.5" font-weight="600">'+t+'</text>'+(s?'<text x="'+(x+w/2)+'" y="'+(y+h/2+12)+'" text-anchor="middle" font-size="11" fill="var(--mute)">'+s+'</text>':'');
    const ar=(x1,y1,x2,y2,dash,col)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(col||'var(--mute)')+'" stroke-width="1.4"'+(dash?' stroke-dasharray="4 3"':'')+' marker-end="url(#ops-ah)"/>';
    let s='<defs><marker id="ops-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';
    let H;
    if(!narrow){
      const cw=(W-40)/4,bw=cw-18,h=46;H=230;
      const X=i=>10+i*(cw+6);
      s+=bx(X(0),92,bw,h,'Your agent loop','model call, tools, repeat','var(--acc)');
      s+=bx(X(1),92,bw,h,'Gateway','retries, fallback, keys','var(--c2)');
      s+=bx(X(2),60,bw,h,'Primary provider','');s+=bx(X(2),124,bw,h,'Backup model','');
      s+=bx(X(3),92,bw,h,'Trace collector','spans from every step','var(--c3)');
      s+=bx(X(3),172,bw,h,'Eval suite','checks stored runs','var(--c5)');
      s+=ar(X(0)+bw,115,X(1)-2,115);
      s+=ar(X(1)+bw,108,X(2)-2,84);s+=ar(X(1)+bw,122,X(2)-2,146,true);
      s+='<path d="M'+(X(0)+bw/2)+',138 V158 H'+(X(3)-14)+' V122" fill="none" stroke="var(--c3)" stroke-width="1.4" stroke-dasharray="4 3"/>'+ar(X(3)-14,122,X(3)-2,118,true,'var(--c3)');
      s+='<text x="'+(X(1)+8)+'" y="'+172+'" font-size="10.5" fill="var(--mute)">spans</text>';
      s+=ar(X(3)+bw/2,138,X(3)+bw/2,172-2,false,'var(--c5)');
      s+='<text x="'+(X(1)+bw+8)+'" y="'+160+'" font-size="10.5" fill="var(--mute)">fallback</text>';
    }else{
      const bw=W-24,h=40;H=8+5*(h+16);const Y=i=>8+(i-1)*(h+16);
      s+=bx(12,Y(1),bw,h,'Your agent loop','model call, tools, repeat','var(--acc)');
      s+=bx(12,Y(2),bw,h,'Gateway','retries, fallback, keys, budgets','var(--c2)');
      s+=bx(12,Y(3),bw/2-6,h,'Primary','')+bx(12+bw/2+6,Y(3),bw/2-6,h,'Backup','');
      s+=bx(12,Y(4),bw,h,'Trace collector','spans from loop and gateway','var(--c3)');
      s+=bx(12,Y(5),bw,h,'Eval suite','checks stored runs on every change','var(--c5)');
      for(let i=1;i<5;i++)s+=ar(W/2,Y(i)+h,W/2,Y(i+1)-2,i>=3);
    }
    const y0=narrow?0:48;   // the wide layout's top row held the memory store, retired 2026-10-24
    el.innerHTML='<svg viewBox="0 '+y0+' '+W+' '+(H-y0)+'" width="'+W+'" height="'+(H-y0)+'">'+s+'</svg>';
  }
  arch();U.onRender(arch);
  // the gateway replay, its findings, the keys table and the simulator stand on lesson 18 (gateways_and_routing, 33_js_c_gw.js, 33_js_d_sim.js) since 26 December 2026
  const f2=n=>n.toFixed(2);
  Object.assign(V,{'gw.hang.total':f2(G.gw_timeout.req[0].t1)+' s','gw.hang.direct':f2(G.direct_hang.req[0].t1)+' s'});
})();
