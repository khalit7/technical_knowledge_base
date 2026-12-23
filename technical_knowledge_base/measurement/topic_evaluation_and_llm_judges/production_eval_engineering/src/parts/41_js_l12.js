// ---- Lesson 12 (Reading tab): the figures. Data: window.L12 (40_js_l12_data.js, written by src/lesson12/make_data.py). ----
// Static SVG charts and one chart with week buttons, sized from their card's measured width; redrawn when the tab opens and on resize.
(function(){
const D=window.L12;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const PG=(pts,c,op)=>'<polygon points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" fill="'+c+'" fill-opacity="'+op+'"/>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const PHC={as_trained:'var(--c1)',reordered:'var(--c3)',capitalised:'var(--c4)'};
const PHN={as_trained:'as trained',reordered:'reordered',capitalised:'capitalised'};
const VC={pass:'var(--good)',fail:'var(--bad)',inconclusive:'var(--c5)'};
const mn=v=>(v<0?'\u2212':'')+Math.abs(v);
const pt=(v,d)=>{const s=(v*100).toFixed(d==null?1:d);return (v>0?'+':v<0?'\u2212':'')+s.replace('-','')};
const defs=[];const reg=f=>{defs.push(f);RD.onRender(f)};RD.onResize(()=>defs.forEach(f=>f()));

// 1. error analysis: failure modes by phrasing, and saturation
function eaTable(){const t=el('pr-ea-tab');if(!t||t.dataset.done||t.rows.length)return;t.dataset.done=1;
  t.innerHTML=D.ea.modes.map(m=>'<tr><td>'+esc(m.name)+'</td><td class="n">'+m.count+'</td><td class="n">'+m.by.capitalised+'</td></tr>').join('')}
function ea(){const f=el('pr-ea-fig');if(!f)return;eaTable();const w=W(f),M=D.ea.modes;
  const lw=Math.min(190,Math.max(120,w*0.36)),bx=lw+6,bw=w-bx-30,rh=21,top=22;
  const mx=Math.max(...M.map(m=>m.count));let b='';
  let lx=0;['as_trained','reordered','capitalised'].forEach(ph=>{b+=R(lx,4,11,11,PHC[ph])+T(lx+15,14,PHN[ph],{fs:12});lx+=PHN[ph].length*6.6+34});
  M.forEach((m,i)=>{const y=top+i*rh;b+=T(lw,y+14,m.name,{a:'end',fs:12});let x=bx;
    ['as_trained','reordered','capitalised'].forEach(ph=>{const v=m.by[ph],ww=bw*v/mx;b+=R(x,y+3,ww,rh-7,PHC[ph],{rx:2});x+=ww});
    b+=T(x+4,y+14,String(m.count),{fs:12,fill:'var(--mute)'})});
  // saturation
  const y0=top+M.length*rh+26,ch=150,cx=38,cw=w-cx-14,N=D.ea.n;
  const X=k=>cx+cw*(k-1)/(N-1),Y=v=>y0+ch-ch*v/8;
  b+=T(cx,y0-8,'modes met (of 8)',{fs:12,fill:'var(--mute)'});
  for(let v=0;v<=8;v+=2){b+=L(cx,Y(v),cx+cw,Y(v),'var(--line)',{d:'2 3'})+T(cx-5,Y(v)+4,String(v),{a:'end',fs:11,fill:'var(--mute)'})}
  [1,20,40,60,80,100,120].forEach(k=>b+=T(X(k),y0+ch+15,String(k),{a:'middle',fs:11,fill:'var(--mute)'}));
  b+=T(cx+cw,y0+ch+30,'traces read',{a:'end',fs:12,fill:'var(--mute)'});
  const B=D.ea.band;b+=PG(B.map((q,k)=>[X(k+1),Y(q[2])]).concat(B.map((q,k)=>[X(k+1),Y(q[0])]).reverse()),'var(--c2)',0.18);
  b+=PL(B.map((q,k)=>[X(k+1),Y(q[1])]),'var(--c2)',{sw:1.5,d:'4 3'});
  b+=PL(D.ea.this.map((v,k)=>[X(k+1),Y(v)]),'var(--acc)',{sw:2.2});
  const s=D.ea.saturation.this_order_all_modes_at;b+=C(X(s),Y(8),4,'var(--acc)')+T(X(s)+6,Y(8)+16,'all 8 at trace '+s,{fs:12,halo:1});
  put(f,w,y0+ch+36,b,'Failure modes by phrasing, and modes met against traces read')}
reg(ea);

// 3. the release gate: one week's checks as intervals against their margins (week buttons)
const NAME={'robin-sft':'robin-sft','robin-dpo':'robin-dpo','l10-seed1':'robin-dpo, retrained (seed 1)','l10-noref':'dpo-noref','robin-grpo':'robin-grpo','l11/seed1':'robin-grpo, retrained (seed 1)','l12/beta0-s400':'no-brake'};
let wk=5;
function gate(){const f=el('pr-gate-fig');if(!f)return;const g=D.gate,e=g.log.find(x=>x.week===wk);if(!e)return;
  const bar=el('pr-gate-wk');if(bar&&!bar.dataset.done){bar.dataset.done=1;bar.innerHTML=g.log.map(x=>'<button data-w="'+x.week+'"'+(x.week===wk?' class="on"':'')+'>Week '+x.week+'</button>').join('');
    bar.querySelectorAll('button').forEach(b=>b.onclick=()=>{wk=+b.dataset.w;bar.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));gate()})}
  const w=W(f),mR=g.policy.margin_rule,mJ=g.policy.margin_judge;
  const rows=[['word rule, as trained',e.rule.as_trained,mR.as_trained],['word rule, reordered',e.rule.reordered,mR.reordered]];
  if(e.judge)rows.push(['judge: reads well',e.judge,mJ]);
  rows.push(['aggregate (contrast)',e.aggregate,g.policy.margin_agg]);
  let lo=-0.15,hi=0.1;rows.forEach(r=>{lo=Math.min(lo,r[1].lo-0.02);hi=Math.max(hi,r[1].hi+0.02)});
  const lw=Math.min(170,w*0.34),x0=lw+8,x1=w-12,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo),rh=44,top=34;let b='';
  b+=T(lw,14,NAME[e.cand]+' against '+NAME[e.champ],{fs:12.5,w:600,a:'start'}).replace('x="'+r1(lw)+'"','x="0"');
  const H=top+rows.length*rh;
  b+=L(X(0),top-6,X(0),H,'var(--mute)',{sw:1.2});b+=T(X(0),H+14,'0',{a:'middle',fs:11,fill:'var(--mute)'});
  const tick=[];for(let v=Math.ceil(lo*10)/10;v<=hi;v+=0.1)tick.push(Math.round(v*10)/10);
  tick.forEach(v=>{if(Math.abs(v)>1e-9)b+=T(X(v),H+14,pt(v,0),{a:'middle',fs:11,fill:'var(--mute)'})});
  b+=T(x1,H+30,'candidate minus champion (points)',{a:'end',fs:11.5,fill:'var(--mute)'});
  rows.forEach((r,i)=>{const y=top+i*rh+18,v=r[1],c=VC[v.verdict];
    b+=T(lw,y+4,r[0],{a:'end',fs:12});
    b+=L(X(-r[2]),y-14,X(-r[2]),y+14,'var(--bad)',{sw:1.2,d:'3 3'})+T(X(-r[2]),y+25,'\u2212'+Math.round(r[2]*100),{a:'middle',fs:10,fill:'var(--bad)'});
    b+=L(X(v.lo),y,X(v.hi),y,c,{sw:3});b+=C(X(v.diff),y,5,c);
    const lab=pt(v.diff)+' ('+pt(v.lo)+' to '+pt(v.hi)+'): '+v.verdict;
    const lw2=lab.length*6.2,right=X(v.hi)+6+lw2<x1,left=X(v.lo)-6-lw2>0;b+=right||left?T(right?X(v.hi)+6:X(v.lo)-6,y-8,lab,{fs:11.5,a:right?'start':'end',fill:c,halo:1}):T(x1,y+16,lab,{fs:11,a:'end',fill:c,halo:1})});
  b+=T(x1,top-10,'dashed red: each check\u2019s margin',{a:'end',fs:11,fill:'var(--bad)'});
  put(f,w,H+36,b,'Week '+wk+': each check as an interval against its margin');
  const a=e.assert,bud=e.budget;
  el('pr-gate-txt').innerHTML='<b>Assertions</b> (at least 95% end by themselves): as trained '+(a.as_trained.ended*100).toFixed(1)+'%, reordered '+(a.reordered.ended*100).toFixed(1)+'% (champion '+(a.as_trained.champ_ended*100).toFixed(1)+'% and '+(a.reordered.champ_ended*100).toFixed(1)+'%): <span class="v-'+(a.as_trained.verdict==='pass'&&a.reordered.verdict==='pass'?'pass">pass':'fail">fail')+'</span>. <b>Budget</b>: '+bud.cand.toFixed(0)+' tokens per answer against '+bud.champ.toFixed(0)+' ('+bud.ratio.toFixed(2)+'&times;): <span class="v-'+bud.verdict+'">'+bud.verdict+'</span>. <b>Decision: <span class="v-'+e.decision+'">'+e.decision+'</span></b>; the aggregate alone would say <span class="v-'+e.aggregate.verdict+'">'+e.aggregate.verdict+'</span>.'}
