// The built page of lesson 11: every listing that a reader can copy is cut out of index.html, built and compared with the file that ran; the driver box follows NVIDIA's rules on all cases; steppers and choices leave no error.
// usage: node src/lesson11/check_lesson.mjs <folder for the listings, outside the repository>      (building and running them: see check_listings.sh)
import {createRequire} from 'module';import fs from 'fs';
const here=new URL('.',import.meta.url).pathname,puppeteer=createRequire(new URL('../../../../../../html_utils/package.json',import.meta.url))('puppeteer'),out=process.argv[2];
let bad=0;const ok=(c,w)=>{console.log((c?'ok   ':'FAIL ')+w);if(!c)bad++};
const b=await puppeteer.launch({headless:'shell',args:['--no-sandbox']}),p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(String(e)));await p.setViewport({width:1400,height:900});await p.goto('file://'+here+'../../index.html');
await p.click('#tabs button[data-t="t-read"]');await p.evaluate(()=>document.querySelectorAll('#t-read details').forEach(d=>d.open=true));
const pre=await p.$$eval('#t-read pre.cm-code',x=>x.map(e=>e.textContent));
for(const [f,k] of [['two_lines.cu','kernel two' ],['same_place.cu','two places: plain'],['in_text.py','_compile_kernel']]){const t=pre.find(x=>x.includes('import torch')?f==='in_text.py':x.includes('int main')&&x.includes(f==='two_lines.cu'?'kernel %s':'one place:'));ok(t&&t.trim()===fs.readFileSync(here+f,'utf8').trim(),f+' on the page is the file that ran');if(out&&t)fs.writeFileSync(out+'/'+f,t+'\n')}
const many=pre.find(x=>x.startsWith('nvcc -gencode'));ok(many,'the command for several cards');if(out&&many)fs.writeFileSync(out+'/several.sh',many+'\n');
const PG=[[[[12,0]],[12,0]],[[[7,5]],[7,5]],[[[9,0]],null],[[],[12,0]],[[[8,6],[12,0]],[12,0]]],CD=[[12,0],[9,0],[8,0],[8,9],[13,0]];let n=0,wrong=0;
for(let i=0;i<5;i++)for(let c=0;c<5;c++)for(let d=0;d<2;d++){const v=x=>x[0]*10+x[1],m=PG[i][0].some(x=>x[0]===CD[c][0]&&x[1]<=CD[c][1]),x=PG[i][1]&&v(PG[i][1])<=v(CD[c]),want=m?'code':!x?'none':d?'ptx':'old';n++;if((await p.evaluate((a,b,c)=>CMW_TAKE(a,b,c).k,i,c,d))!==want)wrong++}
ok(!wrong,n+' cases of the driver box');ok((await p.evaluate(()=>[0,1,2,3].map(i=>CMW_TAKE(i,0,0).k).join()))==='code,old,none,old','the four builds that ran (out/which.txt)');
for(const id of ['cm-ctl-p','cm-ctl-a'])for(let k=0;k<7;k++)await p.click('#'+id+'-f');
const t=await p.$eval('#t-read',e=>e.innerText);ok(!/NaN|undefined|@@/.test(t),'no NaN, undefined or unfilled mark');ok(!errs.length,'no script error '+errs);await b.close();process.exit(bad?1:0);
