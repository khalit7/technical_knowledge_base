// ---- Lesson 3 (Advanced tab): tables drawn from window.M3.
(function(){
const D=window.M3;if(!D||!window.RD)return;const esc=RD.esc,el=id=>document.getElementById(id);
const f3=v=>v==null?'':v.toFixed(3),f1=v=>v.toFixed(1),f2=v=>v.toFixed(2),pt=v=>(v>=0?'+':'\u2212')+Math.abs(v*100).toFixed(1);
const tab=(head,rows)=>'<table class="ev-t"><thead><tr>'+head.map((h,i)=>'<th'+(i?' class="n"':'')+'>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(i?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
function all(){const e=el('a3-alltab');if(!e)return;
  const rows=D.chain.map(c=>[esc(c.name),f3(c.all3),f3(c.wu),f3(c.strict),f3(c.lenient),f3(c.r1),f3(c.rl),f3(c.rl_wrong),f2(c.bleu),f3(c.pass_at[3]),f3(c.pass_hat[3]),f3(c.gold_nll)]);
  const g=D.gold;rows.push(['gold stories',f3(g.all3),f3(g.wu),f3(g.strict),f3(g.lenient),'','',f3(g.rl_wrong),'','','','']);
  e.innerHTML=tab(['Checkpoint','All three','Word use','Strict','Lenient','ROUGE-1','ROUGE-L','ROUGE-L, other gold','Sentence BLEU','pass@4','pass^4','Gold loss'],rows)}
function bleu(){const e=el('a3-bleutab');if(!e)return;const B=D.hand.bleu;
  const row=(n,b)=>[n].concat(b.counts.map((c,i)=>c+'/'+b.totals[i])).concat([b.sys_len+' / '+b.ref_len,f3(b.bp),f1(b.score)]);
  e.innerHTML=tab(['Output','p\u2081','p\u2082','p\u2083','p\u2084','c / r','BP','BLEU'],[row('robin-dpo',B.dpo),row('no brake, step 400',B.nb400)])}
function guest(){const e=el('a3-guesttab');if(!e)return;const G=D.guest,P=D.guest_paired;
  const M=[['em_raw','exact match, as written'],['em','exact match, normalised'],['contains','contains'],['f1','token F1 (mean)'],['f1_5','token F1 of 0.5 or more'],['match_with','small model, with the reference'],['match_without','small model, no reference'],['reviewed','read one by one'],['mean_words','words per answer']];
  e.innerHTML=tab(['Metric','Base','Instruct','Instruct \u2212 base (points)','95% interval'],M.map(([k,l])=>{const p=P[k];return [l,k==='mean_words'?f1(G.base[k]):f3(G.base[k]),k==='mean_words'?f1(G.instruct[k]):f3(G.instruct[k]),p?pt(p.diff):'',p?(pt(p.lo)+' to '+pt(p.hi)):'']}))}
function agree(){const e=el('a3-agreetab');if(!e)return;const A=D.guest_agree;
  const M=[['em_raw','exact match, as written'],['em','exact match, normalised'],['contains','contains'],['f1_5','token F1 of 0.5 or more'],['match_with','small model, with the reference'],['match_without','small model, no reference']];
  e.innerHTML=tab(['Grader','Agree','Right answers found','Wrong answers passed'],M.map(([k,l])=>{const a=A[k];return [l,f3(a.agree),a.tp+' of '+(a.tp+a.false_fail),a.false_pass+' of '+(a.tn+a.false_pass)]}))}
function naive(){const e=el('a3-naivetab');if(!e)return;
  e.innerHTML=tab(['Checkpoint','k = 1','k = 2','k = 3','k = 4'],D.chain.filter(c=>c.name!=='robin-base').map(c=>[esc(c.name)].concat(c.pass_at.map((v,i)=>f3(v)+' / '+f3(c.naive_at[i])))))}
RD.onRender(()=>{all();bleu();guest();agree();naive()},'t-adv');
})();
