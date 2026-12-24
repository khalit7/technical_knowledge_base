// ---- the lesson's figures; all numbers from TED (50_js_te_data.js) ----
(function(){
const $=id=>document.getElementById(id);if(!$('te-prf')||!window.TED)return;
const D=TED,N=['kidney','drugs','alcohol','desmond'],f3=v=>(v+1e-9).toFixed(3),pc=v=>(100*v<.5?'0':(100*v).toFixed(0))+'%',draws=[],draw=f=>draws.push(f),all=()=>draws.forEach(f=>f());
const bars=(rows,o)=>'<div class="te-bars'+(o&&o.cls?' '+o.cls:'')+'">'+rows.map(r=>'<div'+(r.on?' class="on"':'')+'><span class="te-nm">'+r.n+'</span><span class="t"><i style="width:'+Math.max(0,100*r.v/(o&&o.max||1)).toFixed(1)+'%"></i></span><span class="v">'+r.s+'</span></div>').join('')+'</div>';
// section 1: before and after the training on pairs
$('te-prf').innerHTML=[['The first network',D.before],['After the pairs: MiniLM',D.after]].map(([k,l])=>'<div class="te-half"><div class="k">'+k+'</div>'+bars(l.map(([n,v])=>({n,v,s:f3(v),on:n==='twins'})))+'</div>').join('');
// the table of claims and abstracts
const heat=(T,o)=>{o=o||{};const share=o.share;return '<div class="te-ov"><table class="te-heat"><thead><tr><th></th>'+N.map(n=>'<th>'+n+'</th>').join('')+'</tr></thead><tbody>'+T.map((r,i)=>'<tr><th>'+N[i]+'</th>'+r.map((v,j)=>'<td class="'+(i===j?'me':'')+(o.hi&&i===3&&(j===1||j===3)?' hi':'')+'" style="background:color-mix(in srgb,var(--c5) '+Math.round(4+(share?52:75)*Math.max(0,v))+'%,var(--card))">'+(o.blank?'':share?pc(v):f3(v))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'};
$('te-tbf').innerHTML=heat(D.table);
// section 3: the temperature
(function(){const s=$('te-tau');let m='real';const go=()=>{const t=+Math.pow(10,-2+2*s.value/100).toPrecision(2),r=m==='real'?D.table[3]:[0,0,0,1],w=r.map(v=>Math.exp((v-Math.max(...r))/t)),z=w.reduce((a,b)=>a+b,0),p=w.map(v=>v/z);
  $('te-tauv').textContent=t<.1?t.toFixed(3).replace(/0$/,''):t.toFixed(2);
  $('te-taf').innerHTML=bars(N.map((n,i)=>({n,v:p[i],s:pc(p[i]),on:i===3})))+'<p class="te-res">Loss of the row: <b>'+f3(Math.max(0,-Math.log(Math.max(p[3],1e-300))))+'</b></p>'};
  s.oninput=go;RD.seg($('te-tauc'),x=>{m=x;go()});go()})();
// section 4: the step
(function(){const mem=[['weights','22.7 million'],['8 vectors','8 × 384 numbers'],['the layers\' results','167 MB'],['the table and its loss','16 cosines'],['gradient','22.7 million'],['AdamW\'s averages','2 per weight']];
  // 0 not there, 1 there, 2 made now, 3 thrown away now
  const S=[[1,0,0,0,0,1],[1,2,2,0,0,1],[1,1,1,2,0,1],[1,1,1,2,0,1],[1,1,3,1,2,1],[2,1,0,1,3,2],[1,1,0,1,0,1],[1,3,0,3,0,1]];
  const say=['Four claims and four abstracts, as text.','Eight texts in, eight vectors out.','Every claim with every abstract: cosines.','Each row as shares; the right ones are framed. Loss: <b>0.458</b>.','For each weight: which way does the loss fall?','A small move for every weight that has a gradient.','The same eight texts, encoded with the new weights. Loss: <b>0.028</b>.','Only the weights and the averages go into the next step.'];
  RD.anim({card:'te-st',ctl:'te-stk',n:8,ms:5600,list:'sx-test',label:'One training step',draw:i=>{const T=i<2?heat(D.table,{blank:1}).replace(/background:[^"]*/g,'background:var(--card)'):i===2?heat(D.table):i<6?heat(D.shares,{share:1}):i===6?heat(D.table2,{hi:1}):heat(D.table2,{blank:1}).replace(/background:[^"]*/g,'background:var(--card)');
    $('te-stf').innerHTML='<div class="te-say">'+say[i]+'</div>'+T+'<div class="te-mem">'+mem.map((x,k)=>'<div class="s'+S[i][k]+'"><b>'+x[0]+'</b><span>'+x[1]+'</span></div>').join('')+'</div>'}})})();
// gains with their ranges
const gains=(el,rows,o)=>{const W=RD.width(el),h=58,H=rows.length*h+44,l=26,r=20,X=v=>l+(W-l-r)*(v-o.lo)/(o.hi-o.lo);let s='';
  for(const v of o.ticks)s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="4" y2="'+(H-36)+'" stroke="'+(v===0?'var(--mute)':'var(--line)')+'"'+(v===0?' stroke-width="1.5"':'')+'/>'+RD.t(X(v),H-19,(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(2),{a:'middle',fill:'var(--mute)'});
  s+=RD.t(W-r,H-3,o.x||'gain in nDCG@10',{a:'end',fill:'var(--mute)'});
  rows.forEach(([n,[d,a,b]],i)=>{const y=i*h+20,c=a>0?'var(--good)':b<0?'var(--c2)':'var(--c5)';s+=RD.t(2,y,n,{fs:12.5,w:600})+'<line x1="'+X(a)+'" x2="'+X(b)+'" y1="'+(y+18)+'" y2="'+(y+18)+'" stroke="'+c+'" stroke-width="3"/><circle cx="'+X(d)+'" cy="'+(y+18)+'" r="6" fill="'+c+'"/>'});
  el.innerHTML='<div class="hl">'+RD.svg(W,H,s,'Gains with 95% ranges')+'</div>'};
(function(){let m='all';const go=()=>gains($('te-lkf'),[['abstract also used in training (196)',D.leak[m].touched],['abstract not used in training (104)',D.leak[m].free]],{lo:-.05,hi:.18,ticks:[-.05,0,.05,.1,.15]});
  RD.seg($('te-lkc'),x=>{m=x;go()});draw(go)})();
// section 6: more pairs
(function(){let m='new';const curve=el=>{const C=Object.entries(D.curve).map(([n,v])=>[+n,v[0],v[1]]),W=RD.width(el),H=Math.round(Math.min(360,Math.max(290,W*.66))),l=42,r=16,t=26,b=46,X=n=>l+(W-l-r)*n/2700,lo=.28,hi=.68,Y=v=>t+(H-t-b)*(1-(v-lo)/(hi-lo));let s='';
  for(const v of [.3,.4,.5,.6])s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-8,Y(v)+4,v.toFixed(1),{a:'end',fill:'var(--mute)'});
  for(const n of [0,1000,2000])s+=RD.t(X(n),H-b+20,n.toLocaleString('en-US'),{a:'middle',fill:'var(--mute)'});s+=RD.t((l+W-r)/2,H-6,'NFCorpus questions in training',{a:'middle',fill:'var(--mute)'})+RD.t(l-30,14,'nDCG@10',{fill:'var(--mute)'});
  [[1,'var(--good)','NFCorpus: trained on it'],[2,'var(--c2)','SciFact: never seen']].forEach(([k,c,n])=>{s+='<path d="'+C.map((p,i)=>(i?'L':'M')+X(p[0])+' '+Y(p[k])).join('')+'" fill="none" stroke="'+c+'" stroke-width="2.5"/>'+C.map(p=>'<circle cx="'+X(p[0])+'" cy="'+Y(p[k])+'" r="4.5" fill="'+c+'"/>').join('');const e=C[C.length-1];
    s+=RD.t(X(0)+8,Y(C[0][k])-9,f3(C[0][k]),{fs:12.5})+RD.t(X(e[0])+4,Y(e[k])-11,f3(e[k]),{a:'end',fs:13,w:700})+RD.t(X(1350),(k===1?Y(C[Math.min(3,C.length-1)][k])-24:Y(C[2][k])+26),n,{a:'middle',fs:13,w:600,fill:c})});
  el.innerHTML='<div class="hl">'+RD.svg(W,H,s,'Score on NFCorpus and on SciFact against the number of training questions')+'</div>'};
  const go=()=>{const el=$('te-cvf');if(m==='n')curve(el);else gains(el,[['fully trained: documents used in training',D.newdocs.full.trained],['fully trained: new documents',D.newdocs.full.new],['then averaged: documents used in training',D.newdocs.avg.trained],['then averaged: new documents',D.newdocs.avg.new]],{lo:-.05,hi:.12,ticks:[-.05,0,.05,.1]});
    $('te-cvt').textContent=m==='n'?'Means of five runs of 1,600 steps; at 0 stands MiniLM as it was. SciFact, never trained on, loses every time.':'Gain over MiniLM as it was, each half searched on its own. Points: means of five runs; lines: 95% ranges.'};
  RD.seg($('te-cvc'),x=>{m=x;go()});draw(go)})();
// section 7: which cells are seen
(function(){const show=m=>{const q=+m,c=9,g=1,S=32*(c+g);let s='';for(let i=0;i<32;i++)for(let j=0;j<32;j++){const on=Math.floor(i/q)===Math.floor(j/q);s+='<rect x="'+j*(c+g)+'" y="'+i*(c+g)+'" width="'+c+'" height="'+c+'" rx="1.5" fill="'+(i===j?'var(--good)':on?'color-mix(in srgb,var(--c5) 55%,var(--card))':'var(--soft)')+'"/>'}
  $('te-gdf').innerHTML='<svg viewBox="0 0 '+S+' '+S+'" style="width:100%;max-width:400px;height:auto;display:block;margin:0 auto" role="img" aria-label="'+(q===32?'All 1,024 cells':'Four blocks of 8 by 8')+' take part">'+s+'</svg><p class="te-res">Wrong answers for each claim: <b>'+(q-1)+'</b>. Loss of a real batch: <b>'+(q===32?'0.352':'0.103')+'</b></p>'};RD.seg($('te-gdc'),show);show('32')})();
// section 8: one more column each
(function(){const lab=N.map(n=>[n,0]).concat([['weight and kidney disease',1],['anti-obesity drugs',1],['wine drinking, mortality',1],['stomach banding trial',1]]);const show=m=>{const p=m==='4'?D.shares[2]:D.hard.shares;$('te-hdf').innerHTML=bars(lab.map(([n,h],i)=>({n:n,v:p[i]||0,s:i<p.length?pc(p[i]):'',on:i===2})).filter((x,i)=>i<p.length),{cls:'wide'})+'<p class="te-res">Loss of this row: <b>'+f3(-Math.log(p[2]))+'</b></p>'};RD.seg($('te-hdc'),show);show('4')})();
RD.onRender(all);RD.onResize(all);all();
})();
