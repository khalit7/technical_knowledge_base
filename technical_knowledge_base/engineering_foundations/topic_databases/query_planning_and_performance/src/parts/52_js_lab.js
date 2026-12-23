// ---- Plan reading lab ----
(function(){
const L=window.QPL.lab,E=RD.esc,$=id=>document.getElementById(id),F=window.QPF;
const X=[
 {id:'corr',nm:'Two columns, one fact',sub:'a join sized on a bad guess',sql:L.corr.sql,text:L.corr.text,after:L.corr.after,
  intro:'The five users in London with the most chats, on a copy of users without statistics about the two columns together.',
  q1:'Click the deepest step where expected and actual rows differ badly.',ans:/Seq Scan on lab_users/,
  why:'The scan expects 380 users in London and the United Kingdom and finds 4,811: the planner multiplied the two shares as if they were independent. Every step above was sized on that guess: 3,800 rows expected at the nested loop, 47,998 came.',
  q2:'What repairs the estimate?',opts:[['CREATE STATISTICS on (city, country), then ANALYZE',1,'Yes: the scan then expects 4,860 (the plan below). Look closely: the plan is the same nested loop, and it visits the same 15,655 pages. A better estimate does not always change the plan. The wrong one did no harm here.'],['An index on (city, country)',0,'It gives a faster way to the rows, not a better estimate of the pair.'],['A larger sample for each column',0,'The share of each column is already good. The error comes from multiplying them.'],['Write it with a subquery',0,'The planner would multiply the same two shares.']]},
 {id:'stale',nm:'Old statistics',sub:'after a bulk load',sql:L.stale.sql+'   -- right after loading 999,000 rows, before ANALYZE',text:L.stale.text,after:L.stale.after,
  intro:'A table of 1,000 rows in which user 7 had 1%. It was analyzed, and then 999,000 more rows were loaded, nine out of ten of them for user 7.',
  q1:'Click the step on the table where the estimate is wrong.',ans:/Bitmap Heap Scan on stale/,
  why:'9,010 rows expected, 899,110 came. The planner sees that the file has grown, so it expects about 901,000 rows in the table. But the share of user 7 is still the old 1%.',
  q2:'The repair?',opts:[['ANALYZE stale;',1,'Yes: 899,300 rows expected, and the planner reads the table in order (the plan below).'],['Build the index again (REINDEX)',0,'The index is fine. The statistics are old.'],['A larger sample',0,'The sample was good when it was taken. The table changed since.'],['VACUUM FULL',0,'It rewrites the table and locks it, and it does not take a new sample.']]},
 {id:'limit',nm:'The LIMIT trap',sub:'1 row, 185,394 pages',sql:L.limit.sql,text:L.limit.text,after:L.limit.after,
  intro:'The first ten messages with exactly 2,000 tokens. In truth there is only one. There is no index on tokens.',
  q1:'Click the step that did all the work.',ans:/Index Scan using messages_pkey/,
  why:'The planner expected 4,569 matches. Then it is clever to walk through the table in the order of id and stop after the tenth match: it hoped to stop after 10 / 4,569 of the way, which is why the Limit costs only 969 of 442,768. But there was one match, so it never found ten and read everything: 9,999,999 rows thrown away.',
  q2:'What helps?',opts:[['An index on (tokens, id)',1,'Yes: 4 pages (the plan below). The index finds the value and has the ids in order. An index on tokens alone did not help in our run: the planner still preferred the walk by id.'],['LIMIT 1 instead of LIMIT 10',0,'It would stop at the first match, wherever that is. For a value that does not exist it still reads everything.'],['SET enable_indexscan = off for the application',0,'That is a switch for experiments. It holds for every query, also for those where the index is right. (Since version 18 the price stays the same; the server avoids index scans and marks one it must use with Disabled: true.)'],['More work_mem',0,'Nothing is sorted here.']]},
 {id:'generic',nm:'One plan for every value',sub:'235,134 loops',sql:L.generic.sql,text:L.generic.text,after:L.generic.after,
  intro:'A prepared statement: the city is a parameter, $1, and one plan is used for every city (forced here with plan_cache_mode = force_generic_plan). It is called for New York.',
  q1:'Click the deepest step where expected and actual rows differ badly.',ans:/Seq Scan on users/,
  why:'1,961 users expected, 23,958 came. The plan does not know the city, so it takes the average: 100,000 users / 51 cities = 1,961. New York has twelve times as many. A nested loop with 235,134 walks follows.',
  q2:'What would you change?',opts:[['SET plan_cache_mode = force_custom_plan for this statement',1,'Yes: each call is planned for its own city. New York then gets hash joins (the plan below, 167,375 pages), and a small city keeps its nested loop (Ibadan: 7,799 pages). It costs a new plan for every call.'],['CREATE STATISTICS on (city, country)',0,'Only one column is asked for. The share of New York is known; this plan does not know that New York was meant.'],['ANALYZE users',0,'The statistics are fine. The plan was made without the value.'],['An index on users (city)',0,'It would find the users with fewer pages, but the expensive part is the 235,134 walks above.']]},
 {id:'par',nm:'Parallel workers',sub:'rows are per process',sql:L.par.sql,text:L.par.text,
  intro:'Messages per sender before December 2025, with two extra processes (workers) allowed.',
  q1:'Click the step that reads the table.',ans:/Parallel Seq Scan/,
  why:'rows=2491039.33 loops=3: three processes, the main one and two workers, read about 2.49 million rows each. Rows are per loop, and here a loop is a process.',
  q2:'How many rows did the scan hand up in total?',opts:[['2,491,039',0,'That is the average of one process.'],['7,473,118',1,'Yes: 2,491,039.33 × 3 = 7,473,118.'],['6',0,'Those are the partial sums: two senders from each of three processes.'],['2',0,'That is the final answer: one row per sender.']]},
 {id:'subplan',nm:'A subquery for every row',sub:'loops again',sql:L.subplan.sql,text:L.subplan.text,
  intro:'Users in the city of Ibadan with the time of their latest message, written as a subquery in the SELECT list.',
  q1:'Click the line that shows how often the subquery ran.',ans:/->\s+Aggregate.*loops=78/,
  why:'The Aggregate under SubPlan 1 has loops=78: the subquery ran once for each user in Ibadan. With 78 users that is cheap: 7,799 pages. The two steps on chats also have loops=78, and the one on messages 846, once per chat.',
  q2:'And if there were 50,000 users?',opts:[['Write it as a join with GROUP BY users.id',1,'Yes, usually: the planner can then choose between a nested loop, a hash join and a merge join. As a subquery it has to run once per user. (Use a LEFT JOIN to keep users without messages.)'],['Add LIMIT 1 inside the subquery',0,'MAX already returns one row. It still runs once per user.'],['More work_mem',0,'Nothing spills.'],['An index on users (city)',0,'It finds the users faster. The subqueries still run one by one.']]},
 {id:'spill',nm:'A sort that spilled',sub:'external merge',sql:L.spill.sql+'   -- work_mem = 4MB',text:L.spill.text,after:L.spill.after,
  intro:'All 1,000,000 chats in the order of their title.',
  q1:'Click the line that shows that the sort did not fit into memory.',ans:/Sort Method: external merge/,
  why:'external merge Disk: 47136kB: the server sorted parts, wrote them to temporary files (written=11799 pages) and merged them. In memory it needs 77,444 kB: more than on disk, because rows in memory carry extra bookkeeping.',
  q2:'Should you give it more memory?',opts:[['Try it for this query, and measure',1,'Yes, and the result may surprise you. With work_mem = 256MB the sort stays in memory (the plan below), and here it took longer: about 540 ms against 342 ms, the middle of five runs each. The temporary files never left the memory of the operating system, and sorting small parts is kind to the processor. On a server with little free memory or a distant disk it can be the other way round.'],['Yes, set 256 MB for the whole server',0,'Every sort and every dict in every connection may then use 256 MB or more. A busy server can run out of memory.'],['No, a spill is always harmless',0,'Not always. It writes and reads files, and that costs time when the disk is slow or busy.'],['Give more shared_buffers',0,'Those are for pages of tables. The memory of a sort is work_mem.']]},
 {id:'lossy',nm:'A map that got too big',sub:'lossy pages',sql:L.lossy.sql+'   -- with an index on tokens, work_mem = 4MB',text:L.lossy.text,after:L.lossy.after,
  intro:'A bitmap scan (lesson 4): the server first marks on a map where the matching rows are, then reads the marked pages in order.',
  q1:'Click the line that shows that the map did not fit into memory.',ans:/lossy=/,
  why:'exact=58618 lossy=99301. For 99,301 pages the server kept only the mark "something is here", not which rows. So it had to test every row of these pages again: Rows Removed by Index Recheck, 5,622,505.',
  q2:'What does more memory change?',opts:[['Fewer rows are tested; the pages stay the same',1,'Yes: with 64 MB all 157,919 pages are exact, and no row is tested in vain (the plan below). Both plans visit 158,757 pages.'],['Fewer pages are read',0,'Look at Buffers in both plans: 158,757 each. The marked pages are the same.'],['Nothing',0,'5.6 million rows no longer need the second test.'],['The index gets smaller',0,'The map is made for one query and thrown away. The index does not change.']]}];
let cur=0;const done={};
function pick(){$('lb-pick').innerHTML=X.map((x,i)=>'<button data-i="'+i+'" class="'+(i===cur?'on ':'')+(done[x.id]?'done':'')+'"><b>'+(i+1)+'. '+E(x.nm)+'</b><span>'+E(x.sub)+'</span></button>').join('');
  $('lb-score').textContent=Object.keys(done).length+' of '+X.length+' answered correctly.'}
function planHtml(t,cls){return '<div class="lb-plan'+(cls?' '+cls:'')+'">'+t.split('\n').map((l,i)=>'<div data-l="'+i+'">'+E(l||' ')+'</div>').join('')+'</div>'}
function show(i){cur=i;const x=X[i];pick();
  $('lb-card').innerHTML='<h3 style="margin-top:0">'+(i+1)+'. '+E(x.nm)+'</h3><p>'+E(x.intro)+'</p><div class="lb-sql">'+E(x.sql)+'</div>'+
   '<div class="lb-q">'+E(x.q1)+'</div>'+planHtml(x.text)+'<div id="lb-fb1"></div><p><button id="lb-show1">Show the answer</button></p><div id="lb-q2" hidden><div class="lb-q">'+E(x.q2)+'</div><div class="lb-opts">'+x.opts.map((o,k)=>'<button data-k="'+k+'">'+E(o[0])+'</button>').join('')+'</div><div id="lb-fb2"></div>'+(x.after?'<div id="lb-after" hidden><div class="lb-q">After the fix</div>'+planHtml(x.after,'static')+'</div>':'')+'</div>'+
   '<p style="margin-top:10px">'+(i<X.length-1?'<button id="lb-next">Next plan &#9654;</button>':'')+'</p>';
  const lines=[...$('lb-card').querySelectorAll('.lb-plan:not(.static) div')],good=lines.filter(d=>x.ans.test(d.textContent));
  const reveal=()=>{good.forEach(d=>d.classList.add('ans'));$('lb-fb1').innerHTML='<div class="lb-fb ok">'+E(x.why)+'</div>';$('lb-q2').hidden=false};
  lines.forEach(d=>d.addEventListener('click',()=>{lines.forEach(z=>z.classList.remove('ok','no'));
    if(good.includes(d)){d.classList.add('ok');reveal()}else{d.classList.add('no');$('lb-fb1').innerHTML='<div class="lb-fb no">Not this one. '+E(hint(d.textContent))+' Try again, or show the answer.</div>'}}));
  $('lb-show1').addEventListener('click',reveal);
  $('lb-card').querySelectorAll('.lb-opts button').forEach(b=>b.addEventListener('click',()=>{const o=x.opts[+b.dataset.k];b.classList.add(o[1]?'ok':'no');
    $('lb-fb2').innerHTML='<div class="lb-fb '+(o[1]?'ok':'no')+'">'+E(o[2])+'</div>';if(o[1]){done[x.id]=1;pick();const a=$('lb-after');if(a)a.hidden=false}}));
  const nx=$('lb-next');if(nx)nx.addEventListener('click',()=>{show(i+1);$('lb-card').scrollIntoView({block:'start'})})}
function hint(l){if(/Disabled/.test(l))return 'This step uses a method that was switched off.';if(/Index Searches/.test(l))return 'How many walks through the index were made.';if(/Buffers/.test(l))return 'This line counts pages: useful for size of work, not for where the estimate broke.';if(/I\/O Timings/.test(l))return 'Time spent waiting for reads and writes.';
  if(/Planning|Execution Time/.test(l))return 'Totals for the whole statement.';if(/Cond|Filter|Key/.test(l))return 'This line describes the condition or key of the node above it.';
  if(/rows=/.test(l)){const m=l.match(/rows=(\d+).*actual[^)]*rows=([\d.]+) loops=(\d+)/);if(m)return 'Here the planner expected '+F.f(+m[1])+' rows and got '+Number(m[2]).toLocaleString('en-US')+' per loop, over '+m[3]+' loop'+(m[3]==='1'?'':'s')+'.'}
  return 'Look at estimated against actual rows, loops, and the detail lines under each node.'}
$('lb-pick').addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(+b.dataset.i)});
show(0);
})();