reg(gate);

// 5. label lag: three signals on a log time axis, and the answers a window needs
function lag(){const f=el('pr-lag-fig');if(!f||!D.online.monitor)return;const w=W(f);let b='';
  const x0=16,x1=w-16,lg=Math.log10,X=m=>x0+(x1-x0)*(lg(m)-lg(1))/(lg(60*24*7)-lg(1));
  const y=52;b+=L(x0,y,x1,y,'var(--mute)',{sw:1.2});
  [[1,'1 min'],[60,'1 hour'],[1440,'1 day'],[10080,'1 week']].forEach(t=>{b+=L(X(t[0]),y-4,X(t[0]),y+4,'var(--mute)')+T(X(t[0]),y+18,t[1],{a:t[0]===1?'start':t[0]===10080?'end':'middle',fs:11,fill:'var(--mute)'})});
  const S=[[5,'judge grade','var(--c2)'],[1440,'person\u2019s rating','var(--c1)'],[4320,'user behaviour','var(--c4)']];
  S.forEach((s,i)=>{const xx=X(s[0]);const an=i===0?'start':'end';b+=C(xx,y,6,s[2])+L(xx,y-6,xx,y-(i===1?30:14),s[2])+T(i===0?xx-4:i===1?xx-6:xx+4,y-(i===1?34:18),s[1],{a:an,fs:12,fill:s[2],w:600})});
  b+=T(x0,y+44,'graded answers per window to see a 5-point drop',{fs:12,fill:'var(--mute)'});
  const M=D.online.monitor,mx=Math.max(M.as_trained.n_per_window_5pt,M.reordered.n_per_window_5pt),bw=x1-x0-230;
  [['as_trained',M.as_trained],['reordered',M.reordered]].forEach((r,i)=>{const yy=y+56+i*26;
    b+=T(x0+92,yy+13,PHN[r[0]],{a:'end',fs:12})+R(x0+98,yy,bw*r[1].n_per_window_5pt/mx,18,PHC[r[0]])+T(x0+104+bw*r[1].n_per_window_5pt/mx,yy+13,r[1].n_per_window_5pt.toLocaleString('en-GB')+' (p = '+r[1].p.toFixed(3)+')',{fs:12})});
  put(f,w,y+112,b,'Signal delays and answers needed per window')}
