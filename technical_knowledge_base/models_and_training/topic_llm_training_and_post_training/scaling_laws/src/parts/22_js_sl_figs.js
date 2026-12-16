// ---- Reading tab figures of lesson 4 (prefix sl). Data: window.SLD (22_js_sl_0data.js, written by src/make_data.py).
// The shared world figure (LTWD.pipeline) comes from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.SLD;if(!D||!window.RD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' paint-order="stroke" stroke="var(--card)" stroke-width="3" stroke-linejoin="round"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const L10=Math.log10;
const SUP={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹','-':'⁻'};
const pow10=e=>'10'+String(e).split('').map(c=>SUP[c]).join('');
// 1e15 -> "10¹⁵", 3e15 -> "3×10¹⁵"
const sci=v=>{const e=Math.floor(L10(v)+1e-9),m=v/Math.pow(10,e);const ms=Math.abs(m-1)<0.02?'':(Math.round(m*10)/10)+'×';return ms+pow10(e)};
const big=v=>v>=1e9?(Math.round(v/1e8)/10)+'B':v>=1e6?(v>=1e8?Math.round(v/1e6):Math.round(v/1e5)/10)+'M':v>=1e3?Math.round(v/1e3)+'K':String(Math.round(v));
const BUD=[1e15,3e15,1e16,3e16],BC=['var(--c1)','var(--c3)','var(--c4)','var(--c2)'];
const bcol=c=>BC[BUD.findIndex(b=>Math.abs(b/c-1)<0.01)]||'var(--mute)';
const SIZES=[['pip',1352832],['wren',5852416],['finch',15858048],['robin',27435520],['owl',88345344]];
// a frame with log or linear axes; returns scale functions and the frame's SVG
function frame(o){const W=o.W,H=o.H,L=o.L||52,R=o.R||14,Tp=o.Tp||12,B=o.B||40,pw=W-L-R,ph=H-Tp-B;
  const fx=o.logX?L10:(v=>v),fy=o.logY?L10:(v=>v);
  const X=v=>L+(fx(v)-fx(o.x[0]))/(fx(o.x[1])-fx(o.x[0]))*pw,Y=v=>Tp+ph-(fy(v)-fy(o.y[0]))/(fy(o.y[1])-fy(o.y[0]))*ph;
  let b='<rect x="'+L+'" y="'+Tp+'" width="'+pw+'" height="'+ph+'" fill="none" stroke="var(--line)"/>';
  for(const v of o.xt||[]){const x=X(v);b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+Tp+'" y2="'+(Tp+ph)+'" stroke="var(--line)" stroke-opacity=".7"/>'+T(x,Tp+ph+15,(o.xf||big)(v),{a:'middle',fs:11,fill:'var(--mute)'})}
  for(const v of o.yt||[]){const y=Y(v);b+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--line)" stroke-opacity=".7"/>'+T(L-5,y+4,(o.yf||big)(v),{a:'end',fs:11,fill:'var(--mute)'})}
  if(o.xl)b+=T(L+pw/2,H-6,o.xl,{a:'middle',fs:12,fill:'var(--mute)'});
  if(o.yl)b+='<text x="13" y="'+r1(Tp+ph/2)+'" font-size="12" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 13 '+r1(Tp+ph/2)+')">'+esc(o.yl)+'</text>';
  const clip='slc'+Math.round(Math.random()*1e9);b+='<clipPath id="'+clip+'"><rect x="'+L+'" y="'+Tp+'" width="'+pw+'" height="'+ph+'"/></clipPath>';
  return {X,Y,b,L,R,Tp,B,pw,ph,clip}}
const path=(pts,X,Y)=>pts.map((p,i)=>(i?'L':'M')+r1(X(p[0]))+' '+r1(Y(p[1]))).join('');
const dot=(x,y,c,r,cls)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||4)+'" fill="'+c+'"'+(cls?' class="'+cls+'"':'')+'/>';
const runsAt=c=>D.runs.filter(r=>Math.abs(r.Ct/c-1)<0.01).sort((a,b)=>a.N-b.N);
const isoAt=c=>D.isoflop.find(q=>Math.abs(q.C/c-1)<0.01);
const parab=(q,x)=>q.coef[0]*x*x+q.coef[1]*x+q.coef[2];
const nx=[1e6,1e7,1e8];
const lossRange=()=>{const ls=D.runs.map(r=>r.loss);return [Math.floor(Math.min(...ls,D.robin_base.measured)*10-1)/10,Math.ceil(Math.max(...ls)*10+0.5)/10]};

