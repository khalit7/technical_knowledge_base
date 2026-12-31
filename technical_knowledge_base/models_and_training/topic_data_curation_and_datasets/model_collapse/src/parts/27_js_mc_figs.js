// ---- Reading tab figures of lesson 15 (data: window.MC, written by src/lesson/make_l15.py) ----
(function(){
  const M=window.MC;if(!M||!window.RD)return;const $=id=>document.getElementById(id);
  const fmt=(x,d)=>(+x).toFixed(d);
  const axisY=(s,l,r,w,Y,ticks,f)=>{ticks.forEach(v=>{s.push('<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(l-5,Y(v)+4,f?f(v):v,{a:'end',fs:11}))})};
  const path=(pts,col,wd,dash)=>'<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="'+(wd||2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
  const draws=[];const reg=f=>{draws.push(f);f()};RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));

  // Fig: the generation loop
  reg(function(){const host=$('mc-loop');if(!host)return;const w=RD.width(host),h=240;const s=[];
    const n=w<460?3:4,bw=Math.min(118,(w-20)/n-18),gap=(w-20-n*bw)/(n-1);
    const X=i=>10+i*(bw+gap);
    s.push('<rect x="10" y="12" width="'+bw+'" height="42" rx="8" fill="color-mix(in srgb,var(--c3) 22%,transparent)" stroke="var(--c3)"/>'+RD.t(10+bw/2,32,'real pages',{a:'middle',fs:12,w:600})+RD.t(10+bw/2,47,'(the crawl)',{a:'middle',fs:11,fill:'var(--mute)'}));
    for(let i=0;i<n;i++){const x=X(i);
      s.push('<rect x="'+x+'" y="92" width="'+bw+'" height="40" rx="8" fill="var(--card)" stroke="var(--ink)"/>'+RD.t(x+bw/2,117,'generation '+i,{a:'middle',fs:12,w:600}));
      if(i===0)s.push('<path d="M'+(x+bw/2)+' 54 V90" stroke="var(--c3)" stroke-width="2" marker-end="url(#mcA)"/>');
      if(i<n-1){s.push('<rect x="'+(x+bw*0.35+gap/2)+'" y="172" width="'+(bw*0.9)+'" height="38" rx="8" fill="color-mix(in srgb,var(--c1) '+(14+10*i)+'%,transparent)" stroke="var(--c1)"/>'+RD.t(x+bw*0.8+gap/2,195,'text gen. '+i+' wrote',{a:'middle',fs:11}));
        s.push('<path d="M'+(x+bw/2)+' 132 L'+(x+bw*0.62+gap/2)+' 170" stroke="var(--c1)" stroke-width="1.6" marker-end="url(#mcB)"/>');
        s.push('<path d="M'+(x+bw*1.05+gap/2)+' 172 L'+(X(i+1)+bw/2)+' 134" stroke="var(--c1)" stroke-width="1.6" marker-end="url(#mcB)"/>');}}
    s.push('<path d="M'+(10+bw)+' 33 C '+(X(1)+bw*0.2)+' 33, '+(X(1)+bw*0.3)+' 60, '+(X(1)+bw*0.45)+' 88" fill="none" stroke="var(--c3)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#mcA)"/>'+RD.t(X(1)+bw*0.5,30,'kept? (section 5)',{a:'start',fs:11,fill:'var(--mute)'}));
    s.push(RD.t(w/2,232,'sample: the model writes new documents, token by token',{a:'middle',fs:11,fill:'var(--mute)'}));
    const defs='<defs><marker id="mcA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--c3)"/></marker><marker id="mcB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--c1)"/></marker></defs>';
    host.innerHTML=RD.svg(w,h,defs+s.join(''),'Generation 0 learns from real pages; each later generation learns from the text the previous one wrote')});

  // Fig: Gaussian refit (stepper)
  (function(){const host=$('mc-g-fig');if(!host)return;const G=M.gauss,steps=[0,1,10,50,200];
    const pdf=(x,m,s)=>Math.exp(-0.5*((x-m)/s)**2)/(s*Math.sqrt(2*Math.PI));
    const erfc=x=>{const z=Math.abs(x),t=1/(1+0.5*z),r=t*Math.exp(-z*z-1.26551223+t*(1.00002368+t*(0.37409196+t*(0.09678418+t*(-0.18628806+t*(0.27886807+t*(-1.13520398+t*(1.48851587+t*(-0.82215223+t*0.17087277)))))))));return x>=0?r:2-r};
    const tail=(m,s,a)=>0.5*erfc((a-m)/(s*Math.SQRT2))+0.5*erfc((a+m)/(s*Math.SQRT2));
    function draw(i){const w=RD.width(host),h=250,l=40,r=10,t=14,b=30,s=[];
      if(i<5){const g=steps[i],c=G.chain0[g],m=c[0],sd=c[1];const ymax=Math.max(0.45,Math.min(3.2,pdf(m,m,sd)*1.05));
        const X=x=>l+(w-l-r)*(x+4)/8,Y=y=>t+(h-t-b)*(1-Math.min(y,ymax)/ymax);
        [-4,-3,-2,-1,0,1,2,3,4].forEach(x=>s.push(RD.t(X(x),h-b+15,x,{a:'middle',fs:11})));
        [-2,2].forEach(x=>s.push('<line x1="'+X(x)+'" x2="'+X(x)+'" y1="'+t+'" y2="'+(h-b)+'" stroke="var(--line)" stroke-dasharray="3 3"/>'));
        s.push('<line x1="'+l+'" x2="'+(w-r)+'" y1="'+(h-b)+'" y2="'+(h-b)+'" stroke="var(--mute)"/>');
        const pts=(mm,ss)=>{const a=[];for(let k=0;k<=200;k++){const x=-4+8*k/200;a.push([X(x),Y(pdf(x,mm,ss))])}return a};
        // shaded tails of the model beyond |x|>2
        const sh=(a,b2)=>{let d='M'+X(a)+' '+Y(0);for(let k=0;k<=60;k++){const x=a+(b2-a)*k/60;d+=' L'+X(x).toFixed(1)+' '+Y(pdf(x,m,sd)).toFixed(1)}return d+' L'+X(b2)+' '+Y(0)+'Z'};
        s.push('<path d="'+sh(-4,-2)+'" fill="color-mix(in srgb,var(--c1) 30%,transparent)"/><path d="'+sh(2,4)+'" fill="color-mix(in srgb,var(--c1) 30%,transparent)"/>');
        s.push(path(pts(0,1),'var(--mute)',2.2,'6 4'));s.push(path(pts(m,sd),'var(--c1)',2.6));
        s.push(RD.t(w-r,t+12,'generation '+g+': mean '+fmt(m,3)+', sd '+fmt(sd,3),{a:'end',fs:12,w:600}));
        s.push(RD.t(w-r,t+28,'beyond 2: '+(100*tail(m,sd,2)).toFixed(2)+'% (real 4.55%)',{a:'end',fs:11,fill:'var(--c1)'}));
        s.push(RD.t(l+4,t+12,'grey dashed: real',{a:'start',fs:11,fill:'var(--mute)'}));
        if(ymax<pdf(m,m,sd))s.push(RD.t(X(m)+6,t+44,'peak '+fmt(pdf(m,m,sd),1)+' (clipped)',{a:'start',fs:10,fill:'var(--mute)'}));
        $('mc-g-cap').innerHTML='<div class="t">Generation '+g+(i===0?' (fitted on real draws)':'')+'</div>Fitted model: mean '+fmt(m,3)+', sd '+fmt(sd,3)+'; its mass beyond 2 is '+(100*tail(m,sd,2)).toFixed(2)+'% and beyond 3 is '+(100*tail(m,sd,3)).toFixed(3)+'%.';
      }else{const md=G.med.replace,N=md.sd.length-1,X=g=>l+(w-l-r)*g/N,Y=v=>t+(h-t-b)*(1-v);
        axisY(s,l,r,w,Y,[0,0.25,0.5,0.75,1],v=>Math.round(v*100)+'%');[0,50,100,150,200].forEach(g=>s.push(RD.t(X(g),h-b+15,g,{a:'middle',fs:11})));
        s.push(RD.t((l+w-r)/2,h-2,'generation',{a:'middle',fs:11,fill:'var(--mute)'}));
        const L=[['sd',md.sd.map(v=>v),'var(--c1)','sd'],['t2',md.t2.map(v=>v/G.real_t2),'var(--c2)','mass beyond 2'],['t3',md.t3.map(v=>v/G.real_t3),'var(--bad)','mass beyond 3']];
        L.forEach(([k,a,c,nm],j)=>{s.push(path(a.map((v,g)=>[X(g),Y(Math.min(1.05,v))]),c,2.4));const g=[60,25,8][j];s.push(RD.t(X(g)+4,Y(Math.min(1,a[g]))-6,nm,{a:'start',fs:11,fill:c,w:600}))});
        s.push(RD.t(l+4,t+10,'median over '+(2000).toLocaleString('en-US')+' chains, share of the real value',{a:'start',fs:11,fill:'var(--mute)'}));
        $('mc-g-cap').innerHTML='<div class="t">All chains</div>At generation 10 the median chain keeps '+Math.round(100*md.sd[10])+'% of the sd but '+Math.round(100*md.t3[10]/G.real_t3)+'% of the mass beyond 3; at generation 50, '+Math.round(100*md.sd[50])+'% against '+(100*md.t3[50]/G.real_t3).toFixed(1)+'%.';}
      host.innerHTML=RD.svg(w,h,s.join(''),'A normal distribution refit on its own samples, generation by generation')}
    const A=RD.anim({card:'mc-g-card',ctl:'mc-g-ctl',n:6,draw,ms:3800,label:'Step',list:'sx-g'});RD.onRender(()=>A.redraw());RD.onResize(()=>A.redraw())})();

  // Fig: categorical toy, rank chart and alive chart
  reg(function(){const host=$('mc-c-rank');if(!host)return;const C=M.cat,w=RD.width(host),h=210,l=44,r=10,t=10,b=30,s=[];
    const X=k=>l+(w-l-r)*Math.log10(k)/3,lo=-6,Y=v=>t+(h-t-b)*(1-(Math.log10(v)-lo)/(0-lo));
    [0,-2,-4,-6].forEach(e=>{s.push('<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(Math.pow(10,e))+'" y2="'+Y(Math.pow(10,e))+'" stroke="var(--line)"/>'+RD.t(l-5,Y(Math.pow(10,e))+4,e===0?'1':'1e'+e,{a:'end',fs:11}))});
    [1,10,100,1000].forEach(k=>s.push(RD.t(X(k),h-b+14,k,{a:k===1000?'end':'middle',fs:11})));s.push(RD.t((l+w-r)/2,h-2,'rank in the real table',{a:'middle',fs:11,fill:'var(--mute)'}));
    s.push(path(C.p0.map((v,k)=>[X(k+1),Y(v)]),'var(--mute)',3));
    let d='',pen=false;C.p10.forEach((v,k)=>{if(v>0){d+=(pen?'L':'M')+X(k+1).toFixed(1)+' '+Y(Math.max(v,1e-6)).toFixed(1)+' ';pen=true}else pen=false});
    s.push('<path d="'+d+'" fill="none" stroke="var(--c1)" stroke-width="1.4"/>');
    let tk='';C.p10.forEach((v,k)=>{if(v===0)tk+='M'+X(k+1).toFixed(1)+' '+(h-b)+'v-7'});s.push('<path d="'+tk+'" stroke="var(--bad)" stroke-width="1"/>');
    s.push(RD.t(w-r,t+12,'grey: real; blue: generation 10',{a:'end',fs:11,fill:'var(--mute)'}));
    host.innerHTML=RD.svg(w,h,s.join(''),'Probability of each word type by rank, real table against generation 10')});
  reg(function(){const host=$('mc-c-alive');if(!host)return;const C=M.cat,w=RD.width(host),h=170,l=44,r=10,t=10,b=30,s=[],N=C.alive.length-1;
    const X=g=>l+(w-l-r)*g/N,Y=v=>t+(h-t-b)*(1-v/1000);axisY(s,l,r,w,Y,[0,250,500,750,1000]);
    [0,5,10,15,20,25,30].forEach(g=>s.push(RD.t(X(g),h-b+14,g,{a:'middle',fs:11})));s.push(RD.t((l+w-r)/2,h-2,'generation',{a:'middle',fs:11,fill:'var(--mute)'}));
    s.push('<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(1000)+'" y2="'+Y(1000)+'" stroke="var(--mute)" stroke-dasharray="4 3"/>'+RD.t(w-r,Y(1000)+13,'1,000 real types',{a:'end',fs:11,fill:'var(--mute)'}));
    s.push(path(C.alive.map((v,g)=>[X(g),Y(v)]),'var(--c1)',2.6));
    [0,10,30].forEach(g=>s.push('<circle cx="'+X(g)+'" cy="'+Y(C.alive[g])+'" r="3.5" fill="var(--c1)"/>'+RD.t(X(g)+(g===30?-4:5),Y(C.alive[g])-7,C.alive[g],{a:g===30?'end':'start',fs:11,w:600})));
    host.innerHTML=RD.svg(w,h,s.join(''),'Word types still alive by generation')});

  // shared: a line chart of a run measure by generation
  const R={};Object.keys(M.runs||{}).forEach(n=>R[n]=Object.assign({},M.runs[n]));   // copies: the page's data stay exactly as embedded
  // relative change in bits per token from generation 0 (chain 1), at rare-set and at other positions
  if(R.g0_s0)Object.keys(R).forEach(n=>{R[n].rel_rare=R[n].bits_rare/R.g0_s0.bits_rare-1;R[n].rel_common=R[n].bits_common/R.g0_s0.bits_common-1});
  function genChart(host,series,key,o){const w=RD.width(host),h=o.h||190,l=46,r=12,t=12,b=30,s=[];
    const vals=[];series.forEach(S=>S.runs.forEach(n=>{if(R[n])vals.push(R[n][S.key||key])}));if(o.ref!=null)vals.push(o.ref);
    if(!vals.length){host.innerHTML='<p class="small mute">'+(o.empty||'Runs pending.')+'</p>';return}
    let lo=Math.min(...vals),hi=Math.max(...vals);const pad=(hi-lo)*0.15||0.02;lo-=pad;hi+=pad;if(o.band){lo=Math.min(lo,o.band[0]);hi=Math.max(hi,o.band[1])}
    const X=g=>l+(w-l-r)*g/3,Y=v=>t+(h-t-b)*(1-(v-lo)/(hi-lo));const nt=4,step=(hi-lo)/nt;const ticks=[];for(let k=0;k<=nt;k++)ticks.push(lo+k*step);
    axisY(s,l,r,w,Y,ticks,v=>o.pct?(100*v).toFixed(2)+'%':v.toFixed(o.d||2));[0,1,2,3].forEach(g=>s.push(RD.t(X(g),h-b+14,'gen '+g,{a:'middle',fs:11})));
    if(o.band)s.push('<rect x="'+l+'" width="'+(w-l-r)+'" y="'+Y(o.band[1])+'" height="'+Math.max(1,Y(o.band[0])-Y(o.band[1]))+'" fill="var(--line)" opacity=".7"/>');
    if(o.ref!=null)s.push('<line x1="'+l+'" x2="'+(w-r)+'" y1="'+Y(o.ref)+'" y2="'+Y(o.ref)+'" stroke="var(--mute)" stroke-dasharray="5 4"/>'+RD.t(w-r,Y(o.ref)-5,o.refl,{a:'end',fs:11,fill:'var(--mute)'}));
    series.forEach(S=>{const k=S.key||key,pts=[];S.runs.forEach((n,g)=>{if(R[n])pts.push([X(g),Y(R[n][k])])});if(!pts.length)return;s.push(path(pts,S.c,2.6,S.dash));
      pts.forEach(p=>s.push('<circle cx="'+p[0]+'" cy="'+p[1]+'" r="3.5" fill="'+S.c+'"/>'));const last=pts[pts.length-1];s.push(RD.t(Math.min(last[0]+5,w-r),last[1]-7,S.nm,{a:last[0]>w-60?'end':'start',fs:11,fill:S.c,w:600}));
      (S.s1||[]).forEach(([n,g])=>{if(R[n])s.push('<circle cx="'+X(g)+'" cy="'+Y(R[n][k])+'" r="4" fill="none" stroke="'+S.c+'" stroke-width="1.6"/>')})});
    s.push(RD.t(l+2,t+8,o.yl,{a:'start',fs:11,fill:'var(--mute)'}));
    host.innerHTML=RD.svg(w,h,s.join(''),o.label||o.yl)}
  const REP={nm:'replace',c:'var(--c2)',runs:['g0_s0','rep_g1','rep_g2','rep_g3'],s1:[['g0_s1',0],['rep_g1_s1',1],['rep_g2_s1',2],['rep_g3_s1',3]]};
  const SUB={nm:'accumulate-subsample',c:'var(--c4)',runs:['g0_s0','sub_g1','sub_g2','sub_g3'],s1:[['sub_g1_s1',1],['sub_g2_s1',2],['sub_g3_s1',3]]};
  const ACC={nm:'accumulate',c:'var(--c3)',runs:['g0_s0','acc_g1','acc_g2']};
  const T07={nm:'replace, T = 0.7',c:'var(--c5)',runs:['g0_s0','t07_g1','t07_g2']};
  const band=()=>{const g0=R.g0_s0,sp=M.spread||0.0114;return g0?[g0.bpb_c4_domains-3*sp,g0.bpb_c4_domains+3*sp]:null};
  reg(function(){const host=$('mc-r-fig');if(!host)return;host.innerHTML='<div id="mc-r1"></div><div id="mc-r2" style="margin-top:8px"></div>';
    genChart($('mc-r1'),[REP],'bpb_c4_domains',{yl:'C4 bits per byte (lower is better)',d:3,band:band(),label:'C4 bits per byte by generation, replace'});
    genChart($('mc-r2'),[Object.assign({},REP,{nm:'rare positions',c:'var(--bad)',key:'rel_rare'}),Object.assign({},REP,{nm:'other positions',c:'var(--c1)',key:'rel_common'})],'rel_rare',{yl:'bits per token, change from generation 0',pct:true,ref:0,refl:'generation 0',label:'Change in bits per token at rare and at other positions, replace'})});
  // workflows stepper
  (function(){const host=$('mc-w-fig');if(!host)return;
    function cols(i){const w=RD.width(host),h=250,s=[],l=10,r=10,top=26,bot=30;const unit=(h-top-bot)/4.2;
      const flows=i===0?[['replace',[[['r',1]],[['d1',1]],[['d2',1]],[['d3',1]]]]]:i===1?[['accumulate',[[['r',1]],[['r',1],['d1',1]],[['r',1],['d1',1],['d2',1]]]]]:[['accumulate-subsample',[[['r',1]],[['r',1],['d1',1]],[['r',1],['d1',1],['d2',1]],[['r',1],['d1',1],['d2',1],['d3',1]]]]];
      const [nm,gens]=flows[0],n=4,cw=(w-l-r)/n,bw=Math.min(54,cw*0.55);
      const col={r:'color-mix(in srgb,var(--c3) 55%,transparent)',d1:'color-mix(in srgb,var(--c1) 30%,transparent)',d2:'color-mix(in srgb,var(--c1) 55%,transparent)',d3:'color-mix(in srgb,var(--c1) 80%,transparent)'};
      s.push(RD.t(w/2,14,nm,{a:'middle',fs:13,w:700}));
      gens.forEach((stack,g)=>{const x=l+g*cw+(cw-bw)/2;let y=h-bot;const tot=stack.length;
        stack.forEach(([k,u])=>{const hh=u*unit;y-=hh;s.push('<rect x="'+x+'" y="'+y+'" width="'+bw+'" height="'+(hh-1.5)+'" fill="'+col[k]+'" stroke="var(--line)"/>');s.push(RD.t(x+bw/2,y+hh/2+4,k==='r'?'real':'gen '+(+k.slice(1)-1),{a:'middle',fs:10}))});
        if(i===2&&g>0){s.push('<rect x="'+(x-3)+'" y="'+(y-3)+'" width="'+(bw+6)+'" height="'+(h-bot-y+3)+'" fill="none" stroke="var(--ink)" stroke-width="1.6" stroke-dasharray="4 3"/>'+RD.t(x+bw/2,y-7,'reads 1/'+(g+1),{a:'middle',fs:10,w:600}))}
        s.push(RD.t(x+bw/2,h-bot+15,'gen '+g,{a:'middle',fs:11}));
        const cost=i===1?(g+1):1;s.push(RD.t(x+bw/2,h-bot+27,cost+'x compute',{a:'middle',fs:10,fill:'var(--mute)'}))});
      
      host.innerHTML=RD.svg(w,h,s.join(''),'Training data of each generation under '+nm)}
    const caps=['Replace: each generation reads only the last corpus; nothing real after generation 0.','Accumulate: every corpus is kept and read; generation 2 reads three times the tokens.','Accumulate-subsample: the same pool, but only one budget of tokens is read each generation; the real share falls.','Measured: C4 bits per byte by generation; open circles are the second chain (its own samples and training seed).'];
    function draw(i){if(i<3)cols(i);else{genChart(host,[REP,SUB,ACC],'bpb_c4_domains',{yl:'C4 bits per byte (lower is better)',d:3,band:band(),h:250,label:'C4 bits per byte by generation, three workflows'})}
      $('mc-w-cap').innerHTML='<div class="t">'+['Replace','Accumulate','Accumulate-subsample','Sparrow, three workflows'][i]+'</div>'+caps[i]}
    const A=RD.anim({card:'mc-w-card',ctl:'mc-w-ctl',n:4,draw,ms:4200,label:'Step',list:'sx-w'});RD.onRender(()=>A.redraw());RD.onResize(()=>A.redraw())})();
  // temperature
  reg(function(){const host=$('mc-t-bars');if(!host)return;const p=[0.5,0.25,0.15,0.07,0.03],Ts=[1,0.7,0.3];
    let html='<div class="mc-bars">';Ts.forEach(T=>{const q=p.map(x=>Math.pow(x,1/T)),z=q.reduce((a,b)=>a+b,0);
      html+='<div class="small" style="margin:6px 0 2px;font-weight:600">T = '+T+'</div>';q.forEach((v,k)=>{const x=v/z;html+='<div class="row"><span class="nm">candidate '+(k+1)+'</span><span class="track"><span class="fill" style="width:'+(100*x).toFixed(1)+'%;background:'+(k>=3?'var(--bad)':'var(--c1)')+'"></span></span><span class="val">'+(x<0.001?x.toExponential(0):x.toFixed(x<0.01?3:2))+'</span></div>'})});
    host.innerHTML=html+'</div>'});
  reg(function(){const host=$('mc-t-fig');if(!host)return;genChart(host,[REP,T07],'bpb_c4_domains',{yl:'C4 bits per byte (lower is better)',d:3,band:band(),label:'C4 bits per byte by generation, replace at temperature 1 and 0.7'})});
})();
