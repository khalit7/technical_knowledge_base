// ---- The tables tab: every transcribed table (PAPER.tables), with a difference-from-baseline view, and every recompute check (PAPER.rc).
(function(){
  if(!window.PAPER||!document.getElementById('mlTsel'))return;
  const T=PAPER.tables,RC=PAPER.rc,esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
  const sel=document.getElementById('mlTsel'),dl=document.getElementById('mlTdelta'),tab=document.getElementById('mlTtab'),note=document.getElementById('mlTnote');
  const NOTE={t2:'Differences: from method (1) for the 1-loop row, from method (2) for every 2-loop row (as the paper’s ΔParams and ΔFLOPs). Single runs, seed 11.',
    t3:'Differences: from the 1:1 row.',t4:'Differences: from OLMo3 at the same scale. MMLU under the MMLU Var protocol.',t5:'Differences: from OLMo3 at the same scale.',
    t6:'Differences: from fixed 2-loop decoding of the same checkpoint (the table already prints ΔCE and ΔPPL).',t7:'Differences: from fixed 2-loop decoding of the same model (OLMo3: from Loop OLMo3).',
    t8:'Differences: from Qwen3.5-CT.',t10:'Separate data split from Tables 4 and 5; no difference view (the table prints its own).',t11:'No difference view: the last column is the paper’s ratio.'};
  function base(t,r){const R=t.rows;
    if(t.key==='t2')return R.find(x=>x.id===(r.cells[1]==='1'?1:2));
    if(t.key==='t3')return R[0];
    if(t.key==='t4'||t.key==='t5')return R.find(x=>x.scale===r.scale&&x.cells[0]==='OLMo3');
    if(t.key==='t6')return R.find(x=>x.cells[0]===r.cells[0]&&x.cells[1]==='Fixed 2-loop');
    if(t.key==='t7')return R.find(x=>x.cells[0]===(r.cells[0]==='OLMo3'?'Loop OLMo3':r.cells[0])&&x.cells[1]===(r.cells[0]==='OLMo3'?'Fixed 2-loop':'Fixed 2-loop'));
    if(t.key==='t8')return R[0];return null}
  T.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.textContent=t.title;sel.appendChild(o)});
  function dec(s){const m=String(s).match(/\.(\d+)/);return m?m[1].length:0}
  function draw(){const t=T[+sel.value],d=dl.checked&&!['t10','t11'].includes(t.key);note.textContent=NOTE[t.key]||'';
    let h='<thead><tr>'+(t.rows[0].scale?'<th>Scale</th>':'')+t.cols.map((c,i)=>'<th'+(i>0&&t.rows.some(r=>r.v[i]!=null)?' class="num"':'')+'>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>';
    t.rows.forEach(r=>{const b=d?base(t,r):null;h+='<tr>'+(r.scale?'<td>'+esc(r.scale)+'</td>':'');
      r.cells.forEach((c,i)=>{let s=c;const numCol=r.v[i]!=null&&!(t.key==='t2'&&i<2);
        if(d&&b&&b!==r&&numCol&&b.v[i]!=null&&!(t.key==='t2'&&i>=6&&i<8)&&!(t.key==='t6'&&(i===4||i===5))){const x=r.v[i]-b.v[i],p=Math.max(dec(c),dec(b.cells[i]));s=(x>0?'+':x<0?'−':'')+Math.abs(x).toFixed(p)}
        h+='<td'+(numCol?' class="num"':'')+'>'+esc(s)+'</td>'});h+='</tr>'});
    tab.innerHTML=h+'</tbody>'}
  sel.addEventListener('change',draw);dl.addEventListener('change',draw);draw();
  document.getElementById('mlRcSum').textContent=RC.n+' checks: '+RC.agree+' of '+RC.n+' agree with a printed value, '+RC.derived+' are derived here, '+RC.differs+' differ.';
  const f=v=>v==null?'':Array.isArray(v)?v.join(', '):typeof v==='boolean'?(v?'yes':'no'):String(v);
  document.getElementById('mlRcB').innerHTML=RC.checks.map(c=>'<tr><td>'+esc(c.what)+'</td><td class="num">'+esc(f(c.paper))+'</td><td class="num">'+esc(f(c.ours))+'</td><td>'+c.result+'</td><td>'+esc(c.where)+'</td></tr>').join('');
})();
