// ---- The tables tab: every transcribed table from window.PAPER.tables (mk_tables.py), sortable by a column where the table has one
// header row of column names, and every check of recompute.py (inputs/recompute.json). Nothing here is typed by hand.
(function(){
if(!window.PAPER||!document.getElementById('lwTsel'))return;
const T=PAPER.tables,RC=PAPER.rc,AX=PAPER.meta.ax;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const isNum=s=>/^[−-]?[\d,]+(\.\d+)?(\s?±\s?[\d.]+)?∗?$/.test(String(s).trim());
const val=s=>{const m=String(s).replace(/,/g,'').replace('−','-').match(/-?\d+(\.\d+)?/);return m?+m[0]:-Infinity};
const sel=document.getElementById('lwTsel');
T.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.textContent=t.name+': '+t.caption.split('. ')[0].slice(0,60);sel.appendChild(o)});
let sortCol=-1,sortDir=-1;
function render(){const t=T[+sel.value];
  document.getElementById('lwTcap').innerHTML='<b>'+esc(t.name)+'</b> ('+'<a href="'+AX+'#'+t.id+'" target="_blank" rel="noopener noreferrer">in the paper</a>): '+esc(t.caption);
  const rows=t.rows;let hi=0;while(hi<rows.length-1&&!rows[hi+1].some(isNum))hi++;
  // the header is every row before the first row that holds a number, except group rows (one cell spanning the table)
  const width=Math.max(...rows.map(r=>r.reduce((a,c)=>a+(+((c.match(/\*(\d+)$/)||[0,1])[1])),0)));
  const cell=(c,tag,cls,i)=>{const m=c.match(/^(.*)\*(\d+)$/);const txt=m?m[1]:c,cs=m?' colspan="'+m[2]+'"':'';return '<'+tag+cs+(cls?' class="'+cls+'"':'')+(i!=null?' data-c="'+i+'"':'')+'>'+esc(txt)+'</'+tag+'>'};
  let h='<thead>';for(let r=0;r<=hi;r++){const last=r===hi;h+='<tr>'+rows[r].map((c,i)=>cell(c,'th',last&&!/\*/.test(c)?'sortable':'',last?i:null)).join('')+'</tr>'}h+='</thead><tbody>';
  let body=rows.slice(hi+1);
  // groups: a row that is one cell spanning the table starts a group; sorting happens within groups
  const groups=[];body.forEach(r=>{if(r.length===1&&/\*\d+$/.test(r[0])||r.length===1&&width>2)groups.push({g:r,rows:[]});else{if(!groups.length)groups.push({g:null,rows:[]});groups[groups.length-1].rows.push(r)}});
  groups.forEach(G=>{let rs=G.rows.slice();if(sortCol>=0)rs.sort((a,b)=>sortDir*(val(a[sortCol])-val(b[sortCol])));
    if(G.g)h+='<tr class="grp">'+cell(G.g[0].replace(/\*\d+$/,'')+'*'+width,'td')+'</tr>';
    rs.forEach(r=>{h+='<tr'+(/^Written|^Written Transformer/.test(r[0])?' class="wr"':'')+'>'+r.map(c=>cell(c,'td',isNum(c.replace(/\*\d+$/,''))?'n':'')).join('')+'</tr>'})});
  const tb=document.getElementById('lwTtab');tb.innerHTML=h+'</tbody>';
  document.getElementById('lwTsort').textContent=sortCol>=0?'sorted by column '+(sortCol+1)+(sortDir<0?', largest first':', smallest first')+'; click again to reverse':'click a column name to sort';
  tb.querySelectorAll('th.sortable').forEach(th=>th.addEventListener('click',()=>{const c=+th.dataset.c;if(c===0)return;if(sortCol===c)sortDir=-sortDir;else{sortCol=c;sortDir=-1}render()}))}
sel.addEventListener('change',()=>{sortCol=-1;render()});render();
const fv=v=>v==null?'–':Array.isArray(v)?v.join(' to '):typeof v==='number'?(Math.abs(v)>=1e6?v.toExponential(2):v.toLocaleString('en-GB',{maximumFractionDigits:2})):String(v);
let rb='';RC.checks.forEach(c=>{const res=c.kind==='agree'?(c.ok?'<span class="ok">agrees</span>':'<span class="no">differs</span>'):c.kind==='measured'?(c.ok?'<span class="ok">measured</span>':'<span class="no">measured, differs</span>'):'derived';
  rb+='<tr><td>'+esc(c.what)+(c.note?' <span class="mute small">('+esc(c.note)+')</span>':'')+'</td><td class="n">'+fv(c.paper)+'</td><td class="n">'+fv(c.ours)+'</td><td>'+res+'</td></tr>'});
document.getElementById('lwRcB').innerHTML=rb;
document.getElementById('lwRcSum').textContent=RC.agree+' of '+RC.n+' printed numbers agree when recomputed; '+(RC.checks.length-RC.n)+' more are derived here or measured by running the released weights.';
})();