reg(lag);

// 6. who sees which answer: four small panels
function exp(){const f=el('pr-exp-fig');if(!f)return;const w=W(f),two=w>=520,pw=two?(w-12)/2:w,ph=150;let b='';
  const P=[['Shadow','B logged, never shown',[1,0],0],['Canary','1 in 10 served by B',[1,0.1],1],['A/B test','half the users get B',[1,0.5],1],['Interleaving','one list mixes A and B',[1,1],2]];
  P.forEach((p,i)=>{const ox=two?(i%2)*(pw+12):0,oy=two?Math.floor(i/2)*(ph+10):i*(ph+10);
    b+=R(ox,oy,pw,ph,'var(--soft)',{st:'var(--line)',rx:8});b+=T(ox+10,oy+18,p[0],{fs:13,w:600})+T(ox+10,oy+34,p[1],{fs:11.5,fill:'var(--mute)'});
    const ux=ox+22,uy=oy+92,rx=ox+pw*0.42,ax=ox+pw-74,ay=oy+62,by=oy+122;
    b+=C(ux,uy,10,'var(--c1)',{})+T(ux,uy+26,'users',{a:'middle',fs:11,fill:'var(--mute)'});
    b+=R(rx-16,uy-12,32,24,'var(--card)',{st:'var(--line)'})+T(rx,uy+4,'router',{a:'middle',fs:10.5});
    b+=R(ax-20,ay-12,40,24,'var(--card)',{st:'var(--c1)'})+T(ax,ay+4,'A',{a:'middle',fs:12,w:600});
    b+=R(ax-20,by-12,40,24,'var(--card)',{st:'var(--c4)'})+T(ax,by+4,'B',{a:'middle',fs:12,w:600});
    b+=L(ux+10,uy,rx-16,uy,'var(--mute)',{sw:1.4})+L(rx+16,uy,ax-20,ay,'var(--c1)',{sw:1.4})+L(rx+16,uy,ax-20,by,'var(--c4)',{sw:1.4,d:p[3]===0?'':''});
    // answers back
    const shownB=p[3]>0;b+=T(ax+24,ay+4,'shown',{fs:10.5,fill:'var(--c1)'});
    b+=T(ax+24,by+4,shownB?'shown':'logged',{fs:10.5,fill:shownB?'var(--c4)':'var(--mute)'});
    if(i===1)b+=T(rx+40,by-2,'10%',{fs:11,fill:'var(--c4)'});if(i===2)b+=T(rx+40,by-2,'50%',{fs:11,fill:'var(--c4)'});
    if(i===3)b+=T(rx+40,by-2,'merged list',{fs:11,fill:'var(--c4)'});});
  put(f,w,two?2*ph+10:4*ph+30,b,'Shadow, canary, A/B test and interleaving')}
