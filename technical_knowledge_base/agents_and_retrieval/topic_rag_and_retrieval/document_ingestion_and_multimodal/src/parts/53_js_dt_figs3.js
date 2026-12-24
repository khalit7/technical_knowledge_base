// ---- sections 6, 7 and 9: counts over the 148 pages (DTD.out = figures of runs/out.json) ----
(function(){
if(!window.DTF||!DTD.out)return;const {draw,$}=DTF,O=DTD.out,R=[['pypdf','Order of the file (pypdf)'],['pdfplumber','Top to bottom (pdfplumber)'],['docling','Layout model (Docling)'],['lighton','Vision model (LightOnOCR-3-1B)'],['qwen','Vision model (Qwen3.5-4B)']];
let v='digital';const bar=(n,x,of,c)=>'<div class="wide"><span>'+n+'</span><span class="v">'+x+'</span><span class="t"><i style="width:'+(100*x/of)+'%;background:var(--'+c+')"></i></span></div>';
const sv=()=>{$('dt-sv').innerHTML='<div class="dt-ttl" style="font-size:14px;margin-top:8px">Paragraphs whole, of 367</div><div class="dt-bars">'+R.map(([k,n])=>bar(n,O.paragraphs[k+' '+v][0],367,'c1')).join('')+'</div><div class="dt-ttl" style="font-size:14px;margin-top:16px">Table cells kept, of 444</div><div class="dt-bars">'+R.map(([k,n])=>bar(n,O.cells[k+' '+v],444,'c4')).join('')+'</div>'};
RD.seg($('dt-svseg'),m=>{v=m;sv()});draw(sv);
const AN=[['truth','Perfect text'],['pypdf digital','pypdf, clean'],['docling digital','Docling, clean'],['lighton digital','LightOnOCR, clean'],['docling scan','Docling, scan'],['lighton scan','LightOnOCR, scan']];
draw(()=>{$('dt-an').innerHTML=AN.map(([k,n])=>'<div style="margin-top:12px"><b style="font-size:13.5px">'+n+'</b><div class="dt-bars">'+bar('right page first',O.first[k],444,'c1')+bar('right answer',O.answers[k],444,'c4')+'</div></div>').join('')});
// section 9: the page cut into the model's patches (31 rows of 24), and what is stored for it
const P=DTD.img;if(P)draw(()=>{const W=P.cols,H=P.rows,[x0,y0,x1,y1]=P.table,[pw,ph]=DTD.size;let g='';for(let r=0;r<H;r++)for(let c=0;c<W;c++){const cx=(c+.5)*pw/W,cy=(r+.5)*ph/H,on=cx>x0&&cx<x1&&cy>y0&&cy<y1;g+='<rect x="'+c*pw/W+'" y="'+r*ph/H+'" width="'+pw/W+'" height="'+ph/H+'" fill="'+(on?'var(--c3)':'none')+'" fill-opacity=".35" stroke="var(--c1)" stroke-opacity=".45" stroke-width=".7"/>'}
$('dt-patch').innerHTML='<div class="dt-pg"><img src="img/page_digital.webp" alt="Page 5 of the paper under a grid of 31 rows and 24 columns; the table at the bottom is marked" width="'+Math.round(pw)+'" height="'+Math.round(ph)+'"><svg viewBox="0 0 '+pw+' '+ph+'" aria-hidden="true">'+g+'</svg></div>';
$('dt-store').innerHTML='<div class="dt-bars">'+P.store.map(([n,b,c])=>bar(n,b,P.store[P.store.length-1][1],c).replace('>'+b+'<','>'+(b<10?b.toFixed(1):Math.round(b))+' KB<')).join('')+'</div>'});
})();
