// ---- Advanced, A2: pagination by depth, from QPD (measured) ----
(function(){
const Q=window.QPD,G=window.QPG,$=id=>document.getElementById(id),F=window.QPF,f=F.f;
// pagination: offset against keyset by depth
function page(){const el=$('rd-page');if(!el)return;const r=Q.pagination.rows_by_depth,W=RD.width(el),H=230,L=50,R=narrowR(W),T0=14,B=34;
  function narrowR(w){return w<520?64:118}
  const xs=i=>L+(W-L-R)*i/(r.length-1),lo=-2,hi=3,y=v=>T0+(H-T0-B)*(1-(Math.log10(v)-lo)/(hi-lo));let b='';
  [0.01,0.1,1,10,100,1000].forEach(v=>{b+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+G.T(L-5,y(v)+4,v>=1?f(v):String(v),{a:'end',fs:10.5,fill:'var(--mute)'})});
  const lab=d=>d===0?'first':d>=999000?'1M':d>=1e6?f(d/1e6)+'M':d>=1000?f(d/1000)+'k':f(d);
  r.forEach((p,i)=>b+=G.T(xs(i),H-B+15,lab(p.depth),{a:'middle',fs:10.5,fill:'var(--mute)'}));
  b+=G.T((L+W-R)/2,H-4,'rows skipped before the page (depth)',{a:'middle',fs:11,fill:'var(--mute)'})+G.T(4,10,'ms per page (log scale)',{fs:10.5,fill:'var(--mute)'});
  const line=(k,col)=>'<polyline points="'+r.map((p,i)=>xs(i).toFixed(1)+','+y(p[k]).toFixed(1)).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="2.4"/>'+r.map((p,i)=>'<circle cx="'+xs(i).toFixed(1)+'" cy="'+y(p[k]).toFixed(1)+'" r="3.2" fill="'+col+'"><title>depth '+f(p.depth)+': '+p[k]+' ms</title></circle>').join('');
  b+=line('offset_ms','var(--bad)')+line('keyset_ms','var(--good)');
  const last=r[r.length-1];b+=G.T(xs(r.length-1)+6,y(last.offset_ms)+4,'OFFSET '+F.ms(last.offset_ms)+' ms',{fs:11,fill:'var(--bad)',w:600})+G.T(xs(r.length-1)+6,y(last.keyset_ms)+4,'keyset '+F.ms(last.keyset_ms),{fs:11,fill:'var(--good)',w:600});
  if(W<520){b=b.replace('OFFSET '+F.ms(last.offset_ms)+' ms','OFFSET').replace('keyset '+F.ms(last.keyset_ms),'keyset')}
  el.innerHTML=G.svg(W,H,b,'time per page by depth, offset against keyset')}
RD.onRender(page);RD.onResize(page);page();
})();
