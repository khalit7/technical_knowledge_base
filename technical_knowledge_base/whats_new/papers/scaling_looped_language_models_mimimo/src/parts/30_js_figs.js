// ---- The paper tab's figures. Every number comes from window.PAPER.tables (mk_tables.py, Tables E.1 to E.3) or PAPER.rc
// (recompute.py); anything chosen for teaching (which experts a router picks) is called illustrative in the caption.
// Fig. 1 lpHero (five execution orders, static), Fig. 2 lpLay (one layer in two passes, RD.anim), Fig. 3 lpScore (end of SFT,
// a widget), Fig. 4 lpCross (training against validation over SFT, RD.anim), Fig. 5 lpRuns (three runs, a widget), Fig. 6 lpTok (tokens).
(function(){
if(!window.PAPER||!window.RD)return;
const C={};PAPER.rc.checks.forEach(c=>C[c.id]=c);const V=id=>C[id].ours;
const T={};PAPER.tables.forEach(t=>T[t.key]=t);
const ser=(key,m)=>{const r=T[key].rows.find(r=>r.cells[0]===m);return r?r.v.slice(1):null};
const S=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+(l||'')+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
const tx=(x,y,t,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' fill="'+(o.c||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+t+'</text>'};
const rc=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.r==null?1.5:o.r)+'" fill="'+f+'"'+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1)+'"':'')+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
const pl=(pts,c,o)=>{o=o||{};return '<polyline points="'+pts.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const dot=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+c+'"'+(o.cls?' class="'+o.cls+'"':'')+(o.s?' stroke="'+o.s+'"':'')+'/>'};
const W=el=>{const w=el&&el.clientWidth;return w&&w>60?Math.floor(w):Math.max(280,Math.min(620,(document.documentElement.clientWidth||900)-60))};
const seg=(id,f)=>{const el=document.getElementById(id);if(!el)return;el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{el.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});f(b.dataset.m)}))};
const f3=v=>(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(3);
const MC={'Vanilla':'var(--mute)','Layer loop':'var(--c6)','Model loop':'var(--c5)','Expert-tied loop':'var(--c2)','Upcycling':'var(--c4)','18-layer model':'var(--c4)'};
// push end labels apart vertically
function spread(items,gap,lo,hi){items.sort((a,b)=>a.y-b.y);for(let i=1;i<items.length;i++)if(items[i].y<items[i-1].y+gap)items[i].y=items[i-1].y+gap;
  const over=items.length?items[items.length-1].y-hi:0;if(over>0)items.forEach(it=>it.y-=over);for(let i=items.length-2;i>=0;i--)if(items[i].y>items[i+1].y-gap)items[i].y=items[i+1].y-gap;items.forEach(it=>{if(it.y<lo)it.y=lo});return items}

// ---------------- Fig. 1: five execution orders, static ----------------
(function(){
  const el=document.getElementById('lpHeroSvg');if(!el)return;
  const P={base:708.9,et:708.9+5.26,up:708.9+271.0};
  // a cell: 'o' outside the block, 'b' block first run, 't' tied rerun, 'u' untied copy, 'e' expert-tied (half t, half u)
  const out=n=>Array(n).fill('o'),blk=c=>Array(22).fill(c);
  const R=[
    {n:'Vanilla',d:'47 layer runs, +0 parameters',cells:[...out(2),...blk('b'),...out(23)],p:P.base,pl:'708.9B'},
    {n:'Layer loop',d:'69 runs (2, 2, 3, 3, ...), +0',cells:[...out(2),...[].concat(...blk('b').map(()=>['b','t'])),...out(23)],p:P.base,pl:'708.9B'},
    {n:'Model loop',d:'69 runs, the block twice, +0',cells:[...out(2),...blk('b'),...blk('t'),...out(23)],p:P.base,pl:'708.9B'},
    {n:'Expert-tied loop (MiMiMo)',d:'69 runs, experts tied, +5.26B (0.74%)',cells:[...out(2),...blk('b'),...blk('e'),...out(23)],p:P.et,pl:'714.2B',hl:1},
    {n:'Depth upcycling',d:'69 runs, nothing tied, +271.0B (38.2%)',cells:[...out(2),...blk('b'),...blk('u'),...out(23)],p:P.up,pl:'979.9B'}];
  function draw(){
    const w=W(el),nar=w<480,pad=4,cw=(w-pad*2)/69,ch=nar?12:15;let b='',y=0;
    const col={o:'var(--dim)',b:'var(--c1)',t:'var(--c2)',u:'var(--c4)'};
    R.forEach((r,i)=>{
      y+=16;b+=tx(pad,y,r.n,{fs:nar?12:13,w:600,c:r.hl?'var(--c2)':'var(--ink)'});if(!nar)b+=tx(w-pad,y,r.d,{fs:11.5,a:'end',c:'var(--mute)'});
      if(nar){y+=15;b+=tx(pad,y,r.d,{fs:11,c:'var(--mute)'})}
      y+=5;
      r.cells.forEach((c,j)=>{const x=pad+j*cw,g=Math.max(.6,cw*.14);
        if(c==='e'){b+=rc(x,y,cw-g,ch/2-.5,col.t,{r:1});b+=rc(x,y+ch/2+.5,cw-g,ch/2-.5,col.u,{r:1})}
        else b+=rc(x,y,cw-g,ch,col[c],{r:1})});
      if(i===0){b+=tx(pad+2*cw,y+ch+12,'block: layers 2 to 23',{fs:11,c:'var(--mute)'})}
      y+=ch+(i===0?16:4);
      const bw=(w-pad*2-60)*r.p/P.up;b+=rc(pad,y+2,bw,6,r.p>P.base+100?'var(--c4)':r.p>P.base?'var(--c2)':'var(--mute)',{op:.55,r:2});b+=tx(pad+bw+5,y+9,r.pl,{fs:11,c:'var(--mute)'});
      y+=14;});
    el.innerHTML=S(w,y+4,b,'Five models as rows of layer executions, coloured by which weights run; bars of total parameters to scale');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// ---------------- Fig. 2: one layer of the block in two passes ----------------
(function(){
  const el=document.getElementById('lpLaySvg'),cap=document.getElementById('lpLayCap');if(!el)return;
  const CAP=['Pass 1: the pretrained layer, its router picks 8 of 384.','Pass 2: its own attention and router, the same experts.','To scale: 12.08B of tied experts, 0.24B copied per pass.','Upcycling copies the experts too: +265.8B.'];
  // illustrative picks, fixed so the figure is the same on every load
  const P1=[7,52,101,140,199,255,301,350],P2=[19,52,118,166,230,255,287,371];
  function grid(x0,y0,gw,k,ghost){let b='';const cols=48,c=gw/cols,g=Math.max(.8,c*.15);
    for(let i=0;i<384;i++){const x=x0+(i%cols)*c,y=y0+Math.floor(i/cols)*c;
      if(ghost){b+=rc(x,y,c-g,c-g,'none',{s:'var(--c4)',sw:.6,da:'1.5 1.5',op:k>=3?.9:.35});continue}
      const a=P1.includes(i)&&k!==1,bb=P2.includes(i)&&k>=1;
      b+=rc(x,y,c-g,c-g,(a&&bb)?'var(--c3)':a?'var(--c1)':bb?'var(--c4)':'var(--c2)',{op:(a||bb)?1:k===2?.85:.32,cls:(bb&&k===1)?'rd-new':''})}
    return {b,h:8*c}}
  function draw(k){
    const w=W(el),nar=w<430,pad=4;let b='',y=0;
    const bw=(w-pad*2-10)/2,bh=nar?44:40;
    [[0,'Pass 1','var(--c1)'],[1,'Pass 2','var(--c4)']].forEach(([i,n,c])=>{const x=pad+i*(bw+10),act=(i===0&&k===0)||(i===1&&k===1)||k>=2;
      b+=rc(x,y,bw,bh,'var(--soft)',{s:c,sw:act?2:1,op:act?1:.4,r:6});
      b+=tx(x+8,y+16,n+(nar?'':': its own copy'),{fs:12.5,w:600,c,op:act?1:.4});
      b+=tx(x+8,y+33,nar?'attention, router, shared':'attention, router, shared expert, norms',{fs:11.5,c:'var(--mute)',op:act?1:.4})});
    y+=bh+18;
    b+=tx(pad,y,nar?'384 routed experts, shared by both passes':'The layer\'s 384 routed experts, one set of weights for both passes',{fs:nar?11.5:12.5,w:600,c:'var(--c2)'});y+=6;
    const g1=grid(pad,y,w-pad*2,k,false);b+=g1.b;y+=g1.h+18;
    // scale bars
    const full=w-pad*2-(nar?0:150);
    b+=tx(pad,y,'Parameters in one looped layer, to scale',{fs:nar?11.5:12.5,w:600,op:k>=2?1:.3});y+=6;
    const per=V('p_rest_layer')/1000,ex=V('p_exp_layer');
    b+=rc(pad,y,full*ex/(ex+per*2),12,'var(--c2)',{op:k>=2?.85:.15});
    b+=rc(pad+full*ex/(ex+per*2)+1,y,Math.max(2,full*per/(ex+per*2)),12,'var(--c1)',{op:k>=2?1:.15});
    b+=rc(pad+full*(ex+per)/(ex+per*2)+2,y,Math.max(2,full*per/(ex+per*2)),12,'var(--c4)',{op:k>=2?1:.15});
    if(!nar&&k>=2)b+=tx(pad+full+8,y+10,'12.08B + 2 × 0.24B',{fs:11.5,c:'var(--mute)'});
    y+=14;if(nar&&k>=2){y+=12;b+=tx(pad,y,'12.08B experts + 2 × 0.24B per pass',{fs:11,c:'var(--mute)'})}
    y+=20;
    b+=tx(pad,y,k>=3?(nar?'Upcycling: a second grid, +265.8B in all':'Upcycling: a second grid in every looped layer, +265.8B in all'):'Upcycling\'s second copy (not in the loop)',{fs:nar?11.5:12.5,w:600,c:'var(--c4)',op:k>=3?1:.35});y+=6;
    const g2=grid(pad,y,w-pad*2,k,true);b+=g2.b;y+=g2.h+4;
    el.innerHTML=S(w,y,b,'One looped layer: two per-pass copies of attention and router around one grid of 384 experts');
    cap.innerHTML='<b>Step '+(k+1)+' of 4.</b> '+CAP[k];
  }
  const an=RD.anim({card:'lpLay',ctl:'lpLayCtl',n:4,draw,list:'sx-lay',label:'Step of Fig. 2',ms:4200});
  RD.onResize(()=>an.redraw());
})();

// ---------------- Fig. 3: the five models at a checkpoint of the SFT run ----------------
(function(){
  const el=document.getElementById('lpScoreSvg'),cap=document.getElementById('lpScoreCap');if(!el)return;
  let m='val',ci=4;
  const MOD=['Vanilla','Layer loop','Model loop','Expert-tied loop','Upcycling'];
  const LAB={val:'Validation loss (lower is better)',held:'Held-out loss (lower is better)',train:'Training loss (lower fits the training data closer)',deepswe:'DeepSWE pass rate (%)',autob:'AutomationBench pass rate (%)',internal:'Internal benchmark pass rate (%)'};
  const NR={deepswe:339,autob:600,internal:600};
  function draw(){
    const w=W(el),nar=w<430,lw=nar?92:128,pad=4,rh=nar?30:32,x0=lw,x1=w-(nar?52:64);
    const vals=MOD.map(n=>ser('sft_'+m,n)[ci]);
    const pr=m in NR,have=vals.filter(v=>v!=null);
    let lo,hi;if(pr){lo=0;hi=Math.max(...have)*1.15}else{const a=Math.min(...have),z=Math.max(...have),p=(z-a)*.25||.01;lo=a-p;hi=z+p}
    const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let b='',top=6;
    // gridlines
    const step=pr?10:(hi-lo>0.06?0.02:0.01);for(let t=Math.ceil(lo/step)*step;t<=hi+1e-9;t+=step){const x=X(t);b+=ln(x,top,x,top+MOD.length*rh,'var(--line)');b+=tx(x,top+MOD.length*rh+14,pr?t.toFixed(0):t.toFixed(2),{fs:11,a:'middle',c:'var(--mute)'})}
    MOD.forEach((n,i)=>{const y=top+i*rh+rh/2,v=vals[i],c=MC[n];
      b+=tx(lw-8,y+4,nar?n.replace('Expert-tied loop','Expert-tied').replace('Upcycling','Upcycling'):n,{fs:12,a:'end',c:n==='Expert-tied loop'?'var(--c2)':'var(--ink)',w:n==='Expert-tied loop'?600:400});
      if(v==null){b+=tx(x0+6,y+4,'not run at this checkpoint',{fs:11.5,c:'var(--mute)'});return}
      if(pr){b+=rc(x0,y-7,X(v)-x0,14,c,{op:.8,r:3});const p=v/100,se=100*Math.sqrt(p*(1-p)/NR[m]);b+=ln(X(v-se),y,X(v+se),y,'var(--ink)',{sw:1.3});b+=ln(X(v-se),y-4,X(v-se),y+4,'var(--ink)');b+=ln(X(v+se),y-4,X(v+se),y+4,'var(--ink)')}
      else{b+=ln(x0,y,X(v),y,'var(--line)',{sw:1});b+=dot(X(v),y,6,c)}
      b+=tx(Math.max(X(v+(pr?100*Math.sqrt(v/100*(1-v/100)/NR[m]):0)),X(v))+10,y+4,pr?v.toFixed(1):v.toFixed(3),{fs:12,w:600,c})});
    el.innerHTML=S(w,top+MOD.length*rh+20,b,LAB[m]);
    const tok=ci===4?'87B':'67B';
    cap.textContent=LAB[m]+' after '+tok+' tokens: '+MOD.map((n,i)=>n+' '+(vals[i]==null?'not run':pr?vals[i].toFixed(1)+'%':vals[i].toFixed(3))).join(', ')+'.';
  }
  seg('lpScoreM',x=>{m=x;draw()});seg('lpScoreC',x=>{ci=+x;draw()});
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// ---------------- Fig. 4: training against validation over the SFT run ----------------
(function(){
  const el=document.getElementById('lpCrossSvg'),cap=document.getElementById('lpCrossCap');if(!el)return;
  const X=[27,40,54,67,87],L=[['Training','cross_tr','var(--c5)'],['Validation','cross_val','var(--c1)'],['Held-out','cross_held','var(--c6)']];
  const CAP=['27B: the loop is lower on all three.','40B: the training lead nearly gone.','54B: training loss has crossed above.','67B: the curves move apart.','87B: +0.014 training, −0.072 validation.'];
  function draw(k){
    const w=W(el),nar=w<430,pl0=nar?44:50,pr=nar?74:124,pt=10,h=nar?200:230,pb=30;
    const xs=v=>pl0+(w-pl0-pr)*(v-25)/(90-25),ys=v=>pt+(h-pt-pb)*(0.02-v)/(0.02+0.08);let b='';
    [0.02,0,-0.02,-0.04,-0.06,-0.08].forEach(t=>{b+=ln(pl0,ys(t),w-pr,ys(t),t===0?'var(--mute)':'var(--line)',{sw:t===0?1.4:1});b+=tx(pl0-6,ys(t)+4,t===0?'0':(t>0?'+':'−')+Math.abs(t).toFixed(2),{fs:11,a:'end',c:'var(--mute)'})});
    X.forEach((t,i)=>{b+=tx(xs(t),h-pb+16,t+'B',{fs:11,a:'middle',c:i<=k?'var(--ink)':'var(--mute)'})});
    b+=tx(pl0+4,ys(0)-6,'vanilla model',{fs:11,c:'var(--mute)'});
    if(k>=2){b+=ln(xs(46),pt,xs(46),h-pb,'var(--c5)',{da:'3 3',op:.7});b+=tx(xs(46)+4,pt+12,nar?'≈46B':'crosses ≈46B',{fs:11,c:'var(--c5)'})}
    const ends=[];
    L.forEach(([n,id,c])=>{const v=V(id),pts=X.map((t,i)=>[xs(t),ys(v[i])]);
      b+=pl(pts,c,{sw:1,da:'2 3',op:.35});
      b+=pl(pts.slice(0,k+1),c,{sw:2.4});
      pts.slice(0,k+1).forEach((p,i)=>b+=dot(p[0],p[1],i===k?4.5:3,c,{cls:i===k?'rd-new':''}));
      ends.push({y:pts[k][1]+4,t:n+(nar?'':' '+f3(v[k])),c,x:pts[k][0]})});
    spread(ends,14,pt+10,h-pb-2).forEach(e=>b+=tx(Math.max(e.x+8,w-pr+6),e.y,e.t,{fs:11.5,c:e.c,w:600}));
    el.innerHTML=S(w,h,b,'Expert-tied loop minus vanilla in training, validation and held-out loss over the SFT run');
    cap.innerHTML='<b>Step '+(k+1)+' of 5.</b> '+CAP[k]+(nar?' Training '+f3(V('cross_tr')[k])+', validation '+f3(V('cross_val')[k])+', held-out '+f3(V('cross_held')[k])+'.':'');
  }
  const an=RD.anim({card:'lpCross',ctl:'lpCrossCtl',n:5,draw,list:'sx-cross',label:'Checkpoint of Fig. 4',ms:4200});
  RD.onResize(()=>an.redraw());
})();

// ---------------- Fig. 5: three runs, each model minus vanilla ----------------
(function(){
  const el=document.getElementById('lpRunsSvg'),cap=document.getElementById('lpRunsCap');if(!el)return;
  let run='cpt',met='val';
  const XS={sft:[27,40,54,67,87],cpt:[27,54,81,107,134,162],scratch:[27,54,81,107,134,162]};
  const MODS={sft:['Upcycling','Expert-tied loop','Model loop','Layer loop'],cpt:['Upcycling','Expert-tied loop','Model loop','Layer loop'],scratch:['18-layer model','Expert-tied loop','Model loop','Layer loop']};
  const NM={train:'training loss',val:'validation loss',held:'held-out loss'};
  function draw(){
    const w=W(el),nar=w<430,x=XS[run],key=run+'_'+met,base=ser(key,'Vanilla');
    const D=MODS[run].map(n=>({n,c:MC[n],v:ser(key,n).map((y,i)=>y==null||base[i]==null?null:y-base[i])}));
    const all=[0];D.forEach(d=>d.v.forEach(v=>v!=null&&all.push(v)));let lo=Math.min(...all),hi=Math.max(...all);const p=(hi-lo)*.08;lo-=p;hi+=p;
    const pl0=nar?42:52,pr=nar?112:150,pt=10,h=nar?210:240,pb=30;
    const xs=v=>pl0+(w-pl0-pr)*(v-x[0])/(x[x.length-1]-x[0]),ys=v=>pt+(h-pt-pb)*(hi-v)/(hi-lo);let b='';
    const st=(hi-lo)>0.2?0.05:(hi-lo)>0.08?0.02:0.01;
    for(let t=Math.ceil(lo/st)*st;t<=hi+1e-9;t+=st){const tt=Math.abs(t)<1e-9?0:t;b+=ln(pl0,ys(tt),w-pr,ys(tt),tt===0?'var(--mute)':'var(--line)',{sw:tt===0?1.4:1});b+=tx(pl0-6,ys(tt)+4,tt===0?'0':(tt>0?'+':'−')+Math.abs(tt).toFixed(2),{fs:11,a:'end',c:'var(--mute)'})}
    x.forEach((t,i)=>{if(!nar||i%2===0||i===x.length-1)b+=tx(xs(t),h-pb+16,t+'B',{fs:11,a:'middle',c:'var(--mute)'})});
    b+=tx(pl0+4,ys(0)-6,'vanilla model',{fs:11,c:'var(--mute)'});
    const ends=[];
    D.forEach(d=>{const pts=[];d.v.forEach((v,i)=>{if(v!=null)pts.push([xs(x[i]),ys(v)])});
      b+=pl(pts,d.c,{sw:d.n==='Expert-tied loop'?3:1.8,da:d.n==='Layer loop'?'5 3':''});pts.forEach(q=>b+=dot(q[0],q[1],2.6,d.c));
      const lv=d.v.filter(v=>v!=null).slice(-1)[0],lp=pts[pts.length-1];
      ends.push({y:lp[1]+4,t:(nar?d.n.replace(' loop','').replace('-layer model','-layer'):d.n)+' '+f3(lv),c:d.c,x:lp[0]})});
    spread(ends,14,pt+10,h-pb-2).forEach(e=>b+=tx(w-pr+6,e.y,e.t,{fs:11,c:e.c,w:600}));
    el.innerHTML=S(w,h,b,'Each model minus the vanilla model over training');
    const u=run==='scratch'?'18-layer model':'Upcycling',uv=D[0].v.filter(v=>v!=null).slice(-1)[0],ev=D[1].v.filter(v=>v!=null).slice(-1)[0];
    cap.textContent=({sft:'SFT run, 700B, 87B tokens',cpt:'Continued pretraining, 24.1B, 162B tokens',scratch:'From scratch, 24.1B, 162B tokens'})[run]+', '+NM[met]+(met==='val'&&run!=='sft'?' on the repeated sources':'')+' minus the vanilla model\'s. At the end: expert-tied loop '+f3(ev)+', '+u.toLowerCase()+' '+f3(uv)+'.'+(run==='sft'?' The layer loop stops at 67B.':'');
  }
  seg('lpRunsR',v=>{run=v;draw()});seg('lpRunsM',v=>{met=v;draw()});
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// ---------------- Fig. 6: tokens, requests and layer executions per rollout ----------------
(function(){
  const el=document.getElementById('lpTok'),sv=document.getElementById('lpTokSvg'),cap=document.getElementById('lpTokCap');if(!el)return;
  let m='tok';const B=['DeepSWE','AutomationBench','Internal'];
  const DAT={tok:[[122,83],[8.8,7.8],[77,49]],both:[[104,70],[8.0,6.8],[54,34]],req:[[185,123],null,[103,66]]};
  const ex=V('exec_roll');
  function draw(){
    const w=W(sv),nar=w<430,pad=4,lw=nar?0:120,bh=14,x0=pad+lw,x1=w-(nar?96:110);let b='',y=0;
    B.forEach((n,i)=>{
      y+=14;b+=tx(pad,y,n,{fs:12.5,w:600});y+=6;
      let rows;
      if(m==='exec')rows=[['Vanilla',1,'1.00 (basis)'],['Loop',ex[i],ex[i].toFixed(2)+'×']];
      else{const d=DAT[m][i];if(!d){b+=tx(pad,y+12,'not reported for this benchmark',{fs:11.5,c:'var(--mute)'});y+=20;return}
        const u=m==='req'?'':'K';rows=[['Vanilla',d[0],d[0]+u],['Loop',d[1],d[1]+u+' ('+(d[1]>=d[0]?'+':'−')+Math.round(Math.abs(100*(1-d[1]/d[0])))+'%)']]}
      const mx=m==='exec'?1.35:Math.max(rows[0][1],rows[1][1]);
      rows.forEach(([k,v,l],j)=>{const c=j?'var(--c2)':'var(--mute)';
        if(!nar)b+=tx(x0-8,y+bh-3,k==='Loop'?'Expert-tied loop':'Vanilla',{fs:11.5,a:'end',c});
        const bw=(x1-x0)*v/mx;b+=rc(x0,y,bw,bh,c,{op:.8,r:3});b+=tx(x0+bw+6,y+bh-3,(nar?(j?'loop ':'vanilla '):'')+l,{fs:11.5,c,w:600});y+=bh+4});
      if(m==='exec'){const xr=x0+(x1-x0)/1.35;b+=ln(xr,y-2*(bh+4)-2,xr,y,'var(--ink)',{da:'2 2',op:.6})}
      y+=8});
    sv.innerHTML=S(w,y,b,'Vanilla model against the loop, per benchmark');
    cap.textContent=({tok:'Tokens generated per rollout, reasoning included, averaged over all rollouts.',req:'Model requests per rollout.',both:'Tokens per passing rollout on the tasks both models solve (47, 170 and 98 tasks).',exec:'Layer executions per rollout relative to the vanilla model: the loop\'s token ratio times 69/47 (calculated): DeepSWE '+ex[0].toFixed(2)+', AutomationBench '+ex[1].toFixed(2)+', internal '+ex[2].toFixed(2)+'. The dashed line is the vanilla model\'s level.'})[m];
  }
  seg('lpTokM',v=>{m=v;draw()});
  RD.onRender(draw);RD.onResize(draw);draw();
})();
})();
