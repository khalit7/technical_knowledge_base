// ---- Reading figures of lesson 12. Data: window.IT12D (22_js_it12_data.js, written by src/l12/make_l12_data.py). ----
(function(){
  if(!window.RD||!window.IT12D)return;
  const D=IT12D,t=RD.t,esc=RD.esc;
  const f2=x=>(x==null||isNaN(x))?'':(Math.abs(x)<0.005?'0':x.toFixed(2).replace('-','\u2212'));
  const wOf=el=>Math.max(290,Math.min(600,RD.width(el)-8));
  const safe=f=>()=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}};
  const draws=[];
  const C={t:'var(--c2)',u:'var(--mute)',e:'#8a8f98',emb:'var(--c1)',line:'var(--line)'};
  const tk=s=>esc(String(s).replace(/\u0120/g,' ').replace('<|endoftext|>','start'));
  function box(id,W,H,body,lab){const el=document.getElementById(id);if(el)el.innerHTML=RD.svg(W,H,body,lab)}
  function axes(W,H,x0,x1,y0,y1,o){
    const L=o.L||46,R=o.R||14,T=o.T||14,B=o.B||34;
    const X=v=>L+(v-x0)/(x1-x0)*(W-L-R),Y=v=>H-B-(v-y0)/(y1-y0)*(H-T-B);let s='';
    (o.yt||[]).forEach(v=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)" stroke-width="1"/>'+t(L-5,Y(v)+4,o.yf?o.yf(v):f2(v),{a:'end',fs:10.5,fill:'var(--mute)'})});
    if(o.yl)s+='<text x="12" y="'+((T+H-B)/2)+'" font-size="11" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 12 '+((T+H-B)/2)+')">'+o.yl+'</text>';
    if(o.xl)s+=t((L+W-R)/2,H-4,o.xl,{a:'middle',fs:11,fill:'var(--mute)'});
    return {X,Y,s,L,R,T,B};
  }
  const dot=(x,y,c,r,ttl)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+(r||4)+'" fill="'+c+'" fill-opacity=".85" stroke="var(--card)" stroke-width="1">'+(ttl?'<title>'+ttl+'</title>':'')+'</circle>';
  const rect=(x,y,w,h,f,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" fill="'+f+'"'+(o||'')+'/>';
  const arrow=(x1,y1,x2,y2,c,w)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+(w||1.6)+'" marker-end="url(#it12ah)"/>';
  const defs='<defs><marker id="it12ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';
  const bx=(x,y,w,h,lab,f,st)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="7" fill="'+(f||'var(--soft)')+'" stroke="'+(st||'var(--line)')+'"/>'+t(x+w/2,y+h/2+4,lab,{a:'middle',fs:11.5});

  // 1. section 1: the two shapes, then the normalised MSE per block
  draws.push(function(){
    const el=document.getElementById('it12-tcsvg');if(!el)return;const W=wOf(el);let s=defs;const H=380;
    const cw=(W-30)/2;
    [[0,'sparse autoencoder','x','x\u0302 \u2248 x',true],[1,'transcoder','x','y\u0302 \u2248 y',false]].forEach(([k,name,i,o,sae])=>{
      const x0=10+k*(cw+10);s+=t(x0+cw/2,16,name,{a:'middle',fs:12,w:600});
      s+=bx(x0+cw*0.1,120,cw*0.8,26,'input x');
      if(sae){s+=bx(x0+cw*0.1,30,cw*0.8,26,'output y');s+=bx(x0+cw*0.55,75,cw*0.42,26,'MLP (as is)','var(--card)');
        s+=bx(x0,75,cw*0.48,26,'latents','var(--acc2)','var(--acc)');
        s+=arrow(x0+cw*0.24,120,x0+cw*0.24,102,'var(--mute)');s+=t(x0+cw*0.24,114+54,'rebuilds x',{a:'middle',fs:10.5,fill:'var(--mute)'});
        s+=arrow(x0+cw*0.76,120,x0+cw*0.76,102,'var(--mute)');s+=arrow(x0+cw*0.76,75,x0+cw*0.76,57,'var(--mute)');}
      else{s+=bx(x0+cw*0.1,30,cw*0.8,26,'output y (estimated)');s+=bx(x0+cw*0.15,75,cw*0.7,26,'latents (MLP replaced)','var(--acc2)','var(--acc)');
        s+=arrow(x0+cw/2,120,x0+cw/2,102,'var(--mute)');s+=arrow(x0+cw/2,75,x0+cw/2,57,'var(--mute)');s+=t(x0+cw/2,168,'reads x, writes y',{a:'middle',fs:10.5,fill:'var(--mute)'});}
    });
    const a=axes(W,H-180,0.5,6.5,0,0.3,{T:10,B:30,yt:[0,0.1,0.2,0.3],yl:'normalised MSE'});
    let g='<g transform="translate(0,180)">'+a.s;
    for(let b=1;b<=6;b++){g+=t(a.X(b),H-180-14,'block '+b,{a:'middle',fs:10.5,fill:'var(--mute)'});
      D.nmse.t.forEach((v,si)=>{g+=dot(a.X(b)-9+si*3,a.Y(v[b-1]),C.t,4,'trained, seed '+si+': '+f2(v[b-1]))});
      D.nmse.u.forEach((v,si)=>{g+=dot(a.X(b)+5+si*3,a.Y(v[b-1]),C.u,4,'untrained, seed '+si+': '+f2(v[b-1]))});}
    g+=t(W-16,a.T+12,'\u25CF trained',{a:'end',fs:11,fill:C.t})+t(W-16,a.T+26,'\u25CF untrained',{a:'end',fs:11,fill:C.u});
    s+=g+'</g>';box('it12-tcsvg',W,H,s,'Diagram of an autoencoder and a transcoder, and a chart of the normalised MSE per block');
  });

  // 2. section 2: per-layer against cross-layer
  draws.push(function(){
    const el=document.querySelector('#it12-cltfig .it12-svgbox');if(!el)return;const W=wOf(el),H=230;let s=defs;const cw=(W-20)/2;
    [0,1].forEach(k=>{const x0=10+k*(cw+10);s+=t(x0+cw/2,16,k?'cross-layer':'per-layer',{a:'middle',fs:12,w:600});
      for(let b=0;b<3;b++){const y=190-b*60;s+=bx(x0+cw*0.45,y-12,cw*0.5,24,'MLP out '+(b+1));
        s+='<circle cx="'+(x0+cw*0.18)+'" cy="'+y+'" r="8" fill="var(--acc2)" stroke="var(--acc)"/>'+t(x0+cw*0.18,y+22,'block '+(b+1),{a:'middle',fs:10,fill:'var(--mute)'});
        if(!k)s+=arrow(x0+cw*0.18+9,y,x0+cw*0.45-2,y,'var(--acc)');}
      if(k){for(let b=0;b<3;b++){const y2=190-b*60;s+=arrow(x0+cw*0.18+9,190,x0+cw*0.45-2,y2,'var(--acc)',1.8)}}
    });
    box(el.id||(el.id='it12-cltsvg'),W,H,s,'Per-layer transcoders write one block each; a cross-layer latent writes into every later block');
  });

  // 3. section 3: agreement with one block replaced, all replaced, the floor; and the known countries
  draws.push(function(){
    const el=document.getElementById('it12-repsvg');if(!el)return;const W=wOf(el),H=270;
    const cols=['1','2','3','4','5','6','all six','floor','magpie','replaced'];
    const a=axes(W,H,-0.5,cols.length-0.5,0,1,{B:46,yt:[0,0.25,0.5,0.75,1],yl:'share'});let s=a.s;
    const vals=[0,1,2,3,4,5].map(b=>D.rep.single.map(v=>v[b])).concat([D.rep.all,D.rep.floor,D.rep.ck_clean,D.rep.ck_all]);
    vals.forEach((v,i)=>{v.forEach((y,si)=>{s+=dot(a.X(i)-4+si*4,a.Y(y),i<8?C.t:C.emb,4,cols[i]+', seed '+si+': '+f2(y))});
      s+=t(a.X(i),H-a.B+14,cols[i],{a:'middle',fs:10,fill:'var(--mute)'});});
    s+='<line x1="'+(a.X(7.5))+'" x2="'+a.X(7.5)+'" y1="'+a.T+'" y2="'+(H-a.B)+'" stroke="var(--line)" stroke-dasharray="3 3"/>';
    s+=t(a.X(2.5),H-8,'next-token agreement (one block, all, floor)',{a:'middle',fs:10.5,fill:'var(--mute)'})+t(a.X(8.5),H-8,'known country right',{a:'middle',fs:10.5,fill:'var(--mute)'});
    box('it12-repsvg',W,H,s,'Agreement with magpie when MLPs are replaced by transcoders');
  });

  // 4. section 4: one block of the local replacement model, drawn bottom to top
  draws.push(function(){
    const el=document.querySelector('#it12-localfig .it12-svgbox');if(!el)return;const W=wOf(el),H=380;let s=defs;const cx=W/2,bw=Math.min(230,W*0.42);
    const gy=[340,286,232,178,124,70,16];
    s+=bx(cx-bw/2,gy[0],bw,26,'stream in (one position)');
    s+=bx(cx-bw/2,gy[1],bw,26,'LayerNorm 1: divisor frozen','var(--soft)');
    s+=bx(cx-bw/2,gy[2],bw,26,'attention: pattern frozen','var(--soft)');
    s+=bx(cx-bw/2,gy[3],bw,26,'stream + attention output');
    s+=bx(cx-bw/2,gy[4],bw,26,'LayerNorm 2: divisor frozen','var(--soft)');
    const lw=bw*0.62,ew=bw*0.55;
    s+=bx(cx-lw-6,gy[5],lw,26,'active latents','var(--soft)','var(--c2)');
    s+='<rect x="'+(cx+6)+'" y="'+gy[5]+'" width="'+ew+'" height="26" fill="var(--card)" stroke="#8a8f98" stroke-dasharray="4 2"/>'+t(cx+6+ew/2,gy[5]+17,'error node (fixed)',{a:'middle',fs:11.5});
    s+=bx(cx-bw/2,gy[6],bw,26,'stream out');
    for(let k=0;k<4;k++)s+=arrow(cx,gy[k],cx,gy[k+1]+27,'var(--mute)');
    s+=arrow(cx-lw/2-6,gy[4],cx-lw/2-6,gy[5]+27,'var(--mute)');
    s+=arrow(cx-lw/2-6,gy[5],cx-20,gy[6]+27,'var(--mute)')+arrow(cx+6+ew/2,gy[5],cx+20,gy[6]+27,'var(--mute)');
    s+='<path d="M'+(cx+bw/2)+','+(gy[3]+13)+' C'+(cx+bw/2+34)+','+(gy[3]+13)+' '+(cx+bw/2+34)+','+(gy[6]+13)+' '+(cx+bw/2+2)+','+(gy[6]+13)+'" fill="none" stroke="var(--mute)" stroke-width="1.4" marker-end="url(#it12ah)"/>';
    s+=t(cx+bw/2+38,(gy[3]+gy[6])/2+26,'carried on',{fs:10.5,fill:'var(--mute)'});
    box(el.id||(el.id='it12-localsvg'),W,H,s,'One block of the local replacement model');
  });

  // 5. section 5: the worked target's incoming edges
  draws.push(function(){
    const el=document.getElementById('it12-edgesvg');if(!el)return;const W=wOf(el),e=D.edge;const bars=e.bars.concat([{lab:'other edges',k:'rest',v:e.rest},{lab:'constant part',k:'bias',v:e.bias}]);
    const H=60+bars.length*26;let lo=0,hi=0,acc=0;bars.forEach(b=>{acc+=b.v;lo=Math.min(lo,acc);hi=Math.max(hi,acc)});lo=Math.min(lo,0);hi=Math.max(hi,e.pre);
    const L=150,R=36,X=v=>L+(v-lo)/(hi-lo)*(W-L-R);let s='';acc=0;
    bars.forEach((b,i)=>{const y=14+i*26,x1=X(acc),x2=X(acc+b.v);acc+=b.v;
      const col=b.k==='lat'?C.t:b.k==='err'?C.e:b.k==='emb'?C.emb:'var(--mute)';
      s+=rect(Math.min(x1,x2),y,Math.abs(x2-x1),18,col,' rx="3"')+t(L-6,y+13,b.lab,{a:'end',fs:10.5})+(b.v>=0?t(Math.max(x1,x2)+4,y+13,f2(b.v),{fs:10,fill:'var(--mute)'}):t(Math.min(x1,x2)-4,y+13,f2(b.v),{a:'end',fs:10,fill:'var(--mute)'}));});
    s+='<line x1="'+X(e.pre)+'" x2="'+X(e.pre)+'" y1="8" y2="'+(H-30)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+t(X(e.pre),H-14,'pre-activation '+f2(e.pre),{a:'middle',fs:11});
    s+='<line x1="'+X(0)+'" x2="'+X(0)+'" y1="8" y2="'+(H-30)+'" stroke="var(--line)"/>';
    box('it12-edgesvg',W,H,s,'Incoming edges of one latent, adding up to its pre-activation');
  });

  // 6. section 6: influence by block and position, one graph (pruned)
  const heatSel={g:'wade'};
  draws.push(function(){
    const el=document.getElementById('it12-heatsvg');if(!el)return;const W=wOf(el),G=D.heat[heatSel.g];const P=G.tok.length;
    const L=72,T=20,cw=(W-L-10)/P,ch=24,rows=[6,5,4,3,2,1];const H=T+ch*8+70;let s='';
    let mx=0;G.lat.forEach(r=>r.forEach(v=>mx=Math.max(mx,v)));G.err.forEach(r=>r.forEach(v=>mx=Math.max(mx,v)));G.emb.forEach(v=>mx=Math.max(mx,v));
    const op=v=>v<=0?0:Math.min(1,0.08+0.92*Math.sqrt(v/mx));
    rows.forEach((b,ri)=>{const y=T+ri*ch;s+=t(L-6,y+ch/2+4,'block '+b,{a:'end',fs:10.5,fill:'var(--mute)'});
      for(let p=0;p<P;p++){const v=G.lat[b-1][p],ev=G.err[b-1][p],n=G.n[b-1][p];
        s+=rect(L+p*cw+1,y+1,cw-2,ch-2,'var(--soft)');
        if(v>0)s+='<rect x="'+(L+p*cw+1).toFixed(1)+'" y="'+(y+1)+'" width="'+(cw-2).toFixed(1)+'" height="'+(ch-2)+'" fill="'+C.t+'" fill-opacity="'+op(v).toFixed(2)+'"><title>block '+b+', "'+tk(G.tok[p])+'": '+n+' kept latents, influence '+v.toFixed(3)+'; error '+ev.toFixed(3)+'</title></rect>';
        if(ev>0)s+='<rect x="'+(L+p*cw+cw-9).toFixed(1)+'" y="'+(y+3)+'" width="6" height="6" fill="'+C.e+'" fill-opacity="'+op(ev).toFixed(2)+'"/>';}});
    const ye=T+6*ch+4;s+=t(L-6,ye+ch/2+4,'embedding',{a:'end',fs:10.5,fill:'var(--mute)'});
    for(let p=0;p<P;p++){s+=rect(L+p*cw+1,ye+1,cw-2,ch-2,C.emb,' fill-opacity="'+op(G.emb[p]).toFixed(2)+'"');
      s+='<text x="'+(L+p*cw+cw/2+3)+'" y="'+(ye+ch+8)+'" font-size="10.5" fill="var(--ink)" text-anchor="end" transform="rotate(-50 '+(L+p*cw+cw/2+3)+' '+(ye+ch+8)+')">'+tk(G.tok[p])+'</text>';}
    box('it12-heatsvg',W,H,s,'Influence on the answer by block and position, pruned graph');
  });
  const hs=document.getElementById('it12-heatseg');if(hs)RD.seg(hs,m=>{heatSel.g=m;safe(draws[5])();const c=document.getElementById('it12-heatcap');if(c&&D.heat[m])c.innerHTML=D.heat[m].cap});

  // 7. section 7: graph's prediction against the real model, top-10 latents, one dot per latent and prompt
  const valSel={s:'0'};
  draws.push(function(){
    const el=document.getElementById('it12-valsvg');if(!el)return;const W=wOf(el),H=W*0.8;const pts=D.val[valSel.s];
    let m=0;pts.forEach(p=>{m=Math.max(m,Math.abs(p[0]),Math.abs(p[1]))});m=Math.min(m,Math.max(1,D.val_clip));
    const a=axes(W,H,-m,m,-m,m,{L:50,B:40,yt:[-m,-m/2,0,m/2,m].map(v=>+v.toFixed(1)),yl:'real model: change of the answer logit',xl:'graph (live replacement): predicted change'});let s=a.s;
    [-m,-m/2,0,m/2,m].forEach(v=>{s+=t(a.X(v),H-a.B+14,f2(v),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    s+='<line x1="'+a.X(-m)+'" y1="'+a.Y(-m)+'" x2="'+a.X(m)+'" y2="'+a.Y(m)+'" stroke="var(--line)" stroke-dasharray="4 3"/>';
    const cl=v=>Math.max(-m,Math.min(m,v));
    pts.forEach(p=>{s+='<circle cx="'+a.X(cl(p[0])).toFixed(1)+'" cy="'+a.Y(cl(p[1])).toFixed(1)+'" r="2.3" fill="'+(p[2]?C.emb:C.t)+'" fill-opacity=".45"/>'});
    box('it12-valsvg',W,H,s,'Predicted against real change of the answer when one latent is removed');
  });
  const vs=document.getElementById('it12-valseg');if(vs)RD.seg(vs,m=>{valSel.s=m;safe(draws[6])();const c=document.getElementById('it12-valcap');if(c)c.innerHTML=D.val_cap[m]});

  // 8. at scale: Qwen3, kept latents by layer band and position
  draws.push(function(){
    const el=document.getElementById('it12-qsvg');if(!el)return;const W=wOf(el),Q=D.qwen;const P=Q.tok.length,B=Q.bands.length;
    const L=70,T=10,cw=(W-L-10)/P,ch=22,H=T+ch*(B+1)+80;let s='';let mx=0;Q.inf.forEach(r=>r.forEach(v=>mx=Math.max(mx,v)));
    Q.bands.slice().reverse().forEach((bn,ri)=>{const bi=B-1-ri,y=T+ri*ch;s+=t(L-6,y+ch/2+4,bn,{a:'end',fs:10.5,fill:'var(--mute)'});
      for(let p=0;p<P;p++){const v=Q.inf[bi][p];s+=rect(L+p*cw+1,y+1,cw-2,ch-2,'var(--soft)');if(v>0)s+='<rect x="'+(L+p*cw+1).toFixed(1)+'" y="'+(y+1)+'" width="'+(cw-2).toFixed(1)+'" height="'+(ch-2)+'" fill="'+C.t+'" fill-opacity="'+Math.min(1,0.08+0.92*Math.sqrt(v/mx)).toFixed(2)+'"><title>'+bn+', "'+tk(Q.tok[p])+'": '+Q.n[bi][p]+' kept latents, influence '+v.toFixed(3)+'</title></rect>'}});
    const ye=T+B*ch+4;for(let p=0;p<P;p++)s+='<text x="'+(L+p*cw+cw/2+3)+'" y="'+(ye+8)+'" font-size="10.5" fill="var(--ink)" text-anchor="end" transform="rotate(-50 '+(L+p*cw+cw/2+3)+' '+(ye+8)+')">'+tk(Q.tok[p])+'</text>';
    box('it12-qsvg',W,H,s,'Qwen3-0.6B: kept latents by layer band and position');
  });

  const all=()=>draws.forEach(f=>safe(f)());
  RD.onRender(all);RD.onResize(all);
})();
