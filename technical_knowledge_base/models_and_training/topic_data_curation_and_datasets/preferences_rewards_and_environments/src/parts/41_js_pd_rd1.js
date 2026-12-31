// written by src/old/copy_old.py: the earlier 22_pd_rd1.js, its helpers and the traces block only
// ---- Reading tab, sections 0 to 5 (prefix pd). Data: window.PD (data/pd_data.json, made by build_data.py) ----
(function(){
const P=window.PD,E=RD.esc,$=id=>document.getElementById(id);
const f0=x=>Math.round(x).toLocaleString('en-US'),pc=(a,b,d)=>(100*a/b).toFixed(d==null?1:d)+'%';
window.PDU={f0,pc};
// generic bars: rows [[label,value,colour?,note?]], max
function bars(el,rows,o){o=o||{};const mx=o.max||Math.max(...rows.map(r=>r[1]),1e-9);
  el.innerHTML=rows.map(r=>'<div'+(r[4]?' class="hl"':'')+'><span class="nm" title="'+E(r[0])+'">'+E(r[0])+'</span><span class="tr"><span style="width:'+(100*r[1]/mx).toFixed(2)+'%;background:'+(r[2]||'var(--acc)')+'"></span></span><span class="v">'+(r[3]!=null?r[3]:f0(r[1]))+'</span></div>').join('')}
window.PDU.bars=bars;
// predict-then-reveal widgets
document.querySelectorAll('#t-adv .pr').forEach(pr=>{const ans=pr.querySelector('.ans');pr.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{
  pr.querySelectorAll('.opts button').forEach(x=>{x.classList.toggle('right',x.dataset.ok==='1');x.classList.toggle('wrong',x===b&&x.dataset.ok!=='1')});ans.hidden=false}))});

// 4. traces
(function(){const t=P.trace;const s=$('pd-trace-stats');
  s.innerHTML=RD.stat('Tokens per generation (median)',f0(t.tok['0.5']),'p90 '+f0(t.tok['0.9'])+'; Qwen3 tokens')+RD.stat('Share in the thinking',pc(t.think_share['0.5'],1,0),'median, before &lt;/think&gt;')+
   RD.stat('"wait" in the thinking',f0(t.wait['0.5']),'median per trace; p90 '+f0(t.wait['0.9']))+RD.stat('Marked incomplete',f0(t.incomplete),'is_reasoning_complete = false')+
   RD.stat('Stopped at the length limit',f0(t.length_stop)+' of '+f0(t.finish_known),'rows that record finish_reasons')+RD.stat('With CJK characters',f0(t.cjk),'language mixing to filter')+
   RD.stat('Median tokens, right vs wrong',f0(t.correct_tok['0.5'])+' / '+f0(t.wrong_tok['0.5']),'by the recorded Math-Verify verdict')})();

})();
