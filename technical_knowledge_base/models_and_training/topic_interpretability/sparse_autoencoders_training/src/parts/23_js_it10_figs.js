// ---- Reading figures (lesson 10). Data: window.IT10D (22_js_it10_data.js, written by src/l10/make_l10_data.py). ----
(function(){
  if(!window.RD||!window.IT10D)return;
  const D=IT10D,t=RD.t;
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const draws=[];const reg=f=>draws.push(f);
  const ACC='var(--acc)',MUTE='var(--mute)',LINE='var(--line)',INK='var(--ink)',ACC2='#c2703a';
  const col=['#4e79a7','#f28e2b','#59a14f','#b07aa1','#e15759'];
  const f2=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(2),f3=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(3),pc=x=>(100*x).toFixed(1)+'%';
  function frame(el,ttl,W,H,body,lab,after){el.innerHTML='<p class="it10-ttl">'+ttl+'</p>'+RD.svg(W,H,body,lab)+(after||'')}
  const arrow=(x1,y1,x2,y2,c,w,op,dash)=>{const a=Math.atan2(y2-y1,x2-x1),h=7;return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+(w||2)+'"'+(op?' opacity="'+op+'"':'')+(dash?' stroke-dasharray="'+dash+'"':'')+'/>'+
    '<path d="M'+x2+','+y2+' L'+(x2-h*Math.cos(a-0.4))+','+(y2-h*Math.sin(a-0.4))+' L'+(x2-h*Math.cos(a+0.4))+','+(y2-h*Math.sin(a+0.4))+'z" fill="'+c+'"'+(op?' opacity="'+op+'"':'')+'/>'};
  const cross=(x,y,c,r)=>{r=r||5;return '<path d="M'+(x-r)+','+(y-r)+' L'+(x+r)+','+(y+r)+' M'+(x-r)+','+(y+r)+' L'+(x+r)+','+(y-r)+'" stroke="'+c+'" stroke-width="2.2"/>'};
  // a plane: returns {s (axes), X(x), Y(y)} for data in [-R, R]
  function plane(W,H,R,ox,oy){const sc=Math.min(W,H)/2/R,cx=(ox||0)+W/2,cy=(oy||0)+H/2;
    const s='<line x1="'+(cx-W/2+4)+'" x2="'+(cx+W/2-4)+'" y1="'+cy+'" y2="'+cy+'" stroke="'+LINE+'"/><line y1="'+(cy-H/2+4)+'" y2="'+(cy+H/2-4)+'" x1="'+cx+'" x2="'+cx+'" stroke="'+LINE+'"/>';
    return {s,X:v=>cx+v*sc,Y:v=>cy-v*sc,cx,cy,sc}}

  // f0: Wade's vector after block 3, 384 numbers
  const e0=document.getElementById('it10-f0');
  if(e0&&D.f0)reg(()=>{
    const v=D.f0.vec,W=wOf(e0),H=170,x0=30,y0=H/2+4,bw=(W-x0-6)/v.length,m=Math.max(...v.map(Math.abs));let s='';
    s+='<line x1="'+x0+'" x2="'+(W-4)+'" y1="'+y0+'" y2="'+y0+'" stroke="'+LINE+'"/>';
    v.forEach((a,i)=>{const h=a/m*(H/2-18);s+='<rect x="'+(x0+i*bw)+'" y="'+(h>0?y0-h:y0)+'" width="'+Math.max(1,bw-0.3)+'" height="'+Math.abs(h)+'" fill="'+ACC+'" opacity=".8"/>'});
    s+=t(x0-4,y0-(H/2-18)+4,f2(m),{a:'end',fs:10.5,fill:MUTE})+t(x0-4,y0+(H/2-18)+4,f2(-m),{a:'end',fs:10.5,fill:MUTE})+t(x0,H-2,'number 1',{fs:11,fill:MUTE})+t(W-4,H-2,'number 384',{a:'end',fs:11,fill:MUTE});
    frame(e0,'Wade\u2019s \u201cden\u201d after block 3: 384 numbers',W,H,s,'bar chart of the 384 numbers of the residual stream at the token den',
      '<p class="it10-cap">magpie seed 0, the residual stream after block 3 at the last piece of \u201cWimden\u201d in a sentence magpie never trained on. Every number is non-zero; none of them alone says \u201ctown\u201d or \u201cWimden\u201d.</p>');
  });

  // f1: the pentagon: inputs, the five arrows, PCA's two directions
  const e1=document.getElementById('it10-f1');
  if(e1&&D.f1)reg(()=>{
    const W=wOf(e1),H=Math.min(320,W*0.85),p=plane(W,H,4.4);let s=p.s;
    D.f1.samples.forEach(([a,b,k])=>{s+='<circle cx="'+p.X(a)+'" cy="'+p.Y(b)+'" r="2.4" fill="'+(k===1?ACC:ACC2)+'" opacity="'+(k===1?.55:.8)+'"/>'});
    D.f1.dirs.forEach((d,i)=>{const L=D.f1.lens[i];s+=arrow(p.cx,p.cy,p.X(d[0]*L),p.Y(d[1]*L),col[i],2.2);s+=t(p.X(d[0]*L*1.1),p.Y(d[1]*L*1.1)+4,'W'+(i+1),{a:'middle',fs:12,fill:col[i],w:600})});
    D.f1.pca.forEach((d,j)=>{s+='<line x1="'+p.X(-d[0]*4.2)+'" y1="'+p.Y(-d[1]*4.2)+'" x2="'+p.X(d[0]*4.2)+'" y2="'+p.Y(d[1]*4.2)+'" stroke="'+INK+'" stroke-dasharray="5 4" opacity=".55"/>'+t(p.X(d[0]*4.0)+4,p.Y(d[1]*4.0)-4,'PCA '+(j+1),{fs:11,fill:MUTE})});
    frame(e1,'Five arrows in two numbers: every input is one or two of them',W,H,s,'the pentagon toy: inputs, the five feature arrows and the two PCA directions',
      '<p class="it10-cap"><b style="color:'+ACC+'">Dots</b>: inputs holding one feature (on an arrow); <b style="color:'+ACC2+'">orange</b>: two or more. Arrows: the five features at full strength. Dashed: PCA\u2019s two directions, which match none of them.</p>');
  });

  // f2: the trained L1 autoencoder on two inputs
  const e2=document.getElementById('it10-f2');
  if(e2&&D.f2){
    e2.innerHTML='<p class="it10-ttl">The trained autoencoder rewrites one input</p><div class="seg" id="it10-f2seg" role="group" aria-label="Input"><button data-m="0" class="on">one feature</button><button data-m="1">two features</button></div><div id="it10-f2svg"></div><p class="it10-cap" id="it10-f2cap"></p>';
    let cur=0;
    const draw=()=>{const el=document.getElementById('it10-f2svg'),W=wOf(e2),x=D.f2.x[cur],pre=D.f2.pre[cur],f=D.f2.f[cur],xh=D.f2.x_hat[cur];
      const bh=W<460?150:170,x0=8,half=(W-16)/2;let s='';
      // scores and latents as bars
      const mx=Math.max(3,...pre.map(Math.abs)),yb=20+bh/2,sc=(bh/2-10)/mx,bw=Math.min(26,(half-30)/5-6);
      [['scores',pre],['latents (ReLU)',f]].forEach(([nm,v],c)=>{const ox=x0+c*half;s+=t(ox,14,nm,{fs:12,w:600});s+='<line x1="'+ox+'" x2="'+(ox+half-14)+'" y1="'+yb+'" y2="'+yb+'" stroke="'+LINE+'"/>';
        v.forEach((a,i)=>{const h=a*sc,bx=ox+8+i*(bw+8);s+='<rect x="'+bx+'" y="'+(h>0?yb-h:yb)+'" width="'+bw+'" height="'+Math.max(Math.abs(h),a===0?1:0)+'" fill="'+col[i]+'" opacity="'+(a>0?1:.35)+'"/>'+t(bx+bw/2,yb+bh/2+4,String(i+1),{a:'middle',fs:11,fill:MUTE});
          if(a!==0||c===0)s+=t(bx+bw/2,h>0?yb-h-4:yb-h+12,f2(a),{a:'middle',fs:10,fill:INK})})});
      // the plane
      const PH=Math.min(250,W*0.62),p=plane(W,PH,4.2,0,bh+36);let q=p.s;
      D.f2.W_dec.forEach((d,i)=>{q+=arrow(p.cx,p.cy,p.X(d[0]*3.5),p.Y(d[1]*3.5),col[i],1.6,.55,'4 3')+t(p.X(d[0]*3.9),p.Y(d[1]*3.9)+4,'d'+(i+1),{a:'middle',fs:11,fill:col[i]})});
      q+='<circle cx="'+p.X(x[0])+'" cy="'+p.Y(x[1])+'" r="5.5" fill="'+INK+'"/>'+cross(p.X(xh[0]),p.Y(xh[1]),ACC2)+'<line x1="'+p.X(x[0])+'" y1="'+p.Y(x[1])+'" x2="'+p.X(xh[0])+'" y2="'+p.Y(xh[1])+'" stroke="'+ACC2+'" stroke-dasharray="2 3"/>';
      el.innerHTML=RD.svg(W,bh+40+PH,s+q,'scores, latents and the reconstruction of one toy input');
      const on=f.map((a,i)=>a>0?'latent '+(i+1)+' = '+f3(a):null).filter(Boolean).join(', ');
      document.getElementById('it10-f2cap').innerHTML='Input x = ('+f2(x[0])+', '+f2(x[1])+') (black dot). Kept: '+(on||'none')+'. Reconstruction x\u0302 = ('+f2(xh[0])+', '+f2(xh[1])+') (orange cross). Dashed arrows: the 5 learned directions.';};
    RD.seg(document.getElementById('it10-f2seg'),m=>{cur=+m;draw()});reg(draw);
  }

  // f3: one training step walked (6 steps)
  const e3=document.getElementById('it10-f3svg');
  if(e3&&D.f3){
    const F=D.f3,caps=['Random directions (grey) and 4 inputs (dots).','Scores: each input against each direction.','ReLU keeps the positive scores: the latents.','Reconstructions (crosses) and their squared errors.','The loss: mean error plus \u03bb times mean L1.','After one step on these 4 inputs: loss '+f3(F.loss)+' \u2192 '+f3(F.loss_after)+'.'];
    const draw=i=>{const W=wOf(e3),PH=Math.min(250,W*0.62),p=plane(W,PH,3.8);let s=p.s;
      F.W_dec.forEach((d,j)=>{s+=arrow(p.cx,p.cy,p.X(d[0]*3),p.Y(d[1]*3),MUTE,1.6,.7)+t(p.X(d[0]*3.4),p.Y(d[1]*3.4)+4,'d'+(j+1),{a:'middle',fs:11,fill:MUTE})});
      F.x.forEach((x,k)=>{s+='<circle cx="'+p.X(x[0])+'" cy="'+p.Y(x[1])+'" r="5" fill="'+col[k]+'"/>'+t(p.X(x[0])+8,p.Y(x[1])-6,'x'+(k+1),{fs:11.5,fill:col[k],w:600});
        if(i>=3){const h=F.x_hat[k];s+='<g class="rd-new">'+cross(p.X(h[0]),p.Y(h[1]),col[k],4.5)+'<line x1="'+p.X(x[0])+'" y1="'+p.Y(x[1])+'" x2="'+p.X(h[0])+'" y2="'+p.Y(h[1])+'" stroke="'+col[k]+'" stroke-dasharray="2 3"/></g>'}});
      // a small table under the plane
      const y0=PH+18,cw=(W-60)/5;let tb='';
      if(i>=1&&i<=4){const rows=i===1?F.pre:F.f;tb+=t(4,y0,i===1?'scores':'latents',{fs:11.5,w:600});
        for(let j=0;j<5;j++)tb+=t(60+j*cw+cw/2,y0,'latent '+(j+1),{a:'middle',fs:10.5,fill:MUTE});
        rows.forEach((r,k)=>{tb+=t(4,y0+16*(k+1),'x'+(k+1),{fs:11,fill:col[k],w:600});r.forEach((a,j)=>{tb+=t(60+j*cw+cw/2,y0+16*(k+1),a===0&&i>1?'0':f2(a),{a:'middle',fs:11,fill:a>0||i===1?INK:MUTE})})});
        if(i>=3)tb+=t(4,y0+16*5+4,'squared errors: '+F.err.map(f3).join(', ')+(i>=4?';  L1: '+F.l1.map(f2).join(', '):''),{fs:11,fill:INK});}
      if(i===5)tb+=t(4,y0+4,'loss on these 4 inputs: '+f3(F.loss)+' before, '+f3(F.loss_after)+' after one step',{fs:12,w:600});
      e3.innerHTML=RD.svg(W,PH+(i>=1&&i<=4?y0-PH+16*6+8:40),s+tb,'one training step of the L1 autoencoder');
      document.getElementById('it10-f3cap').textContent=caps[i];};
    const A=RD.anim({card:'it10-f3',ctl:'it10-f3ctl',n:6,draw,list:'it10-sx3',label:'Step of the walk',ms:4600});RD.onResize(()=>A.redraw());
  }

  // f4: L1 against TopK converging on the pentagon
  const e4=document.getElementById('it10-f4svg');
  if(e4&&D.f4){
    const F=D.f4,ST=[0,50,200,800,8000];
    const draw=i=>{const W=wOf(e4),half=W/2,PH=Math.min(230,half*1.0);let s='';
      [['L1, \u03bb = 1',F.l1,F.oh_l1],['TopK, k = 1',F.tk,F.oh_tk]].forEach(([nm,sn,oh],c)=>{const p=plane(half-6,PH,4.1,c*half,22);s+=p.s+t(c*half+6,14,nm,{fs:12.5,w:700});
        F.dirs.forEach((d,j)=>{const L=F.lens[j];s+=arrow(p.cx,p.cy,p.X(d[0]*L),p.Y(d[1]*L),MUTE,1.4,.5)});
        const snap=sn.find(z=>z.step===ST[i]);
        snap.dec.forEach((d,j)=>{s+='<g class="rd-new">'+arrow(p.cx,p.cy,p.X(d[0]*2.6),p.Y(d[1]*2.6),col[j],2.4)+'</g>'});
        if(i===4)oh.forEach(r=>{s+='<circle class="rd-new" cx="'+p.X(r[0])+'" cy="'+p.Y(r[1])+'" r="4.5" fill="'+ACC2+'"/>'});
        s+=t(c*half+6,PH+38,snap.found+(half<260?' of 5 matched':' of 5 arrows matched (cosine \u2265 0.95)'),{fs:11.5,fill:MUTE});});
      e4.innerHTML=RD.svg(W,PH+46,s,'learned directions against the true arrows, L1 and TopK, step '+ST[i]);
      document.getElementById('it10-f4cap').textContent='Step '+ST[i].toLocaleString('en')+'. Grey: the true arrows (full length). Coloured: the 5 learned directions'+(i===4?'. Orange dots: each feature alone at full strength, as rebuilt.':'.');};
    const A=RD.anim({card:'it10-f4',ctl:'it10-f4ctl',n:5,draw,list:'it10-sx4',label:'Training step',ms:3800});RD.onResize(()=>A.redraw());
  }

  // f5: the frontier and the size sweep
  const e5=document.getElementById('it10-f5');
  if(e5&&D.f5){
    e5.innerHTML='<p class="it10-ttl">Few latents or a faithful rebuild: pick a point</p><div class="seg" id="it10-f5seg" role="group" aria-label="View"><button data-m="f" class="on">sparsity (3,072 latents)</button><button data-m="n">dictionary size</button></div><div id="it10-f5svg"></div><p class="it10-cap" id="it10-f5cap"></p>';
    let mode='f';
    const draw=()=>{const el=document.getElementById('it10-f5svg'),W=wOf(e5),H=260,x0=44,x1=W-12,y0=H-34,y1=12;let s='';
      const ser=mode==='f'?[['TopK',D.f5.front.topk.map(z=>[z.L0,z.fve]),ACC],['L1',D.f5.front.l1.map(z=>[z.L0,z.fve]),ACC2]]
        :[['TopK k = 32',D.f5.size.n.map((n,i)=>[n,D.f5.size.topk[i]]),ACC],['L1 \u03bb = 0.1',D.f5.size.n.map((n,i)=>[n,D.f5.size.l1[i]]),ACC2]];
      const xs=ser.flatMap(z=>z[1].map(p=>p[0])),lx0=Math.log2(Math.min(...xs)),lx1=Math.log2(Math.max(...xs)),ymin=mode==='f'?0.4:0.65;
      const X=v=>x0+(Math.log2(v)-lx0)/(lx1-lx0)*(x1-x0),Y=v=>y0-(v-ymin)/(1-ymin)*(y0-y1);
      for(let g=ymin;g<=1.0001;g+=0.1){s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(g)+'" y2="'+Y(g)+'" stroke="'+LINE+'"/>'+t(x0-5,Y(g)+4,g.toFixed(1),{a:'end',fs:10.5,fill:MUTE})}
      const ticks=mode==='f'?[2,4,8,16,32,64,128]:D.f5.size.n;ticks.forEach(v=>{if(Math.log2(v)>=lx0-0.01&&Math.log2(v)<=lx1+0.01)s+=t(X(v),y0+14,v.toLocaleString('en'),{a:'middle',fs:10.5,fill:MUTE})});
      s+=t((x0+x1)/2,H-4,mode==='f'?'latents above 0 per input (L0), log scale':'latents in the dictionary (expansion 1 to 32), log scale',{a:'middle',fs:11,fill:MUTE});
      ser.forEach(([nm,pts,c],k)=>{s+='<polyline points="'+pts.map(p=>X(p[0])+','+Y(p[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="2"/>';pts.forEach(p=>{s+='<circle cx="'+X(p[0])+'" cy="'+Y(p[1])+'" r="4" fill="'+c+'"/>'});s+=t(x1-4,y0-30+k*15,nm,{a:'end',fs:12,fill:c,w:700})});
      s+=t(x0+4,y1-8,'variance explained',{fs:10.5,fill:MUTE});
      el.innerHTML=RD.svg(W,H,s,'fraction of variance explained');
      document.getElementById('it10-f5cap').innerHTML=mode==='f'?'magpie seed 0, residual stream after block 3, 3,072 latents. TopK: k = 8 to 128. L1: \u03bb = 0.4 (left) to 0.03 (right). Higher is a more faithful rebuild.':'Same site, k = 32 and \u03bb = 0.1, from 384 latents (expansion 1) to 12,288 (expansion 32).';};
    RD.seg(document.getElementById('it10-f5seg'),m=>{mode=m;draw()});reg(draw);
  }

  // f6: town answers on the rewrite, each seed a dot
  const e6=document.getElementById('it10-f6');
  if(e6&&D.f6)reg(()=>{
    const W=wOf(e6),F=D.f6,rows=[['clean magpie',F.clean,INK],['TopK, natural mix',F.tk,ACC],['L1, natural mix',F.l1,ACC2],['TopK, fact-heavy mix',F.tk30,ACC],['L1, fact-heavy mix',F.l130,ACC2],['untrained magpie, TopK',F.un,MUTE]];
    const x0=W<460?128:160,x1=W-14,rh=30,H=rows.length*rh+40;let s='';const X=v=>x0+v*(x1-x0);
    [0,0.25,0.5,0.75,1].forEach(g=>{s+='<line x1="'+X(g)+'" x2="'+X(g)+'" y1="8" y2="'+(rows.length*rh+10)+'" stroke="'+LINE+'"/>'+t(X(g),rows.length*rh+24,(100*g)+'%',{a:'middle',fs:10.5,fill:MUTE})});
    rows.forEach(([nm,v,c],i)=>{const y=14+i*rh+8;s+=t(x0-8,y+4,nm,{a:'end',fs:11.5});v.forEach(a=>{s+='<circle cx="'+X(a)+'" cy="'+y+'" r="5" fill="'+c+'" opacity=".85"/>'})});
    s+=t((x0+x1)/2,H-2,(W<460?'town questions right (dot = seed)':'share of 240 town questions right (each dot one seed)'),{a:'middle',fs:11,fill:MUTE});
    frame(e6,'The rewrite keeps the stories, not the towns (unless trained on facts)',W,H,s,'town answers on the rewrite',
      '<p class="it10-cap">Loss added on stories, nats (seeds 0, 1, 2): TopK natural '+F.add_tk.map(f3).join(', ')+'; TopK fact-heavy '+F.add_tk30.map(f3).join(', ')+'; L1 natural '+F.add_l1.map(f3).join(', ')+'.</p>');
  });

  // f7: how often each latent fires
  const e7=document.getElementById('it10-f7');
  if(e7&&D.f7){
    const pick=[0,6,7].filter(i=>D.f7[i]);
    e7.innerHTML='<p class="it10-ttl">How often each latent fires</p><div class="seg" id="it10-f7seg" role="group" aria-label="Autoencoder">'+pick.map((i,j)=>'<button data-m="'+i+'"'+(j?'':' class="on"')+'>'+['3,072, k = 32, AuxK','12,288, k = 8, random start','same, with AuxK'][j]+'</button>').join('')+'</div><div id="it10-f7svg"></div><p class="it10-cap" id="it10-f7cap"></p>';
    let cur=pick[0];
    const draw=()=>{const el=document.getElementById('it10-f7svg'),W=wOf(e7),H=220,r=D.f7[cur],x0=40,x1=W-8,y0=H-40,y1=14;
      const bins=[r.never].concat(r.hist.slice(4)),labs=['never'].concat(r.hist.slice(4).map((_,i)=>String(-5.5+0.5*i)));
      const mx=Math.max(...bins),bw=(x1-x0)/bins.length;let s='';
      bins.forEach((b,i)=>{const h=b/mx*(y0-y1);s+='<rect x="'+(x0+i*bw+1)+'" y="'+(y0-h)+'" width="'+(bw-2)+'" height="'+h+'" fill="'+(i===0?ACC2:ACC)+'"/>';if(b)s+=t(x0+i*bw+bw/2,y0-h-3,b.toLocaleString('en'),{a:'middle',fs:9.5,fill:INK});
        if(i===0||i%2===1)s+=t(x0+i*bw+bw/2,y0+13,labs[i],{a:'middle',fs:10,fill:MUTE})});
      s+=t((x0+x1)/2,H-6,'log10 of the share of evaluation tokens a latent fires on',{a:'middle',fs:11,fill:MUTE});
      el.innerHTML=RD.svg(W,H,s,'histogram of latent firing rates');
      document.getElementById('it10-f7cap').textContent=r.name+': '+r.dead.toLocaleString('en')+' of '+r.n.toLocaleString('en')+' dead over 10 million training vectors; '+r.never.toLocaleString('en')+' never fired on the evaluation text.';};
    RD.seg(document.getElementById('it10-f7seg'),m=>{cur=+m;draw()});reg(draw);
  }

  // f8: the known-answer check, then Wade's latents
  const e8=document.getElementById('it10-f8');
  if(e8&&D.f8)reg(()=>{
    const W=wOf(e8),S=D.f8.summary,g=(pre,suf)=>[0,1,2].map(k=>S[pre+k+suf]);
    const rows=[['probe, trained',g('probe_s','_st7539'),INK],['probe, untrained',g('probe_s','_st0'),MUTE],['TopK, natural mix',g('main_topk_n3072_k32_s','_st7539.pt'),ACC],['TopK, fact-heavy mix',g('main_w30_topk_n3072_k32_s','_st7539.pt'),ACC],['TopK, untrained',g('main_topk_n3072_k32_s','_st0.pt'),MUTE]];
    const fams=[['town','towns (48)',48],['country','countries (8)',8],['any','any town, any country (2)',2]];
    const x0=W<460?120:150,x1=W-10,gw=(x1-x0)/3,rh=24,H=rows.length*rh+34;let s='';
    fams.forEach(([f,nm,n],j)=>{const gx=x0+j*gw;s+=t(gx+gw/2,12,nm,{a:'middle',fs:11,w:600});s+='<line x1="'+(gx+6)+'" x2="'+(gx+6)+'" y1="18" y2="'+(rows.length*rh+22)+'" stroke="'+LINE+'"/>';
      rows.forEach(([_,v,c],i)=>{const y=30+i*rh;v.forEach((z,k)=>{if(!z)return;const m=z[f].match;s+='<rect x="'+(gx+8)+'" y="'+(y-7+k*5)+'" width="'+Math.max(1.5,m/n*(gw-20))+'" height="4" fill="'+c+'"/>'});
        const ms=v.filter(Boolean).map(z=>z[f].match);if(ms.length)s+=t(gx+gw-6,y+4,Math.min(...ms)===Math.max(...ms)?String(ms[0]):Math.min(...ms)+' to '+Math.max(...ms),{a:'end',fs:10.5,fill:INK})})});
    rows.forEach(([nm],i)=>{s+=t(x0-6,30+i*rh+4,nm,{a:'end',fs:11.5})});
    const L=D.f8.latents.slice(0,8);
    const tab='<p class="it10-cap">Bars: concepts with a latent (or a probe) at precision and recall \u2265 0.8 on the test half; one bar per seed, the number on the right.</p><table class="it10-t" style="margin-top:6px"><tr><th>latent at Wade\u2019s \u201cden\u201d</th><th class="n">value</th><th>best known concept (test half)</th></tr>'+L.map(([j,v,lab])=>'<tr><td>'+j+'</td><td class="n">'+f3(v)+'</td><td>'+(lab.length?RD.esc(lab[0]):'none with F1 above 0.5')+'</td></tr>').join('')+'</table>';
    frame(e8,'Concepts that get their own latent',W,H,s,'known-answer check: concepts matched by latents and by probes',tab);
  });

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
})();