reg(exp);

// 7. traffic drift: slice shares as widths, pass rates as heights
function drift(){const f=el('pr-drift-fig');if(!f||!D.online.drift)return;const w=W(f),d=D.online.drift;let b='';
  const ph=['as_trained','reordered','capitalised'],gap=18,cw=(w-gap-20)/2,H=170,top=26;
  [['last month',d.last,d.agg_last],['this week',d.this,d.agg_this]].forEach((m,j)=>{const ox=10+j*(cw+gap);let x=ox;
    b+=T(ox,16,m[0],{fs:12.5,w:600});b+=R(ox,top,cw,H,'var(--soft)',{st:'var(--line)',rx:2});
    ph.forEach(p=>{const ww=cw*m[1][p],hh=H*d.rates[p];b+=R(x,top+H-hh,ww,hh,PHC[p],{rx:0,op:0.85});
      if(ww>34)b+=T(x+ww/2,top+H-hh-4,d.rates[p].toFixed(p==='capitalised'?4:3),{a:'middle',fs:11,fill:PHC[p],halo:1});
      b+=T(x+ww/2,top+H+14,Math.round(m[1][p]*100)+'%',{a:'middle',fs:11,fill:'var(--mute)'});x+=ww});
    const ym=top+H-H*m[2];b+=L(ox,ym,ox+cw,ym,'var(--ink)',{sw:1.6,d:'5 3'})+T(ox+4,ym-5,'mean '+m[2].toFixed(3),{a:'start',fs:12,w:600,halo:1})});
  let lx=10;ph.forEach(p=>{b+=R(lx,top+H+24,11,11,PHC[p])+T(lx+15,top+H+34,PHN[p],{fs:11.5});lx+=PHN[p].length*6.4+30});
  put(f,w,top+H+42,b,'The same slice rates under two traffic mixes')}
