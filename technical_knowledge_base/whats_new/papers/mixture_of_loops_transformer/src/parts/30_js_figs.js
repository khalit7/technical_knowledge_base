// ---- The paper tab's figures: Fig. 1 (what one query reads, RD.anim with the step list sx-vis), Fig. 3 (latency, Table 7),
// Fig. 4 (the 32 ablations, Table 2), Fig. 5 (tokens to match and accuracy gains, Tables 4, 10, 11). Every number comes from
// window.PAPER.tables (mk_tables.py) or PAPER.rc (recompute.py). Fig. 2 (the toy) is in 31_js_toy_ui.js.
(function(){
if(!window.PAPER||!window.RD)return;
const T={};PAPER.tables.forEach(t=>T[t.key]=t);const RC={};PAPER.rc.checks.forEach(c=>RC[c.id]=c);
const S=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+(l||'')+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
const tx=(x,y,t,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' fill="'+(o.c||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+t+'</text>'};
const rc=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.r==null?3:o.r)+'" fill="'+f+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.mk?' marker-end="url(#'+o.mk+')"':'')+'/>'};
const ci=(x,y,r,f,o)=>{o=o||{};return '<circle cx="'+(+x).toFixed(1)+'" cy="'+(+y).toFixed(1)+'" r="'+r.toFixed(1)+'" fill="'+f+'" stroke="'+(o.s||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const W=el=>{const w=el&&el.clientWidth;return w&&w>60?Math.floor(w):Math.max(280,Math.min(640,(document.documentElement.clientWidth||900)-60))};
const seg=(id,f)=>{const el=document.getElementById(id);if(!el)return;el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{el.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});f(b.dataset.m)}))};
const f3=v=>v.toFixed(3),f4=v=>v.toFixed(4);

