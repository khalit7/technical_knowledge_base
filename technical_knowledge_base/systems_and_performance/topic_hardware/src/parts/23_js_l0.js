// ---- Lesson 0 (Reading tab): the figures. Data: window.L0D (22_js_l0_data.js, from src/lesson0/l0_numbers.py) and
// window.HWW_FIG (the course's world/figdata.js); shared figures drawn by window.HWWD (world/world_draw.js).
(function(){
const D=window.L0D,F=window.HWW_FIG||{},H=window.HWWD;if(!D||!H)return;
const el=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,b,label)=>'<svg class="hwwd l0-figsvg" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label)+'">'+b+'</svg>';
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const fmt=H.fmt;
const RUNGS=H.RUNGS;  // the world's ladder (its memory rung already says 32 GiB)

// 1. the zoom ladder, one rung per step
const ladder=RD.anim({card:'l0-ladc',ctl:'l0-ladk',n:8,ms:4200,label:'Level',list:'sx-l0-lad',
  draw(i){const f=el('l0-ladf');H.draw(f,'zoomLadder',{width:W(f),rungs:RUNGS,hl:i===0?[]:[i-1]});const s=f.querySelector('svg');if(s)s.classList.add('rd-new')}});

// 2. the weights map: blocks to scale by bytes
function wmap(){const f=el('l0-wmf');if(!f)return;const w=W(f),narrow=w<520,pad=8,bw=w-2*pad;
  const total=D.weight_mb+D.cache_mb;const perPx=(narrow?400:380)/total;let y=pad,b='';
  const blk=(mb,lab,sub,c,op)=>{const h=Math.max(3,mb*perPx);b+='<rect x="'+pad+'" y="'+r1(y)+'" width="'+r1(bw)+'" height="'+r1(h)+'" rx="3" fill="'+c+'" opacity="'+(op||0.85)+'" stroke="var(--card)" stroke-width="1"/>';
    if(lab&&h>=16)b+=T(pad+8,y+Math.min(h/2+4,16),lab,{fs:12,w:600,fill:'#fff'});if(sub&&h>=34)b+=T(pad+8,y+32,sub,{fs:11,fill:'#fff'});y+=h};
  // input lookup: one row only (drawn as a thin line), then the 24 layers, then the output layer, then the cache
  b+=T(pad,y+11,'input lookup: one 1.8 KB row of the 272 MB table',{fs:11,fill:'var(--mute)'});y+=16;
  for(let i=0;i<D.layers;i++){const h=D.per_layer_mb*perPx;const mlp=h*0.88;
    b+='<rect x="'+pad+'" y="'+r1(y)+'" width="'+r1(bw)+'" height="'+r1(h-mlp)+'" fill="var(--c2)" opacity="0.85"/>';
    b+='<rect x="'+pad+'" y="'+r1(y+h-mlp)+'" width="'+r1(bw)+'" height="'+r1(mlp)+'" fill="var(--c1)" opacity="0.8" stroke="var(--card)" stroke-width="0.6"/>';
    if(i===0)b+=T(pad+bw-6,y+h/2+4,'layer 1: '+fmt(D.per_layer_mb)+' MB',{fs:11,a:'end',fill:'#fff',w:600});
    if(i===D.layers-1)b+=T(pad+bw-6,y+h/2+4,'layer 24',{fs:11,a:'end',fill:'#fff',w:600});
    y+=h}
  const by=y-D.body_mb*perPx,my=by+D.body_mb*perPx/2,l2='each: attention (orange), then the MLP (blue)';
  b+='<rect x="'+(pad+4)+'" y="'+r1(my-17)+'" width="'+r1(Math.min(bw-8,tw(l2)*0.96+16))+'" height="40" rx="6" fill="var(--card)" opacity="0.92"/>';
  b+=T(pad+12,my,'24 layers: '+fmt(D.body_mb)+' MB',{fs:13,w:700});
  b+=T(pad+12,my+16,l2,{fs:11,fill:'var(--mute)'});
  blk(D.emb_mb,'output layer: '+fmt(D.emb_mb)+' MB','scores all 151,936 vocabulary tokens','var(--c3)');
  y+=4;blk(D.cache_mb,'','', 'var(--c4)',1);(narrow?['KV cache: '+fmt(D.cache_mb)+' MB (160 positions),','read by attention in every layer']:['KV cache: '+fmt(D.cache_mb)+' MB (160 positions), read by attention in every layer']).forEach(t=>{b+=T(pad,y+13,t,{fs:11,fill:'var(--c4)',w:600});y+=15});y+=5;
  b+=T(pad,y+12,'Total read per step: '+fmt(D.bytes_step/1e6,0)+' MB',{fs:12.5,w:700});y+=20;
  f.innerHTML=svg(w,y,b,'The 0.5B guest\'s weights in the order a decode step reads them')}

// 3. bf16 matmul speed against size
function mm(){const f=el('l0-mmf');if(!f||!F.matmul)return;H.draw(f,'sizePlot',{width:W(f),series:[{name:'bf16 matmul, measured',points:F.matmul.bf16,c:'var(--c1)'}],
  bands:[{y:209.5,label:'datasheet 209.5 TFLOP/s dense at 2,407 MHz'}],xFmt:v=>String(v),xLabel:'matrix size (each side, log scale)',yLabel:'TFLOP/s',yRange:[0,240],label:'bf16 matmul TFLOP/s against size'})}

// 4. the puzzle: floors and measured times on a log axis
function gap(){const f=el('l0-gapf');if(!f)return;const w=W(f),narrow=w<520,pad=8,labW=narrow?0:168,x0=pad+labW,x1=w-pad-(narrow?50:60);
  const rows=[{k:'Math floor',v:D.math_us/1000,c:'var(--c3)',s:'FLOPs ÷ 220.7 TFLOP/s',calc:1},{k:'Memory floor',v:D.floor_ms,c:'var(--c1)',s:'990 MB ÷ 1,684 GB/s',calc:1},
    {k:'GPU kernels, summed',v:D.graph_kernel_ms,c:'var(--c5)',s:'1,205 kernels, as replayed in the graph'},{k:'CUDA graph step',v:D.graph_ms,c:'var(--c6)',s:'measured'},{k:'Eager PyTorch step',v:D.eager_ms,c:'var(--c2)',s:'measured'}];
  const lo=0.001,hi=10,sx=v=>x0+(x1-x0)*(Math.log10(v)-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo));let y=pad,b='';const bh=20;
  [0.001,0.01,0.1,1,10].forEach(v=>{b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+pad+'" y2="'+(pad+rows.length*(bh+(narrow?26:14)))+'" stroke="var(--line)"/>'});
  rows.forEach(r=>{if(narrow){b+=T(pad,y+11,r.k+(r.calc?' (calculated)':''),{fs:12,w:600});y+=15}else{b+=T(x0-8,y+bh/2+1,r.k,{fs:12,a:'end',w:600});b+=T(x0-8,y+bh/2+13,r.calc?'calculated':'measured',{fs:10.5,a:'end',fill:'var(--mute)'})}
    b+='<rect x="'+r1(x0)+'" y="'+r1(y)+'" width="'+r1(Math.max(2,sx(r.v)-x0))+'" height="'+bh+'" rx="3" fill="'+r.c+'" opacity="0.88"/>';
    const lab=(r.v<0.1?fmt(r.v*1000,1)+' µs':fmt(r.v,2)+' ms');const tx=sx(r.v)+5;b+=T(tx,y+bh/2+4,lab,{fs:11.5,w:600,cls:'halo'});y+=bh+(narrow?11:14)});
  [0.001,0.01,0.1,1,10].forEach((v,k)=>{const l=v<1?fmt(v*1000,0)+' µs':fmt(v,0)+' ms';b+=T(sx(v),y+12,l,{fs:10.5,a:k===0&&narrow?'start':'middle',fill:'var(--mute)'})});
  b+=T(x0+(x1-x0)/2,y+28,'time for one decode step (log scale)',{fs:11,a:'middle',fill:'var(--mute)'});
  f.innerHTML=svg(w,y+34,b,'Two floors and three measured times of one decode step')}

