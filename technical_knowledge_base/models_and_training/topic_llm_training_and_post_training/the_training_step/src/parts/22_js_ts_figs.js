// ---- Reading tab figures of lesson 1 (prefix ts). Data: window.TSD (22_js_ts_0data.js, written by src/make_data.py).
// The shared world figures (LTWD: lossCurves, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.TSD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.ff?' font-family="'+o.ff+'"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const MONO='ui-monospace,SFMono-Regular,Menlo,Consolas,monospace';
const fm=(v,d)=>(v<0?'−':'')+Math.abs(v).toFixed(d);

// ---- figure 2: the batch, 64 windows, story starts; and the padded alternative
function f2(){const el=$('ts-f2');if(!el)return;const W=RD.width(el),narrow=W<480;
  const L=narrow?30:40,R=6,pw=W-L-R,rh=narrow?4:5,gap=1,n=D.eot.length,Tn=D.T;let b='';const X=p=>L+p/Tn*pw;
  b+=T(L,11,'position in the window',{fs:11,fill:'var(--mute)'})+T(W-R,11,'255',{fs:11,fill:'var(--mute)',a:'end'});
  const y0=18;
  D.eot.forEach((st,i)=>{const y=y0+i*(rh+gap);const cuts=[0].concat(st.filter(p=>p>0)).concat([Tn]);
    for(let k=0;k<cuts.length-1;k++){const col=k%2?'var(--c2)':'var(--c1)';b+='<rect x="'+r1(X(cuts[k]))+'" y="'+y+'" width="'+r1(X(cuts[k+1])-X(cuts[k]))+'" height="'+rh+'" fill="'+col+'" fill-opacity="'+(i===0?0.95:0.55)+'"/>'}
    for(const p of st)b+='<rect x="'+r1(X(p)-1)+'" y="'+(y-0.5)+'" width="2" height="'+(rh+1)+'" fill="var(--ink)"/>'});
  b+=T(L-4,y0+rh,'0',{fs:11,fill:'var(--mute)',a:'end'})+T(L-4,y0+(n-1)*(rh+gap)+rh,String(n-1),{fs:11,fill:'var(--mute)',a:'end'});
  const yb=y0+n*(rh+gap);b+=T(L,yb+14,'64 windows (rows) × 256 tokens; 72 story starts (ticks)',{fs:11.5,fill:'var(--mute)'});
  // padded alternative: the same first stories, one per row (illustration of the idea with real lengths from window 0's neighbours is not needed: use the stats)
  const yp=yb+30,ph=12;b+=T(L,yp-4,'One story per row instead: filler (grey) and cut-off tokens',{fs:12,w:600});
  const lens=[146,197,229,364,1871];  // story lengths of the training text (trace.json stories): 10th percentile, median, mean, 90th percentile, longest
  lens.forEach((len,i)=>{const y=yp+4+i*(ph+3),u=Math.min(len,Tn);b+='<rect x="'+L+'" y="'+y+'" width="'+r1(u/Tn*pw)+'" height="'+ph+'" fill="'+(i%2?'var(--c2)':'var(--c1)')+'" fill-opacity=".55"/>';
    if(u<Tn)b+='<rect x="'+r1(L+u/Tn*pw)+'" y="'+y+'" width="'+r1((Tn-u)/Tn*pw)+'" height="'+ph+'" fill="var(--line)" fill-opacity=".9"/>';
    if(len>Tn)b+=T(W-R,y+10,'+'+(len-Tn)+' cut',{fs:11,fill:'var(--bad)',a:'end'});
    b+=T(L-4,y+10,String(len),{fs:11,fill:'var(--mute)',a:'end'})});
  const H=yp+4+lens.length*(ph+3)+16;b+=T(L,H-3,narrow?'rows: 10%, median, mean, 90%, longest':'rows: the 10th percentile, median, mean, 90th percentile and longest story',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,H,b,'wren first batch: 64 packed windows with 72 story starts; below, padding one story per row')}

