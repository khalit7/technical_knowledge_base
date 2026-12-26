"""Writes demo.html (not published): every shared drawing on the world's numbers, opened from disk."""
import json, os, re
import by_hand
HERE = os.path.dirname(os.path.realpath(__file__))
head = open(HERE + '/../../../../../.claude/skills/explainer-page/build/templates/01_head.html').read()
root = '\n'.join(re.findall(r'^:root\{.*\}$|^@media \(prefers-color-scheme:dark\)\{:root\{.*\}\}$', head, flags=re.M)); assert root.count(':root') == 2
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Protocols world: drawing demo (not published)</title>
<style>
/*ROOT*/
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
.w{max-width:1380px;margin:0 auto;padding:28px 20px 56px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:28px 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow);padding:18px 20px;margin:16px 0;min-width:0}
.card h3{font-size:15px;line-height:1.35;margin:0 0 8px}.cap{font-size:13px;color:var(--mute);margin:8px 0 0;line-height:1.5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:0 18px}.full{grid-column:1/-1}
@media (max-width:520px){.w{padding:18px 12px 40px}.card{padding:14px 12px}}
</style></head><body><div class="w">
<h1>Protocols world: every shared drawing</h1>
<p class="cap">Not published. world_draw.js on the world's numbers. Checked by check_draw.mjs in light and dark, 390 to 1400 px. Written by build_demo.py.</p>
<div class="grid" id="demo"></div></div>
<script src="world_draw.js"></script>
<script>const H=/*H*/;</script>
<script>
(function(){
const D=NTW,box=document.getElementById('demo'),figs=[];
const h=t=>{const e=document.createElement('h2');e.className='full';e.textContent=t;box.appendChild(e)};
const add=(t,cap,kind,o,full)=>{const c=document.createElement('div');c.className='card'+(full?' full':'');c.innerHTML='<h3>'+t+'</h3><div class="fig" data-kind="'+kind+'"></div><p class="cap">'+cap+'</p>';box.appendChild(c);figs.push([c.querySelector('.fig'),kind,o])};
h('The seven parts');
for(const l of[0,7,9,14,15,18,22])add('The strip, lesson '+l,D.place(l),'strip',{lesson:l},1);
add('The course map','Reading times and links are passed in by the page.','courseMap',{lesson:0,time:n=>n<2?'25 min':'',href:n=>n<3?'#l'+n:''},1);
h('The computers');
add('All of them','','map',{show:Object.keys(D.WORLD)},1);
add('The way of the question','Lit: the path.','map',{path:['laptop','router','middle','front','app','model']},1);
add('Only the way there','','map',{show:['front'],path:['laptop','router','middle','front']});
add('The line is cut','','map',{show:['front','resolver'],path:['laptop','router'],lost:'middle'});
add('SSH through the jump host','','map',{show:['cluster'],path:['laptop','router','middle','jump','cluster']});
add('Without addresses','','map',{show:['front','login','calendar'],addresses:false,lit:['login'],say:{front:'wants to read the calendar',login:'asks you',calendar:'holds the data'}});
h('Messages, time runs down');
const L='laptop',F='front proxy';
const TRIP=[{from:0,to:1,at:0,text:'which address has chat.test?',kind:'name'},{from:1,to:0,at:40,text:'203.0.113.10',kind:'name'},{from:0,to:2,at:80,text:'hello (SYN)',kind:'connection'},{from:2,to:0,at:120,text:'hello, I hear you (SYN+ACK)',kind:'connection'},{from:0,to:2,at:160,text:'half of a key',kind:'key'},{from:2,to:0,at:200,text:'the other half, and who I am',kind:'key'},{from:0,to:2,at:240,text:'What colour is the sky?',kind:'question'},{from:2,to:0,at:480,text:'The',kind:'answer'}];
add('The whole trip','Four trips and 200 ms for the model.','ladder',{who:[L,'resolver',F],messages:TRIP,waits:[{who:2,from:280,to:480,text:'the model starts'}]});
add('The same, step 4 of 8','The drawing keeps its size.','ladder',{who:[L,'resolver',F],messages:TRIP,waits:[{who:2,from:280,to:480,text:'the model starts'}],upTo:4});
add('One packet lost','','ladder',{who:[L,F],messages:[{from:0,to:1,at:0,text:'SYN',kind:'connection'},{from:1,to:0,at:40,text:'SYN+ACK',kind:'connection'},{from:0,to:1,at:80,text:'the question',kind:'question',lost:true},{from:0,to:1,at:365,text:'the question, sent again',kind:'again'},{from:1,to:0,at:405,text:'ACK 138: I have it all',kind:'plain'}],waits:[{who:0,from:82,to:363,text:'no answer: wait',kind:'wait'}],note:'The wait of 285 ms is from the run stages/s02_tcp_lost.py.'});
add('The answer as events','Five word pieces, 50 ms apart.','ladder',{who:[L,F,'app','model'],scale:.8,messages:[{from:0,to:1,at:0,text:'question',kind:'question'},{from:1,to:2,at:40,took:1,text:'question',kind:'question'},{from:2,to:3,at:42,took:1,text:'question',kind:'question'}].concat(...H['word pieces'].map((p,i)=>[{from:3,to:2,at:240+50*i,took:1,text:p.trim(),kind:'answer'},{from:2,to:1,at:241+50*i,took:1,text:p.trim(),kind:'answer'},{from:1,to:0,at:242+50*i,text:p.trim(),kind:'answer'}]))},1);
h('One message inside another');
const R=H.request,ly=[{name:'IP',adds:20,say:'from 192.168.1.20 to 203.0.113.10',kind:'plain'},{name:'TCP',adds:32,say:'port 443, which byte this is, which byte I have',kind:'connection'},{name:'TLS',adds:22,say:'encrypted, and a proof that nobody changed it',kind:'key'}],ins={name:'HTTP',bytes:R.http,lines:R.text.split('\r\n')};
add('The question, opened','','envelopes',{layers:ly,inside:ins});add('What a router on the way can read','','envelopes',{layers:ly,inside:ins,open:2});
h('Where the time goes');
const P=H['whole trip'].parts,pp=[['name','name'],['connection','connection'],['key','key'],['question','question'],['model','model']].map(([k,t])=>({text:t,ms:P[k],kind:k}));
add('First question and second','','timebar',{bars:[{name:'first question',parts:pp},{name:'second question, connection open',parts:pp.slice(3)}]});
h('Bytes');
add('The question in protobuf','','bytes',{title:'25 bytes',fields:[{value:'0a',name:'field 1, text',bytes:1,kind:'connection'},{value:'17',name:'length: 23',bytes:1,kind:'key',lit:true},{value:'What colour is the sky?',name:'the question',bytes:23,kind:'question'}],note:'The numbers above the boxes count the bytes from 0.'});
add('The start of an IP packet','','bytes',{fields:[{value:'45',name:'version 4, 20 bytes long',bytes:1},{value:'00',name:'priority',bytes:1},{value:'00 bd',name:'size: 189',bytes:2},{value:'40',name:'hops left: 64',bytes:1,lit:true,kind:'bad'},{value:'c0 a8 01 14',name:'from 192.168.1.20',bytes:4,kind:'connection'},{value:'cb 00 71 0a',name:'to 203.0.113.10',bytes:4,kind:'question'}],numbers:false,note:'Some fields are left out.'});
const go=()=>figs.forEach(([el,k,o])=>D.draw(el,k,o));go();window.READY=Promise.resolve();let w=innerWidth;addEventListener('resize',()=>{if(innerWidth!==w){w=innerWidth;go()}});
})();
</script></body></html>
'''
open(HERE + '/demo.html', 'w').write(PAGE.replace('/*ROOT*/', root).replace('/*H*/', json.dumps(by_hand.facts(), separators=(',', ':'))))
