// ---- Lesson 11 (Reading tab): the figures. Data: window.L11D and window.L11P (22_js_l11_data.js, written by src/lesson11/make_l11_data.py). ----
(function(){
const D=window.L11D,P=window.L11P;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(560,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||11.5)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.mono?' font-family="ui-monospace,Menlo,Consolas,monospace"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+' stroke="var(--card,var(--bg))" stroke-width="3" paint-order="stroke" stroke-linejoin="round">'+esc(String(s))+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.arr?' marker-end="url(#l11-arr)"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline fill="none" points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" stroke="'+c+'" stroke-width="'+(o.sw||1.6)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+' stroke-linejoin="round"/>'};
const DEF='<defs><marker id="l11-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,l)};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,pc=x=>Math.round(100*x)+'%',fx3=x=>x.toFixed(3);
const C={clm:'var(--c1)',mlm:'var(--c3)',pre:'var(--c5)',t5:'var(--c4)',mtp:'var(--c6)',leak:'var(--c2)',mute:'var(--mute)',acc:'var(--acc)'};
// a token chip
function chip(x,y,w,h,s,kind){const fill=kind==='m'?'var(--acc2)':kind==='s'?'var(--soft)':'var(--soft)',st=kind==='m'?'var(--acc)':kind==='s'?'var(--c4)':'var(--line)';
  return R(x,y,w,h,fill,{st,sw:kind?1.6:1,rx:5})+T(x+w/2,y+h/2+4,s,{a:'middle',fs:11.5,mono:1,w:kind?700:400})}
// mask card: rows (tokens that ask), cols (tokens they may read), M[i][j] 1 = may read, targets per row; o.pre = prefix length (dashed box)
function maskCard(f,o){if(!f)return;const w=W(f),n=o.cols.length,lw=64,tw=Math.min(150,w*0.3),cell=Math.min(46,(w-lw-tw-20)/n),top=40,h=top+cell*o.rows.length+34;let b='';
  b+=T(lw+cell*n/2,13,'may read (keys)',{a:'middle',fs:10.5,fill:'var(--mute)'});
  o.cols.forEach((c,j)=>{b+=T(lw+cell*j+cell/2,top-8,c,{a:'middle',fs:11,mono:1,w:c==='[MASK]'?700:400,fill:c==='[MASK]'?'var(--acc)':'var(--ink)'})});
  b+=T(4,top-8,'asks',{fs:10.5,fill:'var(--mute)'});
  o.rows.forEach((r,i)=>{const y=top+cell*i;b+=T(lw-6,y+cell/2+4,r,{a:'end',fs:11,mono:1,w:r==='[MASK]'?700:400,fill:r==='[MASK]'?'var(--acc)':'var(--ink)'});
    o.cols.forEach((c,j)=>{const ok=o.M[i][j];b+=R(lw+cell*j+2,y+2,cell-4,cell-4,ok?'var(--acc2)':'var(--soft)',{st:ok?'var(--acc)':'var(--line)',op:ok?1:.6})});
    const t=o.targets[i];b+=T(lw+cell*n+12,y+cell/2+4,t?'→ '+t:'not scored',{fs:11.5,w:t?700:400,fill:t?'var(--c2)':'var(--mute)'})});
  b+=T(lw+cell*n+12,top-8,'target',{fs:10.5,fill:'var(--mute)'});
  if(o.pre)b+=R(lw+1,top+1,cell*o.pre-2,cell*o.pre-2,'none',{st:'var(--c5)',sw:1.8,d:'5 3',rx:4});
  const k=o.M.flat().filter(Boolean).length;b+=T(lw,h-10,k+' of '+(o.M.length*n)+' cells may read'+(o.note?'; '+o.note:''),{fs:11,fill:'var(--mute)'});
  put(f,w,h,b,o.label)}
// horizontal bars: items [{lab, v (mean), pts (runs), c}], o: max, fmt, unit line
function bars(f,items,o){if(!f)return;const w=W(f),lw=Math.min(190,w*0.42),bh=22,gap=10,top=o.top||8,h=top+items.length*(bh+gap)+(o.axis?26:6);let b='';const X=v=>lw+(w-lw-54)*Math.min(v,o.max)/o.max;
  (o.lines||[]).forEach(l=>{b+=L(X(l.v),top-4,X(l.v),h-(o.axis?22:2),'var(--mute)',{d:'4 3'})+T(X(l.v)+(l.left?-3:3),h-(o.axis?24:4),l.lab,{fs:10,fill:'var(--mute)',a:l.left?'end':'start'})});
  items.forEach((it,i)=>{const y=top+i*(bh+gap);if(it.head){b+=T(4,y+bh/2+4,it.head,{fs:11.5,w:700,fill:'var(--mute)'});return}
    b+=T(lw-6,y+bh/2+4,it.lab,{a:'end',fs:11.5});b+=R(lw,y,X(it.v)-lw,bh,it.c,{op:.85});
    (it.pts||[]).forEach(p=>{b+=L(X(p),y-2,X(p),y+bh+2,'var(--ink)',{sw:1.2,op:.7})});
    b+=T(X(Math.max(it.v,...(it.pts||[it.v])))+5,y+bh/2+4,o.fmt(it.v),{fs:11.5,w:700})});
  put(f,w,h,b,o.label)}
// line chart
function axes(o){const {w,h,l,r,t,b}=o,iw=w-l-r,ih=h-t-b;const X=x=>l+(x-o.xmin)/(o.xmax-o.xmin)*iw,Y=y=>t+ih-(y-o.ymin)/(o.ymax-o.ymin)*ih;let s='';
  (o.yt||[]).forEach(v=>{s+=L(l,Y(v),w-r,Y(v),'var(--line)')+T(l-4,Y(v)+4,o.yfmt?o.yfmt(v):v,{a:'end',fs:10.5,fill:'var(--mute)'})});
  (o.xt||[]).forEach(v=>{s+=T(X(v),h-b+14,o.xfmt?o.xfmt(v):v,{a:'middle',fs:10.5,fill:'var(--mute)'})});
  if(o.xl)s+=T(l+iw/2,h-2,o.xl,{a:'middle',fs:11,fill:'var(--mute)'});if(o.yl)s+=T(11,t+ih/2,o.yl,{a:'middle',fs:11,fill:'var(--mute)',rot:-90});return {X,Y,s,iw,ih}}

const toyM=D.toy.masks;
function f1(){maskCard(el('l11-f1'),{rows:['dog','bone','the'],cols:['dog','bone','the'],M:toyM.causal.matrix,targets:['bone','the','(next word)'],label:'Causal mask on the toy'});
  el('l11-f1cap').innerHTML='Rows are the tokens that ask, columns the tokens they may read; a filled cell is allowed. Each row is scored on the token one place to its right (orange). The causal mask lets each token read itself and the tokens before it.';
  const Lk=D.leak;bars(el('l11-f1b'),[{head:'loss while training (last batch)'},{lab:'with the mask',v:mean(Lk.clm_train.map(r=>r[r.length-1][1])),pts:Lk.clm_train.map(r=>r[r.length-1][1]),c:C.clm},{lab:'without the mask',v:mean(Lk.train.map(r=>r[r.length-1][1])),pts:Lk.train.map(r=>r[r.length-1][1]),c:C.leak},
    {head:'loss when writing (held-out, causal)'},{lab:'with the mask',v:mean(Lk.clm),pts:Lk.clm,c:C.clm},{lab:'without the mask',v:mean(Lk.causal),pts:Lk.causal,c:C.leak}],
    {max:12.5,fmt:v=>v<0.1?v.toFixed(3):v.toFixed(v>10?1:2),lines:[{v:Lk.uniform,lab:'same probability for every token: '+Lk.uniform,left:1}],axis:1,label:'Leak: training and writing loss, with and without the mask'});
  el('l11-f1bcap').innerHTML='Wren, three runs each (the bars are the mean, the ticks single runs), loss in nats. Without the mask the training loss falls to '+P.leak_train+', and when it must write it scores '+P.leak_causal+', worse than the dashed line.'}
function f2(){maskCard(el('l11-f2'),{rows:['dog','[MASK]','the'],cols:['dog','[MASK]','the'],M:toyM.both_ways.matrix,targets:['','bone',''],label:'No mask: every token reads every token'});
  el('l11-f2cap').innerHTML='"bone" is hidden behind [MASK]; every token may read every token, and only the hidden place is scored. Its target is not in the input, so reading both ways does not leak.';
  const F=D.fill;bars(el('l11-f2b'),[{head:'fill one hidden token (first guess right)'},{lab:'causal, left side',v:mean(F.clm),pts:F.clm,c:C.clm},{lab:'masked, both sides',v:mean(F.mlm),pts:F.mlm,c:C.mlm},{lab:'causal, 32 passes',v:mean(F.resc),pts:F.resc,c:C.clm},
    {head:'continue a text (first guess right)'},{lab:'causal',v:mean(F.wclm),pts:F.wclm,c:C.clm},{lab:'masked, [MASK] at the end',v:mean(F.wmlm),pts:F.wmlm,c:C.mlm}],{max:1,fmt:pc,label:'Fill a gap against continue a text'});
  el('l11-f2bcap').innerHTML='Share of first guesses that are right on held-out stories; three runs of each wren (ticks), the bar their mean. "32 passes": the causal wren rescoring its 32 likeliest tokens with the text on both sides (the aside on the left; first 512 stories).'}
function f3(){const f=el('l11-f3');maskCard(f,{rows:['dog','bone','the'],cols:['dog','bone','the'],M:toyM.prefix2.matrix,targets:['','the','(next word)'],pre:2,note:'prefix dashed',label:'Prefix mask'});
  const g=document.createElement('div');g.id='l11-f3b';f.appendChild(g);const Q=D.prefix;
  bars(g,[{head:'loss on the second half (lower is better)'},{lab:'causal wren',v:mean(Q.clm),pts:Q.clm,c:C.clm},{lab:'prefix LM, prefix of 128',v:mean(Q.prefix),pts:Q.prefix,c:C.pre}],{max:2.1,fmt:fx3,label:'Second-half loss'});
  el('l11-f3cap').innerHTML='Top: "dog bone" is the prefix (dashed): both read each other; "the" reads all three. Only the tokens after the prefix are scored. Bottom: next-token loss on tokens 128 to 256 of 2,048 held-out stories, three runs each.'}
function f4(){const f=el('l11-f4');if(!f)return;const w=W(f),h=300,cw=Math.min(84,w/5);let b='';const X=D.toy.cross;
  // encoder
  b+=R(8,10,w-16,92,'none',{st:'var(--line)',d:'4 3',rx:8})+T(16,28,'encoder: reads "dog bone" both ways',{fs:11,fill:'var(--mute)'});
  const ex=[w*0.3,w*0.7],ey=48;b+=chip(ex[0]-cw/2,ey,cw,26,'dog')+chip(ex[1]-cw/2,ey,cw,26,'bone');
  b+=T(ex[0],ey+42,'(0, 2)',{a:'middle',fs:11,mono:1})+T(ex[1],ey+42,'(2, 0)',{a:'middle',fs:11,mono:1});
  // decoder
  const dy=196;b+=R(8,170,w-16,120,'none',{st:'var(--line)',d:'4 3',rx:8})+T(16,286,'decoder: writing, current token "the" (1, 0)',{fs:11,fill:'var(--mute)'});
  b+=chip(w/2-cw/2,dy,cw,26,'the','m');
  X.weights.forEach((wt,i)=>{b+=L(w/2,dy,ex[i],ey+48,'var(--acc)',{sw:1+6*wt,op:.8});const mx=(w/2+ex[i])/2,my=(dy+ey+48)/2;
    b+=T(mx+(i?16:-16),my,'score '+X.scores[i]+', weight '+wt.toFixed(3),{a:i?'start':'end',fs:11,w:700,fill:'var(--acc)'})});
  b+=T(w/2,dy+48,'brings back ('+X.brings_back[0].toFixed(3)+', '+X.brings_back[1].toFixed(3)+')',{a:'middle',fs:12,w:700});
  b+=T(w/2,dy+66,'added to the decoder token\'s stream',{a:'middle',fs:11,fill:'var(--mute)'});
  put(f,w,h,b,'Cross-attention by hand on the toy');
  el('l11-f4cap').innerHTML='The decoder token\'s query (1, 0) is scored against the encoder\'s two vectors: 0 for "dog", 2 for "bone"; softmax gives '+P.x_w0+' and '+P.x_w1+' (line thickness). Every decoder token may read every encoder token: cross-attention has no mask. The encoder\'s vectors are computed once, and every decoder block reads them.'}
function f5(){const f=el('l11-f5');if(!f)return;const w=W(f),h=118,cw=Math.min(70,(w-90)/3.4);let b='';
  b+=T(4,30,'encoder reads',{fs:11,fill:'var(--mute)'});['dog','<X>','the'].forEach((t,i)=>{b+=chip(92+i*(cw+6),12,cw,26,t,t==='<X>'?'s':'')});
  b+=T(4,82,'decoder writes',{fs:11,fill:'var(--mute)'});['<X>','bone','<Y>'].forEach((t,i)=>{b+=chip(92+i*(cw+6),64,cw,26,t,t[0]==='<'?'s':'');b+=T(92+i*(cw+6)+cw/2,108,'target',{a:'middle',fs:10,fill:'var(--c2)'})});
  put(f,w,h,b,'Span corruption on the toy');
  el('l11-f5cap').innerHTML='"bone" is cut and replaced by the sentinel &lt;X&gt;. The decoder writes the sentinel, the cut tokens, and a last sentinel &lt;Y&gt;; all three are targets.';
  const g=el('l11-f5b'),w2=W(g),h2=210,A=axes({w:w2,h:h2,l:36,r:10,t:12,b:32,xmin:0,xmax:200,ymin:1,ymax:4.2,yt:[1,1.5,2,2.5,3,3.5,4],xt:[0,50,100,150,200],xl:'training tokens (millions)',yl:'training loss'});let s=A.s;
  const tok=st=>st*64*256/1e6;
  D.t5.rows200.forEach(rs=>{s+=PL(rs.map(([st,l])=>[A.X(tok(st)),A.Y(Math.min(l,4.2))]),C.t5,{sw:1.2,op:.8})});
  D.t5.mlm200.forEach(rs=>{s+=PL(rs.map(([st,l])=>[A.X(tok(st)),A.Y(Math.min(l,4.2))]),C.mlm,{sw:1.2,op:.7})});
  s+=L(A.X(50),12,A.X(50),h2-32,'var(--mute)',{d:'4 3'})+T(A.X(50)+4,24,'50 million: the shorter runs end here',{fs:10.5,fill:'var(--mute)'});
  s+=T(A.X(150),A.Y(2.35),'encoder-decoder',{a:'middle',fs:11.5,w:700,fill:C.t5})+T(A.X(70),A.Y(1.2),'masked wren',{a:'middle',fs:11.5,w:700,fill:C.mlm});
  put(g,w2,h2,s,'Training loss of the encoder-decoder and the masked wren over 200 million tokens');
  el('l11-f5bcap').innerHTML='Training loss on each batch, every 250 steps, of the 200-million-token runs (three each). The encoder-decoder\'s loss counts its 52 targets per text, sentinels included; the masked wren\'s, its hidden tokens. One encoder-decoder run of three falls, after about '+P.t5_late+' million tokens, to '+P.t5x4_ok_end+'; the other two end at '+P.t5x4_fail_end+'.'}
function f6(){const f=el('l11-f6');if(!f)return;const w=W(f),h=120,cw=Math.min(70,(w-30)/4);let b='';const x0=12;
  ['dog','bone','the'].forEach((t,i)=>{b+=chip(x0+i*(cw+16),70,cw,26,t,i===0?'m':'')});
  const cx=x0+cw/2,x1=x0+(cw+16)+cw/2,x2=x0+2*(cw+16)+cw/2,arc=(xa,xb,hgt,c)=>'<path d="M'+r1(xa)+',68 Q'+r1((xa+xb)/2)+','+r1(68-hgt)+' '+r1(xb)+',68" fill="none" stroke="'+c+'" stroke-width="1.8" marker-end="url(#l11-arr)"/>';
  b+=arc(cx+6,x1,34,'var(--c1)')+arc(cx-6,x2,96,'var(--c6)');
  b+=T((cx+x1)/2,46,'main: next',{a:'middle',fs:11,w:700,fill:'var(--c1)'})+T((cx+x2)/2,12,'module: after next',{a:'middle',fs:11,w:700,fill:'var(--c6)'});
  b+=T(x0,114,'at place 1 ("dog"), two targets: "bone" and "the"',{fs:11,fill:'var(--mute)'});
  put(f,w,h,b,'Multi-token prediction on the toy');
  el('l11-f6cap').innerHTML='The main output is scored on the next token; the module, told "bone", on the token after it.';
  const M=D.mtp;bars(el('l11-f6b'),[{head:'held-out loss of the main output (lower is better)'},{lab:'plain, 50M tokens',v:mean(M.clm),pts:M.clm,c:C.clm},{lab:'with the module, 50M',v:mean(M.mtp),pts:M.mtp,c:C.mtp},{lab:'plain, same computation',v:mean(M.clm_eq),pts:M.clm_eq,c:C.clm}],
    {max:1.9,fmt:fx3,label:'Main-output loss with and without the module'});
  el('l11-f6bcap').innerHTML='Three runs each (ticks). The module did not change the main loss beyond the runs\' spread; given the module\'s '+P.mtp_pct+' extra computation as more tokens instead, the plain wren reaches '+P.clmeq_loss+'. The module\'s guess agrees with the main model\'s next choice '+P.mtp_agree+' of the time.'}
function f7(){const f=el('l11-f7');if(!f)return;const Pr=D.probe;if(!Pr||!Pr.clm){f.innerHTML='<p class="small mute">(probe runs pending)</p>';return}
  const w=W(f),pw=w<420?w:(w-10)/2,ph=158,keys=[['current','which token is this?'],['next','which token comes next?'],['previous','which came before?'],['position','at which place?']];let html='';
  const one=(k,t)=>{const A=axes({w:pw,h:ph,l:34,r:8,t:28,b:28,xmin:0,xmax:6,ymin:0,ymax:1,yt:[0,.5,1],yfmt:v=>Math.round(v*100)+'%',xt:[0,1,2,3,4,5,6],xl:'after block'});let s=A.s+T(4,13,t,{fs:11.5,w:700});
    [['random','var(--mute)','5 3'],['clm',C.clm,''],['mlm',C.mlm,'']].forEach(([v,c,d])=>{if(!Pr[v])return;s+=PL(Pr[v][k].map((y,i)=>[A.X(i),A.Y(y)]),c,{sw:v==='random'?1.3:2,d})});
    return RD.svg(r1(pw),ph,s,'Probe accuracy by depth: '+t)};
  keys.forEach(([k,t])=>{html+='<div style="display:inline-block;width:'+r1(pw)+'px;vertical-align:top">'+one(k,t)+'</div>'});
  f.innerHTML='<div class="l11-legend"><span><i style="background:'+C.clm+'"></i>causal wren</span><span><i style="background:'+C.mlm+'"></i>masked wren</span><span><i style="background:var(--mute)"></i>untrained wren (dashed)</span></div>'+html;
  el('l11-f7cap').innerHTML='Share of 25,600 held-out tokens for which a linear probe, fitted at that depth, names the right answer; 0 is before the first block (the token\'s row plus its place row). Mean of three runs of each model. Across runs the lines differ by at most '+P.pr_other_sp+' points, except the causal wren\'s previous-token line, which differs by up to '+P.pr_clm_prev_sp+' points: its shape is not read.'}
const all=()=>{f1();f2();f3();f4();f5();f6();f7()};
RD.onRender(all);RD.onResize(all);all();
})();
