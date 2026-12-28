// ---- Reading tab figures (lesson 2). Data: window.JD (22_js_jd_data.js), window.JDW (23_js_jd_worked.js); world drawings: window.DCW ----
(function(){
  if(!window.JD||!window.JDW||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,J=window.JD,Wk=window.JDW;
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+' fill="'+(o.c||'var(--ink)')+'">'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
  // the world drawings read DCW.data.runs: add this lesson's recipes (same result files as the world's own)
  if(window.DCW&&DCW.data){Object.assign(DCW.data.runs,J.dcw_runs);
    const M=DCW.data.metrics;['winogrande_acc','copa_acc','lambada_acc'].forEach(m=>{if(!M[m])M[m]={label:m.split('_')[0]+' accuracy',better:'higher',digits:3,chance:J.chance[m.split('_')[0]]}})}

  // opening: the page as each recipe read it
  function page(){const el=$('jd-page');if(!el)return;const p=Wk.page;
    el.innerHTML='<div class="jd-page good"><div class="hd"><b>FineWeb row</b><span class="m">main text by trafilatura; '+p.fw_lines+' lines</span></div><pre>'+esc(p.fw_head.join('\n'))+'\n...</pre><div class="ft">&#10003; kept by FineWeb</div></div>'+
      '<div class="jd-page bad"><div class="hd"><b>WET text</b><span class="m">Common Crawl\'s plain text; '+p.wet_lines+' lines, first '+p.wet_head.length+' shown</span></div><pre>'+esc(p.wet_head.join('\n'))+'\n...</pre><div class="ft">&#10007; removed by our rule filters: too many duplicate lines</div></div>'}

  // section 1: only the data differs
  function abl(){const el=$('jd-abl-fig');if(!el)return;const W=RD.width(el),n=W<520;
    const R=[['FineWeb rows','--c6','573,449 pages'],['first pipeline without quality, WET','--mute','208,398 pages'],['raw pool, WET text','--c4','330,247 pages']];
    let s='';const bh=n?50:46,gap=12,top=8,h=top+3*(bh+gap)+(n?240:0);
    if(!n){const x0=0,w0=W*0.30,xm=W*0.38,wm=W*0.30,x2=W*0.74,w2=W*0.26,ym=top+0.5*(bh+gap),hm=2*(bh+gap)+bh-(bh+gap)*0;
      R.forEach((r,i)=>{const y=top+i*(bh+gap);s+='<rect x="'+x0+'" y="'+y+'" width="'+w0.toFixed(1)+'" height="'+bh+'" rx="8" fill="color-mix(in srgb,var('+r[1]+') 16%,var(--card))" stroke="var('+r[1]+')"/>'+T(x0+10,y+19,r[0],{w:650,fs:12.5})+T(x0+10,y+36,r[2],{c:'var(--mute)',fs:12});
        s+='<path d="M'+(x0+w0+2).toFixed(1)+' '+(y+bh/2)+' L'+(xm-4).toFixed(1)+' '+(top+1.5*(bh+gap)-gap/2).toFixed(1)+'" stroke="var(--mute)" stroke-width="1.4" fill="none"/>';
        s+='<path d="M'+(xm+wm+2).toFixed(1)+' '+(top+1.5*(bh+gap)-gap/2).toFixed(1)+' L'+(x2-4).toFixed(1)+' '+(y+bh/2)+'" stroke="var(--mute)" stroke-width="1.4" fill="none"/>';
        s+='<rect x="'+x2.toFixed(1)+'" y="'+y+'" width="'+(w2-2).toFixed(1)+'" height="'+bh+'" rx="8" fill="var(--soft)" stroke="var(--line)"/>'+T(x2+8,y+19,'its scores',{w:650,fs:12.5})+T(x2+8,y+36,'same measures',{c:'var(--mute)',fs:12})});
      const yA=top+8,yB=top+3*(bh+gap)-gap-8;s+='<rect x="'+xm.toFixed(1)+'" y="'+yA+'" width="'+wm.toFixed(1)+'" height="'+(yB-yA)+'" rx="10" fill="color-mix(in srgb,var(--acc) 10%,var(--card))" stroke="var(--acc)"/>';
      const cx=xm+wm/2;[['sparrow',650,13.5],['60,060,800 weights',0,12],['same settings',0,12],['160M tokens',0,12],['4,882 steps',0,12],['one per recipe',0,12]].forEach((t,i)=>{s+=T(cx,yA+24+i*18,t[0],{a:'middle',w:t[1]||null,fs:t[2],c:i?'var(--mute)':'var(--ink)'})});
    }else{R.forEach((r,i)=>{const y=top+i*(bh+gap);s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+bh+'" rx="8" fill="color-mix(in srgb,var('+r[1]+') 16%,var(--card))" stroke="var('+r[1]+')"/>'+T(10,y+20,r[0],{w:650})+T(10,y+38,r[2],{c:'var(--mute)'})});
      const y0=top+3*(bh+gap);s+='<path d="M'+W/2+' '+(y0-4)+' L'+W/2+' '+(y0+18)+'" stroke="var(--mute)" stroke-width="1.4"/>';
      s+='<rect x="0" y="'+(y0+20)+'" width="'+W+'" height="120" rx="10" fill="color-mix(in srgb,var(--acc) 10%,var(--card))" stroke="var(--acc)"/>';
      [['sparrow, one per recipe',650],['60,060,800 weights, same settings',0],['160M tokens, 4,882 steps',0]].forEach((t,i)=>{s+=T(W/2,y0+48+i*24,t[0],{a:'middle',w:t[1]||null,c:i?'var(--mute)':'var(--ink)',fs:13})});
      s+='<path d="M'+W/2+' '+(y0+142)+' L'+W/2+' '+(y0+164)+'" stroke="var(--mute)" stroke-width="1.4"/><rect x="0" y="'+(y0+166)+'" width="'+W+'" height="52" rx="8" fill="var(--soft)" stroke="var(--line)"/>'+T(W/2,y0+190,'the same measures for each',{a:'middle',w:650})+T(W/2,y0+208,'bits per byte, test scores',{a:'middle',c:'var(--mute)'})}
    el.innerHTML=svg(W,h,s,'Three recipes, one identical sparrow each, the same measures')}

  // section 2: bits per token of one line
  function tok(){const el=$('jd-tok');if(!el)return;const S=Wk.sentence,mx=15;
    el.innerHTML='<div class="jd-tk">'+S.tokens.map(([t,b])=>'<span style="background:color-mix(in srgb,var(--c2) '+Math.round(8+70*Math.min(b,mx)/mx)+'%,var(--card))">'+esc(t.replace(/ /g,'\u2423'))+'<i>'+b.toFixed(2)+'</i></span>').join('')+'</div>'+
      '<div class="small mute" style="margin-top:6px">\u2423 marks a space at the start of a token. Total: '+S.total_bits.toFixed(1)+' bits for '+S.tokens.length+' tokens; '+S.bytes+' bytes; '+S.bpb.toFixed(3)+' bits per byte.</div>'}

  // section 3: the four endings' shares
  function share(){const el=$('jd-share');if(!el)return;const A=Wk.arc[0],W=RD.width(el),n=W<520,lab=n?52:70,x0=lab,x1=W-56,rh=34,top=22,h=top+A.rows.length*rh+30,mx=0.4;
    const X=v=>x0+v/mx*(x1-x0);let s='';
    [0,0.1,0.2,0.3,0.4].forEach(v=>{s+='<line x1="'+X(v).toFixed(1)+'" x2="'+X(v).toFixed(1)+'" y1="'+(top-4)+'" y2="'+(h-24)+'" stroke="var(--line)"/>'+T(X(v),h-8,v.toFixed(1),{a:'middle',c:'var(--mute)',fs:11.5})});
    A.rows.forEach((r,i)=>{const y=top+i*rh,ok=i===A.right,tp=i===A.top;
      s+=T(x0-8,y+17,r.ending.trim(),{a:'end',w:ok?700:400});
      s+='<rect x="'+x0+'" y="'+(y+4)+'" width="'+(X(r.share)-x0).toFixed(1)+'" height="18" rx="4" fill="'+(ok?'var(--good)':'var(--dim)')+'" opacity="'+(ok?.9:1)+'"/>';
      s+=T(X(r.share)+6,y+17,r.share.toFixed(3)+(ok?'  right':'')+(tp?'  top':''),{fs:12,c:ok?'var(--good)':'var(--ink)',w:ok||tp?650:null})});
    s+='<line x1="'+X(A.chance).toFixed(1)+'" x2="'+X(A.chance).toFixed(1)+'" y1="'+(top-10)+'" y2="'+(h-24)+'" stroke="var(--ink)" stroke-dasharray="4 3" stroke-width="1.4"/>'+T(X(A.chance),top-10,'chance 0.25',{a:'middle',fs:11.5,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'Shares of the four endings for the kitten question')}

  // section 4 and 5: the world's drawings
  function world(){if(!window.DCW)return;const d=(id,k,o)=>{const el=$(id);if(el)DCW.draw(el,k,o)};
    d('jd-noise-curve','curve',{y:'bpb_c4_domains',recipes:['fineweb'],seed:'all'});
    d('jd-noise-dots','metric',{metric:'bpb_c4_domains',recipes:['fineweb']});
    d('jd-sig-dots','metric',{metric:'bpb_c4_domains',recipes:['raw_wet','first_wet','fineweb']});
    d('jd-sig-wiki','metric',{metric:'bpb_wikipedia',recipes:['first_wet','fineweb']})}

  // section 5: FineWeb minus the pipeline, in spreads, signed so that right = FineWeb better
  function gap(){const el=$('jd-sig-gap');if(!el)return;const C=J.comparisons.fineweb_vs_first_wet,W=RD.width(el),n=W<520;
    const M=[['bpb_c4_domains','C4 (main)'],['bpb_wikipedia','Wikipedia'],['bpb_fineweb_edu','FineWeb-Edu'],['hellaswag_acc','HellaSwag'],['arc_easy_acc','ARC-Easy'],['piqa_acc','PIQA'],['sciq_acc','SciQ']];
    const v=M.map(([m])=>(m.startsWith('bpb')?-1:1)*C[m].gap_sd),lo=-6,hi=8,lab=n?84:100,x0=lab,x1=W-10,rh=28,top=26,h=top+M.length*rh+30,X=x=>x0+(x-lo)/(hi-lo)*(x1-x0);let s='';
    s+='<rect x="'+X(-3).toFixed(1)+'" y="'+(top-6)+'" width="'+(X(3)-X(-3)).toFixed(1)+'" height="'+(M.length*rh+4)+'" fill="var(--soft)" stroke="var(--line)"/>'+T((X(-3)+X(3))/2,top-10,'cannot tell',{a:'middle',fs:11.5,c:'var(--mute)'});
    [-5,0,5].forEach(t=>{s+='<line x1="'+X(t).toFixed(1)+'" x2="'+X(t).toFixed(1)+'" y1="'+(top+M.length*rh-2)+'" y2="'+(top+M.length*rh+3)+'" stroke="var(--mute)"/>'+T(X(t),h-12,String(t),{a:'middle',fs:11.5,c:'var(--mute)'})});
    s+='<line x1="'+X(0).toFixed(1)+'" x2="'+X(0).toFixed(1)+'" y1="'+(top-6)+'" y2="'+(top+M.length*rh-2)+'" stroke="var(--ink)" stroke-width="1.2"/>';
    s+=T(X(hi),h+4,'FineWeb better \u2192',{a:'end',fs:11.5,c:'var(--mute)'})+T(X(lo),h+4,'\u2190 pipeline better',{a:'start',fs:11.5,c:'var(--mute)'});
    M.forEach(([m,l],i)=>{const y=top+i*rh,g=v[i],real=Math.abs(g)>=3,c=!real?'var(--mute)':g>0?'var(--c6)':'var(--c2)';
      s+=T(x0-8,y+15,l,{a:'end',fs:12,w:i===0?700:null});
      s+='<rect x="'+Math.min(X(0),X(g)).toFixed(1)+'" y="'+(y+4)+'" width="'+Math.max(1.5,Math.abs(X(g)-X(0))).toFixed(1)+'" height="15" rx="3" fill="'+c+'"/>';
      const tx=g>=0?X(g)+5:X(g)-5;s+=T(tx,y+16,(g>0?'+':'')+g.toFixed(1),{a:g>=0?'start':'end',fs:11.5})});
    el.innerHTML=svg(W,h+10,s,'Each measure: FineWeb rows minus the WET pipeline, in pooled spreads')}

  // section 6: accuracy curves, two tests, three seeds
  function early(){const el=$('jd-early-fig');if(!el)return;const R=J.dcw_runs.fineweb.seeds,W=RD.width(el),n=W<520,pw=n?W:(W-16)/2,ph=190;
    const panel=(m,ttl,ch,lo,hi,ox)=>{const l=40,r=8,t=24,b=ph-30,X=k=>ox+l+k/7*(pw-l-r),Y=v=>t+(hi-v)/(hi-lo)*(b-t);let s=T(ox+l,14,ttl,{w:650,fs:12.5});
      for(let i=0;i<=4;i++){const v=lo+(hi-lo)*i/4;s+='<line x1="'+(ox+l)+'" x2="'+(ox+pw-r)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(ox+l-4,Y(v)+4,v.toFixed(2),{a:'end',fs:11,c:'var(--mute)'})}
      s+='<line x1="'+(ox+l)+'" x2="'+(ox+pw-r)+'" y1="'+Y(ch).toFixed(1)+'" y2="'+Y(ch).toFixed(1)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+T(ox+pw-r,Y(ch)-4,'chance',{a:'end',fs:11,c:'var(--mute)'});
      [0,7].forEach(k=>{s+=T(X(k),b+16,(20*(k+1))+'M',{a:k?'end':'start',fs:11,c:'var(--mute)'})});s+=T(ox+(pw+l)/2,b+16,'tokens read',{a:'middle',fs:11,c:'var(--mute)'});
      R.forEach((sd,j)=>{s+='<path d="'+sd.evals.map((e,k)=>(k?'L':'M')+X(k).toFixed(1)+' '+Y(e[m]).toFixed(1)).join('')+'" fill="none" stroke="var(--c6)" stroke-width="1.8" opacity="'+[1,.75,.5][j]+'"/>';sd.evals.forEach((e,k)=>{s+='<circle cx="'+X(k).toFixed(1)+'" cy="'+Y(e[m]).toFixed(1)+'" r="2.4" fill="var(--c6)"/>'})});return s};
    const s=panel('hellaswag_acc','HellaSwag accuracy',0.25,0.24,0.28,0)+panel('winogrande_acc','Winogrande accuracy',0.5,0.48,0.56,n?0:pw+16).replace(/<text|<line|<path|<circle/g,x=>x);
    if(n){const s1=panel('hellaswag_acc','HellaSwag accuracy',0.25,0.24,0.28,0),s2=panel('winogrande_acc','Winogrande accuracy',0.5,0.48,0.56,0);el.innerHTML=svg(W,ph,s1,'HellaSwag accuracy during training')+svg(W,ph,s2,'Winogrande accuracy during training')}
    else el.innerHTML=svg(W,ph,s,'Accuracy during training, HellaSwag and Winogrande, three seeds');
    el.insertAdjacentHTML('beforeend','<div class="small mute">Three lines per test: seeds 0, 1, 2 (darker to lighter). Dashed: chance.</div>')}

  // section 7: DCLM correlations, and the extractor flip
  function scale(){const el=$('jd-scale-fig');if(!el)return;const W=RD.width(el),n=W<520;let s='';
    const B=[['400M-1x',0.838],['1B-1x',0.956],['3B-1x',0.982]],lab=n?64:80,x0=lab,x1=W-50,X=v=>x0+v*(x1-x0);
    s+=T(0,14,'Correlation with the 7B ranking (Pearson r)',{w:650,fs:12.5});
    B.forEach((b,i)=>{const y=26+i*28;s+=T(x0-8,y+14,b[0],{a:'end',fs:12})+'<rect x="'+x0+'" y="'+(y+2)+'" width="'+(X(b[1])-x0).toFixed(1)+'" height="16" rx="3" fill="var(--c1)"/>'+T(X(b[1])-6,y+15,b[1].toFixed(3),{fs:12,a:'end',c:'#fff',w:650})});
    s+='<line x1="'+X(1).toFixed(1)+'" x2="'+X(1).toFixed(1)+'" y1="22" y2="112" stroke="var(--mute)" stroke-dasharray="3 3"/>'+T(X(1),120,'1 = same order',{a:'end',fs:11,c:'var(--mute)'});
    const y0=150,ph=150,l=n?40:60,r=n?110:150,xa=l,xb=W-r,ys=v=>y0+24+(1-(v-28)/(43.5-28))*(ph-40);
    s+=T(0,y0+4,'Core v2 score of two extractors (DCLM tasks)',{w:650,fs:12.5});
    const E=[['trafilatura',29.6,41.9,'var(--c5)'],['resiliparse',28.5,42.6,'var(--c1)']];
    s+=T(xa,y0+ph+14,'1B-1x',{a:'middle',fs:12,c:'var(--mute)'})+T(xb,y0+ph+14,'7B-1x',{a:'middle',fs:12,c:'var(--mute)'});
    E.forEach((e,i)=>{s+='<line x1="'+xa+'" x2="'+xb+'" y1="'+ys(e[1]).toFixed(1)+'" y2="'+ys(e[2]).toFixed(1)+'" stroke="'+e[3]+'" stroke-width="2.2"/><circle cx="'+xa+'" cy="'+ys(e[1]).toFixed(1)+'" r="4" fill="'+e[3]+'"/><circle cx="'+xb+'" cy="'+ys(e[2]).toFixed(1)+'" r="4" fill="'+e[3]+'"/>';
      s+=T(xa-8,ys(e[1])+(i?12:-2),e[1].toFixed(1),{a:'end',fs:12})+T(xb+8,ys(e[2])+(i?-2:12),e[2].toFixed(1)+' '+e[0],{fs:12,w:650,c:e[3]})});
    el.innerHTML=svg(W,y0+ph+22,s,'DCLM ranking correlations by size, and two extractors whose order flips between 1B and 7B')}

  function all(){[page,abl,tok,share,world,gap,early,scale].forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(e)}})}
  RD.onRender(all);RD.onResize(all);all();
})();
