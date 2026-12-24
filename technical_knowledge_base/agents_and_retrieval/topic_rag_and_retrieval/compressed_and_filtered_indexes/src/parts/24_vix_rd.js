// ---- Advanced tab (t-adv; the Reading tab until December 2026): inline charts and widgets, all drawn from window.VIX (data/*.json) ----
(function(){
  const V=window.VIX;if(!V)return;const R=V.r,$=id=>document.getElementById(id),esc=RD.esc;
  const fmt=x=>x>=1e9?(x/1e9).toFixed(1)+' G':x>=1e6?(x/1e6).toFixed(1)+' M':x>=1e3?(x/1e3).toFixed(1)+' k':String(Math.round(x*10)/10);
  // generic line/scatter chart. series: [{name,color,pts:[[x,y,tip]],dash,dots}]
  function chart(el,series,o){const W=Math.max(270,Math.min(RD.width(el),760)),H=o.h||Math.round(Math.min(360,W*0.56));const L=46,Rm=12,T=12,Bm=36;
    const xs=series.flatMap(s=>s.pts.map(p=>p[0])),ys=series.flatMap(s=>s.pts.map(p=>p[1]));
    const tx=v=>o.xlog?Math.log10(v):v,ty=v=>o.ylog?Math.log10(v):v;
    let x0=o.x0!==undefined?o.x0:Math.min(...xs.map(tx)),x1=o.x1!==undefined?o.x1:Math.max(...xs.map(tx));if(o.xlog){x0=Math.floor(x0*4)/4;x1=Math.ceil(x1*4)/4}
    let y0=o.y0!==undefined?o.y0:Math.min(...ys.map(ty)),y1=o.y1!==undefined?o.y1:Math.max(...ys.map(ty));if(y1===y0)y1=y0+1;if(x1===x0)x1=x0+1;
    const X=v=>L+(tx(v)-x0)/(x1-x0)*(W-L-Rm),Y=v=>T+(1-(ty(v)-y0)/(y1-y0))*(H-T-Bm);let s='';
    const xt=o.xlog?[...Array(Math.floor(x1)-Math.ceil(x0)+1).keys()].map(i=>Math.pow(10,Math.ceil(x0)+i)):(o.xticks||[]);
    xt.forEach(v=>{const x=X(v);s+='<line x1="'+x+'" y1="'+T+'" x2="'+x+'" y2="'+(H-Bm)+'" stroke="var(--line)"/>'+RD.t(x,H-Bm+13,o.xfmt?o.xfmt(v):fmt(v),{a:'middle',fs:10,fill:'var(--mute)'})});
    (o.yticks||[]).forEach(v=>{const y=Y(v);s+='<line x1="'+L+'" y1="'+y+'" x2="'+(W-Rm)+'" y2="'+y+'" stroke="var(--line)"/>'+RD.t(L-4,y+3,o.yfmt?o.yfmt(v):String(v),{a:'end',fs:10,fill:'var(--mute)'})});
    (o.hlines||[]).forEach(h=>{const y=Y(h[0]);s+='<line x1="'+L+'" y1="'+y+'" x2="'+(W-Rm)+'" y2="'+y+'" stroke="'+(h[2]||'var(--bad)')+'" stroke-dasharray="4 3"/>'+RD.t(W-Rm-2,y-4,h[1],{a:'end',fs:10,fill:h[2]||'var(--bad)'})});
    series.forEach(se=>{const p=se.pts.slice();if(se.line!==false&&p.length>1)s+='<polyline fill="none" stroke="'+se.color+'" stroke-width="'+(se.w||1.8)+'"'+(se.dash?' stroke-dasharray="5 3"':'')+' points="'+p.map(q=>X(q[0]).toFixed(1)+','+Y(q[1]).toFixed(1)).join(' ')+'"/>';
      if(se.dots!==false)p.forEach(q=>{s+='<circle cx="'+X(q[0]).toFixed(1)+'" cy="'+Y(q[1]).toFixed(1)+'" r="'+(se.r||3)+'" fill="'+se.color+'"><title>'+esc(q[2]||'')+'</title></circle>'})});
    s+=RD.t((L+W)/2,H-4,o.xlabel||'',{a:'middle',fs:11,fill:'var(--mute)'})+RD.t(L+4,T+10,o.ylabel||'',{fs:11,fill:'var(--mute)'});
    const leg=series.filter(x=>x.name).map(x=>'<span style="white-space:nowrap;margin-right:12px"><span style="display:inline-block;width:14px;height:3px;background:'+x.color+';vertical-align:3px;margin-right:4px"></span>'+esc(x.name)+'</span>').join('');
    el.innerHTML=RD.svg(W,H,s,o.label||'chart')+(leg?'<div class="small" style="margin-top:2px">'+leg+'</div>':'')}
  const C=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)','var(--ink)'];
  const draws=[];const reg=f=>{draws.push(f);RD.onRender(f,'t-adv')};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(e.message)}}),'t-adv');
  // ---------- predict widgets
  document.querySelectorAll('#t-adv .prd').forEach(p=>p.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{const ok=b.dataset.k===p.dataset.ans;
    p.querySelectorAll('.opts button').forEach(x=>{x.classList.remove('right','wrong');if(x.dataset.k===p.dataset.ans)x.classList.add('right')});if(!ok)b.classList.add('wrong');
    const a=p.querySelector('.ans');a.hidden=false;if(!a.querySelector('.verdict'))a.insertAdjacentHTML('afterbegin','<span class="verdict">'+(ok?'Right.':'Not quite.')+'</span>')})));
  // ---------- R4: quantization bars
  let r4set='scifact',r4rs='0';RD.seg($('vix-r4-set'),v=>{r4set=v;draw4()});RD.seg($('vix-r4-rs'),v=>{r4rs=v;draw4()});
  function draw4(){const el=$('vix-r4');if(!el)return;const rows=R.quant[r4set].rows;const pick=n=>rows.find(r=>r.name===n);
    const base=[['float32 (exact)','Flat (exact float32)',4096],['float16','Scalar fp16',2048],['int8','Scalar int8 (SQ8)',1024],['int4','Scalar int4 (SQ4)',512],['RaBitQ 1-bit','RaBitQ (1 bit)',136,'RaBitQ + rescore x10'],['binary 1-bit','Binary (1 bit), no rescoring',128,'Binary (1 bit), rescore 100'],['PQ 256 B','PQ m=256',256,'PQ m=256 + rescore x10'],['PQ 128 B','PQ m=128',128,'PQ m=128 + rescore x10'],['PQ 64 B','PQ m=64',64,'PQ m=64 + rescore x10'],['OPQ 64 B','OPQ m=64',64],['PQ 32 B','PQ m=32',32,'PQ m=32 + rescore x10'],['OPQ 32 B','OPQ m=32',32],['PQ 16 B','PQ m=16',16,'PQ m=16 + rescore x10'],['OPQ 16 B','OPQ m=16',16],['PQ 8 B','PQ m=8',8,'PQ m=8 + rescore x10']];
    el.innerHTML='<div class="bars">'+base.map(b=>{const r=pick(r4rs==='1'&&b[3]?b[3]:b[1]);if(!r)return '';const v=r.recall10;return '<div class="row"><span class="nm">'+b[0]+' <span class="mute">('+b[2]+' B)</span></span><span class="track"><span class="fill" style="width:'+(100*v).toFixed(1)+'%;background:'+(r4rs==='1'&&b[3]?'var(--c3)':'var(--c1)')+'"></span></span><span class="val">'+v.toFixed(3)+'</span></div>'}).join('')+'</div>';
    $('vix-r4-cap').textContent='Recall@10 against exact search. Bytes are the code per vector (codebooks and the d x d OPQ rotation are shared and not counted). Rescoring: the best 100 by approximate score (binary: 100 Hamming neighbours) re-ranked with float32 vectors. '+R.quant[r4set].n.toLocaleString('en-US')+' vectors, '+R.quant[r4set].queries+' queries.'}
  reg(draw4);
  // ---------- R7: Vamana vs HNSW
  let r7x='hops';RD.seg($('vix-r7-x'),v=>{r7x=v;draw7()});
  function draw7(){const el=$('vix-r7');if(!el)return;const vm=R.vamana;const se=vm.rows.map((r,i)=>({name:'Vamana alpha '+r.alpha+' (R 32)',color:C[i],pts:r.search.map(x=>[r7x==='hops'?x.hops:x.ndis,x.recall10,'alpha '+r.alpha+', L '+x.L+': '+x.recall10.toFixed(3)])}));
    se.push({name:'HNSW (hnswlib, M 16)',color:'var(--ink)',dash:true,pts:vm.hnsw_same_vectors.rows.map(x=>[r7x==='hops'?x.hops:x.ndis,x.recall10,'HNSW ef '+x.ef+': '+x.recall10.toFixed(3)])});
    chart(el,se,{xlog:true,y0:0.88,y1:1.0,yticks:[0.9,0.95,1.0],yfmt:v=>v.toFixed(2),xlabel:r7x==='hops'?'nodes expanded per query (log)':'distances per query (log)',ylabel:'recall@10',label:'Vamana against HNSW'});
    $('vix-r7-cap').textContent='SciFact, 300 claims. Vamana written here from the paper (L 100 at build, two passes); search list L from 10 to 160. HNSW hops include the upper-layer steps.'}
  reg(draw7);
  // ---------- R8: ScaNN table
  let r8set='scifact';RD.seg($('vix-r8-set'),v=>{r8set=v;draw8()});
  function draw8(){const el=$('vix-r8');if(!el)return;const rows=R.scann.sets[r8set].rows;
    el.innerHTML='<table><tr><th>Configuration</th><th class="num">bytes</th><th class="num">anisotropic (T 0.2)</th><th class="num">isotropic</th></tr>'+
      [...new Set(rows.map(r=>(r.tree?'tree '+r.tree+' leaves, search '+r.leaves_to_search+', ':'')+'AH '+r.dims_per_block+' dims/block'+(r.reorder?', reorder '+r.reorder:'')))].map(k=>{const m=rows.filter(r=>((r.tree?'tree '+r.tree+' leaves, search '+r.leaves_to_search+', ':'')+'AH '+r.dims_per_block+' dims/block'+(r.reorder?', reorder '+r.reorder:''))===k);const a=m.find(r=>r.anisotropic),i=m.find(r=>!r.anisotropic);
      return '<tr><td>'+esc(k)+'</td><td class="num">'+m[0].code_bytes+'</td><td class="num">'+(a?a.recall10.toFixed(3):'')+'</td><td class="num">'+(i?i.recall10.toFixed(3):'')+'</td></tr>'}).join('')+'</table>'}
  reg(draw8);
  // ---------- R9: filter summary table and chart
  reg(()=>{const el=$('vix-r9t');if(!el)return;const F=R.filter,A=R.acorn||{qasper:{},all4:{selectivity:[]}};const g=(rows,s,st)=>rows.find(r=>r.strategy===s&&r.setting===st);
    const sc=[['QASPER, own paper (0.35%)',F.qasper.own,A.qasper.own],['QASPER, another paper (0.35%)',F.qasper.other,A.qasper.other],['Four corpora, random 1%',F.all4.selectivity.find(x=>x.s===0.01).rows,(A.all4.selectivity.find(x=>x.s===0.01)||{}).rows],['Four corpora, random 10%',F.all4.selectivity.find(x=>x.s===0.1).rows,(A.all4.selectivity.find(x=>x.s===0.1)||{}).rows],['Four corpora, another source (24%)',F.all4.source_other,A.all4.source_other]];
    const cols=[['pre-filter + exact',''],['post-filter',"k'=100"],['in-graph (hnswlib rule)','ef=100'],['FAISS HNSW + IDSelector','ef=100'],['ACORN-1 (unpruned graph)','ef=100']];
    el.innerHTML='<table><tr><th>Filter</th><th class="num">pre-filter</th><th class="num">post-filter</th><th class="num">hnswlib in-graph</th><th class="num">FAISS + selector</th><th class="num">ACORN-1</th></tr>'+sc.map(([n,a,b])=>'<tr><td>'+n+'</td>'+cols.map(([s,st])=>{const r=g(a.concat(b||[]),s,st);return '<td class="num">'+(r?r.recall10.toFixed(2)+'<br><span class="mute">'+fmt(r.ndis)+'</span>':'')+'</td>'}).join('')+'</tr>').join('')+'</table><p class="small mute">Each cell: recall@10 (top) and distances per query (below).</p>'});
  reg(()=>{const el=$('vix-r9');if(!el)return;const S=R.filter.all4.selectivity,A=(R.acorn&&R.acorn.all4&&R.acorn.all4.selectivity)||[];
    const best=(rows,s)=>{const c=rows.filter(r=>r.strategy===s).sort((a,b)=>a.ndis-b.ndis);return c.find(r=>r.recall10>=0.95)};
    const ser=[['pre-filter + exact','var(--ink)'],['post-filter','var(--c2)'],['in-graph (hnswlib rule)','var(--c1)'],['ACORN-1 (unpruned graph)','var(--c3)']].map(([s,c])=>({name:s,color:c,pts:S.map((x,i)=>{const ai=A.find(y=>y.s===x.s);const r=best(x.rows.concat(ai?ai.rows:[]),s);return r?[x.s*100,Math.max(1,r.ndis),s+' at '+(x.s*100)+'%: '+r.setting+' recall '+r.recall10.toFixed(3)]:null}).filter(Boolean)}));
    chart(el,ser,{xlog:true,ylog:true,xfmt:v=>v+'%',yticks:[1,10,100,1000,10000],yfmt:v=>fmt(v),xlabel:'share of rows that pass the filter (log)',ylabel:'distances per query',label:'filtered search work'})});
  // ---------- R10: deletes
  reg(()=>{const el=$('vix-r10');if(!el)return;const u=R.updates.rows;
    chart(el,[{name:'tombstones, ef 40',color:'var(--c2)',pts:u.map(r=>[r.deleted_share*100,r.tomb_ef40.ndis,'deleted '+r.deleted_share*100+'%: recall '+r.tomb_ef40.recall10.toFixed(3)])},{name:'rebuilt on live rows, ef 40',color:'var(--c1)',pts:u.map(r=>[r.deleted_share*100,r.rebuilt_ef40.ndis,'deleted '+r.deleted_share*100+'%: recall '+r.rebuilt_ef40.recall10.toFixed(3)])}],
      {x0:0,x1:70,xticks:[0,10,30,50,70],xfmt:v=>v+'%',y0:0,y1:1500,yticks:[0,500,1000,1500],xlabel:'share of rows deleted',ylabel:'distances per query',label:'cost of tombstones'});
    $('vix-r10-cap').textContent='Recall@10 stayed between '+Math.min(...u.map(r=>r.tomb_ef40.recall10)).toFixed(3)+' and '+Math.max(...u.map(r=>r.tomb_ef40.recall10)).toFixed(3)+' with tombstones at ef 40; hnswlib itself gave the same recall as the port at every point ('+u.map(r=>r.hnswlib_tomb_ef40_recall10.toFixed(3)).join(', ')+').'});
  // ---------- R12: scaling of work with N
  let r12t='0.95';RD.seg($('vix-r12-t'),v=>{r12t=v;draw12()});
  function draw12(){const el=$('vix-r12');if(!el||!R.scale)return;const rs=R.scale.rows;const k='at_'+(+r12t);
    const ser=[{name:'exact',color:'var(--ink)',pts:rs.map(r=>[r.n,r.exact_ndis,'exact: '+r.n])},{name:'IVF-Flat (nlist = sqrt N)',color:'var(--c1)',pts:rs.filter(r=>r[k].ivf_ndis).map(r=>[r.n,r[k].ivf_ndis,'nprobe '+r[k].ivf_nprobe])},{name:'HNSW (M 16)',color:'var(--c4)',pts:rs.filter(r=>r[k].hnsw_ndis).map(r=>[r.n,r[k].hnsw_ndis,'ef '+r[k].hnsw_ef])}];
    chart(el,ser,{xlog:true,ylog:true,yticks:[100,1000,10000,100000,1000000],yfmt:v=>fmt(v),xlabel:'vectors N (log)',ylabel:'distances per query at recall '+r12t,label:'work against N'});
    $('vix-r12-cap').textContent='Quora prefixes, MiniLM-L6 384-d, 1,000 queries; the smallest nprobe or ef reaching the target. Measured here, deterministic (FAISS counters).'}
  reg(draw12);
})();
