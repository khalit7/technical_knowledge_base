// ---- Reading tab figures of lesson 2 (prefix rt). Data: window.RTD (22_js_rt_0data.js, written by src/make_data.py).
// The shared world figures (LTWD.lossCurves, LTWD.pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.RTD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const sub=(el,ids)=>{el.innerHTML=ids.map(i=>'<div id="'+i+'"></div>').join('');return ids.map($)};
const d2=v=>LTWD.fmt(v,2),d1=v=>LTWD.fmt(v,1);
const lossTicks=v=>(v>=1?String(+v.toFixed(1)):String(v));
const xs=v=>v>=1000?(v/1000)+'k':String(v);
const C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',C6='var(--c6)',ACC='var(--acc)',BAD='var(--bad)',MUTE='var(--mute)';
const HL=[{y:8.333,label:'8.333 all rows equal'},{y:6.005,label:'6.005 frequency-only'}];

// ---- figure 0: the four runs of the opening
function f0(){const el=$('rt-f0');if(!el)return;
  LTWD.draw(el,'lossCurves',{runs:[{name:'run 1',points:D.sweep['0.003'].ev,color:C1},{name:'run 2',points:D.sweep['0.0001'].ev,color:C5},
    {name:'run 3',points:D.sweep['0.03'].ev,color:BAD},{name:'run 4',points:D.repeat.unique_8000.ev,color:C4}],
    logY:true,yRange:[1.6,9],xLabel:'training step',yLabel:'held-out loss (nats)',xFmt:xs,yFmt:lossTicks,title:'Four wren runs: held-out loss'})}

// ---- figure 1: one curve, raw and smoothed; log axis and robin-base
function f1(){const el=$('rt-f1');if(!el)return;const [a,b]=sub(el,['rt-f1a','rt-f1b']);
  LTWD.draw(a,'lossCurves',{runs:[{name:'training loss, each step',points:D.ref.raw,color:MUTE,width:0.7},{name:'mean of 20 steps',points:D.ref.sm,color:ACC,width:2.2},
    {name:'held-out (512 windows)',points:D.ref.ev.slice(1),color:C3,dots:true}],yRange:[1.6,5],xLabel:'training step',yLabel:'loss (nats)',xFmt:xs,yFmt:d1,title:'wren reference run: training and held-out loss'});
  LTWD.draw(b,'lossCurves',{height:230,runs:[{name:'wren (20-step mean)',points:D.ref.sm,color:ACC},{name:'robin-base',points:D.robin.rows.map(r=>[r[0],r[1]]),color:MUTE}],
    logX:true,logY:true,yRange:[1.2,9],hlines:HL,xLabel:'training step (log scale)',yLabel:'loss (nats)',xFmt:xs,yFmt:lossTicks,title:'The same curves on log axes'})}

// ---- figure 2: the learning-rate sweep
function f2fig(){const el=$('rt-f2');if(!el)return;const [a,b]=sub(el,['rt-f2a','rt-f2b']);
  const ho=D.sweep_ho.map(([p,v])=>[+p,v]),seeds=[];for(const p in D.seeds)D.seeds[p].slice(1).forEach(v=>seeds.push([+p,v]));
  const runs=[{name:'wren',points:ho,color:ACC},{name:'wren',points:ho,color:ACC,dots:true},{name:'other seeds',points:seeds,color:C3,dots:true}];
  if(D.finch_ho){const fp=D.finch_ho.map(([p,v])=>[+p,v]).sort((x,y)=>x[0]-y[0]);runs.push({name:'finch',points:fp,color:C6,dash:'5 4'},{name:'finch',points:fp,color:C6,dots:true})}
  LTWD.draw(a,'lossCurves',{runs,legend:false,logX:true,logY:true,yRange:[1.7,5.2],xLabel:'peak learning rate (log scale)',yLabel:'final held-out loss',
    xFmt:v=>String(v),yFmt:lossTicks,title:'Final held-out loss against peak learning rate'});
  a.insertAdjacentHTML('beforeend','<div class="rt-leg"><span><i style="background:var(--acc)"></i>wren, seed 0</span><span><i style="background:var(--c3)"></i>wren, seeds 1 and 2</span><span><i style="background:var(--c6)"></i>finch</span></div>');
  LTWD.draw(b,'lossCurves',{height:240,runs:[{name:'0.0001',points:D.sweep['0.0001'].sm,color:C5},{name:'0.001',points:D.sweep['0.001'].sm,color:C3},
    {name:'0.006',points:D.sweep['0.006'].sm,color:ACC},{name:'0.03',points:D.sweep['0.03'].sm,color:BAD}],logY:true,yRange:[1.7,9],
    xLabel:'training step',yLabel:'training loss, mean of 20',xFmt:xs,yFmt:lossTicks,title:'Training loss at four peaks'})}