// 5. CPU and GPU lanes, eager against graph, one scale
function tl(){const f=el('l0-tlf');if(!f)return;const gpuIdle=Math.max(0,D.wall_eager_ms-D.kernel_ms);
  H.draw(f,'timeline',{width:W(f),unit:'ms',rows:[
    {label:'Eager: CPU',segs:[{ms:D.launch_total_ms,label:'1,205 launches',c:'var(--c2)'},{ms:D.issue_eager_ms-D.launch_total_ms,label:'model Python',c:'var(--c5)'}]},
    {label:'Eager: GPU',segs:[{ms:D.kernel_ms,label:'kernels',c:'var(--c1)'},{ms:gpuIdle,label:'idle, waiting',c:'var(--mute)'}]},
    {label:'Graph: CPU',segs:[{ms:D.issue_graph_ms,label:'replay call',c:'var(--c2)'}]},
    {label:'Graph: GPU',segs:[{ms:D.graph_ms,label:'kernels, back to back',c:'var(--c1)'}]}],label:'CPU and GPU busy time in one decode step'})}

// 6. the graphed step against its floor, group by group (graph-replay profile)
function bins(){const f=el('l0-binf');if(!f)return;
  H.draw(f,'timeline',{width:W(f),unit:'ms',rows:[
    {label:'Floor',segs:[{ms:D.acct_head_floor_ms,label:'output layer',c:'var(--c1)'},{ms:D.acct_layer_floor_ms,label:'layer matmuls',c:'var(--c3)'}]},
    {label:'Graphed step',segs:[{ms:D.acct_head_ms,label:'output layer',c:'var(--c1)'},{ms:D.acct_layer_ms,label:'layer matmuls',c:'var(--c3)'},{ms:D.acct_attn_ms,label:'attention',c:'var(--c5)'},{ms:D.acct_tiny_ms,label:'1,012 tiny kernels',c:'var(--c2)'},{ms:D.acct_gaps_ms,label:'gaps',c:'var(--mute)'}]}],
    label:'The graphed decode step against its floor, by kernel group'})}