// ---- figure 1: the experiment on the N-D plane
function f1(){const el=$('sl-f1');if(!el)return;const W=RD.width(el),narrow=W<480,H=Math.round(Math.min(420,Math.max(300,W*0.72)));
  const F=frame({W,H,logX:true,logY:true,x:[1e6,1.4e8],y:[1e6,3e9],xt:nx,yt:[1e6,1e7,1e8,1e9],xl:'N, parameters (log scale)',yl:'D, training tokens (log scale)',L:46});let b=F.b;
  b+='<g clip-path="url(#'+F.clip+')">';
  // 20 tokens per parameter
  b+='<path d="'+path([[1e6,2e7],[1.4e8,2.8e9]],F.X,F.Y)+'" stroke="var(--mute)" stroke-dasharray="2 4" fill="none"/>';
  // one epoch
  const ep=485813681;b+='<line x1="'+F.L+'" x2="'+(F.L+F.pw)+'" y1="'+r1(F.Y(ep))+'" y2="'+r1(F.Y(ep))+'" stroke="var(--bad)" stroke-dasharray="6 4"/>';
  const rb=D.robin_base;const allC=BUD.concat([rb.C]);
  allC.forEach((c,i)=>{const col=i<4?BC[i]:'var(--acc)';b+='<path d="'+path([[1e6,c/6e6],[1.4e8,c/(6*1.4e8)]],F.X,F.Y)+'" stroke="'+col+'" stroke-width="'+(i<4?1.6:1.2)+'" fill="none"'+(i<4?'':' stroke-dasharray="5 4"')+'/>'});
  for(const r of D.runs)b+=dot(F.X(r.N),F.Y(r.D),bcol(r.Ct),narrow?3.5:4.5);
  b+='<path d="M'+r1(F.X(rb.N))+' '+r1(F.Y(rb.D)-7)+'l2 5h5l-4 3 1.6 5-4.6-3-4.6 3 1.6-5-4-3h5z" fill="var(--acc)"/>';
  b+='</g>';
  // labels: budgets at the right edge, just above each diagonal
  allC.forEach((c,i)=>{const col=i<4?BC[i]:'var(--acc)';const y=F.Y(c/(6*1.4e8))-6;
    b+=T(F.L+F.pw-4,y,sci(c)+(i===allC.length-1?' (robin-base)':'')+(i===0?' FLOPs':''),{fs:11.5,fill:col,w:600,a:'end',halo:true})});
  b+=T(F.X(rb.N)-9,F.Y(rb.D)-8,'robin-base',{fs:11.5,fill:'var(--acc)',w:600,a:'end',halo:true});
  b+=T(F.L+6,F.Y(ep)-5,narrow?'TinyStories once':'all of TinyStories, once (486M)',{fs:11,fill:'var(--bad)',halo:true});
  if(!narrow)b+=T(F.X(6e7),F.Y(1.2e9)-6,'20 tokens per parameter',{fs:11,fill:'var(--mute)',a:'middle',halo:true});
  if(!narrow)SIZES.forEach(([s,n])=>{b+=T(F.X(n),F.Tp+F.ph-4,s,{fs:11,fill:'var(--mute)',a:'middle',halo:true})});
  el.innerHTML=SVG(W,H,b,'The sweep on the plane of parameters N against training tokens D: four budget lines, '+D.runs.length+' runs, robin-base')}

