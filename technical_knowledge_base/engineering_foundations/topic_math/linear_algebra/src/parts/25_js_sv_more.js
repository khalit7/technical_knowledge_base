// ---- The two crossing lines (Reading, section 7) and Newton-Schulz (Advanced) ----
(function(){
  const $=id=>document.getElementById(id);
  const arrow=RDF.arrow,T=RD.t,F=(v,d)=>(Math.abs(v)<5e-13?0:v).toFixed(d);
  const ln=(x1,y1,x2,y2,col,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(o.w||1)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op?' stroke-opacity="'+o.op+'"':'')+'/>'};
  const dot=(x,y,col,r)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+(r||4)+'" fill="'+col+'"/>';
  // ---------- conditioning: nearly parallel lines ----------
  function cond(){const el=$('sv-cof'),W=Math.min(RD.width(el),660),two=W>=520,pw=two?W/2:W,ph=Math.round(Math.min(pw*0.8,250)),H=two?ph:2*ph+8;let b='';
    const L=[{a:1,b:1,c:2,col:'var(--ink)',n:'a + b = 2'},{a:1,b:1.001,c:2.001,col:'var(--c1)',n:'with 2.001'},{a:1,b:1.001,c:2.002,col:'var(--c2)',n:'with 2.002'}];
    {const l=36,r=pw-12,t=30,bt=ph-30,X=v=>l+(v+0.4)/2.8*(r-l),Y=v=>bt-(v+0.3)/2.8*(bt-t);
      b+=T(6,16,'True scale: the lines overlap',{fs:12,w:600});
      [0,1,2].forEach(v=>{b+=ln(X(v),t,X(v),bt,'var(--line)')+ln(l,Y(v),r,Y(v),'var(--line)')+T(X(v),bt+14,String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})+T(l-5,Y(v)+4,String(v),{fs:10.5,a:'end',fill:'var(--mute)'})});
      L.forEach((q,i)=>{const y=x=>(q.c-q.a*x)/q.b;b+=ln(X(-0.3),Y(y(-0.3)),X(2.3),Y(y(2.3)),q.col,{w:i?1.6:3,op:i?1:.35})});
      b+=dot(X(1),Y(1),'var(--c1)',5)+T(X(1)+8,Y(1)-6,'(1, 1)',{fs:11,fill:'var(--c1)'});
      b+=dot(X(0),Y(2),'var(--c2)',5)+T(X(0)+8,Y(2)-6,'(0, 2)',{fs:11,fill:'var(--c2)'})}
    {const ox=two?pw:0,oy=two?0:ph+8,l=ox+44,r=ox+pw-12,t=oy+30,bt=oy+ph-30,X=v=>l+(v+0.4)/2.8*(r-l),Y=v=>bt-(v+1.3)/3.6*(bt-t);
      b+=T(ox+6,oy+16,'Magnified 1,000 times',{fs:12,w:600});
      [-1,0,1,2].forEach(v=>{b+=ln(l,Y(v),r,Y(v),'var(--line)')+T(l-5,Y(v)+4,(v/1000).toString().replace('-','−'),{fs:10.5,a:'end',fill:'var(--mute)'})});
      [0,1,2].forEach(v=>{b+=T(X(v),bt+14,'a = '+v,{fs:10.5,a:'middle',fill:'var(--mute)'})});
      L.forEach((q,i)=>{const g=x=>1000*((q.c-q.a*x)/q.b-(2-x));b+=ln(X(-0.3),Y(g(-0.3)),X(2.3),Y(g(2.3)),q.col,{w:i?2:2.4,op:i?1:.5})});
      b+=dot(X(1),Y(0),'var(--c1)',5)+T(X(1)+8,Y(0)+17,'crossing at a = 1',{fs:11.5,fill:'var(--c1)'});
      b+=dot(X(0),Y(0),'var(--c2)',5)+T(X(0)+8,Y(0)+17,'at a = 0',{fs:11.5,fill:'var(--c2)'});
      b+=T(X(1.35),Y(1.45),'with 2.002',{fs:11.5,fill:'var(--c2)',a:'end'});
      b+=T(X(1.95),Y(.55),'with 2.001',{fs:11.5,fill:'var(--c1)'})}
    el.innerHTML=RD.svg(W,H,b,'An ill-conditioned 2 by 2 system')}
  // ---------- Newton-Schulz on A / ||A||_F ----------
  function ns(){const el=$('rd-ns-svg'),W=Math.min(RD.width(el),560),H=220,l=40,r=W-14,t=30,bt=H-30;let s=[3/Math.sqrt(10),1/Math.sqrt(10)];const hist=[s.slice()];
    for(let k=0;k<6;k++){s=s.map(v=>1.5*v-0.5*v*v*v);hist.push(s.slice())}
    const X=k=>l+k/6*(r-l),Y=v=>bt-v/1.05*(bt-t);let b='';
    [0,0.25,0.5,0.75,1].forEach(v=>{b+=ln(l,Y(v),r,Y(v),'var(--line)')+T(l-5,Y(v)+4,v.toFixed(2),{fs:10.5,a:'end',fill:'var(--mute)'})});
    hist.forEach((h,k)=>{b+=T(X(k),bt+15,k?'step '+k:'start',{fs:10.5,a:'middle',fill:'var(--mute)'})});
    [0,1].forEach(j=>{b+='<polyline points="'+hist.map((h,k)=>X(k).toFixed(1)+','+Y(h[j]).toFixed(1)).join(' ')+'" fill="none" stroke="var(--c'+(j?2:1)+')" stroke-width="2.2"/>';
      hist.forEach((h,k)=>{b+=dot(X(k),Y(h[j]),'var(--c'+(j?2:1)+')',3.5)})});
    hist.forEach((h,k)=>{if(k<6||W>420)b+=T(X(k)+(k===0?4:0),Y(h[1])+16,h[1].toFixed(3),{fs:10.5,a:k===0?'start':'middle',fill:'var(--c2)'})});
    b+=T(X(0),14,'s₁: 0.949, then 1.000 from step 2',{fs:11,fill:'var(--c1)'})+T(X(6),bt-8,'s₂ (orange)',{fs:11,fill:'var(--c2)',a:'end'});
    el.innerHTML=RD.svg(W,H,b,'Singular values under Newton-Schulz');el.dataset.sv=hist.map(h=>h.map(v=>v.toFixed(4)).join('/')).join(',')}
  const all=()=>{cond();ns()};RD.onRender(all);RD.onResize(all);all();
})();