// ---- figure 3: constant against cosine; warmup lengths
function f3(){const el=$('rt-f3');if(!el)return;const [a,b]=sub(el,['rt-f3a','rt-f3b']);const S=D.sched;
  const runs=[{name:'cosine, 2,000',points:S.cos_2000.ev.slice(1),color:ACC},{name:'constant',points:S.const_4000.ev.slice(1),color:MUTE},{name:'cosine, 4,000',points:S.cos_4000.ev.slice(1),color:C6,dash:'5 4'}];
  LTWD.draw(a,'lossCurves',{runs,yRange:[1.7,3.2],xLabel:'training step',yLabel:'held-out loss',xFmt:xs,yFmt:d1,title:'Constant rate against cosine decay'});
  LTWD.draw(b,'lossCurves',{height:150,legend:false,runs:[{name:'cosine, 2,000',points:S.cos_2000.lr.map(p=>[p[0],p[1]*1e3]),color:ACC},{name:'constant',points:S.const_4000.lr.map(p=>[p[0],p[1]*1e3]),color:MUTE},
    {name:'cosine, 4,000',points:S.cos_4000.lr.map(p=>[p[0],p[1]*1e3]),color:C6,dash:'5 4'}],yRange:[0,3.3],xLabel:'training step',yLabel:'η × 10⁻³',xFmt:xs,yFmt:d1,title:'Their learning rates'});
  const w=$('rt-f3w');if(!w)return;const L=[1,30,100,300,1000];
  const pts=p=>L.map(k=>[k,D.warm_ho['warm'+k+'_lr'+p]]);
  LTWD.draw(w,'lossCurves',{height:220,runs:[{name:'peak 0.003',points:pts('0.003'),color:ACC},{name:'peak 0.01',points:pts('0.01'),color:BAD},{name:'',points:pts('0.003'),color:ACC,dots:true},{name:'',points:pts('0.01'),color:BAD,dots:true}].map((r,i)=>i>1?Object.assign(r,{name:i===2?'·':'··'}):r),
    legend:false,logX:true,yRange:[1.8,4.2],xLabel:'warmup steps (log scale)',yLabel:'final held-out loss',xFmt:v=>String(v),yFmt:lossTicks,title:'Final held-out loss against warmup length'});
  w.insertAdjacentHTML('beforeend','<div class="rt-leg"><span><i style="background:var(--acc)"></i>peak 0.003</span><span><i style="background:var(--bad)"></i>peak 0.01</span></div>')}

