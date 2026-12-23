// ---- Lesson 5, section 7: one PPO iteration, step by step (2026-12-23). A strip with the loop's five stages, and the rollout buffer as a table that fills
// column by column; every number is PGL.walk (src/ppo_walk.py). ----
(function(){
const el=document.getElementById('pg-f8'),tb=document.getElementById('pg-f8t'),cap=document.getElementById('pg-f8c');
if(!el||!tb||!window.RD||!window.PGL||!PGL.walk)return;
const w=PGL.walk,N=w.cell.length,TAB='t-read',mi=s=>String(s).replace('-','−'),f=(v,k)=>mi((+v).toFixed(k)),sg=(v,k)=>(v>0?'+':'')+f(v,k);
const st=document.createElement('style');st.textContent=
'#pg-f8t table{border-collapse:separate;border-spacing:0;width:100%;font-size:12.5px;font-variant-numeric:tabular-nums;margin:8px 0 0}'+
'#pg-f8t th,#pg-f8t td{padding:5px 5px;text-align:right;border:0;border-bottom:1px solid var(--line);white-space:nowrap;height:19px}'+
'#pg-f8t th{font-weight:600;font-size:12px;background:none}#pg-f8t .g th{text-align:center;color:var(--mute);font-size:11.5px;font-weight:500}'+
'#pg-f8t .l{text-align:left}#pg-f8t .b{border-left:2px solid var(--line)}#pg-f8t .off{opacity:.3}#pg-f8t td.now,#pg-f8t th.now{background:color-mix(in srgb,var(--acc) 11%,transparent)}'+
'#pg-f8t tr.ep td{border-top:2px solid var(--mute)}#pg-f8t .fl{color:var(--mute)}#pg-f8t .ac{color:var(--good);font-weight:600}#pg-f8t .bk{color:var(--bad);font-weight:600}#pg-f8t .c{color:var(--mute)}#pg-f8t th:last-child{min-width:74px}';
document.head.appendChild(st);
const stages=['Play','Store','Judge','Learn','Discard'],sub=['current policy','one row a move','GAE, once','10 epochs','then repeat'];
//      stage lit, columns filled (1 played, 2 stored, 3 judged, 4 ratios), columns new at this step, gradient steps taken
const S=[{g:-1,f:0,n:0},{g:0,f:1,n:1},{g:1,f:2,n:2},{g:2,f:3,n:3},{g:3,f:4,n:4,k:0},{g:3,f:4,n:4,k:4},{g:3,f:4,n:4,k:10},{g:4,f:0,n:0}];
const caps=['One iteration of the loop; the table is the rollout buffer, still empty','Filled while playing: what the agent saw (true cell in grey, not stored), its move, the reward, done','Also saved while playing: the critic\'s value and the log-probability of the move made','Computed once, from the bottom row up; the thick line separates the two episodes','Before the first gradient step: every ratio is 1','After 4 gradient steps: flat = clipped, no gradient; row 6 is pushed the wrong way and pulls back','After 10 gradient steps: left-in-UD (rows 3 and 6) has come back from 1.30 to 1.25','The rows are gone; the new policy (J = '+f(w.J1,1)+', was '+f(w.J0,1)+') plays the next batch'];
function strip(i){const W=Math.min(RD.width(el),680),nr=W<460,gap=nr?9:20,bw=(W-4-gap*4)/5,y=6,h=nr?34:46,H=y+h+38;let b='';const s=S[i];
  stages.forEach((t,j)=>{const x=2+j*(bw+gap),on=s.g===j,cx=x+bw/2;
    b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+bw.toFixed(1)+'" height="'+h+'" rx="9" fill="'+(on?'var(--acc)':'var(--soft)')+'" stroke="'+(on?'var(--acc)':'var(--line)')+'"/>'+
      '<text x="'+cx.toFixed(1)+'" y="'+(nr?y+22:y+20)+'" text-anchor="middle" font-size="'+(nr?12:13.5)+'" font-weight="700" fill="'+(on?'var(--card)':'var(--ink)')+'">'+t+'</text>'+
      (nr?'':'<text x="'+cx.toFixed(1)+'" y="'+(y+36)+'" text-anchor="middle" font-size="11.5" fill="'+(on?'var(--card)':'var(--mute)')+'">'+sub[j]+'</text>');
    if(j<4){const a=x+bw+2,e=x+bw+gap-2,m=y+h/2;b+='<path d="M'+a.toFixed(1)+' '+m+'H'+(e-3).toFixed(1)+'M'+(e-5).toFixed(1)+' '+(m-4)+'L'+e.toFixed(1)+' '+m+'L'+(e-5).toFixed(1)+' '+(m+4)+'" fill="none" stroke="var(--mute)" stroke-width="1.6"/>'}});
  const xa=2+bw/2,xb=2+4*(bw+gap)+bw/2,yb=y+h+18,on=i===S.length-1,col=on?'var(--acc)':'var(--mute)';
  b+='<path d="M'+xb.toFixed(1)+' '+(y+h+2)+'V'+yb+'H'+xa.toFixed(1)+'V'+(y+h+5)+'M'+(xa-4).toFixed(1)+' '+(y+h+9)+'L'+xa.toFixed(1)+' '+(y+h+3)+'L'+(xa+4).toFixed(1)+' '+(y+h+9)+'" fill="none" stroke="'+col+'" stroke-width="'+(on?2.4:1.6)+'"/>'+
    '<text x="'+((xa+xb)/2).toFixed(1)+'" y="'+(yb+14)+'" text-anchor="middle" font-size="12" fill="'+col+'">next iteration, with the new policy</text>';
  el.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" role="img" aria-label="The PPO loop: play, store, judge, learn, discard, repeat" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>'}
function table(i){const s=S[i],c=(g,v,cls)=>'<td class="'+(cls||'')+(s.n===g?' now':'')+'">'+(s.f>=g?v:'<span style="visibility:hidden" aria-hidden="true">'+v+'</span>')+'</td>',h=(g,v,cls)=>'<th class="'+(cls||'')+(s.f<g?' off':'')+(s.n===g?' now':'')+'">'+v+'</th>';
  let t='<table><tr class="g"><th></th><th colspan="6" class="'+(s.f<1?'off':'')+'">stored while playing</th><th colspan="3" class="b'+(s.f<3?' off':'')+'">computed once</th><th colspan="2" class="b'+(s.f<4?' off':'')+'">every step</th></tr>'+
    '<tr><th class="l"></th>'+h(1,'<i>s</i>','l')+h(1,'<i>a</i>','l')+h(1,'<i>r</i>')+h(1,'done')+h(2,'<i>V</i>(<i>s</i>)')+h(2,'log π<sub>old</sub>')+h(3,'δ','b')+h(3,'<i>Â</i>')+h(3,'target')+h(4,'ratio','b')+h(4,'its push','l')+'</tr>';
  for(let j=0;j<N;j++){const k=s.k||0,q=w.ratio[k][j],fl=w.flat[k][j],A=w.adv[j],wrong=!fl&&A<0&&q>1.0001;
    t+='<tr'+(j&&w.done[j-1]?' class="ep"':'')+'><td class="l c">'+(j+1)+'</td>'+c(1,w.obs[j]+' <span class="c">'+w.cell[j]+'</span>','l')+c(1,w.act[j],'l')+c(1,sg(w.rew[j],0))+c(1,w.done[j])+c(2,f(w.val[j],1))+c(2,f(w.logp[j],2))+
      c(3,sg(w.delta[j],1),'b')+c(3,'<b>'+sg(A,1)+'</b>')+c(3,f(w.target[j],1))+c(4,f(q,2),'b')+c(4,fl?'<span class="fl">flat</span>':wrong?'<span class="bk">down, back</span>':A>0?'<span class="ac">up</span>':'<span class="bk">down</span>','l')+'</tr>'}
  tb.innerHTML=t+'</table>'}
const an=RD.anim({tab:TAB,card:'pg-f8k',ctl:'pg-f8n',n:S.length,ms:9000,list:'sx-f8',label:'Step',draw:i=>{strip(i);table(i);cap.textContent=caps[i]}});
RD.onResize(()=>an.redraw(),TAB);
})();
