"""Writes demo.html: the page below with the run records inlined, so that it opens from disk."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); run = lambda n: json.load(open(f'{HERE}/runs/{n}.json')); big = run('big')
KEYS = ['group.having', 'window.top_nulls', 'write.charge_twice', 'filter.more_than_10']
RUN = {'pages': big['sizes']['messages']['pages'], 'those': big['lesson 4']['those pages'], 'sessions': run('sessions'), 'recorded': {k: run('recorded')[k] for k in KEYS}}
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Databases world: drawing demo (not published)</title>
<style>
:root{--bg:#f4f5f7;--card:#fff;--ink:#1d2733;--mute:#5f6b7a;--line:#e1e4e9;--soft:#f0f2f5;--acc:#2a62a8;--acc2:#dde8f6;--good:#3f7f56;--bad:#c2703a;--dim:#d3d3d0;--hl:#fff3c4;--c1:#2f6fb5;--c2:#c2703a;--c3:#3f7f56;--c4:#8a5cb8;--c5:#b8983a;--c6:#3a9aa8;--shadow:0 1px 2px rgba(20,35,60,.06),0 8px 24px rgba(20,35,60,.07)}
@media (prefers-color-scheme:dark){:root{--bg:#121519;--card:#1a1e24;--ink:#e6e9ee;--mute:#9aa4b2;--line:#2c323b;--soft:#20252c;--acc:#7aaee8;--acc2:#1f334b;--good:#5fae7b;--bad:#e8915c;--dim:#3a3a3a;--hl:#4a4020;--c1:#6ea8e6;--c2:#e8915c;--c3:#5fae7b;--c4:#b48ce0;--c5:#d9bb5f;--c6:#5fc3d1;--shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.3);color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
.w{max-width:1380px;margin:0 auto;padding:28px 20px 56px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 20px;margin:16px 0;min-width:0}
.card h3{font-size:15px;line-height:1.35;margin:0 0 8px}.cap{font-size:13px;color:var(--mute);margin:8px 0 0;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:0 18px}.full{grid-column:1/-1}
@media (max-width:520px){.w{padding:18px 12px 40px}.card{padding:14px 12px}}
</style></head><body><div class="w">
<h1>Databases world: every shared drawing</h1>
<p class="cap">Not published. world_draw.js on the world's real numbers. Checked by check_draw.mjs in light and dark, 390 to 1400 px. Written by build_demo.py.</p>
<div class="grid" id="demo"></div></div>
<script src="small_data.js"></script><script src="world_draw.js"></script><script src="../parts/31_js_sql_a_engine.js"></script>
<script>const RUN=/*RUN*/;</script>
<script>
(function(){
const D=DBW,box=document.getElementById('demo'),figs=[];
const h=t=>{const e=document.createElement('h2');e.className='full';e.textContent=t;box.appendChild(e)};
const add=(t,cap,kind,o,full)=>{const c=document.createElement('div');c.className='card'+(full?' full':'');c.innerHTML='<h3>'+t+'</h3><div class="fig" data-kind="'+kind+'"></div><p class="cap">'+cap+'</p>';box.appendChild(c);figs.push([c.querySelector('.fig'),kind,o])};
h('The five parts');
for(const l of[0,5,9,12,17,18])add('The strip, lesson '+l,D.place(l),'strip',{lesson:l},1);
add('The course map','Reading times and links are passed in by the page.','courseMap',{lesson:0,time:n=>n<2?'25 min':'',href:n=>n<3?'#l'+n:''},1);
h('Tables');
add('All five small tables: users','','table',{name:'users'},1);add('models','','table',{name:'models'});add('credits','','table',{name:'credits',lit:[2]});add('chats','','table',{name:'chats'});
add('messages','Lit: the replies. The marked cell is the count that has not arrived.','table',{name:'messages',lit:[2,4,8],bad:[[8,'tokens']]},1);
add('Fewer columns','','table',{name:'messages',cols:['id','chat_id','tokens'],lit:[2,4,5,7],dim:[8]});
add('The wide table after a careless update','Emma lives in two cities.','table',{name:'everything',rows:D.small().tables.everything.rows.map(r=>r[5]==='Emma'&&r[0]<=4?r.map((v,i)=>i===6?'Hamburg':v):r),bad:[[6,'city']],good:[[1,'city'],[2,'city'],[3,'city'],[4,'city']],lit:[1,2,3,4,6]},1);
add('The wide table, one message deleted','And Lucia with it.','table',{name:'everything',cols:['message_id','user_name','city','model_name'],gone:[5]});
h('Pages');
add('One chat without an index','','pages',{total:RUN.pages,read:'all',label:'Without an index'});
add('One chat with an index','','pages',{total:RUN.pages,read:RUN.those,label:'With an index: the table'});
add('A small table','','pages',{total:12,read:[3,7],label:'12 pages'});
add('An index level','','pages',{total:97,read:[41],label:'The middle level of the index'});
h('Two sessions');
const N={first:'Request 1 costs 50',second:'Request 2 costs 30'};
for(const k of Object.keys(RUN.sessions))add(k,'Balance at the end: '+RUN.sessions[k]['balance at the end'],'timeline',{steps:RUN.sessions[k].steps,names:k==='deadlock'?{}:N});
add('The same, stopped at step 6','','timeline',{steps:RUN.sessions['lost update, READ COMMITTED'].steps,names:N,upTo:6,lit:6});
h('The live SQL box');
const sq=(t,cap,k,o)=>{const c=document.createElement('div');c.className='card';c.innerHTML='<h3>'+t+'</h3><div class="sql"></div><p class="cap">'+cap+'</p>';box.appendChild(c);return D.sqlBox(c.querySelector('.sql'),Object.assign({auto:true,sql:RUN.recorded[k].sql,pg:RUN.recorded[k].pg},o))};
const boxes=[sq('Same answer in both','','group.having'),sq('A difference','NULL first or last.','window.top_nulls'),sq('A script that writes','','write.charge_twice'),sq('An error, no recording','','filter.more_than_10',{sql:'SELECT id FROM message;\nSELECT 1 AS one;',pg:null})];
const go=()=>figs.forEach(([el,k,o])=>D.draw(el,k,o));go();window.READY=Promise.all(boxes);let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;go()}});
})();
</script></body></html>
'''
open(HERE + '/demo.html', 'w').write(PAGE.replace('/*RUN*/', json.dumps(RUN, separators=(',', ':')).replace('</', '<\\/')))