// ---------- Fig. 1: what one query reads ----------
(function(){
  const el=document.getElementById('mlVisSvg');if(!el)return;
  const NT=5,TQ=3;
  // rows bottom to top
  const ROWS=[['emb','e(x)'],['p0','loop r−1 · 0'],['p1','loop r−1 · 1'],['p2','loop r−1 · 2'],['zp','zʳ⁻¹'],['c0','loop r · 0'],['c1','loop r · 1'],['c2','loop r · 2'],['zc','zʳ'],['d0','decoder · 0'],['d1','decoder · 1']];
  const CAP=['Loop model: 4 KV entries, all at layer 1 of loop r; the previous loop arrives through the residual stream at token 3.',
    'MoLT-R: 8 entries, 4 along tokens and 4 depth KV at token 3 (layer 0 now, all three layers of loop r−1); still residual feedback.',
    'MoLT-KV: 5 entries, 3 memory KV from zʳ⁻¹ at tokens 0 to 2 and 2 depth KV at token 3; loop r restarts from e(x₃).',
    'U-MoLT: the encoder reads as in MoLT-KV; the decoder query (top) reads zʳ at tokens 0 to 3 through its own projections, and feeds nothing back.'];
  function sets(k){const s={seq:[],dep:[],x:[],q:['c1',TQ],res:null,restart:false,dq:null,dseq:[]};
    if(k<=1){for(let j=0;j<=TQ;j++)s.seq.push(['c1',j]);s.res=true}
    if(k===1){s.dep.push(['c0',TQ],['p0',TQ],['p1',TQ],['p2',TQ])}
    if(k>=2){for(let j=0;j<TQ;j++)s.seq.push(['zp',j]);s.x.push(['zp',TQ]);s.dep.push(['c0',TQ],['c1',TQ]);s.restart=true}
    if(k===3){s.dq=['d1',TQ];for(let j=0;j<=TQ;j++)s.dseq.push(['zc',j])}
    return s}
  function draw(k){const w=W(el),narrow=w<520,lw=narrow?74:104,pr=10,rh=narrow?24:27,top=10,h=top+ROWS.length*rh+20;
    const cw=(w-lw-pr)/NT,X=j=>lw+cw*(j+.5),Y=i=>top+(ROWS.length-1-i)*rh+rh/2,ri={};ROWS.forEach((r,i)=>ri[r[0]]=i);
    const R=Math.min(cw*.3,rh*.36);let b='<defs><marker id="mlAr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--c4)"/></marker></defs>';
    const s=sets(k),has=(L,r,j)=>L.some(c=>c[0]===r&&c[1]===j);
    // loop bands
    b+=rc(2,Y(ri.p2)-rh/2,w-4,rh*3,'var(--soft)',{op:.6});b+=rc(2,Y(ri.c2)-rh/2,w-4,rh*3,'var(--soft)',{op:.6});
    if(k===3)b+=rc(2,Y(ri.d1)-rh/2,w-4,rh*2,'color-mix(in srgb,var(--c1) 10%,transparent)');
    ROWS.forEach((r,i)=>{const dec=r[0][0]==='d',faint=dec&&k<3;b+=tx(lw-8,Y(i)+4,r[1],{a:'end',fs:narrow?11:12,c:'var(--mute)',op:faint?.3:1});
      for(let j=0;j<NT;j++){let f='var(--card)',st='var(--line)',sw=1,op=faint?.25:1;
        const enc=k===3&&!dec;
        if(has(s.seq,r[0],j)){f='var(--c1)';st='var(--c1)';op=enc?.45:1}
        if(has(s.dep,r[0],j)){f='var(--c6)';st='var(--c6)';op=enc?.45:1}
        if(has(s.dseq,r[0],j)){f='var(--c1)';st='var(--c1)';op=1}
        if(s.q[0]===r[0]&&s.q[1]===j){st='var(--c2)';sw=3;if(f==='var(--card)')f='var(--card)'}
        if(s.dq&&s.dq[0]===r[0]&&s.dq[1]===j){f='var(--card)';st='var(--c2)';sw=3}
        b+=ci(X(j),Y(i),R,f,{s:st,sw,op,cls:op===1&&f!=='var(--card)'?'rd-new':''});
        if(has(s.x,r[0],j)){const d=R*.8;b+=ln(X(j)-d,Y(i)-d,X(j)+d,Y(i)+d,'var(--bad)',{sw:2})+ln(X(j)-d,Y(i)+d,X(j)+d,Y(i)-d,'var(--bad)',{sw:2})}}});
    for(let j=0;j<NT;j++)b+=tx(X(j),h-4,'t='+j,{a:'middle',fs:11,c:j===TQ?'var(--c2)':'var(--mute)',w:j===TQ?600:null});
    b+=tx(X(TQ)+R+3,Y(ri.c1)-R-1,'Q',{fs:12,c:'var(--c2)',w:700,op:k===3?.5:1});
    if(s.dq)b+=tx(X(TQ)+R+3,Y(ri.d1)-R-1,'Q',{fs:12,c:'var(--c2)',w:700});
    const xo=X(TQ)+R+cw*.18;
    if(s.res)b+=ln(xo,Y(ri.zp)-R*.4,xo,Y(ri.c0)+R*.9,'var(--c4)',{sw:2.2,mk:'mlAr'})+tx(xo+4,(Y(ri.zp)+Y(ri.c0))/2+4,'residual',{fs:11,c:'var(--c4)'});
    if(s.restart)b+=ln(xo,Y(ri.emb)-R*.2,xo,Y(ri.c0)+R*.9,'var(--c4)',{sw:2,da:'5 4',mk:'mlAr'})+tx(xo+4,Y(ri.p1)+4,'restart',{fs:11,c:'var(--c4)'});
    el.innerHTML=S(w,h,b,'Which keys and values one query reads, '+['Loop model','MoLT-R','MoLT-KV','U-MoLT'][k]);
    document.getElementById('mlVisCap').textContent=CAP[k]}
  const A=RD.anim({card:'mlVis',ctl:'mlVisCtl',n:4,draw,list:'sx-vis',label:'Variant',ms:5000});
  RD.onResize(()=>A.redraw());window.ML_VIS=A;
})();