// ---- figure 2: IsoFLOP curves, a stepper
let a2;
function f2draw(i){const el=$('sl-f2');if(!el)return;const W=RD.width(el),narrow=W<480,H=Math.round(Math.min(400,Math.max(290,W*0.66)));
  const yr=lossRange();const yt=[];for(let v=Math.ceil(yr[0]*10)/10;v<=yr[1]+1e-9;v+=0.2)yt.push(Math.round(v*10)/10);
  const F=frame({W,H,logX:true,x:[1e6,1.4e8],y:yr,xt:nx,yt,yf:v=>v.toFixed(1),xl:'N, parameters (log scale)',yl:'held-out loss (nats per token)',L:46});let b=F.b;
  SIZES.forEach(([s,n])=>{b+='<line x1="'+r1(F.X(n))+'" x2="'+r1(F.X(n))+'" y1="'+F.Tp+'" y2="'+(F.Tp+F.ph)+'" stroke="var(--mute)" stroke-opacity=".25" stroke-dasharray="2 3"/>'+T(F.X(n),F.Tp+F.ph-5,s,{fs:11,fill:'var(--mute)',a:'middle',halo:true})});
  const show=i===0?0:i<=2?1:Math.min(4,i-1);
  b+='<g clip-path="url(#'+F.clip+')">';
  for(let k=0;k<show;k++){const c=BUD[k],rs=runsAt(c),q=isoAt(c),col=BC[k],isNew=(k===show-1);if(!rs.length)continue;
    const par=(k>0||i>=2)&&q;
    if(par){const x0=L10(rs[0].N)-0.15,x1=L10(rs[rs.length-1].N)+0.15,pts=[];for(let t=0;t<=40;t++){const x=x0+(x1-x0)*t/40;pts.push([Math.pow(10,x),parab(q,x)])}
      b+='<path d="'+path(pts,F.X,F.Y)+'" stroke="'+col+'" stroke-width="1.8" fill="none"'+(isNew?' class="rd-new"':'')+'/>'}
    for(const r of rs)b+=dot(F.X(r.N),F.Y(r.loss),col,4.5,isNew?'rd-new':'');
    if(par)b+='<circle cx="'+r1(F.X(q.N_opt))+'" cy="'+r1(F.Y(q.L_min))+'" r="6.5" fill="none" stroke="'+col+'" stroke-width="2"/>'}
  if(i>=6){const pts=D.isoflop.map(q=>[q.N_opt,q.L_min]);b+='<path d="'+path(pts,F.X,F.Y)+'" stroke="var(--acc)" stroke-width="2.2" stroke-dasharray="6 4" fill="none" class="rd-new"/>'}
  b+='</g>';
  // labels
  for(let k=0;k<show;k++){const c=BUD[k],rs=runsAt(c),col=BC[k],last=rs[rs.length-1];if(!last)continue;
    b+=T(F.X(last.N)+(narrow?-4:6),F.Y(last.loss)+(narrow?-8:4),sci(c),{fs:11.5,fill:col,w:700,a:narrow?'end':'start',halo:true});
    if(k===show-1&&i<=2)for(const r of rs)b+=T(F.X(r.N)+7,F.Y(r.loss)-7,r.loss.toFixed(3),{fs:11,fill:col,halo:true})}
  if(i>=2&&i<=5){const q=isoAt(BUD[show-1]);if(q)b+=T(F.X(q.N_opt),F.Y(q.L_min)+20,'bottom: '+big(q.N_opt),{fs:11.5,fill:BC[show-1],a:'middle',w:600,halo:true})}
  if(i>=6)b+=T(F.X(D.isoflop[D.isoflop.length-1].N_opt)+10,F.Y(D.isoflop[D.isoflop.length-1].L_min)+18,'the bottoms',{fs:11.5,fill:'var(--acc)',w:600,halo:true});
  el.innerHTML=SVG(W,H,b,'IsoFLOP curves: held-out loss against model size at four compute budgets')}

