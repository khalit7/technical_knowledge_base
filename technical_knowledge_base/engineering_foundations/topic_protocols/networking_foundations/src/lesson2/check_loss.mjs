// node lesson2/check_loss.mjs: the live box against the runs in out/five.json
import fs from 'fs';import '../parts/45_js_cn_loss.js';
const F=JSON.parse(fs.readFileSync(new URL('./out/five.json',import.meta.url)));let bad=0,n=0,worst=0;
for(const [c,runs] of Object.entries(F)){const m=/(data|confirmation) (\d)/.exec(c),r=globalThis.CNL.run(m?{kind:m[1]==='data'?'data':'conf',k:+m[2]}:{});
  for(const x of runs){const sent=x.rows.filter(q=>q.frm==='laptop'&&q.data).slice(5),d=sent.length?sent[0].t-(r.again??-999):0,ok=(sent.length>0)===(r.again!==null)&&sent.length<2&&(!sent.length||(Math.abs(d)<=10&&sent[0].seq===(r.packet-1)*1000+1));n++;worst=Math.max(worst,Math.abs(d));if(!ok){bad++;console.log('DIFFERS',c,sent.map(q=>[q.t,q.seq]),r.again,r.packet)}}
  console.log(c.padEnd(16),'computed',r.again,'packet',r.packet,'recorded',runs.map(x=>x.rows.filter(q=>q.frm==='laptop'&&q.data).slice(5).map(q=>q.t).join('+')||'none').join(', '))}
console.log(n,'runs,',bad,'differ; largest distance',worst.toFixed(1),'ms');process.exit(bad?1:0)
