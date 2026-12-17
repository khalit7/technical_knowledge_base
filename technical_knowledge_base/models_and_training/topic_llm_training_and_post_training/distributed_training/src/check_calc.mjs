// Compare the page's JS (the Layout calculator core) with recompute.json, and the Advanced tab's figures for Llama 3 8B and
// the ZeRO paper's 7.5B model with the same file. Run from src/: node check_calc.mjs
import fs from 'fs';
const R=JSON.parse(fs.readFileSync('recompute.json','utf8'));
globalThis.window=globalThis;globalThis.document={getElementById:()=>null};
eval(fs.readFileSync('parts/32_js_calc_core.js','utf8'));
let bad=0;const close=(a,b,tag)=>{const ok=Math.abs(a-b)<=1e-6*Math.max(1,Math.abs(b));if(!ok){bad++;console.log('MISMATCH',tag,a,b)}};
for(const [k,p] of Object.entries(window.LAY.PRESETS)){const j=window.LAY.layout(p),py=R.presets[k];
  for(const f of ['N','states','A','total','tokens','t_comp'])close(j[f],py[f],k+'.'+f);
  for(const a of ['DP','TP','CP','PP','EP']){close(j.comm[a],py.comm[a],k+'.comm.'+a);close(j.t[a],py.t[a],k+'.t.'+a);if(j.link[a]!==py.link[a]){bad++;console.log('LINK',k,a)}}}
console.log(bad?bad+' mismatches':'calculator matches: '+Object.keys(window.LAY.PRESETS).length+' presets');
// the Advanced tab's numbers, as printed on the built page
const adv=fs.readFileSync('parts/30_tab_adv_a.html','utf8'),M=R.reading.mem,C=R.reading.ckpt,S=R.anim.sent,H=R.reading.dp_hide;
const f1=x=>x.toFixed(1),f0=x=>Math.round(x).toLocaleString('en-GB');
const want=[[f1(M.w)+' GB','bf16 weights'],[f1(M.o)+' GB','master and moments'],[f1(M.w+M.g+M.o)+' GB','model states'],[f1(M.acts)+' GB','one 8K sequence'],
  ['About '+f0(M.w+M.g+M.o+M.acts)+' GB','total'],[f1(S.DP)+' GB','DP all-reduce'],[f1(S['ZeRO-3'])+' GB','ZeRO-3 sent'],[f1(S.HSDP_ib)+' GB','HSDP across'],
  ...R.reading.zero_n64.map(x=>[x.toFixed(x<10?2:1)+' GB','ZeRO Table 1']),['about '+f0(C.store_all)+' GB','stored'],[f1(C.full)+' GB','full recomputation'],
  [f0(H.I)+' FLOPs per byte','F/B'],['about '+f0(Math.round(H.dp_tokens/100)*100),'hiding threshold']];
for(const [s,tag] of want){if(s&&!adv.includes(s)){bad++;console.log('NOT ON PAGE',tag,JSON.stringify(s))}}
console.log(bad?bad+' mismatches':'Advanced numbers match recompute.json');
process.exit(bad?1:0);
