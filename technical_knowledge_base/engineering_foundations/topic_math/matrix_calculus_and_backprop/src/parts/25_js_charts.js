// ---- Advanced: measured charts (forward against backward cost, memory timelines). Data: window.MCD (22_js_data.js) ----
(function(){
  const D=window.MCD;if(!D)return;
  const L10=Math.log10;
  // generic line chart; series: [{name,col,pts:[[x,y],...],dash}]
  function lineChart(el,o){
    const w=RD.width(el),h=o.h||220,ml=o.ml||48,mr=10,mt=10,mb=34;
    const tx=v=>o.logx?L10(v):v, ty=v=>o.logy?L10(v):v;
    const X=v=>ml+(tx(v)-tx(o.x0))/(tx(o.x1)-tx(o.x0))*(w-ml-mr), Y=v=>mt+(1-(ty(v)-ty(o.y0))/(ty(o.y1)-ty(o.y0)))*(h-mt-mb);
    let s='';
    (o.yt||[]).forEach(v=>{s+='<line x1="'+ml+'" x2="'+(w-mr)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+RD.t(ml-4,Y(v)+4,o.yf?o.yf(v):v,{a:'end',fs:10,fill:'var(--mute)'})});
    (o.xt||[]).forEach(v=>{s+=RD.t(X(v),h-mb+14,o.xf?o.xf(v):v,{a:X(v)>w-24?'end':'middle',fs:10,fill:'var(--mute)'})});
    s+=RD.t(ml+(w-ml-mr)/2,h-4,o.xl||'',{a:'middle',fs:11,fill:'var(--mute)'});
    if(o.yl)s+='<text transform="translate(11,'+(mt+(h-mt-mb)/2)+') rotate(-90)" text-anchor="middle" font-size="11" fill="var(--mute)">'+o.yl+'</text>';
    (o.marks||[]).forEach(m=>{s+='<line x1="'+X(m.x)+'" x2="'+X(m.x)+'" y1="'+mt+'" y2="'+(h-mb)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>'+RD.t(X(m.x)+4,mt+11,m.t,{fs:10,fill:'var(--mute)'})});
    o.series.forEach(se=>{const d=se.pts.map((p,i)=>(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('');
      s+='<path d="'+d+'" fill="none" stroke="'+se.col+'" stroke-width="2"'+(se.dash?' stroke-dasharray="5 4"':'')+'/>';
      if(se.dots)se.pts.forEach(p=>{s+='<circle cx="'+X(p[0])+'" cy="'+Y(p[1])+'" r="3" fill="'+se.col+'"/>'})});
    el.innerHTML=RD.svg(w,h,s,o.label||'')+'<div class="mem-legend">'+o.series.map(se=>'<span><svg width="20" height="10" style="display:inline-block;vertical-align:middle;margin-right:4px"><line x1="1" y1="5" x2="19" y2="5" stroke="'+se.col+'" stroke-width="2.5"'+(se.dash?' stroke-dasharray="4 3"':'')+'/></svg>'+se.name+'</span>').join('')+'</div>';
  }
  const ms=v=>v*1000;
  function cost(){const el=document.getElementById('mc-cost-svg');if(!el)return;
    const F=D.flops,P=D.prof,T=D.timing.none;
    const rows=[['FLOPs, matrix products (mm)',F.fwd_by['aten.mm']/1e9,F.bwd_by['aten.mm']/1e9,'GFLOP'],['FLOPs, attention products (bmm)',F.fwd_by['aten.bmm']/1e9,F.bwd_by['aten.bmm']/1e9,'GFLOP'],
      ['time, matrix products',ms(P.fwd['aten::mm']+P.fwd['aten::bmm']),ms(P.bwd['aten::mm']+P.bwd['aten::bmm']),'ms'],['time, softmax',ms(P.fwd['aten::_softmax']),ms(P.bwd['aten::_softmax_backward_data']),'ms'],
      ['time, whole pass',ms(T.fwd),ms(T.bwd),'ms']];
    let h='';rows.forEach(r=>{const mx=Math.max(r[1],r[2]);
      h+='<div class="small" style="margin:8px 0 2px;font-weight:600">'+r[0]+' <span class="mute">(backward / forward = '+(r[2]/r[1]).toFixed(2)+')</span></div><div class="bars">'+
        [['forward',r[1],'var(--c1)'],['backward',r[2],'var(--c2)']].map(b=>'<div class="row"><span class="nm">'+b[0]+'</span><span class="track"><span class="fill" style="width:'+(100*b[1]/mx).toFixed(1)+'%;background:'+b[2]+'"></span></span><span class="val">'+(b[1]>=100?b[1].toFixed(0):b[1].toFixed(1))+' '+r[3]+'</span></div>').join('')+'</div>'});
    el.innerHTML=h;
    document.getElementById('mc-cost-cap').textContent='FLOPs from FlopCounterMode (matrix products only, exact); times from the PyTorch profiler (self time per operator, median of 5 steps) and from wall-clock timing (median of 15 rounds), CPU, 2 threads. Bars within a pair are to scale; pairs are not to each other.'}
  function tl(){const el=document.getElementById('mc-tl-svg');if(!el)return;
    const cols={none:'var(--c2)',ckpt2:'var(--c5)',ckpt1:'var(--c3)',nograd:'var(--c1)'},names={none:'store everything',ckpt2:'checkpoint every other block',ckpt1:'checkpoint every block',nograd:'inference (no grad)'};
    let xmax=0;const series=['none','ckpt2','ckpt1','nograd'].map(m=>{const t=D.mem[m].tl;xmax=Math.max(xmax,t.n);return {name:names[m]+' (peak '+D.mem[m].peak+' MiB)',col:cols[m],pts:t.pts.map((p,i)=>[i*t.k,p[1]])}});
    lineChart(el,{x0:0,x1:xmax,y0:0,y1:520,xt:[0,500,1000,1500],yt:[0,100,200,300,400,500],xl:'operation number (forward, then backward)',yl:'MiB allocated above the weights',h:240,ml:44,
      marks:[{x:D.mem.none.tl.fwd,t:'backward starts'}],series,label:'Memory during one training step'});
    document.getElementById('mc-tl-cap').textContent='Allocated memory after each operation, minus what was allocated before the step (weights and inputs). The forward pass builds up the stored activations; the backward pass frees them as it uses them while gradients accumulate. Checkpointed runs have more backward operations because they include the recomputation. Apple GPU (MPS), float32; each line is downsampled to about 240 points keeping every bucket’s maximum.'}
  const all=()=>{cost();tl()};
  RD.onAdv(all);RD.onAdvResize(all);all();
})();
