// written by src/old/copy_old.py: the course root's 35_js_pt_4check.js, answer-checker block only, on a small stand-in for window.PT
window.PT=window.PT||(function(){const D=window.PTD;const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt=(x,d)=>(x==null||!isFinite(x))?'n/a':Number(x).toLocaleString('en-GB',{maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});
  const pct=(x,d)=>fmt(100*x,d==null?1:d)+'%';return {D,esc,fmt,pct}})();
(function(){const C=window.PTD&&PTD.checkers,el=document.getElementById('pt-refjoin');if(!C||!el)return;const f=PT.fmt;
  el.textContent=f(C.joined.gsm8k)+' of '+f(C.rows.gsm8k)+' GSM8K and '+f(C.joined.MATH)+' of '+f(C.rows.MATH)+' MATH'})();
// ---- Post-training data lab: answer checkers (section 4) and the contamination checker (section 6) ----
(function(){
  const P=window.PT,D=P.D,C=D.checkers,esc=P.esc,fmt=P.fmt,pct=P.pct;
  const EX=[['last_number','Last number','the last number in the response, string-equal to the label','Tulu 3 for GSM8K'],
    ['tulu_math','Tulu 3 MATH','\\boxed{}, else the Minerva sentence, else the last $...$; equal if sympy finds no difference or the Hendrycks normalisation matches','Tulu 3 for MATH'],
    ['minerva','Minerva only','only "Final Answer: The final answer is X"; without it, the whole response is normalised and compared',''],
    ['boxed_exact','Boxed, exact string','the content of the last \\boxed{} must equal the label character for character',''],
    ['answer_is','"The answer is"','the sentence the GSM8K few-shot examples end with; numbers compared',''],
    ['math_verify','math-verify 0.8.0','Hugging Face\'s parser and symbolic comparison of both sides','']];
  const r=C.ref;
  let h='<table><thead><tr><th>Extractor</th><th>What it does</th><th class="num">GSM8K references accepted</th><th class="num">MATH references accepted</th></tr></thead><tbody>';
  EX.forEach(([k,n,d,t])=>{const g=r.gsm8k.ok[k],m=r.MATH.ok[k];h+='<tr><td><b>'+esc(n)+'</b>'+(t?'<br><span class="small mute">'+t+'</span>':'')+'</td><td class="small">'+esc(d)+'</td><td class="num">'+fmt(g)+' ('+pct(g/r.gsm8k.n,1)+')</td><td class="num">'+fmt(m)+' ('+pct(m/r.MATH.n,1)+')</td></tr>'});
  document.getElementById('pt-cktab').innerHTML=h+'</tbody></table>';
  document.getElementById('pt-cksrc').innerHTML='<span class="meas">measured on Apple M1 Pro (CPU)</span>, 2026-10-15, on '+fmt(r.gsm8k.n)+' GSM8K and '+fmt(r.MATH.n)+' MATH rows. Reading the table: references are written in each dataset\'s own format (GSM8K ends "#### 72", MATH puts the answer in \\boxed{}), so an extractor built for the other format fails on them; that is the point. Tulu 3 pairs each dataset with its own extractor and accepts '+fmt(r.gsm8k.tulu_ok)+' of '+fmt(r.gsm8k.n)+' GSM8K and '+fmt(r.MATH.tulu_ok)+' of '+fmt(r.MATH.n)+' MATH references. The '+fmt(r.gsm8k.n-r.gsm8k.tulu_ok)+' GSM8K misses are all labels with a thousands comma: the checker removes commas from the answer ("3,380" becomes "3380") but compares with the label as written. The boxed-exact count on MATH is 100% by construction (the labels were cut from those boxes); its weakness shows on model answers ("0.5" against "\\frac{1}{2}"). Minerva-only accepts '+fmt(r.MATH.ok.minerva)+' MATH references that never use its sentence, by accident: its fallback keeps the text after the last "=" and strips \\boxed.';
  const sel=document.getElementById('pt-ckex'),ex=C.ref_examples;
  sel.innerHTML=ex.map((e,k)=>{const fails=EX.filter(([x])=>!e.res[x][1]).map(x=>x[1]);return '<option value="'+k+'">'+esc(e.dataset+' row '+e.i+': rejected by '+(fails.join(', ')||'none'))+'</option>'}).join('');
  function showEx(){const e=ex[+sel.value];
    document.getElementById('pt-ckview').innerHTML='<div class="pt-row"><div class="pt-lab">question</div><div class="t">'+esc(e.q)+'</div><div class="pt-lab">end of the reference solution</div><div class="t">'+esc(e.tail)+'</div><div class="pt-lab">label</div><div class="t">'+esc(e.gt||'(empty)')+'</div>'+
      '<div class="pt-tw"><table><thead><tr><th>Extractor</th><th>extracted</th><th>verdict</th></tr></thead><tbody>'+EX.map(([k,n])=>'<tr><td>'+esc(n)+'</td><td><code>'+esc(e.res[k][0])+'</code></td><td>'+(e.res[k][1]?'<span class="pt-flag good">accept</span>':'<span class="pt-flag bad">reject</span>')+'</td></tr>').join('')+'</tbody></table></div></div>'}
  sel.addEventListener('change',showEx);showEx();
  const pend=document.getElementById('pt-ckpend'),M=C.model||{},mk=Object.keys(M);
  if(mk.length){const m=M[mk[0]];let t='<b>On model answers ('+esc(mk[0])+').</b> ';
    ['gsm8k','MATH'].forEach(d=>{if(m[d])t+=d+': '+EX.map(([k,n])=>esc(n)+' '+fmt(m[d].ok[k])).join(', ')+' of '+fmt(m[d].n)+'. '});
    if(m.ifeval)t+='IF: strict '+fmt(m.ifeval.strict)+', loose '+fmt(m.ifeval.loose)+' of '+fmt(m.ifeval.n)+'.';
    pend.style.borderStyle='solid';pend.innerHTML=t}
  else pend.innerHTML='<b>Not run here: the same checkers on model answers.</b> References are the easy case; the case RL training sees is a model\'s own answers, in whatever format it chooses. Running Qwen3-1.7B on 1,500 prompts (about 1 to 1.5 hours of GPU) was dropped as a long run that adds little: this page\'s A3 (Verifiable-reward data in depth, from the earlier Post-training data page\'s section 6) already runs these extractors on real model answers (DeepSeek-R1 and OLMo 3 traces) and shows where they disagree. The script stays in <code>src/post/run_pending.sh</code> if the run is ever wanted.';
})();