// ---- figure 3: the frontier
function f3(){const el=$('sl-f3');if(!el)return;const W=RD.width(el),narrow=W<480,H=Math.round(Math.min(380,Math.max(280,W*0.62)));
  const F=frame({W,H,logX:true,logY:true,x:[6e14,1.2e17],y:[1e6,1e9],xt:[1e15,1e16,1e17],yt:[1e6,1e7,1e8,1e9],xf:sci,xl:'C, compute budget in FLOPs (log scale)',yl:'parameters or tokens (log scale)',L:46});let b=F.b;
  const fr=D.frontier,iso=D.isoflop,Nf=c=>fr.k*Math.pow(c,fr.a),Df=c=>c/(6*Nf(c));
  const cs=[6e14,1.2e17];b+='<g clip-path="url(#'+F.clip+')">';
  // reference slopes through the middle budget's optimum
  const mid=iso[Math.floor(iso.length/2)];
  [[0.5,'Chinchilla: slope 0.5','var(--mute)','2 4'],[0.73,'Kaplan: slope 0.73','var(--mute)','7 4']].forEach(([s,lab,col,da])=>{
    b+='<path d="'+path(cs.map(c=>[c,mid.N_opt*Math.pow(c/mid.C,s)]),F.X,F.Y)+'" stroke="'+col+'" stroke-dasharray="'+da+'" fill="none"/>'});
  b+='<path d="'+path(cs.map(c=>[c,Nf(c)]),F.X,F.Y)+'" stroke="var(--acc)" stroke-width="2.2" fill="none"/>';
  b+='<path d="'+path(cs.map(c=>[c,Df(c)]),F.X,F.Y)+'" stroke="var(--c2)" stroke-width="2.2" fill="none"/>';
  for(const q of iso){b+=dot(F.X(q.C),F.Y(q.N_opt),'var(--acc)',5)+dot(F.X(q.C),F.Y(q.D_opt),'var(--c2)',5)}
  const rb=D.robin_base;b+='<path d="M'+r1(F.X(rb.C))+' '+r1(F.Y(rb.N)-7)+'l2 5h5l-4 3 1.6 5-4.6-3-4.6 3 1.6-5-4-3h5z" fill="var(--ink)"/>';
  b+='</g>';
  const sub=(x,y,v,s2,rest,col)=>'<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="12.5" font-weight="700" fill="'+col+'" paint-order="stroke" stroke="var(--card)" stroke-width="3" stroke-linejoin="round" font-style="normal"><tspan font-style="italic">'+v+'</tspan><tspan baseline-shift="sub" font-size="9.5">'+s2+'</tspan>'+esc(rest)+'</text>';
  b+=sub(F.X(1.15e15),F.Y(Nf(1.15e15))+24,'N','opt',': best size','var(--acc)');
  b+=sub(F.X(1.15e15),F.Y(Df(1.15e15))-14,'D','opt',': best tokens','var(--c2)');
  b+=T(F.X(rb.C)-10,F.Y(rb.N)-8,'robin',{fs:11.5,a:'end',w:600,halo:true});
  const cE=narrow?6e16:9e16;b+=T(F.X(cE),F.Y(mid.N_opt*Math.pow(cE/mid.C,0.73))-6,narrow?'Kaplan 0.73':'Kaplan: slope 0.73',{fs:11,fill:'var(--mute)',a:'end',halo:true});
  b+=T(F.X(cE),F.Y(mid.N_opt*Math.pow(cE/mid.C,0.5))+18,narrow?'Chinchilla 0.5':'Chinchilla: slope 0.5',{fs:11,fill:'var(--mute)',a:'end',halo:true});
  el.innerHTML=SVG(W,H,b,'The compute-optimal frontier: best size and best token count against compute, with the slopes 0.5 and 0.73 for reference')}

// ---- figure 4: the fitted law against every run, and robin-base predicted
function f4(){const el=$('sl-f4');if(!el)return;const W=RD.width(el),narrow=W<480,H=Math.round(Math.min(380,Math.max(280,W*0.62)));
  const p=D.law,law=(N,Dt)=>p.E+p.A/Math.pow(N,p.alpha)+p.B/Math.pow(Dt,p.beta);
  const yr=lossRange();const yt=[];for(let v=Math.ceil(yr[0]*10)/10;v<=yr[1]+1e-9;v+=0.2)yt.push(Math.round(v*10)/10);
  const F=frame({W,H,logX:true,x:[1e6,1.4e8],y:yr,xt:nx,yt,yf:v=>v.toFixed(1),xl:'N, parameters (log scale)',yl:'held-out loss',L:46});let b=F.b;
  const rb=D.robin_base;b+='<g clip-path="url(#'+F.clip+')">';
  BUD.concat([rb.C]).forEach((c,k)=>{const pts=[];for(let t=0;t<=60;t++){const N=Math.pow(10,6+t/60*(L10(1.4e8)-6));const Dt=c/(6*N);if(Dt>4e5)pts.push([N,law(N,Dt)])}
    b+='<path d="'+path(pts,F.X,F.Y)+'" stroke="'+(k<4?BC[k]:'var(--acc)')+'" stroke-width="1.6" fill="none"'+(k<4?'':' stroke-dasharray="5 4"')+'/>'});
  for(const r of D.runs)b+=dot(F.X(r.N),F.Y(r.loss),bcol(r.Ct),4.5);
  b+='<circle cx="'+r1(F.X(rb.N))+'" cy="'+r1(F.Y(rb.predicted))+'" r="7" fill="none" stroke="var(--acc)" stroke-width="2"/>'+dot(F.X(rb.N),F.Y(rb.measured),'var(--acc)',4.5);
  b+='</g>';
  BUD.forEach((c,k)=>{const rs=runsAt(c),last=rs[rs.length-1];if(!last)return;b+=T(F.X(last.N)+6,F.Y(law(last.N,c/(6*last.N)))+4,sci(c),{fs:11,fill:BC[k],w:700,halo:true})});
  b+=T(F.L+F.pw/2,F.Tp+F.ph-8,'robin-base: predicted '+rb.predicted.toFixed(3)+', measured '+rb.measured.toFixed(3),{fs:11.5,fill:'var(--acc)',w:600,a:'middle',halo:true});
  el.innerHTML=SVG(W,H,b,'The fitted law drawn at each budget through the measured runs; robin-base predicted and measured')}
