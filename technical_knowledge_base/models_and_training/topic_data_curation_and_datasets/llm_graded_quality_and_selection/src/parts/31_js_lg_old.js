// ---- Figures kept from the older pages (window.LGO), drawing code copied from quality_classifiers_and_data_selection
// (24_qc_figs.js: llmg, dsir, grad; 23_qc_rd2.js: nemo, repetition calculator, qwen) and the topic root's Quality lab
// (33_js_q_5more.js: Nemotron-CC levels, CCNet histogram). Reading: #qc-llmg (section 3), #qc-grad (section 6); Advanced: the rest.
(function(){
  const D=window.LGO; if(!D||!window.RD)return;
  const T=RD.t, CW=6.3, $=id=>document.getElementById(id);
  const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" rx="7" fill="'+(o.fill||'var(--soft)')+'" stroke="'+(o.stroke||'var(--line)')+'"'+(o.sw?' stroke-width="'+o.sw+'"':'')+'/>'};
  const lines=(x,y,arr,o)=>{o=o||{};let g='';arr.forEach((s,i)=>{const it=typeof s==='string'?{s}:s;g+=T(x,y+i*(o.lh||15),it.s,{a:o.a,fs:it.fs||o.fs||11,fill:it.fill||o.fill,w:it.w})});return g};
  const arrowH=(x1,x2,y)=>'<line x1="'+x1+'" x2="'+(x2-6)+'" y1="'+y+'" y2="'+y+'" stroke="var(--mute)" stroke-width="1.5"/><path d="M'+(x2-7)+' '+(y-4)+' L'+x2+' '+y+' L'+(x2-7)+' '+(y+4)+'Z" fill="var(--mute)"/>';
  const arrowV=(x,y1,y2)=>'<line x1="'+x+'" x2="'+x+'" y1="'+y1+'" y2="'+(y2-6)+'" stroke="var(--mute)" stroke-width="1.5"/><path d="M'+(x-4)+' '+(y2-7)+' L'+x+' '+y2+' L'+(x+4)+' '+(y2-7)+'Z" fill="var(--mute)"/>';
  const fmt=(x,d)=>(x==null||!isFinite(x))?'n/a':Number(x).toLocaleString('en-GB',{maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});
  const pct=(x,d)=>fmt(100*x,d==null?1:d)+'%';

  // LLM-graded: annotator -> student -> cut, FineWeb-Edu and Nemotron-CC (Reading, section 3)
  function llmg(){
    const el=$('qc-llmg'); if(!el)return;
    const W=Math.min(RD.width(el),880), wide=W>=760;
    const rows=[
      {name:'FineWeb-Edu',steps:[['Llama-3-70B grades','460,000 pages, 0 to 5'],['arctic-embed-m','+ regression head'],['one student,','nothing to combine'],['Keep rounded','score ≥ 3']]},
      {name:'Nemotron-CC',steps:[['Mixtral 8x22B and','Nemotron-4-340B grade'],['2 regressors','+ DCLM\'s fastText'],['Rank buckets 0 to 19,','max of the three'],['5 levels, chosen','by annealing tests']]}];
    const tags=['labeller (a sample, once)','student (every page)','combine','cut'];
    let g='',H;
    if(wide){const lab=96,gap=24,bw=(W-lab-3*gap)/4,bh=46;H=26+rows.length*(bh+18);
      tags.forEach((t,j)=>g+=T(lab+j*(bw+gap)+bw/2,14,t,{a:'middle',fs:11,fill:'var(--mute)'}));
      rows.forEach((r,i)=>{const y=24+i*(bh+18);g+=T(0,y+bh/2+4,r.name,{fs:12,w:600});
        r.steps.forEach((s,j)=>{const x=lab+j*(bw+gap);g+=box(x,y,bw,bh,{stroke:j===1?'var(--acc)':'var(--line)'})+lines(x+bw/2,y+19,s,{a:'middle'});if(j<3)g+=arrowH(x+bw+3,x+bw+gap-3,y+bh/2)})});}
    else{const gap=12,cw=(W-gap)/2,bh=44,vg=16;H=24+4*(bh+vg);
      rows.forEach((r,i)=>{const x=i*(cw+gap);g+=T(x+cw/2,14,r.name,{a:'middle',fs:12,w:600});
        r.steps.forEach((s,j)=>{const y=22+j*(bh+vg);const fs=(Math.max(s[0].length,s[1].length)*CW>cw-8)?10.5:11;
          g+=box(x,y,cw,bh,{stroke:j===1?'var(--acc)':'var(--line)'})+lines(x+cw/2,y+18,s,{a:'middle',fs:Math.max(11,fs)});if(j<3)g+=arrowV(x+cw/2,y+bh+2,y+bh+vg-1)})});}
    el.innerHTML=RD.svg(W,H,g,'FineWeb-Edu and Nemotron-CC: an LLM labeller grades a sample, a small student scores every page, a cut or buckets decide');
  }
  // DSIR: median length of the selected 10% against the pool (Advanced A7)
  function dsir(){
    const el=$('qc-dsir'); if(!el||!D.dsir)return;
    const t=D.dsir.targets, W=Math.min(RD.width(el),700), pool=t.wiki.pool_median_tokens;
    const rows=[{l:'Pool: 50,000 FineWeb rows',v:pool,c:'var(--dim)'},
      {l:'toward Wikipedia',v:t.wiki.selected_median_tokens,rho:t.wiki.spearman_logw_length,c:'var(--c1)'},
      {l:'toward OH-2.5 + ELI5',v:t.oh_eli5.selected_median_tokens,rho:t.oh_eli5.spearman_logw_length,c:'var(--c2)'},
      {l:'toward FineWeb-Edu',v:t.fwedu.selected_median_tokens,rho:t.fwedu.spearman_logw_length,c:'var(--c3)'}];
    const mx=1800, L=4, iw=W-L-70, rh=40; let g='';
    const X=v=>L+v/mx*iw;
    rows.forEach((r,i)=>{const y=i*rh;g+=T(L,y+13,r.l+(r.rho!=null?',  ρ = '+r.rho.toFixed(2):''),{fs:11,fill:r.rho!=null?'var(--ink)':'var(--mute)'});
      g+='<rect x="'+L+'" y="'+(y+18)+'" width="'+(X(r.v)-L).toFixed(1)+'" height="14" rx="3" fill="'+r.c+'"/>'+T(X(r.v)+5,y+30,r.v.toLocaleString('en-GB'),{fs:11,w:600})});
    const px=X(pool);g+='<line x1="'+px+'" x2="'+px+'" y1="16" y2="'+(rows.length*rh)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>';
    el.innerHTML=RD.svg(W,rows.length*rh+4,g,'Median length of the pages DSIR selects toward three targets, against the pool');
  }
  // gradient alignment, illustrative (Reading, section 6)
  function grad(){
    const el=$('qc-grad'); if(!el)return;
    const W=Math.min(RD.width(el),540), H=245, ox=W*0.42, oy=128, R=Math.min(100,W*0.25);
    const ar=(deg,len,col,sw,lab,sub,anc,below)=>{const a=deg*Math.PI/180,x=ox+Math.cos(a)*len,y=oy-Math.sin(a)*len;
      let s='<line x1="'+ox+'" y1="'+oy+'" x2="'+x.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="'+col+'" stroke-width="'+sw+'"/>';
      const hx=Math.cos(a),hy=-Math.sin(a),px=-hy,py=hx;
      s+='<path d="M'+x.toFixed(1)+' '+y.toFixed(1)+' L'+(x-hx*9+px*4).toFixed(1)+' '+(y-hy*9+py*4).toFixed(1)+' L'+(x-hx*9-px*4).toFixed(1)+' '+(y-hy*9-py*4).toFixed(1)+'Z" fill="'+col+'"/>';
      const tx=ox+Math.cos(a)*(len+10),ty=oy-Math.sin(a)*(len+10);
      if(below){const bx=x-6,by=y+22;s+=T(bx,by,lab,{a:'start',fs:11,w:600,fill:col})+T(bx,by+14,sub,{a:'start',fs:11,fill:'var(--mute)'});return s}
      s+=T(tx,ty-2,lab,{a:anc,fs:11,w:600,fill:col})+T(tx,ty+13,sub,{a:anc,fs:11,fill:'var(--mute)'});return s};
    let g='<circle cx="'+ox+'" cy="'+oy+'" r="3" fill="var(--ink)"/>';
    g+=ar(63.4,R*0.7,'var(--acc)',3,'','','end');
    g+=T(ox-14,oy-R*0.55,'target (1, 2)',{a:'end',fs:11,w:600,fill:'var(--acc)'})+T(ox-14,oy-R*0.55+14,'task gradient',{a:'end',fs:11,fill:'var(--mute)'});
    g+=ar(56.3,R*1.0,'var(--good)',2,'A (2, 3): cos 0.99','lowers target loss','start');
    g+=ar(-26.6,R*0.7,'var(--mute)',2,'B (2, −1): cos 0','little effect','start');
    g+=ar(236.3,R*0.9,'var(--bad)',2,'C (−2, −3): cos −0.99','raises target loss','end',true);
    el.innerHTML=RD.svg(W,H,g,'Illustrative gradients: a target direction and three candidates with their cosines');
  }
  // Nemotron-CC rebuilt ensemble: confusion matrix (Advanced A5)
  function nemo(){
    const el=$('qc-nemo');if(!el||!D.nemo)return;
    const L=D.nemo.levels,M=D.nemo.conf,W=Math.min(RD.width(el),560),lab=W<420?78:104,cell=Math.min(70,(W-lab-8)/5),H=cell*5+36;
    let g='',mx=0;M.forEach(r=>r.forEach(v=>{if(v>mx)mx=v}));
    L.forEach((l,j)=>{g+=T(lab+cell*j+cell/2,16,l.replace('medium-','med-'),{a:'middle',fs:10.5})});
    M.forEach((r,i)=>{g+=T(lab-6,30+cell*i+cell/2+4,L[i].replace('medium-','med-'),{a:'end',fs:10.5});
      r.forEach((v,j)=>{const x=lab+cell*j,y=30+cell*i;g+='<rect x="'+x+'" y="'+y+'" width="'+(cell-2)+'" height="'+(cell-2)+'" rx="3" fill="'+(i===j?'var(--good)':'var(--acc)')+'" fill-opacity="'+(0.08+0.8*v/mx).toFixed(2)+'"/>'+T(x+cell/2-1,y+cell/2+4,v,{a:'middle',fs:11.5,w:i===j?600:400})})});
    el.innerHTML=RD.svg(W,H,g,'Confusion matrix of the rebuilt Nemotron-CC ensemble against published levels');
  }
  // repetition calculator (Advanced A10)
  let repOn=false;
  function rep(){
    const rc=$('qc-rep-ctl');if(!rc||!D.rep)return;
    if(!repOn){repOn=true;
      rc.innerHTML='<label>Pool after dedup (trillion tokens) <input type="number" id="qc-rep-p" value="15" min="0.1" step="0.5"></label><label>Keep share <b id="qc-rep-kv">10%</b><input type="range" id="qc-rep-k" min="1" max="100" value="10"></label><label>Training tokens (trillion) <input type="number" id="qc-rep-t" value="15" min="0.1" step="0.5"></label>';
      rc.addEventListener('input',rep)}
    const R=D.rep.rstar;
    const P=+$('qc-rep-p').value||15,k=+$('qc-rep-k').value/100,Tt=+$('qc-rep-t').value||15;
    $('qc-rep-kv').textContent=Math.round(k*100)+'%';
    const U=P*k,ep=Tt/U,Rr=Math.max(0,ep-1),Deff=U+U*R*(1-Math.exp(-Rr/R));
    $('qc-rep-out').innerHTML=RD.stat('Unique tokens kept',U.toFixed(2)+'T','pool x keep share')+RD.stat('Epochs needed',ep.toFixed(1),ep>4?'beyond about 4, each repeat is worth clearly less':'repeats nearly as good as new')+
      RD.stat('Effective tokens',Deff.toFixed(2)+'T',(100*Deff/Tt).toFixed(0)+'% of the '+Tt+'T trained (Muennighoff fit)');
    const el=$('qc-rep-svg');if(!el)return;const W=Math.min(RD.width(el),640),H=170,Lm=46,iw=W-Lm-12,ih=H-46;
    let pts=[];for(let q=1;q<=100;q++){const u=P*q/100,e=Tt/u,rr=Math.max(0,e-1),d=u+u*R*(1-Math.exp(-rr/R));pts.push((Lm+(q-1)/99*iw).toFixed(1)+','+(10+ih-Math.min(1,d/Tt)*ih).toFixed(1))}
    let g='<rect x="'+Lm+'" y="10" width="'+iw+'" height="'+ih+'" fill="none" stroke="var(--line)"/><polyline fill="none" stroke="var(--acc)" stroke-width="2" points="'+pts.join(' ')+'"/>';
    const xk=Lm+(k*100-1)/99*iw;g+='<line x1="'+xk+'" x2="'+xk+'" y1="10" y2="'+(10+ih)+'" stroke="var(--ink)" stroke-dasharray="3 3"/>';
    [0,0.5,1].forEach(v=>g+=T(Lm-5,10+ih-v*ih+4,(v*100)+'%',{a:'end',fs:10.5}));[1,25,50,75,100].forEach(v=>g+=T(Lm+(v-1)/99*iw,H-20,v+'%',{a:v===100?'end':v===1?'start':'middle',fs:10.5}));
    g+=T(Lm+iw/2,H-4,'keep share of the pool',{a:'middle',fs:11})+T(Lm+6,24,'effective / trained tokens',{fs:11,fill:'var(--acc)'});
    el.innerHTML=RD.svg(W,H,g,'Effective tokens as a share of training tokens against keep share');
  }
  // Qwen3-1.7B perplexity histogram on 2,000 FineWeb rows, FineWeb-Edu keeps in green (Advanced A6)
  function qwen(){
    const el=$('qc-qwen');if(!el||!D.qwen17_hist)return;
    const h=D.qwen17_hist,e=D.qwen17_hist_edu||[],W=Math.min(RD.width(el),640),H=170,L=40,R=12,Tp=10,B=34,iw=W-L-R,ih=H-Tp-B,mx=Math.max(...h),bw=iw/h.length;
    let g='<rect x="'+L+'" y="'+Tp+'" width="'+iw+'" height="'+ih+'" fill="none" stroke="var(--line)"/>';
    h.forEach((c,i)=>{const x=L+i*bw,hh=c/mx*ih,he=(e[i]||0)/mx*ih;g+='<rect x="'+(x+1).toFixed(1)+'" y="'+(Tp+ih-hh).toFixed(1)+'" width="'+(bw-2).toFixed(1)+'" height="'+hh.toFixed(1)+'" fill="var(--acc)" opacity=".45"/>';
      if(he>0)g+='<rect x="'+(x+1).toFixed(1)+'" y="'+(Tp+ih-he).toFixed(1)+'" width="'+(bw-2).toFixed(1)+'" height="'+he.toFixed(1)+'" fill="var(--good)"/>'});
    [[0,'1'],[1,'10'],[2,'100'],[3,'1,000']].forEach(([v,t])=>g+=T(L+v/3*iw,H-B+14,t,{a:v===3?'end':v===0?'start':'middle',fs:10.5}));
    g+=T(L-5,Tp+10,mx,{a:'end',fs:10.5})+T(L+iw/2,H-4,'perplexity (log scale)',{a:'middle',fs:11});
    el.innerHTML=RD.svg(W,H,g,'Histogram of Qwen3-1.7B perplexity on 2,000 FineWeb rows');
  }
  // Nemotron-CC levels: share passing DCLM's and FineWeb-Edu's cut (Advanced A11)
  function hbars(id,rows){const el=$(id);if(!el)return;
    el.innerHTML=rows.map(r=>'<div class="row"><span class="nm">'+r.nm+'</span><span class="track"><span class="fill" style="width:'+(100*Math.min(1,r.v)).toFixed(1)+'%;background:'+r.c+'"></span></span><span class="val">'+r.val+'</span></div>').join('')}
  function nemoLevels(){const m=D.nemo_median;if(!m)return;const B=['high','medium-high','medium','medium-low','low'];
    hbars('q-nemo-dclm',B.map(b=>({nm:b,v:m[b].dclm_pass,c:'var(--c2)',val:pct(m[b].dclm_pass,0)+' <span class="small mute">median P '+m[b].dclm.toFixed(3)+'</span>'})));
    hbars('q-nemo-edu',B.map(b=>({nm:b,v:m[b].edu_pass,c:'var(--c1)',val:pct(m[b].edu_pass,0)+' <span class="small mute">median '+m[b].edu.toFixed(2)+'</span>'})))}
  // CCNet perplexity histogram with head / middle / tail cut-offs (Advanced A8)
  function ccnet(){const el=$('q-cc-hist');if(!el||!D.cc_ppl)return;const W=Math.min(RD.width(el),640),H=200,ml=36,mr=10,mt=10,mb=34;
    const lo=1.5,hi=4,nb=50,h=new Array(nb).fill(0);D.cc_ppl.forEach(p=>{if(p==null)return;const v=Math.log10(p);const k=Math.max(0,Math.min(nb-1,Math.floor((v-lo)/(hi-lo)*nb)));h[k]++});
    const mx=Math.max(...h),xs=v=>ml+(v-lo)/(hi-lo)*(W-ml-mr),bw=(W-ml-mr)/nb;let b='';
    h.forEach((c,k)=>{const v=lo+(k+0.5)*(hi-lo)/nb,p=Math.pow(10,v);const col=p<340?'var(--c3)':p<520?'var(--c5)':'var(--dim)';const y=mt+(1-c/mx)*(H-mt-mb);b+='<rect x="'+(ml+k*bw+0.5)+'" y="'+y+'" width="'+(bw-1)+'" height="'+(H-mb-y)+'" fill="'+col+'"/>'});
    [50,100,200,340,520,1000,3000].forEach(p=>b+=T(xs(Math.log10(p)),H-mb+13,p,{a:'middle',fs:10}));
    [340,520].forEach(p=>b+='<line x1="'+xs(Math.log10(p))+'" x2="'+xs(Math.log10(p))+'" y1="'+mt+'" y2="'+(H-mb)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>');
    b+=T((ml+W)/2,H-2,'CCNet perplexity (log scale)',{a:'middle',fs:10.5});
    el.innerHTML=RD.svg(W,H,b,'Histogram of CCNet perplexity on the older pages\' 2,617 documents')}
  const read=()=>{llmg();grad()}, adv=()=>{dsir();nemo();rep();qwen();nemoLevels();ccnet()};
  RD.onRender(read);RD.onResize(read);read();
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(adv);adv();
  let rt=0;addEventListener('resize',()=>{const a=$('t-adv');if(!a||a.hidden)return;clearTimeout(rt);rt=setTimeout(adv,60)});

  // A12: SmolLM2 Table 1, FineWeb-Edu against DCLM-baseline (1.7B, 350B tokens each), from the topic root's section 5
  function smol(){const el=document.getElementById('rd-smol-bars');if(!el)return;
    const D=[['MMLU',37.5,35.5],['ARC',57.5,53.5],['OpenBookQA',41.9,40.8],['HellaSwag',60.1,62.3],['CommonsenseQA',36.2,40.1],['PIQA',76.2,76.9]];
    const row=(n,v,w,c)=>'<div class="row'+(w?' hl':'')+'"><span class="nm">'+n+'</span><span class="track"><span class="fill" style="width:'+(100*v/80).toFixed(1)+'%;background:var('+c+')"></span></span><span class="val">'+v.toFixed(1)+'</span></div>';
    el.innerHTML=D.map(r=>row(r[0]+': FineWeb-Edu',r[1],r[1]>r[2],'--c3')+row(r[0]+': DCLM',r[2],r[2]>r[1],'--c1')).join('')}
  smol();
})();
