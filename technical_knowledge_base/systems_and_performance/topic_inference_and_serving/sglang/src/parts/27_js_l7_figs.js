// ---- Lesson 7's figures (Reading tab): the puzzle, the runtime, the radix tree, tree against blocks, queue order,
// prefill-first steps, the measured trade, the router, the summary. Measured numbers come from window.L7
// (22_js_l7_data.js, written by src/code/l7_numbers.py from src/runs/).
(function(){
const $=id=>document.getElementById(id),T=RD.t,esc=RD.esc;
const F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const box=(x,y,w,h,fill,stroke,rx,extra)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,+w).toFixed(1)+'" height="'+(+h).toFixed(1)+'" rx="'+(rx==null?6:rx)+'" fill="'+fill+'" stroke="'+(stroke||'var(--line)')+'"'+(extra||'')+'/>';
const line=(x1,y1,x2,y2,c,w,dash)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(w||1.2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const arrow=(x1,y1,x2,y2,c)=>{c=c||'var(--mute)';const a=Math.atan2(y2-y1,x2-x1),h=6;
  return line(x1,y1,x2,y2,c,1.4)+'<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+' L'+(x2-h*Math.cos(a-0.45)).toFixed(1)+' '+(y2-h*Math.sin(a-0.45)).toFixed(1)+' L'+(x2-h*Math.cos(a+0.45)).toFixed(1)+' '+(y2-h*Math.sin(a+0.45)).toFixed(1)+'Z" fill="'+c+'"/>'};
const D=window.L7||{};
// horizontal bars: rows [{label, v, c, note}]
function hbars(W,rows,o){o=o||{};const narrow=W<460,l=o.l||(narrow?112:170),r=o.r||64,rh=o.rh||20,g=o.g||9,top=o.top||4;
  const mx=o.max||Math.max(...rows.map(x=>x.v))*1.04;let b='';
  rows.forEach((x,i)=>{const y=top+i*(rh+g),w=(W-l-r)*x.v/mx;
    if(x.head){b+=T(4,y+rh-5,esc(x.label),{fs:11.5,w:700,fill:'var(--ink)'});return}
    b+=T(l-6,y+rh/2+4,esc(x.label),{fs:narrow?10.5:11.5,a:'end',fill:'var(--ink)'});
    b+=box(l,y,w,rh,x.c||'var(--c1)','none',3);
    b+=T(l+w+5,y+rh/2+4,esc(x.note!=null?x.note:F(x.v)),{fs:11,fill:'var(--ink)',w:600})});
  return {b,h:top+rows.length*(rh+g)}}

// ---- opening: the puzzle (token gaps of four streams on each engine, both on FlashInfer)
on('g7-puz',el=>{const P=D.puzzle;if(!P)return;const W=RD.width(el);
  const st=[];P.rows.forEach(r=>st.push({label:r.label,t:r.t}));
  el.innerHTML=INFWD.tokenGaps({width:W,streams:st,range:P.range,threshold:100,label:'Token arrivals of streams on two engines'})});

// ---- section 1: the runtime (processes and cache room)
on('g7-rt-svg',el=>{const R=D.rt;if(!R)return;const W=RD.width(el),narrow=W<480;let b='',y=6;
  const col=(x,w,title,procs,clr)=>{let s=T(x+w/2,y+12,title,{fs:12.5,a:'middle',w:700});let yy=y+22;
    procs.forEach((p,i)=>{s+=box(x+4,yy,w-8,narrow?40:36,'var(--card)',clr,8);s+=T(x+w/2,yy+15,esc(p[0]),{fs:narrow?11:12,a:'middle',w:700});
      s+=T(x+w/2,yy+30,esc(p[1]),{fs:narrow?9.5:10.5,a:'middle',fill:'var(--mute)'});
      if(i<procs.length-1)s+=arrow(x+w/2,yy+(narrow?40:36),x+w/2,yy+(narrow?40:36)+10,'var(--mute)');yy+=(narrow?40:36)+12});return {s,yy}};
  const cw=(W-12)/2;
  const a=col(4,cw,'SGLang 1.0.1',[['TokenizerManager','HTTP, template, tokens'],['Scheduler','loop, radix cache, model on GPU'],['DetokenizerManager','ids to text, back to stream']],'var(--c2)');
  const c=col(8+cw,cw,'vLLM 0.35.0',[['API server','HTTP, tokens, text, streaming'],['Engine core','loop, block pool, model on GPU']],'var(--c1)');
  b+=a.s+c.s;y=Math.max(a.yy,c.yy)+10;
  b+=T(4,y+10,'GPU 0 memory as each engine started (GiB)',{fs:11.5,w:700});y+=18;
  const rows=[['SGLang',R.sg],['vLLM',R.vl]],l=narrow?52:62,bw=W-l-8,mx=R.card_gib;
  rows.forEach(([nm,m])=>{b+=T(l-6,y+15,nm,{fs:11.5,a:'end'});let x=l;
    [[m.weights_gib,'var(--c6)','weights'],[m.kv_gib,'var(--c4)','KV '+F(m.kv_tokens)+' tokens'],[m.rest_gib,'var(--soft)','activations, graphs, free']].forEach(([v,cl,lab])=>{const w=bw*v/mx;b+=box(x,y,w,22,cl,'var(--line)',2);
      const txt=F(v,1);if(w>34)b+=T(x+w/2,y+15,txt,{fs:10.5,a:'middle',fill:cl==='var(--soft)'?'var(--ink)':'#fff',w:600});x+=w});y+=28});
  [['var(--c6)','weights'],['var(--c4)','KV cache'],['var(--soft)','activations, CUDA graphs, free']].forEach(([cl,lab],i)=>{const x=l+(narrow?0:i*150),yy=y+4+(narrow?i*15:0);b+=box(x,yy,10,10,cl,'var(--line)',2)+T(x+14,yy+9,lab,{fs:10.5,fill:'var(--mute)'})});
  y+=narrow?50:22;el.innerHTML=RD.svg(W,y,b,'SGLang and vLLM processes and memory on the desk')});

// ---- section 2: the radix tree, five steps
const TR=D.tree||{};
function treeSteps(){const a=TR.ans;return [
 {cap:'An empty tree: conversation 1, turn 1 ('+TR.c0t1+' tokens) reuses nothing; after its prefill its prompt is a node, and when it ends its '+a+' answer tokens hang below.',
  n:[{id:'r',l:'root'},{id:'a',p:'r',l:'conv 1, turn 1',s:TR.c0t1+' prompt',k:'new'},{id:'a1',p:'a',l:'its answer',s:a+' tokens',k:'new'}]},
 {cap:'Conversation 2 shares the first '+TR.lcp01+' tokens: the prompt node is split there, and '+TR.lcp01+' tokens are reused.',
  n:[{id:'r',l:'root'},{id:'s',p:'r',l:'shared start',s:TR.lcp01+' tokens',k:'hit'},{id:'a',p:'s',l:'conv 1 rest',s:(TR.c0t1-TR.lcp01)+' tokens'},{id:'a1',p:'a',l:'its answer',s:a+' tokens'},{id:'b',p:'s',l:'conv 2 rest',s:(TR.c1t1-TR.lcp01)+' tokens',k:'new'},{id:'b1',p:'b',l:'its answer',s:a+' tokens',k:'new'}]},
 {cap:'Conversation 1, turn 2 ('+TR.c0t2+' tokens) matches all of turn 1\u2019s prompt ('+TR.c0t1+') but not the model\u2019s answer; its '+TR.c0t2_new+' new tokens become a node beside that answer; its own answer joins as a child when it finishes (step 5).',
  n:[{id:'r',l:'root'},{id:'s',p:'r',l:'shared start',s:TR.lcp01+' tokens',k:'hit'},{id:'a',p:'s',l:'conv 1 rest',s:(TR.c0t1-TR.lcp01)+' tokens',k:'hit'},{id:'b',p:'s',l:'conv 2 rest',s:(TR.c1t1-TR.lcp01)+' tokens'},{id:'b1',p:'b',l:'its answer',s:a+' tokens'},
   {id:'a1',p:'a',l:'model\u2019s answer',s:a+' tokens'},{id:'a2',p:'a',l:'conv 1, turn 2',s:TR.c0t2_new+' tokens',k:'new'}]},
 {cap:'While conversation 1\u2019s turn 2 runs, its path is locked (count 1): none of those nodes can be evicted.',
  n:[{id:'r',l:'root'},{id:'s',p:'r',l:'shared start',s:'lock 1',k:'lock'},{id:'a',p:'s',l:'conv 1 rest',s:'lock 1',k:'lock'},{id:'b',p:'s',l:'conv 2 rest',s:'lock 0'},{id:'b1',p:'b',l:'its answer',s:'lock 0'},
   {id:'a1',p:'a',l:'model\u2019s answer',s:'lock 0'},{id:'a2',p:'a',l:'conv 1, turn 2',s:'running (answer not yet in)',k:'lock'}]},
 {cap:'The pool is full: the least recently used unlocked leaf goes first, conversation 1\u2019s turn-1 answer, which no later turn matched.',
  n:[{id:'r',l:'root'},{id:'s',p:'r',l:'shared start',s:TR.lcp01+' tokens'},{id:'a',p:'s',l:'conv 1 rest',s:(TR.c0t1-TR.lcp01)+' tokens'},{id:'b',p:'s',l:'conv 2 rest',s:(TR.c1t1-TR.lcp01)+' tokens'},{id:'b1',p:'b',l:'its answer',s:a+' tokens'},
   {id:'a1',p:'a',l:'model\u2019s answer',s:'evicted',k:'gone'},{id:'a2',p:'a',l:'conv 1, turn 2',s:TR.c0t2_new+' tokens'},{id:'a3',p:'a2',l:'its answer',s:a+' tokens'}]}]}
function treeSVG(W,st){const narrow=W<480,ns=st.n,by={};ns.forEach(n=>{by[n.id]=Object.assign({c:[]},n)});ns.forEach(n=>{if(n.p)by[n.p].c.push(n.id)});
  let leaf=0;const depth={};const place=(id,d)=>{const n=by[id];depth[id]=d;if(!n.c.length){n.x=leaf++;return n.x}const xs=n.c.map(c=>place(c,d+1));n.x=(Math.min(...xs)+Math.max(...xs))/2;return n.x};place('r',0);
  const nl=Math.max(1,leaf),bw=Math.min(narrow?104:150,(W-12)/nl-8),bh=narrow?38:36,gy=narrow?58:62,xs=i=>6+(W-12)*(i+0.5)/nl;let b='';
  ns.forEach(n=>{if(n.p){const p=by[n.p],q=by[n.id];b+=line(xs(p.x),12+depth[n.p]*gy+bh,xs(q.x),12+depth[n.id]*gy,'var(--mute)',1.3)}});
  ns.forEach(n=>{const q=by[n.id],x=xs(q.x),y=12+depth[n.id]*gy;
    if(n.id==='r'){b+='<circle cx="'+x.toFixed(1)+'" cy="'+(y+bh/2).toFixed(1)+'" r="12" fill="var(--soft)" stroke="var(--line)"/>'+T(x.toFixed(1),(y+bh/2+4).toFixed(1),'root',{fs:10,a:'middle',fill:'var(--mute)'});return}
    const cl={new:'var(--acc)',hit:'var(--good)',lock:'var(--c4)',gone:'var(--bad)'}[n.k]||'var(--line)';
    b+='<g class="'+(n.k==='new'?'rd-new':'')+'">'+box(x-bw/2,y,bw,bh,n.k==='gone'?'var(--soft)':'var(--card)',cl,7,n.k==='gone'?' stroke-dasharray="4 3"':(n.k?' stroke-width="2"':''))+
      T(x.toFixed(1),(y+15).toFixed(1),esc(n.l),{fs:narrow?10:11,a:'middle',w:700,fill:n.k==='gone'?'var(--mute)':'var(--ink)'})+
      T(x.toFixed(1),(y+29).toFixed(1),esc(n.s||''),{fs:narrow?9.5:10.5,a:'middle',fill:n.k?cl:'var(--mute)'})+'</g>'});
  const maxd=Math.max(...Object.values(depth)),H=12+maxd*gy+bh+30;
  const lg=[['var(--acc)','just inserted'],['var(--good)','matched (reused)'],['var(--c4)','locked'],['var(--bad)','evicted']];let lx=6;
  let ly=H-16;lg.forEach(([c,t])=>{const w=t.length*6+34;if(lx+w>W-4&&lx>6){lx=6;ly+=16}b+=box(lx,ly,10,10,'var(--card)',c,2,' stroke-width="2"')+T(lx+14,ly+9,t,{fs:10.5,fill:'var(--mute)'});lx+=w});
  return RD.svg(W,ly+16,b,'Radix tree')}
if($('g7-tree-card')&&TR.c0t1){const S=treeSteps(),draw=i=>{$('g7-tree-svg').innerHTML=treeSVG(RD.width($('g7-tree-svg')),S[i]);$('g7-tree-cap').textContent=S[i].cap};
  const A=RD.anim({card:'g7-tree-card',ctl:'g7-tree-ctl',n:S.length,draw,list:'sx-g7tree',label:'Radix tree step',ms:4200});RD.onResize(()=>A.redraw())}

// ---- section 3: tree against blocks (per-turn reuse, and the tail of one prompt)
on('g7-blk-svg',el=>{const B=D.blocks;if(!B)return;const W=RD.width(el),narrow=W<480;let b='',y=4;
  b+=T(4,y+12,narrow?'Prompt tokens reused (%)':'Share of prompt tokens reused, conversations trace ('+F(B.ptot)+' prompt tokens)',{fs:11.5,w:700});y+=20;
  const rows=B.rows.map(r=>({label:r.label,v:r.pct,c:r.c,note:F(r.pct,1)+'%'}));
  const h=hbars(W,rows,{max:100,top:y,l:narrow?118:180});b+=h.b;y=h.h+10;
  b+=T(4,y+12,narrow?'One second turn: '+F(B.ex.len)+' tokens':'One second turn ('+F(B.ex.len)+' tokens; '+F(B.ex.match)+' match turn 1)',{fs:11.5,w:700});y+=22;
  const l=narrow?118:180,bw=W-l-12,sc=bw/B.ex.len;
  [['SGLang (page 1)',1,'var(--c2)'],['vLLM, blocks of 16',16,'var(--c5)'],['vLLM, blocks of 64',64,'var(--c1)']].forEach(([nm,k,c])=>{
    b+=T(l-6,y+13,nm,{fs:narrow?10.5:11.5,a:'end'});const reuse=Math.floor(Math.min(B.ex.match,B.ex.len-1)/k)*k;
    b+=box(l,y,reuse*sc,18,c,'none',2)+box(l+reuse*sc,y,(B.ex.len-reuse)*sc,18,'var(--soft)','var(--line)',2);
    if(k>1)for(let t=k;t<B.ex.len;t+=k){const x=l+t*sc;if(k===64||t%64)b+=line(x,y,x,y+18,'var(--card)',k===64?1.4:0.6)}
    b+=T(l+reuse*sc-4,y+13,F(reuse),{fs:10.5,a:'end',fill:'#fff',w:600});y+=26});
  b+=box(l,y+2,10,10,'var(--c2)','none',2)+T(l+14,y+11,'reused',{fs:10.5,fill:'var(--mute)'})+box(l+70,y+2,10,10,'var(--soft)','var(--line)',2)+T(l+84,y+11,'computed',{fs:10.5,fill:'var(--mute)'});
  y+=26;const G=B.tight;if(G){b+=T(4,y+12,narrow?'Scarce cache: each request\u2019s reuse':'Scarce cache (room for 4,032 tokens): tokens reused by each of 48 requests, in order',{fs:11.5,w:700});y+=20;
    const n=G.sg.length,cw=(W-l-12)/n,hh=34;
    [['SGLang',G.sg,'var(--c2)'],['vLLM, blocks of 64',G.vl,'var(--c1)']].forEach(([nm,v,c])=>{b+=T(l-6,y+hh/2+4,nm,{fs:narrow?10.5:11.5,a:'end'});
      b+=box(l,y,W-l-12,hh,'var(--soft)','none',2);v.forEach((x,i)=>{const h=hh*Math.min(1,x/1057);if(h>0.5)b+=box(l+i*cw+0.5,y+hh-h,Math.max(1,cw-1),h,c,'none',0)});y+=hh+8});
    b+=T(narrow?4:l,y+8,narrow?'height: reused, of about 1,057 a prompt':'bar height: tokens reused out of about 1,057 per prompt',{fs:10.5,fill:'var(--mute)'});y+=14}
  el.innerHTML=RD.svg(W,y+6,b,'Tree against blocks')});

// ---- section 4: queue order (share of prompt tokens served from the cache, and the time the burst took)
let ordMode='b96';
function drawOrd(){const el=$('g7-ord-svg');if(!el||!D.order)return;const O=D.order[ordMode],W=RD.width(el),narrow=W<480;let b='',y=4;
  b+=T(4,y+12,'Prompt tokens served from the cache (%)',{fs:11.5,w:700});y+=20;
  let h=hbars(W,O.map(r=>({label:r.label,v:r.hit,c:r.c,note:F(r.hit,1)+'%'})),{max:100,top:y,l:narrow?112:150});b+=h.b;y=h.h+8;
  b+=T(4,y+12,'Time from the first request to the last answer (s)',{fs:11.5,w:700});y+=20;
  const mx=Math.max(...O.map(r=>r.s))*1.05;h=hbars(W,O.map(r=>({label:r.label,v:r.s,c:r.c,note:F(r.s,1)+' s'})),{max:mx,top:y,l:narrow?112:150});b+=h.b;y=h.h;
  el.innerHTML=RD.svg(W,y+4,b,'Queue order results');
  const C=D.order_cap||{};$('g7-ord-cap').textContent=C[ordMode]||''}
if($('g7-ord-modes'))RD.seg($('g7-ord-modes'),m=>{ordMode=m;drawOrd()});
on('g7-ord-svg',drawOrd);

// ---- section 5: what a step carries when a prompt arrives (three modes)
let pfMode=0;
const PF_CAP=['vLLM: the step after the prompt arrives carries the 8 next tokens and the 512 prompt tokens together. No stream misses a step; that step is slower than a pure decode step.',
 'SGLang by default: the prompt runs alone in a prefill step. The 8 streams get no token in it; then all 9 decode together.',
 'SGLang with --enable-mixed-chunk: the prompt joins the decode step, as in vLLM (not for requests that ask for log-probabilities).'];
function drawPF(){const el=$('g7-pf-svg');if(!el)return;const W=RD.width(el),narrow=W<480,l=narrow?74:110,x1=W-8;let b='';
  const seq=pfMode===1?['d','d','p','d9','d9']:['d','d','m','d9','d9'],wt={d:1,d9:1.05,p:2.2,m:2.4},tot=seq.reduce((s,k)=>s+wt[k],0),u=(x1-l)/tot;
  const yS=22,yN=yS+52,hS=34;b+=T(l-6,yS+21,'8 streams',{fs:11.5,a:'end'})+T(l-6,yN+21,'new request',{fs:11.5,a:'end'});
  b+=T(l,12,'steps, left to right (widths not to scale)',{fs:10.5,fill:'var(--mute)'});
  let x=l;seq.forEach((k,i)=>{const w=wt[k]*u-4;
    if(k==='d'||k==='d9'||k==='m')b+=box(x,yS,w,hS,'var(--c1)','none',4)+T(x+w/2,yS+21,k==='m'?'8 next tokens':'next tokens',{fs:narrow?9.5:10.5,a:'middle',fill:'#fff',w:600});
    else b+=box(x,yS,w,hS,'var(--soft)','var(--bad)',4,' stroke-dasharray="4 3"')+T(x+w/2,yS+21,'no token: waiting',{fs:narrow?9.5:10.5,a:'middle',fill:'var(--bad)',w:600});
    if(k==='p'||k==='m')b+=box(x,yN,w,hS,'var(--c2)','none',4)+T(x+w/2,yN+15,'512 prompt tokens',{fs:narrow?9.5:10.5,a:'middle',fill:'#fff',w:600})+T(x+w/2,yN+28,'first token at the end',{fs:narrow?9:10,a:'middle',fill:'#fff'});
    if(k==='d9')b+=box(x,yN,w,hS,'var(--c1)','none',4)+T(x+w/2,yN+21,'next token',{fs:narrow?9.5:10.5,a:'middle',fill:'#fff',w:600});
    x+=wt[k]*u});
  el.innerHTML=RD.svg(W,yN+hS+8,b,'What a step carries');$('g7-pf-cap').textContent=PF_CAP[pfMode]}
if($('g7-pf-modes'))RD.seg($('g7-pf-modes'),m=>{pfMode=+m;drawPF()});
on('g7-pf-svg',drawPF);

// ---- section 6: the measured trade
let trMode='pois';
function drawTr(){const el=$('g7-tr-svg');if(!el||!D.trade)return;const R=D.trade[trMode],W=RD.width(el),narrow=W<480;let b='',y=4;
  const parts=[['ttft','First token, median (ms)'],['gap99','Gap between tokens, p99 (ms)'],['longest','Longest gap in a run, median of 3 runs (ms)']];
  parts.forEach(([k,t])=>{b+=T(4,y+12,t,{fs:11.5,w:700});y+=20;const mx=Math.max(...R.map(r=>r[k]))*1.05;
    const h=hbars(W,R.map(r=>({label:r.label,v:r[k],c:r.c,note:F(r[k],r[k]<100?1:0)})),{max:mx,top:y,l:narrow?116:170,rh:17,g:6});b+=h.b;y=h.h+8});
  el.innerHTML=RD.svg(W,y,b,'Measured trade');const C=D.trade_cap||{};$('g7-tr-cap').textContent=C[trMode]||''}
if($('g7-tr-modes'))RD.seg($('g7-tr-modes'),m=>{trMode=m;drawTr()});
on('g7-tr-svg',drawTr);

// ---- section 7: the router, three requests
const RT=[
 {t:'A 6,000-token document question',a:{hit:5800,wait:8000},b:{hit:0,wait:500},win:'a',why:'Only A matches 1,024 tokens or more, so only A is a candidate: A, though its queue is longer. Cache decides.'},
 {t:'A 3,000-token agent prompt',a:{hit:2000,wait:6000},b:{hit:1500,wait:2000},win:'a',why:'Both are candidates; A would compute 1,000 of this prompt\u2019s tokens, B 1,500: A wins, though its queue is three times B\u2019s. Load would only break an exact tie (the legacy path\u2019s pressure guard would pick B: aside).'},
 {t:'A 600-token chat turn',a:{hit:500,wait:3000},b:{hit:0,wait:1000},win:'b',why:'500 matched tokens are under the 1,024 gate: no candidate. Power of two choices: the less loaded replica, B.'}];
function rtrSVG(W,i){const s=RT[i],narrow=W<480;let b='';const l=narrow?84:112,bw=W-l-10;
  b+=T(4,14,esc('Request '+(i+1)+': '+s.t),{fs:12,w:700});
  const tot=Math.max(...RT.map(r=>Math.max(r.a.wait,r.b.wait)))*1.05;
  [['a','Replica A'],['b','Replica B']].forEach(([k,nm],j)=>{const r=s[k],y=30+j*64,w=s.win===k;
    b+=box(2,y-4,W-4,56,w?'color-mix(in srgb,var(--good) 8%,var(--card))':'var(--card)',w?'var(--good)':'var(--line)',8,w?' stroke-width="2"':'');
    b+=T(10,y+14,nm+(w?'  \u2190 chosen':''),{fs:11.5,w:700,fill:w?'var(--good)':'var(--ink)'});
    b+=T(l-6,y+31,'prompt cached',{fs:10,a:'end',fill:'var(--mute)'});
    const pl=+s.t.match(/[\d,]+/)[0].replace(/,/g,''),pw=bw*0.55;b+=box(l,y+22,pw,12,'var(--soft)','var(--line)',2)+box(l,y+22,pw*r.hit/pl,12,'var(--c4)','none',2);
    b+=T(l+pw+5,y+32,F(r.hit)+' of '+F(pl),{fs:10,fill:'var(--ink)'});
    b+=T(l-6,y+47,'queued prefill',{fs:10,a:'end',fill:'var(--mute)'});b+=box(l,y+38,bw*0.55*r.wait/tot,10,'var(--c5)','none',2)+T(l+bw*0.55*r.wait/tot+5,y+47,F(r.wait),{fs:10,fill:'var(--ink)'})});
  return RD.svg(W,30+2*64+4,b,'Router decision '+(i+1))}
if($('g7-rtr-card')){const draw=i=>{$('g7-rtr-svg').innerHTML=rtrSVG(RD.width($('g7-rtr-svg')),i);$('g7-rtr-cap').textContent=RT[i].why};
  const A=RD.anim({card:'g7-rtr-card',ctl:'g7-rtr-ctl',n:RT.length,draw,label:'Router example',ms:5200});RD.onResize(()=>A.redraw())}

// ---- summary: one request's parts, each lit by the section that owns it
on('g7-sum-svg',el=>{const W=RD.width(el),narrow=W<480;const S=[['Router picks a replica','7'],['TokenizerManager: tokens','1'],['Radix tree: match, lock','2, 3'],['Queue order: fcfs or lpm','4'],['Prefill batch alone (or mixed)','5, 6'],['Decode batches, overlapped','5, 6'],['Insert into the tree; evict leaves','2, 3'],['DetokenizerManager: text','1']];
  let b='',y=6;const bw=W-8;S.forEach(([t,s],i)=>{b+=box(4,y,bw,26,i%2?'var(--card)':'var(--soft)','var(--line)',6)+T(14,y+17,esc(t),{fs:narrow?11:12})+T(W-12,y+17,'section '+s,{fs:10.5,a:'end',fill:'var(--mute)'});
    if(i<S.length-1)b+=arrow(W/2,y+26,W/2,y+34);y+=34});
  el.innerHTML=RD.svg(W,y,b,'One request through SGLang')});
})();
