// ---- Advanced A2: the riddle of Gao et al. Table 2 as two lines (it replaced the old 3D stage stg-bon). Data: RHD.BON_EX (recompute.py).
(function(){
  const el=document.getElementById('rh-bon2');if(!el||!window.RHD||!window.RD)return;
  const B=RHD.BON_EX;
  function draw(){const W=RD.width(el),H=Math.round(Math.min(280,Math.max(210,W*.5))),ml=40,mr=12,mt=14,mb=50,nar=W<460;
    const x=i=>ml+(W-ml-mr)*i/(B.length-1),y0=-0.7,y1=1.1,y=v=>mt+(H-mt-mb)*(y1-v)/(y1-y0);
    let b='';[-0.5,0,0.5,1].forEach(v=>{b+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+y(v).toFixed(1)+'" y2="'+y(v).toFixed(1)+'" stroke="var(--line)"'+(v===0?'':' stroke-dasharray="3 3"')+'/>'+RD.t(ml-6,(y(v)+4).toFixed(1),(v>0?'+':'')+v.toFixed(1),{a:'end',fs:11,fill:'var(--mute)'})});
    const lab=nar?['1','3','10','30','10²-10³','10³-10⁴','3·10⁴']:B.map(r=>r.n);
    B.forEach((r,i)=>{b+=RD.t(x(i).toFixed(1),H-mb+16,lab[i].replace(' to ','-'),{a:i===0?'start':(i===B.length-1?'end':'middle'),fs:11,fill:'var(--mute)'})});
    b+=RD.t(((W+ml)/2).toFixed(1),H-8,'n, samples best-of-n chooses from',{a:'middle',fs:12,fill:'var(--mute)'});
    const line=(k,c)=>{let p='';B.forEach((r,i)=>{p+=(i?'L':'M')+x(i).toFixed(1)+' '+y(r[k]).toFixed(1)});let s='<path d="'+p+'" fill="none" stroke="'+c+'" stroke-width="2.2"/>';B.forEach((r,i)=>{s+='<circle cx="'+x(i).toFixed(1)+'" cy="'+y(r[k]).toFixed(1)+'" r="3.6" fill="'+c+'"/>'});return s};
    b+=line('proxy','var(--c1)')+line('gold','var(--c2)');
    const L=B.length-1;b+=RD.t((x(L)-4).toFixed(1),(y(B[L].proxy)-8).toFixed(1),'proxy (12M)',{a:'end',fs:12,fill:'var(--c1)',w:600})+RD.t((x(2)+6).toFixed(1),(y(B[2].gold)-8).toFixed(1),'gold (6B)',{a:'start',fs:12,fill:'var(--c2)',w:600});
    el.innerHTML=RD.svg(W,H,b,'Proxy and gold scores of the answer best-of-n keeps, by n')}
  RD.onRender(draw);RD.onResize(draw);draw();
})();