// ---- figure 2b: causal mask against document mask, window 0 positions 66 to 77
function f2m(){const el=$('ts-f2m');if(!el)return;const W=RD.width(el),narrow=W<480,tok=D.window0.slice(66,78),n=tok.length,bnd=70-66;
  const lab=k=>{const t=tok[k].t;return t==='<|endoftext|>'?'⟨eot⟩':t.replace(/ /g,'·')};
  const panel=(ox,cell,doc,title)=>{let b=T(ox+n*cell/2,12,title,{fs:12,w:600,a:'middle'});const oy=20;
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){const ok=j<=i&&(!doc||((i>=bnd)===(j>=bnd)));
      b+='<rect x="'+r1(ox+j*cell)+'" y="'+r1(oy+i*cell)+'" width="'+r1(cell-1)+'" height="'+r1(cell-1)+'" fill="'+(ok?(i>=bnd?'var(--c2)':'var(--c1)'):'var(--soft)')+'" fill-opacity="'+(ok?0.8:1)+'"/>'}
    return b};
  const labW=narrow?0:62,cell=Math.max(9,Math.min(16,Math.floor((W-labW-24)/(2*n)))),pw=n*cell;let b='';
  const ox1=labW,ox2=labW+pw+20;
  b+=panel(ox1,cell,false,'causal mask')+panel(ox2,cell,true,'document mask');
  if(!narrow)for(let i=0;i<n;i++)b+=T(labW-4,20+i*cell+cell-3,lab(i),{fs:10.5,a:'end',ff:MONO,fill:i===bnd?'var(--acc)':'var(--mute)'});
  const H=20+n*cell+18;b+=T(ox1,H-4,narrow?'rows: positions 66 to 77; boundary at 70':'rows look, columns are looked at; '+'⟨eot⟩ at position 70',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,H,b,'Causal mask against document mask on 12 positions with a story boundary')}

// ---- figure 3: shapes, then the probability bars at position 81
function f3(){const el=$('ts-f3');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';
  const rows=[['token ids x','(64, 256)'],['embedding + position','(64, 256, 256)'],['6 transformer blocks','(64, 256, 256)'],['logits (output layer, tied)','(64, 256, 4160)'],['softmax, −ln p(target), mean','loss 8.365']];
  const bh=24,gp=10;rows.forEach((r,i)=>{const y=4+i*(bh+gp);b+='<rect x="0" y="'+y+'" width="'+W+'" height="'+bh+'" rx="6" fill="'+(i===4?'color-mix(in srgb,var(--acc) 14%,var(--card))':'var(--soft)')+'" stroke="var(--line)"/>';
    b+=T(10,y+16,r[0],{fs:12.5})+T(W-10,y+16,r[1],{fs:12.5,a:'end',ff:MONO,w:600});if(i<rows.length-1)b+='<path d="M'+(W/2)+' '+(y+bh+1)+'v'+(gp-3)+'" stroke="var(--mute)"/><path d="M'+(W/2-4)+' '+(y+bh+gp-4)+'h8l-4 4z" fill="var(--mute)"/>'});
  let y=4+rows.length*(bh+gp)+10;
  const bars=(ox,w,list,ptgt,title)=>{let s=T(ox,y,title,{fs:12,w:600});const items=list.slice();if(!items.some(x=>x[0]===D.target))items.push([D.target,ptgt]);
    const lo=Math.log10(1e-4),hi=0,lw=narrow?60:72,bw=w-lw-52;items.forEach((it,i)=>{const yy=y+10+i*19,isT=it[0]===D.target,len=Math.max(2,bw*(Math.log10(Math.max(it[1],1.01e-4))-lo)/(hi-lo));
      const nm=it[0]==='�'?'�':it[0].replace(/ /g,'·');s+=T(ox+lw-6,yy+12,nm,{fs:11.5,a:'end',ff:MONO,fill:isT?'var(--acc)':'var(--ink)',w:isT?700:400});
      s+='<rect x="'+(ox+lw)+'" y="'+(yy+2)+'" width="'+r1(len)+'" height="13" rx="2" fill="'+(isT?'var(--acc)':'var(--c1)')+'" fill-opacity="'+(isT?0.9:0.45)+'"/>';
      s+=T(ox+lw+len+4,yy+12,String(it[1]),{fs:11,fill:'var(--mute)'})});return s};
  const half=narrow?W:(W-16)/2;
  b+=bars(0,half,D.top_init,D.p_init,'wren at birth');
  if(narrow){y+=6*19+26;b+=bars(0,half,D.top_robin,D.p_robin,'robin-base, trained')}else b+=bars(half+16,half,D.top_robin,D.p_robin,'robin-base, trained');
  const H=y+6*19+18;b+=T(0,H-2,'probability, log scale from 0.0001 to 1',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,H,b,'Forward pass shapes and next-token probabilities at position 81')}

