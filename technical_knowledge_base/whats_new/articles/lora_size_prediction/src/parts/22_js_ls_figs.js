// ---- This page's figures and live ingredient. Data: window.ARTICLE.lora (mk_article.py from inputs/figures.json and
// inputs/recompute.json). C(r) is computed here from the post's Appendix A closed form; check_page.mjs compares it with
// recompute.py's values. Each figure is its own IIFE so one failing cannot stop the others.
window.LS=(function(){
  const LN2=Math.log(2);
  // the post's closed form: r(phi) and C(r(phi)) on the Marchenko-Pastur law, solved for phi by bisection (m <= n)
  function C(m,n,r){
    if(m>n){const t=m;m=n;n=t}
    const full=m*n/(2*LN2);
    if(r>=m)return full;if(r<=0)return 0;
    const g=m/n,sg=Math.sqrt(g);
    const rOf=p=>m*((1+g)*p-2*sg*Math.sin(p)-2*(1-g)*Math.atan((1-sg)/(1+sg)*Math.tan(p/2)))/(2*Math.PI*g);
    let lo=0,hi=Math.PI;
    for(let i=0;i<80;i++){const mid=(lo+hi)/2;if(rOf(mid)<r)lo=mid;else hi=mid}
    const p=(lo+hi)/2;
    return full*(p-Math.sin(p)*Math.cos(p))/Math.PI;
  }
  const fmt=x=>Math.round(x).toLocaleString('en-GB');
  const kb=b=>(b/8000).toFixed(b<80000?2:1)+' KB';
  // log-scale helper
  const lg=(v,a,b,A,B)=>A+(Math.log(v)-Math.log(a))/(Math.log(b)-Math.log(a))*(B-A);
  return {C,fmt,kb,lg,LN2};
})();

