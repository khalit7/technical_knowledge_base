// ---- Lesson 9's figures (Reading tab): the puzzle, the file layout, one Q8_0 block, one Q4_K super-block and the recipe,
// the bandwidth rule on the CPU, partial offload, llama-server's memory, Macs on the rule, the summary chart.
// Static diagrams (no animation: nothing here changes over time); measured numbers come from window.L9
// (22_js_l9_data.js, written by src/code/l9_numbers.py from src/runs/ and src/inputs/).
(function(){
const $=id=>document.getElementById(id),T=RD.t,esc=RD.esc;
const D=window.L9||{};
const F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const box=(x,y,w,h,fill,stroke,rx,extra)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,+w).toFixed(1)+'" height="'+Math.max(0,+h).toFixed(1)+'" rx="'+(rx==null?4:rx)+'" fill="'+fill+'" stroke="'+(stroke||'none')+'"'+(extra||'')+'/>';
const line=(x1,y1,x2,y2,c,w,dash)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(w||1.2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const dot=(x,y,r,c,extra)=>'<circle cx="'+(+x).toFixed(1)+'" cy="'+(+y).toFixed(1)+'" r="'+r+'" fill="'+c+'"'+(extra||'')+'/>';
const C={cpu:'var(--c1)',gpu:'var(--c2)',split:'var(--c3)',q6:'var(--c4)',q4:'var(--c2)',f32:'var(--c5)',kv:'var(--c3)',mac:'var(--c4)'};
const put=(el,W,h,b,lab)=>{el.innerHTML=RD.svg(W,Math.ceil(h),b,lab)};
function legend(items,x,y,W){let b='',lx=x,ly=y;items.forEach(it=>{const w=it.l.length*6.2+26;if(lx+w>W&&lx>x){lx=x;ly+=16}
  b+=(it.line?line(lx,ly-4,lx+14,ly-4,it.c,2,it.dash):box(lx,ly-10,12,10,it.c,'none',2,it.op?' opacity="'+it.op+'"':''))+T(lx+18,ly,esc(it.l),{fs:11,fill:'var(--mute)'});lx+=w});return {b,y:ly+8}}
// horizontal bars, optionally on a log scale
function hbars(W,rows,o){o=o||{};const narrow=W<460,l=o.l||(narrow?118:160),r=62,rh=19,g=8,top=o.top||0;
  const mx=o.max||Math.max(...rows.map(x=>x.v))*1.05,mn=o.min||1,lg=!!o.log;
  const sx=v=>lg?(W-l-r)*Math.log(v/mn)/Math.log(mx/mn):(W-l-r)*v/mx;let b='';
  if(lg){[1,10,100].filter(v=>v>=mn&&v<=mx).forEach(v=>{const x=l+sx(v);b+=line(x,top-2,x,top+rows.length*(rh+g),'var(--line)',1,'2 3')+T(x,top+rows.length*(rh+g)+12,F(v),{fs:10,a:'middle',fill:'var(--mute)'})})}
  rows.forEach((x,i)=>{const y=top+i*(rh+g),w=Math.max(2,sx(x.v));
    b+=T(l-6,y+rh/2+4,esc(x.label),{fs:narrow?10.5:11.5,a:'end'});
    if(x.ghost!=null)b+=box(l,y,sx(x.ghost),rh,'var(--soft)','var(--line)',3);
    b+=box(l,y+(x.ghost!=null?4:0),w,rh-(x.ghost!=null?8:0),x.c||C.cpu,'none',3);
    b+=T(l+Math.max(w,x.ghost!=null?sx(x.ghost):0)+5,y+rh/2+4,esc(x.note!=null?x.note:F(x.v,1)),{fs:11,w:600})});
  return {b,h:top+rows.length*(rh+g)+(lg?16:0)}}

// ---- opening: one user's tokens a second, five ways (log scale)
on('l9-puz',el=>{const P=D.puz;if(!P)return;const W=RD.width(el);
  const a=hbars(W,P.map(r=>({label:r.label,v:r.v,c:C[r.k],note:F(r.v,r.v<100?1:0)+' tok/s'})),{log:true,min:1,max:500,top:6});
  let b=a.b+T(W-4,a.h+14,'tokens a second, one user (log scale)',{fs:10.5,a:'end',fill:'var(--mute)'});
  put(el,W,a.h+20,b,'Tokens a second for one user: CPU with three files, a split model, and the GPU')});

// ---- section 1: the GGUF file in three parts (header to scale in a zoomed strip)
on('l9-layout',el=>{const L=D.layout;if(!L)return;const W=RD.width(el),pad=6;let b='',y=14;
  const fileGB=L.file/1e9,dataB=L.file-L.hdr;
  b+=T(pad,y,'The whole file, '+F(fileGB,2)+' GB, to scale',{fs:11.5,w:700});y+=8;
  const sx=v=>(W-2*pad)*v/L.file;
  b+=box(pad,y,Math.max(2,sx(L.hdr)),26,'var(--c5)','none',2)+box(pad+sx(L.hdr),y,sx(dataB),26,'var(--c2)','none',2,' opacity="0.75"');
  b+=T(pad+sx(L.hdr)+8,y+17,'tensors: '+F(dataB/1e9,2)+' GB',{fs:11.5,fill:'#fff',w:600});y+=44;
  b+=T(pad,y,'Zoom on the header, '+F(L.hdr/1e6,2)+' MB',{fs:11.5,w:700});y+=8;
  const hx=v=>(W-2*pad)*v/L.hdr,tokx=hx(L.tok);
  b+=box(pad,y,hx(40),26,'var(--c1)','none',2)+box(pad+hx(40),y,tokx,26,'var(--c5)','none',2)+box(pad+hx(40)+tokx,y,Math.max(3,hx(L.hdr-L.tok-40)),26,'var(--c3)','none',2);
  b+=T(pad+8,y+17,'tokenizer: '+F(100*L.tok/L.hdr,1)+'% of the header',{fs:11.5,fill:'#fff',w:600});y+=40;
  const lg=legend([{c:'var(--c1)',l:'magic, version, counts (24 bytes)'},{c:'var(--c5)',l:'metadata (tokenizer, template, shapes)'},{c:'var(--c3)',l:'tensor table'},{c:'var(--c2)',l:'tensor bytes',op:0.75}],pad,y,W);
  b+=lg.b;y=lg.y;
  b+=T(pad,y+8,'First tensors in the data:',{fs:10.5,fill:'var(--mute)'});y+=8;
  L.parts.forEach(p=>{y+=15;b+=T(pad+10,y,esc(p.name+' ('+p.type+', '+(p.bytes<1e6?F(p.bytes/1e3)+' kB':F(p.bytes/1e6)+' MB')+')'),{fs:10.5,fill:'var(--mute)'})});
  put(el,W,y+8,b,'The GGUF file: a small header, mostly tokenizer, then the tensors')});

// a block of weights: grey bars = original, dots = decoded; bands for sub-blocks
function blockFig(el,orig,deq,o){o=o||{};const W=RD.width(el),n=orig.length,pad=8,H=o.h||170,top=16,base=top+H/2;
  const mx=Math.max(...orig.map(Math.abs),...deq.map(Math.abs))*1.08,sy=v=>base-(H/2-6)*v/mx,bw=(W-2*pad-30)/n,x0=pad+30;let b='';
  if(o.bands){for(let s=0;s<n/32;s++){if(s%2===0)b+=box(x0+s*32*bw,top,32*bw,H,'var(--soft)','none',0)}}
  b+=line(x0,base,W-pad,base,'var(--line)',1);
  b+=T(x0-4,sy(mx/1.08)+4,'+'+F(mx/1.08,3),{fs:9.5,a:'end',fill:'var(--mute)'})+T(x0-4,sy(-mx/1.08)+4,'−'+F(mx/1.08,3),{fs:9.5,a:'end',fill:'var(--mute)'});
  orig.forEach((v,i)=>{const x=x0+i*bw;b+=box(x+bw*0.15,Math.min(sy(v),base),Math.max(0.5,bw*0.7),Math.abs(sy(v)-base),'var(--mute)','none',0,' opacity="0.45"')});
  deq.forEach((v,i)=>{const x=x0+(i+0.5)*bw;b+=dot(x,sy(v),Math.max(1.4,Math.min(3.2,bw*0.32)),o.c||'var(--c1)')});
  if(o.hl!=null){const x=x0+(o.hl+0.5)*bw;b+=line(x,top,x,top+H,'var(--acc)',1,'3 2')}
  const lg=legend([{c:'var(--mute)',l:'published bf16',op:0.45},{c:o.c||'var(--c1)',l:o.lab||'decoded'}],x0,top+H+16,W);b+=lg.b;
  put(el,W,lg.y+2,b,o.aria||'A block of weights before and after quantization')}

// ---- section 2: one Q8_0 block
on('l9-q8fig',el=>{const Q=D.q8;if(!Q)return;blockFig(el,Q.orig,Q.deq,{c:'var(--c1)',lab:'Q8_0, read back (d × code)',hl:0,aria:'32 weights and their Q8_0 values'})});

// ---- section 3: one Q4_K super-block (zoom 32 / 256), its 144 bytes, the recipe
let zoom=32;
on('l9-q4fig',el=>{const Q=D.q4;if(!Q)return;blockFig(el,Q.orig.slice(0,zoom),Q.deq.slice(0,zoom),{c:'var(--c2)',lab:'Q4_K, read back (d·s·code − dmin·m)',bands:zoom>32,hl:zoom===32?0:null,aria:'Weights of one Q4_K super-block, before and after'})});
document.querySelectorAll('#t-read [data-z]').forEach(bt=>bt.addEventListener('click',()=>{zoom=+bt.dataset.z;
  document.querySelectorAll('#t-read [data-z]').forEach(x=>x.classList.toggle('on',x===bt));const el=$('l9-q4fig');if(el&&D.q4)blockFig(el,D.q4.orig.slice(0,zoom),D.q4.deq.slice(0,zoom),{c:'var(--c2)',lab:'Q4_K, read back (d·s·code − dmin·m)',bands:zoom>32,hl:zoom===32?0:null})}));
on('l9-q4lay',el=>{const Q=D.q4;if(!Q)return;const W=RD.width(el),pad=6,parts=[{n:'d',b:2,c:'var(--c1)'},{n:'dmin',b:2,c:'var(--c5)'},{n:'8 scales + 8 mins, 6 bits each',b:12,c:'var(--c3)'},{n:'256 codes, 4 bits each',b:128,c:'var(--c2)'}];
  let b='',x=pad;const sx=v=>(W-2*pad)*v/144;
  b+=T(pad,12,'The super-block\'s 144 bytes, to scale',{fs:11.5,w:700});
  parts.forEach(p=>{const w=sx(p.b);b+=box(x,20,w,24,p.c,'var(--card)',2,' opacity="0.85"');if(w>60)b+=T(x+w/2,36,esc(p.n+' ('+p.b+' B)'),{fs:10.5,a:'middle',fill:'#fff',w:600});x+=w});
  const lg=legend(parts.slice(0,3).map(p=>({c:p.c,l:p.n+' ('+p.b+' B)'})),pad,62,W);b+=lg.b;
  b+=T(pad,lg.y+8,'First bytes: '+Q.hex.split(' ').slice(0,20).join(' ')+' ...',{fs:10.5,fill:'var(--mute)'});
  put(el,W,lg.y+16,b,'Layout of a Q4_K super-block')});
on('l9-mix',el=>{const M=D.mix;if(!M)return;const W=RD.width(el),pad=6,tot=M.reduce((s,m)=>s+m.gb,0),col={Q4_K:'var(--c2)',Q6_K:'var(--c4)',F32:'var(--c5)'};
  let b=T(pad,12,'The Q4_K_M file\'s tensors by type, '+F(tot,2)+' GB',{fs:11.5,w:700}),x=pad;const sx=v=>(W-2*pad)*v/tot;
  M.slice().sort((a,c)=>c.gb-a.gb).forEach(m=>{const w=Math.max(2,sx(m.gb));b+=box(x,20,w,24,col[m.type]||'var(--c6)','var(--card)',2);if(w>90)b+=T(x+w/2,36,m.type+': '+F(m.gb,2)+' GB',{fs:10.5,a:'middle',fill:'#fff',w:600});x+=w});
  const lg=legend(M.map(m=>({c:col[m.type],l:m.type+': '+m.n+' tensors, '+F(m.gb,m.gb<0.01?4:2)+' GB'})),pad,62,W);
  put(el,W,lg.y+2,b+lg.b,'Tensors of the Q4_K_M file by type')});

// ---- section 4: ceilings and measured speeds on the CPU; the thread sweep
on('l9-bwfig',el=>{const B=D.bw;if(!B)return;const W=RD.width(el);
  const a=hbars(W,B.rows.map(r=>({label:r.file+' ('+F(r.gb,2)+' GB)',v:r.cpu,ghost:r.cceil,c:C.cpu,note:F(r.cpu,2)+' of '+F(r.cceil,1)})),{top:20,max:Math.max(...B.rows.map(r=>r.cceil))*1.12});
  let b=T(4,12,'CPU, tokens a second: measured (bar) in its ceiling (frame)',{fs:11.5,w:700})+a.b;
  put(el,W,a.h+4,b,'CPU speeds against their bandwidth ceilings')});
on('l9-thr',el=>{const B=D.bw;if(!B)return;const W=RD.width(el),pad=8,l=40,H=130,top=24;
  const mx=B.thr_ceil*1.15,xs=B.thr.map(t=>t.t),sx=i=>l+(W-l-pad-10)*i/(xs.length-1),sy=v=>top+H-H*v/mx;let b=T(pad,12,'The 4-bit file on the CPU by threads, tokens a second',{fs:11.5,w:700});
  [0,5,10].forEach(v=>{b+=line(l,sy(v),W-pad,sy(v),'var(--line)',1,'2 3')+T(l-5,sy(v)+4,F(v),{fs:10,a:'end',fill:'var(--mute)'})});
  b+=line(l,sy(B.thr_ceil),W-pad,sy(B.thr_ceil),'var(--ink)',1.4,'5 3')+T(l+6,sy(B.thr_ceil)-5,'ceiling '+F(B.thr_ceil,1),{fs:10.5,fill:'var(--mute)'});
  let p='';B.thr.forEach((t,i)=>{p+=(i?'L':'M')+sx(i).toFixed(1)+' '+sy(t.v).toFixed(1)});b+='<path d="'+p+'" fill="none" stroke="'+C.cpu+'" stroke-width="2"/>';
  B.thr.forEach((t,i)=>{b+=dot(sx(i),sy(t.v),4,C.cpu)+T(sx(i),sy(t.v)-8,F(t.v,1),{fs:10.5,a:'middle',w:600})+T(sx(i),top+H+14,t.t+(i?'':' thread')+(i===xs.length-1?' threads':''),{fs:10,a:'middle',fill:'var(--mute)'})});
  put(el,W,top+H+22,b,'Speed by number of threads')});

// ---- section 5: partial offload sweep
on('l9-offfig',el=>{const O=D.off;if(!O)return;const W=RD.width(el),pad=8,l=44,narrow=W<460;
  const rows=O.rows,xs=rows.map(r=>r.ngl===99?29:r.ngl),sx=v=>l+(W-l-pad-8)*v/29;
  // panel 1: milliseconds a token (the sum of the two reads: a near-straight line); panel 2: tokens a second (1 / that time)
  const panel=(top,H,mx,ticks,title,val,lab)=>{const sy=v=>top+H-H*v/mx;let b=T(pad,top-10,title,{fs:11.5,w:700});
    ticks.forEach(v=>{b+=line(l,sy(v),W-pad,sy(v),'var(--line)',1,'2 3')+T(l-5,sy(v)+4,F(v),{fs:10,a:'end',fill:'var(--mute)'})});
    let p='';rows.forEach((r,i)=>{p+=(i?'L':'M')+sx(xs[i]).toFixed(1)+' '+sy(val(r,true)).toFixed(1)});b+='<path d="'+p+'" fill="none" stroke="var(--mute)" stroke-width="1.6" stroke-dasharray="5 3"/>';
    rows.forEach((r,i)=>{const v=val(r,false);b+=dot(sx(xs[i]),sy(v),4.2,r.ngl===16?C.split:C.gpu);if(lab(r,i))b+=T(sx(xs[i]),sy(v)-8,F(v,v<100?1:0),{fs:10,a:'middle',w:600})});
    return b};
  let top=22,b=panel(top,120,90,[0,40,80],'Milliseconds a token',(r,p)=>1000/(p?r.pred:r.tg),(r,i)=>(!narrow||i%2===0)&&r.ngl<28);
  top+=120+40;b+=panel(top,150,320,[0,100,200,300],'Tokens a second (1 \u00f7 the time above)',(r,p)=>p?r.pred:r.tg,(r,i)=>!narrow||i%2===0||i===rows.length-1);
  xs.forEach(v=>{if(!narrow||v%8===0||v===29)b+=T(sx(v),top+150+14,String(v),{fs:10,a:'middle',fill:'var(--mute)'})});
  b+=T(W-pad,top+150+28,'parts on the card (of 29)',{fs:10.5,a:'end',fill:'var(--mute)'});
  let y=top+150+44;b+=T(l,y,'GB of weights on the card:',{fs:10.5,fill:'var(--mute)'});y+=6;
  rows.forEach((r,i)=>{const h=26*r.gpu_gb/O.tot_gb;b+=box(sx(xs[i])-5,y+26-h,10,h,C.gpu,'none',1,' opacity="0.55"')});y+=40;
  const lg=legend([{c:C.gpu,l:'measured'},{c:C.split,l:'-ngl 16'},{c:'var(--mute)',l:'sum of the two reads',line:true,dash:'5 3'}],pad,y,W);
  put(el,W,lg.y+2,b+lg.b,'Partial offload: time a token and tokens a second against parts on the GPU')});

// ---- section 6: the card's memory under llama-server by context length
let ctxSel=null;
function memDraw(){const el=$('l9-memfig'),M=D.mem;if(!el||!M)return;const ctx=ctxSel||M.ctx,W=RD.width(el),pad=6;
  const kv=ctx*M.kv_per_tok_mib,parts=[{n:'weights',v:M.model,c:'var(--c2)'},{n:'KV cache',v:kv,c:C.kv},{n:'work space',v:M.compute,c:'var(--c5)'}],tot=parts.reduce((s,p)=>s+p.v,0),card=M.card_gib*1024;
  let b=T(pad,12,'GPU memory at '+F(ctx)+' tokens of context:',{fs:11.5,w:700})+T(pad,28,F(tot)+' MiB of the card\'s '+F(card)+' MiB',{fs:11.5,fill:'var(--mute)'}),x=pad;const sx=v=>(W-2*pad)*v/card;
  b+=box(pad,36,W-2*pad,28,'var(--soft)','var(--line)',3);
  parts.forEach(p=>{const w=sx(p.v);b+=box(x,36,Math.max(2,w),28,p.c,'var(--card)',2);if(w>70)b+=T(x+w/2,54,esc(p.n),{fs:10.5,a:'middle',fill:'#fff',w:600});x+=w});
  const lg=legend(parts.map(p=>({c:p.c,l:p.n+': '+F(p.v)+' MiB'})),pad,82,W);
  put(el,W,lg.y+2,b+lg.b,'llama-server GPU memory budget')}
on('l9-memfig',()=>memDraw());
document.querySelectorAll('#l9-memb [data-c]').forEach(bt=>bt.addEventListener('click',()=>{ctxSel=+bt.dataset.c;document.querySelectorAll('#l9-memb [data-c]').forEach(x=>x.classList.toggle('on',x===bt));memDraw()}));

// ---- section 7 and the summary: tokens a second against bandwidth (log-log), the ceiling as a line
function rule(el,o){const A=D.ap;if(!A)return;const W=RD.width(el),pad=8,l=44,narrow=W<460,top=narrow?34:20,H=o.h||220;
  const pts=A.rows.map(r=>({x:o.ceilX?r.bw/A.gb:r.bw,y:r.tg,c:C.mac,lab:r.chip})).concat(A.desk.map(d=>({x:o.ceilX?d.bw/d.gb:d.bw,y:d.tg,c:d.name==='RTX 5090'?C.gpu:C.cpu,lab:d.name})));
  if(o.extra)o.extra.forEach(p=>pts.push(p));
  const xlo=o.ceilX?2:30,xhi=o.ceilX?600:2500,ylo=2,yhi=600;
  const sx=v=>l+(W-l-pad-6)*Math.log(v/xlo)/Math.log(xhi/xlo),sy=v=>top+H-H*Math.log(v/ylo)/Math.log(yhi/ylo);
  let b=narrow?T(pad,12,o.t1,{fs:11.5,w:700})+T(pad,26,o.t2,{fs:11.5,w:700}):T(pad,12,o.t1+' '+o.t2,{fs:11.5,w:700});
  [10,100].forEach(v=>{b+=line(l,sy(v),W-pad,sy(v),'var(--line)',1,'2 3')+T(l-5,sy(v)+4,F(v),{fs:10,a:'end',fill:'var(--mute)'})});
  (o.ceilX?[10,100]:[100,1000]).forEach(v=>{b+=line(sx(v),top,sx(v),top+H,'var(--line)',1,'2 3')+T(sx(v),top+H+14,F(v),{fs:10,a:'middle',fill:'var(--mute)'})});
  const cx=v=>o.ceilX?v:v/A.gb;b+=line(sx(xlo),sy(Math.max(ylo,cx(xlo))),sx(xhi),sy(Math.min(yhi,cx(xhi))),'var(--ink)',1.3,'5 3');
  pts.forEach(p=>{b+=dot(sx(p.x),sy(p.y),4,p.c,' opacity="0.9"')});
  const lab=narrow?(o.ceilX?['M1','desk CPU','RTX 5090']:['M1','M5 Ultra','desk CPU','RTX 5090']):['M1','M1 Pro','M2 Ultra','M4 Max','M5 Max','M5 Ultra','desk CPU','RTX 5090'];
  pts.filter(p=>lab.includes(p.lab)).forEach(p=>{const x=sx(p.x),r=x+8+p.lab.length*5.8>W;b+=T(r?x-7:x+6,sy(p.y)+(r?-6:4),esc(p.lab),{fs:10,a:r?'end':null,fill:'var(--ink)'})});
  b+=T(W-pad,top+H+28,o.xl,{fs:10.5,a:'end',fill:'var(--mute)'});
  const lg=legend([{c:C.mac,l:'Macs (published, Llama 2 7B Q4_0)'},{c:C.cpu,l:'desk CPU'},{c:C.gpu,l:'RTX 5090'},{c:'var(--ink)',l:'ceiling',line:true,dash:'5 3'}],pad,top+H+46,W);
  put(el,W,lg.y+2,b+lg.b,o.t1+' '+o.t2)}
on('l9-apfig',el=>rule(el,{t1:'Tokens a second (y) against bandwidth,',t2:'GB/s (x), log scales',xl:'bandwidth, GB/s'}));
on('l9-sumfig',el=>{const B=D.bw;const ex=B?B.rows.filter(r=>r.file!=='Q4_K_M').flatMap(r=>[{x:r.cceil,y:r.cpu,c:C.cpu,lab:''},{x:r.gceil,y:r.gpu,c:C.gpu,lab:''}]):[];
  rule(el,{ceilX:true,extra:ex,t1:'Measured tokens a second (y) against',t2:'the ceiling (x), log scales',xl:'ceiling = bandwidth ÷ bytes a step reads'})});
})();
