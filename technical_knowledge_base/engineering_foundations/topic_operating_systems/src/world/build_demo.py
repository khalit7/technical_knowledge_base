"""Writes demo.html (not published): every shared drawing on the world's numbers, opened from disk."""
import json, os, re
import small_machine as M
HERE = os.path.dirname(os.path.realpath(__file__))
head = open(HERE + '/../../../../../.claude/skills/explainer-page/build/templates/01_head.html').read()
root = '\n'.join(re.findall(r'^:root\{.*\}$|^@media \(prefers-color-scheme:dark\)\{:root\{.*\}\}$', head, flags=re.M)); assert root.count(':root') == 2
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Operating systems world: drawing demo (not published)</title>
<style>
/*ROOT*/
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
.w{max-width:1380px;margin:0 auto;padding:28px 20px 56px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 20px;margin:16px 0;min-width:0}
.card h3{font-size:15px;line-height:1.35;margin:0 0 8px}.cap{font-size:13px;color:var(--mute);margin:8px 0 0;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:0 18px}.full{grid-column:1/-1}
@media (max-width:520px){.w{padding:18px 12px 40px}.card{padding:14px 12px}}
</style></head><body><div class="w">
<h1>Operating systems world: every shared drawing</h1>
<p class="cap">Not published. world_draw.js on the world's numbers. Checked by check_draw.mjs in light and dark, 390 to 1400 px. Written by build_demo.py.</p>
<div class="grid" id="demo"></div></div>
<script src="world_draw.js"></script>
<script>const H=/*H*/;</script>
<script>
(function(){
const D=OSW,box=document.getElementById('demo'),figs=[];
const h=t=>{const e=document.createElement('h2');e.className='full';e.textContent=t;box.appendChild(e)};
const add=(t,cap,kind,o,full)=>{const c=document.createElement('div');c.className='card'+(full?' full':'');c.innerHTML='<h3>'+t+'</h3><div class="fig" data-kind="'+kind+'"></div><p class="cap">'+cap+'</p>';box.appendChild(c);figs.push([c.querySelector('.fig'),kind,o])};
h('The six parts');
for(const l of[0,5,9,13,15,18,21])add('The strip, lesson '+l,D.place(l),'strip',{lesson:l},1);
add('The course map','Reading times and links are passed in by the page.','courseMap',{lesson:0,time:n=>n<2?'25 min':'',href:n=>n<3?'#l'+n:''},1);
h('Who has the CPU');
const c5=H.l5,sleep={notebook:[[7,12],[17,22]]};
add('First come, first served','','cpus',{runs:c5.fcfs,end:33});
add('Slices of 3 ms','','cpus',{runs:c5.rr,end:33});
add('The same, one row for each program','','cpus',{runs:c5.rr,by:'program',asleep:sleep},1);
add('Two CPUs','','cpus',{runs:c5.two,end:23});
add('The same as the first at 14 ms','The drawing keeps its size.','cpus',{runs:c5.rr,upTo:14,end:33});
add('EEVDF, weights 7, 2, 1','','cpus',{runs:H.l6});
add('Eight threads under a limit of two CPUs','','cpus',{runs:[{who:'trainer',start:0,end:25},{who:'trainer',start:100,end:115}],end:115,by:'program',asleep:{},note:'25 ms with 8 threads use up the 200 ms; then all wait for the next period.'});
h('Processes');
add('The job','','processes',{nodes:[{id:'t',name:'trainer',pid:11,state:'running',open:['0 input','1 screen','2 errors','3 pipe, reading']},{id:'a',name:'worker 0',pid:14,parent:'t',state:'sleeping',open:['0','1 screen','4 pipe, writing','closed: 3']},{id:'b',name:'worker 1',pid:16,parent:'t',state:'zombie',say:'ended with 0, nobody has asked yet'}],pipes:[['a','t','batches from worker 0 to the trainer']]});
add('An orphan','','processes',{nodes:[{id:'i',name:'init',pid:1,kind:'kernel'},{id:'h',name:'helper',pid:10,parent:'i',state:'sleeping',say:'its parent, worker 1, has ended'}]});
h('Program and kernel');
add('One print','','crossing',{who:'trainer',between:["builds the text 'hello'",'goes on'],calls:[{ask:'write(1, "hello\\n", 6)',does:'copies 6 bytes to the screen',back:'6'}]});
add('Open, read, close','','crossing',{who:'trainer',between:['wants a file','has number 3','has the bytes'],calls:[{ask:'openat("data.bin")',does:'finds the file, checks whether this user may read it',back:'3'},{ask:'read(3, ..., 4096)',does:'copies 4,096 bytes from its page cache into the program',back:'4096'},{ask:'close(3)',does:'forgets the number',back:'0'}]},1);
h('Pages and frames');
const m=H.mem;
add('The same address in three programs','','pages',{tables:m.tables,lit:{who:'trainer',page:1},address:134},1);
add('The same, for the evaluator','','pages',{tables:m.tables,lit:{who:'evaluator',page:1},address:134});
add('After the fork','','pages',{tables:m.fork[0].tables});
add('Worker 0 has written to page 1','','pages',{tables:m.fork[1].tables,copied:[0],lit:{who:'worker 0',page:1},address:134},1);
h('Memory');
add('Three bars, one scale','Invented numbers, only to show the drawing.','membar',{bars:[{name:'What the job counts as resident, added up',parts:[{text:'trainer',size:420,kind:'trainer'},{text:'worker 0',size:380,kind:'worker 0'},{text:'worker 1',size:375,kind:'worker 1'}]},{name:'What is really in use',limit:700,parts:[{text:'only the trainer',size:120,kind:'trainer'},{text:'only worker 0',size:60,kind:'worker 0'},{text:'only worker 1',size:55,kind:'worker 1'},{text:'shared',size:290,kind:'shared'},{text:'file copies (cached)',size:90,kind:'cache'},{text:'free',size:85,kind:'free'}]}]},1);
h('Two threads, one order of many');
const lost=[{t:0,text:'read the counter: 20',value:20},{t:1,text:'read the counter: 20',value:20},{t:0,text:'add 8: 28 (only in its own hands)',value:20},{t:0,text:'write 28',value:28},{t:1,text:'add 5: 25',value:28},{t:1,text:'write 25',value:25,bad:true}];
add('A lost addition','','threads',{who:['thread 1','thread 2'],middle:'counter',start:'20',rows:lost,lost:'25 instead of 33: the 8 is lost.'});
add('The same after 4 steps','','threads',{who:['thread 1','thread 2'],middle:'counter',start:'20',rows:lost,upTo:4});
add('Two locks in opposite order','','threads',{who:['step thread','saver thread'],middle:'locks held',start:'none',rows:[{t:0,text:'takes model',value:'model: step'},{t:1,text:'takes log',value:'model: step, log: saver'},{t:0,text:'wants log: sleeps',value:'model: step, log: saver',bad:true},{t:1,text:'wants model: sleeps',value:'model: step, log: saver',bad:true}],lost:'Each waits for what the other holds.'});
h('The way of a file');
const sh=(a,b,c)=>[{name:'the trainer',say:'its own memory',blocks:a},{name:'page cache',say:'the kernel\'s copies, in memory',names:b[0],blocks:b[1]},{name:'disk',say:'stays without power',names:c[0],blocks:c[1]}],nw=[1,2,3].map(i=>({t:'new '+i,kind:'new'})),od=[1,2,3].map(i=>({t:'old '+i,kind:'old'}));
add('Written, not kept','','fileway',{shelves:sh(nw,[['ckpt.tmp'],nw],[['ckpt'],od]),moves:['write','fsync']});
add('The power goes','','fileway',{shelves:sh(nw,[['ckpt'],nw],[['ckpt'],[{t:'new 1',kind:'new'},{t:'nothing',kind:'empty'},{t:'nothing',kind:'empty'}]]),cut:1});
h('Walls');
add('A container','','walls',{walls:[{name:'namespaces',say:'a private view: own process numbers, own files, own network'},{name:'cgroup',say:'at most 2 CPUs, 300 MB, 100 processes'},{name:'filter',say:'refuses some system calls'}],inside:{name:'code written by a model',say:'believes that it is alone'},tries:[{text:'read your keys',stopped:0},{text:'fill the memory',stopped:1},{text:'load a kernel module',stopped:2},{text:'use a hole in the kernel'}],note:'All containers share one kernel.'});
add('A virtual machine','','walls',{walls:[{name:'the host: its kernel and KVM',say:'Linux 6.8'},{name:'the guest: its own kernel',say:'Linux 6.12'}],inside:{name:'the same code'},tries:[{text:'use a hole in the guest\'s kernel',stopped:0}]});
const go=()=>figs.forEach(([el,k,o])=>D.draw(el,k,o));go();window.READY=Promise.resolve();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;go()}});
})();
</script></body></html>
'''
def data():
    R = lambda *a: M.share_cpu(M.WORK, *a)['runs']; e = M.fair('eevdf')['order']
    return dict(l5=dict(fcfs=R(), rr=R(3), two=R(3, 2)), l6=[dict(who=n, start=i * 14, end=i * 14 + 14) for i, n in enumerate(e)], mem=dict(tables=M.TABLES, fork=M.fork_story()['rows']))


open(HERE + '/demo.html', 'w').write(PAGE.replace('/*ROOT*/', root).replace('/*H*/', json.dumps(data(), separators=(',', ':'))))