reg(drift);

// 8. the loop
function loop(){const f=el('pr-loop-fig');if(!f)return;const w=W(f);let b='';
  const S=[['Error analysis','1'],['Golden set','2'],['Release gate','3, 4'],['Shadow, canary, A/B','6'],['Release','' ],['Online and drift','5, 7']];
  const n=S.length,bh=34,gapy=14,bw=Math.min(240,w-120),x=(w-bw)/2-20;
  S.forEach((s,i)=>{const y=8+i*(bh+gapy);b+=R(x,y,bw,bh,i===0?'var(--acc2)':'var(--soft)',{st:'var(--line)',rx:7})+T(x+bw/2,y+21,s[0],{a:'middle',fs:12.5,w:600});
    if(s[1])b+=T(x+bw+6,y+21,'\u00a7'+s[1],{fs:11,fill:'var(--mute)'});
    if(i<n-1)b+=L(x+bw/2,y+bh,x+bw/2,y+bh+gapy-2,'var(--mute)',{sw:1.4})+'<path d="M'+(x+bw/2-4)+' '+(y+bh+gapy-6)+'L'+(x+bw/2)+' '+(y+bh+gapy-1)+'L'+(x+bw/2+4)+' '+(y+bh+gapy-6)+'Z" fill="var(--mute)"/>'});
  const yb=8+(n-1)*(bh+gapy)+bh/2,yt=8+bh/2,xr=x-14;
  b+='<path d="M'+x+' '+yb+'H'+xr+'V'+yt+'H'+(x-3)+'" fill="none" stroke="var(--acc)" stroke-width="1.8"/>'+'<path d="M'+(x-8)+' '+(yt-4)+'L'+(x-2)+' '+yt+'L'+(x-8)+' '+(yt+4)+'Z" fill="var(--acc)"/>';
  b+='<text x="'+(xr-6)+'" y="'+((yt+yb)/2)+'" font-size="11.5" fill="var(--acc)" text-anchor="middle" transform="rotate(-90 '+(xr-6)+' '+((yt+yb)/2)+')">failures found later</text>';
  put(f,w,8+n*(bh+gapy),b,'The eval-driven development loop')}
reg(loop);

// 3. the release log table
function logTable(){const tb=el('pr-log');if(!tb||tb.dataset.done||tb.rows.length)return;tb.dataset.done=1;const g=D.gate;
  const M={pass:'\u2713',inconclusive:'?',fail:'\u2717'},v=(x)=>'<span class="v-'+x.verdict+'">'+pt(x.diff)+' '+M[x.verdict]+'</span>',td=(l,h,n)=>'<td'+(n?' class="n"':'')+' data-l="'+l+'">'+h+'</td>';
  const en=(a)=>'<span class="v-'+a.verdict+'">'+(a.ended*100).toFixed(1)+' '+M[a.verdict]+'</span>';
  tb.innerHTML=g.log.map(e=>'<tr>'+td('Week: candidate',e.week+': '+NAME[e.cand])+td('As trained',v(e.rule.as_trained),1)+td('Reordered',v(e.rule.reordered),1)
    +(e.judge?td('Judge: reads well',v(e.judge),1):'')
    +td('Ends by itself',en(e.assert.as_trained)+' / '+en(e.assert.reordered),1)
    +td('Tokens','<span class="v-'+e.budget.verdict+'">'+e.budget.ratio.toFixed(2)+' '+M[e.budget.verdict]+'</span>',1)+td('Gate','<span class="v-'+e.decision+'">'+e.decision+'</span>')+td('Aggregate (contrast)',v(e.aggregate),1)+'</tr>').join('')}
reg(logTable);

