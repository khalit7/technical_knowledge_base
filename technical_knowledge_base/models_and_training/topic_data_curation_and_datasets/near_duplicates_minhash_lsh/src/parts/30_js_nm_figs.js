// ---- Reading tab figures (lesson 6). Data: window.NMD (22_js_nm_data.js, written by src/data/make_page_js.py) ----
(function(){
  if(!window.NMD||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,N=window.NMD,E=N.ex;
  const fmt=n=>Number(n).toLocaleString('en-GB');
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+' fill="'+(o.c||'var(--ink)')+'">'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';

  // opening: the two pages, the differing line marked
  function pair(){const el=$('nm-pair');if(!el)return;const c=E.craft,L=c.texts.map(t=>t.split('\n'));
    const card=(k)=>'<div class="nm-page"><div class="hd"><b>Page '+(k+1)+'</b><span class="m">doc '+c.docs[k]+'; '+c.words[k]+' words; SHA-1 '+esc(k?c.hash_b:c.hash_a)+'&hellip;</span></div><pre>'+
      (k?L[k].slice(0,4):L[k]).map((ln,i)=>ln===L[1-k][i]?esc(ln):'<mark class="nm-diff">'+esc(ln)+'</mark>').join('\n')+(k?'\n<span class="nm-same">&hellip; the other '+(L[k].length-4)+' lines are the same as page 1</span>':'')+'</pre><div class="ft">'+(k?'&#10007; removed by stage 6: near duplicate of doc '+c.docs[0]:'&#10003; kept by stage 6')+'</div></div>';
    el.innerHTML=card(0)+card(1)}

  // section 1: 115 shingles of page 1, the date ones marked
  function tiles(){const el=$('nm-tiles');if(!el)return;const c=E.craft;
    el.innerHTML='<div class="nm-tiles">'+c.shingles_a_in_order.map((s,i)=>'<span class="'+(c.shared_flags_a[i]?'sh':'dt')+'" title="'+(i+1)+': '+esc(s)+'" tabindex="0" aria-label="shingle '+(i+1)+': '+esc(s)+'"></span>').join('')+'</div>'+
      '<div class="nm-lg"><span><i class="sh"></i>on both pages: '+c.shared+'</span><span><i class="dt"></i>holds a date word: '+c.only_a.length+'</span></div>'+
      '<div class="nm-shl">'+c.shingles_a_in_order.map((s,i)=>c.shared_flags_a[i]?null:'<code>'+esc(s)+'</code>').filter(Boolean).join('')+'</div>'}

  // section 2: A only | shared | B only, then one Cloudflare notice
  function jac(){const el=$('nm-jacfig');if(!el)return;const c=E.craft,W=RD.width(el),n=W<480,h=110,x0=4,x1=W-4,tot=c.union,X=v=>x0+v/tot*(x1-x0);
    const a=c.only_a.length,s=c.shared,b=c.only_b.length;let g='';
    const seg=(u,v,col,lab,top)=>{g+='<rect x="'+X(u).toFixed(1)+'" y="40" width="'+(X(v)-X(u)).toFixed(1)+'" height="30" rx="4" fill="'+col+'"/>';g+=T((X(u)+X(v))/2,top?32:88,lab,{a:'middle',fs:12,w:600})};
    seg(0,a,'var(--c2)','',1);seg(a,a+s,'var(--dim)','on both: '+s,1);seg(a+s,tot,'var(--c2)','',1);
    g+=T(X(0),32,'only page 1: '+a,{fs:12,w:600})+T(X(tot),32,'only page 2: '+b,{a:'end',fs:12,w:600});
    g+='<path d="M'+X(0)+' 76 L'+X(0)+' 82 L'+X(tot)+' 82 L'+X(tot)+' 76" fill="none" stroke="var(--mute)"/>'+T(W/2,100,'together: '+tot+' shingles; J = '+s+' / '+tot+' = '+c.jaccard.toFixed(3),{a:'middle',fs:12.5,w:650});
    g+='<path d="M'+X(0)+' 34 L'+X(0)+' 38 M'+X(a+s)+' 34 L'+X(a+s)+' 38" stroke="var(--line)"/>';
    g+=T(X(0),14,'page 1: '+c.shingles[0]+' shingles',{fs:11.5,c:'var(--mute)'})+T(X(tot),14,'page 2: '+c.shingles[1],{a:'end',fs:11.5,c:'var(--mute)'});
    el.innerHTML=svg(W,h,g,'Page 1 only 7, both 108, page 2 only 7: Jaccard 108 over 122')}
  function cloud(){const el=$('nm-cloud');if(!el)return;const c=E.cloud;
    el.innerHTML='<div class="nm-page"><div class="hd"><b>One of '+fmt(c.size)+' Cloudflare notices</b><span class="m">'+c.shingles[0]+' shingles; '+fmt(c.distinct_text_hashes)+' different SHA-1 fingerprints</span></div><pre>'+esc(c.text).replace(/&lt;(site|request id|address)&gt;/g,'<mark class="nm-diff">&lt;$1&gt;</mark>')+'</pre></div>'}

  // section 3: the toy (characteristic matrix) as a stepper, then the real pair's 112 min-hashes
  const H=[null,{s1:.62,s2:.31,s3:.88,s4:.07,s5:.45},{s1:.54,s2:.71,s3:.12,s4:.93,s5:.26},{s1:.19,s2:.83,s3:.40,s4:.66,s5:.05},{s1:.09,s2:.57,s3:.33,s4:.78,s5:.21}];
  const ROWS=['s1','s2','s3','s4','s5'],INA={s1:1,s2:1,s3:1,s4:1,s5:0},INB={s1:1,s2:1,s3:1,s4:0,s5:1};
  const CAP=['Rows: the five shingles. Dots: which page has each. Green rows are shared (3 of the 5): J = 3/5.',
    'Hash function 1 gives each shingle a number. A\'s smallest: s4, 0.07. B\'s smallest: s2, 0.31. Differ.',
    'Hash function 2: the smallest of all is s3 (0.12), on both pages. Agree.',
    'Hash function 3: the smallest of all is s5 (0.05), only on B. A\'s smallest is s1 (0.19). Differ.',
    'Hash function 4: the smallest of all is s1 (0.09), on both pages. Agree.',
    'Only the smallest number of all decides: agree when it lands on a shared row. 3 of 5 rows: P = 0.6; 72 of all 120 orders agree.',
    'The cocktail pair: 112 hash functions, 99 agree (green), 13 differ (orange): estimate 99 / 112 = 0.884, true J = 0.885.'];
  function toyDraw(i){const el=$('nm-toy');if(!el)return;const W=RD.width(el),cap=$('nm-toy-cap');if(cap)cap.textContent=CAP[i];
    if(i===6){const c=E.craft,v=c.agree_vector,per=W<480?14:16,cw=Math.floor((W-8)/per),rows=Math.ceil(112/per),h=rows*cw+44;let g='';
      v.forEach((a,k)=>{const x=4+(k%per)*cw,y=8+Math.floor(k/per)*cw;g+='<rect class="rd-new" x="'+x+'" y="'+y+'" width="'+(cw-3)+'" height="'+(cw-3)+'" rx="3" fill="'+(a?'var(--good)':'var(--c2)')+'" opacity="'+(a?.8:.95)+'"><title>min-hash '+(k+1)+': '+(a?'equal':'different')+'</title></rect>'});
      g+=T(4,h-16,c.agree+' of 112 equal; estimate '+c.estimate.toFixed(3)+'; true J '+c.jaccard.toFixed(3),{fs:12.5,w:650});
      el.innerHTML=svg(W,h,g,'The pair\'s 112 min-hashes: 99 equal');return}
    const n=W<480,cx=[n?40:60,n?90:120,n?140:180],hx=n?W-70:W-110,rh=34,top=34,h=top+5*rh+40;let g='';
    g+=T(cx[0],22,'shingle',{a:'middle',fs:12,w:650,c:'var(--mute)'})+T(cx[1],22,'page A',{a:'middle',fs:12,w:650})+T(cx[2],22,'page B',{a:'middle',fs:12,w:650});
    if(i>=1&&i<=4)g+=T(hx,22,'hash '+i,{a:'middle',fs:12,w:650,c:'var(--acc)'});
    const hh=H[i];let mA=null,mB=null,mAll=null;
    if(hh){ROWS.forEach(r=>{if(INA[r]&&(mA===null||hh[r]<hh[mA]))mA=r;if(INB[r]&&(mB===null||hh[r]<hh[mB]))mB=r;if(mAll===null||hh[r]<hh[mAll])mAll=r})}
    ROWS.forEach((r,k)=>{const y=top+k*rh,sh=INA[r]&&INB[r];
      g+='<rect x="'+(cx[0]-30)+'" y="'+(y+2)+'" width="'+(cx[2]+30-(cx[0]-30))+'" height="'+(rh-6)+'" rx="6" fill="'+(sh?'color-mix(in srgb,var(--good) 18%,var(--card))':'var(--soft)')+'"/>';
      if(i>=5&&r===mAll)g+='';
      g+=T(cx[0],y+20,r,{a:'middle',fs:13,w:600});
      [INA,INB].forEach((S,j)=>{if(S[r]){const isMin=hh&&((j===0&&r===mA)||(j===1&&r===mB));g+='<circle cx="'+cx[j+1]+'" cy="'+(y+15)+'" r="'+(isMin?9:6)+'" fill="'+(isMin?'var(--acc)':'var(--ink)')+'"'+(isMin?' class="rd-new"':'')+'/>'}else g+=T(cx[j+1],y+20,'.',{a:'middle',c:'var(--mute)'})});
      if(hh){const isAll=r===mAll;g+='<rect x="'+(hx-34)+'" y="'+(y+3)+'" width="68" height="'+(rh-8)+'" rx="5" fill="'+(isAll?'color-mix(in srgb,var(--acc) 22%,var(--card))':'none')+'" stroke="'+(isAll?'var(--acc)':'var(--line)')+'"/>'+T(hx,y+20,hh[r].toFixed(2),{a:'middle',fs:12.5,w:isAll?700:null})}});
    if(hh){const ag=mA===mB;g+=T(W/2,top+5*rh+22,'A\'s min-hash '+hh[mA].toFixed(2)+' ('+mA+'), B\'s '+hh[mB].toFixed(2)+' ('+mB+'): '+(ag?'agree':'differ'),{a:'middle',fs:13,w:700,c:ag?'var(--good)':'var(--c2)'})}
    else if(i===5)g+=T(W/2,top+5*rh+22,'P(agree) = shared / together = 3 / 5 = 0.6 = J',{a:'middle',fs:13,w:700,c:'var(--good)'});
    else g+=T(W/2,top+5*rh+22,'J = 3 shared / 5 together = 0.6',{a:'middle',fs:13,w:700});
    el.innerHTML=svg(W,h,g,'Toy pair: five shingles, two pages, one hash function at a time')}
  let toyA=null;
  if($('nm-toy-card')&&$('nm-toy-ctl')){toyA=RD.anim({card:'nm-toy-card',ctl:'nm-toy-ctl',n:7,draw:toyDraw,list:'sx-toy',label:'Toy step',ms:4600})}

  // section 4: the pair's bands; the S-curve with measured dots
  function bands(){const el=$('nm-bands');if(!el)return;const c=E.craft,v=c.agree_vector,W=RD.width(el),lab=58,cw=Math.min(26,Math.floor((W-lab-70)/8)),rh=cw-2,h=14*rh+10;let g='';
    for(let b=0;b<14;b++){const y=4+b*rh,full=c.bands_matched.indexOf(b+1)>=0;
      if(full)g+='<rect x="0" y="'+(y-1)+'" width="'+(lab+8*cw+64)+'" height="'+(rh)+'" rx="5" fill="color-mix(in srgb,var(--good) 14%,var(--card))"/>';
      g+=T(lab-8,y+rh*0.68,'band '+(b+1),{a:'end',fs:11.5,w:full?700:400});
      for(let r=0;r<8;r++){const a=v[b*8+r];g+='<rect x="'+(lab+r*cw)+'" y="'+(y+1)+'" width="'+(cw-3)+'" height="'+(rh-4)+'" rx="2.5" fill="'+(a?'var(--good)':'var(--c2)')+'" opacity="'+(a?.75:.95)+'"/>'}
      if(full)g+=T(lab+8*cw+6,y+rh*0.68,'all 8 equal',{fs:11.5,w:650,c:'var(--good)'})}
    el.innerHTML=svg(W,h,g,'14 bands of 8: bands 1, 4, 6 and 10 match')}
  function scurve(){const el=$('nm-scurve');if(!el)return;const B=N.sc.bins,W=RD.width(el),n=W<480,ml=40,mr=12,mt=12,mb=36,h=260,X=s=>ml+s*(W-ml-mr),Y=p=>mt+(1-p)*(h-mt-mb);let g='';
    [0,.25,.5,.75,1].forEach(p=>{g+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+Y(p)+'" y2="'+Y(p)+'" stroke="var(--line)"/>'+T(ml-6,Y(p)+4,p.toFixed(2),{a:'end',fs:11,c:'var(--mute)'})});
    [0,.2,.4,.6,.8,1].forEach(s=>{g+=T(X(s),h-mb+16,s.toFixed(1),{a:'middle',fs:11,c:'var(--mute)'})});
    g+=T((ml+W-mr)/2,h-4,'Jaccard similarity s of the pair',{a:'middle',fs:11.5,c:'var(--mute)'});
    const P=s=>1-Math.pow(1-Math.pow(s,8),14);let d='';for(let k=0;k<=200;k++){const s=k/200;d+=(k?'L':'M')+X(s).toFixed(1)+' '+Y(P(s)).toFixed(1)}
    g+='<path d="'+d+'" fill="none" stroke="var(--acc)" stroke-width="2"/>';
    const th=Math.pow(1/14,1/8);g+='<line x1="'+X(th)+'" x2="'+X(th)+'" y1="'+mt+'" y2="'+(h-mb)+'" stroke="var(--mute)" stroke-dasharray="4 3"/>'+T(X(th)-4,mt+10,'0.719',{a:'end',fs:11,c:'var(--mute)'});
    B.filter(b=>b.pairs>=100).forEach(b=>{g+='<circle cx="'+X(b.jaccard_mean).toFixed(1)+'" cy="'+Y(b.measured).toFixed(1)+'" r="4" fill="var(--c4)" stroke="var(--card)"><title>J '+b.bin[0]+' to '+b.bin[1]+': '+b.pairs+' pairs, measured '+b.measured+', formula '+b.formula_mean+'</title></circle>'});
    [[.6,P(.6)],[.75,P(.75)],[.8,P(.8)]].forEach(([s,p])=>{g+='<circle cx="'+X(s)+'" cy="'+Y(p)+'" r="5" fill="none" stroke="var(--ink)" stroke-width="1.6"/>'+T(X(s)+(s===.8?8:-8),Y(p)+(s===.6?-8:4),s+': '+p.toFixed(3),{a:s===.8?'start':'end',fs:11.5,w:650})});
    g+='<circle cx="'+(ml+10)+'" cy="'+(mt+8)+'" r="4" fill="var(--c4)"/>'+T(ml+18,mt+12,'measured on the pool',{fs:11.5})+'<line x1="'+(ml+4)+'" x2="'+(ml+16)+'" y1="'+(mt+26)+'" y2="'+(mt+26)+'" stroke="var(--acc)" stroke-width="2"/>'+T(ml+18,mt+30,'1 - (1 - s^8)^14',{fs:11.5});
    el.innerHTML=svg(W,h,g,'S-curve of FineWeb\'s 14 by 8 with measured candidate rates')}

  // section 5: the chain; cluster sizes
  function chain(){const el=$('nm-chain');if(!el)return;const c=E.chain,W=RD.width(el),n=W<480,h=n?250:200,J=c.jaccard;
    const P=[[n?W*0.2:W*0.16,n?60:70],[W/2,n?190:160],[n?W*0.8:W*0.84,n?60:70]];let g='';
    const edge=(i,j,lab,solid)=>{const [a,b]=[P[i],P[j]];g+='<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="'+(solid?'var(--acc)':'var(--mute)')+'" stroke-width="'+(solid?2.4:1.4)+'"'+(solid?'':' stroke-dasharray="5 4"')+'/>';
      const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;g+='<rect x="'+(mx-(n?40:58))+'" y="'+(my-11)+'" width="'+(n?80:116)+'" height="20" rx="5" fill="var(--card)" stroke="var(--line)"/>'+T(mx,my+4,lab,{a:'middle',fs:11.5,w:600})};
    edge(0,1,'J '+J[0][1].toFixed(3)+(n?'':', candidate'),1);edge(1,2,'J '+J[1][2].toFixed(3)+(n?'':', candidate'),1);edge(0,2,'J '+J[0][2].toFixed(2)+(n?'':', not a pair'),0);
    const box=(k,keep)=>{const [x,y]=P[k],bw=n?Math.min(132,W*0.36):Math.min(190,W*0.3),t=c.titles[k];g+='<rect x="'+(x-bw/2)+'" y="'+(y-26)+'" width="'+bw+'" height="52" rx="8" fill="var(--card)" stroke="'+(keep?'var(--good)':'var(--bad)')+'" stroke-width="1.6"/>';
      const words=t.split(' '),line1=[],line2=[];let len=0;const lim=n?17:26;words.forEach(w=>{(len+w.length<lim?line1:line2).push(w);len+=w.length+1});
      g+=T(x,y-9,line1.join(' '),{a:'middle',fs:11.5,w:600})+T(x,y+5,(l2=>l2.length>lim+2?l2.slice(0,lim).replace(/\s+\S*$/,'')+'\u2026':l2)(line2.join(' ')),{a:'middle',fs:11.5,w:600})+T(x,y+19,c.shops[k]+(keep?' (kept)':' (removed)'),{a:'middle',fs:11,c:keep?'var(--good)':'var(--bad)'})};
    box(0,1);box(1,0);box(2,0);
    el.innerHTML=svg(W,h,g,'Three pages in one cluster through a chain')}
  function sizes(){const el=$('nm-sizes');if(!el)return;const S=N.lsh.cluster_size_counts,W=RD.width(el),rows=[['2 pages','2'],['3 to 9','3-9'],['10 to 99','10-99'],['100 or more','100+']],mx=Math.max(...rows.map(r=>S[r[1]])),lab=90,rh=26,h=rows.length*rh+8;let g='';
    rows.forEach(([l,k],i)=>{const y=4+i*rh,w=Math.max(2,S[k]/mx*(W-lab-80));g+=T(lab-8,y+16,l,{a:'end',fs:12})+'<rect x="'+lab+'" y="'+(y+3)+'" width="'+w.toFixed(1)+'" height="17" rx="3" fill="var(--acc)" opacity=".75"/>'+T(lab+w+6,y+16,fmt(S[k])+' clusters',{fs:12})});
    el.innerHTML=svg(W,h,g,'Cluster sizes')}

  // stage 6 run once: the bug
  function bug(){const el=$('nm-bug');if(!el)return;const B=N.bug,W=RD.width(el),n=W<480,h=200,half=(W-20)/2;let g='';
    const bars=(x0,w,title,vals,mx,dig)=>{g+=T(x0+w/2,14,title,{a:'middle',fs:12,w:650});const bw=Math.min(54,(w-20)/vals.length-10);
      vals.forEach((v,k)=>{const x=x0+10+k*((w-20)/vals.length)+((w-20)/vals.length-bw)/2,hh=(h-70)*v[1]/mx,y=h-34-hh;
        g+='<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+hh.toFixed(1)+'" rx="3" fill="'+v[2]+'"/>'+T(x+bw/2,y-5,dig?v[1].toFixed(3):fmt(v[1]),{a:'middle',fs:11.5,w:650})+T(x+bw/2,h-18,v[0],{a:'middle',fs:11,c:'var(--mute)'})})};
    bars(0,half,'pages removed',[['fixed',B.now.removed,'var(--acc)'],['bug',B.below31_nomask.removed,'var(--bad)']],2400,0);
    bars(half+20,half,'removed pages: similarity',[['est., fixed',B.now.mean_estimate_removed_vs_root,'var(--acc)'],['J, fixed',B.now.mean_jaccard_removed_vs_root,'var(--dim)'],['est., bug',B.below31_nomask.mean_estimate_removed_vs_root,'var(--bad)'],['J, bug',B.below31_nomask.mean_jaccard_removed_vs_root,'var(--dim)']],1,1);
    el.innerHTML=svg(W,h,g,'The bug removed 2,184 pages against 971; estimated similarity 0.788 against true 0.335')}


  // the bug, worked: one page, two functions with A below 2^31, then the 32-bit cut
  function bugx(){const el=$('nm-bugx');if(!el)return;const D=N.bx,W=RD.width(el),ml=40,mr=12,X2=4294967296,cols=['var(--acc)','var(--c4)'];
    const X=x=>ml+(x/X2)*(W-ml-mr);let out='';
    const xax=(g,y)=>{[[0,'0'],[X2/2,'2\u00b3\u00b9'],[X2,'2\u00b3\u00b2']].forEach(([v,l])=>{g.s+=T(X(v),y+14,l,{a:'middle',fs:10.5,c:'var(--mute)'})});g.s+=T(W-mr,y+26,'x, the shingle\u2019s hash',{a:'end',fs:10.5,c:'var(--mute)'})};
    const nar=W<560;[D.f1,D.f2].forEach((f,fi)=>{const h=nar?206:196,mt=nar?42:30,mb=34,Y=u=>mt+(1-u/4)*(h-mt-mb),c=cols[fi],g={s:''},n=D.x.length;
      g.s+='<rect x="'+ml+'" y="'+Y(1).toFixed(1)+'" width="'+(W-ml-mr)+'" height="'+(Y(0)-Y(1)).toFixed(1)+'" fill="var(--line)" opacity=".45"/>';
      [0,1,2,3,4].forEach(u=>{g.s+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+Y(u).toFixed(1)+'" y2="'+Y(u).toFixed(1)+'" stroke="var(--line)"/>'+T(ml-5,Y(u)+4,u?(u>1?u:'')+'P':'0',{a:'end',fs:10.5,c:'var(--mute)'})});
      g.s+='<line x1="'+X(0)+'" x2="'+X(X2)+'" y1="'+Y(f.B/D.P).toFixed(1)+'" y2="'+Y((f.A*X2+f.B)/D.P).toFixed(1)+'" stroke="var(--dim)" stroke-dasharray="4 3"/>';
      D.x.forEach((x,i)=>{const r=f.raw_over_P[i],m=f.mod_over_P[i];if(f.k[i]>0)g.s+='<line x1="'+X(x).toFixed(1)+'" x2="'+X(x).toFixed(1)+'" y1="'+(Y(r)+4).toFixed(1)+'" y2="'+(Y(m)-5).toFixed(1)+'" stroke="var(--dim)" stroke-width=".8" opacity=".7"/>';
        g.s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+Y(r).toFixed(1)+'" r="2.6" fill="none" stroke="var(--dim)"/>'});
      for(let i=1;i<n;i++)if(f.k[i]===f.k[i-1])g.s+='<line x1="'+X(D.x[i-1]).toFixed(1)+'" x2="'+X(D.x[i]).toFixed(1)+'" y1="'+Y(f.mod_over_P[i-1]).toFixed(1)+'" y2="'+Y(f.mod_over_P[i]).toFixed(1)+'" stroke="'+c+'" stroke-width="1.6"/>';
      D.x.forEach((x,i)=>{const m=Y(f.mod_over_P[i]),cand=f.candidates.includes(i),mn=i===f.min;
        if(cand)g.s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+m.toFixed(1)+'" r="6.5" fill="none" stroke="'+c+'" stroke-width="1.4"/>';
        g.s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+m.toFixed(1)+'" r="'+(mn?4.6:3)+'" fill="'+c+'"'+(mn?' stroke="var(--ink)" stroke-width="1.2"':'')+'/>';
        if(mn)g.s+=T(X(x)+(i>n/2?-9:9),m-9,'minimum',{a:i>n/2?'end':'start',fs:11,w:650,c:'var(--ink)'})});
      const drops=f.candidates.length-1;
      const t1='Function '+(fi+1)+': A = '+fmt(f.A)+' (below 2\u00b3\u00b9)',t2=drops+' drop'+(drops===1?'':'s')+'; minimum '+(f.min===0?'on the smallest x':'just after a drop');
      g.s+='<circle cx="6" cy="12" r="4.5" fill="'+c+'"/>'+(nar?T(16,16,t1,{fs:12,w:650})+T(16,32,t2,{fs:12,w:650}):T(16,16,t1+': '+t2,{fs:12,w:650}));
      xax(g,h-mb);out+=svg(W,h,g.s,'Function '+(fi+1)+': values after mod P rise in '+(drops+1)+' stretches; the minimum is '+(f.min===0?'the smallest x':'the first shingle after a drop'))});
    {const h=176,mt=30,mb=34,Y=v=>mt+(1-v/X2)*(h-mt-mb),g={s:''};
      [0,0.5,1].forEach(u=>{g.s+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+Y(u*X2).toFixed(1)+'" y2="'+Y(u*X2).toFixed(1)+'" stroke="var(--line)"/>'+T(ml-5,Y(u*X2)+4,u===0?'0':u===1?'2\u00b3\u00b2':'2\u00b3\u00b9',{a:'end',fs:10.5,c:'var(--mute)'})});
      [D.f1,D.f2].forEach((f,fi)=>{const c=cols[fi];D.x.forEach((x,i)=>{const mn=i===f.min_cut,y=Y(f.cut[i]);
        g.s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+(mn?4.6:3)+'" fill="'+c+'"'+(mn?' stroke="var(--ink)" stroke-width="1.2"':'')+'/>';
        if(mn)g.s+=T(X(x)+(i>D.x.length/2?-9:9),y-8,'minimum, function '+(fi+1),{a:i>D.x.length/2?'end':'start',fs:11,w:650})})});
      g.s+=T(ml,16,(nar?'Last 32 bits kept: order gone':'Last 32 bits kept (the fix): the order of x is gone'),{fs:12,w:650});xax(g,h-mb);
      out+=svg(W,h,g.s,'With the last 32 bits kept the values are scattered and the minimums fall anywhere')}
    el.innerHTML=out}

  // section 6: candidates by exact Jaccard
  function cand(){const el=$('nm-cand');if(!el)return;const Bn=N.lsh.candidate_jaccard_bins,W=RD.width(el),ml=46,mr=10,mt=24,mb=36,h=236;
    const ks=Object.keys(Bn).sort(),vals=ks.map(k=>Bn[k]+(k==='0.9'?N.lsh.candidate_jaccard_1:0)),mx=Math.max(...vals),bw=(W-ml-mr)/10,Y=v=>mt+(1-v/mx)*(h-mt-mb);let g='';
    [0,5000,10000].forEach(v=>{g+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+T(ml-6,Y(v)+4,fmt(v),{a:'end',fs:11,c:'var(--mute)'})});
    ks.forEach((k,i)=>{const v=vals[i],x=ml+i*bw,lo=+k;g+='<rect x="'+(x+2).toFixed(1)+'" y="'+Y(v).toFixed(1)+'" width="'+(bw-4).toFixed(1)+'" height="'+(h-mb-Y(v)).toFixed(1)+'" rx="2" fill="'+(lo>=0.8?'var(--acc)':lo>=0.5?'var(--c4)':'var(--bad)')+'" opacity=".8"><title>J '+k+' to '+(lo+0.1).toFixed(1)+': '+fmt(v)+' pairs</title></rect>';
      if(v>0)g+=T(x+bw/2,Y(v)-4,fmt(v),{a:'middle',fs:W<480?9.5:10.5});g+=T(x,h-mb+14,k,{a:'middle',fs:11,c:'var(--mute)'})});
    g+=T(ml+10*bw,h-mb+14,'1.0',{a:'middle',fs:11,c:'var(--mute)'});
    const x75=ml+7.5*bw;g+='<line x1="'+x75+'" x2="'+x75+'" y1="'+mt+'" y2="'+(h-mb)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+T(ml+7*bw-6,mt-8,'0.75 target (dashed)',{a:'end',fs:11,w:650});
    g+=T((ml+W-mr)/2,h-4,'exact Jaccard of the candidate pair',{a:'middle',fs:11.5,c:'var(--mute)'});
    el.innerHTML=svg(W,h,g,'Candidate pairs by exact Jaccard')}

  // section 7: per file against global
  function glob(){const el=$('nm-glob-fig');if(!el)return;const L=N.lsh,W=RD.width(el),lab=110,rh=34,h=2*rh+12,mx=L.fineweb_14x8_removed;let g='';
    [['per WARC file',L.per_warc_removed,'var(--c4)'],['whole pool',L.fineweb_14x8_removed,'var(--acc)']].forEach(([l,v,c],i)=>{const y=6+i*rh,w=v/mx*(W-lab-110);
      g+=T(lab-8,y+18,l,{a:'end',fs:12.5,w:600})+'<rect x="'+lab+'" y="'+(y+4)+'" width="'+w.toFixed(1)+'" height="20" rx="3" fill="'+c+'" opacity=".8"/>'+T(lab+w+6,y+18,fmt(v)+' removed',{fs:12.5})});
    el.innerHTML=svg(W,h,g,'Per file 3,696 removed, whole pool 18,021')}


  // What sparrow gained: each measure on its own scale, the six runs as dots (two seeds per recipe)
  function spfig(){const el=$('nm-spfig');if(!el)return;const cap=$('nm-spcap');
    if(!N.sp){el.innerHTML='<p class="small">The runs without stage 6 and with 28 &times; 4 had not finished when this page was built.</p>';if(cap)cap.textContent='';return}
    const S=N.sp,ms=S.measures.slice(0,5),W=RD.width(el),n=W<480,lab=n?86:120,rh=44,h=ms.length*rh+40,x0=lab+8,x1=W-14;
    const RC=[['first_wet_nomh','no stage 6','var(--c2)'],['first_wet','14 \u00d7 8 (FineWeb)','var(--acc)'],['first_wet_agg','28 \u00d7 4','var(--c4)']];let g='';
    ms.forEach((m,i)=>{const y=8+i*rh,vals=S.runs.map(r=>r.final[m.key]),lo=Math.min(...vals),hi=Math.max(...vals),pad=(hi-lo)*0.25||0.001,a=lo-pad,b=hi+pad,X=v=>x0+(v-a)/(b-a)*(x1-x0);
      g+=T(lab,y+16,m.label.replace(' bits per byte',' bpb'),{a:'end',fs:12,w:650})+T(lab,y+30,m.chance!=null?'chance '+m.chance:'lower is better',{a:'end',fs:10.5,c:'var(--mute)'});
      g+='<line x1="'+x0+'" x2="'+x1+'" y1="'+(y+20)+'" y2="'+(y+20)+'" stroke="var(--line)"/>'+T(x0,y+38,a.toFixed(m.digits),{fs:10,c:'var(--mute)'})+T(x1,y+38,b.toFixed(m.digits),{a:'end',fs:10,c:'var(--mute)'});
      RC.forEach(([rc,l,c],k)=>{const rs=S.runs.filter(r=>r.recipe===rc),mean=rs.reduce((t,r)=>t+r.final[m.key],0)/rs.length;
        g+='<line x1="'+X(mean).toFixed(1)+'" x2="'+X(mean).toFixed(1)+'" y1="'+(y+10)+'" y2="'+(y+30)+'" stroke="'+c+'" stroke-width="2"/>';
        rs.forEach(r=>{g+='<circle cx="'+X(r.final[m.key]).toFixed(1)+'" cy="'+(y+20)+'" r="4.5" fill="'+c+'" stroke="var(--card)"><title>'+l+', seed '+r.seed+': '+r.final[m.key].toFixed(m.digits)+'</title></circle>'})})});
    const ly=h-14;let lx=x0;RC.forEach(([rc,l,c])=>{g+='<circle cx="'+(lx+5)+'" cy="'+(ly-4)+'" r="4.5" fill="'+c+'"/>'+T(lx+13,ly,l,{fs:11.5});lx+=n?(W-x0)/3:150});
    el.innerHTML=svg(W,h,g,'Final scores of the six sparrow runs on five measures');
    if(cap)cap.textContent='Each row on its own scale: dots are the two seeds of each recipe, the short line their mean. sparrow, 60M weights, 160M tokens per run.'}

  // the verdict table
  function spres(){const el=$('nm-sp-result');if(!el)return;
    if(!N.sp){el.innerHTML='<p class="small"><b>Runs pending.</b> The runs without stage 6 and with 28 &times; 4 had not finished when this page was built.</p>';return}
    const S=N.sp,ms=S.measures,cell=(v,m)=>'<td class="n">'+(v.diff>=0?'+':'&minus;')+Math.abs(v.diff).toFixed(m.digits)+'<br><span class="small">'+Math.abs(v.gap_sd).toFixed(1)+' &times; '+v.sd_used.toFixed(m.digits+1)+(v.floored?' (floor)':'')+'</span><br><span class="nm-vd '+(v.verdict==='cannot tell'?'ct':v.verdict==='better'?'ok':'no')+'">'+v.verdict+'</span></td>';
    const row=m=>'<tr><td>'+m.label+(m.lower_better?' (lower is better)':' (accuracy as a share; chance '+m.chance+')')+'</td>'+cell(S.nomh_vs_first_wet[m.key],m)+cell(S.agg_vs_first_wet[m.key],m)+'</tr>';
    const grp=t=>'<tr><td colspan="3"><b>'+t+'</b></td></tr>';
    el.innerHTML='<div class="tw"><table class="nm-t"><tr><th>Measure</th><th class="n">No stage 6</th><th class="n">28 &times; 4</th></tr>'+
      grp('The course\'s main measures')+ms.slice(0,5).map(row).join('')+grp('Lesson 2\'s contrasts: other reference text')+ms.slice(5).map(row).join('')+'</table></div>'+
      '<p class="small">Each cell: the recipe minus stage 6 at 14 &times; 8 (two seeds each); then that gap in spreads &times; the spread used (pooled, or the noise floor when larger); then the verdict. Sign: for bits per byte, + means worse than 14 &times; 8; for accuracy, &minus; means worse.</p>'}
  const all=()=>{pair();tiles();jac();cloud();bands();scurve();chain();sizes();bug();bugx();cand();glob();spfig();spres();if(toyA)toyA.redraw()};
  RD.onRender(all);RD.onResize(all);all();
})();