// 7. batching: graphed step time against batch
function batch(){const f=el('l0-baf');if(!f)return;const ks=Object.keys(D.batch).map(Number).sort((a,b)=>a-b);
  H.draw(f,'sizePlot',{width:W(f),series:[{name:'graphed step',points:ks.map(k=>[k,D.batch[k].graph*1000]),c:'var(--c1)'},{name:'memory floor',points:ks.map(k=>[k,D.batch[k].floor*1000]),c:'var(--c3)'}],
    xFmt:v=>String(v),xLabel:'batch: sequences decoded together (log scale)',yLabel:'µs per step',yRange:[0,3600],legendBottom:true,
    marks:[{x:64,label:'64 sequences: '+fmt(D.b64_tps,0)+' tokens/s'}],label:'Step time against batch'})}

// 8. all-reduce time against size
function ar(){const f=el('l0-arf');if(!f)return;const pts=D.ar_points.filter(p=>p[0]>=1024).map(p=>[p[0]/1048576,p[1]]);
  const bl=v=>v>=1024?fmt(v/1024,0)+' GiB':v>=1?fmt(v,0)+' MiB':fmt(v*1024,0)+' KiB';
  H.draw(f,'sizePlot',{width:W(f),series:[{name:'all-reduce, 2 GPUs',points:pts,c:'var(--c2)'}],yLog:true,yRange:[5,200000],xFmt:bl,xLabel:'message size (log scale)',yLabel:'µs (log scale)',
    marks:[{x:988065536/1048576,label:'988 MB: the gradients'}],bands:[{y:9.4,label:'fixed cost 9.4 µs'}],label:'All-reduce time against message size'})}

// 9. power per workload against the 600 W cap
function pw(){const f=el('l0-pwf');if(!f)return;const w=W(f),narrow=w<520,pad=8,labW=narrow?0:190,x0=pad+labW,x1=w-pad-(narrow?4:16);
  const R=[['Idle',D.idle_w,D.idle_mhz],['Decode, batch 1, graph',D.j1_w,D.j1_mhz],['Decode, batch 64, graph',D.j64_w,D.j64_mhz],['8192 matmul, all zeros',D.zero_w,D.zero_mhz],['8192 matmul, random',D.rand_w,D.rand_mhz]];
  const max=650,sx=v=>x0+(x1-x0)*v/max;let y=pad,b='';const bh=22;
  R.forEach((r,i)=>{if(narrow){b+=T(pad,y+11,r[0],{fs:12,w:600});y+=15}else b+=T(x0-8,y+bh/2+4,r[0],{fs:12,a:'end',w:600});
    const cap=r[1]>=599;b+='<rect x="'+r1(x0)+'" y="'+r1(y)+'" width="'+r1(Math.max(2,sx(r[1])-x0))+'" height="'+bh+'" rx="3" fill="'+(cap?'var(--c2)':'var(--c1)')+'" opacity="0.85"/>';
    const lab=fmt(r[1],0)+' W, '+Math.round(r[2]).toLocaleString('en-US')+' MHz';const inside=sx(r[1])-x0>tw(lab)+10;b+=T(inside?sx(r[1])-6:sx(r[1])+5,y+bh/2+4,lab,{fs:11.5,a:inside?'end':'start',w:600,fill:inside?'#fff':'var(--ink)'});y+=bh+(narrow?10:9)});
  b+='<line x1="'+r1(sx(600))+'" x2="'+r1(sx(600))+'" y1="'+pad+'" y2="'+r1(y)+'" stroke="var(--bad)" stroke-dasharray="5 4" stroke-width="1.6"/>'+T(sx(600)-4,y+13,'GPU 0 cap, 600 W',{fs:11,a:'end',fill:'var(--bad)',w:600});
  [0,200,400,600].forEach(v=>{b+=T(sx(v),y+28,fmt(v,0)+' W',{fs:10.5,a:'middle',fill:'var(--mute)'})});
  f.innerHTML=svg(w,y+34,b,'Board power per workload against the cap')}
const tw=s=>String(s).length*11.5*0.56;

// 10. the three demands on the ladder
const TH=[['fma','sm'],['memory'],['node','cluster'],['fma','sm','memory','gpu','node','cluster','building'],['gpu','node']];
RD.anim({card:'l0-thc',ctl:'l0-thk',n:TH.length,ms:4200,label:'Demand',list:'sx-l0-th',
  draw(i){const f=el('l0-thf');H.draw(f,'zoomLadder',{width:W(f),rungs:RUNGS,hl:TH[i]});const s=f.querySelector('svg');if(s)s.classList.add('rd-new')}});

function all(){[wmap,mm,gap,tl,bins,batch,ar,pw].forEach(fn=>{try{fn()}catch(e){console.error(e)}});ladder.redraw()}
RD.onRender(all);RD.onResize(all);all();
})();
