// The built page of lesson 12: the listings that a reader can copy are the files that ran; pieces of code are pieces of them; numbers by hand; the live box on all presets; steppers leave no error.
// usage: node src/lesson12/check_lesson.mjs [folder for the listings, outside the repository]      (building and running them: see check_listings.sh)
import {createRequire} from 'module';import fs from 'fs';
const here=new URL('.',import.meta.url).pathname,puppeteer=createRequire(new URL('../../../../../../html_utils/package.json',import.meta.url))('puppeteer'),out=process.argv[2];
let bad=0;const ok=(c,w)=>{console.log((c?'ok   ':'FAIL ')+w);if(!c)bad++};
const b=await puppeteer.launch({headless:'shell',args:['--no-sandbox']}),p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(String(e)));await p.setViewport({width:1400,height:900});await p.goto('file://'+here+'../../index.html');
await p.click('#tabs button[data-t="t-read"]');await p.evaluate(()=>document.querySelectorAll('#t-read details').forEach(d=>d.open=true));
const pre=await p.$$eval('#t-read pre.so-code',x=>x.map(e=>e.textContent)),F=['softmax_first.cu','softmax.cu','sum.cu','layernorm.cu','library.cu'],src=Object.fromEntries(F.map(f=>[f,fs.readFileSync(here+f,'utf8').trim()]));
for(const f of F){const t=pre.find(x=>x.trim()===src[f]);ok(t,f+' on the page is the file that ran');if(out&&t)fs.writeFileSync(out+'/'+f,t+'\n')}
const all=Object.values(src).join('\n');for(const x of pre.filter(x=>x.includes('__global__')&&!x.includes('int main')||x.includes('__device__')&&!x.includes('int main'))){const parts=x.replace(/^\/\/ WRONG.*\n/,'').trim().split('\n\n');ok(parts.every(q=>all.includes(q.trim())),'piece of code: '+x.trim().split('\n')[0].slice(0,60))}
let v=[2,5,11,4,1,9,8,17];const five=[v[5]];for(const d of [4,2,1]){v=v.map((q,i)=>q+v[i^d]);five.push(v[5])}ok(five.join()==='9,14,35,57'&&v.every(q=>q===57),'lane 5 by hand: '+five);
const w=await p.evaluate(()=>{const a=SO_WAY([1.0986,2.0794,1.3863,1.6094].map(Math.fround),0),z=SO_WAY([1.0986,2.0794,1.3863,1.6094].map(Math.fround),Math.fround(2.0794)),h=SO_WAY([100,2,3,4],0),q=SO_WAY([100,2,3,4],100);return [a.y,z.y,h.y.map(String),q.y]});
ok(w[0].every((x,i)=>Math.abs(x-[.15,.4,.2,.25][i])<1e-4)&&w[1].every((x,i)=>Math.abs(x-[.15,.4,.2,.25][i])<1e-4),'softmax by hand');ok(w[2].join()==='NaN,0,0,0'&&w[3][0]===1,'the row with a score of 100');
for(let i=0;i<5;i++){await p.click('#so-pre button[data-i="'+i+'"]');console.log('     '+await p.$eval('#so-say',e=>e.textContent))}
await p.$eval('#so-i0',e=>{e.value='abc';e.dispatchEvent(new Event('input'))});ok(/not a number/.test(await p.$eval('#so-say',e=>e.textContent)),'a word in place of a score');
for(let k=0;k<5;k++)await p.click('#so-ctl-x-f');
const t=await p.$eval('#t-read',e=>e.innerText);ok(!/NaN|undefined|@@/.test(t.replace(/isnan|NaN for/g,'')),'no NaN, undefined or unfilled mark');ok(!errs.length,'no script error '+errs);await b.close();process.exit(bad?1:0);