// ---- figure 4: WSD branches
function f4(){const el=$('rt-f4');if(!el)return;const [a,b]=sub(el,['rt-f4a','rt-f4b']);const S=D.sched;
  const cos=[[1000,S.cos_1000.ho],[2000,S.cos_2000.ho],[4000,S.cos_4000.ho]];
  const tr=S.const_4000.ev,br=(r,d0)=>tr.filter(p=>p[0]===d0).concat(r.ev);
  LTWD.draw(a,'lossCurves',{runs:[{name:'constant trunk',points:S.const_4000.ev.slice(1),color:MUTE},{name:'decay to 1,000',points:br(S.wsd_1000,800),color:C3,width:2.6},
    {name:'decay to 2,000',points:br(S.wsd_2000,1600),color:ACC,width:2.6},{name:'decay to 4,000',points:br(S.wsd_4000,3200),color:C6,width:2.6},{name:'cosine, at its end',points:cos,color:BAD,dots:true}],
    yRange:[1.7,3.2],xLabel:'training step',yLabel:'held-out loss',xFmt:xs,yFmt:d1,title:'WSD: three decays off one constant trunk'});
  const lr=r=>r.lr.map(p=>[p[0],p[1]*1e3]);
  LTWD.draw(b,'lossCurves',{height:150,legend:false,runs:[{name:'trunk',points:lr(S.const_4000),color:MUTE},{name:'1,000',points:lr(S.wsd_1000),color:C3},{name:'2,000',points:lr(S.wsd_2000),color:ACC},{name:'4,000',points:lr(S.wsd_4000),color:C6}],
    yRange:[0,3.3],xLabel:'training step',yLabel:'η × 10⁻³',xFmt:xs,yFmt:d1,title:'The learning rates of the trunk and its decays'})}

// ---- figure 5: batch size (steps against tokens to reach a loss) and the noise scale
function f5(){const el=$('rt-f5');if(!el||!D.batch)return;const [a,b]=sub(el,['rt-f5a','rt-f5b']);
  const T=['3','2.6','2.3'],col={'3':C3,'2.6':C6,'2.3':ACC},runs=[];
  for(const t of T){const pts=D.batch.filter(r=>r.best[t]).map(r=>[r.best[t].tokens/1e6,r.best[t].steps]);runs.push({name:'to '+t,points:pts,color:col[t],dots:true,width:0.01});
    const F=D.batch_fit&&D.batch_fit[t];if(F){const fit=[];for(let B=5;B<=800;B*=1.1){const S=F.S_min*(1+F.B_crit/B);fit.push([S*B*256/1e6,S])}runs.push({name:'fit '+t,points:fit,color:col[t],width:1.6})}}
  LTWD.draw(a,'lossCurves',{runs,legend:false,logX:true,logY:true,xLabel:'tokens read to reach the loss (millions, log)',yLabel:'steps needed (log)',xFmt:v=>String(v),yFmt:v=>xs(v),title:'Steps against tokens to reach a loss, one point per batch size'});
  a.insertAdjacentHTML('beforeend','<div class="rt-leg">'+T.map(t=>'<span><i style="background:'+col[t]+'"></i>to '+t+' nats</span>').join('')+'<span>dots: measured, left to right batches of 8, 16, 32, 64, 128, 256, 512 windows; lines: the fitted hyperbola</span></div>');
  if(D.noise){const pts=D.noise.map(([s,v])=>[Math.max(s,1),v.reduce((x,y)=>x+y,0)/v.length]);
    LTWD.draw(b,'lossCurves',{height:200,legend:false,runs:[{name:'noise scale',points:pts,color:C1},{name:'noise scale',points:pts,color:C1,dots:true}],logX:true,logY:true,
      hlines:[{y:64,label:'batch of 64'}],xLabel:'step of the reference run (log; birth drawn at 1)',yLabel:'windows',xFmt:xs,yFmt:v=>String(v),title:'Gradient noise scale along the reference run'})}}

