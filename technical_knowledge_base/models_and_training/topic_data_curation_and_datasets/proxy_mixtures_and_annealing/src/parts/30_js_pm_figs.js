// ---- Reading tab figures (lesson 12, prefix pm). Data: window.PM (src/data/l12_data.json, written by src/runs/make_data.py) ----
(function(){
  if(!window.PM||!window.RD)return;
  const P=window.PM,$=id=>document.getElementById(id),esc=RD.esc;
  const S=['web','qa','edu','wiki'],COL={web:'var(--c1)',qa:'var(--c2)',edu:'var(--c3)',wiki:'var(--c5)'};
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+' fill="'+(o.c||'var(--ink)')+'">'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
  const R=(x,y,w,h,f,o)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" fill="'+f+'"'+(o||'')+'/>';
  const L=(x1,y1,x2,y2,c,o)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+(c||'var(--line)')+'"'+(o||'')+'/>';
  const pct=x=>(100*x).toFixed(0)+'%';
  // one mix as a stacked bar; labels inside segments wide enough
  function stack(x,y,w,h,mix,lab){let s='',cx=x;S.forEach(k=>{const v=mix[k]||0,ww=v*w;if(ww<=0)return;s+=R(cx,y,ww,h,COL[k],' opacity="0.88"');
      if(lab&&ww>34)s+=T(cx+ww/2,y+h/2+4,k+' '+pct(v),{a:'middle',fs:10.5,c:'#fff',w:600});cx+=ww});return s}
  function legend(W){let s='',x=0;S.forEach(k=>{s+=R(x,2,11,11,COL[k])+T(x+15,12,k,{fs:12});x+=Math.max(52,W/5)});return s}
  const draws=[];const reg=f=>{draws.push(f);RD.onRender(f);f()};RD.onResize(()=>draws.forEach(f=>f()));
  const D3=v=>v==null?'queued':v.toFixed(3);

  // opening: natural shares as one bar
  reg(function(){const el=$('pm-src-bar');if(!el)return;const W=RD.width(el),h=58;const nat={};S.forEach(k=>nat[k]=P.sources[k].natural);
    el.innerHTML=svg(W,h,legend(W)+'<g transform="translate(0,20)">'+stack(0,0,W,26,nat,true)+'</g>'+T(0,h-2,'natural shares of the four sources\u2019 tokens',{fs:11,c:'var(--mute)'}),'Natural shares of the four sources')});

  // section 1: compute
  reg(function(){const el=$('pm-cost');if(!el)return;const W=RD.width(el),F=P.flops,lab=Math.min(150,W*0.36),bw=W-lab-10,rh=40,h=3*rh+8;
    const rows=[['one proxy',F.proxy,'var(--c4)'],['43 proxies (the swarm)',F.swarm,'var(--c4)'],['one sparrow run',F.sparrow,'var(--acc)']];let s='';
    rows.forEach((r,i)=>{const y=i*rh+4,w=Math.max(2,bw*r[1]/F.sparrow);s+=T(lab-8,y+20,r[0],{a:'end',fs:12.5});s+=R(lab,y+6,w,22,r[2],' rx="4"');
      const txt=(r[1]/1e16).toFixed(r[1]<1e15?3:2)+'\u00d710\u00b9\u2076';s+=w>90?T(lab+w-6,y+21,txt,{a:'end',fs:11.5,c:'#fff',w:600}):T(lab+w+6,y+21,txt,{fs:11.5})});
    el.innerHTML=svg(W,h,s,'Training compute of a proxy, the swarm and sparrow')});

  // section 2: the three baselines
  const BN={natural:'natural shares',equal:'equal weights',webonly:'all FineWeb rows',best:'chosen mix'};
  function mixRows(el,names,valOf,title){const W=RD.width(el),lab=Math.min(112,W*0.27),val=70,bw=W-lab-val-8,rh=38,h=names.length*rh+26;let s=legend(W);
    names.forEach((n,i)=>{const y=24+i*rh,m=n==='best'?(P.fit&&P.fit.best_mix):P.mixes.find(x=>x.name===n).weights;s+=T(lab-8,y+19,BN[n]||n,{a:'end',fs:12.5,w:n==='best'?650:null});
      if(m)s+=stack(lab,y+4,bw,24,m,true);else s+=T(lab+4,y+20,'queued',{c:'var(--mute)'});s+=T(W-4,y+20,valOf(n),{a:'end',fs:12.5,w:600})});
    el.innerHTML=svg(W,h,s,title)}
  const pxC4=n=>{const q=P.proxy_seeds&&P.proxy_seeds.c4[n];if(q&&q.length)return (q.reduce((a,b)=>a+b,0)/q.length).toFixed(3);const r=P.proxies[n];return r?r.final.bpb_c4_domains.toFixed(3):'queued'};
  reg(function(){const el=$('pm-base-fig');if(el)mixRows(el,['natural','equal','webonly'],pxC4,'Three baseline mixes and their proxies\u2019 C4 bits per byte (mean of three seeds)')});

  // section 3: the swarm, a stepper
  (function(){const card=$('pm-sw-card'),el=$('pm-sw');if(!card||!el)return;
    const drawn=P.mixes.filter(m=>m.kind==='dirichlet'),base=P.mixes.filter(m=>m.kind==='baseline');
    const caps=['40 mixes drawn from a flat Dirichlet: every row adds up to 100%.','Each proxy\u2019s C4 bits per byte after 25M tokens, as a dot on the scale at the right.','Sorted, best at the top: read which colour widens towards the top.','The three baselines take their places in the order (marked); the fit never sees them.'];
    function draw(i){const W=RD.width(el),narrow=W<520,sc=narrow?92:150,bw=W-sc-14-(i>=3?0:0),rh=narrow?9:10,n=i>=3?43:40;
      let rows=(i>=3?drawn.concat(base):drawn).map(m=>({m,r:P.proxies[m.name]}));
      const have=rows.every(o=>o.r);if(i>=2&&have)rows.sort((a,b)=>a.r.final.bpb_c4_domains-b.r.final.bpb_c4_domains);
      const vals=rows.filter(o=>o.r).map(o=>o.r.final.bpb_c4_domains),lo=vals.length?Math.min(...vals):0,hi=vals.length?Math.max(...vals):1;
      const X=v=>W-sc+8+(v-lo)/Math.max(1e-9,hi-lo)*(sc-24),h=22+rows.length*rh+30;let s=legend(W);
      rows.forEach((o,j)=>{const y=22+j*rh;s+=stack(0,y,bw,rh-1.5,o.m.weights,false);if(o.m.kind==='baseline')s+=R(-1,y-0.5,bw+2,rh-0.5,'none',' stroke="var(--ink)" stroke-width="1.6"')+T(bw-3,y+rh-2.5,BN[o.m.name],{a:'end',fs:9.5,c:'#fff',w:700});
        if(i>=1&&o.r)s+='<circle cx="'+X(o.r.final.bpb_c4_domains).toFixed(1)+'" cy="'+(y+rh/2-0.7).toFixed(1)+'" r="'+(o.m.kind==='baseline'?3.6:2.8)+'" fill="'+(o.m.kind==='baseline'?'var(--ink)':'var(--acc)')+'"/>'});
      const yb=22+rows.length*rh+6;
      if(i>=1){if(vals.length){s+=L(W-sc+8,yb,W-16,yb,'var(--mute)');s+=T(W-sc+8,yb+14,lo.toFixed(3),{fs:10.5,c:'var(--mute)'})+T(W-16,yb+14,hi.toFixed(3),{a:'end',fs:10.5,c:'var(--mute)'})+T(W-sc+8+(sc-24)/2,yb+26,'C4 bits per byte',{a:'middle',fs:10.5,c:'var(--mute)'})}
        else s+=T(W-sc+8,yb+14,'proxies queued',{fs:11,c:'var(--mute)'})}
      el.innerHTML=svg(W,h,s,'The swarm: 40 drawn mixes and their proxies\u2019 scores');$('pm-sw-cap').textContent=caps[i]}
    const A=RD.anim({card:'pm-sw-card',ctl:'pm-sw-ctl',n:4,draw,ms:4200,label:'Swarm step',list:'sx-pm-sw'});RD.onRender(()=>A.redraw());RD.onResize(()=>A.redraw());A.redraw()})();

  // section 4: cross-validated predictions against measurements
  reg(function(){const el=$('pm-fit-fig');if(!el)return;const W=RD.width(el),h=Math.min(320,Math.max(240,W*0.7));const F=P.fit;
    if(!F){el.innerHTML=svg(W,60,T(4,30,'The fit runs after the swarm (queued).',{c:'var(--mute)'}),'');return}
    const M=F.models[F.chosen],xs=M.cv_pred,ys=F.y,bs=Object.keys(M.baselines);
    const all=xs.concat(ys,bs.map(b=>M.baselines[b].pred),bs.map(b=>M.baselines[b].proxy)),lo=Math.min(...all)-0.01,hi=Math.max(...all)+0.01;
    const pl=46,pb=34,X=v=>pl+(v-lo)/(hi-lo)*(W-pl-10),Y=v=>h-pb-(v-lo)/(hi-lo)*(h-pb-10);let s='';
    [lo,(lo+hi)/2,hi].forEach(v=>{s+=L(pl,Y(v),W-10,Y(v))+T(pl-4,Y(v)+4,v.toFixed(2),{a:'end',fs:10.5,c:'var(--mute)'})+T(X(v),h-pb+14,v.toFixed(2),{a:'middle',fs:10.5,c:'var(--mute)'})});
    s+=L(X(lo),Y(lo),X(hi),Y(hi),'var(--mute)',' stroke-dasharray="4 3"');
    xs.forEach((x,i)=>{s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+Y(ys[i]).toFixed(1)+'" r="3.2" fill="var(--dim)" stroke="var(--mute)" stroke-width="0.6"/>'});
    const BC={natural:'var(--c4)',equal:'var(--c6)',webonly:'var(--acc)'};
    bs.forEach(b=>{const p=M.baselines[b];s+='<rect x="'+(X(p.pred)-4.5).toFixed(1)+'" y="'+(Y(p.proxy)-4.5).toFixed(1)+'" width="9" height="9" fill="'+BC[b]+'"/>'+T(X(p.pred)+8,Y(p.proxy)+4,BN[b],{fs:11,c:BC[b],w:600})});
    s+=T(pl+(W-pl)/2,h-4,'predicted by a fit that did not see it',{a:'middle',fs:11,c:'var(--mute)'})+'<text transform="translate(11,'+((h-pb)/2)+') rotate(-90)" text-anchor="middle" font-size="11" fill="var(--mute)">measured</text>';
    el.innerHTML=svg(W,h,s,'Cross-validated predictions against measured proxy scores')});
  reg(function(){const el=$('pm-best-fig');if(!el)return;const F=P.fit;
    mixRows(el,['best','natural','equal','webonly'],n=>{if(!F)return 'queued';const M=F.models[F.chosen];return n==='best'?F.best_pred.toFixed(3):M.baselines[n].pred.toFixed(3)},'The chosen mix and the baselines, with predicted proxy scores')});

  // the check on sparrow: C4 per mix, seeds as dots
  reg(function(){const el=$('pm-chk-fig');if(!el)return;const W=RD.width(el),names=['best','natural','equal','webonly'],Sp=P.sparrow,lab=Math.min(118,W*0.3),rh=44,h=names.length*rh+34;
    const vals=names.flatMap(n=>(Sp[n]||[]).map(r=>r.final.bpb_c4_domains));if(!vals.length){el.innerHTML=svg(W,40,T(4,24,'queued',{c:'var(--mute)'}),'');return}
    const wo=(Sp.webonly||[]).map(r=>r.final.bpb_c4_domains),wm=wo.reduce((a,b)=>a+b,0)/Math.max(1,wo.length);
    const lo=Math.min(...vals,wm-3*0.0114)-0.006,hi=Math.max(...vals,wm+3*0.0114)+0.006,X=v=>lab+(v-lo)/(hi-lo)*(W-lab-14);let s='';
    s+=R(X(wm-3*0.0114),4,X(wm+3*0.0114)-X(wm-3*0.0114),names.length*rh,'var(--soft)');
    [lo,(lo+hi)/2,hi].forEach(v=>{s+=L(X(v),4,X(v),names.length*rh+4)+T(X(v),names.length*rh+18,v.toFixed(3),{a:'middle',fs:10.5,c:'var(--mute)'})});
    names.forEach((n,i)=>{const y=i*rh+8,rr=Sp[n]||[];s+=T(lab-8,y+20,BN[n],{a:'end',fs:12.5,w:n==='best'?650:null});
      if(!rr.length){s+=T(lab+6,y+20,'queued',{c:'var(--mute)'});return}
      const m=rr.reduce((a,r)=>a+r.final.bpb_c4_domains,0)/rr.length;s+=R(X(m)-1.5,y+4,3,26,'var(--ink)');
      rr.forEach(r=>{s+='<circle cx="'+X(r.final.bpb_c4_domains).toFixed(1)+'" cy="'+(y+17)+'" r="4.5" fill="var(--acc)" opacity=".75"/>'});s+=T(X(m)+6,y+12,m.toFixed(3),{fs:11,w:600})});
    s+=T(lab+(W-lab)/2,h-2,'C4 bits per byte (lower is better)',{a:'middle',fs:11,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'sparrow at 160M tokens on four mixes')});

  // section 5: DoReMi's loop (static)
  reg(function(){const el=$('pm-drm-fig');if(!el)return;const W=RD.width(el),n=W<480,bw=n?W-20:Math.min(250,W*0.62),x=(W-bw)/2,bh=46,g=18;
    const box=[['1. reference model','trained once, on fixed weights'],['2. excess loss per source','proxy loss \u2212 reference loss, \u2265 0'],['3. weights \u00d7 e^(\u03b7\u03bb), rescaled','plus 0.1% of equal weights'],['4. proxy trains one step','on the loss weighted by the weights'],['5. average the weights','over all steps: the mix']];
    let s='',y=6;const ys=[];box.forEach((b,i)=>{const fill=i===0||i===4?'var(--soft)':'color-mix(in srgb,var(--acc) 10%,var(--card))';s+=R(x,y,bw,bh,fill,' rx="9" stroke="'+(i===0||i===4?'var(--line)':'var(--acc)')+'"');
      s+=T(x+bw/2,y+19,b[0],{a:'middle',fs:12.5,w:650})+T(x+bw/2,y+36,b[1],{a:'middle',fs:11.5,c:'var(--mute)'});ys.push(y);y+=bh+g});
    for(let i=0;i<4;i++)s+=L(x+bw/2,ys[i]+bh,x+bw/2,ys[i+1]-2,'var(--mute)',' stroke-width="1.4" marker-end="url(#pmA)"');
    if(!n){const xr=x+bw+14;s+='<path d="M'+(x+bw)+' '+(ys[3]+bh/2)+' C'+(xr+30)+' '+(ys[3]+bh/2)+' '+(xr+30)+' '+(ys[1]+bh/2)+' '+(x+bw+4)+' '+(ys[1]+bh/2)+'" fill="none" stroke="var(--acc)" stroke-width="1.6" marker-end="url(#pmA)"/>'+T(xr+34,(ys[1]+ys[3])/2+bh/2+4,'every step',{fs:11,c:'var(--acc)'})}
    el.innerHTML=svg(W,y,'<defs><marker id="pmA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker></defs>'+s,'DoReMi\u2019s loop')});

  // section 6: three fits along one line of mixes
  reg(function(){const el=$('pm-law-fig');if(!el)return;const W=RD.width(el),h=Math.min(260,Math.max(200,W*0.55)),F=P.fit;
    if(!F||!F.slice_wiki){el.innerHTML=svg(W,40,T(4,24,'The fits run after the swarm (queued).',{c:'var(--mute)'}),'');return}
    const Z=F.slice_wiki,xs=Z.wiki,lines=[['linear',Z.linear,'var(--mute)'],['quadratic',Z.quadratic,'var(--acc)'],['mixing law',Z.law,'var(--c2)']];
    const all=lines.flatMap(l=>l[1]),lo=Math.min(...all)-0.005,hi=Math.max(...all)+0.005,pl=46,pb=32,X=v=>pl+v/0.75*(W-pl-80),Y=v=>h-pb-(v-lo)/(hi-lo)*(h-pb-10);let s='';
    [lo,(lo+hi)/2,hi].forEach(v=>{s+=L(pl,Y(v),W-80,Y(v))+T(pl-4,Y(v)+4,v.toFixed(3),{a:'end',fs:10.5,c:'var(--mute)'})});
    [0,0.25,0.5,0.75].forEach(v=>{s+=T(X(v),h-pb+14,(100*v)+'%',{a:'middle',fs:10.5,c:'var(--mute)'})});
    lines.forEach(l=>{s+='<polyline fill="none" stroke="'+l[2]+'" stroke-width="2" points="'+xs.map((x,i)=>X(x).toFixed(1)+','+Y(l[1][i]).toFixed(1)).join(' ')+'"/>'+T(X(0.75)+5,Y(l[1][l[1].length-1])+4,l[0],{fs:11,c:l[2],w:600})});
    s+=T(pl+(W-pl-80)/2,h-4,'wiki weight (the rest: web, qa, edu in natural proportions)',{a:'middle',fs:11,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'Three fits along one line of mixes')});

  // section 7: the schedule and C4 along the trunk and branches
  reg(function(){const el=$('pm-ann-fig');if(!el)return;const W=RD.width(el),N=4882,s90=4394,warm=97,pl=46,pr=12,X=st=>pl+st/N*(W-pl-pr);
    const h1=120,h2=170,h=h1+h2+40;let s='';const LR=st=>st<warm?(st+1)/warm:1,LD=st=>st<s90?LR(st):(N-st)/(N-s90),COS=st=>st<warm?(st+1)/warm:0.1+0.9*0.5*(1+Math.cos(Math.PI*(st-warm)/(N-warm)));
    const Y1=v=>8+(1-v)*(h1-20);s+=T(pl,6,'learning rate (share of the peak)',{fs:10.5,c:'var(--mute)'});[0,1].forEach(v=>{s+=L(pl,Y1(v),W-pr,Y1(v))+T(pl-4,Y1(v)+4,String(v),{a:'end',fs:10.5,c:'var(--mute)'})});
    const path=(f,a,b)=>{let p='';for(let st=a;st<=b;st+=12)p+=(p?'L':'M')+X(st).toFixed(1)+' '+Y1(f(st)).toFixed(1)+' ';return p};
    s+='<path d="'+path(COS,0,N)+'" fill="none" stroke="var(--mute)" stroke-dasharray="4 3" stroke-width="1.3"/>';
    s+='<path d="'+path(LR,0,s90)+'" fill="none" stroke="var(--ink)" stroke-width="2"/><path d="'+path(LR,s90,N)+'" fill="none" stroke="var(--c6)" stroke-width="2"/><path d="'+path(LD,s90,N)+'" fill="none" stroke="var(--acc)" stroke-width="2.2"/>';
    s+=L(X(s90),4,X(s90),h1+h2+8,'var(--mute)',' stroke-dasharray="2 3"')+T(X(s90)-4,h1-2,'90%',{a:'end',fs:10.5,c:'var(--mute)'})+T(X(N*0.45),Y1(0.55),'cosine (earlier runs)',{a:'middle',fs:10.5,c:'var(--mute)'});
    // bottom: C4 at checkpoints, mean of seeds
    const A=P.anneal||[];if(!A.length){s+=T(pl,h1+40,'anneal runs queued',{c:'var(--mute)'});el.innerHTML=svg(W,h1+60,s,'The anneal schedule');return}
    const mean=(b,i)=>A.reduce((a,r)=>a+r.evals[b][i].bpb_c4_domains,0)/A.length,tr=A[0].evals.trunk.map((e,i)=>[e.step,mean('trunk',i)]);
    const ends=[['decay_new','decay, new data','var(--acc)'],['decay_old','decay, old data','var(--c3)'],['constant_old','no decay','var(--c6)']].map(b=>[b[1],mean(b[0],0),b[2]]);
    const vs=tr.map(t=>t[1]).concat(ends.map(e=>e[1])),lo=Math.min(...vs)-0.02,hi=Math.max(...vs)+0.02,y0=h1+30,Y2=v=>y0+(v-lo)/(hi-lo)*(h2-20);
    s+=T(pl,y0-8,'C4 bits per byte (lower is better)',{fs:10.5,c:'var(--mute)'});[lo,hi].forEach(v=>{s+=L(pl,Y2(v),W-pr,Y2(v))+T(pl-4,Y2(v)+4,v.toFixed(2),{a:'end',fs:10.5,c:'var(--mute)'})});
    s+='<polyline fill="none" stroke="var(--ink)" stroke-width="1.6" points="'+tr.map(t=>X(t[0]).toFixed(1)+','+Y2(t[1]).toFixed(1)).join(' ')+'"/>';
    tr.forEach(t=>{s+='<circle cx="'+X(t[0]).toFixed(1)+'" cy="'+Y2(t[1]).toFixed(1)+'" r="3" fill="var(--ink)"/>'});
    const last=tr[tr.length-1];ends.forEach((e,i)=>{s+=L(X(last[0]),Y2(last[1]),X(N),Y2(e[1]),e[2],' stroke-width="1.6"')+'<circle cx="'+X(N).toFixed(1)+'" cy="'+Y2(e[1]).toFixed(1)+'" r="4" fill="'+e[2]+'"/>'+T(X(N)-8,Y2(e[1])+(i===0?14:i===2?-6:4),e[0]+' '+e[1].toFixed(3),{a:'end',fs:10.5,c:e[2],w:600})});
    s+=T(X(last[0])-6,Y2(last[1])-8,last[1].toFixed(3),{a:'end',fs:10.5,w:600});
    s+=T(pl+(W-pl)/2,h-4,'training step (4,882 steps, 160M tokens)',{a:'middle',fs:11,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'The anneal schedule and C4 bits per byte along it')});

  // section 8: change against the trunk at 90%, per ending and reference set
  reg(function(){const el=$('pm-ctl-fig');if(!el)return;const W=RD.width(el),A=P.anneal||[];if(!A.length){el.innerHTML=svg(W,40,T(4,24,'anneal runs queued',{c:'var(--mute)'}),'');return}
    const M=[['bpb_c4_domains','C4 (main)'],['bpb_wikipedia','Wikipedia'],['bpb_fineweb_edu','FineWeb-Edu']],B=[['constant_old','no decay','var(--c6)'],['decay_old','decay, old data','var(--c3)'],['decay_new','decay, new data','var(--acc)']];
    const d=(b,m,r)=>r.evals[b][r.evals[b].length-1][m]-r.evals.trunk[r.evals.trunk.length-1][m];
    const all=M.flatMap(m=>B.flatMap(b=>A.map(r=>d(b[0],m[0],r)))),lo=Math.min(0,...all)*1.1,hi=Math.max(0,...all)*1.1+0.001;
    const lab=Math.min(120,W*0.3),gh=3*22+20,h=M.length*gh+30,X=v=>lab+(v-lo)/(hi-lo)*(W-lab-60);let s='';
    s+=L(X(0),0,X(0),M.length*gh,'var(--ink)');
    M.forEach((m,i)=>{const y0=i*gh;s+=T(lab-8,y0+14,m[1],{a:'end',fs:12,w:650});
      B.forEach((b,j)=>{const y=y0+14+j*22,v=A.map(r=>d(b[0],m[0],r)),mm=v.reduce((a,c)=>a+c,0)/v.length;
        s+=T(lab-8,y+15,b[1],{a:'end',fs:11,c:'var(--mute)'})+R(Math.min(X(0),X(mm)),y+5,Math.abs(X(mm)-X(0)),13,b[2],' opacity=".8"');
        v.forEach(x=>{s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+(y+11.5)+'" r="3" fill="var(--ink)"/>'});s+=T(Math.max(X(0),X(mm))+6,y+16,(mm>0?'+':'')+mm.toFixed(3),{fs:10.5})})});
    s+=T(lab+(W-lab)/2,h-4,'change in bits per byte from the trunk at 90%',{a:'middle',fs:11,c:'var(--mute)'});
    el.innerHTML=svg(W,h,s,'What the decay and the new data changed')});
})();
