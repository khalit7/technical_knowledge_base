// ---- Lesson 7's figures: the classifier diagram, the fastText stepper, the score histogram, keep rates by kind of site,
// the strongest pushes, the runs as dots, and Advanced A3's table. Data: window.QL7 (22_js_ql_data.js, from src/lesson/make_data.py) ----
(function(){
  const D=window.QL7;if(!D)return;
  const T=RD.t,S=RD.svg,esc=RD.esc;
  const W=el=>Math.max(260,Math.min(RD.width(el),640));
  const f=(x,n)=>Number(x).toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n});
  const pc=x=>f(100*x,1)+'%';
  const box=(x,y,w,h,fill,stroke)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="'+fill+'" stroke="'+(stroke||'var(--line)')+'"/>';
  const arrow=(x1,y1,x2,y2)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="var(--mute)" stroke-width="1.6" marker-end="url(#qlar)"/>';
  const defs='<defs><marker id="qlar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';

  // 1) the classifier: two piles train it, the pool is scored and cut
  function dia(){const el=document.getElementById('ql-dia');if(!el)return;const w=W(el),h=300,c=w/2;let b=defs;
    const bw=Math.min(190,(w-30)/2);
    b+=box(8,8,bw,62,'color-mix(in srgb,var(--good) 14%,var(--card))','var(--good)')+T(8+bw/2,30,'Positives, label hq',{a:'middle',fs:13,w:600})+T(8+bw/2,48,'~200,000 OH-2.5 + ELI5',{a:'middle',fs:11.5})+T(8+bw/2,62,'chat answers, forum answers',{a:'middle',fs:11,fill:'var(--mute)'});
    b+=box(w-8-bw,8,bw,62,'color-mix(in srgb,var(--bad) 12%,var(--card))','var(--bad)')+T(w-8-bw/2,30,'Negatives, label cc',{a:'middle',fs:13,w:600})+T(w-8-bw/2,48,'~200,000 random pool pages',{a:'middle',fs:11.5})+T(w-8-bw/2,62,"DCLM's pool, after rules",{a:'middle',fs:11,fill:'var(--mute)'});
    b+=arrow(8+bw/2,72,c-30,100)+arrow(w-8-bw/2,72,c+30,100);
    b+=box(c-95,102,190,40,'var(--acc2)','var(--acc)')+T(c,121,'fastText classifier',{a:'middle',fs:13,w:600})+T(c,136,'linear: one row of 100 numbers per word',{a:'middle',fs:11,fill:'var(--mute)'});
    b+=box(8,160,w-16,40,'var(--soft)')+T(c,177,'Our pool: 208,398 pages, each gets a score P(hq)',{a:'middle',fs:12.5,w:600})+T(c,192,'definition page 0.636 · cashback page 0.00001',{a:'middle',fs:11.5,fill:'var(--mute)'});
    b+=arrow(c,144,c,158)+arrow(c,202,c,222);
    const kw=(w-16)*0.1;
    b+='<rect x="8" y="224" width="'+(w-16)+'" height="30" rx="6" fill="var(--dim)" opacity=".55"/><rect x="8" y="224" width="'+kw+'" height="30" rx="6" fill="var(--good)"/>';
    b+=T(8+kw+8,243,'sorted by score: the top 10% (20,840 pages) is kept',{fs:12});
    b+=T(8,274,'kept: P(hq) ≥ 0.0146',{fs:11.5,fill:'var(--good)',w:600})+T(w-8,274,'removed: the other 187,558',{a:'end',fs:11.5,fill:'var(--mute)'});
    b+=T(c,294,'the score is used only to rank pages',{a:'middle',fs:11,fill:'var(--mute)'});
    el.innerHTML=S(w,h,b,'Diagram: positives and negatives train a fastText classifier, which scores every pool page; the top 10% is kept')}

  // 2) fastText on the definition page, six steps
  const P=D.pg,NT=64;
  const col=v=>{const a=Math.min(1,Math.abs(v)/260);return 'color-mix(in srgb,'+(v>=0?'var(--good)':'var(--bad)')+' '+Math.round(10+60*a)+'%,var(--card))'};
  const CAP=['The page joined into one line and cut at spaces: 158 words plus the end mark &lt;/s&gt;, 159 in all. Punctuation stays attached.',
    '155 words are in the vocabulary of 3,777,339 words; the 4 dashed ones are not and add nothing as words.',
    'Each known word pushes toward hq (green) or cc (red). Words alone: '+f(P.word_sum,1)+'. The title dash pushes '+f(-479.8,1)+'.',
    'Each of the 158 neighbouring pairs adds the push of its hash bucket: '+f(P.bigram_sum,1)+' in all; "such as" +209.6, three times.',
    'Average over N = '+P.n+' features (155 words + 158 pairs): logit = '+f(P.word_sum+P.bigram_sum,1)+' / '+P.n+' = '+f(P.logit,3)+'.',
    'P(hq) = σ('+f(P.logit,3)+') = '+f(P.p,3)+'. The top 10% of our pool starts at 0.0146: kept, 1,515th of 208,398.'];
  function ftDraw(i){const el=document.getElementById('ql-ftv');if(!el)return;let h='<div class="ql-tok">';
    for(let k=0;k<NT&&k<P.toks.length;k++){const t=P.toks[k],inv=P.inv[k];let st='',lab='';
      if(i>=1&&!inv)h+='<span class="unk" title="not in the vocabulary">'+esc(t)+'<i>&nbsp;</i></span>';
      else{let v=0;if(i===2)v=inv?P.wpush[P.inv.slice(0,k).filter(Boolean).length]:0;else if(i>=3)v=P.tokp[k];
        if(i>=2){st=' style="background:'+col(v)+'"';lab=(v>=0?'+':'')+Math.round(v)}
        h+='<span'+st+'>'+esc(t)+'<i>'+(lab||'&nbsp;')+'</i></span>'}}
    h+='<span>…<i>&nbsp;</i></span></div>';
    const st=[['words','159'],['in vocabulary',i>=1?'155':'?'],['word pushes',i>=2?f(P.word_sum,1):'?'],['pair pushes',i>=3?f(P.bigram_sum,1):'?'],['logit',i>=4?f(P.logit,3):'?'],['P(hq)',i>=5?f(P.p,3):'?']];
    h+='<div class="ql-sum">'+st.map(s=>'<div class="stat"><div class="k">'+s[0]+'</div><div class="v">'+s[1]+'</div></div>').join('')+'</div>';
    el.innerHTML=h;const c=document.getElementById('ql-ftcap');if(c)c.innerHTML='<b>Step '+(i+1)+' of 6.</b> '+CAP[i]}
  if(document.getElementById('ql-ftc'))RD.anim({card:'ql-ftc',ctl:'ql-ftctl',n:6,draw:ftDraw,label:'fastText step',list:'ql-sx-ft',ms:4200});

  // 3) histogram of DCLM's scores (log scale), with the two cuts
  function hist(){const el=document.getElementById('ql-hist');if(!el)return;const w=W(el),h=230,ml=40,mr=10,mt=12,mb=40;
    const E=D.hist.edges,C=D.hist.dclm,mx=Math.max(...C),x=v=>ml+(v-E[0])/(E[E.length-1]-E[0])*(w-ml-mr),y=c=>mt+(1-c/mx)*(h-mt-mb);let b='';
    const cut=Math.log10(D.cut10.dclm||0.01456),pub=Math.log10(0.018112);
    C.forEach((c,k)=>{const kept=E[k]>=cut-1e-9;b+='<rect x="'+(x(E[k])+0.5)+'" y="'+y(c)+'" width="'+Math.max(1,x(E[k+1])-x(E[k])-1)+'" height="'+(h-mb-y(c))+'" fill="'+(kept?'var(--good)':'var(--dim)')+'"/>'});
    for(let v=-6;v<=0;v++)b+=T(x(v),h-mb+14,v===0?'1':'10<tspan dy="-5" font-size="8">'+v+'</tspan>',{a:'middle',fs:10.5});
    b+='<line x1="'+x(cut)+'" x2="'+x(cut)+'" y1="'+mt+'" y2="'+(h-mb)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+T(x(cut)-4,mt+10,'top 10%: 0.0146',{a:'end',fs:10.5});
    b+='<line x1="'+x(pub)+'" x2="'+x(pub)+'" y1="'+(mt+16)+'" y2="'+(h-mb)+'" stroke="var(--c4)" stroke-dasharray="2 2"/>'+T(x(pub)+4,mt+26,"DCLM's 0.018112",{fs:10.5,fill:'var(--c4)'});
    b+=T((ml+w)/2,h-6,'P(hq), DCLM classifier, log scale',{a:'middle',fs:11});b+=T(ml-6,mt+8,'pages',{a:'end',fs:10.5,fill:'var(--mute)'});
    el.innerHTML=S(w,h,b,'Histogram of DCLM scores on the 208,398 pages; the kept top 10% in green')}

  // 4) keep rate by kind of site, three classifiers
  const KINDS=['com','org','edu','gov','io','uk','au','nz'],MOD=[['dclm',"DCLM's",'var(--c1)'],['ohe','ours, OH-2.5 + ELI5','var(--c5)'],['wiki','ours, Wikipedia','var(--c4)']];
  function tld(){const el=document.getElementById('ql-tld');if(!el)return;const w=W(el),rowh=34,mt=26,ml=48,mr=46,h=mt+KINDS.length*rowh+8,mx=0.30;let b='';
    const x=v=>ml+v/mx*(w-ml-mr);
    MOD.forEach((m,i)=>{b+='<rect x="'+(ml+i*Math.min(150,(w-ml)/3))+'" y="4" width="10" height="10" fill="'+m[2]+'"/>'+T(ml+i*Math.min(150,(w-ml)/3)+14,13,m[1],{fs:10.5})});
    b+='<line x1="'+x(0.1)+'" x2="'+x(0.1)+'" y1="'+(mt-4)+'" y2="'+(h-4)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>';
    KINDS.forEach((k,r)=>{const t=D.tld[k];if(!t)return;const y0=mt+r*rowh;b+=T(ml-6,y0+18,'.'+k,{a:'end',fs:12,w:600});
      MOD.forEach((m,i)=>{const v=t[m[0]];b+='<rect x="'+ml+'" y="'+(y0+2+i*9)+'" width="'+Math.max(1,x(v)-ml)+'" height="8" fill="'+m[2]+'"><title>'+m[1]+': '+pc(v)+' of '+t.pages.toLocaleString('en-US')+' pages</title></rect>'+T(x(v)+3,y0+9+i*9,pc(v),{fs:9.5,fill:'var(--mute)'})})});
    el.innerHTML=S(w,h,b,'Keep rate of each classifier by kind of site')}

  // 5) the strongest pushes
  let VM='dclm';
  function voc(){const el=document.getElementById('ql-voc');if(!el)return;const v=D.voc[VM],w=W(el),n=8,rh=19,h=(2*n)*rh+40,c=w/2;let b='';
    const rows=v.top.slice(0,n).concat(v.bot.slice(0,n).reverse()),mx=Math.max(...rows.map(r=>Math.abs(r[1])));
    rows.forEach((r,i)=>{const y=14+i*rh+(i>=n?14:0),len=Math.abs(r[1])/mx*(c-90);
      if(r[1]>=0)b+='<rect x="'+c+'" y="'+y+'" width="'+len+'" height="'+(rh-5)+'" fill="var(--good)" opacity=".8"/>'+T(c-6,y+11,esc(r[0]),{a:'end',fs:11.5})+T(c+len+4,y+11,'+'+f(r[1],0),{fs:10,fill:'var(--mute)'});
      else b+='<rect x="'+(c-len)+'" y="'+y+'" width="'+len+'" height="'+(rh-5)+'" fill="var(--bad)" opacity=".8"/>'+T(c+6,y+11,esc(r[0]),{fs:11.5})+T(c-len-4,y+11,f(r[1],0),{a:'end',fs:10,fill:'var(--mute)'})});
    b+='<line x1="'+c+'" x2="'+c+'" y1="8" y2="'+(h-20)+'" stroke="var(--line)"/>'+T(c,h-4,'push of one word (before averaging)',{a:'middle',fs:10.5,fill:'var(--mute)'});
    el.innerHTML=S(w,h,b,'Strongest word pushes of the '+VM+' classifier')}
  const vs=document.getElementById('ql-voc-seg');if(vs)RD.seg(vs,m=>{VM=m;voc()});

  // 6) the runs as dots: C4 bits per byte and ARC-Easy accuracy
  const RECS=[['first_wet','All pages','var(--mute)'],['first_wet_r','Random 10%','var(--c1)'],['first_wet_q',"DCLM's top 10%",'var(--c2)'],['l7_ohe','Ours, OH+ELI5','var(--c5)'],['l7_wiki','Ours, Wikipedia','var(--c4)']];
  function dots(){const el=document.getElementById('ql-dots');if(!el)return;const w=W(el),rh=28,mt=10,h=mt+RECS.length*rh+44,ml=Math.min(118,w*0.3),gap=22,pw=(w-ml-gap-8)/2;let b='';
    const panel=(x0,m,lo,hi,lab,ch)=>{const x=v=>x0+(v-lo)/(hi-lo)*pw;let s='<rect x="'+x0+'" y="'+mt+'" width="'+pw+'" height="'+(RECS.length*rh)+'" fill="var(--soft)" rx="4"/>';
      [[lo,'start'],[(lo+hi)/2,'middle'],[hi,'end']].forEach(([v,an])=>s+=T(x(v),mt+RECS.length*rh+14,f(v,2),{a:an,fs:10}));
      if(ch!=null)s+='<line x1="'+x(ch)+'" x2="'+x(ch)+'" y1="'+mt+'" y2="'+(mt+RECS.length*rh)+'" stroke="var(--bad)" stroke-dasharray="3 3"/>';
      RECS.forEach((r,i)=>{(D.runs[r[0]]||[]).forEach(z=>{if(!z)return;s+='<circle cx="'+x(z[m])+'" cy="'+(mt+i*rh+rh/2)+'" r="5" fill="'+r[2]+'" stroke="var(--card)"><title>'+r[1]+': '+f(z[m],3)+'</title></circle>'})});
      s+=T(x0+pw/2,mt+RECS.length*rh+30,lab,{a:'middle',fs:10.5,fill:'var(--mute)'});return s};
    RECS.forEach((r,i)=>{const have=(D.runs[r[0]]||[]).some(z=>z);b+=T(ml-8,mt+i*rh+rh/2+4,r[1]+(have?'':' *'),{a:'end',fs:11,fill:have?'var(--ink)':'var(--mute)'})});
    b+=panel(ml,'bpb_c4_domains',1.40,1.56,'C4 bits per byte (lower is better)',null)+panel(ml+pw+gap,'arc_easy_acc',0.24,0.34,'ARC-Easy accuracy (chance 0.25)',0.25);
    el.innerHTML=S(w,h,b,'Final C4 bits per byte and ARC-Easy accuracy, one dot per seed')}

  // 7) Advanced A3: every result
  function allres(){const el=document.getElementById('ql-allres');if(!el)return;
    const R=[['first_wet','All pages of the first pipeline (0.54 epochs)'],['first_wet_r','Random control, 10% of tokens'],['first_wet_q',"DCLM's top 10%"],['l7_ohe','Ours, OH-2.5 + ELI5, top pages'],['l7_wiki','Ours, Wikipedia, top pages'],['l7_dclm30',"DCLM's top 30% (1 seed)"],['l7_rand30','Random control, 30% (1 seed)']];
    const M=[['bpb_c4_domains','bpb C4',null],['bpb_wikipedia','bpb Wikipedia',null],['bpb_fineweb_edu','bpb FineWeb-Edu',null],['bpb_ohe_like','bpb held-out OH-2.5 + ELI5',null],
      ['hellaswag_acc','HellaSwag acc',0.25],['arc_easy_acc','ARC-Easy acc',0.25],['piqa_acc','PIQA acc',0.5],['sciq_acc','SciQ acc',0.25],
      ['hellaswag_pc','HellaSwag P(right)',0.25],['arc_easy_pc','ARC-Easy P(right)',0.25],['piqa_pc','PIQA P(right)',0.5],['sciq_pc','SciQ P(right)',0.25]];
    let h='<div class="tw"><table class="ql-t"><tr><th>Measure (chance)</th>'+R.map(r=>'<th class="n">'+r[1]+'</th>').join('')+'</tr>';
    M.forEach(m=>{h+='<tr><td>'+m[1]+(m[2]!=null?' ('+m[2]+')':'')+'</td>'+R.map(r=>{const v=(D.runs[r[0]]||[]).map(z=>z&&z[m[0]]!=null?f(z[m[0]],3):(z?'not measured':'training'));return '<td class="n">'+v.join('<br>')+'</td>'}).join('')+'</tr>'});
    h+='</table></div>';
    const CM=[['q_vs_r',"DCLM's top 10% against random control"],['ohe_vs_r','Ours OH-2.5 + ELI5 against random control'],['wiki_vs_r','Ours Wikipedia against random control'],['wiki_vs_ohe','Ours Wikipedia against ours OH-2.5 + ELI5'],['q_vs_first',"DCLM's top 10% against all pages once"],['r_vs_first','Random control against all pages once']];
    h+='<p class="small"><b>Gaps in pooled spreads</b> (first recipe minus second; verdict for the first):</p><div class="tw"><table class="ql-t"><tr><th>Comparison</th>'+M.filter(m=>m[0]!=='bpb_ohe_like').map(m=>'<th class="n">'+m[1]+'</th>').join('')+'</tr>';
    CM.forEach(c=>{const x=D.cmp&&D.cmp[c[0]];h+='<tr><td>'+c[1]+'</td>'+M.filter(m=>m[0]!=='bpb_ohe_like').map(m=>{if(!x)return '<td class="n ct">training</td>';const g=x[m[0]];
      return '<td class="n '+(g.verdict==='better'?'ok':g.verdict==='worse'?'no':'ct')+'">'+(g.gap>=0?'+':'')+f(g.gap,1)+'<br>'+g.verdict+'</td>'}).join('')+'</tr>'});
    el.innerHTML=h+'</table></div>'}

  const all=()=>{dia();hist();tld();voc();dots()};
  RD.onRender(all);RD.onResize(all);all();allres();
})();