// ---- figure 4: gradient norm by part and by block
function f4(){const el=$('ts-f4');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';
  const g=D.grad_groups,parts=[['MLP',g['MLP']],['attention',g['attention']],['token embedding',g['token embedding (also the output layer)']],['position vectors',g['position embedding']],['LayerNorm gains',g['LayerNorm gains']]];
  const blocks=D.grad_blocks.map((v,i)=>['block '+(i+1),v]);const lw=narrow?108:124,mx=4,bw=W-lw-44;let y=2;
  const draw=(list,title,col)=>{b+=T(0,y+12,title,{fs:12,w:600});y+=18;list.forEach(it=>{const len=Math.max(2,bw*it[1]/mx);b+=T(lw-6,y+12,it[0],{fs:12,a:'end'})+'<rect x="'+lw+'" y="'+(y+2)+'" width="'+r1(len)+'" height="13" rx="2" fill="'+col+'" fill-opacity=".7"/>'+T(lw+len+4,y+12,String(it[1]),{fs:11.5,fill:'var(--mute)'});y+=19});y+=8};
  draw(parts,'By part (whole model 4.86)','var(--c1)');draw(blocks,'By block, first to last','var(--c2)');
  b+='<line x1="'+(lw+bw*4.86/mx)+'" x2="'+(lw+bw*4.86/mx)+'" y1="18" y2="'+(18+5*19)+'" stroke="var(--acc)" stroke-dasharray="4 3"/>'+T(lw+bw*4.86/mx-3,16,'4.86',{fs:11,fill:'var(--acc)',a:'end'});
  el.innerHTML=SVG(W,y+2,b,'Gradient norm of wren first step by part and by block')}

// ---- figure 5: gradient norm over 1,000 steps, clipped steps as dots
function f5(){const el=$('ts-f5');if(!el)return;const pts=D.gn_all,clip=pts.filter(p=>p[1]>1);
  LTWD.draw(el,'lossCurves',{runs:[{name:'norm',points:pts,color:'var(--c1)',width:1.4},{name:'clipped',points:clip,color:'var(--bad)',dots:true}],
    logY:true,yRange:[0.3,6],xLabel:'training step',yLabel:'gradient norm',xFmt:v=>String(v),yFmt:v=>String(v),hlines:[{y:1,label:'threshold 1.0',color:'var(--acc)'}],title:'wren gradient norm per step with clipping threshold'})}

// ---- figure 6: the dog weight over 60 steps
function f6(){const el=$('ts-f6');if(!el)return;const d=D.dog;el.innerHTML='<div id="ts-f6a"></div><div id="ts-f6b"></div>';
  LTWD.draw($('ts-f6a'),'lossCurves',{height:200,runs:[{name:'g (clipped)',points:d.map(r=>[r[0],r[1]*1e4]),color:'var(--c1)',width:1.4},{name:'m̂ (Adam average)',points:d.map(r=>[r[0],r[2]*1e4]),color:'var(--c3)',width:2.4}],
    xLabel:'step',yLabel:'× 10⁻⁴',xFmt:v=>String(v),yFmt:v=>LTWD.fmt(v,1),hlines:[{y:0}],title:'gradient and Adam average of one weight'});
  LTWD.draw($('ts-f6b'),'lossCurves',{height:170,runs:[{name:'move ÷ learning rate',points:d.map(r=>[r[0],r[4]/r[5]]),color:'var(--acc)',width:2}],
    yRange:[-1.1,0.3],xLabel:'step',yLabel:'move / η',xFmt:v=>String(v),yFmt:v=>LTWD.fmt(v,1),hlines:[{y:-1,label:'−1: moved down by η'},{y:0}],title:'move of one weight in learning rates'})}

// ---- figure 7: warmup against none
function f7(){const el=$('ts-f7');if(!el)return;const a=D.runs['warm300_lr3e-3'],c=D.runs['warm0_lr3e-3'];el.innerHTML='<div id="ts-f7a"></div><div id="ts-f7b"></div>';
  LTWD.draw($('ts-f7a'),'lossCurves',{runs:[{name:'warmup 300 steps',points:a.loss,color:'var(--c1)'},{name:'no warmup',points:c.loss,color:'var(--bad)'}],logX:true,yRange:[2,8.8],
    xLabel:'training step (log scale)',yLabel:'training loss (nats)',xFmt:v=>String(v),hlines:[{y:8.333,label:'8.333 all rows equal'},{y:6.005,label:'6.005 frequency-only level'}],title:'wren loss with and without warmup'});
  LTWD.draw($('ts-f7b'),'lossCurves',{height:150,runs:[{name:'warmup 300 steps',points:a.lr.map(p=>[p[0],p[1]*1e3]),color:'var(--c1)'},{name:'no warmup',points:c.lr.map(p=>[p[0],p[1]*1e3]),color:'var(--bad)',dash:'5 4'}],
    yRange:[0,3.2],xLabel:'training step',yLabel:'η × 10⁻³',xFmt:v=>String(v),yFmt:v=>LTWD.fmt(v,1),legend:false,title:'learning rate schedules'})}

