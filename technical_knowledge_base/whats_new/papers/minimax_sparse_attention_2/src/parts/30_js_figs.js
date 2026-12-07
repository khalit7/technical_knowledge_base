// ---- The paper tab's figures. Every number comes from window.PAPER.rc (recompute.py) or PAPER.tables (mk_tables.py);
// anything invented for teaching is drawn in a muted colour and called illustrative in the caption under its card.
// Fig. 1 msTok (one token, MSA against MSA2, RD.anim, two step lists), Fig. 2 msRoof (the two roofline ratios, a widget),
// Fig. 3 msScore (block scoring), Fig. 4 msPre (Table 6), Fig. 5 msPool (window pooling), Fig. 6 msLook (decode timeline),
// Fig. 7 msKer (Figure 13 and the same ratios per token).
(function(){
if(!window.PAPER||!window.RD)return;
const C={};PAPER.rc.checks.forEach(c=>C[c.id]=c);const V=id=>C[id].ours;
const T={};PAPER.tables.forEach(t=>T[t.key]=t);
const S=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+(l||'')+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
const tx=(x,y,t,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' fill="'+(o.c||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+t+'</text>'};
const rc=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.r==null?2:o.r)+'" fill="'+f+'"'+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1)+'"':'')+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.mk?' marker-end="url(#'+o.mk+')"':'')+'/>'};
const W=el=>{const w=el&&el.clientWidth;return w&&w>60?Math.floor(w):Math.max(280,Math.min(620,(document.documentElement.clientWidth||900)-60))};
const seg=(id,f)=>{const el=document.getElementById(id);if(!el)return;el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{el.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});f(b.dataset.m)}))};
const MK='<defs><marker id="msAr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--c4)"/></marker></defs>';
const fmt=(v,d)=>v.toLocaleString('en-GB',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
// a small deterministic generator, so illustrative values are the same on every load
function rnd(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}

// ---------------- Fig. 1: one decoded token through one layer ----------------
(function(){
  const el=document.getElementById('msTokSvg'),cap=document.getElementById('msTokCap');if(!el)return;
  let mode='msa2';
  const D={msa2:{cache:V('main_msa2'),idx:V('idx_msa2'),tot:288,lanes:1,blocks:128,bsz:16,flops:V('fwd_msa2'),read:V('idx_read_msa2'),bytes:V('m4_main_bytes'),gib:V('m4_main_1m'),heads:128},
          msa:{cache:V('main_msa'),idx:128,tot:1152,lanes:4,blocks:16,bsz:128,flops:V('fwd_msa'),read:V('idx_read_msa'),bytes:120,gib:V('m3_main_1m'),heads:64}};
  const CAP={msa2:['Write one shared vector.','The blocks were scored two layers back.','128 fine blocks, one selection for the layer.','The history can live off the GPU.','More FLOPs, far fewer bytes.'],
    msa:['Write keys and values for four heads.','Score every token, in this layer.','Four groups, four different reads.','The cache has to stay in HBM.','The workload MSA2 is measured against.']};
  function draw(k){
    const w=W(el),nar=w<430,d=D[mode],o=D[mode==='msa2'?'msa':'msa2'];
    const pad=6;let b=MK;
    // row A: cached numbers, one square = 32
    const sq=Math.max(7,Math.min(nar?11:14,(w-pad*2-60)/18)),gap=3,per=nar?9:12;
    const nS=d.tot/32,nO=o.tot/32;
    b+=tx(pad,14,'Cached by this token, in this layer',{fs:nar?11.5:12.5,w:600});
    const y0=22;
    for(let i=0;i<Math.max(nS,nO);i++){const r=Math.floor(i/per),c=i%per,x=pad+c*(sq+gap),y=y0+r*(sq+gap);
      if(i<nO)b+=rc(x,y,sq,sq,'none',{s:'var(--dim)',da:'2 2'});
      if(i<nS)b+=rc(x,y,sq,sq,i<d.cache/32?'var(--c6)':'var(--c4)',{op:k>=0?1:0,cls:'rd-new'})}
    const rows=Math.ceil(Math.max(nS,nO)/per),ha=y0+rows*(sq+gap)+4;
    const lx=pad+per*(sq+gap)+8;
    if(!nar){b+=tx(lx,y0+11,fmt(d.tot)+' numbers',{fs:12,w:600,c:'var(--c6)'});
      b+=tx(lx,y0+27,'one square = 32; dashed: '+(mode==='msa2'?'M3’s 1,152':'MSA2’s 288'),{fs:11.5,c:'var(--mute)'});
      b+=tx(lx,y0+43,fmt(d.bytes,1)+' KiB per token over all layers',{fs:11.5,c:'var(--mute)'})}
    else{b+=tx(pad,ha+12,fmt(d.tot)+' numbers (square = 32); dashed: the other design',{fs:11.5,c:'var(--c6)',w:600})}
    const yb=(nar?ha+22:Math.max(ha,y0+52))+10;
    // row B: index keys scanned
    b+=tx(pad,yb,'Index keys scanned for this token, at a 1M context',{fs:nar?11.5:12.5,w:600,op:k>=1?1:.25});
    const bw=w-pad*2,bh=14;
    b+=rc(pad,yb+6,bw,bh,'var(--soft)',{s:'var(--line)'});
    if(k>=1){const fr=d.read/V('idx_read_msa');b+=rc(pad,yb+6,bw*fr,bh,'var(--c4)',{op:.75,cls:'rd-new'});
      const wide=fr>.55,lab=fmt(d.read,1)+'M numbers'+(nar?'':', '+(mode==='msa2'?'16 heads on pooled keys, two layers back':'4 heads on every token, in this layer'));
      b+=tx(pad+bw*fr+(wide?-8:8),yb+17,lab,{fs:11.5,c:wide?'var(--card)':'var(--mute)',a:wide?'end':'start'})}
    // row C: selection lanes
    const yc=yb+40;
    b+=tx(pad,yc,'Blocks read, 2,048 tokens either way',{fs:nar?11.5:12.5,w:600,op:k>=2?1:.25});
    const lh=nar?11:13,lg=4,nb=nar?32:48,cw=(w-pad*2)/nb;
    const pick=rnd(7);
    for(let L=0;L<d.lanes;L++){const y=yc+8+L*(lh+lg);
      b+=rc(pad,y,w-pad*2,lh,'var(--soft)',{s:'var(--line)'});
      if(k>=2){const sel=[];for(let i=0;i<nb;i++)if(pick()<(mode==='msa2'?.20:.12)||i===nb-1)sel.push(i);
        sel.forEach(i=>{b+=rc(pad+i*cw+.5,y,Math.max(1.6,cw*(mode==='msa2'?.5:1)-1),lh,'var(--c1)',{op:.9,cls:'rd-new'})})}
      }
    const yd=yc+8+d.lanes*(lh+lg)+6;
    b+=tx(pad,yd+4,k>=2?(mode==='msa2'?'128 blocks of 16 tokens, one selection for the layer':'16 blocks of 128 tokens, a different set per group'):'',{fs:11.5,c:'var(--mute)'});
    // row D: where it lives, and the attention cost
    const ye=yd+18;
    if(k<3)b+=rc(pad,ye,w-pad*2,22,'none',{s:'var(--line)',da:'3 3'});
    if(k>=3){const bx=w-pad*2;b+=rc(pad,ye,bx,22,mode==='msa2'?'var(--acc2)':'var(--soft)',{s:'var(--line)',cls:'rd-new'});
      b+=tx(pad+8,ye+15,mode==='msa2'?(nar?'In host memory or SSD, 4 KiB a block':'History in host memory or SSD, 4 KiB a block, fetched during layers n−2 and n−1'):(nar?'Must stay in HBM: both are on this path':'History must stay in HBM: scoring and fetching are on this layer’s path'),{fs:nar?11:12})}
    if(k>=4){b+=tx(pad,ye+40,'Attention here: '+(d.flops/1e6).toFixed(1)+'M FLOPs for this token',{fs:nar?11.5:12.5,w:600,c:'var(--c2)',cls:'rd-new'});
      b+=tx(pad,ye+56,mode==='msa2'?'3.5× MSA’s, on a quarter of the cached bytes':'the reference the other design is measured against',{fs:11.5,c:'var(--mute)'})}
    return S(w,ye+70,b,'One decoded token through one attention layer')}
  function render(k){el.innerHTML=draw(k);cap.textContent=CAP[mode][k]}
  const an=RD.anim({card:'msTok',ctl:'msTokCtl',n:5,list:'sx-tok-msa2',ms:4200,label:'Step of one token through a layer',draw:render});
  seg('msTokM',m=>{mode=m;
    document.getElementById('sx-tok-msa2').hidden=m!=='msa2';document.getElementById('sx-tok-msa').hidden=m==='msa2';
    an.reset(5,'sx-tok-'+m)});
  RD.onResize(()=>an.redraw());
})();

// ---------------- Fig. 2: the two roofline ratios ----------------
(function(){
  const el=document.getElementById('msRoofSvg'),out=document.getElementById('msRoofOut');if(!el)return;
  const G=document.getElementById('msRoofG'),Gv=document.getElementById('msRoofGv'),Dh=document.getElementById('msRoofD'),Sh=document.getElementById('msRoofS'),Rf=document.getElementById('msRoofR');
  const PRE={msa:[4,128,false,false],mqa:[7,128,false,false],shared:[7,128,true,false],msa2:[7,256,true,true]};
  const g=()=>2**(+G.value),dh=()=>+Dh.value,dv=()=>Rf.checked?Math.max(32,dh()-64):dh();
  const io=(bytes)=>2*g()*(dh()+dv())/((Sh.checked?dh():dh()+dv())*bytes);
  const cache=()=>(Sh.checked?1:2)*dh(),pad2=6;
  function chart(){
    const w=W(el),nar=w<430,h=nar?184:194,pl=nar?34:44,pr=12,pt=36,pb=36;let b='';
    const xs=[1,2,4,8,16,32,64,128],lo=.5,hi=512,L=Math.log2(hi/lo);
    const X=v=>pl+(w-pl-pr)*(Math.log2(v))/7,Y=v=>pt+(h-pt-pb)*(1-Math.log2(Math.max(lo,Math.min(hi,v))/lo)/L);
    [1,4,16,64,256].forEach(v=>{b+=ln(pl,Y(v),w-pr,Y(v),'var(--line)');b+=tx(pl-5,Y(v)+4,String(v),{fs:11,a:'end',c:'var(--mute)'})});
    xs.forEach(v=>{if(nar&&![1,8,64,128].includes(v))return;b+=tx(X(v),h-19,String(v),{fs:11,a:'middle',c:'var(--mute)'})});
    b+=tx((pl+w-pr)/2,h-4,'query heads per KV head (G), log scale',{fs:11,a:'middle',c:'var(--mute)'});
    b+=tx(pad2,12,'FLOPs per byte of selected KV, BF16 (log scale)',{fs:11.5,c:'var(--mute)'});
    // two curves at the current head width: separate and shared, in BF16
    [[false,'var(--mute)','separate K and V'],[true,'var(--c1)','one shared vector']].forEach(([sh,col,lab],i)=>{
      const pts=xs.map(v=>[X(v),Y(2*v*(dh()+dv())/((sh?dh():dh()+dv())*2))]);
      b+='<polyline points="'+pts.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="1.8"/>';
      b+=rc(pad2+i*(nar?150:170),20,9,9,col,{r:1})+tx(pad2+13+i*(nar?150:170),28,lab,{fs:11,c:'var(--mute)'})});
    const cy=Y(io(2)),cx=X(g());b+='<circle cx="'+cx.toFixed(1)+'" cy="'+cy.toFixed(1)+'" r="5" fill="var(--c2)"/>';
    b+=tx(Math.max(pl,Math.min(w-pr,cx+(cx>w*.6?-9:9))),cy+4,'this setting',{fs:11,a:cx>w*.6?'end':'start',c:'var(--c2)'});
    return S(w,h,b,'Arithmetic intensity against group size')}
  function show(){
    Gv.textContent=g();
    el.innerHTML=chart();
    const st=(k,v,d)=>'<div class="stat"><div class="k">'+k+'</div><div class="v">'+v+'</div><div class="d">'+d+'</div></div>';
    out.innerHTML=st('Arithmetic intensity, BF16',fmt(io(2),0),'FLOPs per byte of selected KV')
      +st('Arithmetic intensity, FP8',fmt(io(1),0),'the precision M4 serves in')
      +st('FLOPs per exponential',fmt(2*(dh()+dv())),'2(d<sub>h</sub> + d<sub>v</sub>), Eq. 22')
      +st('Cached per token, per layer',fmt(cache())+' numbers',(cache()/1024).toFixed(2)+' KiB in FP8')}
  [G,Dh,Sh,Rf].forEach(x=>x.addEventListener('input',show));
  [Dh,Sh,Rf].forEach(x=>x.addEventListener('change',show));
  seg('msRoofP',m=>{const p=PRE[m];G.value=p[0];Dh.value=String(p[1]);Sh.checked=p[2];Rf.checked=p[3];show()});
  RD.onRender(show);RD.onResize(show);show();
})();

// ---------------- Fig. 3: scoring one block ----------------
(function(){
  const el=document.getElementById('msScoreSvg'),cap=document.getElementById('msScoreCap');if(!el)return;
  const r=rnd(11),LG=[];for(let i=0;i<16;i++){LG.push([0,1,2,3].map(()=>Math.round((r()*6-2.2)*10)/10))}
  LG[9][2]=5.8;LG[3][0]=4.9;              // one clear winner and a runner-up, illustrative
  const LS=[];for(let i=0;i<16;i++)LS.push(Math.round((2+r()*1.2)*100)/100);
  const t3=T.t3.rows.find(x=>x.cells[0]==='All');
  const CAP=['16 heads, 4 pooled keys, 64 dot products.','The largest raw logit is the block’s score.','The swaps happen at the cut, not at the top.','One shared normaliser keeps the heads comparable.'];
  function draw(k){
    const w=W(el),nar=w<430,h=nar?252:238,pad=6;let b='';
    if(k<=1){
      const cols=4,rowsN=16,lab=nar?30:56,cw=Math.min(nar?44:62,(w-pad*2-lab-(nar?40:72))/cols),ch=Math.min(10,(h-92)/rowsN);
      const x0=pad+lab,y0=34;
      b+=tx(pad,20,'16 index heads × 4 pooled keys of one block',{fs:nar?11.5:12.5,w:600});
      let best=[0,0,-99];
      for(let i=0;i<rowsN;i++)for(let j=0;j<cols;j++)if(LG[i][j]>best[2])best=[i,j,LG[i][j]];
      for(let i=0;i<rowsN;i++){
        if(i%4===0)b+=tx(x0-6,y0+i*ch+ch-1,nar?'h'+(i+1):'head '+(i+1),{fs:11,a:'end',c:'var(--mute)'});
        for(let j=0;j<cols;j++){const v=LG[i][j],on=k>=1&&i===best[0]&&j===best[1];
          b+=rc(x0+j*cw,y0+i*ch,cw-2,ch-1.5,on?'var(--c2)':'var(--c4)',{op:on?1:.12+Math.max(0,v+2.2)/9*.6,cls:on?'rd-new':''})}}
      b+=tx(x0,y0+rowsN*ch+16,'pooled key 1 to 4; darker is a higher raw logit (illustrative)',{fs:11,c:'var(--mute)'});
      if(k>=1){b+=tx(x0+cols*cw+8,y0+best[0]*ch+ch,'max = '+best[2].toFixed(1),{fs:12,w:600,c:'var(--c2)'});
        b+=tx(pad,y0+rowsN*ch+36,'the block’s score: one number, no exp() anywhere',{fs:11.5,c:'var(--c2)',w:600})}
    } else if(k===2){
      b+=tx(pad,20,'Blocks that change when the normalisers are dropped',{fs:nar?11.5:12.5,w:600});
      const bars=[['ranks 1 to 32',t3.v[4]],['all 128 blocks',t3.v[3]],['ranks 97 to 128',t3.v[5]]];
      const x0=pad+(nar?96:118),bw=w-x0-pad-34,bh=26,y0=44;
      bars.forEach(([lab,v],i)=>{const y=y0+i*(bh+14);
        b+=rc(x0,y,bw,bh,'var(--soft)',{s:'var(--line)'});
        b+=rc(x0,y,bw*v/50,bh,i===2?'var(--c2)':'var(--c1)',{op:.85,cls:'rd-new'});
        b+=tx(x0-8,y+bh/2+4,lab,{fs:nar?11:12,a:'end'});
        b+=tx(x0+bw*v/50+6,y+bh/2+4,v.toFixed(2)+'%',{fs:12,w:600})});
      b+=tx(pad,y0+3*(bh+14)+10,'and the attention mass recalled falls only from 90.68% to 90.40%',{fs:11.5,c:'var(--mute)'});
      b+=tx(pad,y0+3*(bh+14)+28,'Table 3, all 68 layers, 128K prompts, 128 blocks per query',{fs:11.5,c:'var(--mute)'});
    } else {
      b+=tx(pad,20,'Per-head normalisers, and the one the loss uses',{fs:nar?11.5:12.5,w:600});
      const x0=pad,bw=(w-pad*2)/16,y0=40,bh=86;
      const mean=Math.log(LS.reduce((a,v)=>a+Math.exp(v),0)/16);
      LS.forEach((v,i)=>{const hgt=bh*(v-1.6)/2.2;
        b+=rc(x0+i*bw+1,y0+bh-hgt,bw-2,hgt,'var(--c4)',{op:.5});});
      b+=ln(x0,y0+bh-bh*(mean-1.6)/2.2,w-pad,y0+bh-bh*(mean-1.6)/2.2,'var(--c2)',{sw:2,cls:'rd-new'});
      b+=tx(w-pad,y0+bh-bh*(mean-1.6)/2.2-6,'shared L̄',{fs:12,a:'end',c:'var(--c2)',w:600});
      b+=tx(pad,y0+bh+16,'16 heads, illustrative normalisers',{fs:11.5,c:'var(--mute)'});
      b+=tx(pad,y0+bh+36,'Adding a constant to a head’s logits shifts its normaliser and',{fs:11.5});
      b+=tx(pad,y0+bh+52,'leaves its softmax alone, so nothing else holds the scales together.',{fs:11.5});
    }
    return S(w,h,b,'Scoring one block')}
  const an=RD.anim({card:'msScore',ctl:'msScoreCtl',n:4,list:'sx-score',ms:4400,label:'Step of block scoring',draw:k=>{el.innerHTML=draw(k);cap.textContent=CAP[k]}});
  RD.onResize(()=>an.redraw());
})();

// ---------------- Fig. 4: the indexer's share of prefill (Table 6) ----------------
(function(){
  const el=document.getElementById('msPreSvg');if(!el)return;let mode='raw';
  const R=T.t6.rows;
  function draw(){
    const w=W(el),nar=w<430,h=nar?204:208,pad=6,pl=pad+(nar?26:34),pb=40,pt=nar?36:26;let b='';
    const div=mode==='comp'?4:1,max=420;
    const bw=(w-pl-pad)/R.length;
    b+=tx(pad,16,'One 16K-token prefill chunk, by history length (ms)',{fs:nar?11.5:12.5,w:600});
    [0,100,200,300,400].forEach(v=>{const y=pt+(h-pt-pb)*(1-v/max);b+=ln(pl,y,w-pad,y,'var(--line)');b+=tx(pl-4,y+4,String(v),{fs:11,a:'end',c:'var(--mute)'})});
    R.forEach((r,i)=>{const idx=r.v[1]/div,rest=r.v[2]-r.v[1],x=pl+i*bw+bw*.16,bwd=bw*.68;
      const Y=v=>pt+(h-pt-pb)*(1-v/max);
      b+=rc(x,Y(rest),bwd,(h-pt-pb)*rest/max,'var(--dim)',{s:'var(--line)',op:.6});
      b+=rc(x,Y(rest+idx),bwd,(h-pt-pb)*idx/max,'var(--c4)',{op:.85});
      b+=tx(x+bwd/2,Y(rest+idx)-5,(100*idx/(idx+rest)).toFixed(1)+'%',{fs:11,a:'middle',c:'var(--c4)',w:600});
      b+=tx(x+bwd/2,h-24,r.cells[0],{fs:11,a:'middle',c:'var(--mute)'})});
    b+=tx(pad,h-6,'purple: the indexer'+(mode==='comp'?' at a quarter of its measured time (projected)':'')+'; grey: everything else, flat at 138.0 ms',{fs:11.5,c:'var(--mute)'});
    return S(w,h,b,'Indexer share of prefill by history length')}
  const show=()=>{el.innerHTML=draw()};
  seg('msPreM',m=>{mode=m;show()});RD.onRender(show);RD.onResize(show);show();
})();

// ---------------- Fig. 5: pooling four keys into one ----------------
(function(){
  const el=document.getElementById('msPoolSvg'),cap=document.getElementById('msPoolCap');if(!el)return;
  const LOG=[0.4,-0.6,3.4,-0.2];                     // illustrative window: one salient key
  const sm=(a,t)=>{const m=Math.max(...a),e=a.map(v=>Math.exp((v-m)/(t||1))),s=e.reduce((x,y)=>x+y,0);return e.map(v=>v/s)};
  const CAP=['Four keys in, one cached key out.','Equal weights: the salient key is diluted.','A learnable probe keeps the peak.','On a real prompt: the window boundary moves the score.'];
  function draw(k){
    const w=W(el),nar=w<430,h=nar?240:224,pad=6;let b=MK;
    if(k<=2){
      const cw=Math.min(nar?62:78,(w-pad*2-40)/4),x0=pad+8,y0=40,bh=56;
      b+=tx(pad,20,'One window: four index keys and their logits',{fs:nar?11.5:12.5,w:600});
      const wts=k===1?[.25,.25,.25,.25]:k===2?sm(LOG,.9):null,sc=bh/5,zy=y0+3.6*sc;
      b+=ln(pad,zy,w-pad,zy,'var(--line)');b+=tx(w-pad,zy-3,'logit 0',{fs:11,a:'end',c:'var(--mute)'});
      LOG.forEach((v,i)=>{const x=x0+i*cw,hgt=Math.abs(v)*sc;
        b+=rc(x,v>0?zy-hgt:zy,cw-10,hgt,i===2?'var(--c2)':'var(--c4)',{op:i===2?.9:.45});
        b+=tx(x+(cw-10)/2,y0+bh+14,v.toFixed(1),{fs:11.5,a:'middle',c:'var(--mute)'});
        if(wts){const ww=(cw-10)*wts[i];
          b+=rc(x,y0+bh+24,cw-10,12,'var(--soft)',{s:'var(--line)'});
          b+=rc(x,y0+bh+24,ww,12,'var(--c1)',{op:.85,cls:'rd-new'});
          b+=tx(x+(cw-10)/2,y0+bh+48,(100*wts[i]).toFixed(0)+'%',{fs:11.5,a:'middle',c:'var(--c1)',w:600})}});
      b+=tx(pad,y0+bh+(wts?70:40),k===0?'cached: 4 keys → 1 pooled key':(k===1?'pooled logit = mean = '+(LOG.reduce((a,v)=>a+v,0)/4).toFixed(2)+', against a true maximum of 3.4':'pooled logit = '+LOG.reduce((a,v,i)=>a+v*sm(LOG,.9)[i],0).toFixed(2)+', near the maximum of 3.4'),{fs:12,w:600,c:k===1?'var(--bad)':'var(--c2)'});
      if(k===0){const y=y0+bh+56;b+=rc(pad,y,w-pad*2,20,'var(--acc2)',{s:'var(--line)'});
        b+=tx(pad+8,y+14,nar?'4× less index cache, 4× fewer matmuls':'4× less index cache, 4× fewer scoring matmuls, same block granularity',{fs:nar?11:12})}
      if(k===1)b+=tx(pad,y0+bh+90,'Appendix E: averaging underestimates a window by D(u ‖ p), which is largest when the window is peaked.',{fs:11.5,c:'var(--mute)'});
      if(k===2)b+=tx(pad,y0+bh+90,'Training-free, this already matches the uncompressed indexer on all eight RULER-24K tasks (Table 7).',{fs:11.5,c:'var(--mute)'});
    } else {
      b+=tx(pad,20,'Pooled score of the window holding the target key, by its position',{fs:nar?11:12.5,w:600});
      const x0=pad+(nar?16:24),bw=(w-x0-pad)/4,y0=46,bh=96,mx=.75;
      const bands=[[.603,.660],[.603,.660],[.249,.310],[.249,.310]];
      bands.forEach((bd,i)=>{const x=x0+i*bw+bw*.18,ww=bw*.64;
        const yT=y0+bh*(1-bd[1]/mx),yB=y0+bh*(1-bd[0]/mx);
        b+=rc(x,yT,ww,Math.max(3,yB-yT),i<2?'var(--c1)':'var(--bad)',{op:.8});
        b+=rc(x,yB,ww,y0+bh-yB,i<2?'var(--c1)':'var(--bad)',{op:.3});
        b+=tx(x+ww/2,yT-6,bd[0].toFixed(3)+' to '+bd[1].toFixed(3),{fs:nar?11:11.5,a:'middle',c:i<2?'var(--c1)':'var(--bad)'});
        b+=tx(x+ww/2,y0+bh+16,'position '+(i+1),{fs:11,a:'middle',c:'var(--mute)'})});
      b+=ln(x0,y0+bh,w-pad,y0+bh,'var(--line)');
      b+=tx(pad,y0+bh+38,'Layer 12, head 1, one prompt (Figure 28). Over a whole 128K benchmark the',{fs:11.5});
      b+=tx(pad,y0+bh+54,'same four-token period takes single-token-key retrieval from 97.2% to 68.2%.',{fs:11.5});
    }
    return S(w,h,b,'Pooling four index keys into one')}
  const an=RD.anim({card:'msPool',ctl:'msPoolCtl',n:4,list:'sx-pool',ms:4400,label:'Step of key pooling',draw:k=>{el.innerHTML=draw(k);cap.textContent=CAP[k]}});
  RD.onResize(()=>an.redraw());
})();

// ---------------- Fig. 6: the decode timeline ----------------
(function(){
  const el=document.getElementById('msLookSvg'),cap=document.getElementById('msLookCap');if(!el)return;let mode='naive';
  const CAP={naive:['Score first, with the stream idle.','Only then can the fetch start.','Attention waits: that gap is the exposed latency.','Which is why the cache stays in HBM.'],
    look:['Index early, beside layer n−2’s MoE block.','Fetch under two MoE blocks and one attention block.','Attention starts on time.','The cost: the selection comes from an older state.']};
  function draw(k){
    const w=W(el),nar=w<430,h=nar?212:198,pad=6,lx=nar?46:76,bw=w-pad-lx-4;let b=MK;
    const lanes=['Main','Aux','Copy'],lh=nar?26:30,y0=44;
    b+=tx(pad,20,mode==='naive'?'No lookahead: layer n, one decoded token':'2-layer lookahead: layers n−2, n−1, n',{fs:nar?11.5:12.5,w:600});
    lanes.forEach((L,i)=>{const y=y0+i*(lh+8);
      b+=tx(lx-6,y+lh/2+4,nar?L:(L==='Main'?'Main stream':L==='Aux'?'Aux stream':'Copy engine'),{fs:11,a:'end',c:'var(--mute)'});
      b+=rc(lx,y,bw,lh,'var(--soft)',{s:'var(--line)',op:.5})});
    const Y=i=>y0+i*(lh+8),box=(i,a,bWid,col,lab,on,cls)=>{let s=rc(lx+bw*a,Y(i)+2,bw*bWid,lh-4,col,{op:on?.9:.12,cls:on?cls||'rd-new':''});
      if(on&&bw*bWid>(nar?30:40))s+=tx(lx+bw*(a+bWid/2),Y(i)+lh/2+4,lab,{fs:nar?11:11.5,a:'middle',c:'var(--ink)'});return s};
    if(mode==='naive'){
      b+=box(0,0,.18,'var(--c4)','Idx n',k>=0);
      b+=box(2,.18,.46,'var(--c1)','KV transfer n',k>=1);
      b+=box(0,.64,.2,'var(--c2)','Attn n',k>=2);
      b+=box(0,.84,.16,'var(--c6)','MoE n',k>=2);
      if(k>=2){b+=ln(lx+bw*.18,Y(0)+lh+16,lx+bw*.64,Y(0)+lh+16,'var(--bad)',{sw:2,mk:'msAr'});
        b+=tx(lx+bw*.41,Y(0)+lh+10,'exposed latency',{fs:11.5,a:'middle',c:'var(--bad)',w:600})}
      if(k>=3){b+=rc(pad,h-30,w-pad*2,22,'var(--soft)',{s:'var(--line)',cls:'rd-new'});
        b+=tx(pad+8,h-15,'so the cache stays in HBM, and HBM capacity caps the decode batch',{fs:nar?11:12})}
    } else {
      [[0,.33],[0.33,.33],[.66,.34]].forEach(([a,wd],j)=>{if(!nar)b+=tx(lx+bw*(a+wd/2),38,'layer n'+(j===0?'−2':j===1?'−1':''),{fs:11,a:'middle',c:'var(--mute)'});
        b+=box(0,a+.01,wd*.42,'var(--c2)','Attn',k>=0||j>0);
        b+=box(0,a+.01+wd*.44,wd*.54,'var(--c6)','MoE',k>=0)});
      b+=box(1,.18,.13,'var(--c4)','Idx n',k>=0);
      b+=box(2,.31,.42,'var(--c1)','KV transfer n',k>=1);
      if(k>=1){b+=ln(lx+bw*.31,Y(2)-5,lx+bw*.73,Y(2)-5,'var(--c1)',{sw:1.6,da:'4 3'});
        b+=tx(lx+bw*.52,Y(2)-9,nar?'cover':'two MoE blocks and one attention block of cover',{fs:11,a:'middle',c:'var(--c1)'})}
      if(k>=2){b+=ln(lx+bw*.73,Y(0)-2,lx+bw*.73,Y(2)+lh,'var(--c3)',{sw:1.6});
        if(!nar)b+=tx(lx+bw*.73-6,Y(0)+lh+13,'attention starts on time',{fs:11.5,a:'end',c:'var(--c3)',w:600})}
      if(k>=3){b+=rc(pad,h-30,w-pad*2,22,'var(--acc2)',{s:'var(--line)',cls:'rd-new'});
        b+=tx(pad+8,h-15,'the history can now live in host memory or on SSD',{fs:nar?11:12})}
    }
    return S(w,h,b,'Decoding timeline of one layer')}
  const an=RD.anim({card:'msLook',ctl:'msLookCtl',n:4,list:'sx-look-naive',ms:4200,label:'Step of the decode timeline',draw:k=>{el.innerHTML=draw(k);cap.textContent=CAP[mode][k]}});
  seg('msLookM',m=>{mode=m;
    document.getElementById('sx-look-naive').hidden=m!=='naive';document.getElementById('sx-look-look').hidden=m==='naive';
    an.reset(4,'sx-look-'+m)});
  RD.onResize(()=>an.redraw());
})();

// ---------------- Fig. 7: the kernel numbers ----------------
(function(){
  const el=document.getElementById('msKerSvg');if(!el)return;let mode='pub';
  const F=T.f13,M=['QSA','GLM DSA','V4-Pro CSA','MSA','MSA2'],COL=['var(--c5)','var(--c4)','var(--c1)','var(--mute)','var(--c2)'];
  const TIME=[['BF16 training, forward','time_fwd'],['BF16 training, backward','time_bwd'],['FP8 inference, prefill','time_pre'],['FP8 inference, decode','time_dec']];
  function draw(){
    const w=W(el),nar=w<430,pad=6,pl=pad+(nar?22:30),pt=nar?40:30,pb=34;let b='';
    if(mode==='pub'){
      const h=nar?236:214,max=8.5,gw=(w-pl-pad)/4,bwd=gw*.84/5;
      [0,2,4,6,8].forEach(v=>{const y=pt+(h-pt-pb)*(1-v/max);b+=ln(pl,y,w-pad,y,'var(--line)');b+=tx(pl-4,y+4,v+'×',{fs:11,a:'end',c:'var(--mute)'})});
      F.rows.forEach((r,gi)=>{const x0=pl+gi*gw+gw*.08;
        r.v.slice(1).forEach((v,j)=>{const y=pt+(h-pt-pb)*(1-v/max);
          b+=rc(x0+j*bwd,y,bwd-1.5,(h-pt-pb)*v/max,COL[j],{op:j===4?.95:.7});
          if(j===4||j===3)b+=tx(x0+j*bwd+bwd/2,y-4,v.toFixed(j===3?0:2)+'×',{fs:11,a:'middle',c:COL[j],w:600})});
        const lab=r.cells[0].split(', ');
        b+=tx(x0+gw*.42,h-20,lab[1]||lab[0],{fs:11,a:'middle'});
        b+=tx(x0+gw*.42,h-7,lab[1]?lab[0].replace(' training','').replace(' inference',''):'',{fs:11,a:'middle',c:'var(--mute)'})});
      M.forEach((m,i)=>{const perRow=nar?3:5,r=Math.floor(i/perRow),c=i%perRow,x=pad+c*((w-pad*2)/perRow);
        b+=rc(x,8+r*15,9,9,COL[i],{op:i===4?.95:.7});b+=tx(x+13,16+r*15,m,{fs:11,c:'var(--mute)'})});
      return S(w,h,b,'Sparse attention kernel TFLOP/s relative to MSA')}
    const h=nar?226:206,max=8.5,gw=(w-pl-pad)/4,bwd=gw*.3;
    [0,2,4,6,8].forEach(v=>{const y=pt+(h-pt-pb)*(1-v/max);b+=ln(pl,y,w-pad,y,'var(--line)');b+=tx(pl-4,y+4,v+'×',{fs:11,a:'end',c:'var(--mute)'})});
    b+=ln(pl,pt+(h-pt-pb)*(1-1/max),w-pad,pt+(h-pt-pb)*(1-1/max),'var(--ink)',{sw:1,da:'4 3'});
    TIME.forEach(([lab,id],gi)=>{const x0=pl+gi*gw+gw*.12,pub=F.rows[gi].v[5],t=V(id);
      [[pub,'var(--c2)','TFLOP/s'],[t,'var(--c4)','time per token']].forEach(([v,col],j)=>{const y=pt+(h-pt-pb)*(1-v/max);
        b+=rc(x0+j*bwd*1.2,y,bwd,(h-pt-pb)*v/max,col,{op:.85});
        b+=tx(x0+j*bwd*1.2+bwd/2,y-4,v.toFixed(2)+'×',{fs:11,a:'middle',c:col,w:600})});
      const p=lab.split(', ');
      b+=tx(x0+bwd*1.1,h-20,p[1],{fs:11,a:'middle'});b+=tx(x0+bwd*1.1,h-7,p[0].replace(' training','').replace(' inference',''),{fs:11,a:'middle',c:'var(--mute)'})});
    b+=rc(pad,8,9,9,'var(--c2)',{op:.85});b+=tx(pad+13,16,'TFLOP/s, MSA = 1×',{fs:11,c:'var(--mute)'});
    b+=rc(pad+(nar?0:150),nar?23:8,9,9,'var(--c4)',{op:.85});b+=tx(pad+(nar?13:163),nar?31:16,'time per token (lower is faster)',{fs:11,c:'var(--mute)'});
    return S(w,h,b,'Kernel ratios per token')}
  const show=()=>{el.innerHTML=draw()};
  seg('msKerM',m=>{mode=m;show()});RD.onRender(show);RD.onResize(show);show();
})();
})();