// 4. week 3: the gate on each answer draw
function noise(){const f=el('pr-noise-fig');if(!f)return;const e=D.gate.log.find(x=>x.week===3);if(!e||!e.draws_detail)return;const w=W(f);let b='';
  const rows=e.draws_detail.reordered.map((x,i)=>['draw '+(i+1),x]).concat([['all 4',e.rule.reordered]]);
  let lo=-0.15,hi=0.1;rows.forEach(r=>{lo=Math.min(lo,r[1].lo-0.01);hi=Math.max(hi,r[1].hi+0.01)});
  const x0=70,x1=w-14,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo),rh=34,top=14,H=top+rows.length*rh;
  b+=L(X(0),top-6,X(0),H,'var(--mute)',{sw:1.2})+L(X(-D.gate.policy.margin_rule.reordered),top-6,X(-D.gate.policy.margin_rule.reordered),H,'var(--bad)',{sw:1.2,d:'3 3'});
  [-0.1,-0.05,0,0.05].forEach(t=>{if(t>=lo&&t<=hi)b+=T(X(t),H+14,pt(t,0),{a:'middle',fs:11,fill:'var(--mute)'})});
  rows.forEach((r,i)=>{const y=top+i*rh+12,v=r[1],c=VC[v.verdict];b+=T(x0-8,y+4,r[0],{a:'end',fs:12,w:i===4?600:400});
    b+=L(X(v.lo),y,X(v.hi),y,c,{sw:3})+C(X(v.diff),y,5,c)+T(X(v.hi)+6<x1-80?X(v.hi)+6:X(v.lo)-6,y-7,v.verdict,{fs:11.5,fill:c,a:X(v.hi)+6<x1-80?'start':'end',halo:1})});
  b+=T(x1,H+30,'candidate minus champion (points)',{a:'end',fs:11.5,fill:'var(--mute)'});
  put(f,w,H+36,b,'Week 3 gate verdicts on four answer draws')}
reg(noise);

// closing: two rules side by side
function close(){const f=el('pr-close-fig');if(!f)return;const g=D.gate,w=W(f);let b='';const nar=w<560,rh=nar?50:40,top=30,cx=nar?w*0.44:w*0.36,cx2=nar?w*0.66:w*0.62;
  b+=T(cx,16,'aggregate gate',{a:'middle',fs:12,w:600})+T(cx2+33,16,"robin's gate",{a:'middle',fs:12,w:600});
  g.log.forEach((e,i)=>{const y=top+i*rh+18,why=e.decision==='pass'?'every check passes':e.decision==='inconclusive'?[e.rule.as_trained.verdict==='inconclusive'?'as trained':'',e.rule.reordered.verdict==='inconclusive'?'reordered':'',e.judge&&e.judge.verdict==='inconclusive'?'judge':''].filter(Boolean).join(', ')+' undecided':[(e.assert.as_trained.verdict==='fail'||e.assert.reordered.verdict==='fail')?'ending floor':'',e.judge&&e.judge.verdict==='fail'?'judge':'',e.budget.verdict==='fail'?'budget':''].filter(Boolean).join(' + ');
    b+=T(8,y+4,'Week '+e.week,{fs:12,w:600})+T(8,y+18,NAME[e.cand],{fs:11,fill:'var(--mute)'});
    b+=R(cx-44,y-10,88,22,'var(--soft)',{st:VC[e.aggregate.verdict],rx:5})+T(cx,y+5,e.aggregate.verdict+' '+pt(e.aggregate.diff),{a:'middle',fs:11.5,fill:VC[e.aggregate.verdict]});
    b+=R(cx2-10,y-10,86,22,'var(--soft)',{st:VC[e.decision],rx:5})+T(cx2+33,y+5,e.decision,{a:'middle',fs:11.5,fill:VC[e.decision],w:600});
    b+=nar?T(w-4,y+26,why,{a:'end',fs:10.5,fill:'var(--mute)'}):T(cx2+82,y+5,why,{fs:11,fill:'var(--mute)'})});
  put(f,w,top+g.log.length*rh+6,b,'Aggregate gate against robin\u2019s gate, week by week')}
reg(close);
window.L12F={reg,el,T,R,L,C,PL,PG,put,W,PHC,PHN,VC,pt,mn,r1,esc};
})();
