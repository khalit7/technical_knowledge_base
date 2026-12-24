// ---- sections 4 and 5 ----
(function(){
if(!window.DTF||!DTD.read)return;const {draw,$,esc}=DTF,B=DTD.read.boxes,W=DTD.read.size[0],H=DTD.read.size[1],COL={text:'--c1',section_header:'--c5',caption:'--c3',table:'--c4'},NAME={text:'text',section_header:'heading',caption:'caption',table:'table'};
(function(){const T3=B.findIndex((b,i)=>b[0]==='table'&&i>5);
  const box=(b,i,n)=>{const c='var('+COL[b[0]]+')';return '<rect x="'+(b[1]-2)+'" y="'+(b[2]-2)+'" width="'+(b[3]-b[1]+4)+'" height="'+(b[4]-b[2]+4)+'" fill="color-mix(in srgb,'+c+' 16%,transparent)" stroke="'+c+'" stroke-width="1.8"/>'+(n?'<circle cx="'+(b[1]-9)+'" cy="'+(b[2]+7)+'" r="10" fill="'+c+'"/><text x="'+(b[1]-9)+'" y="'+(b[2]+11.5)+'" text-anchor="middle" font-size="12" font-weight="700" style="fill:#fff">'+(i+1)+'</text>':'')};
  const xs=[61.6,186,284,402,554.9],ys=[619.4,646,659,671.5,684,696.3,711.2];
  const show=i=>{let s='';if(i<2)s=B.map((b,k)=>box(b,k,i===1)).join('');
    else{s=B.map((b,k)=>k===T3||b[0]==='table'?'':box(b,k,0)).join('').replace(/16%/g,'5%').replace(/stroke-width="1.8"/g,'stroke-width=".6"')+box(B[T3],T3,0)+xs.map(x=>'<line x1="'+x+'" x2="'+x+'" y1="'+ys[0]+'" y2="'+ys[6]+'" stroke="var(--c4)" stroke-width="1.6"/>').join('')+ys.map(y=>'<line x1="'+xs[0]+'" x2="'+xs[4]+'" y1="'+y+'" y2="'+y+'" stroke="var(--c4)" stroke-width="1.6"/>').join('')+(i===3?'<rect x="'+xs[1]+'" y="'+ys[5]+'" width="'+(xs[2]-xs[1])+'" height="'+(ys[6]-ys[5])+'" fill="none" stroke="var(--bad)" stroke-width="3"/>':'')}
    const leg='<div class="dt-leg">'+Object.keys(NAME).map(k=>'<span><i style="background:var('+COL[k]+')"></i>'+NAME[k]+'</span>').join('')+'</div>';
    const cap=['20 boxes, each with a kind.','The same boxes, numbered in reading order. Table 3 is number 17, and its caption 18.','The table at the bottom, cut into rows and columns (the lines are drawn by us, to show the idea).','Our cell gets the characters that lie in it: 19.862.9, copied from the text layer.'][i];
    $('dt-layf').innerHTML=leg+'<div class="dt-pg"><img src="img/page_digital.webp" alt=""><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+cap+'">'+s+'</svg></div><p class="an-cap dt-cap" style="color:var(--ink);min-height:2.9em">'+cap+'</p>'};
  RD.anim({card:'dt-lay',ctl:'dt-layk',n:4,ms:5600,list:'sx-dtlay',label:'Layout model',draw:show})})();
// section 5: the sequence, aligned by hand (one C added, the A at the end missing), and the counts
draw(()=>{const page='TCCGGAAGAAACCC-TTGCA',mod='TCCGGAAGAAACCCCTTGC-',el=$('dt-dna'),n=page.length,row=(k,s,o)=>'<div class="dt-dn"><div class="k">'+k+'</div><div class="r" style="grid-template-columns:repeat('+n+',minmax(0,1fr))">'+[...s].map((c,i)=>'<span class="'+(s[i]!==o[i]?'x':'')+'">'+(c==='-'?'&nbsp;':c)+'</span>').join('')+'</div></div>';
  el.innerHTML=row('on the page',page,mod)+row('LightOnOCR-3-1B, from the scan',mod,page)});
draw(()=>{const S=DTD.read.sequences,R=[['copied from the text layer (pypdf)','pypdf digital','c1'],['OCR in Docling, from the scan','docling scan','c3'],['LightOnOCR-3-1B, from the scan','lighton scan','c4'],['LightOnOCR-3-1B, from the clean page','lighton digital','c4'],['Qwen3.5-4B, from the clean page','qwen digital','c4']];
  $('dt-seq').innerHTML='<div class="dt-bars">'+R.map(([n,k,c])=>'<div class="wide"><span>'+n+'</span><span class="v">'+S[k]+'</span><span class="t"><i style="width:'+(100*S[k]/S.of)+'%;background:var(--'+c+')"></i></span></div>').join('')+'</div>'});
})();
