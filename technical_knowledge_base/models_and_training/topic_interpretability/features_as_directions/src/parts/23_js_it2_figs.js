// Lesson 2 figures (prefix it2). Data: window.IT2D, written by src/lesson/make_l2.py (22_js_it2_data.js). Each figure returns early if its card or data is missing.
(function(){
  const D=window.IT2D; if(!D||!window.RD)return;
  const $=id=>document.getElementById(id);
  const COL=['#4e79a7','#f28e2b','#59a14f','#b07aa1','#d4a72c','#76b7b2','#e15759','#9c755f'];
  const f2=v=>(v*100).toFixed(0)+'%';
  const esc=RD.esc;
  // ---- generic line chart over the 7 reading points ----
  function lineChart(el,series,o){
    const W=RD.width(el),H=o.h||260,L=44,R=12,T=14,B=44,pw=W-L-R,ph=H-T-B,n=o.n||7;
    const x=i=>L+pw*i/(n-1),y=v=>T+ph*(1-(v-(o.lo||0))/((o.hi||1)-(o.lo||0)));
    let s='';
    for(let g=0;g<=4;g++){const v=(o.lo||0)+((o.hi||1)-(o.lo||0))*g/4;s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-6,y(v)+4,f2(v),{a:'end',fs:11,fill:'var(--mute)'})}
    for(let i=0;i<n;i++)s+=RD.t(x(i),H-B+16,o.xl[i],{a:'middle',fs:11,fill:'var(--mute)'});
    s+=RD.t(L+pw/2,H-8,o.xt,{a:'middle',fs:11.5,fill:'var(--mute)'});
    (o.hlines||[]).forEach(h=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(h.v)+'" y2="'+y(h.v)+'" stroke="var(--mute)" stroke-dasharray="4 4"/>'+RD.t(W-R,y(h.v)-4,h.label,{a:'end',fs:11,fill:'var(--mute)'})});
    series.forEach(se=>{
      if(se.band){let p='';se.band[0].forEach((v,i)=>p+=(i?'L':'M')+x(i)+','+y(v));for(let i=n-1;i>=0;i--)p+='L'+x(i)+','+y(se.band[1][i]);s+='<path d="'+p+'Z" fill="'+se.c+'" opacity=".16"/>'}
      let p='';se.v.forEach((v,i)=>p+=(i?'L':'M')+x(i)+','+y(v));
      s+='<path d="'+p+'" fill="none" stroke="'+se.c+'" stroke-width="'+(se.w||2.4)+'"'+(se.dash?' stroke-dasharray="6 4"':'')+'/>';
      se.v.forEach((v,i)=>s+='<circle cx="'+x(i)+'" cy="'+y(v)+'" r="3.2" fill="'+se.c+'"/>');
      if(se.label){const i=se.li==null?n-1:se.li;s+=RD.t(x(i)+(se.dx||-4),y(se.v[i])+(se.dy||-9),se.label,{a:se.a||'end',fs:12,fill:se.c,w:600})}
    });
    el.innerHTML=RD.svg(W,H,s,o.aria||'');
  }
  const mean=a=>a.reduce((p,q)=>p+q,0)/a.length;
  const across=(M)=>({m:M[0].map((_,i)=>mean(M.map(r=>r[i]))),lo:M[0].map((_,i)=>Math.min(...M.map(r=>r[i]))),hi:M[0].map((_,i)=>Math.max(...M.map(r=>r[i])))});
  const PTS=['emb','1','2','3','4','5','6'];

  // ---- F1: the two places read ----
  function drawRead(){const el=$('it2-f-read');if(!el||!D.read)return;
    const toks=D.read.tokens,n=toks.length,W=RD.width(el),rows=7,L=76,cw=Math.min(44,(W-L-6)/n),ch=24,T=8,H=T+rows*ch+58;let s='';
    const on=i=>i===D.read.name||i===D.read.ans;
    for(let r=0;r<rows;r++){const yy=T+(rows-1-r)*ch;s+=RD.t(L-8,yy+16,r?'after block '+r:'embedding',{a:'end',fs:11,fill:'var(--mute)'});
      for(let i=0;i<n;i++){const k=on(i)&&r===6;
        s+='<rect x="'+(L+i*cw+1.5)+'" y="'+(yy+2)+'" width="'+(cw-3)+'" height="'+(ch-4)+'" rx="3" fill="'+(k?'var(--acc)':on(i)?'color-mix(in srgb,var(--acc) 22%,var(--card))':'var(--soft)')+'" stroke="var(--line)"/>'}}
    for(let i=0;i<n;i++){const yy=T+rows*ch+14+(i%2)*13;s+=RD.t(L+i*cw+cw/2,yy,esc(toks[i]),{a:'middle',fs:11,fill:on(i)?'var(--acc)':'var(--ink)',w:on(i)?700:400})}
    const lab=(i,t,a)=>RD.t(L+i*cw+cw/2,T+rows*ch+50,t,{a:a,fs:11,fill:'var(--acc)',w:600});
    s+=lab(D.read.name,'at the name','middle')+lab(D.read.ans,'at the answer','end');
    el.innerHTML=RD.svg(W,H,s,'The question\u2019s tokens along the bottom, the embedding and magpie\u2019s 6 blocks as rows; two columns are read: the name\u2019s last piece and the last token of the question')}

  // ---- F2: held-out people on two directions ----
  let scL='answer',scM='trained',scP=6;
  function drawScatter(){const el=$('it2-f-sc');if(!el||!D.scatter)return;
    const S=D.scatter[scL][scM][scP];const W=RD.width(el),H=Math.min(360,Math.max(260,W*0.72)),pad=18;
    const xs=S.map(p=>p[0]),ys=S.map(p=>p[1]);const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
    const X=v=>pad+(W-2*pad)*(v-x0)/((x1-x0)||1),Y=v=>H-pad-(H-2*pad)*(v-y0)/((y1-y0)||1);let s='';
    S.forEach(p=>{if(!p[3])s+='<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="2.4" fill="'+COL[p[2]]+'" opacity=".3"/>'});
    S.forEach(p=>{if(p[3])s+='<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="4.6" fill="'+COL[p[2]]+'" stroke="var(--card)" stroke-width=".8"/>'});
    el.innerHTML=RD.svg(W,H,s,'Each dot a person; colour = the country they live in');
    const c=$('it2-sc-cap');if(c){const a=D.scatter_acc[scL][scM][scP];c.innerHTML=(scM==='trained'?'Trained':'Untrained')+' magpie (seed 0), '+(scL==='answer'?'at the answer position':'at the name')+', '+(scP?'after block '+scP:'after the embedding')+'. Held-out people (large dots): a linear probe fit on the others names the right country for <b>'+f2(a)+'</b> of them (chance 12.5%).'}}
  function initScatter(){const el=$('it2-f-sc');if(!el||!D.scatter)return;
    const lg=$('it2-sc-legend');if(lg)lg.innerHTML=D.countries.map((c,i)=>'<span><i style="background:'+COL[i]+'"></i>'+esc(c)+'</span>').join('');
    RD.seg($('it2-sc-pt'),m=>{scP=+m;drawScatter()});RD.seg($('it2-sc-md'),m=>{scM=m;drawScatter()});RD.seg($('it2-sc-pl'),m=>{scL=m;drawScatter()});drawScatter()}

  // ---- F3: probe accuracy by point: at the answer, at the name, untrained; 3 seeds ----
  function drawAcc(){const el=$('it2-f-acc');if(!el||!D.acc)return;
    const t=across(D.acc.ans),nm=across(D.acc.name),u=across(D.acc.ans_unt);
    lineChart(el,[{v:u.m,band:[u.lo,u.hi],c:'var(--mute)',label:'untrained, at the answer',li:3,dy:22,a:'middle'},{v:nm.m,band:[nm.lo,nm.hi],c:'var(--c4)',label:'trained, at the name',li:2,dy:-12,a:'middle'},{v:t.m,band:[t.lo,t.hi],c:'var(--acc)',label:'trained, at the answer',li:6,dy:-10}],
      {xl:PTS,xt:'where the vector is read (embedding, then after each block)',hlines:[{v:D.majority,label:'most common country '+f2(D.majority)}],lo:0,hi:1,aria:'Held-out accuracy of the linear probe at each point: at the answer position and at the name, trained magpie, and untrained magpie at the answer position'})}

  // ---- F4: difference-in-means against the probe, at the answer ----
  function drawDim(){const el=$('it2-f-dim');if(!el||!D.acc)return;
    const t=across(D.acc.ans),d=across(D.acc.ans_dim);
    lineChart(el,[{v:t.m,band:[t.lo,t.hi],c:'var(--acc)',label:'linear probe',li:5,dy:-12},{v:d.m,band:[d.lo,d.hi],c:'var(--c4)',label:'difference in means',li:6,dy:20,dash:1}],
      {xl:PTS,xt:'where the vector is read (at the answer position)',hlines:[{v:D.majority,label:'most common '+f2(D.majority)}],lo:0,hi:1,h:230,aria:'Held-out accuracy of the difference-in-means classifier and the linear probe at the answer position'})}

  // ---- F5: capacity slider on the frame split (3 seeds: mean bar, range whisker) ----
  function drawCap(){const el=$('it2-f-cap');if(!el||!D.cap)return;const i=+($('it2-cap-r')||{value:0}).value;const c=D.cap.rows[i];
    const W=RD.width(el),L=Math.min(170,W*0.4),R=56,rowH=40,pw=W-L-R;let s='';
    const sel=c.real.map((v,k)=>v-c.ctrl[k]);
    const bars=[['real countries',c.real,'var(--acc)'],['made-up countries',c.ctrl,'var(--bad)'],['selectivity',sel,'var(--good)']];
    bars.forEach((b,k)=>{const yy=14+k*rowH,m=Math.max(0,mean(b[1])),lo=Math.max(0,Math.min(...b[1])),hi=Math.max(0,Math.max(...b[1]));
      s+=RD.t(L-8,yy+18,b[0],{a:'end',fs:11.5,fill:'var(--ink)'})+'<rect x="'+L+'" y="'+(yy+4)+'" width="'+pw+'" height="20" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(yy+4)+'" width="'+(pw*m).toFixed(1)+'" height="20" rx="4" fill="'+b[2]+'"/>'
       +'<line x1="'+(L+pw*lo).toFixed(1)+'" x2="'+(L+pw*hi).toFixed(1)+'" y1="'+(yy+14)+'" y2="'+(yy+14)+'" stroke="var(--ink)" stroke-width="1.5"/>'+RD.t(L+pw*Math.max(m,hi)+6,yy+19,f2(mean(b[1])),{fs:12,fill:'var(--ink)',w:600})});
    const yy=14+3*rowH;s+='<line x1="'+(L+pw*0.125)+'" x2="'+(L+pw*0.125)+'" y1="10" y2="'+(yy-4)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>'+RD.t(L+pw*0.125+4,yy+10,'chance 12.5%',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,yy+16,s,'Split by frame: accuracy on real and made-up countries, and their difference');
    const lab=$('it2-cap-lab');if(lab)lab.textContent=c.name;}
  function initCap(){const r=$('it2-cap-r');if(!r||!D.cap)return;r.max=D.cap.rows.length-1;r.addEventListener('input',drawCap);drawCap()}

  // ---- F6a: the wired model, erasure ----
  function drawWired(){const el=$('it2-f-wired');if(!el||!D.wired)return;const w=D.wired;
    const rows=[['nothing erased',w.none],['previous-token probe erased',w.prev],['decoy probe erased',w.decoy],['random subspace (lowest of 5)',w.rand_min]];
    const W=RD.width(el),L=Math.min(200,W*0.45),R=50,rowH=36,H=rows.length*rowH+30;let s='';
    rows.forEach((r,k)=>{const yy=8+k*rowH,ww=(W-L-R)*r[1];s+=RD.t(L-8,yy+20,r[0],{a:'end',fs:11.5,fill:'var(--ink)'})+'<rect x="'+L+'" y="'+(yy+6)+'" width="'+(W-L-R)+'" height="18" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(yy+6)+'" width="'+ww.toFixed(1)+'" height="18" rx="4" fill="'+(k===1?'var(--bad)':'var(--acc)')+'"/>'+RD.t(L+ww+6,yy+20,f2(r[1]),{fs:12,w:600,fill:'var(--ink)'})});
    s+=RD.t(L,H-6,'induction accuracy on the repeated half',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Wired model: induction accuracy after each erasure')}

  // ---- F6b: magpie, held-out erasure by block (3 seeds): one projection or LEACE, each against its made-up-country twin ----
  let erM='proj';
  function drawErase(){const el=$('it2-f-erase');if(!el||!D.erase)return;
    const E=D.erase,none=mean(E.none),se=[];
    const real=across(erM==='proj'?E.proj:E.leace),mu=across(erM==='proj'?E.proj_twin:E.leace_twin);
    se.push({v:mu.m,band:[mu.lo,mu.hi],c:'var(--c4)',dash:1,label:'made-up twin, same edit size',li:3,dy:erM==='proj'?-12:30,a:'middle'});
    se.push({v:real.m,band:[real.lo,real.hi],c:'var(--bad)',label:erM==='proj'?'country probe\u2019s 7 directions':'LEACE on the country',li:5,dy:22});
    lineChart(el,se,{n:6,xl:['1','2','3','4','5','6'],xt:'erased after block (at every position)',hlines:[{v:none,label:'nothing erased '+f2(none)},{v:0.125,label:'chance 12.5%'}],lo:0,hi:1,aria:'Held-out answer accuracy after erasure at each block, against the same eraser fit on made-up countries with its edit scaled to the same size'})}
  function initErase(){const s=$('it2-er-md');if(s)RD.seg(s,m=>{erM=m;drawErase()});drawErase()}

  function all(){drawRead();drawScatter();drawAcc();drawDim();drawCap();drawWired();drawErase()}
  initScatter();initCap();initErase();all();
  RD.onRender(all);RD.onResize(all);
})();
