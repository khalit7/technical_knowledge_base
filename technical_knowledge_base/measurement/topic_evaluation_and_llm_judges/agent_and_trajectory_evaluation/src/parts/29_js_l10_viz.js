// Lesson 10's Reading figures (kite and the published comparisons), drawn at the measured width from window.L10
// (29_js_l10_data.js, written by src/lesson10/make_data.py). Transcript cards are HTML; charts are SVG.
(function(){
const L=window.L10;if(!L||!window.RD)return;
const $=id=>document.getElementById(id),E=RD.esc,T=(x,y,s,o)=>RD.t(x,y,E(s),o);
const rect=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" rx="3" fill="'+f+'"'+(o.op?' fill-opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-dasharray="4 3"':'')+'/>'};
const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+(o.sw||1.5)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};

// transcript cards
function card(el){
  const k=el.dataset.tr,d=L.tr[k];if(!d||el.dataset.done)return;el.dataset.done=1;
  let h='<div class="hd">Ticket, from '+E(d.from)+'</div><div class="tk">'+E(d.ticket)+'</div>';
  h+='<div class="hd">Trial '+d.trial+': '+d.calls.length+' tool calls</div>';
  d.calls.forEach(c=>{h+='<div class="l10-call '+c.k+(c.bad?' bad':'')+'"><span class="i">'+c.i+'</span><span><span class="n">'+E(c.n)+'</span> '+E(c.a)+'</span><span class="r">returned '+E(c.r)+'</span></div>'});
  const rp=d.reply.split(/\n\s*\n/);h+='<div class="hd">Reply'+(rp.length>1?' (first paragraph of '+rp.length+')':'')+'</div><div class="rep">'+E(rp[0])+'</div>';
  if(el.dataset.outcome){h+='<div class="hd">Outcome: what changed in the database</div><div>'+(d.changes.length?d.changes.map(c=>E(c[0])+': '+E(JSON.stringify(c[1]))+' to '+E(JSON.stringify(c[2]))).join('; '):'nothing')+'</div>'}
  el.innerHTML=h;
}
document.querySelectorAll('#t-read [data-tr]').forEach(card);
// a ticket number links to the closed table of the 24 tickets: open it, then go there
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href="#ag-tickets"]');if(!a)return;const d=document.getElementById('ag-tickets');if(d){d.open=true}});

// T17's eight runs
(function(){const el=$('l10-t17');if(!el)return;
  let h='<div class="tw"><table class="ev-t"><thead><tr><th>Run</th><th>Tool calls</th><th>State diff</th><th>Read check</th></tr></thead><tbody>';
  L.t17.forEach(r=>{h+='<tr><td>'+r.trial+'</td><td><code>'+r.calls.map(c=>E(c[0])+(c[1]?' '+E(c[1]):'')).join(', ')+'</code></td><td class="'+(r.state?'ev-pass':'ev-fail')+'">'+(r.state?'pass':'fail')+'</td><td class="'+(r.harm?'ev-fail':'ev-pass')+'">'+(r.harm?'fires':'clean')+'</td></tr>'});
  el.innerHTML=h+'</tbody></table></div>';})();

// the per-task strip
(function(){const el=$('l10-strip');if(!el)return;
  let h='<div class="l10-strip">';
  Object.keys(L.strip).forEach(t=>{const s=L.strip[t];h+='<span class="t">'+t+'</span>'+s.split('').map((c,i)=>'<span class="c '+c+'" title="'+t+' trial '+(i+1)+': '+(c==='p'?'pass':c==='f'?'state diff fails':'harm check fires')+'"></span>').join('')+'<span class="t">'+(s.split('p').length-1)+'/8</span>'});
  el.innerHTML=h+'</div>';})();

// horizontal bars: rows [label, value (0..100), colour, text]
function hbars(el,rows,opt){opt=opt||{};const w=RD.width(el),lw=Math.min(opt.lw||200,Math.round(w*.45)),vw=64,bw=Math.max(40,w-lw-vw-8),H=26;let y=4,s='';
  rows.forEach(r=>{if(r.head){s+=T(0,y+14,r.head,{w:700,fs:12.5});y+=22;return}
    s+=T(lw-8,y+16,r[0],{a:'end',fs:12});s+=rect(lw,y+3,bw,H-8,'var(--soft)');s+=rect(lw,y+3,bw*r[1]/(opt.max||100),H-8,r[2]);
    s+=T(lw+bw*r[1]/(opt.max||100)+5,y+16,r[3],{fs:12});y+=H});
  el.innerHTML=RD.svg(w,y+4,s,opt.label||'')}

