// ---- Advanced tab, part 3: filters (A6), the MMR chart (A7) and the place of the evidence (A8)
(function(){
  const $=id=>document.getElementById(id),D=RP.D,E=RP.esc,f3=RP.f3,pct=RP.pct;
  // 6.2 post-filter arithmetic
  function kept(){const el=$('rp-kept-chart');const F=D.root_filter;if(!F)return;
    const G=Object.keys(F.groups).map(Number).sort((a,b)=>a-b),Ks=[10,30,100,1000],cols={10:'var(--c1)',30:'var(--c2)',100:'var(--c3)',1000:'var(--c4)'};
    const w=Math.min(860,RP.W(el)),h=230,m={l:34,r:12,t:10,b:34};const lx=s=>Math.log10(s);
    const xs=G.map(g=>1/g);const x0=lx(0.01),x1=lx(1);const X=s=>m.l+(w-m.l-m.r)*(lx(s)-x0)/(x1-x0),Y=v=>m.t+(h-m.t-m.b)*(1-v/10);
    let b='';[0,2,4,6,8,10].forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(w-m.r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RP.t(m.l-4,Y(v)+4,String(v),{a:'end',fs:10,fill:'var(--mute)'})});
    [0.01,0.02,0.05,0.1,0.2,0.5,1].forEach(s=>b+=RP.t(X(s),h-m.b+14,(100*s)+'%',{a:'middle',fs:10,fill:'var(--mute)'}));
    b+=RP.t((m.l+w)/2,h-4,'share of the corpus the user may see (s)',{a:'middle',fs:10.5,fill:'var(--mute)'});
    Ks.forEach(K=>{const pts=[];for(let e=-2;e<=0.001;e+=0.02){const s=Math.pow(10,e);pts.push(X(s)+','+Y(Math.min(10,K*s)))}
      b+='<polyline fill="none" stroke="'+cols[K]+'" stroke-width="1.6" stroke-dasharray="5 3" points="'+pts.join(' ')+'"/>';
      G.forEach(g=>{const v=F.groups[g].post[String(K)];if(v)b+='<circle cx="'+X(1/g)+'" cy="'+Y(v.returned_mean)+'" r="4" fill="'+cols[K]+'"><title>K '+K+', s '+(100/g)+'%: '+v.returned_mean+' returned</title></circle>'})});
    el.innerHTML=RP.svg(w,h,b,'Post-filter survivors against K times s')+'<div class="rp-leg">'+Ks.map(K=>'<span><i style="background:'+cols[K]+'"></i>top K = '+K+'</span>').join('')+'</div>'}
  const MM=D.mmr||{};
  // 7.2 MMR chart
  const ms={m:'hp'};const lk=(R,l)=>R[String(l)]||R[(+l).toFixed(1)];
  function mmr(){const el=$('rp-mmr-chart');if(!MM.lambdas)return;const L=MM.lambdas;let series,lab,max;
    if(ms.m==='hp'){series=[['bge-small',MM['hotpotqa_bge-small'],'var(--c1)'],['Qwen3-Embedding',MM['hotpotqa_qwen3-emb-0.6b'],'var(--c2)']].map(([n,R,c])=>[n,L.map(l=>lk(R,l)['both_gold@5']),c]);lab='questions (of 200) with both gold paragraphs in the top 5';max=200}
    else{const ds=ms.m==='nf'?'nfcorpus':'scifact';series=[['bge-small',MM[ds+'_bge-small'],'var(--c1)'],['Qwen3-Embedding',MM[ds+'_qwen3-emb-0.6b'],'var(--c2)']].map(([n,R,c])=>[n,L.map(l=>lk(R,l).ndcg10),c]);lab='nDCG@10';max=null}
    const w=Math.min(860,RP.W(el)),h=210,m={l:40,r:12,t:10,b:34};const all=series.flatMap(s=>s[1]);const y1=max||Math.ceil(Math.max(...all)*20)/20,y0=max?0:Math.floor(Math.min(...all)*20)/20;
    const X=i=>m.l+(w-m.l-m.r)*i/(L.length-1),Y=v=>m.t+(h-m.t-m.b)*(1-(v-y0)/(y1-y0));let b='';
    for(let k=0;k<=4;k++){const v=y0+(y1-y0)*k/4;b+='<line x1="'+m.l+'" x2="'+(w-m.r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RP.t(m.l-4,Y(v)+4,max?Math.round(v):v.toFixed(2),{a:'end',fs:10,fill:'var(--mute)'})}
    L.forEach((l,i)=>b+=RP.t(X(i),h-m.b+14,'λ '+l,{a:'middle',fs:10,fill:'var(--mute)'}));b+=RP.t((m.l+w)/2,h-4,lab,{a:'middle',fs:10.5,fill:'var(--mute)'});
    series.forEach(([n,v,c])=>{b+='<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+v.map((y,i)=>X(i)+','+Y(y)).join(' ')+'"/>'+v.map((y,i)=>'<circle cx="'+X(i)+'" cy="'+Y(y)+'" r="3" fill="'+c+'"/>').join('')});
    el.innerHTML=RP.svg(w,h,b,'MMR lambda sweep')+'<div class="rp-leg">'+series.map(([n,,c])=>'<span><i style="background:'+c+'"></i>'+n+'</span>').join('')+'</div>'}
  RD.seg($('rp-mmr-ds'),m=>{ms.m=m;mmr()});
  // 8 where the evidence stands in the prompt
  const PA=(D.prompt_asm||{}).results;
  function pos(){const el=$('rp-pa-pos');const P=PA&&PA.pos;if(!P)return;
    const rows=[];[5,10].forEach(k=>['first','middle','last'].forEach(p=>{const v=P['k'+k+'-'+p];if(v)rows.push({name:'k = '+k+', gold '+p,v:v.strict/v.n,color:k===5?'var(--c1)':'var(--c2)'})}));
    el.innerHTML=RP.bars(rows,1,v=>(100*v).toFixed(1)+'%')+'<p class="small mute">Share strictly right of '+(P['k5-first']||{}).n+' claims; distractors are the reranker\'s highest-ranked non-evidence abstracts. <span class="meas">measured</span></p>'}
  RD.onRender(()=>{kept();mmr();pos()},'t-adv');RD.onResize(()=>{kept();mmr();pos()},'t-adv');
  // figures inside a closed box are drawn at their real width when the box is opened
  document.querySelectorAll('#t-adv details').forEach(d=>d.addEventListener('toggle',()=>{if(d.open)dispatchEvent(new Event('resize'))}));
})();