function f4b(){const el=$('sl-f4b');if(!el)return;const W=RD.width(el),narrow=W<480,rb=D.robin_base,t=rb.terms,tot=t.E+t.capacity+t.data;
  const L=4,pw=W-8,H=74;let b='',x=L;const parts=[['E, the floor',t.E,'var(--mute)'],['capacity: A/N^α',t.capacity,'var(--acc)'],['data: B/D^β',t.data,'var(--c2)']];
  parts.forEach(([lab,v,col],i)=>{const w=pw*v/tot;b+='<rect x="'+r1(x)+'" y="8" width="'+r1(w)+'" height="26" fill="'+col+'" fill-opacity="'+(i?0.8:0.35)+'"/>';
    b+=T(i?W-4:x+4,i===0?26:(i===1?52:68),lab+' '+v.toFixed(3),{fs:11.5,fill:i?col:'var(--ink)',w:600,a:i?'end':'start'});x+=w});
  b+=T(W-4,26,'= '+tot.toFixed(3),{fs:12,a:'end',w:700,fill:'var(--bg)'});
  el.innerHTML=SVG(W,H,b,'robin-base predicted loss split into the floor, the capacity term and the data term')}

// ---- figure 5: over-training, a widget
let ot5=0;
function f5(){const el=$('sl-f5');if(!el)return;const O=D.overtrain,W=RD.width(el),narrow=W<480,H=Math.round(Math.min(330,Math.max(250,W*0.55)));
  const F=frame({W,H,logX:true,logY:true,x:[O.N_min*0.8,1.4e8],y:[5e7,3e10],xt:[1e7,1e8].filter(v=>v>O.N_min*0.8),yt:[1e8,1e9,1e10],xl:'N, parameters (log scale)',yl:'D, training tokens',L:46});let b=F.b;
  b+='<g clip-path="url(#'+F.clip+')">';
  b+='<line x1="'+r1(F.X(O.N_min))+'" x2="'+r1(F.X(O.N_min))+'" y1="'+F.Tp+'" y2="'+(F.Tp+F.ph)+'" stroke="var(--bad)" stroke-width="2"/>';
  b+='<path d="'+path(O.curve.map(q=>[q.N,q.D]),F.X,F.Y)+'" stroke="var(--ink)" stroke-width="2" fill="none"/>';
  b+=dot(F.X(O.opt.N),F.Y(O.opt.D),'var(--acc)',6);
  const s=O.sardana[ot5];b+=dot(F.X(s.N),F.Y(s.D),'var(--c2)',6.5,'rd-new');
  for(const z of O.sizes)if(z.N<1.4e8)b+='<circle cx="'+r1(F.X(z.N))+'" cy="'+r1(F.Y(z.D))+'" r="3.5" fill="var(--card)" stroke="var(--ink)"/>';
  b+='</g>';
  for(const z of O.sizes)if(z.N<1.4e8&&z.D<3e10)b+=T(F.X(z.N)+6,F.Y(z.D)-6,z.size+': '+big(z.D),{fs:11,halo:true});
  b+=T(F.X(O.opt.N)+6,F.Y(O.opt.D)+22,'cheapest to train',{fs:11.5,fill:'var(--acc)',w:600,halo:true});
  b+=T(F.X(O.N_min)+5,F.Tp+14,'no model this small reaches it',{fs:11,fill:'var(--bad)',halo:true});
  el.innerHTML=SVG(W,H,b,'Every model with robin-base predicted loss: tokens needed against size');
  const lab=$('sl-f5-v');if(lab)lab.textContent=s.D_inf===0?'none':sci(s.D_inf)+' tokens';
  const out=$('sl-f5-o');if(out)out.innerHTML='Best size <b>'+big(s.N)+'</b> on <b>'+big(s.D)+'</b> tokens ('+Math.round(s.tpp)+' per parameter); total compute <b>'+(s.saving*100).toFixed(1)+'%</b> below keeping the cheapest-to-train model, whose serving would be '+(s.inference_share_at_opt*100).toFixed(1)+'% of its total.'}

