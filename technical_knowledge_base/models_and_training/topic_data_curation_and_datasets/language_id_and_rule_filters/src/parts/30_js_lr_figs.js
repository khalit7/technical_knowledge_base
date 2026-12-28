// ---- Reading tab figures (lesson 4). Data: window.LR (22_js_lr_data.js); world drawings: window.DCW ----
(function(){
  if(!window.LR||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,L=window.LR,X=L.examples;
  const num=n=>Number(n).toLocaleString('en-US'),pct=(a,b,d)=>(100*a/b).toFixed(d===undefined?1:d);
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+' fill="'+(o.c||'var(--ink)')+'">'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
  // this lesson's runs join the world's drawings (DCW.data.runs), and chance for the tests
  if(window.DCW&&DCW.data){Object.assign(DCW.data.runs,L.dcw_runs);Object.entries(L.chance).forEach(([m,c])=>{if(DCW.data.metrics[m])DCW.data.metrics[m].chance=c})}
  const cut=(t,n)=>t.length>n?t.slice(0,t.lastIndexOf(' ',n))+' ...':t;
  const card=(e,title,verdict,good)=>'<div class="lr-page '+(good?'good':'bad')+'"><div class="hd"><b>'+esc(title)+'</b><span class="m">WARC '+e.warc+', page '+e.n+'; '+num(e.chars)+' characters</span></div><pre>'+esc(cut(e.head.join(' | '),150))+(e.lines>e.head.length?' | ...':'')+'</pre><div class="ft">'+verdict+'</div></div>';

  // opening: four pages after extraction
  function pages(){const el=$('lr-pages');if(!el)return;
    const R=[['clear','A painter\'s blog post'],['short','A one-line notice'],['code','A programming note: prose, then PHP'],['mixed','A cookie notice in two languages']];
    el.innerHTML=R.map(([k,t])=>{const e=X[k],kept=e.fate==='kept';return card(e,t,(kept?'&#10003; kept: ':'&#10007; removed: ')+'top guess '+esc(e.top[0][0])+' '+e.top[0][1].toFixed(3)+', English score '+e.en.toFixed(3)+(kept?'':' (0.65 or below)'),kept)}).join('')}

  // section 1: pieces of a word, one average, 176 probabilities
  function ngram(){const el=$('lr-ngram');if(!el)return;const W=RD.width(el),G=X.lid,e=X.clear;
    let h='<div class="small" style="margin:0 0 4px"><b>2.</b> "crawl" becomes '+G.crawl.length+' pieces of 2 to 4 characters (&lt; and &gt; mark the word\'s edges):</div><div>'+G.crawl.map(p=>'<span class="lr-pc">'+esc(p)+'</span>').join('')+'</div>';
    h+='<div class="small" style="margin:6px 0 4px">"the" is in the model\'s word list, so it keeps itself as one more piece:</div><div>'+G.the.map((p,i)=>'<span class="lr-pc'+(i===0?' w':'')+'">'+esc(p)+'</span>').join('')+'</div>';
    h+='<div class="small" style="margin:8px 0 4px"><b>3 and 4.</b> Each piece has a row of '+G.dim+' numbers (one of '+num(G.bucket)+' rows, found by hashing the piece); the page is the average of all its pieces\' rows: '+G.dim+' numbers for the whole page.</div>';
    const bw=W,rh=26,top=6,lab=44,x0=lab,x1=bw-60,Xs=v=>x0+v*(x1-x0);let s='';
    e.top.forEach((t,i)=>{const y=top+i*rh;s+=T(x0-8,y+15,t[0],{a:'end',w:i?null:700})+'<rect x="'+x0+'" y="'+(y+3)+'" width="'+Math.max(1.5,Xs(t[1])-x0).toFixed(1)+'" height="16" rx="3" fill="'+(i?'var(--dim)':'var(--good)')+'"/>'+T(Xs(t[1])+5,y+16,t[1].toFixed(3),{fs:12})});
    const yb=top+e.top.length*rh;s+='<line x1="'+Xs(0.65).toFixed(1)+'" x2="'+Xs(0.65).toFixed(1)+'" y1="'+top+'" y2="'+yb+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+T(Xs(0.65),yb+14,'0.65',{a:'middle',fs:11.5,c:'var(--mute)'});
    h+='<div class="small" style="margin:8px 0 2px"><b>5.</b> The '+G.labels+' probabilities sum to 1; the five largest for this page:</div>'+svg(bw,yb+20,s,'The five largest language probabilities of the blog post');
    el.innerHTML=h}

  // section 2: histogram of English scores with a movable threshold
  let thr=0.65;
  function hist(){const el=$('lr-hist');if(!el)return;const H=L.en_hist,W=RD.width(el),n=W<520,l=n?44:56,r=8,t=10,ph=190,b=ph-36,mx=Math.max(...H);
    const Xb=i=>l+i/H.length*(W-l-r),Y=v=>b-Math.sqrt(v/mx)*(b-t);let s='';
    [10000,100000,mx].forEach(v=>{s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(l-4,Y(v)+4,v>=1000?(v/1000).toFixed(0)+'k':String(v),{a:'end',fs:11,c:'var(--mute)'})});
    H.forEach((v,i)=>{const lo=i/H.length,kept=lo>=thr-1e-9;s+='<rect x="'+(Xb(i)+1).toFixed(1)+'" y="'+Y(v).toFixed(1)+'" width="'+(Xb(i+1)-Xb(i)-2).toFixed(1)+'" height="'+(b-Y(v)).toFixed(1)+'" fill="'+(kept?'var(--good)':'var(--bad)')+'" opacity="'+(kept?.85:.55)+'"/>'});
    const xt=l+thr*(W-l-r);s+='<line x1="'+xt.toFixed(1)+'" x2="'+xt.toFixed(1)+'" y1="'+t+'" y2="'+b+'" stroke="var(--ink)" stroke-width="1.6" stroke-dasharray="5 3"/>';
    [0,0.25,0.5,0.75,1].forEach(v=>{s+=T(l+v*(W-l-r),b+15,v.toFixed(2),{a:v===0?'start':v===1?'end':'middle',fs:11,c:'var(--mute)'})});
    s+=T((l+W-r)/2,b+31,'English score; bar height: pages (square-root scale)',{a:'middle',fs:11.5,c:'var(--mute)'});
    el.innerHTML=svg(W,ph,s,'Pages by English score');
    const row=L.thresholds.find(x=>Math.abs(x[0]-thr)<1e-9),c=$('lr-hist-cap');
    if(c&&row)c.innerHTML='Above '+thr+': <b>'+num(row[1])+'</b> pages kept ('+pct(row[1],L.pages)+'% of all pages), '+num(row[2])+' tokens. Green bars: kept; red: removed. Bars are bins of 0.05, so a threshold inside a bin is drawn at the bin\'s edge; the counts are exact.'}
  function histChips(){const c=$('lr-hist-th');if(!c||c.dataset.on)return;c.dataset.on=1;c.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;thr=+b.dataset.th;c.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));hist()})}

  // section 3: the chain, family by family
  function funnel(){const el=$('lr-funnel');if(!el)return;const C=L.chain,N=L.chain_total.pages,TK=L.chain_total.tokens,W=RD.width(el),n=W<520,lab=n?0:128,x0=lab+6,x1=W-6,rh=n?58:44;
    const F=[['gopher_rep','Gopher repetition'],['gopher_q','Gopher quality'],['c4','C4 line rules'],['fineweb','FineWeb\'s rules']];let left=N,s='',y=4;const Xs=v=>x0+v/N*(x1-x0);
    s+=(n?T(x0,y+12,'English pages entering',{w:650}):T(lab,y+16,'enter',{a:'end',w:650}))+'<rect x="'+x0+'" y="'+(y+(n?16:4))+'" width="'+(x1-x0).toFixed(1)+'" height="16" rx="3" fill="var(--dim)"/>'+T(x0+6,y+(n?28:16),num(N)+' pages, '+(TK/1e6).toFixed(0)+'M tokens',{fs:11.5,w:650});y+=rh;
    F.forEach(([k,t])=>{const r=C[k].pages,yy=y+(n?16:4);
      s+=n?T(x0,y+12,t,{w:650}):T(lab,y+16,t,{a:'end',w:650});
      s+='<rect x="'+x0+'" y="'+yy+'" width="'+(Xs(left-r)-x0).toFixed(1)+'" height="16" rx="3" fill="var(--dim)"/><rect x="'+Xs(left-r).toFixed(1)+'" y="'+yy+'" width="'+Math.max(2,Xs(left)-Xs(left-r)).toFixed(1)+'" height="16" rx="3" fill="var(--bad)" opacity=".8"/>';
      s+=T(x0,yy+30,'\u2212'+num(r)+' pages ('+pct(r,N)+'%), \u2212'+(C[k].tokens/1e6).toFixed(1)+'M tokens'+(n?'':' ('+pct(C[k].tokens,TK)+'%)'),{fs:11.5,c:'var(--mute)'});left-=r;y+=rh+(n?4:12)});
    s+=(n?T(x0,y+12,'kept',{w:650}):T(lab,y+16,'kept',{a:'end',w:650}))+'<rect x="'+x0+'" y="'+(y+(n?16:4))+'" width="'+(Xs(left)-x0).toFixed(1)+'" height="16" rx="3" fill="var(--good)"/>'+T(x0,y+(n?46:34),num(left)+' pages ('+pct(left,N)+'%), '+(C.kept.tokens_after_edits/1e6).toFixed(1)+'M tokens'+(n?'':' ('+pct(C.kept.tokens_after_edits,TK)+'%) after C4\'s line edits'),{fs:11.5,w:650});
    el.innerHTML=svg(W,y+(n?54:42),s,'English pages through the four rule families')}

  // section 4: Gopher's right and wrong drops
  function gopher(){const el=$('lr-gopher-fig');if(!el)return;const g=(k,t,stat,good)=>card(X[k],t,(good?'labeller: GOOD, a wrong drop':'labeller: JUNK, a right drop')+'; '+stat,!good);
    el.innerHTML='<div class="small" style="font-weight:650;margin:0 0 4px">Repetition</div>'+g('rep_right','A shop page',pct(X.rep_right.dup_lines,1,0)+'% duplicate lines (limit 30%)',false)+g('rep_wrong','A how-to guide',pct(X.rep_wrong.rep5,1,1)+'% of characters in repeated 5-word sequences (limit 15%)',true)+
      '<div class="small" style="font-weight:650;margin:8px 0 4px">Quality</div>'+g('q_right','A site\'s menu',pct(X.q_right.alpha_share,1,1)+'% of words contain a letter (limit 80%)',false)+g('q_wrong','API documentation with code',pct(X.q_wrong.alpha_share,1,1)+'% of words contain a letter (limit 80%)',true)}

  // section 5: the world's C4 page
  function c4(){const el=$('lr-c4doc');if(!el||!window.DCW)return;const d=DCW.data.docs.c4_lines,L=d.lines,show=new Set([0,1,2,3,L.length-1]);let h='',gap=0;   // the world's page, middle lines folded
    L.forEach((l,i)=>{if(!show.has(i)){gap++;return}if(gap){h+='<div class="ln k"><span>&#10003;</span><span class="mute">... '+gap+' more kept lines of how-to steps ...</span></div>';gap=0}
      h+='<div class="ln '+(l.keep?'k':'x')+'"><span>'+(l.keep?'&#10003;':'&#10007;')+'</span><span>'+(l.keep?esc(l.t.replace(/\u2014/g,'-')):'<s>'+esc(l.t)+'</s><br><span class="mute small">'+esc(l.why)+'</span>')+'</span></div>'});
    el.innerHTML='<div class="lr-page"><div class="hd"><b>'+esc(d.title)+'</b><span class="m">'+esc(d.where)+'; '+L.filter(l=>l.keep).length+' of '+L.length+' lines kept</span></div><div class="lr-lines">'+h+'</div></div>'}

  // section 6: histograms of the labeller's GOOD and JUNK pages
  const ST=[['st_punct','lines ending in punctuation',0.12,'FineWeb: remove below 0.12','line punctuation'],['st_short','lines of 30 characters or fewer',0.67,'FineWeb: remove above 0.67','short lines'],['st_dup','characters in duplicated lines',0.01,'FineWeb: remove above 0.01','duplicated lines'],['st_nl','line breaks per word',0.3,'FineWeb\'s code: remove above 0.3','line breaks'],['st_digit','characters that are digits',null,'no rule (a candidate)','digits'],['st_upper','letters that are capitals',null,'no rule (a candidate)','capitals']];
  let st='st_nl';
  function method(){const el=$('lr-method');if(!el||!L.method||!L.method.hist)return;const M=L.method,H=M.hist[st],D=ST.find(x=>x[0]===st),W=RD.width(el),l=44,r=8,t=12,ph=200,b=ph-38,nb=H.good.length;
    const ng=M.good,nj=M.junk,sg=H.good.map(v=>v/ng),sj=H.junk.map(v=>v/nj),mx=Math.max(...sg,...sj),lo=H.edges[0],hi=H.edges[nb];
    const Xv=v=>l+(v-lo)/(hi-lo)*(W-l-r),Y=v=>b-v/mx*(b-t),bw=(W-l-r)/nb;let s='';
    for(let i=0;i<=4;i++){const v=mx*i/4;s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(l-4,Y(v)+4,(100*v).toFixed(0)+'%',{a:'end',fs:11,c:'var(--mute)'})}
    sg.forEach((v,i)=>{const x=l+i*bw;s+='<rect x="'+(x+1).toFixed(1)+'" y="'+Y(v).toFixed(1)+'" width="'+(bw/2-1).toFixed(1)+'" height="'+(b-Y(v)).toFixed(1)+'" fill="var(--good)"/><rect x="'+(x+bw/2).toFixed(1)+'" y="'+Y(sj[i]).toFixed(1)+'" width="'+(bw/2-1).toFixed(1)+'" height="'+(b-Y(sj[i])).toFixed(1)+'" fill="var(--bad)" opacity=".75"/>'});
    if(D[2]!==null&&D[2]<=hi){const xt=Xv(D[2]);s+='<line x1="'+xt.toFixed(1)+'" x2="'+xt.toFixed(1)+'" y1="'+t+'" y2="'+b+'" stroke="var(--ink)" stroke-width="1.6" stroke-dasharray="5 3"/>'+T(Math.min(xt+4,W-r),t+10,String(D[2]),{a:xt>W-60?'end':'start',fs:11.5,w:650})}
    [0,0.5,1].forEach(f=>{const v=lo+f*(hi-lo);s+=T(Xv(v),b+15,(+v.toFixed(3)).toString()+(f===1?'+':''),{a:f===0?'start':f===1?'end':'middle',fs:11,c:'var(--mute)'})});
    s+=T((l+W-r)/2,b+31,'share of '+D[1],{a:'middle',fs:11.5,c:'var(--mute)'});
    el.innerHTML=svg(W,ph,s,'Histogram of '+D[1]+' for GOOD and JUNK pages')+'<div class="small"><span class="lr-pc" style="background:var(--good);color:var(--bg)">GOOD '+num(ng)+'</span> <span class="lr-pc" style="background:var(--bad);color:var(--bg)">JUNK '+num(nj)+'</span> each bar: share of that set\'s pages</div>';
    const c=$('lr-method-cap');if(c)c.textContent='Pages of the c4 recipe the labeller read ('+num(M.n)+'), statistic computed on the C4-edited text; dashed: '+D[3]+'.'}
  function methodChips(){const c=$('lr-m-st');if(!c||c.dataset.on)return;c.dataset.on=1;c.innerHTML=ST.map(x=>'<button data-s="'+x[0]+'"'+(x[0]===st?' class="on"':'')+'>'+esc(x[4])+'</button>').join('');
    c.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;st=b.dataset.s;c.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));method()})}

  // section 8: every run on one measure
  const AM=[['bpb_c4_domains','C4 bits per byte'],['hellaswag_acc','HellaSwag'],['arc_easy_acc','ARC-Easy'],['piqa_acc','PIQA'],['sciq_acc','SciQ']];let am='bpb_c4_domains';
  function abl(){const el=$('lr-abl-fig');if(!el||!window.DCW)return;const R=L.dcw_order.filter(r=>DCW.data.runs[r]);if(!R.length){el.innerHTML='<p class="small mute">Runs pending.</p>';return}DCW.draw(el,'metric',{metric:am,recipes:R})}
  function ablChips(){const c=$('lr-abl-ch');if(!c||c.dataset.on)return;c.dataset.on=1;c.innerHTML=AM.map(x=>'<button data-m="'+x[0]+'"'+(x[0]===am?' class="on"':'')+'>'+x[1]+'</button>').join('');
    c.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;am=b.dataset.m;c.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));abl()})}

  function all(){[histChips,methodChips,ablChips,pages,ngram,hist,funnel,gopher,c4,method,abl].forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(e)}})}
  RD.onRender(all);RD.onResize(all);all();
})();