// ---- figure 8: accumulation diagram
function f8(){const el=$('ts-f8');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';const bx=(x,y,w,h,t,col,sub)=>{b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+h+'" rx="7" fill="'+col+'" fill-opacity=".22" stroke="'+col+'"/>'+T(x+w/2,y+(sub?15:h/2+4),t,{fs:12,a:'middle',w:600});if(sub)b+=T(x+w/2,y+30,sub,{fs:11,a:'middle',fill:'var(--mute)'})};
  const ar=(x1,y1,x2,y2)=>{b+='<path d="M'+r1(x1)+' '+r1(y1)+'L'+r1(x2)+' '+r1(y2-5)+'" stroke="var(--mute)" stroke-width="1.5"/><path d="M'+r1(x2-4)+' '+r1(y2-6)+'h8l-4 6z" fill="var(--mute)"/>'};
  b+=T(0,13,'One pass of 64 windows',{fs:12.5,w:600});bx(0,20,W*0.42,40,'64 windows','var(--c1)','fwd + bwd, 1,780 MiB');ar(W*0.42+4,40,W*0.5,40);
  b+='<path d="M'+r1(W*0.42+4)+' 40H'+r1(W*0.52)+'" stroke="var(--mute)" stroke-width="1.5"/>';bx(W*0.53,20,W*0.47-2,40,'.grad, norm 4.86207','var(--c3)');
  const y2=92;b+=T(0,y2-6,'Four micro-batches, losses ÷ 4',{fs:12.5,w:600});const mw=(W*0.42-9)/4;
  for(let i=0;i<4;i++){bx(i*(mw+3),y2,mw,40,narrow?'16':'16 win.','var(--c2)')}b+=T(W*0.21,y2+56,'fwd + bwd each, 456 MiB',{fs:11,a:'middle',fill:'var(--mute)'});
  b+='<path d="M'+r1(W*0.42+4)+' '+(y2+20)+'H'+r1(W*0.52)+'" stroke="var(--mute)" stroke-width="1.5"/>';bx(W*0.53,y2,W*0.47-2,40,'Σ in .grad: 4.86207','var(--c3)');
  const y3=y2+72;b+=T(W*0.765,y3+2,'differs by ≤ 0.000000022',{fs:11,a:'middle',fill:'var(--good)'});b+=T(W*0.765,y3+16,'(no ÷ 4: norm 19.45)',{fs:11,a:'middle',fill:'var(--bad)'});
  bx(W*0.53,y3+26,W*0.47-2,30,'clip, then 1 AdamW step','var(--acc)');ar(W*0.765,y2+40,W*0.765,y3-8);
  el.innerHTML=SVG(W,y3+60,b,'Gradient accumulation: four micro-batches give the full-batch gradient')}

// ---- the whole step: stepper
let anim=null;const LINES=[[0,1],[2],[3],[4,5,6],[7],[8],[9],[10]];
function stepper(){const card=$('ts-all-card');if(!card||anim)return;const spans=[...$('ts-code').children],items=[...$('sx-all').children];
  anim=RD.anim({card:'ts-all-card',ctl:'ts-all-ctl',n:LINES.length,list:'sx-all',label:'Step of the training step',ms:4200,draw:i=>{
    spans.forEach((s,k)=>{s.classList.toggle('on',LINES[i].includes(k));s.classList.toggle('done',LINES.slice(0,i).flat().includes(k))});
    $('ts-all-cap').textContent=(i+1)+' of '+LINES.length+': '+items[i].textContent}})}

function pipe(){const el=$('ts-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'pretrain'})}
function all(){f2();f2m();f3();f4();f5();f6();f7();f8();pipe();stepper()}
RD.onRender(all);RD.onResize(()=>{f2();f2m();f3();f4();f5();f6();f7();f8();pipe()});
if(document.readyState!=='loading')all();else addEventListener('DOMContentLoaded',all);
})();
