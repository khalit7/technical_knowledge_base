// ---- Lesson 13 figures (prefix l13): stages, the forgetting curve, the two axes, schedules, published shares, tables, samples ----
(function(){
  // predict-then-reveal boxes copied from the former Data mixing page (.mx2-pred, Advanced)
  document.querySelectorAll('.mx2-pred').forEach(p=>{
    p.querySelectorAll('.opts button').forEach(b=>b.addEventListener('click',()=>{
      p.querySelectorAll('.opts button').forEach(x=>{x.classList.toggle('right',x.dataset.o===p.dataset.ans);x.classList.toggle('wrong',x===b&&x.dataset.o!==p.dataset.ans)});
      p.querySelector('.ans').hidden=false}))});
  const L=window.L13,$=id=>document.getElementById(id);if(!L)return;
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const W=el=>Math.max(260,Math.min(560,(el.getBoundingClientRect().width||el.parentNode.getBoundingClientRect().width||420)));
  const svg=(w,h,b,t)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(t)+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
  const tx=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||11)+'" text-anchor="'+(o.a||'start')+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+'>'+s+'</text>'};
  const ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
  const R=L.runs,base=R.base&&R.base.evals[0];
  const DOM=n=>n.indexOf('wiki')===0?'bpb_wikipedia':'bpb_german_heldout';
  const pt=(n,e)=>[base[DOM(n)]-e[DOM(n)],e.bpb_c4_domains-base.bpb_c4_domains];
  const queued=(el,what)=>{el.innerHTML='<p class="small mute" style="padding:8px">'+what+': the run is queued on the GPU; this figure fills when it lands.</p>'};
  const draws=[];const reg=f=>{draws.push(f);f()};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));

  // ---------- samples
  function samp(el,n,prompt,k){if(!el)return;const r=R[n];if(!r||!r.samples||r.samples.error){el.innerHTML='<p class="small mute">'+(r&&r.samples&&r.samples.error?'samples failed':'queued')+'</p>';return}
    const xs=(r.samples[prompt]||[]).slice(0,k||3);el.innerHTML=xs.map(t=>'<p class="l13-ex"'+(prompt.indexOf('Die')===0?' lang="de"':'')+'><b>'+esc(prompt)+'</b>'+esc(t.slice(prompt.length))+'&hellip;</p>').join('')}
  samp($('l13-base-de'),'base','Die Stadt liegt am',3);
  (function(){const el=$('l13-samp-en');if(!el)return;const P='The best way to learn a new language is';
    if(!R.base||!R.de_r0_s0||!R.de_r0_s0.samples){el.innerHTML='<p class="small mute">queued</p>';return}
    const one=(n,lab)=>'<p class="l13-ex"><span class="l13-lab">'+lab+'</span> <b>'+esc(P)+'</b>'+esc(R[n].samples[P][0].slice(P.length))+'&hellip;</p>';
    el.innerHTML=one('base','base')+one('de_r0_s0','after 30M tokens of German')})();
  (function(){const el=$('l13-all-samp');if(!el)return;const names=Object.keys(R);
    el.innerHTML=names.map(n=>{const s=R[n].samples;if(!s||s.error)return '';return '<h4>'+esc(n)+'</h4>'+Object.keys(s).map(p=>s[p].map(t=>'<p class="l13-ex small"><b>'+esc(p)+'</b>'+esc(t.slice(p.length))+'</p>').join('')).join('')}).join('')})();

  // ---------- stages
  reg(function(){const el=$('l13-stages');if(!el)return;const w=Math.max(560,W(el)),h=170,x0=6,x1=w-6,bw=(x1-x0)/4;
    const st=[['Pretraining','random start','sparrow: 160M tokens','of FineWeb rows','var(--c1)'],['Mid-training','same run, its end','lesson 12','(sparrow: none)','var(--c5)'],
      ['Continued','new run, finished start','sparrow: 30M tokens','German or Wikipedia','var(--c2)'],['Fine-tuning','demonstrations','millions of tokens','(not here)','var(--c4)']];
    let b='';st.forEach((s,i)=>{const x=x0+i*bw;b+='<rect x="'+(x+2)+'" y="70" width="'+(bw-4)+'" height="92" rx="8" fill="'+s[4]+'" fill-opacity=".14" stroke="'+s[4]+'"/>';
      b+=tx(x+bw/2,90,s[0],{a:'middle',fs:12,w:600})+tx(x+bw/2,108,s[1],{a:'middle',fs:10.5,fill:'var(--mute)'})+tx(x+bw/2,130,s[2],{a:'middle',fs:10.5})+tx(x+bw/2,146,s[3],{a:'middle',fs:10.5})});
    // learning rate above: one schedule over pretraining + mid-training, a new one over CPT
    const y0=58,y1=14,p=[];for(let k=0;k<=60;k++){const u=k/60,x=x0+2+u*(2*bw-4),lr=u<.03?u/.03:.1+.9*.5*(1+Math.cos(Math.PI*(u-.03)/.97));p.push(x.toFixed(1)+','+(y0-(y0-y1)*lr).toFixed(1))}
    b+='<polyline points="'+p.join(' ')+'" fill="none" stroke="var(--c1)" stroke-width="2"/>';const q=[];
    for(let k=0;k<=40;k++){const u=k/40,x=x0+2*bw+2+u*(bw-4),lr=u<.05?u/.05:.1+.9*.5*(1+Math.cos(Math.PI*(u-.05)/.95));q.push(x.toFixed(1)+','+(y0-(y0-y1)*lr).toFixed(1))}
    b+='<polyline points="'+q.join(' ')+'" fill="none" stroke="var(--c2)" stroke-width="2"/>';
    b+=tx(x0+4,10,'learning rate',{fs:10,fill:'var(--mute)'})+tx(x0+2*bw+6,10,'re-warmed',{fs:10,fill:'var(--c2)'});
    el.innerHTML=svg(w,h,b,'Four training stages; continued pretraining restarts its learning-rate schedule from a finished model')});

  // ---------- the forgetting curve (German, no replay)
  reg(function(){const el=$('l13-curve');if(!el)return;if(!base||!R.de_r0_s0){queued(el,'German, no replay');return}
    const ev=R.de_r0_s0.evals,w=W(el),h=300,ml=44,mr=124,top=[14,150],bot=[184,270],tk=ev.map(e=>e.tokens/1e6),xs=v=>ml+(w-ml-mr)*v/30;
    const panel=(rng,keys)=>{const vs=[].concat(...keys.map(k=>ev.map(e=>e[k[0]])));let lo=Math.min(...vs),hi=Math.max(...vs),pad=(hi-lo)*.12||.02;lo-=pad;hi+=pad;
      const ys=v=>rng[1]-(rng[1]-rng[0])*(v-lo)/(hi-lo);let b=ln(ml,rng[1],w-mr,rng[1],'var(--line)')+ln(ml,rng[0],ml,rng[1],'var(--line)');
      for(let k=0;k<=3;k++){const v=lo+(hi-lo)*k/3;b+=tx(ml-4,ys(v)+3,v.toFixed(2),{a:'end',fs:9.5,fill:'var(--mute)'})}
      keys.forEach(k=>{b+='<polyline points="'+ev.map((e,i)=>xs(tk[i]).toFixed(1)+','+ys(e[k[0]]).toFixed(1)).join(' ')+'" fill="none" stroke="'+k[2]+'" stroke-width="2"/>';
        ev.forEach((e,i)=>{b+='<circle cx="'+xs(tk[i]).toFixed(1)+'" cy="'+ys(e[k[0]]).toFixed(1)+'" r="3" fill="'+k[2]+'"/>'});
        const last=ev[ev.length-1][k[0]];b+=tx(w-mr+6,ys(last)+4,k[1]+' '+last.toFixed(3),{fs:10.5,fill:k[2],w:600})});return b};
    let b=panel(top,[['bpb_c4_domains','C4','var(--c1)'],['bpb_web_heldout','FineWeb rows','var(--c6)']])+panel(bot,[['bpb_german_heldout','German','var(--c2)']]);
    [0,10,20,30].forEach(v=>{b+=tx(xs(v),h-14,v+'M',{a:'middle',fs:10,fill:'var(--mute)'})});b+=tx((ml+w-mr)/2,h-1,'tokens of continued training',{a:'middle',fs:10.5,fill:'var(--mute)'});
    b+=tx(ml,top[0]-2,'English (forgetting: up is worse)',{fs:10,fill:'var(--mute)'})+tx(ml,bot[0]-4,'German (adaptation: down is better)',{fs:10,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,b,'Bits per byte over the German-only run')});

  // ---------- the two axes
  function plane(el,series,title){if(!el)return;const w=W(el),h=Math.round(w*.78),ml=46,mb=34,mt=10,mr=14;
    const all=[[0,0]].concat(...series.map(s=>s.pts));let xmax=Math.max(...all.map(p=>p[0]))*1.12||1,ymax=Math.max(...all.map(p=>p[1]))*1.15||1,xmin=Math.min(0,...all.map(p=>p[0])),ymin=Math.min(0,...all.map(p=>p[1]))*1.15;
    const xs=v=>ml+(w-ml-mr)*(v-xmin)/(xmax-xmin),ys=v=>h-mb-(h-mb-mt)*(v-ymin)/(ymax-ymin);
    let b=ln(xs(0),mt,xs(0),h-mb,'var(--line)')+ln(ml,ys(0),w-mr,ys(0),'var(--line)');
    for(let k=0;k<=4;k++){const vx=xmin+(xmax-xmin)*k/4,vy=ymin+(ymax-ymin)*k/4;b+=tx(xs(vx),h-mb+13,vx.toFixed(2),{a:'middle',fs:9.5,fill:'var(--mute)'})+tx(ml-4,ys(vy)+3,vy.toFixed(2),{a:'end',fs:9.5,fill:'var(--mute)'})}
    b+=tx((ml+w-mr)/2,h-4,'adaptation: fall in new-domain bits per byte \u2192',{a:'middle',fs:10.5,fill:'var(--mute)'});
    b+='<text transform="translate(11,'+((mt+h-mb)/2)+') rotate(-90)" font-size="10.5" text-anchor="middle" fill="var(--mute)">forgetting: rise in C4 bits per byte \u2192</text>';
    b+='<circle cx="'+xs(0)+'" cy="'+ys(0)+'" r="4" fill="var(--ink)"/>'+tx(xs(0)+6,ys(0)-6,'base',{fs:10.5,w:600});
    series.forEach(s=>{const P=s.pts;if(s.path)b+='<polyline points="'+[[0,0]].concat(P).map(p=>xs(p[0]).toFixed(1)+','+ys(p[1]).toFixed(1)).join(' ')+'" fill="none" stroke="'+s.col+'" stroke-width="1.6"'+(s.dash?' stroke-dasharray="4 3"':'')+'/>';
      P.forEach((p,i)=>{const last=i===P.length-1;b+='<circle cx="'+xs(p[0]).toFixed(1)+'" cy="'+ys(p[1]).toFixed(1)+'" r="'+(last?5:2.6)+'" fill="'+s.col+'"'+(s.hollow&&last?' fill-opacity="0" stroke="'+s.col+'" stroke-width="2"':'')+'/>'});
      const e=P[P.length-1];const right=xs(e[0])>w*.7;b+=tx(xs(e[0])+(right?-8:8),ys(e[1])+(s.dy||4),s.label,{a:right?'end':'start',fs:10.5,fill:s.col,w:600})});
    el.innerHTML=svg(w,h,b,title)}
  const path=n=>R[n].evals.slice(1).map(e=>pt(n,e)),fin=n=>[pt(n,R[n].evals[R[n].evals.length-1])];
  reg(function(){const el=$('l13-plane1');if(!el)return;if(!base||!R.de_r0_s0)return queued(el,'German, no replay');
    plane(el,[{pts:path('de_r0_s0'),col:'var(--c2)',label:'German, no replay',path:1}],'The German-only run on the two axes')});
  reg(function(){const el=$('l13-plane2');if(!el)return;const S=[['de_r0_s0_norewarm','no re-warm (0.0002)','var(--c3)'],['de_r0_s0_lr6e-4','peak 0.0006','var(--c5)'],['de_r0_s0','peak 0.002','var(--c2)']].filter(s=>R[s[0]]);
    if(!base||!S.length)return queued(el,'the three learning rates');plane(el,S.map((s,i)=>({pts:path(s[0]),col:s[2],label:s[1],path:1,dy:i===1?-6:4})),'Three learning-rate schedules on the two axes')});
  let dom='de';const seg=$('l13-rep-dom');if(seg)seg.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{dom=b.dataset.d;seg.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));draw3()}));
  function draw3(){const el=$('l13-plane3');if(!el)return;
    const S=(dom==='de'?[['de_r0_s0','0%','var(--c2)'],['de_r0_s1','0%, seed 1','var(--c2)',1],['de_r1_s0','1%','var(--c5)'],['de_r5_s0','5%','var(--c3)'],['de_r5_s1','5%, seed 1','var(--c3)',1],['de_r25_s0','25%','var(--c1)'],['de_r25_s1','25%, seed 1','var(--c1)',1]]
      :[['wiki_r0_s0','0%','var(--c2)'],['wiki_r5_s0','5%','var(--c3)']]).filter(s=>R[s[0]]);
    if(!base||!S.length)return queued(el,'the replay runs');
    plane(el,S.map((s,i)=>({pts:fin(s[0]),col:s[2],label:s[1],hollow:s[3],dy:s[3]?14:-6})),'Replay runs on the two axes')}
  reg(draw3);

  // ---------- the three schedules
  reg(function(){const el=$('l13-lrs');if(!el)return;const w=W(el),h=150,ml=50,mb=26,mt=8,mr=16,N=915,warm=18;
    const f=(pk,s)=>s<warm?pk*(s+1)/warm:pk*(.1+.9*.5*(1+Math.cos(Math.PI*(s-warm)/(N-warm))));
    const S=[['peak 0.002',s=>f(2e-3,s),'var(--c2)'],['peak 0.0006',s=>f(6e-4,s),'var(--c5)'],['constant 0.0002',s=>2e-4,'var(--c3)']];
    const xs=s=>ml+(w-ml-mr)*s/N,ys=v=>h-mb-(h-mb-mt)*v/2.1e-3;let b=ln(ml,h-mb,w-mr,h-mb,'var(--line)')+ln(ml,mt,ml,h-mb,'var(--line)');
    [0,1e-3,2e-3].forEach(v=>{b+=tx(ml-4,ys(v)+3,v===0?'0':v.toFixed(3),{a:'end',fs:9.5,fill:'var(--mute)'})});[0,300,600,915].forEach(s=>{b+=tx(xs(s),h-mb+13,String(s),{a:'middle',fs:9.5,fill:'var(--mute)'})});
    S.forEach(s=>{const p=[];for(let k=0;k<=N;k+=5)p.push(xs(k).toFixed(1)+','+ys(s[1](k)).toFixed(1));b+='<polyline points="'+p.join(' ')+'" fill="none" stroke="'+s[2]+'" stroke-width="2"/>';
      const li=S.indexOf(s);b+=ln(w-mr-118,mt+8+li*15,w-mr-100,mt+8+li*15,s[2],{sw:2})+tx(w-mr-95,mt+12+li*15,s[0],{fs:10,fill:s[2],w:600})});
    b+=tx(xs(0)+4,ys(2e-4)-4,'the base ended here (0.0002)',{fs:9.5,fill:'var(--mute)'});
    el.innerHTML=svg(w,h,b,'The three learning-rate schedules')});

  // ---------- published shares
  reg(function(){const el=$('l13-pub');if(!el)return;
    const P=[['fine-tuning,','same language',1,'Bethune et al.',0],['mild shift','(English web)',5,'Ibrahim, 405M',0],['strong shift','(new language)',25,'Ibrahim, 405M',0],
      ['mostly code,','6T tokens',30,'DeepSeek-Coder-V2',0],['decay stage,','50B tokens',60,'Zamba',1],['long-context','stage, 50B',66,'Olmo 3 7B',1]];
    const w=Math.max(560,W(el)),h=250,ml=40,mb=54,mt=10,cw=(w-ml-8)/P.length,ys=v=>h-mb-(h-mb-mt)*v/70;let b='';
    [0,25,50].forEach(v=>{b+=ln(ml,ys(v),w-8,ys(v),'var(--line)')+tx(ml-4,ys(v)+3,v+'%',{a:'end',fs:9.5,fill:'var(--mute)'})});
    P.forEach((p,i)=>{const x=ml+cw*(i+.5);b+='<circle cx="'+x.toFixed(1)+'" cy="'+ys(p[2]).toFixed(1)+'" r="6" fill="var(--c1)"'+(p[4]?' fill-opacity="0" stroke="var(--c1)" stroke-width="2"':'')+'/>';
      b+=tx(x,ys(p[2])-10,p[2]+'%',{a:'middle',fs:11,w:600})+tx(x,h-mb+14,p[0],{a:'middle',fs:9.5})+tx(x,h-mb+26,p[1],{a:'middle',fs:9.5})+tx(x,h-mb+40,p[3],{a:'middle',fs:9,fill:'var(--mute)'})});
    el.innerHTML=svg(w,h,b,'Published replay shares by kind of shift')});

  // ---------- tables
  (function(){const t=$('l13-rep-t');if(!t)return;if(!base){t.innerHTML='<tr><td>queued</td></tr>';return}
    const rows=[['de_r0_s0','German 0%'],['de_r0_s1','German 0%, seed 1'],['de_r1_s0','German 1%'],['de_r5_s0','German 5%'],['de_r5_s1','German 5%, seed 1'],['de_r25_s0','German 25%'],['de_r25_s1','German 25%, seed 1'],['wiki_r0_s0','Wikipedia 0%'],['wiki_r5_s0','Wikipedia 5%']];
    const f3=v=>(v>=0?'+':'')+v.toFixed(3);let h='<tr><th>Run</th><th class="n">Forgetting, C4</th><th class="n">Forgetting, FineWeb rows</th><th class="n">Adaptation</th><th class="n">Removed (C4)</th></tr>';
    rows.forEach(r=>{const x=R[r[0]];if(!x){h+='<tr><td>'+r[1]+'</td><td class="n" colspan="4">queued</td></tr>';return}const e=x.evals[x.evals.length-1];
      const zs=r[0].indexOf('wiki')===0?['wiki_r0_s0']:['de_r0_s0','de_r0_s1'],zz=zs.filter(z=>R[z]),f0=zz.length?zz.reduce((t,z)=>t+R[z].evals[R[z].evals.length-1].bpb_c4_domains-base.bpb_c4_domains,0)/zz.length:null,fc=e.bpb_c4_domains-base.bpb_c4_domains;
      const sp=L.spr_c4||0.0114,rmv=(x.replay>0&&f0!=null)?((Math.abs(f0)/sp>=3&&Math.abs(f0-fc)/sp>=3)?Math.round(100*(f0-fc)/f0)+'%':'cannot tell'):'';
      h+='<tr><td>'+r[1]+'</td><td class="n">'+f3(fc)+'</td><td class="n">'+f3(e.bpb_web_heldout-base.bpb_web_heldout)+'</td><td class="n">'+(base[DOM(r[0])]-e[DOM(r[0])]).toFixed(3)+'</td><td class="n">'+rmv+'</td></tr>'});
    t.innerHTML=h})();
  (function(){const t=$('l13-all-t');if(!t)return;const ks=[['bpb_c4_domains','C4'],['bpb_web_heldout','FineWeb rows (unseen)'],['bpb_wikipedia','Wikipedia'],['bpb_fineweb_edu','FineWeb-Edu'],['bpb_german_heldout','German'],
      ['hellaswag_acc','HellaSwag (0.25)'],['arc_easy_acc','ARC-Easy (0.25)'],['piqa_acc','PIQA (0.5)'],['sciq_acc','SciQ (0.25)']];
    const names=['base','de_r0_s0','de_r0_s1','de_r1_s0','de_r5_s0','de_r5_s1','de_r25_s0','de_r25_s1','de_r0_s0_lr6e-4','de_r0_s0_norewarm','wiki_r0_s0','wiki_r5_s0'];
    let h='<tr><th>Run</th>'+ks.map(k=>'<th class="n">'+k[1]+'</th>').join('')+'</tr>';
    names.forEach(n=>{const x=R[n];h+='<tr><td>'+n+'</td>'+(x?ks.map(k=>'<td class="n">'+x.evals[x.evals.length-1][k[0]].toFixed(k[0].indexOf('bpb')===0?3:3)+'</td>').join(''):'<td class="n" colspan="'+ks.length+'">queued</td>')+'</tr>'});
    t.innerHTML=h})();
})();
