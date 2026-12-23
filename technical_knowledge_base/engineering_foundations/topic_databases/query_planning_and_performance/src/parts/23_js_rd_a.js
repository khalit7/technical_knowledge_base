// ---- Reading tab: static visuals drawn from QPD (measured data) ----
(function(){
const Q=window.QPD,E=RD.esc,$=id=>document.getElementById(id);
const f=(x,d)=>Number(x).toLocaleString('en-GB',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const ms=x=>x>=100?f(x):x>=10?f(x,1):x>=1?f(x,2):f(x,3);
window.QPF={f,ms};
// bars: rows [{nm,v,lab,c,hl}], log scale optional
function bars(el,rows,o){o=o||{};QPG.hbars(el,[{rows:rows.map(r=>({label:r.nm,v:r.v,txt:r.lab,col:r.c,hl:r.hl}))}],{log:o.log,label:o.label||''})}
window.QPB=bars;
// 1. MCV list against the truth, or the tokens histogram
function mcv(m){const el=$('rd-mcv'),cap=$('rd-mcv-cap');
  if(m==='country'){const c=Q.stats.country,tr={};c.actual.forEach(a=>tr[a.country]=a.n/1e5);
    el.innerHTML='<div class="hmleg"><span><i style="display:inline-block;width:10px;height:10px;background:var(--c1);margin-right:4px"></i>stored in pg_stats (sample of 30,000 rows)</span><span><i style="display:inline-block;width:10px;height:10px;background:var(--c3);margin-right:4px"></i>true share (all 100,000 rows)</span></div>'+
      '<div class="bars">'+c.mcv.map((k,i)=>{const a=c.mcf[i],b=tr[k],mx=c.mcf[0]*1.08;return '<div class="row"><span class="nm">'+k+'</span><span class="track" style="height:16px"><span class="fill" style="width:'+(100*a/mx).toFixed(1)+'%;background:var(--c1);bottom:50%"></span><span class="fill" style="width:'+(100*b/mx).toFixed(1)+'%;background:var(--c3);top:50%"></span></span><span class="val">'+(100*a).toFixed(2)+'%</span></div>'}).join('')+'</div>';
    cap.textContent='All 20 countries fit in the MCV list (target 100), so every equality estimate on country uses a stored frequency. The sample gets the shares right to within about one percentage point: US stored at '+(100*c.mcf[0]).toFixed(2)+'%, truly '+(100*tr.US).toFixed(2)+'%.';
  }else{const h=Q.stats.tokens_hist,W=RD.width(el),H=70,lo=h[0],hi=h[h.length-1],x=v=>8+(W-16)*(v-lo)/(hi-lo);let b='';
    for(let i=0;i<h.length-1;i++){const x0=x(h[i]),x1=x(h[i+1]);b+='<rect x="'+x0.toFixed(1)+'" y="14" width="'+Math.max(.6,x1-x0-.4).toFixed(1)+'" height="34" fill="'+(i%2?'var(--c1)':'var(--c6)')+'" opacity=".75"><title>'+h[i]+' to '+h[i+1]+' tokens</title></rect>'}
    [lo,200,500,1000,hi].forEach(v=>{b+=RD.t(x(v),62,f(v),{a:v===lo?'start':v===hi?'end':'middle',fs:10.5,fill:'var(--mute)'})});
    b+=RD.t(8,10,'messages.tokens: 100 buckets, each holding the same number of rows',{fs:11,fill:'var(--mute)'});
    el.innerHTML='<div class="rd-svg">'+RD.svg(W,H,b,'histogram buckets')+'</div>';
    cap.textContent='The '+h.length+' stored bounds of messages.tokens (after its '+Q.stats.tokens_mcv_n+' most common values are set aside). Each bucket holds the same share of rows, so buckets are narrow where values are dense (short user messages, 10 to 200 tokens) and wide where they are rare (long replies). An estimate for tokens < 200 counts whole buckets and interpolates inside the one containing 200.'}}
RD.seg($('rd-mcv-seg'),mcv);RD.onRender(()=>mcv(($('rd-mcv-seg').querySelector('.on')||{}).dataset.m||'country'));RD.onResize(()=>mcv(($('rd-mcv-seg').querySelector('.on')||{}).dataset.m||'country'));
// 2. statistics target table
$('rd-target').innerHTML=Q.stats.target.map(r=>'<tr><td class="num">'+f(r.target)+'</td><td class="num">'+f(r.sample_rows)+'</td><td class="num">'+r.analyze_s.toFixed(2)+' s</td><td class="num">'+f(r.n_distinct)+'</td><td class="num">'+f(r.n_mcv)+'</td><td class="num">'+f(r.top.est)+'</td><td class="num">'+f(r.typical.est)+'</td></tr>').join('')+
  '<tr><td class="num mute">truth</td><td></td><td></td><td class="num"><b>'+f(Q.stats.nd['chats.user_id'][1])+'</b></td><td></td><td class="num"><b>'+f(Q.stats.target[0].top.act)+'</b></td><td class="num"><b>'+f(Q.stats.target[0].typical.act)+'</b></td></tr>';
// 3. extended statistics table
(function(){const x=Q.stats.ext,ks=['none','dependencies','ndistinct','mcv','all'],nm={none:'No extended statistics',dependencies:'dependencies',ndistinct:'ndistinct',mcv:'mcv',all:'all three'};
  const qs=[['and',"country = 'GB' AND city = 'London'"],['mismatch',"country = 'GB' AND city = 'Paris'"],['group','GROUP BY country, city (groups)'],['in',"country IN ('GB','FR') AND city IN ('London','Paris')"]];
  const cell=(e,a)=>{const r=Math.max(e,1)/Math.max(a,1),ok=r<=1.5&&r>=1/1.5;return '<td class="num '+(ok?'ok':'bad')+'">'+f(e)+'</td>'};
  $('rd-ext').innerHTML='<thead><tr><th>Query on users</th><th class="num">Truth</th>'+ks.map(k=>'<th class="num">'+nm[k]+'</th>').join('')+'</tr></thead><tbody>'+
   qs.map(([k,l])=>'<tr><td><code>'+E(l)+'</code></td><td class="num"><b>'+f(x.none[k].act)+'</b></td>'+ks.map(s=>cell(x[s][k].est,x[s][k].act)).join('')+'</tr>').join('')+'</tbody>'})();
// 4. where estimates went wrong on this page: estimated against actual rows, log scale (dumbbell)
function errs(){const x=Q.stats.ext.none.and,st=Q.stats.stale.after_load,g=Q.generic,el=$('rd-err');
  const rows=[['Independence','GB and London users',x.est,x.act],['Pattern (LIKE)','title LIKE prefix',100,1],['Stale statistics','after a bulk load',st.est,st.act],
   ['Join','London users x their chats',1580,22364],['Unknown parameter','generic plan, enterprise org',290,g.rows_org1]];
  const W=RD.width(el),narrow=W<560,L=narrow?8:170,R=14,rh=narrow?50:34,T0=22,H=T0+rows.length*rh+26,lo=0,hi=7;
  const xs=v=>L+(W-L-R)*(Math.log10(Math.max(v,1))-lo)/(hi-lo);let b='';
  for(let e=lo;e<=hi;e++){const xx=xs(Math.pow(10,e));b+='<line x1="'+xx+'" x2="'+xx+'" y1="'+(T0-6)+'" y2="'+(H-22)+'" stroke="var(--line)"/>'+QPG.T(xx,H-8,['1','10','100','1k','10k','100k','1M','10M'][e],{a:'middle',fs:10.5,fill:'var(--mute)'})}
  b+=QPG.T(W-R,10,'rows (log scale)',{a:'end',fs:10.5,fill:'var(--mute)'});
  rows.forEach((r,i)=>{const y=T0+i*rh+(narrow?30:14),xe=xs(r[2]),xa=xs(r[3]),k=r[2]>r[3]?r[2]/Math.max(1,r[3]):r[3]/Math.max(1,r[2]);
    if(narrow)b+=QPG.T(L,y-18,r[0]+': '+r[1],{fs:11.5,w:600});else{b+=QPG.T(0,y-1,r[0],{fs:11.5,w:600})+QPG.T(0,y+12,r[1],{fs:10.5,fill:'var(--mute)'})}
    b+='<line x1="'+xe+'" x2="'+xa+'" y1="'+y+'" y2="'+y+'" stroke="var(--bad)" stroke-width="3" opacity=".5"/>';
    b+='<circle cx="'+xe+'" cy="'+y+'" r="6" fill="var(--bg)" stroke="var(--c1)" stroke-width="2.5"><title>estimated '+f(r[2])+'</title></circle><circle cx="'+xa+'" cy="'+y+'" r="6" fill="var(--c2)"><title>actual '+f(r[3])+'</title></circle>';
    const lab=(k>=100?f(k):k.toFixed(1))+'x '+(r[2]>r[3]?'over':'under'),hiX=Math.max(xe,xa),loX=Math.min(xe,xa),right=hiX+12+7*lab.length<W;
    b+=QPG.T(right?hiX+12:loX-12,y+4,lab,{a:right?'start':'end',fs:11,fill:'var(--bad)',w:600})});
  el.innerHTML='<div class="hmleg"><span><svg width="14" height="14"><circle cx="7" cy="7" r="5" fill="none" stroke="var(--c1)" stroke-width="2.5"/></svg>estimated</span><span><svg width="14" height="14"><circle cx="7" cy="7" r="5.5" fill="var(--c2)"/></svg>actual</span></div>'+QPG.svg(W,H,b,'estimated against actual rows for five misestimates')}
RD.onRender(errs);RD.onResize(errs);errs();
// 5. GEQO planning time
function geqo(){const el=$('rd-geqo'),rows=Q.geqo,W=RD.width(el),H=230,L=46,R=10,T=14,B=34;
  const xs=n=>L+(W-L-R)*(n-2)/14,lmin=-1,lmax=4,y=v=>T+(H-T-B)*(1-(Math.log10(v)-lmin)/(lmax-lmin));let b='';
  [0.1,1,10,100,1000,10000].forEach(v=>{b+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-5,y(v)+4,v>=1?f(v):'0.1',{a:'end',fs:10.5,fill:'var(--mute)'})});
  for(let n=2;n<=16;n+=2)b+=RD.t(xs(n),H-B+15,n,{a:'middle',fs:10.5,fill:'var(--mute)'});
  b+=RD.t((L+W-R)/2,H-4,'tables joined',{a:'middle',fs:11,fill:'var(--mute)'})+RD.t(4,10,'planning time, ms (log scale)',{fs:10.5,fill:'var(--mute)'});
  b+='<rect x="'+xs(11.5)+'" y="'+T+'" width="'+(xs(16)-xs(11.5)+4)+'" height="'+(H-T-B)+'" fill="var(--acc2)" opacity=".45"/>'+RD.t(W-R-3,T+12,'GEQO by default',{a:'end',fs:10.5,fill:'var(--acc)'});
  const line=(k,c,d)=>{const p=rows.map(r=>xs(r.tables).toFixed(1)+','+y(r[k].plan_ms).toFixed(1)).join(' ');return '<polyline points="'+p+'" fill="none" stroke="'+c+'" stroke-width="2"'+(d?' stroke-dasharray="5 4"':'')+'/>'+rows.map(r=>'<circle cx="'+xs(r.tables)+'" cy="'+y(r[k].plan_ms)+'" r="2.6" fill="'+c+'"><title>'+r.tables+' tables: '+r[k].plan_ms+' ms</title></circle>').join('')};
  b+=line('dp','var(--c2)')+line('geqo','var(--c1)',1);
  const last=rows[rows.length-1];b+=RD.t(xs(16)-4,y(last.dp.plan_ms)-6,f(last.dp.plan_ms)+' ms',{a:'end',fs:11,fill:'var(--c2)',w:600})+RD.t(xs(16)-4,y(last.geqo.plan_ms)+14,ms(last.geqo.plan_ms)+' ms',{a:'end',fs:11,fill:'var(--c1)',w:600});
  el.innerHTML='<div class="hmleg"><span><i style="display:inline-block;width:14px;height:3px;background:var(--c2);margin-right:4px"></i>exhaustive search (geqo off)</span><span><i style="display:inline-block;width:14px;height:3px;background:var(--c1);margin-right:4px"></i>GEQO forced at every size</span></div><div class="rd-svg">'+RD.svg(W,H,b,'planning time by number of tables')+'</div>';
  const r10=rows.find(r=>r.tables===10),r7=rows.find(r=>r.tables===7);
  $('rd-geqo-cap').textContent='Measured: a reporting-style query joining one 200,000-row fact table to 1 to 15 small lookup tables (comma-separated FROM list), best of three. Exhaustive planning took '+ms(r10.dp.plan_ms)+' ms at 10 tables and '+f(last.dp.plan_ms)+' ms at 16; GEQO stayed near '+f(last.geqo.plan_ms)+' ms. Execution took about '+f(last.dp.exec_ms)+' ms either way: on this simple star-shaped join GEQO found plans of the same cost from 11 tables up, and ones about '+(100*(r7.geqo.cost/r7.dp.cost-1)).toFixed(1)+'% costlier at 7 to 10 tables when forced. All five geqo_seed values tried at 16 tables gave the same cost; on messier queries that is not guaranteed.'}
RD.onRender(geqo);RD.onResize(geqo);
})();