// ---- figure 6: repetition
const REP=[['unique_all','1 pass',ACC],['unique_32000','4 passes',C3],['unique_8000','16 passes',C6],['unique_2000','64 passes',C4],['unique_500','256 passes',BAD]];
const repOn=new Set(REP.map(r=>r[0]));
function f6(){const el=$('rt-f6');if(!el)return;const runs=[];
  for(const [k,n,c] of REP){if(!repOn.has(k))continue;const r=D.repeat[k];runs.push({name:n,points:r.ev.slice(1),color:c},{name:n+' (training)',points:r.sm,color:c,dash:'3 4',width:1.4})}
  LTWD.draw(el,'lossCurves',{runs,legend:false,logY:true,yRange:[0.004,20],hlines:[{y:8.333,label:'8.333'}],xLabel:'training step',yLabel:'loss (nats, log)',xFmt:xs,yFmt:v=>String(v),title:'Held-out and training loss with repetition'});
  const bb=$('rt-f6b');if(bb&&!bb.childElementCount){bb.innerHTML=REP.map(([k,n,c])=>'<button type="button" aria-pressed="true" data-k="'+k+'" style="border-left:6px solid '+c+'">'+n+'</button>').join('');
    bb.addEventListener('click',e=>{const t=e.target.closest('button');if(!t)return;const k=t.dataset.k;if(repOn.has(k)){if(repOn.size>1)repOn.delete(k)}else repOn.add(k);
      bb.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',repOn.has(x.dataset.k)));f6()})}}

// ---- figure 7: gradient norm traces
function f7(){const el=$('rt-f7');if(!el)return;const [a,b]=sub(el,['rt-f7a','rt-f7b']);
  LTWD.draw(a,'lossCurves',{runs:[{name:'peak 0.0001',points:D.low_gn,color:C5,width:1},{name:'peak 0.03',points:D.hot_gn,color:BAD,width:1},{name:'reference, 0.003',points:D.ref.gn,color:ACC,width:1.2}],
    logY:true,yRange:[0.1,120],hlines:[{y:1,label:'clipping threshold 1.0'}],xLabel:'training step',yLabel:'gradient norm (log)',xFmt:xs,yFmt:v=>String(v),title:'Gradient norm at every step'});
  LTWD.draw(b,'lossCurves',{height:180,legend:false,runs:[{name:'robin-base',points:D.robin.rows.map(r=>[r[0],r[2]]),color:MUTE}],yRange:[0.2,0.9],xLabel:'robin-base step',yLabel:'gradient norm',xFmt:xs,yFmt:d1,title:'robin-base gradient norm over its run'})}

// ---- figure 8: spikes (bad batches) and the remedies on the climbing run
function f8(){const el=$('rt-f8');if(!el)return;const parts=[];if(D.inject)parts.push('rt-f8a');if(D.spike)parts.push('rt-f8b');const p=sub(el,parts);let i=0;
  if(D.inject){const R=D.inject.runs,a=p[i++];
    LTWD.draw(a,'lossCurves',{runs:[{name:'no bad batch',points:R.inject_base.raw,color:MUTE,width:1},{name:'1 garbage batch',points:R.inject_one.raw,color:ACC,width:1.4},
      {name:'1, unclipped',points:R.inject_one_noclip.raw,color:BAD,width:1.4},{name:'10 in a row',points:R.inject_ten.raw,color:C6,width:1.4}],xRange:[980,1100],yRange:[1.8,14],logY:true,
      xLabel:'training step',yLabel:'training loss, each step (log)',xFmt:v=>String(v),yFmt:v=>String(v),title:'Garbage batches at step 1,001'})}
  if(D.spike){const R=D.spike.runs,b=p[i++];
    LTWD.draw(b,'lossCurves',{runs:[{name:'peak 0.03',points:R.spike_base.sm,color:BAD},{name:'skip 200 batches',points:R.spike_skip.sm,color:C6},
      {name:'rate ÷ 3',points:R.spike_lower.sm,color:ACC}],yRange:[2.2,5],xLabel:'training step',yLabel:'training loss, mean of 20',xFmt:xs,yFmt:d1,title:'Rewind, then skip or lower the rate'})}}

function pipe(){const el=$('rt-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'pretrain'})}
function all(){f0();f1();f2fig();f3();f4();f5();f6();f7();f8();pipe()}
RD.onRender(all);RD.onResize(all);
if(document.readyState!=='loading')all();else addEventListener('DOMContentLoaded',all);
})();
