// ---- Lesson 11 Reading figures (prefix ms): sources inside FineWeb rows, four Pile "weights", the repetition runs, the
// keep-share calculator. Data: window.MS (src/data/l11_data.json, written by src/runs/make_data.py) and window.MX2 (old page).
(function(){
  const D=window.MS,X=window.MX2,$=id=>document.getElementById(id);if(!D||!X)return;
  const fmt=x=>Number(x).toLocaleString('en-GB'),RS=15.387756,eff=E=>1+RS*(1-Math.exp(-(E-1)/RS));
  const T=(x,y,s,o)=>RD.t(x,y,s,o);

  // 0. tokens by kind of site, log scale
  function drawSrc(){const el=$('ms-src');if(!el)return;
    const G=[['Wikipedia','wikipedia','var(--c2)'],['Paper sites','papers','var(--c3)'],['Code and Q&A sites','code_qa','var(--c4)'],['Book sites','books_lit','var(--c5)'],['The rest of the web','other web','var(--c1)']];
    const W=RD.width(el),nw=Math.min(150,W*0.34),L=nw+8,R=12,rh=40,Tp=8,H=Tp+G.length*rh+28,lo=4,hi=9,x=v=>L+(Math.log10(v)-lo)/(hi-lo)*(W-L-R);
    let g='';for(let e=lo;e<=hi;e++){g+='<line x1="'+x(10**e)+'" x2="'+x(10**e)+'" y1="'+Tp+'" y2="'+(H-24)+'" stroke="var(--line)"/>'+T(x(10**e),H-8,e===4?'10k':e===5?'100k':e===6?'1M':e===7?'10M':e===8?'100M':'1B',{a:'middle',fs:11,fill:'var(--mute)'})}
    G.forEach(([nm,k,col],i)=>{const s=D.sources[k],y=Tp+i*rh;g+=T(nw,y+17,nm,{a:'end',fs:12})+T(nw,y+31,fmt(s.pages)+' pages',{a:'end',fs:11,fill:'var(--mute)'});
      g+='<rect x="'+L+'" y="'+(y+8)+'" width="'+Math.max(2,x(s.tokens)-L).toFixed(1)+'" height="22" rx="3" fill="'+col+'"/>';
      const lab=fmt(s.tokens)+' ('+(100*s.share<0.01?(100*s.share).toFixed(3):(100*s.share).toFixed(2))+'%)',xl=x(s.tokens);
      g+=xl>W-150?T(xl-6,y+23,lab,{a:'end',fs:11,fill:'var(--bg)',w:600}):T(xl+6,y+23,lab,{fs:11})});
    el.innerHTML=RD.svg(W,H,g,'Tokens of FineWeb rows by kind of site, log scale')}
  RD.onRender(drawSrc);RD.onResize(drawSrc);drawSrc();

  // 1. four ways of counting a Pile weight
  function drawWts(){const el=$('ms-wts');if(!el)return;
    const pile=X.pile,tot=pile.reduce((a,p)=>a+p.raw_gib,0),cmp=n=>X.pile_cmp.find(r=>r.name===n);
    const rows=[['Table 1: bytes trained on','pile_table1'],['Natural share: bytes held','nat'],['Documents trained on','doc_share_derived'],['Padded examples? (DoReMi)','doremi_baseline']];
    const val=(n,k)=>k==='nat'?pile.find(p=>p.name===n).raw_gib/tot:cmp(n)[k];
    const S=[['Wikipedia','Wikipedia (en)','var(--c2)'],['Pile-CC','Pile-CC','var(--c1)']];
    const W=RD.width(el),narrow=W<460,L=narrow?8:170,R=56,bh=13,gap=narrow?46:40,Tp=6,H=Tp+rows.length*gap+6,mx=0.3,x=v=>L+v/mx*(W-L-R);
    let g='';rows.forEach(([nm,k],i)=>{const y=Tp+i*gap;
      if(narrow)g+=T(L,y+11,nm,{fs:11.5,w:i===0?700:400});else g+=T(L-8,y+18,nm,{a:'end',fs:12,w:i===0?700:400});
      const y0=narrow?y+15:y+4;
      S.forEach(([lab,n,col],j)=>{const v=val(n,k),yy=y0+j*(bh+2);g+='<rect x="'+L+'" y="'+yy+'" width="'+Math.max(1,x(v)-L).toFixed(1)+'" height="'+bh+'" rx="2" fill="'+col+'"/>'+T(x(v)+4,yy+11,(100*v).toFixed(2)+'% '+lab,{fs:11})})});
    el.innerHTML=RD.svg(W,H,g,'Wikipedia and Pile-CC shares of The Pile under four ways of counting')}
  RD.onRender(drawWts);RD.onResize(drawWts);drawWts();

  // 5. the repetition runs
  const R=D.runs||{},arms=D.arms||[],ks=[1,2,4,8,16];let mode='c4';
  const key={c4:'bpb_c4_domains',ho:'bpb_fw_heldout'};
  function vals(k,m){const a=arms.find(a=>a.k===k);if(!a)return[];return a.runs.filter(n=>R[n]).map(n=>{
      if(m==='tl')return R[n].train_loss_end;return R[n].final[key[m]]}).filter(v=>v!=null)}
  function hoNats(k){const f=D.heldout?D.heldout.nats_per_token_per_bpb:null;return vals(k,'ho').map(v=>f?v*f:null).filter(v=>v!=null)}
  function pred(k,m){ // the law's prediction: a fresh run of D' tokens (measured for 8 and 16; between the fresh runs for 2 and 4)
    if(m==='tl')return null;const fk=m==='c4'?'bpb_c4_domains':'bpb_fw_heldout';
    const f16=R.fw106_s0&&R.fw106_s0.final[fk],f8=R.fw132_s0&&R.fw132_s0.final[fk],f1=vals(1,m);if(k===1)return null;
    if(k===16)return f16;if(k===8)return f8;
    if(f8==null||!f1.length)return null;const m1=f1.reduce((a,b)=>a+b,0)/f1.length,a=arms.find(a=>a.k===k),B=4882*32*1024;
    const t=(Math.log(a.dprime)-Math.log(132460768))/(Math.log(B)-Math.log(132460768));return f8+(m1-f8)*t}
  function drawRep(){const el=$('ms-rep-fig');if(!el)return;
    const W=RD.width(el),H=Math.min(300,Math.max(230,W*0.62)),L=52,Rm=14,Tp=14,Bm=40;
    let pts=[];ks.forEach(k=>{(mode==='tl'?vals(k,'tl').concat(hoNats(k)):vals(k,mode)).forEach(v=>pts.push(v));const p=pred(k,mode);if(p!=null)pts.push(p)});
    if(!pts.length){el.innerHTML='<p class="ms-pend">The runs of this section are still in the queue; the chart fills in when they finish.</p>';return}
    let lo=Math.min(...pts),hi=Math.max(...pts),pad=(hi-lo)*0.12||0.01;lo-=pad;hi+=pad;
    const x=k=>L+Math.log2(k)/4*(W-L-Rm-20)+10,y=v=>Tp+(hi-v)/(hi-lo)*(H-Tp-Bm);
    let g='';const nt=5;for(let i=0;i<=nt;i++){const v=lo+(hi-lo)*i/nt;g+='<line x1="'+L+'" x2="'+(W-Rm)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+T(L-6,y(v)+4,v.toFixed(mode==='tl'?2:3),{a:'end',fs:11,fill:'var(--mute)'})}
    ks.forEach(k=>g+=T(x(k),H-Bm+16,k+'×',{a:'middle',fs:11.5}));g+=T((L+W-Rm)/2,H-6,'times the unique data is read (same 160M tokens)',{a:'middle',fs:11,fill:'var(--mute)'});
    const series=mode==='tl'?[['tl','var(--c4)','training loss (the repeated text)'],['hon','var(--c1)','held-out FineWeb rows']]:[[mode,'var(--c1)',mode==='c4'?'C4 bits per byte':'held-out FineWeb rows, bits per byte']];
    series.forEach(([s,col])=>{let d='';ks.forEach((k,i)=>{const v=s==='hon'?hoNats(k):vals(k,s==='tl'?'tl':mode);if(!v.length)return;const mu=v.reduce((a,b)=>a+b,0)/v.length;d+=(d?'L':'M')+x(k).toFixed(1)+' '+y(mu).toFixed(1);
        v.forEach((vv,j)=>g+='<circle cx="'+(x(k)+(j-(v.length-1)/2)*7).toFixed(1)+'" cy="'+y(vv).toFixed(1)+'" r="4" fill="'+col+'"/>')});
      g+='<path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="1.6" opacity=".7"/>'});
    if(mode!=='tl')ks.forEach(k=>{const p=pred(k,mode);if(p!=null)g+='<rect x="'+(x(k)-5)+'" y="'+(y(p)-5)+'" width="10" height="10" fill="none" stroke="var(--c6)" stroke-width="2"/>'});
    let lg=series.map(([s,col,nm])=>'<span><i style="background:'+col+'"></i>'+nm+'</span>').join('');
    if(mode!=='tl')lg+='<span><i style="background:none;border:2px solid var(--c6);width:8px;height:8px"></i>the prediction of D′ alone (a fresh run of D′ tokens)</span>';
    el.innerHTML=RD.svg(W,H,g,'Score against times the unique data is read')+'<div class="mx2-leg">'+lg+'</div>'+(D.pending&&D.pending.length?'<p class="ms-pend">Still running: '+D.pending.join(', ')+'.</p>':'')}
  const seg=$('ms-rep-m');if(seg)RD.seg(seg,m=>{mode=m;drawRep()});
  RD.onRender(drawRep);RD.onResize(drawRep);drawRep();

  // 6. keep share, passes and effective data
  const cc=$('ms-calc-ctl');
  if(cc){cc.innerHTML='<label>Pool after filters and dedup (trillion tokens) <input type="number" id="ms-calc-p" value="15" min="0.1" step="0.5"></label><label>Keep share of the tokens <b id="ms-calc-kv">10%</b><input type="range" id="ms-calc-k" min="1" max="100" value="10" aria-label="Keep share"></label><label>Training tokens (trillion) <input type="number" id="ms-calc-t" value="15" min="0.1" step="0.5"></label>';
    function calc(){const P=+$('ms-calc-p').value||15,k=+$('ms-calc-k').value/100,Tt=+$('ms-calc-t').value||15;$('ms-calc-kv').textContent=Math.round(k*100)+'%';
      const U=P*k,E=Tt/U,De=E>=1?U*eff(E):Tt;
      $('ms-calc-out').innerHTML=RD.stat('Unique tokens kept',U.toFixed(2)+'T','pool × keep share')+RD.stat('Passes over them',E.toFixed(1),E>7?'above the cap of about 4 to 7':E>4?'past the nearly free range':'repeats nearly as good as new')+
        RD.stat('Effective tokens',De.toFixed(2)+'T',(100*De/Tt).toFixed(0)+'% of the '+Tt+'T trained');
      const el=$('ms-calc-svg'),W=RD.width(el),H=180,Lm=46,iw=W-Lm-12,ih=H-48;
      let pts=[];for(let q=1;q<=100;q++){const u=P*q/100,e=Tt/u,d=e>=1?u*eff(e):Tt;pts.push((Lm+(q-1)/99*iw).toFixed(1)+','+(10+ih-Math.min(1,d/Tt)*ih).toFixed(1))}
      let g='<rect x="'+Lm+'" y="10" width="'+iw+'" height="'+ih+'" fill="none" stroke="var(--line)"/><polyline fill="none" stroke="var(--c1)" stroke-width="2" points="'+pts.join(' ')+'"/>';
      const xk=Lm+(k*100-1)/99*iw;g+='<line x1="'+xk+'" x2="'+xk+'" y1="10" y2="'+(10+ih)+'" stroke="var(--ink)" stroke-dasharray="3 3"/>';
      [0,0.5,1].forEach(v=>g+=T(Lm-5,10+ih-v*ih+4,(v*100)+'%',{a:'end',fs:11}));[1,25,50,75,100].forEach(v=>g+=T(Lm+(v-1)/99*iw,H-22,v+'%',{a:v===100?'end':v===1?'start':'middle',fs:11}));
      g+=T(Lm+iw/2,H-5,'keep share of the pool',{a:'middle',fs:11})+T(Lm+iw-6,10+ih-10,'curve: effective ÷ trained tokens',{a:'end',fs:11,fill:'var(--c1)'});
      el.innerHTML=RD.svg(W,H,g,'Effective tokens as a share of training tokens against keep share')}
    cc.addEventListener('input',calc);RD.onRender(calc);RD.onResize(calc);calc()}
})();
