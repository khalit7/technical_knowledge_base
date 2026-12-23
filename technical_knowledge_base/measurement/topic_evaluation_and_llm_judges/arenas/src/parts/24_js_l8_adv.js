// ---- Lesson 8 (Advanced tab): the two full tables, filled from window.ARL (22_js_l8_data.js). ----
(function(){
const D=window.ARL;if(!D)return;const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fx=v=>Number(v).toFixed(1),f3=v=>Number(v).toFixed(3),ci=c=>fx(c.lo)+' to '+fx(c.hi),rk=c=>c.rank_lo===c.rank_hi?String(c.rank_lo):c.rank_lo+' to '+c.rank_hi;
const t=document.getElementById('ad-ruletab');
if(t){const RQ=D.rule_intervals_requests,RV=D.rule_intervals_votes;
  t.innerHTML=D.rule.names.slice().sort((a,b)=>D.rule.bt[b]-D.rule.bt[a]).map(n=>'<tr><td>'+esc(n)+'</td><td class="n">'+f3(D.rule.pass_rate[n])+'</td><td class="n">'+f3(D.rule.raw_win_rate[n])+'</td><td class="n">'+fx(D.rule.bt[n])+'</td><td class="n">'+(n==='robin-sft'?'anchor':ci(RQ[n]))+'</td><td class="n">'+(n==='robin-sft'?'anchor':ci(RV[n]))+'</td><td class="n">'+rk(RQ[n])+'</td><td class="n">'+fx(D.rule_ties.drop[n])+'</td><td class="n">'+fx(D.rule_style.ratings[n])+'</td></tr>').join('')}
const m=document.getElementById('ad-mtbtab');
if(m){const P=D.mtbench.people,G=D.mtbench.gpt4;
  m.innerHTML=Object.keys(P.intervals).sort((a,b)=>P.intervals[b].rating-P.intervals[a].rating).map(n=>{const p=P.intervals[n],g=G.intervals[n],pin=n==='gpt-3.5-turbo';
    return '<tr><td>'+esc(n)+'</td><td class="n">'+f3(P.raw_win_rate[n])+'</td><td class="n">'+fx(p.rating)+(pin?' (anchor)':' ('+ci(p)+')')+'</td><td class="n">'+rk(p)+'</td><td class="n">'+f3(G.raw_win_rate[n])+'</td><td class="n">'+fx(g.rating)+(pin?' (anchor)':' ('+ci(g)+')')+'</td><td class="n">'+rk(g)+'</td></tr>'}).join('')}
})();
