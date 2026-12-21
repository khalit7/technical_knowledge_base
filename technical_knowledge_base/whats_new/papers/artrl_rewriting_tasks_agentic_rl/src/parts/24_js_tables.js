// ---- The tables tab: the transcribed tables (PAPER.tables), with a difference view against the first row (not for nodelta tables), and every recompute check (PAPER.rc).
(function(){
  if(!window.PAPER||!document.getElementById('lpTsel'))return;
  const T=PAPER.tables,RC=PAPER.rc,esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
  const sel=document.getElementById('lpTsel'),dl=document.getElementById('lpTdelta'),tab=document.getElementById('lpTtab'),note=document.getElementById('lpTnote');
  T.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.textContent=t.title.split(' (')[0];sel.appendChild(o)});
  const dec=s=>{const m=String(s).match(/\.(\d+)/);return m?m[1].length:0};
  const sign=(x,p)=>(x>0?'+':x<0?'−':'')+Math.abs(x).toFixed(p);
  function draw(){
    const t=T[+sel.value],d=dl.checked&&!t.nodelta,base=t.rows[0];dl.disabled=!!t.nodelta;
    note.textContent=t.title+'. "--" marks a value the paper does not print.'+(t.nodelta?' (No difference view: the rows are not methods.)':'')+(d?' Differences: each row minus the first row (which stays as printed).':'');
    let h='<thead><tr>'+t.cols.map((c,i)=>'<th'+(i>0?' class="num"':'')+'>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>';
    t.rows.forEach(r=>{h+='<tr>';r.cells.forEach((c,i)=>{let s=esc(c);
      if(d&&i>0&&r!==base&&r.v[i]!=null&&base.v[i]!=null)s=sign(r.v[i]-base.v[i],dec(c)||1);
      h+='<td'+(i>0?' class="num"':'')+'>'+s+'</td>'});h+='</tr>'});
    tab.innerHTML=h+'</tbody>'}
  sel.addEventListener('change',draw);dl.addEventListener('change',draw);draw();
  document.getElementById('lpRcSum').textContent=RC.n+' checks: '+RC.agree+' agree with a printed value, '+RC.derived+' are derived here, '+RC.explained+' differ for a stated reason, '+RC.differs+' differ.';
  const all=document.getElementById('lpRcAll'),body=document.getElementById('lpRcB');
  const f=v=>v==null?'':Array.isArray(v)?v.map(x=>typeof x==='boolean'?(x?'yes':'no'):x).join(', '):typeof v==='boolean'?(v?'yes':'no'):String(v);
  function rows(){body.innerHTML=RC.checks.filter(c=>all.checked||c.result!=='derived').map(c=>
    '<tr><td>'+esc(c.what)+(c.note?' <span class="mute">('+esc(c.note)+')</span>':'')+'</td><td class="num">'+esc(f(c.paper))+'</td><td class="num">'+esc(f(c.ours))+'</td><td>'+esc(c.result)+'</td><td>'+esc(c.where)+'</td></tr>').join('')}
  all.addEventListener('change',rows);rows();
})();