// ---- figure 6: loss against ability after fine-tuning
const lab6=k=>{const m=k.match(/^(\w+)_(\d)e(\d+)$/);return m?m[1]+' '+sci(+m[2]*Math.pow(10,+m[3])):k};
function f6(){const el=$('sl-f6');if(!el||!D.downstream)return;const W=RD.width(el),narrow=W<480,H=Math.round(Math.min(360,Math.max(270,W*0.6)));
  const rows=Object.entries(D.downstream).map(([k,v])=>({k,x:v.base_heldout_loss,y:v.sft_words.all_three,wu:v.sft_words.word_use,size:v.size}));
  const xs=rows.map(r=>r.x);const x0=Math.floor(Math.min(...xs)*10)/10-0.05,x1=Math.ceil(Math.max(...xs)*10)/10+0.05;
  const xt=[];for(let v=Math.ceil(x0*10)/10;v<=x1;v+=0.1)xt.push(Math.round(v*10)/10);
  const F=frame({W,H,x:[x1,x0],y:[0,0.4],xt,yt:[0,0.1,0.2,0.3,0.4],xf:v=>v.toFixed(1),yf:v=>v.toFixed(1),xl:'base model held-out loss (lower is right)',yl:'share using all three words',L:46,Tp:30});let b=F.b;
  const SC={pip:'var(--c6)',wren:'var(--c3)',finch:'var(--c4)',robin:'var(--acc)',owl:'var(--c2)'};
  const LB={'robin-base':[-9,4,'end'],'owl_1e16':[8,4,'start'],'owl_3e16':[0,-10,'middle'],'finch_1e16':[0,19,'middle'],'robin_3e16':narrow?[0,20,'middle']:[0,-10,'middle'],'pip_3e15':[8,4,'start']};
  for(const r of rows){b+=dot(F.X(r.x),F.Y(r.y),SC[r.size]||'var(--ink)',5.5);const o=LB[r.k];if(o)b+=T(F.X(r.x)+o[0],F.Y(r.y)+o[1],lab6(r.k),{fs:11.5,halo:true,a:o[2]})}
  let lx=F.L;Object.entries(SC).forEach(([k,c])=>{b+=dot(lx+5,14,c,5)+T(lx+13,18,k,{fs:12});lx+=narrow?56:70});
  el.innerHTML=SVG(W,H,b,'After the same fine-tuning: the share of answers using all three words against the base model held-out loss')}

function pipe(){const el=$('sl-pipe');if(el&&window.LTWD)LTWD.draw(el,'pipeline',{hl:'pretrain'})}
const F2_STEPS=7;
function all(){f1();if(a2)a2.redraw();f3();f4();f4b();f5();f6();pipe()}
if($('sl-f2'))a2=RD.anim({card:'sl-f2c',ctl:'sl-f2ctl',n:F2_STEPS,draw:f2draw,list:'sl-f2s',label:'IsoFLOP step'});
const sl=$('sl-f5-r');if(sl){sl.max=D.overtrain.sardana.length-1;sl.addEventListener('input',e=>{ot5=+e.target.value;f5()})}
RD.onRender(all);RD.onResize(all);all();
})();
