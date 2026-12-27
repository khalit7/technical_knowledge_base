"""Writes demo.html (not published): every shared drawing on the world's numbers, opened from disk."""
import json, os, re
import by_hand
HERE = os.path.dirname(os.path.realpath(__file__))
head = open(HERE + '/../../../../../.claude/skills/explainer-page/build/templates/01_head.html').read()
root = '\n'.join(re.findall(r'^:root\{.*\}$|^@media \(prefers-color-scheme:dark\)\{:root\{.*\}\}$', head, flags=re.M)); assert root.count(':root') == 2
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CUDA world: drawing demo (not published)</title>
<style>
/*ROOT*/
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
.w{max-width:1380px;margin:0 auto;padding:28px 20px 56px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 20px;margin:16px 0;min-width:0}
.card h3{font-size:15px;line-height:1.35;margin:0 0 8px}.cap{font-size:13px;color:var(--mute);margin:8px 0 0;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:0 18px}.full{grid-column:1/-1}
@media (max-width:520px){.w{padding:18px 12px 40px}.card{padding:14px 12px}}
</style></head><body><div class="w">
<h1>CUDA world: every shared drawing</h1>
<p class="cap">Not published. world_draw.js on the world's numbers. Checked by check_draw.mjs in light and dark, 390 to 1400 px. Written by build_demo.py.</p>
<div class="grid" id="demo"></div></div>
<script src="world_draw.js"></script>
<script>const H=/*H*/,S=/*S*/;</script>
<script>
(function(){
const D=CUW,box=document.getElementById('demo'),figs=[];
const h=t=>{const e=document.createElement('h2');e.className='full';e.textContent=t;box.appendChild(e)};
const add=(t,cap,kind,o,full)=>{const c=document.createElement('div');c.className='card'+(full?' full':'');c.innerHTML='<h3>'+t+'</h3><div class="fig" data-kind="'+kind+'"></div><p class="cap">'+cap+'</p>';box.appendChild(c);figs.push([c.querySelector('.fig'),kind,o])};
h('The five parts');
for(const l of[0,6,12,18,21,24])add('The strip, lesson '+l,D.place(l),'strip',{lesson:l},1);
add('The course map','Reading times and links are passed in by the page.','courseMap',{lesson:0,time:n=>n<2?'31 min':'',href:n=>n<3?'#l'+n:''},1);
h('Thread blocks');
const L=H['launch over 10 numbers'];
add('Ten numbers, thread blocks of 4','Thread 2 of block 1. Two threads have no work.','blocks',{data:L.x,out:L.squares,block:4,thread:6});
add('A thread without work','','blocks',{data:L.x,out:L.squares,block:4,thread:11});
add('Rows and columns','3 rows, 6 columns, thread blocks of 2 x 4.','blocks',{data:[[0,1,2,3,4,5],[6,7,8,9,10,11],[12,13,14,15,16,17]],block:[2,4],thread:[1,5],title:'The number in a cell is its place in memory'});
add('One larger thread block','','blocks',{data:[...Array(43)].map((_,i)=>i),block:16,thread:42,note:'43 scores, one position of the GPT.'},1);
h('A warp over time');
const up=[1,1,0,1,0,1,1,0,0,1,1,0,1,0,0,1,1,0,1,1,0,0,1,0,1,1,0,1,0,1,0,1],A=l=>!!up[l],N=l=>!up[l];
add('An if with two arms','Lanes that are switched off wait.','warp',{steps:[{text:'read x',on:true,kind:'read'},{text:'x > 0?',on:true},{text:'first arm: multiply',on:A},{text:'first arm: add',on:A},{text:'second arm: y = 0',on:N,kind:'host'},{text:'write y',on:true,kind:'write'}]},1);
add('The same, step 4 of 6, narrow','The drawing keeps its size.','warp',{upTo:4,steps:[{text:'read x',on:true,kind:'read'},{text:'x > 0?',on:true},{text:'first arm: multiply',on:A},{text:'first arm: add',on:A},{text:'second arm: y = 0',on:N,kind:'host'},{text:'write y',on:true,kind:'write'}]});
add('Eight lanes for paper','','warp',{lanes:8,steps:[{text:'x > 0?',on:true},{text:'first arm',on:[0,2,3,5,6]},{text:'second arm',on:[1,4,7],kind:'host'}]});
h('The memories');
add('All','Sizes from the card, speeds from runs/.','memory',{},1);add('Three, one lit','','memory',{show:['shared','l2','device'],lit:'shared'});
h('The two limits');
add('Four kernels','','limits',{points:S.points});
add('Without points','','limits',{});
h('Who works when');
const Q=H['copy and calculate at once'],one=[],two=[];for(let b=0;b<3;b++){one.push({row:1,from:b*13,to:b*13+5,text:'copy '+(b+1),kind:'copy'},{row:2,from:b*13+5,to:b*13+13,text:'kernel '+(b+1),kind:'kernel'});two.push({row:1,from:b?5+(b-1)*8:0,to:b?10+(b-1)*8:5,text:'copy '+(b+1),kind:'copy'},{row:2,from:5+b*8,to:13+b*8,text:'kernel '+(b+1),kind:'kernel'})}
one.unshift({row:0,from:0,to:1,text:'six launches',kind:'host'},{row:0,from:1,to:39,text:'waits',kind:'wait'});
add('One stream','','timeline',{rows:['host','copy','kernel'],segments:one,unit:'µs',end:40});add('Two streams','','timeline',{rows:['copy','kernel'],segments:two.map(s=>({...s,row:s.row-1})),unit:'µs',end:40,marks:[{at:5,text:'the first batch has arrived'}]});
h('Time against the limit');
add('Softmax and matmul','','bars',{bars:S.bars});
h('Bytes and tiles');
const M=H['matmul in tiles'];
add('A matmul in tiles','','tiles',{rows:4,inner:7,cols:6,tile:[2,3],block:[1,0],A:M['A (4 x 7)'],B:M['B (7 x 6)'],C:M['result (4 x 6)']},1);
add('The same, narrow, one step','','tiles',{rows:4,inner:7,cols:6,tile:[2,3],block:[0,1],step:2});
const F=H['four bits'];
add('Eight weights in four bytes','','bytes',{title:'Two codes in a byte, the first in the lower half',fields:F['bytes in hex'].map((x,i)=>({value:x,name:'codes '+F.codes[2*i]+' and '+F.codes[2*i+1],bytes:1,kind:i%2?'copy':'calculate'}))});
const go=()=>figs.forEach(([el,k,o])=>D.draw(el,k,o));go();window.READY=Promise.resolve();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;go()}});
})();
</script></body></html>
'''
N = json.load(open(HERE + '/numbers.json')); T = lambda s, k: N['stages'][s]['times, µs'][k]
pts = [('square, 2^28 numbers', 's06_limits', 'square, 1 calculation per 8 bytes', 8 * 2**28, 2**28), ('1,024 calculations per number', 's06_limits', '1024 calculations per number', 8 * 2**28, 1024 * 2**28), ('matmul 4,096, plain', 's08_matmul', '4096 x 4096 x 4096, plain', 12 * 4096**2, 2 * 4096**3), ('matmul 4,096, cuBLAS', 's14_cublas', '4096 x 4096 x 4096, cuBLAS', 12 * 4096**2, 2 * 4096**3)]
bars = [('softmax, one thread per row', 's12_softmax', 'softmax, one thread per row, 2097152 rows'), ('softmax, one warp per row', 's12_softmax', 'softmax, one warp per row, 2097152 rows'), ('matmul 2,048, ours', 's14_cublas', '2048 x 2048 x 2048, ours, 8 x 8 per thread'), ('matmul 2,048, cuBLAS', 's14_cublas', '2048 x 2048 x 2048, cuBLAS')]
S = {'points': [dict(name=n, bytes=b, calculations=c, us=T(s, k)['median']) for n, s, k, b, c in pts], 'bars': [dict(name=n, us=T(s, k)['median'], limit=T(s, k)['limit']) for n, s, k in bars]}
open(HERE + '/demo.html', 'w').write(PAGE.replace('/*ROOT*/', root).replace('/*H*/', json.dumps(by_hand.facts(), separators=(',', ':'))).replace('/*S*/', json.dumps(S, separators=(',', ':'))))
