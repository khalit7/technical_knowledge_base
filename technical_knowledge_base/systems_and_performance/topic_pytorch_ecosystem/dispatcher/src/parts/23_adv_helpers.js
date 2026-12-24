// ---- Helpers of the Advanced tab: predict widgets, source quotes. Data: window.TDA (22_disp_data.js, written by adv/build_adv.py) ----
(function(){
const D=window.TDA, E=RD.esc, $=id=>document.getElementById(id);
const fmt=n=>Number(n).toLocaleString('en-US');
window.TDAU={fmt,
  sh:a=>'('+a.join(', ')+(a.length===1?',':'')+')',
  mb:b=>(b/1e6).toFixed(2)+' MB',
  table(head,rows,cls){return '<table class="'+(cls||'rd-tbl')+'"><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
};
const U=window.TDAU;
// predict-then-reveal, anywhere on the page
document.querySelectorAll('[data-pr]').forEach(p=>{p.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{
  p.querySelectorAll('.opts button').forEach(x=>{x.classList.remove('right','wrong');if(x.hasAttribute('data-ok'))x.classList.add('right')});
  if(!b.hasAttribute('data-ok'))b.classList.add('wrong');p.querySelector('.ans').hidden=false}))});
// source quotes: <div class="tda-q" data-q="key" data-hl="line,line"></div>
document.querySelectorAll('.tda-q[data-q]').forEach(el=>{const q=D.src[el.dataset.q];if(!q){el.textContent='missing quote '+el.dataset.q;return}
  const hl=(el.dataset.hl||'').split(',').filter(Boolean).map(Number);
  const lines=q.text.split('\n').map((l,i)=>{const n=q.start+i;return '<span'+(hl.includes(n)?' class="h"':'')+'>'+E(l)+'</span>'}).join('\n');
  el.innerHTML='<div class="cap">'+E(q.caption)+' <a href="'+q.url+'" target="_blank" rel="noopener noreferrer">'+q.file.split('/').pop()+' L'+q.start+'&ndash;'+q.end+' @ v2.16.0</a></div><pre>'+lines+'</pre>'});

})();
