"""Writes demo.html (not published): every shared drawing on the world's real numbers, opened from disk."""
import json, os
import by_hand
HERE = os.path.dirname(os.path.realpath(__file__))
N = json.load(open(HERE + '/numbers.json'))
import re
head = open(HERE + '/../../../../../.claude/skills/explainer-page/build/templates/01_head.html').read()
root = '\n'.join(re.findall(r'^:root\{.*\}$|^@media \(prefers-color-scheme:dark\)\{:root\{.*\}\}$', head, flags=re.M))      # the page template's own variables
assert root.count(':root') == 2
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PyTorch world: drawing demo (not published)</title>
<style>
/*ROOT*/
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
.w{max-width:1380px;margin:0 auto;padding:28px 20px 56px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 20px;margin:16px 0;min-width:0}
.card h3{font-size:15px;line-height:1.35;margin:0 0 8px}.cap{font-size:13px;color:var(--mute);margin:8px 0 0;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:0 18px}.full{grid-column:1/-1}
@media (max-width:520px){.w{padding:18px 12px 40px}.card{padding:14px 12px}}
</style></head><body><div class="w">
<h1>PyTorch world: every shared drawing</h1>
<p class="cap">Not published. world_draw.js on the world's real numbers. Checked by check_draw.mjs in light and dark, 390 to 1400 px. Written by build_demo.py.</p>
<div class="grid" id="demo"></div></div>
<script src="world_draw.js"></script>
<script>const H=/*H*/;</script>
<script>
(function(){
const D=PTW,box=document.getElementById('demo'),figs=[],L=['e','h','s'];
const h=t=>{const e=document.createElement('h2');e.className='full';e.textContent=t;box.appendChild(e)};
const add=(t,cap,kind,o,full)=>{const c=document.createElement('div');c.className='card'+(full?' full':'');c.innerHTML='<h3>'+t+'</h3><div class="fig" data-kind="'+kind+'"></div><p class="cap">'+cap+'</p>';box.appendChild(c);figs.push([c.querySelector('.fig'),kind,o])};
h('The five parts');
for(const l of[0,9,14,18,21,25])add('The strip, lesson '+l,D.place(l),'strip',{lesson:l},1);
add('The course map','Reading times and links are passed in by the page.','courseMap',{lesson:0,time:n=>n<2?'25 min':'',href:n=>n<3?'#l'+n:''},1);
h('A tensor as a grid');
add('x, the characters as numbers','','grid',{data:H.x,title:'x, shape (2, 4)',rows:['window 0','window 1'],lit:[[0,1]]});
add('The table of scores','','grid',{data:H.table,title:'table, shape (3, 3)',rows:L,cols:L,rowName:'the character now',colName:'the next one',lit:[[0,null]],digits:3,note:"Lit: the row that belongs to 'e'."});
add('The slopes','','grid',{data:H['slopes, decimal'],title:'slopes of the table',rows:L,cols:L,good:[[0,0],[0,2],[1,0],[2,0]],digits:4,note:'Green: below zero, so a step makes the score larger.'});
add('Probabilities as fractions','','grid',{data:H.probabilities,rows:L,cols:L,bad:[[0,0]]});
add('Three levels: scores of the whole batch','','grid',{data:H.x.map(w=>w.map(c=>H.table[c])),names:['window 0','window 1'],title:'scores',rows:['0','1','2','3'],cols:L,digits:2,lit:[[0,1,null],[0,2,null]],note:'scores, shape (2, 4, 3): one row of the table for each character.'},1);
add('Too wide for the page','The middle is left out.','grid',{data:[...Array(20)].map((_,r)=>[...Array(43)].map((_,c)=>(r*43+c)%97)),title:'the top of a 43 x 43 table',maxRows:6,rows:[...Array(20).keys()]},1);
h('The same tensor as a row of bytes');
add('grid','','bytes',{data:H.grid.values.flat(),shape:[2,3],strides:[3,1],title:'grid',lit:[5]});
add('grid.transpose(0, 1)','The same bytes, read in another order.','bytes',{data:H.grid.values.flat(),shape:[3,2],strides:[1,3],title:'grid.transpose(0, 1)',lit:[5]});
add('One column of it','','bytes',{data:H.grid.values.flat(),shape:[2],strides:[3],title:'grid[:, 0]',lit:[0,3]});
h('Broadcasting');
const E=[1,2,3,4,5,6,7,8];for(const u of[0,1,2])add('Step '+u,'','broadcast',{a:E,b:E,aName:'guess',bName:'truth',upTo:u,lit:'diagonal'});
add('Wanted: a row added to a column','','broadcast',{a:[10,20,30],b:[1,2],op:'+'});
h('Operations, values and slopes');
const O=H['one position alone, e then h'],G={nodes:[{id:'w',text:'score',value:O.score,slope:O['slope of the score'],at:[0,0],kind:'param'},{id:'m',text:'exp',value:O.exp,slope:O['slope of the exp'],at:[1,0]},{id:'r',text:'other two',value:O['exp of the other two'],at:[1,1],kind:'data'},{id:'s',text:'share',value:O.share,slope:O['slope of the share'],at:[2,0]},{id:'l',text:'-ln',value:O.loss,slope:1,at:[3,0],kind:'loss'}],edges:[['w','m'],['m','s'],['r','s'],['s','l']]};
add('Forward',"One guess: the row of 'e', and 'h' came.",'graph',Object.assign({},G));add('Backward','','graph',Object.assign({back:true,lit:['w']},G));
h('Lanes of time');
const P=[{from:0,to:1,label:'forward',kind:'call'},{from:1,to:2,label:'backward',kind:'call'},{from:2,to:3,label:'step',kind:'call'}],Q=[{from:.6,to:4,label:'forward'},{from:4,to:9,label:'backward'},{from:9,to:10,label:'step'}];
add('A timer that does not wait','Invented times: a drawing, not a measurement.','lanes',{lanes:[{name:'Python',bars:P},{name:'GPU',bars:Q}],links:[[0,.4,1,.6]],marks:[{at:3,label:'the clock stops here'}],end:10,unit:'ms'});
add('One that waits','','lanes',{lanes:[{name:'Python',bars:P.concat({from:3,to:10,label:'waits for the GPU',kind:'wait'})},{name:'GPU',bars:Q}],marks:[{at:10,label:'the clock stops here'}],end:10,unit:'ms'});
add('Two ranks, one skipped call','','lanes',{lanes:[{name:'rank 0',bars:[{from:0,to:2,label:'call 0',kind:'call'},{from:2.2,to:4.2,label:'call 1',kind:'call'},{from:4.4,to:10,label:'call 2: waits for rank 1',kind:'wait'}]},{name:'rank 1',bars:[{from:0,to:2,label:'call 0',kind:'call'},{from:2.2,to:4.2,label:'call 2',kind:'bad'},{from:4.4,to:10,label:'goes on with other work',kind:'other'}]}],marks:[{at:10,label:'timeout'}]});
h('Memory by kind');
const p=12.16;
add('The small GPT','Worked out from 3,186,944 numbers of 4 bytes; what backward needs is not in it.','memory',{digits:1,bars:[{name:'only the model',parts:[{kind:'parameters',value:p}]},{name:'while training, without what backward keeps',parts:[{kind:'parameters',value:p},{kind:'slopes',value:p},{kind:'optimiser',value:2*p}]}]});
add('With a limit','Invented sizes: a drawing, not a measurement.','memory',{unit:'GiB',bars:[{name:'one step',parts:[{kind:'parameters',value:6},{kind:'slopes',value:6},{kind:'optimiser',value:12},{kind:'kept for backward',value:14},{kind:'other',value:1}]}],limit:{value:32,label:'what the card has'}});
const go=()=>figs.forEach(([el,k,o])=>D.draw(el,k,o));go();window.READY=Promise.resolve();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;go()}});
})();
</script></body></html>
'''
open(HERE + '/demo.html', 'w').write(PAGE.replace('/*ROOT*/', root).replace('/*H*/', json.dumps(N['by_hand'], separators=(',', ':'))))
