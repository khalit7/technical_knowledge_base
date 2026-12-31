// ---- Lesson 8, section 3: one RLHF iteration with PPO, step by step (2026-12-23; the pattern of lesson 5's 42_js_l5_ppo.js). A strip with the loop's five
// stages, and the stored batch as a table, one row per token, that fills by groups of columns; every number is L8.walk (src/rlhf_walk.py). ----
(function(){
const el=document.getElementById('l8-f9'),tb=document.getElementById('l8-f9t'),cap=document.getElementById('l8-f9c');
if(!el||!tb||!window.RD||!window.L8||!L8.walk)return;
const w=L8.walk,N=w.tok.length,TAB='t-read',mi=s=>String(s).replace('-','−'),f=(v,k)=>mi((+v).toFixed(k)),sg=(v,k)=>(v>0?'+':'')+f(v,k);
const st=document.createElement('style');st.textContent=
'#l8-f9t table{border-collapse:separate;border-spacing:0;width:100%;font-size:12.5px;font-variant-numeric:tabular-nums;margin:8px 0 0}'+
'#l8-f9t th,#l8-f9t td{padding:5px 5px;text-align:right;border:0;border-bottom:1px solid var(--line);white-space:nowrap;height:19px}'+
'#l8-f9t th{font-weight:600;font-size:12px;background:none}#l8-f9t .g th{text-align:center;color:var(--mute);font-size:11.5px;font-weight:500}'+
'#l8-f9t .l{text-align:left}#l8-f9t .b{border-left:2px solid var(--line)}#l8-f9t .off{opacity:.3}#l8-f9t td.now,#l8-f9t th.now{background:color-mix(in srgb,var(--acc) 11%,transparent)}'+
'#l8-f9t tr.ep td{border-top:2px solid var(--mute)}#l8-f9t .fl{color:var(--mute)}#l8-f9t .ac{color:var(--good);font-weight:600}#l8-f9t .bk{color:var(--bad);font-weight:600}#l8-f9t .c{color:var(--mute)}#l8-f9t th:last-child{min-width:74px}';
document.head.appendChild(st);
const stages=['Write','Store','Judge','Learn','Discard'],sub=['current policy','4 networks','once','4 epochs','then repeat'];
//      stage lit, columns filled (1 written, 2 stored, 3 rewards, 4 advantages, 5 ratios), columns new at this step, gradient steps taken
const S=[{g:-1,f:0,n:0},{g:0,f:1,n:1},{g:1,f:2,n:2},{g:2,f:3,n:3},{g:2,f:4,n:4},{g:3,f:5,n:5,k:0},{g:3,f:5,n:5,k:4},{g:4,f:0,n:0}];
const caps=['One iteration of the loop; the table is the stored batch, still empty','Two answers written by the current policy, one row per token (the cell in grey is not stored)','One pass of each network over the finished answers; the score sits on each answer\'s last token','Rewards, computed now: a penalty or a small bonus on every token, plus the score on the last one','Advantage = the rewards from here to the end of the answer, minus V; the thick line separates the two answers','Before the first gradient step: every ratio is 1','After 4 gradient steps: flat = clipped, no gradient; rows 1 and 9 share one ratio and pull opposite ways','The rows are gone; the new policy (success '+f(100*w.success[1],1)+'%, was '+f(100*w.success[0],1)+'%) writes the next batch'];
window.L8strip=function(el,sub,g,back,name){const W=Math.min(RD.width(el),680),nr=W<460,gap=nr?9:20,bw=(W-4-gap*4)/5,y=6,h=nr?34:46,H=y+h+38;let b='';
  stages.forEach((t,j)=>{const x=2+j*(bw+gap),on=g===j,cx=x+bw/2;
    b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+bw.toFixed(1)+'" height="'+h+'" rx="9" fill="'+(on?'var(--acc)':'var(--soft)')+'" stroke="'+(on?'var(--acc)':'var(--line)')+'"/>'+
      '<text x="'+cx.toFixed(1)+'" y="'+(nr?y+22:y+20)+'" text-anchor="middle" font-size="'+(nr?12:13.5)+'" font-weight="700" fill="'+(on?'var(--card)':'var(--ink)')+'">'+t+'</text>'+
      (nr?'':'<text x="'+cx.toFixed(1)+'" y="'+(y+36)+'" text-anchor="middle" font-size="11.5" fill="'+(on?'var(--card)':'var(--mute)')+'">'+sub[j]+'</text>');
    if(j<4){const a=x+bw+2,e=x+bw+gap-2,m=y+h/2;b+='<path d="M'+a.toFixed(1)+' '+m+'H'+(e-3).toFixed(1)+'M'+(e-5).toFixed(1)+' '+(m-4)+'L'+e.toFixed(1)+' '+m+'L'+(e-5).toFixed(1)+' '+(m+4)+'" fill="none" stroke="var(--mute)" stroke-width="1.6"/>'}});
  const xa=2+bw/2,xb=2+4*(bw+gap)+bw/2,yb=y+h+18,on=back,col=on?'var(--acc)':'var(--mute)';
  b+='<path d="M'+xb.toFixed(1)+' '+(y+h+2)+'V'+yb+'H'+xa.toFixed(1)+'V'+(y+h+5)+'M'+(xa-4).toFixed(1)+' '+(y+h+9)+'L'+xa.toFixed(1)+' '+(y+h+3)+'L'+(xa+4).toFixed(1)+' '+(y+h+9)+'" fill="none" stroke="'+col+'" stroke-width="'+(on?2.4:1.6)+'"/>'+
    '<text x="'+((xa+xb)/2).toFixed(1)+'" y="'+(yb+14)+'" text-anchor="middle" font-size="12" fill="'+col+'">next iteration, with the new policy</text>';
  el.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" role="img" aria-label="The '+name+' loop: write, store, judge, learn, discard, repeat" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>'};
const strip=i=>L8strip(el,sub,S[i].g,i===S.length-1,'RLHF');
function table(i){const s=S[i],c=(g,v,cls)=>'<td class="'+(cls||'')+(s.n===g?' now':'')+'">'+(s.f>=g?v:'<span style="visibility:hidden" aria-hidden="true">'+v+'</span>')+'</td>',h=(g,v,cls)=>'<th class="'+(cls||'')+(s.f<g?' off':'')+(s.n===g?' now':'')+'">'+v+'</th>';
  let t='<table><tr class="g"><th></th><th class="'+(s.f<1?'off':'')+'">written</th><th colspan="4" class="'+(s.f<2?'off':'')+'">stored, one pass each</th><th colspan="3" class="b'+(s.f<3?' off':'')+'">computed once</th><th colspan="2" class="b'+(s.f<5?' off':'')+'">every step</th></tr>'+
    '<tr><th class="l"></th>'+h(1,'token','l')+h(2,'log π<sub>old</sub>')+h(2,'log π<sub>ref</sub>')+h(2,'<i>V</i>')+h(2,'score')+h(3,'<i>r</i>','b')+h(4,'<i>Â</i>')+h(4,'target')+h(5,'ρ','b')+h(5,'its push','l')+'</tr>';
  for(let j=0;j<N;j++){const k=s.k||0,q=w.ratio[k][j],fl=w.flat[k][j],A=w.adv[j],wrong=!fl&&A<0&&q>1.0001,last=j===w.n1-1||j===N-1;
    t+='<tr'+(j===w.n1?' class="ep"':'')+'><td class="l c">'+(j+1)+'</td>'+c(1,'<b>'+w.tok[j]+'</b> <span class="c">'+w.cell[j]+'</span>','l')+c(2,f(w.logp[j],2))+c(2,f(w.ref[j],2))+c(2,f(w.val[j],2))+c(2,last?'<b>'+w.score[j]+'</b>':'')+
      c(3,sg(w.rew[j],2),'b')+c(4,'<b>'+sg(A,2)+'</b>')+c(4,f(w.target[j],2))+c(5,f(q,2),'b')+c(5,fl?'<span class="fl">flat</span>':wrong?'<span class="bk">down, back</span>':A>0?'<span class="ac">up</span>':'<span class="bk">down</span>','l')+'</tr>'}
  tb.innerHTML=t+'</table>'}
const an=RD.anim({tab:TAB,card:'l8-f9k',ctl:'l8-f9n',n:S.length,ms:9000,list:'sx-f9',label:'Step',draw:i=>{strip(i);table(i);cap.textContent=caps[i]}});
RD.onResize(()=>an.redraw(),TAB);
})();
