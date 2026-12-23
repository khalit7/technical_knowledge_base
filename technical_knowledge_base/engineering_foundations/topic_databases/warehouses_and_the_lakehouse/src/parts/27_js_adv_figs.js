// Advanced: storage apart from compute (A1), ETL against ELT (A6)
(function(){
  const $=id=>document.getElementById(id);
  const tw=(s,fs)=>String(s).length*(fs||11)*0.6+12; // text box width estimate
  // a box with one or more lines of text
  function box(x,y,w,h,lines,o){o=o||{};let s='<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h+'" rx="4" fill="'+(o.fill||'var(--bg)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>';
    const L=[].concat(lines),lh=14,y0=y+h/2-(L.length-1)*lh/2+4;
    L.forEach((t,i)=>{s+=RD.t(x+(o.left?6:w/2),y0+i*lh,t,{a:o.left?null:'middle',fs:o.fs||11,w:i===0&&o.bold?600:null,fill:o.ink})});return s}
  const arrow=(x1,y1,x2,y2,c)=>{const a=Math.atan2(y2-y1,x2-x1),h=6;return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(c||'var(--mute)')+'" stroke-width="1.4"/><path d="M'+x2+' '+y2+' L'+(x2-h*Math.cos(a-0.45)).toFixed(1)+' '+(y2-h*Math.sin(a-0.45)).toFixed(1)+' L'+(x2-h*Math.cos(a+0.45)).toFixed(1)+' '+(y2-h*Math.sin(a+0.45)).toFixed(1)+'Z" fill="'+(c||'var(--mute)')+'"/>'};
  // 5. storage apart from compute (section 8)
  function whd(){const el=$('whdSvg');if(!el)return;const W=RD.width(el),narrow=W<560;let s='';
    const names=narrow?[['ETL'],['BI'],['ML team']]:[['ETL warehouse','size M, nightly'],['BI warehouse','size S, all day'],['ML team','suspended: costs nothing']];
    const n=3,g=10,bw=(W-(n-1)*g)/n,by=8,bh=narrow?40:46;
    names.forEach((t,i)=>{const x=i*(bw+g),off=i===2;s+=box(x,by,bw,bh,t,{bold:1,op:off?0.5:1,dash:off});
      s+=box(x+bw*0.15,by+bh+8,bw*0.7,20,'local cache',{fill:'var(--soft)',fs:11,op:off?0.5:1});
      s+=arrow(x+bw/2,by+bh+28,x+bw/2,by+bh+58,off?'var(--dim)':'var(--acc)')});
    const sy=by+bh+62,sh=46;s+=box(0,sy,W,sh,narrow?['object storage: one copy','columnar files']:['object storage: one copy of every table','compressed columnar files, cheap and durable'],{fill:'var(--acc2)',bold:1});
    for(let i=0;i<(narrow?8:16);i++){const x=10+i*((W-20)/(narrow?8:16));s+='<rect x="'+x.toFixed(1)+'" y="'+(sy+sh-9)+'" width="'+((W-20)/(narrow?8:16)-4).toFixed(1)+'" height="5" fill="var(--acc)" opacity="0.5"/>'}
    s+=RD.t(W-4,sy-8,'network hop',{a:'end',fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,sy+sh+4,s,'Several compute clusters reading one copy of the data in object storage')}
  whd();RD.onRender(whd);RD.onResize(whd);

  // 7. ETL against ELT (section 10)
  function elt(){const el=$('eltSvg');if(!el)return;const W=RD.width(el),narrow=W<560;let s='';
    const rows=[{t:'ETL',b:[['Postgres','(app)'],['transform job','(Python, Spark)'],['warehouse:',narrow?'final tables':'finished tables only']],hl:-1},
      {t:'ELT',b:[['Postgres','(app)'],['warehouse:',narrow?'raw copy':'raw copy kept'],['SQL models',narrow?'(dbt)':'(dbt), inside'],['finished','tables']],hl:1}];
    let y=4;rows.forEach(r=>{s+=RD.t(0,y+12,r.t,{fs:12,w:600});y+=18;const n=r.b.length,g=narrow?14:22,bw=(W-(n-1)*g)/n,bh=40;
      r.b.forEach((t,i)=>{const x=i*(bw+g);s+=box(x,y,bw,bh,t,{fill:i===r.hl?'var(--c2)':i===0?'var(--soft)':'var(--bg)',ink:i===r.hl?'var(--bg)':null,fs:11});if(i<n-1)s+=arrow(x+bw+1,y+bh/2,x+bw+g-1,y+bh/2)});y+=bh+14});
    el.innerHTML=RD.svg(W,y,s,'ETL transforms before loading; ELT loads raw rows and transforms inside the warehouse')}
  elt();RD.onRender(elt);RD.onResize(elt);

})();
