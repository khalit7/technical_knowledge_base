// ---- Lesson 12 (Advanced tab): tables from window.L12D ----
(function(){
const D=window.L12D;if(!D)return;const el=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const mn=s=>String(s).replace('-','\u2212'),f=(v,d)=>v==null?'':mn(Number(v).toFixed(d==null?2:d));
const tab=(head,rows)=>'<table><thead><tr>'+head.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const KN={str_p:'stream, P',str_ld:'stream, LD',ctl_p:'control stream, P',ctl_ld:'control stream, LD',gn:'stream, noise, P',mlp_p:'one feed-forward layer, P',mlp5_p:'5 feed-forward layers, P',attn_p:'one attention layer, P',attn5_p:'5 attention layers, P'};
const RN={'first subject':'name: first','middle subject':'name: middle','last subject':'name: last','after subject':'after the name','last':'last token'};
const BL=[1,3,6,10,14,18,20,21,22,24];
if(el('ou-advroles')){const rows=[];Object.keys(KN).forEach(k=>{const A=D.role[k];if(!A)return;Object.keys(RN).forEach(r=>{const v=A[r],off=k.startsWith('mlp')||k.startsWith('attn')?1:0;
  rows.push([KN[k]+' / '+RN[r]].concat(BL.map(b=>{const i=b-off;return i>=0&&i<v.length?f(v[i]):''})))})});el('ou-advroles').innerHTML=tab(['patch / token role'].concat(BL.map(b=>'block '+b)),rows)}
if(el('ou-advpairs'))el('ou-advpairs').innerHTML=tab(['landmark','answer','P(answer)','corrupted prompt','its answer','P(answer) corrupted','control','its answer'],D.pairs.map(p=>[p[0],p[1],f(p[6],3),p[2]||'none',p[3]||'',p[7]==null?'':Number(p[7]).toExponential(1),p[4]||'',p[5]||'']));
if(el('ou-advdrop'))el('ou-advdrop').innerHTML=tab(['landmark','city','first guess','P(city)'],D.dropped.map(d=>[d[0],d[1],d[2],f(d[3],3)]));
if(el('ou-advheads')){const L=[];D.head_mean.forEach((r,i)=>r.forEach((v,j)=>L.push([i+1,j,v])));L.sort((a,b)=>b[2]-a[2]);el('ou-advheads').innerHTML=tab(['block','head','mean restored share'],L.slice(0,10).map(x=>[x[0],x[1],f(x[2],3)]))}
if(el('ou-advsp')){const rows=[];Object.keys(D.sp_runs).forEach(s=>D.sp_runs[s].forEach((r,i)=>rows.push([s,i,r.rep,r.norms.map(v=>f(v)).join(' '),f(r.loss,4)])));el('ou-advsp').innerHTML=tab(['absent with probability','seed','features kept','arrow lengths','loss'],rows)}
if(el('ou-advsae')){const rows=[];['trained','untrained'].forEach(k=>D.sae_runs[k].forEach((r,i)=>rows.push([k,i,r.m.map(v=>f(v)).join(' '),f(r.fvu,3),r.toy_loss==null?'':f(r.toy_loss,3)])));el('ou-advsae').innerHTML=tab(['toy','run','best cosine per arrow','not explained','toy loss'],rows)}
if(el('ou-advwren')&&D.wren&&D.wren.length){const at=[0,200,400,600,1000,1500,2000,2500,D.wren[0].rows[D.wren[0].rows.length-1][0]];
  el('ou-advwren').innerHTML=tab(['seed','held-out loss','seconds'].concat(at.map(s=>'gain at '+s)),D.wren.map(w=>[w.seed,f(w.heldout,3),f(w.s,1)].concat(at.map(s=>{const r=w.rows.find(q=>q[0]===s);return r?f(r[1]-r[2]):''}))))}
})();
