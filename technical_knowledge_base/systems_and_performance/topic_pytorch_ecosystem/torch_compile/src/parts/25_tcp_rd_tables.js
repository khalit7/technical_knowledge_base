// ---- Advanced A3 and A5: the budget answer and the table of modes, from window.TCP (the tables of the parts that moved are in lessons 17 and 23) ----
(function(){
  const {$,esc,table}=TU,D=TCP;
  // A3: the budget predict answer
  const st=D.steady,ba=$('tcp-budget-ans');
  if(ba)ba.dataset.html='<b>'+(st['budget_0.0'].median_ms/st.whole.median_ms).toFixed(2)+' times: '+st['budget_0.0'].median_ms+' ms against '+st.whole.median_ms+' ms</b> (budget 0.5: '+st['budget_0.5'].median_ms+' ms; medians of 5 x 20 steps, CPU, 4 threads, bench lock, load average about '+st.whole.load.toFixed(0)+'). Well under 2 times: only the forward work that the backward needs is repeated, and the step also holds the rest of the backward and the optimizer. For that it keeps no activation at all (34.81 MB to 0).';
  // A5: modes
  if($('tcp-modes-tbl'))$('tcp-modes-tbl').innerHTML=table(['mode','Inductor options it sets (list_mode_options, 2.14.1)'],Object.entries(D.modes).map(([k,v])=>['<code>'+k+'</code>',typeof v==='string'?esc(v):(Object.keys(v).length?Object.entries(v).map(([a,b])=>'<code>'+a+'='+b+'</code>').join(', '):'nothing (the defaults)')]));
})();
