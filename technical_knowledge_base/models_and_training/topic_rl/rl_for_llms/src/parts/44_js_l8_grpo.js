// ---- Lesson 8, section 4: one GRPO iteration, step by step (2026-12-31), the pair of section 3's 43_js_l8_rlhf.js and with its stage strip (L8strip).
// The stored batch as a table with one block per answer (tokens across), because the score and the advantage belong to the answer; every number is L8.gwalk (src/grpo_walk.py). ----
(function(){
const el=document.getElementById('l8-f10'),tb=document.getElementById('l8-f10t'),cap=document.getElementById('l8-f10c');
if(!el||!tb||!window.RD||!window.L8||!L8.gwalk||!window.L8strip)return;
const w=L8.gwalk,TAB='t-read',M=Math.max(...w.routes.map(r=>r.length)),mi=s=>String(s).replace('-','−'),f=(v,k)=>mi((+v).toFixed(k)),sg=(v,k)=>(v>0?'+':'')+f(v,k);
const st=document.createElement('style');st.textContent=
'#l8-f10t table{border-collapse:separate;border-spacing:0;width:100%;font-size:12px;font-variant-numeric:tabular-nums;margin:8px 0 0}'+
'#l8-f10t th,#l8-f10t td{padding:0 2px;text-align:right;border:0;white-space:nowrap;height:16px;line-height:16px;background:none}'+
'#l8-f10t th{font-weight:600}#l8-f10t .l{text-align:left;color:var(--mute);font-weight:500;padding-right:3px}#l8-f10t tr.a td,#l8-f10t tr.a th{border-top:2px solid var(--line);padding-top:4px}#l8-f10t tr.z td,#l8-f10t tr.z th{padding-bottom:4px}'+
'#l8-f10t .gtk{font:700 12.5px ui-monospace,Menlo,monospace}#l8-f10t .s{border-left:2px solid var(--line);text-align:center;vertical-align:middle;font-size:14px;font-weight:700;padding:0 4px}'+
'#l8-f10t .off{opacity:.3}#l8-f10t .now{background:color-mix(in srgb,var(--acc) 11%,transparent)}#l8-f10t .fl{color:var(--mute)}#l8-f10t .ac{color:var(--good);font-weight:600}#l8-f10t .bk{color:var(--bad);font-weight:600}'+
'#l8-f10t tr.gr td{border-top:2px solid var(--mute);text-align:left;padding:5px 3px;font-size:13px}';
document.head.appendChild(st);
const sub=['K = 4 answers','2 networks','once','2 steps','then repeat'];
// stage lit; parts filled (1 tokens, 2 stored, 3 advantage, 4 ratio, KL and push); part new at this step; gradient steps taken
const S=[{g:-1,f:0,n:0},{g:0,f:1,n:1},{g:1,f:2,n:2},{g:2,f:3,n:3},{g:3,f:4,n:4,k:0},{g:3,f:4,n:4,k:1},{g:3,f:4,n:4,k:2},{g:4,f:0,n:0}];
const caps=['One iteration of the loop; the table is the stored batch, still empty','Four answers to the same prompt, written by the current policy','Two log-probabilities per token, one score per answer; no critic\'s value','The group is its own baseline: one advantage per answer, shared by all its tokens','Before the first gradient step: every ratio is 1, every KL is 0','Before the second step: answer 3 is flat (clipped); the R it shares with answer 1 is pulled back','After the second step: half of the failures\' tokens are clipped too','The answers are gone; the new policy (success '+f(100*w.J[2],2)+'%, was '+f(100*w.J[0],2)+'%) writes the next group'];
function table(i){const s=S[i],k=s.k||0,hid=v=>'<span style="visibility:hidden" aria-hidden="true">'+v+'</span>',cl=(g,c)=>(c||'')+(s.n===g?' now':'');
  const push=(A,q,fl)=>fl?'<span class="fl">flat</span>':A>0?'<span class="ac">up</span>':'<span class="bk">'+(q>1.0001?'back':'down')+'</span>';
  let t='<table><tr><th class="l">answer</th><th colspan="'+M+'" style="text-align:center;font-weight:500;color:var(--mute)">its tokens, in order</th><th class="s'+(s.f<2?' off':'')+'" style="font-size:12px">score</th><th class="s'+(s.f<3?' off':'')+'" style="font-size:12px"><i>Â</i></th></tr>',o=0;
  w.routes.forEach((r,a)=>{const A=w.adv[a],lines=[[1,'<b style="color:var(--ink)">'+(a+1)+'</b>',j=>r[j],'gtk'],[2,'log π<sub>old</sub>',j=>f(w.logp[o+j],2)],[2,'log π<sub>ref</sub>',j=>f(w.ref[o+j],2)],[4,'ρ',j=>f(w.ratio[k][o+j],2)],[4,'KL',j=>f(w.kl[k][o+j],2)],[4,'push',j=>push(A,w.ratio[k][o+j],w.flat[k][o+j])]];
    lines.forEach(([g,lab,fn,c],q)=>{t+='<tr class="'+(q?q===lines.length-1?'z':'':'a')+'"><th class="l'+(g>1&&s.f<g?' off':'')+'" scope="row">'+lab+'</th>';
      for(let j=0;j<M;j++)t+=j<r.length?'<td class="'+cl(g,c)+'">'+(s.f>=g?fn(j):hid(fn(j)))+'</td>':'<td></td>';
      if(!q)t+='<td rowspan="'+lines.length+'" class="'+cl(2,'s')+'">'+(s.f>=2?w.score[a]:hid(w.score[a]))+'</td><td rowspan="'+lines.length+'" class="'+cl(3,'s')+'"><span class="'+(A>0?'ac':'bk')+'">'+(s.f>=3?sg(A,3):hid(sg(A,3)))+'</span></td>';
      t+='</tr>'});o+=r.length});
  const gr='group: mean '+f(w.mean,2)+', spread '+f(w.std,3)+'; <i>Â</i> = (score − mean) / spread';
  tb.innerHTML=t+'<tr class="gr"><td colspan="'+(M+3)+'" class="'+cl(3)+'">'+(s.f>=3?gr:hid(gr))+'</td></tr></table>'}
const an=RD.anim({tab:TAB,card:'l8-f10k',ctl:'l8-f10n',n:S.length,ms:9000,list:'sx-f10',label:'Step',draw:i=>{L8strip(el,sub,S[i].g,i===S.length-1,'GRPO');table(i);cap.textContent=caps[i]}});
RD.onResize(()=>an.redraw(),TAB);
})();