// ---------- Fig. 3: latency, Table 7 ----------
(function(){
  const el=document.getElementById('mlLatSvg');if(!el)return;let P=1;
  const blocks={'OLMo3|Fixed 1-loop':12,'Loop OLMo3|Fixed 2-loop':24,'MoLT-R|Fixed 2-loop':24,'MoLT-KV|Fixed 2-loop':24,'MoLT-KV|MoL-Hybrid-1':12,'MoLT-KV|MoL-Hybrid-2':12,'U-MoLT|Fixed 2-loop':18,'U-MoLT|MoL-Hybrid-1':12,'U-MoLT|MoL-Hybrid-2':12};
  const short=s=>s.replace('Fixed ','').replace('MoL-Hybrid','Hybrid');
  function draw(){const w=W(el),narrow=w<520,rows=T.t7.rows.filter(r=>r.cells[1]!=='Mixture-of-Loops'),lw=narrow?128:160,pr=narrow?50:96,rh=26,top=8,h=top+rows.length*rh+30;
    const col=P?7:4,mx=2.1,x=v=>lw+(w-lw-pr)*v/mx;let b='';
    [0,.5,1,1.5,2].forEach(v=>{b+=ln(x(v),top,x(v),h-24,'var(--line)')+tx(x(v),h-10,v.toFixed(1)+' s',{a:'middle',fs:11,c:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=top+i*rh,key=r.cells[0]+'|'+r.cells[1],bl=blocks[key],c=/Hybrid/.test(r.cells[1])?'var(--c3)':r.cells[0]==='OLMo3'?'var(--c1)':'var(--c5)';
      b+=tx(lw-6,y+rh/2+4,r.cells[0]+' · '+short(r.cells[1]),{a:'end',fs:narrow?11:12});
      const pre=r.v[col-2],tot=r.v[col];b+=rc(x(0),y+4,x(pre)-x(0),rh-8,c,{op:.45,r:2})+rc(x(pre),y+4,x(tot)-x(pre),rh-8,c,{r:2});
      b+=tx(x(tot)+5,y+rh/2+4,tot.toFixed(3)+(narrow?'':' s · '+bl+' blocks'),{fs:11,c:'var(--mute)'})});
    el.innerHTML=S(w,h,b,'Prefill plus 64 decoding steps, seconds');
    const kv=T.t7.rows.find(r=>r.cells[0]==='MoLT-KV'&&r.cells[1]==='Mixture-of-Loops'),u=T.t7.rows.find(r=>r.cells[0]==='U-MoLT'&&r.cells[1]==='Mixture-of-Loops');
    document.getElementById('mlLatSum').textContent='Total seconds for a '+(P?'4,096':'128')+'-token prompt plus 64 decoding steps (light part: prefill), 113M models, one H20, BF16, batch 1 (Table 7). Blocks: block passes per decoding step, calculated (Table 12). Off the scale: pure MoL decoding, which processes the prompt token by token: '+kv.v[col].toFixed(3)+' s for MoLT-KV and '+u.v[col].toFixed(3)+' s for U-MoLT.'}
  seg('mlLatP',m=>{P=+m;draw()});RD.onRender(draw);RD.onResize(draw);
})();

// ---------- Fig. 4: the 32 ablations ----------
(function(){
  const el=document.getElementById('mlAblSvg');if(!el)return;
  const dl={'×':'no depth','cur. layer':'own','X layer':'x-layer','X loop':'x-loop'};
  function draw(){const w=W(el),narrow=w<520,rows=T.t2.rows,lw=narrow?44:200,pr=14,rh=narrow?12:13,top=6;
    const fams=['OLMo3','MoLT-R','MoLT-KV','U-MoLT'],gh=18;let y=top,b='';const lo=3.268,hi=3.326,x=v=>lw+(w-lw-pr)*(v-lo)/(hi-lo);
    const H=top+fams.length*gh+rows.length*rh+30;
    [3.27,3.28,3.29,3.30,3.31,3.32].forEach(v=>{b+=ln(x(v),top,x(v),H-24,'var(--line)',{op:.6})+tx(x(v),H-10,v.toFixed(2),{a:'middle',fs:11,c:'var(--mute)'})});
    const c1=rows[0].v[8],c2=rows[1].v[8];b+=ln(x(c1),top,x(c1),H-24,'var(--mute)',{da:'4 3'})+ln(x(c2),top,x(c2),H-24,'var(--mute)',{da:'4 3'});
    const cols={'OLMo3':'var(--mute)','MoLT-R':'var(--c4)','MoLT-KV':'var(--c1)','U-MoLT':'var(--c3)'};
    fams.forEach(f=>{b+=tx(4,y+13,f,{fs:12,w:600,c:cols[f]});y+=gh;
      rows.filter(r=>r.fam===f).forEach(r=>{const c=r.cells,dec=(c[2]==='KV'&&c[3]!=='X loop');
        const lab=narrow?c[0]:c[0]+' '+(f==='OLMo3'?(c[1]==='1'?'1 loop':'2 loops, residual'):dl[c[3]]+(c[4]!=='×'?', '+c[4]:'')+(c[5]!=='×'?', '+c[5]:''));
        b+=tx(lw-6,y+rh/2+4,lab,{a:'end',fs:11,c:'var(--mute)'});
        b+=ci(x(r.v[8]),y+rh/2,4.2,dec?cols[f]:'var(--card)',{s:cols[f],sw:1.6});
        if(r.id===29||r.id===23||r.id===26||r.id===2||r.id===1)b+=tx(x(r.v[8])+(r.id===1?-7:7),y+rh/2+4,r.v[8].toFixed(3),{fs:11,a:r.id===1?'end':'start'});
        y+=rh})});
    el.innerHTML=S(w,H,b,'Validation CE of the 32 ablations')}
  RD.onRender(draw);RD.onResize(draw);
})();

// ---------- Fig. 5: tokens to match, accuracy gains ----------
(function(){
  const el=document.getElementById('mlScSvg');if(!el)return;let M='tok';
  function tok(){const w=W(el),narrow=w<520,rows=T.t10.rows.filter(r=>r.cells[0]!=='Equal-domain mean').slice().sort((a,b)=>a.v[5]-b.v[5]),lw=narrow?92:108,pr=narrow?40:56,rh=22,top=22,h=top+rows.length*rh+40;
    const x=v=>lw+(w-lw-pr)*v/420,fe=RC.flop_equal_tokens.ours;let b='';
    [0,100,200,300,400].forEach(v=>{b+=ln(x(v),top,x(v),h-28,'var(--line)',{op:.6})+tx(x(v),h-14,v+'B',{a:'middle',fs:11,c:'var(--mute)'})});
    b+=ln(x(400),top-6,x(400),h-28,'var(--c1)',{sw:2})+tx(x(400),top-10,narrow?'OLMo3 400B':'OLMo3 trained',{a:'end',fs:11,c:'var(--c1)'});
    b+=ln(x(fe),top-6,x(fe),h-28,'var(--c2)',{sw:2,da:'5 3'})+tx(x(fe)-4,top-10,(narrow?'':'OLMo3’s FLOPs spent: ')+fe+'B',{a:'end',fs:11,c:'var(--c2)'});
    rows.forEach((r,i)=>{const y=top+i*rh;b+=tx(lw-6,y+rh/2+4,r.cells[0].replace('M2D2-S2ORC','M2D2').replace('Common Crawl','CC'),{a:'end',fs:11});
      b+=rc(x(0),y+4,x(r.v[5])-x(0),rh-8,r.v[5]<fe?'var(--c3)':'var(--c5)',{r:2});b+=tx(x(r.v[5])+4,y+rh/2+4,r.v[5].toFixed(1),{fs:11,c:'var(--mute)'})});
    el.innerHTML=S(w,h,b,'Tokens to match OLMo3 per domain');
    document.getElementById('mlScSum').textContent='Bars: tokens until U-MoLT matches OLMo3\u2019s final validation CE in each domain (Table 10). 700M, paired 400B run on a separate data split. Mean of 11 domains: matched at 232.8B tokens (1.7×). U-MoLT trains with '+RC.flop_ratio.ours+'× the FLOPs per token (Table 11), so it has spent OLMo3’s whole training compute at '+fe+'B tokens (dashed); only '+RC.domains_before_flop_equal.ours+' of 11 domains (green) match before that point. Matching the mean took about '+RC.compute_to_match.ours+'× OLMo3’s compute (derived).'}
  function acc(){const w=W(el),narrow=w<520,rows=T.t4.rows,cols=T.t4.cols.slice(1,11),lw=narrow?84:96,pr=34,gh=44,top=24,h=top+cols.length*gh+34;
    const base={};rows.forEach(r=>{if(r.cells[0]==='OLMo3')base[r.scale]=r});
    const ser=rows.filter(r=>r.cells[0]==='U-MoLT'),sc=['var(--c1)','var(--c4)','var(--c3)'],lo=-1,hi=13,x=v=>lw+(w-lw-pr)*(v-lo)/(hi-lo);let b='';
    [0,4,8,12].forEach(v=>{b+=ln(x(v),top,x(v),h-28,v===0?'var(--mute)':'var(--line)',{op:v===0?1:.6})+tx(x(v),h-14,(v>0?'+':'')+v,{a:'middle',fs:11,c:'var(--mute)'})});
    ser.forEach((r,k)=>{const lx=narrow?lw+k*((w-lw)/3):lw+k*120;b+=rc(lx,4,10,10,sc[k])+tx(lx+14,13,r.scale.replace(' (660M active)',''),{fs:11})});
    cols.forEach((c,i)=>{const y=top+i*gh;b+=tx(lw-6,y+gh/2+2,c,{a:'end',fs:11,w:c==='COPA'?700:null});
      ser.forEach((r,k)=>{const d=+(r.v[i+1]-base[r.scale].v[i+1]).toFixed(1),y0=y+3+k*13;b+=rc(Math.min(x(0),x(d)),y0,Math.abs(x(d)-x(0)),10,sc[k],{r:1});
        if(c==='COPA'||!narrow)b+=tx(Math.max(x(0),x(d))+3,y0+9,(d>0?'+':'')+d.toFixed(1),{fs:11,c:'var(--mute)'})})});
    el.innerHTML=S(w,h,b,'Accuracy gain by task');
    document.getElementById('mlScSum').textContent='Bars: U-MoLT minus OLMo3 in accuracy points per task (Table 4). Final checkpoints after 400B tokens, one run per model. Mean gains: '+RC['acc_gain_700M_U-MoLT'].ours.toFixed(1)+' (700M), '+RC['acc_gain_1.5B_U-MoLT'].ours.toFixed(1)+' (1.5B), '+RC['acc_gain_3B M_U-MoLT'].ours.toFixed(1)+' (3B MoE) points. COPA supplies '+RC.copa_share_700.ours+'% of the 700M gain; without it the 700M mean gain is '+RC.gain_700_wo_copa.ours.toFixed(2)+' points.'}
  const draw=()=>{document.getElementById('mlScH').textContent=M==='tok'?'Fig. 5 · Fewer tokens to the baseline’s loss, more compute per token':'Fig. 5 · Accuracy rises on most tasks; at 700M, COPA carries half';M==='tok'?tok():acc()};
  seg('mlScM',m=>{M=m;draw()});RD.onRender(draw);RD.onResize(draw);
})();
})();