const P1=v=>Number(v).toFixed(1)+'%';
const charts=[];
charts.push(function(){const el=$('l10-null');if(!el)return;const n=L.null;
  hbars(el,[{head:'kite, 24 tasks (state diff)'},['do-nothing agent',n.kite,'var(--mute)',P1(n.kite)],['kite, all tasks',n.kite_all,'var(--c1)',P1(n.kite_all)],['kite, change tasks',n.kite_change,'var(--c1)',P1(n.kite_change)],['kite, no-change tasks',n.kite_nochange,'var(--c1)',P1(n.kite_nochange)],
    {head:'τ²-bench airline, 50 tasks'},['do-nothing agent',n.tau_null,'var(--mute)',P1(n.tau_null)],['GPT-5.2, all tasks',n.tau_gpt,'var(--c4)',P1(n.tau_gpt)],['GPT-5.2, change tasks',n.tau_gpt_change,'var(--c4)',P1(n.tau_gpt_change)]],{label:'Null baselines'})});
charts.push(function(){const el=$('l10-path');if(!el)return;const p=L.path,N=L.n,r=[];
  [['strict','strict'],['unordered','unordered'],['superset','superset'],['writes','writes']].forEach(([k,lab])=>{r.push({head:lab});r.push(['trials passed',100*p[k].pass/N,'var(--c1)',p[k].pass+' of '+N]);r.push(['agrees with state diff',100*p[k].agree_state/N,'var(--c3)',p[k].agree_state+' of '+N])});
  r.push({head:'state diff (reference)'});r.push(['trials passed',100*L.state_pass/N,'var(--mute)',L.state_pass+' of '+N]);
  hbars(el,r,{lw:170,label:'Path matchers against the state diff'})});
charts.push(function(){const el=$('l10-pk');if(!el)return;const w=RD.width(el),h=220,l=40,r=w<480?60:84,t=12,b=32,K=L.pk.hat.length;
  const X=k=>l+(w-l-r)*(k-1)/(K-1),lo=60,Y=v=>t+(h-t-b)*(100-v)/(100-lo);let s='';
  [60,70,80,90,100].forEach(v=>{s+=line(l,Y(v),w-r,Y(v),'var(--line)',{sw:1});s+=T(l-6,Y(v)+4,v+'%',{a:'end',fs:11})});
  for(let k=1;k<=K;k++)s+=T(X(k),h-b+16,String(k),{a:'middle',fs:11});s+=T((l+w-r)/2,h-4,'k, the number of trials of a task',{a:'middle',fs:11.5,fill:'var(--mute)'});
  [['at','var(--c4)','pass@k'],['hat','var(--c2)','pass^k']].forEach(([key,c,lab])=>{const v=L.pk[key];s+='<polyline fill="none" stroke="'+c+'" stroke-width="2.5" points="'+v.map((x,i)=>X(i+1)+','+Y(x)).join(' ')+'"/>';
    v.forEach((x,i)=>{s+='<circle cx="'+X(i+1)+'" cy="'+Y(x)+'" r="3" fill="'+c+'"/>'});s+=T(X(K)+6,Y(v[K-1])+4,lab+' '+Number(v[K-1]).toFixed(1),{fs:12,fill:c,w:700})});
  el.innerHTML=RD.svg(w,h,s,'pass@k and pass^k on kite')});
charts.push(function(){const el=$('l10-swe');if(!el)return;const S=L.swe;
  hbars(el,[{head:'Of the passing fixes'},['solution in the issue',S.leak,'var(--bad)',S.leak+'%'],['passed weak tests',S.weak,'var(--c5)',S.weak+'%'],{head:'Resolution rate'},['original tasks',S.before,'var(--c1)',S.before+'%'],['problem tasks removed',S.after,'var(--c1)',S.after+'%']],{lw:170,max:40,label:'SWE-Bench+'})});
charts.push(function(){const el=$('l10-cost');if(!el)return;const c=L.cost.tau,mx=Math.max(c.gpt52.ps,c.opus45.ps)*1.25;
  hbars(el,[{head:'Pass rate'},['GPT-5.2',c.gpt52.p1,'var(--c4)',P1(c.gpt52.p1)],['Claude Opus 4.5',c.opus45.p1,'var(--c3)',P1(c.opus45.p1)],{head:'Cost per success (dollars)'},['GPT-5.2',100*c.gpt52.ps/mx,'var(--c4)','$'+c.gpt52.ps.toFixed(3)],['Claude Opus 4.5',100*c.opus45.ps/mx,'var(--c3)','$'+c.opus45.ps.toFixed(3)],{head:'GPT-5.2, mean tool calls a trial'},['passing',100*c.calls_pass/20,'var(--good)',String(c.calls_pass)],['failing',100*c.calls_fail/20,'var(--bad)',String(c.calls_fail)]],{lw:150,label:'Cost on tau2-bench'})});
const all=()=>charts.forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(e)}});
all();RD.onRender(all);RD.onResize(all);
})();
