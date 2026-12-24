// ---- the lesson's figures. Data: DTD (50_js_dt_data.js), written by src/build_lesson.py from src/runs/ ----
(function(){
const $=id=>document.getElementById(id);if(!$('dt-glyphs')||!window.DTD)return;
const esc=RD.esc,W=DTD.size[0],H=DTD.size[1],draws=[],draw=f=>draws.push(f);
// section 1: the first characters of row IV at their places; the box shows the stored character, above it the drawn one
draw(()=>{const el=$('dt-glyphs'),w=RD.width(el),R=DTD.row.slice(0,18),a=186,b=322,k=(w-58)/(b-a),X=x=>52+(x-a)*k,two=R.slice(2),y1=30,y2=84;
  let s=RD.t(0,y1+4,'drawn',{fs:12.5,fill:'var(--mute)'})+RD.t(0,y2+4,'stored',{fs:12.5,fill:'var(--mute)'});
  two.forEach(([c,x,sp],i)=>{const nx=two[i+1],bw=((nx&&nx[1]-x<8?nx[1]-x:3.5)*k)-2,cx=X(x)+bw/2;s+=RD.t(cx,y1+6,sp?'±':c,{a:'middle',fs:18,w:600,fill:sp?'var(--c4)':'var(--ink)'})+'<rect x="'+(cx-bw/2)+'" y="'+(y2-14)+'" width="'+bw+'" height="28" rx="4" fill="'+(sp?'color-mix(in srgb,var(--c4) 26%,var(--card))':'var(--soft)')+'" stroke="'+(sp?'var(--c4)':'var(--line)')+'"/>'+RD.t(cx,y2+6,c,{a:'middle',fs:16,w:600})});
  s+=RD.t((X(218)+X(289.5))/2,y2+5,'nothing stored here',{a:'middle',fs:12.5,fill:'var(--mute)'});
  [191.5,218,289.5,316].forEach(p=>{s+='<line x1="'+X(p)+'" x2="'+X(p)+'" y1="'+(y2+20)+'" y2="'+(y2+27)+'" stroke="var(--mute)"/>'+RD.t(X(p),y2+42,Math.round(p),{a:'middle',fs:12,fill:'var(--mute)'})});
  s+=RD.t(X(253),y2+62,'place, in points from the left edge',{a:'middle',fs:12,fill:'var(--mute)'});
  el.innerHTML=RD.svg(w,152,s,'The characters of 19.8 plus or minus 2.9 and 1.08 plus or minus 0.4. Drawn: the sign plus or minus. Stored: 6.')});
// section 2: the two orders as a line over the page
(function(){const L=DTD.lines,cen=i=>[(L[i][0]+Math.min(L[i][2],L[i][0]+130))/2,(L[i][1]+L[i][3])/2],own=L.map((_,i)=>i),mix=t=>'color-mix(in srgb,var(--c1) '+Math.round(100*(1-t))+'%,var(--bad))';
  function pathOf(ord,upto){let s='';const n=ord.length;for(let i=1;i<upto;i++){const a=cen(ord[i-1]),b=cen(ord[i]);s+='<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="'+mix(i/n)+'" stroke-width="2.6" stroke-linecap="round"/>'}
    const d=(i,c,t)=>{const p=cen(i);return '<circle cx="'+p[0]+'" cy="'+p[1]+'" r="12" fill="'+c+'"/><text x="'+p[0]+'" y="'+(p[1]+4)+'" text-anchor="middle" font-size="12" font-weight="700" fill="#fff" style="fill:#fff">'+t+'</text>'};
    return s+d(ord[0],'var(--c1)','1')+d(ord[upto-1],'var(--bad)',upto)}
  const tab0=62;   // the first 62 stored lines are text, then the tables, then the title line and the foot
  const show=i=>{const col='<rect x="52" y="52" width="250" height="540" fill="color-mix(in srgb,var(--c1) 12%,transparent)" stroke="var(--c1)"/><rect x="310" y="52" width="250" height="540" fill="color-mix(in srgb,var(--c3) 12%,transparent)" stroke="var(--c3)"/>';
    const o=i===0?col:i===1?pathOf(own,tab0):i===2?pathOf(own,own.length):pathOf(DTD.height,DTD.height.length);
    const cap=['Two columns. A person reads the left one, then the right one.','Order of the file, the first 62 of 119 pieces: left column, then right column.','Order of the file, all 119 pieces: then the two tables, then the title line at the top and the foot of the page.','From top to bottom: the line jumps between the columns all the way down.'][i];
    $('dt-ordf').innerHTML='<div class="dt-pg"><img src="img/page_digital.webp" alt=""><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+cap+'">'+o+'</svg></div><p class="an-cap dt-cap" style="color:var(--ink);min-height:2.9em">'+cap+'</p>'};
  RD.anim({card:'dt-ord',ctl:'dt-ordk',n:4,ms:5600,list:'sx-dtord',label:'Reading order',draw:show})})();
// section 3: one row, less and less of its table
draw(()=>{const box=(t,b,ok,n)=>'<div class="dt-gr"><div class="k">'+t+'</div><pre class="dt-code">'+b+'</pre><p class="'+(ok?'y':'n')+'">'+n+'</p></div>',m=x=>'<span class="dt-mk">'+x+'</span>';
  $('dt-grid').innerHTML=box('Row and column kept (Markdown)','| Stage | '+m('WB-SAS')+' | ABPI resting | ABPI exercise |\n|---|---|---|---|\n| '+m('IV')+' | '+m('19.8±2.9')+' | 1.08±0.4 | 0.77 (0.53–1) |',1,'Stage IV, WB-SAS: 19.8±2.9.')
   +box('The grid gone, the order kept','Stage WB-SAS ABPI resting ABPI exercise\n'+m('IV 19.8±2.9')+' 1.08±0.4 0.77 (0.53–1)',1,'Can be counted out, as long as no cell is empty.')
   +box('The header cut off','IV 19.8±2.9 1.08±0.4 0.77 (0.53–1)',0,'Three values. Which one is WB-SAS?')
   +box('The row name lost','| Stage | WB-SAS | ABPI resting | ABPI exercise |\n| | 38.3±12.7 | 0.85±0.22 | 0.26 (0.19–0.33) |\n| | 19.8±2.9 | 1.08±0.4 | 0.77 (0.53–1) |',0,'Two averages. Which one is stage IV?')});
window.DTF={draw,$,esc};
const all=()=>draws.forEach(f=>{try{f()}catch(e){console.error(e);throw e}});RD.onRender(all);RD.onResize(all);setTimeout(all,0);
})();
