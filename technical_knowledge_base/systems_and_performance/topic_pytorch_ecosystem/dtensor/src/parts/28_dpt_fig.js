// A5: one weight cut twice, to scale. From lesson 18's 28_dpt_fig.js; numbers from window.DPT.
(function(){
  const D=window.DPT,U=window.DU,$=U.$,T=RD.t,comma=U.comma;
  const rect=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+Math.max(0,h)+'" rx="'+(o.rx==null?3:o.rx)+'"'+
    (o.cls?' class="'+o.cls+'"':'')+(o.fill?' fill="'+o.fill+'"':'')+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.sw?' stroke-width="'+o.sw+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.w||1)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.arrow?' marker-end="url(#dpt-ar)"':'')+'/>'};
  const defs='<defs><marker id="dpt-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--mute)"/></marker></defs>';
  const MB=b=>(b/1e6).toFixed(2)+' MB';

  // ---- composed shards of one weight, to scale ----
  function c3s(){
    const el=$('dpt-c3s');if(!el)return;const w=U.W(el);const pq=D.c3[0].params.find(p=>p[0]==='blocks.0.mlp.fc.weight');
    const full=pq[1],loc=pq[2],tp=[full[0]/2,full[1]];const H=Math.min(170,w*0.4),k=H/full[0];
    const shapes=[[full,'model','var(--c1)'],[tp,'after ColwiseParallel (tp)','var(--c4)'],[loc,'after fully_shard (dp)','var(--c3)']];
    const col=w/3;let s=defs;
    shapes.forEach(([sh,lab,c],i)=>{const ww=sh[1]*k,hh=sh[0]*k,cx=col*i+col/2,x=cx-ww/2;s+=rect(x,6,ww,hh,{fill:c,stroke:'var(--line)',op:0.55,rx:2})+T(cx,H+24,'['+sh.join(', ')+']',{a:'middle',w:600});
      const lb=lab.split(' (');s+=T(cx,H+38,lb[0],{a:'middle',fs:11,fill:'var(--mute)'})+(lb[1]?T(cx,H+51,'('+lb[1],{a:'middle',fs:11,fill:'var(--mute)'}):'');
      if(i<2)s+=line(cx+ww/2+6,6+H/4,col*(i+1)+col/2-(shapes[i+1][0][1]*k)/2-6,6+H/4,{arrow:1})});
    el.innerHTML=RD.svg(w,H+58,s,'One weight cut by tensor parallel, then by FSDP, to scale');
  }

  RD.onRender(c3s);RD.onResize(c3s);c3s();
})();
