// ---- Reading figures of lesson 6. Data: window.IT6D (22_js_it6_data.js, written by src/l6/make_l6_data.py). ----
(function(){
  if(!window.RD||!window.IT6D)return;
  const D=IT6D,t=RD.t;
  const f2=x=>(x==null||isNaN(x))?'':(Math.abs(x)<0.005?'0':x.toFixed(2).replace('-','\u2212'));
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-8));
  const sv=(el,cls,def)=>{const g=el.querySelector('.'+cls);if(!g)return def;const b=g.querySelector('button.on');return b?b.dataset.m:def};
  const safe=f=>()=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}};
  const draws=[];
  function box(el,ttl,W,H,body,lab){el.querySelector('.it6-svgbox').innerHTML=(ttl?'<p class="it6-ttl">'+ttl+'</p>':'')+RD.svg(W,H,body,lab)}
  // axes helper: returns {X,Y,s} for a plot area
  function axes(W,H,x0,x1,y0,y1,o){
    const L=o.L||46,R=o.R||14,T=o.T||14,B=o.B||34;
    const X=v=>L+(v-x0)/(x1-x0)*(W-L-R),Y=v=>H-B-(v-y0)/(y1-y0)*(H-T-B);let s='';
    (o.yt||[]).forEach(v=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)" stroke-width="1"/>'+t(L-5,Y(v)+4,o.yf?o.yf(v):f2(v),{a:'end',fs:10.5,fill:'var(--mute)'})});
    (o.xt||[]).forEach(v=>{s+=t(X(v),H-B+14,o.xf?o.xf(v):String(v),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    if(o.xl)s+=t((L+W-R)/2,H-4,o.xl,{a:'middle',fs:11,fill:'var(--mute)'});
    if(o.yl)s+='<text x="12" y="'+((T+H-B)/2)+'" font-size="11" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 12 '+((T+H-B)/2)+')">'+o.yl+'</text>';
    return {X,Y,s,L,R,T,B};
  }
  const nice=(lo,hi,n)=>{const span=hi-lo||1,st=Math.pow(10,Math.floor(Math.log10(span/n))),m=[1,2,2.5,5,10].map(k=>k*st).find(k=>span/k<=n)||st*10;const a=[];for(let v=Math.ceil(lo/m)*m;v<=hi+1e-9;v+=m)a.push(+v.toFixed(6));return a};

  // 1. the path of one patch (sections 1 and 3): .it6-curvefig with node and seed buttons
  document.querySelectorAll('.it6-curvefig').forEach(el=>{
    el.querySelectorAll('.it6-seg').forEach(g=>RD.seg(g,safe(f)));
    function f(){
      const node=sv(el,'sg-node','top head'),sd=+sv(el,'sg-seed','0');let al,cu,atp,ttl;
      const sg=el.querySelector('.sg-seed');
      if(node==='wired 1.1'){const w=D.wired11;al=w.alphas;cu=w.curve;atp=w.atp;ttl='Wired model, head 1.1 (no seeds)';if(sg)sg.style.visibility='hidden'}
      else{const c=D.seeds[sd].curves[node];al=D.alphas;cu=c.curve;atp=c.atp;ttl=c.label.split(' at ')[0]+(c.pos!=null?' at "'+RD.esc(D.tok[c.pos].trim()||D.tok[c.pos])+'"':'')+(node.indexOf('LN')>=0?', LayerNorm held':'')+', seed '+sd;if(sg)sg.style.visibility=''}
      const W=wOf(el),H=250,ex=cu[cu.length-1];
      const lo=Math.min(0,...cu,atp),hi=Math.max(0,...cu,atp),yt=nice(lo,hi,5);
      const A=axes(W,H,0,1,Math.min(lo,yt[0]),Math.max(hi,yt[yt.length-1]),{yt,xt:[0,0.25,0.5,0.75,1],xl:'\u03b1: how far the part has moved, corrupted (0) to clean (1)',yl:'change in M (nats)',T:30});
      let s=A.s;
      s+='<polyline fill="none" stroke="var(--acc)" stroke-width="2.4" points="'+al.map((a,i)=>A.X(a)+','+A.Y(cu[i])).join(' ')+'"/>';
      s+='<line x1="'+A.X(0)+'" y1="'+A.Y(0)+'" x2="'+A.X(1)+'" y2="'+A.Y(atp)+'" stroke="var(--c2)" stroke-width="2" stroke-dasharray="6 4"/>';
      s+='<circle cx="'+A.X(1)+'" cy="'+A.Y(ex)+'" r="5" fill="var(--acc)"/><circle cx="'+A.X(1)+'" cy="'+A.Y(atp)+'" r="5" fill="var(--card)" stroke="var(--c2)" stroke-width="2"/>';
      const lab=(v,c,txt,dy)=>t(A.X(1)-8,A.Y(v)+dy,txt,{a:'end',fs:11.5,fill:c,w:600});
      const apart=Math.abs(A.Y(ex)-A.Y(atp))>16,up=ex>=atp;
      s+=lab(ex,'var(--acc)','real patch '+f2(ex),apart?(up?-8:16):-8)+lab(atp,'var(--c2)','estimate '+f2(atp),apart?(up?16:-8):22);
      box(el,ttl,W,H,s,'Curve of the change in M along the path of one patch, with the straight-line estimate')}
    draws.push(safe(f));
  });

  // 2. estimate against real patch, every part (section 2)
  const sc=document.getElementById('it6-scat');
  if(sc){sc.querySelectorAll('.it6-seg').forEach(g=>RD.seg(g,safe(f)));
    function f(){
      const view=sv(sc,'sg-view','page'),sd=+sv(sc,'sg-seed','0'),dir=sv(sc,'sg-dir','denoise');const M=D.seeds[sd][view][dir];
      const pts=[];M.z_ex.forEach((B,b)=>B.forEach((P,p)=>P.forEach((v,h)=>pts.push([v,M.z_es[b][p][h],0]))));
      M.m_ex.forEach((B,b)=>B.forEach((v,p)=>pts.push([v,M.m_es[b][p],1])));
      const all=pts.flatMap(q=>[q[0],q[1]]),lo=Math.min(-0.1,...all),hi=Math.max(0.3,...all),tk=nice(lo,hi,5);
      const a0=Math.min(lo,tk[0]),a1=Math.max(hi,tk[tk.length-1]),W=wOf(sc),H=Math.min(W,380);
      const A=axes(W,H,a0,a1,a0,a1,{yt:tk,xt:tk,xf:f2,xl:'real patch (share of the logit difference)',yl:'estimate (share)'});
      let s=A.s+'<line x1="'+A.X(a0)+'" y1="'+A.Y(a0)+'" x2="'+A.X(a1)+'" y2="'+A.Y(a1)+'" stroke="var(--mute)" stroke-dasharray="4 4"/>';
      pts.forEach(q=>{s+='<circle cx="'+A.X(q[0]).toFixed(1)+'" cy="'+A.Y(q[1]).toFixed(1)+'" r="'+(q[2]?4:3)+'" fill="'+(q[2]?'var(--c2)':'var(--acc)')+'" fill-opacity=".55"/>'});
      s+=t(A.L+8,A.T+12,'correlation '+f2(M.r),{fs:12,w:600});
      s+='<circle cx="'+(W-150)+'" cy="'+(H-A.B-30)+'" r="4" fill="var(--acc)"/>'+t(W-142,H-A.B-26,'head output',{fs:11})+'<circle cx="'+(W-150)+'" cy="'+(H-A.B-14)+'" r="4" fill="var(--c2)"/>'+t(W-142,H-A.B-10,'feed-forward output',{fs:11});
      box(sc,(view==='page'?'The pair Wade and Madge':'Mean over pairs')+', seed '+sd+', '+(dir==='denoise'?'denoising':'noising'),W,H,s,'Scatter of estimate against real patch for every part')}
    draws.push(safe(f));}

  // 3. integrated gradients, stepped (section 5): the wired model's head 1.1
  const ig=document.getElementById('it6-igcard');
  if(ig){const w=D.wired11,ex=w.exact,S=[1,5,20,50,300];const vals=[null,w.ig.ig1,w.ig.ig5,w.ig.ig20,w.ig.ig50];
    let cur=0;
    function draw(i){cur=i;const W=wOf(ig),H=330;const lo=Math.min(0,...w.curve),hi=Math.max(...w.curve,ex),yt=nice(lo,hi,4);
      const A=axes(W,180,0,1,lo,Math.max(hi,yt[yt.length-1]),{yt,xt:[0,0.5,1],B:26,T:26,yl:'M change'});
      let s=A.s+'<polyline fill="none" stroke="var(--acc)" stroke-width="2.4" points="'+w.alphas.map((a,k)=>A.X(a)+','+A.Y(w.curve[k])).join(' ')+'"/>';
      s+=t(A.X(1)-4,A.Y(ex)-8,'real patch '+f2(ex),{a:'end',fs:11,fill:'var(--acc)',w:600});
      if(i>0){const n=i===4?50:S[i-1];for(let k=0;k<n;k++){const a=k/n,x=A.X(a);s+='<line class="rd-new" x1="'+x+'" x2="'+x+'" y1="'+A.Y(lo)+'" y2="'+(A.Y(lo)-10)+'" stroke="var(--c2)" stroke-width="'+(n>20?1:2)+'"/>'}
        s+=t(A.X(0)+4,A.T+10,(i===4?'S = 50 (and 300)':'S = '+S[i-1])+': slopes read at the ticks',{fs:11,fill:'var(--c2)'})}
      // bottom: the sum so far against the real patch
      const y0=200,bh=20,mx=Math.max(ex,...vals.filter(v=>v!=null))*1.05,bx=v=>A.L+v/mx*(W-A.L-14);
      s+=t(A.L,y0-4,'sum of slope \u00d7 piece length',{fs:11,fill:'var(--mute)'});
      const rows=[['S = 1',w.ig.ig1,1],['S = 5',w.ig.ig5,2],['S = 20',w.ig.ig20,3],['S = 50',w.ig.ig50,4],['S = 300',w.ig.ig300,4]];
      rows.forEach((r,k)=>{const y=y0+6+k*(bh+4),on=i>=r[2];s+=t(A.L-6,y+bh/2+4,r[0],{a:'end',fs:11,fill:on?'var(--ink)':'var(--dim)'});
        if(on)s+='<rect class="'+(i===r[2]?'rd-new':'')+'" x="'+A.L+'" y="'+y+'" width="'+Math.max(1,bx(r[1])-A.L)+'" height="'+bh+'" rx="3" fill="var(--c2)" fill-opacity=".75"/>'+t(bx(r[1])+4>W-60?bx(r[1])-4:bx(r[1])+4,y+bh/2+4,f2(r[1]),{a:bx(r[1])+4>W-60?'end':'start',fs:11,fill:bx(r[1])+4>W-60?'#fff':'var(--ink)',w:600})});
      s+='<line x1="'+bx(ex)+'" x2="'+bx(ex)+'" y1="'+(y0+2)+'" y2="'+(y0+6+5*(bh+4))+'" stroke="var(--acc)" stroke-width="2" stroke-dasharray="4 3"/>';
      box(ig,'',W,H,s,'Integrated gradients on the wired model head 1.1, step by step')}
    const an=RD.anim({card:'it6-igcard',ctl:'it6-igctl',n:5,draw,list:'it6-igsteps',label:'Step of integrated gradients'});
    draws.push(()=>an.redraw());}

  // 4. completeness gap against steps (section 6)
  const gp=document.getElementById('it6-gapfig');
  if(gp){function f(){const W=wOf(gp),H=250,S=[1,5,20,50,300],lx=v=>Math.log10(v),ly=v=>Math.log10(Math.max(v,1e-4));
      const A=axes(W,H,0,lx(300),-4,ly(2),{yt:[-4,-3,-2,-1,0],yf:v=>(Math.pow(10,v)*100).toString().replace(/(\.\d*?)0+$/,'$1')+'%',xt:S.map(lx),xf:v=>String(Math.round(Math.pow(10,v))),xl:'steps S (log scale)',yl:'gap / whole change'});
      let s=A.s;const cols=['var(--acc)','var(--c2)','var(--c3)'];
      D.seeds.forEach((sd,k)=>['partner','zero'].forEach(b=>{const g=sd.gap[b];s+='<polyline fill="none" stroke="'+cols[k]+'" stroke-width="2" '+(b==='zero'?'stroke-dasharray="5 4"':'')+' points="'+S.map(n=>A.X(lx(n))+','+A.Y(ly(g[String(n)]))).join(' ')+'"/>';
        S.forEach(n=>{s+='<circle cx="'+A.X(lx(n))+'" cy="'+A.Y(ly(g[String(n)]))+'" r="3" fill="'+cols[k]+'"/>'})}));
      D.seeds.forEach((sd,k)=>{s+='<line x1="'+(W-110)+'" x2="'+(W-90)+'" y1="'+(A.T+8+k*15)+'" y2="'+(A.T+8+k*15)+'" stroke="'+cols[k]+'" stroke-width="2"/>'+t(W-86,A.T+12+k*15,'seed '+k,{fs:11})});
      box(gp,'Do the attributions add up?',W,H,s,'Gap between the sum of attributions and the whole change, against steps')}
    draws.push(safe(f));}

  // 5. token attributions under three baselines (section 7)
  const bf=document.getElementById('it6-basefig');
  if(bf){bf.querySelectorAll('.it6-seg').forEach(g=>RD.seg(g,safe(f)));
    function f(){const b=sv(bf,'sg-base','partner'),sd=+sv(bf,'sg-seed','0'),G=D.seeds[sd].ig[b],v=G.attr,W=wOf(bf),H=260;
      const lo=Math.min(0,...v),hi=Math.max(0.5,...v),yt=nice(lo,hi,5);
      const A=axes(W,H,0,v.length,Math.min(lo,yt[0]),Math.max(hi,yt[yt.length-1]),{yt,B:48,T:32,yl:'attribution (nats)'});
      let s=A.s;const bw=(A.X(1)-A.X(0))*0.7;
      v.forEach((x,i)=>{const xc=A.X(i+0.5),y1=A.Y(Math.max(0,x)),y2=A.Y(Math.min(0,x)),nm=i>=1&&i<=5;
        s+='<rect x="'+(xc-bw/2)+'" y="'+y1+'" width="'+bw+'" height="'+Math.max(0.5,y2-y1)+'" rx="2" fill="'+(nm?'var(--acc)':'var(--c2)')+'" fill-opacity="'+(x<0?.45:.8)+'"/>';
        const lx=xc,ly=H-A.B+12;s+='<text x="'+lx+'" y="'+ly+'" font-size="10.5" text-anchor="end" transform="rotate(-40 '+lx+' '+ly+')">'+RD.esc(D.tok[i])+'</text>'});
      s+='<line x1="'+A.L+'" x2="'+(W-A.R)+'" y1="'+A.Y(0)+'" y2="'+A.Y(0)+'" stroke="var(--ink)" stroke-width="1"/>';
      const sum=v.reduce((a,c)=>a+c,0);
      s+=t(A.L+6,14,'M(Wade) \u2212 M(baseline) = '+f2(G.tot)+'; the bars add to '+f2(sum),{fs:11.5,w:600});
      const nmB={partner:"Madge's name",zeroname:'zero at the name',zero:'zero everywhere'}[b];
      box(bf,'Baseline: '+nmB+', seed '+sd,W,H,s,'Integrated gradients on each token for one baseline')}
    draws.push(safe(f));}

  RD.onRender(()=>draws.forEach(d=>d()));
  RD.onResize(()=>draws.forEach(d=>d()));
  draws.forEach(d=>d());
})();