// hero: the mlp[23] synthetic capacity curve (dataset size each rank stores 95% of), with GSM8K read off it
(function(){
  const A=window.ARTICLE&&ARTICLE.lora,el=document.getElementById('ls-hero-svg');if(!A||!el||!window.RD)return;
  const t=RD.t,lg=LS.lg,pts=A.synth.top_mlp,gsm=A.f8.find(d=>d.set==='mlp[23]'&&d.label==='GSM8K');
  function draw(){
    const W=RD.width(el),H=Math.round(Math.min(300,Math.max(230,W*.62))),L=48,R=W-14,T=14,B=H-40;
    const X=v=>lg(v,4,2000,L,R),Y=v=>lg(v,1,1024,B,T);
    let s='';
    [1,10,100,1000].forEach(v=>{s+='<line x1="'+L+'" x2="'+R+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)" stroke-width=".6"/>'+t(L-6,Y(v)+4,String(v),{a:'end',fs:11,fill:'var(--mute)'})});
    [10,100,1000].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+T+'" y2="'+B+'" stroke="var(--line)" stroke-width=".6"/>'+t(X(v),B+15,v>=1000?'1 MB':v+' KB',{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=t((L+R)/2,H-6,'dataset size in bits under the base model (KB, log)',{a:'middle',fs:11.5,fill:'var(--mute)'});
    s+='<text x="12" y="'+((T+B)/2)+'" transform="rotate(-90 12 '+((T+B)/2)+')" text-anchor="middle" font-size="11.5" fill="var(--mute)">LoRA rank (log)</text>';
    s+='<polyline fill="none" stroke="var(--c1)" stroke-width="2.4" points="'+pts.map(p=>X(p[0])+','+Y(p[1])).join(' ')+'"/>';
    pts.forEach(p=>{s+='<circle cx="'+X(p[0])+'" cy="'+Y(p[1])+'" r="3" fill="var(--c1)"/>'});
    const gx=X(gsm.bits/8000),gy=Y(gsm.pred);
    s+='<line x1="'+gx+'" x2="'+gx+'" y1="'+B+'" y2="'+gy+'" stroke="var(--c2)" stroke-width="1.6" stroke-dasharray="4 3"/>';
    s+='<line x1="'+gx+'" x2="'+L+'" y1="'+gy+'" y2="'+gy+'" stroke="var(--c2)" stroke-width="1.6" stroke-dasharray="4 3"/>';
    s+='<circle cx="'+gx+'" cy="'+Y(gsm.meas)+'" r="5" fill="none" stroke="var(--c2)" stroke-width="2"/>';
    const far=gx>R-190;
    s+=t(far?gx-6:gx+6,B-8,'1 measure: GSM8K is '+Math.round(gsm.bits/8000)+' KB',{fs:12,fill:'var(--c2)',a:far?'end':'start'});
    s+=t(L+6,gy-7,'2 read: rank '+gsm.pred.toFixed(1),{fs:12,fill:'var(--c2)',w:600});
    s+=t(gx-10,Y(gsm.meas)+20,'3 check: trained '+gsm.meas.toFixed(1),{fs:12,fill:'var(--c2)',a:'end'});
    s+=t(X(pts[4][0])-6,Y(pts[4][1])-8,'capacity curve',{a:'end',fs:12,fill:'var(--c1)',w:600});
    el.innerHTML=RD.svg(W,H,s,'Capacity curve of LoRA on one MLP layer of Qwen3.5-0.8B, with GSM8K read off it');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// live ingredient: C(r) for v_proj (512 x 1024), one slider for rank
(function(){
  const A=window.ARTICLE&&ARTICLE.lora,el=document.getElementById('ls-capsvg'),sl=document.getElementById('ls-r');if(!A||!el||!sl||!window.RD)return;
  const t=RD.t,m=512,n=1024,RANKS=[1,4,8,16,32,64,128,256,384,512],meas=A.f3.measured;
  const full=m*n/(2*LS.LN2),slope=Math.pow(Math.sqrt(m)+Math.sqrt(n),2)/(2*LS.LN2);
  const curve=[];for(let r=0;r<=512;r+=4)curve.push([r,LS.C(m,n,r)]);
  window.LSCAP={C:r=>LS.C(m,n,r),RANKS};
  function draw(){
    const r=RANKS[+sl.value],c=LS.C(m,n,r),W=RD.width(el),H=Math.round(Math.min(300,Math.max(220,W*.6))),L=50,R=W-12,T=12,B=H-34;
    const X=v=>L+v/512*(R-L),Y=v=>B-v/400000*(B-T);
    let s='';
    [0,100000,200000,300000,400000].forEach(v=>{s+='<line x1="'+L+'" x2="'+R+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)" stroke-width=".6"/>'+t(L-6,Y(v)+4,v?(v/1000)+'k':'0',{a:'end',fs:11,fill:'var(--mute)'})});
    [0,128,256,384,512].forEach(v=>{s+=t(X(v),B+15,String(v),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=t((L+R)/2,H-4,'rank r',{a:'middle',fs:11.5,fill:'var(--mute)'});
    s+=t(L+4,T+10,'bits stored',{fs:11.5,fill:'var(--mute)'});
    s+='<line x1="'+L+'" x2="'+R+'" y1="'+Y(full)+'" y2="'+Y(full)+'" stroke="var(--mute)" stroke-width="1.2"/>'+t(R-2,Y(full)-5,'Wilks limit 378k',{a:'end',fs:11,fill:'var(--mute)'});
    const rl=Math.min(512,380000/slope);
    s+='<line x1="'+X(0)+'" y1="'+Y(0)+'" x2="'+X(rl)+'" y2="'+Y(slope*rl)+'" stroke="var(--c1)" stroke-width="1.2" stroke-dasharray="5 4" opacity=".8"/>';
    s+=t(X(rl)+4,Y(slope*rl)+12,'1.40 bits/param',{fs:11,fill:'var(--c1)'});
    s+='<polyline fill="none" stroke="var(--c1)" stroke-width="2.6" points="'+curve.map(p=>X(p[0])+','+Y(p[1])).join(' ')+'"/>';
    meas.forEach(p=>{s+='<circle cx="'+X(p[0])+'" cy="'+Y(p[1])+'" r="4.2" fill="var(--c2)" stroke="var(--card)" stroke-width="1"/>'});
    s+='<line x1="'+X(r)+'" x2="'+X(r)+'" y1="'+B+'" y2="'+Y(c)+'" stroke="var(--ink)" stroke-width="1" stroke-dasharray="2 3"/>';
    s+='<circle cx="'+X(r)+'" cy="'+Y(c)+'" r="6" fill="none" stroke="var(--ink)" stroke-width="2"/>';
    el.innerHTML=RD.svg(W,H,s,'Capacity of a rank r LoRA on a 512 by 1024 matrix, theory and measured');
    const mm=meas.find(p=>p[0]===r),params=r*(m+n);
    document.getElementById('ls-rv').textContent=String(r);
    document.getElementById('ls-capout').innerHTML=RD.stat('theory C(r)',LS.fmt(c)+' bits',LS.kb(c))+
      RD.stat('parameters',LS.fmt(params),'r × (512 + 1024)')+
      RD.stat('bits per parameter',(c/params).toFixed(2),'low-rank limit 1.40')+
      RD.stat('measured (post)',mm?LS.fmt(mm[1])+' bits':'not run',mm?((100*(mm[1]/c-1)).toFixed(1)+'% from theory'):'post ran 4 to 512');
  }
  sl.addEventListener('input',draw);
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// Figure 4 redrawn: bits per parameter at 16k steps and extrapolated, against the single-matrix theory
(function(){
  const A=window.ARTICLE&&ARTICLE.lora,el=document.getElementById('ls-depthsvg');if(!A||!el||!window.RD)return;
  const t=RD.t,rows=A.f4.concat([{name:'all 186 linear',bpp_16k:2.86,bpp_inf:3.38,theory:1.27}]);
  function draw(){
    const W=RD.width(el),lw=W<460?92:118,L=lw,R=W-40,T=8,rh=W<460?26:28,H=T+rows.length*rh+26;
    const X=v=>L+v/3.6*(R-L);
    let s='';
    [0,1,2,3].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+T+'" y2="'+(H-22)+'" stroke="var(--line)" stroke-width=".6"/>'+t(X(v),H-8,String(v),{a:'middle',fs:11,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=T+i*rh,h=rh-9;
      const nm=r.name.replace('top ','').replace(' MLPs',' MLPs').replace(' MLP',' MLP');
      s+=t(L-6,y+h/2+4,nm,{a:'end',fs:12});
      s+='<rect x="'+X(0)+'" y="'+y+'" width="'+(X(r.bpp_16k)-X(0))+'" height="'+h+'" rx="2" fill="var(--c2)"/>';
      s+='<rect x="'+X(r.bpp_16k)+'" y="'+y+'" width="'+Math.max(0,X(r.bpp_inf)-X(r.bpp_16k))+'" height="'+h+'" fill="var(--c2)" opacity=".35"/>';
      s+='<line x1="'+X(r.theory)+'" x2="'+X(r.theory)+'" y1="'+(y-2)+'" y2="'+(y+h+2)+'" stroke="var(--c1)" stroke-width="2.4"/>';
      s+=t(X(r.bpp_inf)+4,y+h/2+4,r.bpp_inf.toFixed(2),{fs:11.5,fill:'var(--mute)'});
    });
    el.innerHTML=RD.svg(W,H,s,'Bits per parameter against layers adapted, at 16k steps and extrapolated');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// Figure 7 redrawn: slope of forgetting against learning, per family, with 95% intervals
(function(){
  const A=window.ARTICLE&&ARTICLE.lora,el=document.getElementById('ls-fgtsvg');if(!A||!el||!window.RD)return;
  const t=RD.t,F=A.f7.slice().sort((a,b)=>a.slope-b.slope);
  function draw(){
    const W=RD.width(el),L=W<460?110:140,R=W-20,T=10,rh=34,H=T+F.length*rh+30;
    const X=v=>L+(v-0.8)/0.8*(R-L);
    let s='';
    [0.8,1.0,1.2,1.4,1.6].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+T+'" y2="'+(H-24)+'" stroke="var(--line)" stroke-width=".6"/>'+t(X(v),H-10,v.toFixed(1),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+='<line x1="'+X(1)+'" x2="'+X(1)+'" y1="'+T+'" y2="'+(H-24)+'" stroke="var(--c1)" stroke-width="1.6" stroke-dasharray="5 4"/>';
    F.forEach((f,i)=>{const y=T+i*rh+rh/2;
      s+=t(L-8,y+4,f.label.replace('–',' to '),{a:'end',fs:12});
      s+='<line x1="'+X(f.ci95[0])+'" x2="'+X(f.ci95[1])+'" y1="'+y+'" y2="'+y+'" stroke="var(--c2)" stroke-width="3" stroke-linecap="round" opacity=".55"/>';
      s+='<circle cx="'+X(f.slope)+'" cy="'+y+'" r="5.5" fill="var(--c2)"/>'+t(X(f.ci95[1])+7,y+4,f.slope.toFixed(2),{fs:11.5,fill:'var(--mute)'});
    });
    el.innerHTML=RD.svg(W,H,s,'Bits forgotten per bit learned, by adapter family');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// Figure 8 redrawn as errors: predicted over measured rank, minus 1, per dataset, with the 5% band; and the per-dataset table
(function(){
  const A=window.ARTICLE&&ARTICLE.lora,el=document.getElementById('ls-predsvg');if(!A||!el||!window.RD)return;
  const t=RD.t,D=A.f8,rows=D.slice().sort((a,b)=>a.set===b.set?a.err_pct-b.err_pct:(a.set==='mlp[23]'?-1:1));
  window.LSPRED={rows};
  function draw(){
    const W=RD.width(el),L=W<460?132:168,R=W-44,T=8,rh=W<460?22:24,gap=14,H=T+rows.length*rh+gap+30;
    const X=v=>L+(v+25)/75*(R-L);
    let s='<rect x="'+X(-5)+'" y="'+T+'" width="'+(X(5)-X(-5))+'" height="'+(rows.length*rh+gap)+'" fill="var(--soft)"/>';
    [-20,0,20,40].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+T+'" y2="'+(T+rows.length*rh+gap)+'" stroke="'+(v?'var(--line)':'var(--mute)')+'" stroke-width="'+(v?.6:1.2)+'"/>'+t(X(v),H-16,(v>0?'+':'')+v+'%',{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=t((X(-25)+X(0))/2,H-3,'too low',{a:'middle',fs:11,fill:'var(--mute)'})+t((X(0)+X(50))/2,H-3,'predicted too high',{a:'middle',fs:11,fill:'var(--mute)'});
    let y=T,prev=null;
    rows.forEach(d=>{if(prev&&prev!==d.set)y+=gap;prev=d.set;const col=d.set==='mlp[23]'?'var(--c1)':'var(--c4)',cy=y+rh/2;
      const nm=(W<460?d.label.replace(' C&H',''):d.label)+(d.set==='mlp[23]'?'':' ·all');
      s+=t(L-8,cy+4,RD.esc(nm),{a:'end',fs:11.5,fill:col});
      s+='<line x1="'+X(0)+'" x2="'+X(d.err_pct)+'" y1="'+cy+'" y2="'+cy+'" stroke="'+col+'" stroke-width="2" opacity=".5"/>';
      s+='<circle cx="'+X(d.err_pct)+'" cy="'+cy+'" r="5" fill="'+(d.ub?'var(--card)':col)+'" stroke="'+col+'" stroke-width="2"><title>'+RD.esc(d.label)+' ('+d.set+'): predicted '+d.pred+', measured '+(d.ub?'at most ':'')+d.meas+'</title></circle>';
      s+=t((d.err_pct>=0?X(d.err_pct):X(0))+9,cy+4,(d.err_pct>0?'+':'')+Math.round(d.err_pct)+'%',{fs:11,fill:'var(--mute)'});
      y+=rh;});
    el.innerHTML=RD.svg(W,H,s,'Rank prediction error for 15 datasets');
  }
  const tab=document.getElementById('ls-tab');
  if(tab){
    const pc=v=>(100*v).toFixed(1)+'%';
    tab.innerHTML='<table><thead><tr><th>Adapter</th><th>Dataset</th><th>Tokens</th><th>Bits</th><th>Bits per token</th><th>Predicted</th><th>Measured</th><th>Error</th><th>Ranks trained</th><th>Run shown</th><th>Observed</th><th>Extrapolated</th></tr></thead><tbody>'+
      D.map(d=>'<tr><td>'+d.set+'</td><td>'+RD.esc(d.label)+'</td><td>'+LS.fmt(d.tokens)+'</td><td>'+LS.fmt(d.bits)+'</td><td>'+(d.bits/d.tokens).toFixed(2)+'</td><td>'+d.pred+'</td><td>'+(d.ub?'at most ':'')+d.meas+'</td><td>'+(d.err_pct>0?'+':'')+d.err_pct+'%</td><td>'+d.tested_ranks.join(', ')+'</td><td>rank '+d.run_rank+', '+LS.fmt(d.run_last_step)+' steps</td><td>'+pc(d.observed_share)+'</td><td>'+pc(d.extrapolated_share)+'</td></tr>').join('')+'</tbody></table>';
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();
