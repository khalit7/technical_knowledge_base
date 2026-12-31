// ---- Reading tab figures (lesson 8). Data: window.LG (22_js_lg_data.js, from data/lg_data.json) ----
(function(){
  if(!window.LG||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,L=window.LG;
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+' fill="'+(o.c||'var(--ink)')+'">'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
  const f=(x,d)=>(+x).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
  const ROW={random:['random pages','--mute'],fasttext:['fastText top 10%','--c1'],llm:['LLM-graded','--c3'],ppl_low:['perplexity, low','--c2'],ppl_mid:['perplexity, middle','--c5'],ppl_high:['perplexity, high','--c4'],dsir:['DSIR toward Wikipedia','--c6']};

  // opening: two pages, four selectors' verdicts
  function open(){const el=$('lg-open');if(!el||!L.open)return;
    el.innerHTML=L.open.map(p=>'<div class="lg-pg"><div class="hd"><b>'+esc(p.title)+'</b><span class="mute">'+f(p.tokens)+' tokens</span></div><pre>'+esc(p.text)+'</pre><div class="lg-sc">'+
      p.marks.map(m=>'<div><span class="k">'+esc(m[0])+'</span><br><span class="'+(m[2]?'y':'n')+'">'+(m[2]?'\u2713 ':'\u2717 ')+esc(m[1])+'</span></div>').join('')+'</div></div>').join('')}

  // section 1: one pool, each selector sorts it, the same budget
  function frame(){const el=$('lg-frame');if(!el)return;const W=RD.width(el),S=L.sel||{};
    const K=['fasttext','random','llm','ppl_low','ppl_mid','dsir'].filter(k=>S[k]),lab=Math.min(150,W*0.36),x0=lab+6,x1=W-70,rh=30,top=34,h=top+K.length*rh+72;
    let s=T(0,14,'pool: '+f(L.pool_pages||208398)+' pages',{w:650,fs:12.5})+T(W,14,'pages kept',{a:'end',c:'var(--mute)',fs:11.5});
    s+=T(x0,28,'share of the pool\u2019s pages kept',{c:'var(--mute)',fs:11});
    K.forEach((k,i)=>{const y=top+i*rh,r=S[k],c=ROW[k][1],w=(x1-x0)*r.share_pages/0.4;
      s+=T(lab,y+16,ROW[k][0],{a:'end',fs:12.5});
      s+='<rect x="'+x0+'" y="'+(y+4)+'" width="'+(x1-x0)+'" height="16" rx="4" fill="var(--soft)"/><rect x="'+x0+'" y="'+(y+4)+'" width="'+w.toFixed(1)+'" height="16" rx="4" fill="var('+c+')"/>';
      s+=T(x0+w+5,y+16,(100*r.share_pages).toFixed(1)+'%',{fs:11.5,c:'var(--mute)'})+T(W,y+16,f(r.pages),{a:'end',fs:12})});
    const yb=top+K.length*rh+8;s+=T(x0,yb+10,'0%',{c:'var(--mute)',fs:11,a:'middle'})+T(x1,yb+10,'40%',{c:'var(--mute)',fs:11,a:'middle'});
    s+=T(0,yb+28,'median page in tokens:',{c:'var(--mute)',fs:11});K.forEach((k,i)=>{s+=T((i%3)*W/3,yb+44+Math.floor(i/3)*15,ROW[k][0].split(/[ ,]/)[0]+' '+f(S[k].median_tokens),{c:'var(--mute)',fs:11})});
    el.innerHTML=svg(W,h,s,'Pages each selector keeps for the same tokens')}

  // section 2: the prompt and the grades
  function prompt(){const el=$('lg-prompt');if(!el||!L.prompt)return;el.innerHTML=esc(L.prompt).replace('&lt;EXAMPLE&gt;','<b>&lt;EXAMPLE&gt;</b>')}
  function grades(){const el=$('lg-grades');if(!el||!L.grade_counts)return;const G=L.grade_counts,n=Object.values(G).reduce((a,b)=>a+b,0),mx=Math.max(...Object.values(G));
    el.innerHTML='<div class="lg-bars">'+[0,1,2,3,4,5].map(g=>'<div class="row'+(g>=3?' hl':'')+'"><span class="nm">grade '+g+'</span><span class="track"><span class="fill" style="width:'+(100*G[g]/mx).toFixed(1)+'%;background:var('+(g>=3?'--good':'--dim')+')"></span></span><span class="val">'+f(G[g])+'</span></div>').join('')+'</div>'+
      '<div class="small mute">'+f(n)+' grades; '+(100*[3,4,5].reduce((a,g)=>a+G[g],0)/n).toFixed(1)+'% at 3 or more</div>'}

  // section 3: the student against the labeller on held-out pages
  function stconf(){const el=$('lg-stconf');if(!el||!L.student||!L.student.test_conf)return;const C=L.student.test_conf,W=RD.width(el),c=Math.min(44,(W-90)/6),x0=70,y0=36,mx=Math.max(...C.flat());
    let s=T(x0+3*c,14,'student\u2019s rounded grade',{a:'middle',c:'var(--mute)',fs:11.5});
    for(let b=0;b<6;b++)s+=T(x0+b*c+c/2,y0-6,b,{a:'middle',fs:11.5});
    for(let a=0;a<6;a++){s+=T(x0-8,y0+a*c+c/2+4,'labeller '+a,{a:'end',fs:11.5});
      for(let b=0;b<6;b++){const v=C[a][b],al=v?0.12+0.78*Math.sqrt(v/mx):0;
        s+='<rect x="'+(x0+b*c+1)+'" y="'+(y0+a*c+1)+'" width="'+(c-2)+'" height="'+(c-2)+'" rx="3" fill="'+(a===b?'var(--good)':'var(--c1)')+'" fill-opacity="'+al.toFixed(2)+'" stroke="var(--line)"/>';
        if(v)s+=T(x0+b*c+c/2,y0+a*c+c/2+4,v,{a:'middle',fs:10.5,c:al>0.55?'#fff':'var(--ink)'})}}
    el.innerHTML=svg(W,y0+6*c+6,s,'Held-out pages: labeller grade against student grade')}

  // section 4: perplexity histogram with the three bands
  function pplhist(){const el=$('lg-pplhist');if(!el||!L.ppl_hist)return;const H=L.ppl_hist,W=RD.width(el),h=190,x0=8,x1=W-8,yb=150,e=H.edges,lo=e[0],hi=e[e.length-1],X=v=>x0+(v-lo)/(hi-lo)*(x1-x0),mx=Math.max(...H.counts);
    let s='';const B=L.ppl_bands||{};
    Object.entries(B).forEach(([k,r])=>{const a=X(Math.log10(r[0])),b=X(Math.log10(r[1]));s+='<rect x="'+a.toFixed(1)+'" y="18" width="'+Math.max(2,b-a).toFixed(1)+'" height="'+(yb-18)+'" fill="var('+ROW[k][1]+')" fill-opacity=".16"/>'+T((a+b)/2,14,ROW[k][0].replace('perplexity, ',''),{a:'middle',fs:11,c:'var('+ROW[k][1]+')',w:650})});
    H.counts.forEach((v,i)=>{const a=X(e[i]),b=X(e[i+1]),y=yb-(yb-24)*v/mx;s+='<rect x="'+a.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(1,b-a-1).toFixed(1)+'" height="'+(yb-y).toFixed(1)+'" fill="var(--acc)" opacity=".75"/>'});
    s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+yb+'" y2="'+yb+'" stroke="var(--line)"/>';
    [3,10,30,100,300,1000,3000].forEach(v=>{const l=Math.log10(v);if(l<lo||l>hi)return;s+='<line x1="'+X(l).toFixed(1)+'" x2="'+X(l).toFixed(1)+'" y1="'+yb+'" y2="'+(yb+4)+'" stroke="var(--mute)"/>'+T(X(l),yb+17,v,{a:'middle',fs:11,c:'var(--mute)'})});
    s+=T((x0+x1)/2,yb+34,'perplexity under the reference sparrow (log scale)',{a:'middle',fs:11.5,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'Histogram of pool pages by perplexity')}
  function pplpages(){const el=$('lg-pplpages');if(!el||!L.ppl_pages)return;
    el.innerHTML=L.ppl_pages.map(p=>'<div class="lg-pg"><div class="hd"><b>'+esc(p.band)+'</b><span class="mute">perplexity '+f(p.ppl,1)+'</span></div><pre>'+esc(p.text)+'</pre></div>').join('')}

  // section 5: DSIR worked example
  function dsirwork(){const el=$('lg-dsirwork');if(!el||!L.dsir_ex)return;const E=L.dsir_ex,mx=1.6;
    const chip=([g,b,v])=>{const c=v>0?'--good':'--bad',a=Math.round(10+60*Math.min(Math.abs(v),mx)/mx);return '<span style="background:color-mix(in srgb,var('+c+') '+a+'%,var(--card))" title="bucket '+b+'">'+esc(g)+'<i>'+(v>0?'+':'\u2212')+Math.abs(v).toFixed(2)+'</i></span>'};
    const card=(e,lab)=>'<div class="lg-pg"><div class="hd"><b>'+lab+'</b><span class="mute">'+e.words+' words, '+e.n_items+' words and bigrams</span></div><pre>'+esc(e.text.split('\n').slice(0,4).join('\n'))+'</pre>'+
      '<div style="padding:4px 10px"><div class="small mute">first words, then first bigrams, each with its bucket\u2019s value:</div><div class="lg-items">'+e.first_items.map(chip).join('')+'</div>'+
      '<div class="small"><b>log weight = sum of all '+e.n_items+' values = '+(e.logw<0?'\u2212':'')+Math.abs(e.logw).toFixed(1)+'</b>; '+e.n_pos+' positive</div></div></div>';
    el.innerHTML=card(E.a,'History page: kept')+(E.b?card(E.b,'FAQ page: not kept'):'')}
  function dsirlen(){const el=$('lg-dsirlen');if(!el||!L.dsir_len)return;const D=L.dsir_len,W=RD.width(el),h=170,x0=40,x1=W-8,yb=140,n=D.bins.length,bw=(x1-x0)/n,mx=Math.max(...D.pool,...D.kept);
    let s='';D.bins.forEach((b,i)=>{const x=x0+i*bw,yp=yb-(yb-14)*D.pool[i]/mx,yk=yb-(yb-14)*D.kept[i]/mx;
      s+='<rect x="'+(x+1).toFixed(1)+'" y="'+yp.toFixed(1)+'" width="'+(bw/2-1).toFixed(1)+'" height="'+(yb-yp).toFixed(1)+'" fill="var(--dim)"/><rect x="'+(x+bw/2).toFixed(1)+'" y="'+yk.toFixed(1)+'" width="'+(bw/2-1).toFixed(1)+'" height="'+(yb-yk).toFixed(1)+'" fill="var(--c6)"/>';
      s+=T(x+bw/2,yb+14,b,{a:'middle',fs:10.5,c:'var(--mute)'})});
    s+=T(x0,10,'pages by length in words: grey pool, teal kept',{fs:11,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'Page lengths, pool against DSIR kept set')}

  // section 7: the three judges' top 5%
  function ens(){const el=$('lg-ens-fig');if(!el||!L.ens)return;const E=L.ens,W=RD.width(el),R=Math.min(80,W/6),cx=W/2,cy=R*1.15+14,d=R*0.75,h=cy+R*1.9+90;
    const C=[[cx-d*0.87,cy+d*0.5,'fastText (DCLM)','--c1'],[cx+d*0.87,cy+d*0.5,'our student','--c3'],[cx,cy-d*0.6,'FineWeb-Edu\u2019s student','--c4']];
    let s='';C.forEach(c=>{s+='<circle cx="'+c[0].toFixed(1)+'" cy="'+c[1].toFixed(1)+'" r="'+R.toFixed(1)+'" fill="var('+c[3]+')" fill-opacity=".14" stroke="var('+c[3]+')" stroke-width="1.5"/>'});
    s+=T(C[2][0],C[2][1]-R-6,C[2][2],{a:'middle',fs:12,w:650,c:'var(--c4)'})+T(C[0][0]-R*0.2,C[0][1]+R+16,C[0][2],{a:'middle',fs:12,w:650,c:'var(--c1)'})+T(C[1][0]+R*0.2,C[1][1]+R+16,C[1][2],{a:'middle',fs:12,w:650,c:'var(--c3)'});
    s+=T(cx,cy+d*0.1+4,f(E.all3),{a:'middle',fs:13,w:700})+T(cx,cy+d*0.1+18,'all three',{a:'middle',fs:10.5,c:'var(--mute)'});
    const yl=cy+R*1.6+30,LV=['high','medium-high','medium','medium-low','low'],tot=LV.reduce((a,k)=>a+E.levels[k],0);let x=0;
    s+=T(0,yl-8,'Nemotron-CC levels on our pool (maximum bucket of the three)',{fs:11.5,c:'var(--mute)'});
    LV.forEach((k,i)=>{const w=W*E.levels[k]/tot;s+='<rect x="'+x.toFixed(1)+'" y="'+yl+'" width="'+Math.max(1,w-1).toFixed(1)+'" height="20" fill="var(--c3)" fill-opacity="'+(0.9-0.17*i).toFixed(2)+'"/>';if(w>46)s+=T(x+w/2,yl+14,k,{a:'middle',fs:10.5,c:i<2?'#fff':'var(--ink)'});x+=w});
    el.innerHTML=svg(W,yl+28,s,'Overlap of three selectors\u2019 top 5% and the five levels')}

  // section 8: the contest
  function race(){const el=$('lg-race-fig');if(!el||!L.rows)return;const R=L.rows,C=L.cmp,K=['random','fasttext','llm','ppl_mid','ppl_low','dsir'].filter(k=>R[k]);
    const M=[['bpb_c4_domains','C4 bpb',3,'lower'],['hellaswag_acc','HellaSwag',3],['arc_easy_acc','ARC-Easy',3],['piqa_acc','PIQA',3],['sciq_acc','SciQ',3]];
    const vd=(k,m)=>{const c=C[k]&&C[k][m];if(!c||c.spreads==null)return '';const sp=c.spreads*(m.startsWith('bpb')?-1:1);
      return Math.abs(sp)<3?'<span class="mute">cannot tell ('+Math.abs(c.spreads).toFixed(1)+' of '+c.used.toFixed(4)+')</span>':(sp>0?'<span style="color:var(--good)">better</span>':'<span style="color:var(--bad)">worse</span>')+' <span class="mute">('+Math.abs(c.spreads).toFixed(1)+' of '+c.used.toFixed(4)+')</span>'};
    let t='<div class="tw"><table class="lg-t"><tr><th>recipe (WET text)</th><th>seeds</th>'+M.map(m=>'<th>'+m[1]+'</th>').join('')+'</tr>';
    t+='<tr><td class="mute">chance</td><td></td><td></td>'+M.slice(1).map(m=>'<td class="mute">'+(+L.chance[m[0].replace('_acc','')]).toFixed(2)+'</td>').join('')+'</tr>';
    K.forEach(k=>{const r=R[k];t+='<tr><td><b style="color:var('+ROW[k][1]+')">'+ROW[k][0]+'</b></td><td>'+r.seeds+'</td>'+M.map(m=>'<td class="n">'+r.mean[m[0]].toFixed(3)+(k==='random'?'':'<br><small>'+vd(k,m[0])+'</small>')+'</td>').join('')+'</tr>'});
    el.innerHTML=t+'</table></div>'}

  // A1: the other measures (Wikipedia and FineWeb-Edu bits per byte, probability of the right answer)
  function advmeas(){const el=$('lg-adv-meas');if(!el||!L.rows)return;const R=L.rows,C=L.cmp,K=['random','fasttext','llm','ppl_mid','ppl_low','dsir'].filter(k=>R[k]);
    const M=[['bpb_wikipedia','Wikipedia bpb'],['bpb_fineweb_edu','FineWeb-Edu bpb'],['hellaswag_pc','HellaSwag prob.'],['arc_easy_pc','ARC-Easy prob.'],['piqa_pc','PIQA prob.'],['sciq_pc','SciQ prob.']];
    const vd=(k,m)=>{const c=C[k]&&C[k][m];if(!c||c.spreads==null)return '';const sp=c.spreads*(m.startsWith('bpb')?-1:1);
      return Math.abs(sp)<3?'<span class="mute">cannot tell ('+Math.abs(c.spreads).toFixed(1)+' of '+c.used.toFixed(4)+')</span>':(sp>0?'<span style="color:var(--good)">better</span>':'<span style="color:var(--bad)">worse</span>')+' <span class="mute">('+Math.abs(c.spreads).toFixed(1)+' of '+c.used.toFixed(4)+')</span>'};
    let t='<div class="tw"><table class="lg-t"><tr><th>recipe (WET text)</th>'+M.map(m=>'<th>'+m[1]+'</th>').join('')+'</tr>';
    K.forEach(k=>{const r=R[k];t+='<tr><td><b style="color:var('+ROW[k][1]+')">'+ROW[k][0]+'</b> <span class="mute">('+r.seeds+')</span></td>'+M.map(m=>'<td class="n">'+r.mean[m[0]].toFixed(3)+(k==='random'?'':'<br><small>'+vd(k,m[0])+'</small>')+'</td>').join('')+'</tr>'});
    el.innerHTML=t+'</table></div>'}

  function draw(){[advmeas,open,frame,prompt,grades,stconf,pplhist,pplpages,dsirwork,dsirlen,ens,race].forEach(fn=>{try{fn()}catch(e){console.error(fn.name,e)}})}
  RD.onRender?RD.onRender(draw):draw();if(RD.onResize)RD.onResize(()=>[frame,stconf,pplhist,dsirlen,ens].forEach(fn=>{try{fn()}catch(e){}}));
})();
