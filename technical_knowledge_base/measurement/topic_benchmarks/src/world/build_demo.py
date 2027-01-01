"""Writes demo.html (not published): every shared drawing on the invented card, opened from disk."""
import json, os, re
HERE = os.path.dirname(os.path.realpath(__file__))
head = open(HERE + '/../../../../../.claude/skills/explainer-page/build/templates/01_head.html').read()
root = '\n'.join(re.findall(r'^:root\{.*\}$|^@media \(prefers-color-scheme:dark\)\{:root\{.*\}\}$', head, flags=re.M)); assert root.count(':root') == 2
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Benchmarks world: drawing demo (not published)</title>
<style>
/*ROOT*/
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
.w{max-width:1380px;margin:0 auto;padding:28px 20px 56px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 20px;margin:16px 0;min-width:0}
.card h3{font-size:15px;line-height:1.35;margin:0 0 8px}.cap{font-size:13px;color:var(--mute);margin:8px 0 0;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:0 18px}.full{grid-column:1/-1}
@media (max-width:520px){.w{padding:18px 12px 40px}.card{padding:14px 12px}}
</style></head><body><div class="w">
<h1>Benchmarks world: every shared drawing</h1>
<p class="cap">Not published. world_draw.js on the invented card. Checked by check_draw.mjs in light and dark, 390 to 1400 px. Written by build_demo.py.</p>
<div class="grid" id="demo"></div></div>
<script src="world_draw.js"></script><script src="card_data.js"></script>
<script>const H=/*H*/;</script>
<script>
(function(){
const D=BMW,C=BM_CARD,box=document.getElementById('demo'),figs=[];
const h=t=>{const e=document.createElement('h2');e.className='full';e.textContent=t;box.appendChild(e)};
const add=(t,cap,kind,o,full)=>{const c=document.createElement('div');c.className='card'+(full?' full':'');c.innerHTML='<h3>'+t+'</h3><div class="fig" data-kind="'+kind+'"></div><p class="cap">'+cap+'</p>';box.appendChild(c);figs.push([c.querySelector('.fig'),kind,o])};
h('The six parts');
for(const l of[0,5,9,13,16,19])add('The strip, lesson '+l,D.place(l),'strip',{lesson:l},1);
add('The course map','Reading times and links are passed in by the page.','courseMap',{lesson:0,time:n=>n<2?'25 min':'',href:n=>n<3?'#l'+n:''},1);
h('The release card');
add('The whole card','A click on a row opens its note.','card',{card:C},1);
add('One row marked, its note open','','card',{card:C,mark:9,open:9},1);
add('Every row crossed out and written again','Lesson 19.','card',{card:C,honest:'all'},1);
add('Three rows','','card',{card:C,rows:[2,9,11],honest:[2,9,11],head:false});
add('One row, as announced','','row',{card:C,row:12,upTo:1});
add('One row, with its question','','row',{card:C,row:14,upTo:2});
add('One row, written honestly','','row',{card:C,row:17});
add('A spare row','','row',{card:C,row:9,spare:true});
h('One item on its way');
const S=[{name:'Question',text:H.spin.q,by:'the benchmark'},{name:'Prompt',text:['Answer with one letter.']
.concat(Object.entries(H.spin.options).map(([k,v])=>k+') '+v)),by:'the program around the model',mono:1},{name:'Output',text:'The first filter lets 3/4 through, the second 1/4 of these. So the answer is (B).',by:'the model'},{name:'Extraction',text:'looks for "answer is (X)" and finds: B',by:'a rule'},{name:'Grade',text:'key B, answer B: 1 point',by:'the grader',kind:'good'}];
add('From question to grade','','itemway',{steps:S,tag:'Our own question'});
add('The same after three steps','','itemway',{steps:S,upTo:3,tag:'Our own question'});
add('Right answer, lost in the extraction','','itemway',{steps:[S[0],{name:'Output',text:'B, because 3/4 x 1/4 = 3/16.',by:'the model'},{name:'Extraction',text:'looks for "answer is (X)" and finds nothing',by:'a rule',kind:'bad'},{name:'Grade',text:'no answer found: 0 points',by:'the grader',kind:'bad'}],tag:'Our own question'});
h('A score on its scale');
add('Four options: the scale starts at 25%','','axis',{items:[{name:'Marram',v:93.4,lo:89.1,hi:96.1},{name:'Marram Mini',v:41.4,lo:34.8,hi:48.4,kind:'Marram'}],chance:25});
add('With people and a ceiling','Numbers only to show the drawing.','axis',{items:[{name:'Marram',v:66.4,lo:63.4,hi:69.3},{name:'Osier',v:61.5,lo:58.4,hi:64.5}],chance:5,human:78,ceiling:90},1);
add('Thirty problems','','axis',{items:H.aime,min:60});
h('The life of a benchmark');
const L={points:[{t:2020.7,v:44,name:'first best'},{t:2022,v:67},{t:2023.2,v:86,name:'two years later',below:true},{t:2024.5,v:91},{t:2026.9,v:93}],stages:[{from:2020,to:2021.5,name:'born hard'},{from:2021.5,to:2023.3,name:'learned'},{from:2023.3,to:2025,name:'full'},{from:2025,to:2027,name:'replaced'}],ceiling:96};
add('Born hard, learned, full, replaced','','life',L,1);add('The same after two stages','','life',Object.assign({upTo:2},L));
h('Grid puzzles');
for(const g of H.grids)add(g.id,g.rule,'grid',{pairs:g.pairs,test:[g.test[0],null],tag:'Our own puzzle'},1);
add('Solved','','grid',{pairs:H.grids[0].pairs.slice(0,1),test:H.grids[0].test,tag:'Our own puzzle'});
h('An agent and its world');
const R={before:[['order 118','paid, not sent'],['refund','none'],['address','Mill Lane 4']],after:[['order 118','paid, not sent'],['refund','none'],['address','Mill Lane 40']],steps:[{do:'looks up order 118',see:'paid, not sent, Mill Lane 4'},{do:'changes the address to Mill Lane 40',see:'saved'},{do:'asks to cancel the order',see:'error: the reason is missing'}],says:'Your order is cancelled and the money is on its way.',check:{text:'the order should be cancelled and paid back. It is not.',ok:false}};
add('The agent says done, the world says no','','agentrun',R,1);add('The same after two steps','','agentrun',Object.assign({},R,{upTo:2}));
const go=()=>figs.forEach(([el,k,o])=>D.draw(el,k,o));go();window.READY=Promise.resolve();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;go()}});
})();
</script></body></html>
'''
def data():
    Q = json.load(open(HERE + '/questions/own_questions.json')); N = json.load(open(HERE + '/numbers.json')); r = N['rows'][5]
    return dict(spin=Q['choice'][0], grids=N['questions']['grids'], aime=[dict(name=m, v=r['announced'][m], lo=r['range95'][m][0], hi=r['range95'][m][1]) for m in r['announced']])


open(HERE + '/demo.html', 'w').write(PAGE.replace('/*ROOT*/', root).replace('/*H*/', json.dumps(data(), separators=(',', ':'))))
