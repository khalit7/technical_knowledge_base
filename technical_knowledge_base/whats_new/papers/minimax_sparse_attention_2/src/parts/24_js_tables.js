// ---- The tables tab: every extracted table (PAPER.tables), with a difference view, and every recompute check (PAPER.rc).
(function(){
  if(!window.PAPER||!document.getElementById('msTsel'))return;
  const T=PAPER.tables,RC=PAPER.rc,esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
  const sel=document.getElementById('msTsel'),dl=document.getElementById('msTdelta'),tab=document.getElementById('msTtab'),note=document.getElementById('msTnote');
  T.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.textContent=t.title.split(' · ')[0]+': '+t.title.split(' · ')[1].split(' (')[0];sel.appendChild(o)});
  const dec=s=>{const m=String(s).match(/\.(\d+)/);return m?m[1].length:0};
  const sign=(x,p)=>(x>0?'+':x<0?'−':'')+Math.abs(x).toFixed(p);
  // reference value for a cell, by the table's delta rule
  function ref(t,r,i,rows){
    if(t.delta==='cols')return r.v[t.ref]==null?null:r.v[t.ref];
    if(t.delta==='pairs')return i===2?r.v[1]:i===4?r.v[3]:null;        // shared against separate at the same head width
    if(t.delta==='recall')return i===2?r.v[1]:null;                    // raw Max-Max against with-LSE
    if(t.delta==='rows'){const b=rows[0];return b===r?null:b.v[i]}
    return null}
  function draw(){
    const t=T[+sel.value],d=dl.checked&&t.delta;
    note.textContent=t.title+(t.note?'. '+t.note:'');
    let h='<thead><tr>'+t.cols.map((c,i)=>'<th'+(i>0?' class="num"':'')+'>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>';
    let grp='';
    t.rows.forEach(r=>{
      if(r.grp&&r.grp!==grp){grp=r.grp;h+='<tr class="ms-grp"><td colspan="'+t.cols.length+'">'+esc(grp)+'</td></tr>'}
      h+='<tr>';
      r.cells.forEach((c,i)=>{let s=esc(c);
        if(d&&r.v[i]!=null){const b=ref(t,r,i,t.rows);if(b!=null)s=sign(r.v[i]-b,dec(c)||2)}
        h+='<td'+(r.v[i]!=null?' class="num"':'')+'>'+s+'</td>'});
      h+='</tr>'});
    tab.innerHTML=h+'</tbody>'}
  sel.addEventListener('change',draw);dl.addEventListener('change',draw);draw();
  document.getElementById('msRcSum').textContent=RC.n+' checks: '+RC.agree+' agree with a printed value, '+RC.derived+' are derived here, '+RC.explained+' differ for a stated reason, '+RC.differs+' differ.';
  const all=document.getElementById('msRcAll'),body=document.getElementById('msRcB');
  const f=v=>v==null?'':Array.isArray(v)?v.join(', '):typeof v==='boolean'?(v?'yes':'no'):String(v);
  function rows(){body.innerHTML=RC.checks.filter(c=>all.checked||c.result!=='derived').map(c=>
    '<tr><td>'+esc(c.what)+(c.note?' <span class="mute">('+esc(c.note)+')</span>':'')+'</td><td class="num">'+esc(f(c.paper))+'</td><td class="num">'+esc(f(c.ours))+'</td><td>'+esc(c.result)+'</td><td>'+esc(c.where)+'</td></tr>').join('')}
  all.addEventListener('change',rows);rows();
})();
