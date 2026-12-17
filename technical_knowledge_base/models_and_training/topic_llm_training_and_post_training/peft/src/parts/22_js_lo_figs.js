// ---- Reading tab figures of lesson 9 (prefix lo). Data: window.LOD (22_js_lo_0data.js, written by src/make_data.py from out/).
// The shared world figures (LTWD: lossCurves, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.LOD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' paint-order="stroke" stroke="var(--card)" stroke-width="3"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const R=(x,y,w,h,fill,o)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" fill="'+fill+'"'+(o||'')+'/>';
const draws=[];const reg=f=>{draws.push(f)};
let AX=D.base&&D.base.pn!=null?'pn':'pl';   // the learn-forget planes' x axis: story-words loss (pn) or raw (pl)
const all=()=>draws.forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}});
RD.onRender(all);RD.onResize(all);
if(document.readyState!=='loading')setTimeout(all,0);else addEventListener('DOMContentLoaded',all);
const f2=v=>v.toFixed(2),f3=v=>v.toFixed(3);
const CF='var(--c1)',CL='var(--c3)',CQ='var(--c2)',CM='var(--c5)';

// horizontal grouped bars: groups [{name, bars:[{label, v, color, op}]}], unit, max
function hbars(el,o){const W=RD.width(el),narrow=W<480,lw=narrow?92:120,bh=16,gap=5,gg=16,vw=narrow?50:58;let b='',y=4;
  const mx=o.max||Math.max(...o.groups.flatMap(g=>g.bars.map(x=>x.v)));const X=v=>v/mx*(W-lw-vw-6);
  o.groups.forEach(g=>{b+=T(0,y+12,g.name,{fs:12.5,w:600});y+=18;const y0=y;
    g.bars.forEach(br=>{b+=R(lw,y,X(br.v),bh,br.color,' rx="3" fill-opacity="'+(br.op||0.8)+'"');
      b+=T(lw+X(br.v)+5,y+12.5,(o.fmt||f2)(br.v)+(o.unit||''),{fs:11.5,w:600});
      if(br.label)b+=T(lw-6,y+12.5,br.label,{fs:11,fill:'var(--mute)',a:'end'});
      y+=bh+gap});
    y+=gg-gap;b+='';void y0});
  el.innerHTML=SVG(W,y,b,o.label)}

// ---- figure 1: robin's memory, full fine-tuning against a frozen base with a rank-16 LoRA
reg(function(){const el=$('lo-f1');if(!el)return;const m=D.robin_mem;
  hbars(el,{unit:' GB',label:'robin GPU memory: full fine-tuning '+f2(m.full[0])+' GB between steps and '+f2(m.full[1])+' GB at the peak; LoRA '+f2(m.lora[0])+' and '+f2(m.lora[1]),
    groups:[{name:'Full fine-tuning',bars:[{label:'between steps',v:m.full[0],color:CF},{label:'peak of a step',v:m.full[1],color:CF,op:0.4}]},
            {name:'Frozen base + LoRA (rank 16)',bars:[{label:'between steps',v:m.lora[0],color:CL},{label:'peak of a step',v:m.lora[1],color:CL,op:0.4}]}]})});

// ---- figure 2: W, A and B to scale (block 1's query matrix), rank selectable
let f2r=16;
reg(function(){const el=$('lo-f2');if(!el)return;const W=RD.width(el),r=f2r;
  const tmax=64/512*200,s=Math.max(110,Math.min(200,(W-60-tmax)/2)),t=Math.max(1.5,r/512*s),x0=2,y0=24;let b='';
  const xw=8;b+=R(x0,y0,xw,s,'var(--acc)',' fill-opacity=".35" rx="2"')+T(x0+xw/2,y0-8,'x',{fs:13,a:'middle',w:700});
  const wx=x0+xw+14;b+=R(wx,y0,s,s,'var(--mute)',' fill-opacity=".28" stroke="var(--line)"')+T(wx+s/2,y0+s/2-6,'W (frozen)',{fs:13,a:'middle',w:700})+T(wx+s/2,y0+s/2+12,'512 × 512',{fs:11,a:'middle'});
  const bx=wx+s+22;b+=T(bx-11,y0+s/2+4,'+',{fs:16,a:'middle',w:700});
  b+=R(bx,y0,t,s,CL,' fill-opacity=".6"')+T(bx+t/2,y0-8,'B',{fs:13,a:'middle',w:700,fill:CL});
  const ax=bx+t+8;b+=R(ax,y0,s,t,CL,' fill-opacity=".85"')+T(ax+s/2,y0-8,'A: '+r+' × 512',{fs:12,a:'middle',w:700,fill:CL});
  b+=T(ax,y0+t+18,'B: 512 × '+r+', starts at 0',{fs:11.5,w:600,fill:CL});b+=T(ax,y0+t+34,'change = B A, rank ≤ '+r,{fs:11,fill:'var(--mute)'});
  const n=r*1024,pc={1:'0.39',4:'1.6',16:'6.25',64:'25'}[r];b+=T(ax,y0+t+56,n.toLocaleString('en-US')+' trained numbers,',{fs:11.5,w:600})+T(ax,y0+t+72,pc+'% of W\'s 262,144',{fs:11.5,w:600});
  el.innerHTML=SVG(Math.max(W,ax+s+2),y0+s+8,b,'Block 1 query matrix W, 512 by 512, beside LoRA matrices B (512 by '+r+') and A ('+r+' by 512) drawn to scale')});
document.querySelectorAll('.lo-ax').forEach(sg=>sg.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;AX=b.dataset.ax;
  document.querySelectorAll('.lo-ax button').forEach(x=>x.classList.toggle('on',x.dataset.ax===AX));all()}));
(function(){const sg=$('lo-f2r');if(sg)sg.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;sg.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f2r=+b.dataset.r;all()})})();

// ---- figure 3: (a) the share of full fine-tuning's change a rank-r matrix holds; (b) the job score against LoRA's rank
reg(function(){const el=$('lo-f3a');if(!el||!D.spec)return;const ks=['1','2','4','8','16','32','64','128','256'];
  const med=a=>{const s=a.slice().sort((x,y)=>x-y),n=s.length;return n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2};
  const att=ks.map(k=>[+k,med(['q','k','v','o'].map(n=>D.spec[n].share[k]))]),mlp=ks.map(k=>[+k,med(['up','down'].map(n=>D.spec[n].share[k]))]);
  LTWD.draw(el,'lossCurves',{logX:true,xRange:[1,256],yRange:[0,1],xLabel:'rank r',yLabel:'share of the change',yFmt:v=>Math.round(v*100)+'%',xFmt:v=>String(v),height:240,
    runs:[{name:'attention matrices',color:CQ,points:att},{name:'MLP matrices',color:CM,points:mlp},{name:'evenly spread (r/512)',color:'var(--mute)',dash:'4 4',points:ks.map(k=>[+k,+k/512])}],
    title:'Share of full fine-tuning\'s change held by its top r directions, median over robin\'s matrices'})});
reg(function(){const el=$('lo-f3b');if(!el||!D.ranks||!D.ranks.length)return;
  LTWD.draw(el,'lossCurves',{logX:true,xRange:[1,64],xLabel:'LoRA rank r',yLabel:'all three',xFmt:v=>String(v),height:220,yRange:[0,Math.max(0.45,D.sft.a3+0.04)],
    hlines:[{y:D.sft.a3,label:'full fine-tuning '+f3(D.sft.a3),color:CF}],
    runs:[{name:'LoRA',color:CL,points:D.ranks.map(x=>[x.r,x.a3])},{name:'LoRA (points)',color:CL,dots:true,points:D.ranks.map(x=>[x.r,x.a3])}],legend:false,
    title:'All three against LoRA rank on robin, with full fine-tuning as a line'})});

// ---- figure 4: the learning-rate sweep, LoRA at ranks 1, 16, 64 against full fine-tuning
reg(function(){const el=$('lo-f4');if(!el)return;const S=D.sweep||{};
  const runs=[{name:'full fine-tuning (lesson 8)',color:CF,points:D.full_lr.map(p=>[p[0],p[1]])}];
  [['1','LoRA rank 1','var(--c4)'],['16','LoRA rank 16',CL],['64','LoRA rank 64','var(--c6)']].forEach(([k,n,c])=>{if(S[k])runs.push({name:n,color:c,points:S[k].map(p=>[p[0],p[1]])})});
  const dots=runs.map(r=>({name:r.name,color:r.color,dots:true,points:r.points}));
  LTWD.draw(el,'lossCurves',{logX:true,xLabel:'peak learning rate',yLabel:'all three',xFmt:v=>v.toExponential(0).replace('e-','e−'),yRange:[0,0.45],runs:runs.concat(dots),legend:false,
    title:'All three against the peak learning rate: full fine-tuning and LoRA at ranks 1, 16 and 64'});
  el.insertAdjacentHTML('afterbegin','<div class="lg" style="display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;margin:0 0 4px">'+runs.map(r=>'<span><i style="display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:5px;background:'+r.color+'"></i>'+esc(r.name)+'</span>').join('')+'</div>')});

// scatter on the learn-forget plane: x plain-story loss, y all three
function plane(el,o){const W=RD.width(el),narrow=W<480,H=o.height||Math.round(Math.max(250,Math.min(360,W*0.62)));const L=narrow?42:50,Rr=narrow?54:70,Tp=10,B=40,pw=W-L-Rr,ph=H-Tp-B;
  const [x0,x1]=o.x,[y0,y1]=o.y,X=v=>L+(v-x0)/(x1-x0)*pw,Y=v=>Tp+(1-(v-y0)/(y1-y0))*ph;let b='';
  for(let v=Math.ceil(x0/(o.xs||0.2)-1e-9)*(o.xs||0.2);v<=x1+1e-9;v+=o.xs||0.2){b+='<line x1="'+r1(X(v))+'" x2="'+r1(X(v))+'" y1="'+Tp+'" y2="'+(Tp+ph)+'" stroke="var(--line)" stroke-width=".6"/>'+T(X(v),Tp+ph+14,v.toFixed((o.xs||0.2)<0.1?2:1),{fs:10.5,a:'middle',fill:'var(--mute)'})}
  for(let v=0;v<=y1+1e-9;v+=0.1){if(v<y0-1e-9)continue;b+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="var(--line)" stroke-width=".6"/>'+T(L-5,Y(v)+4,v.toFixed(1),{fs:10.5,a:'end',fill:'var(--mute)'})}
  b+=T(L+pw/2,H-6,o.xLabel||'raw plain-story loss (nats; right = more forgetting)',{fs:11.5,a:'middle',fill:'var(--mute)'});
  b+='<text x="12" y="'+r1(Tp+ph/2)+'" font-size="11.5" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 12 '+r1(Tp+ph/2)+')">all three (higher = more learned)</text>';
  (o.lines||[]).forEach(l=>{b+='<path d="'+l.pts.map((p,j)=>(j?'L':'M')+r1(X(p[0]))+' '+r1(Y(p[1]))).join('')+'" fill="none" stroke="'+l.color+'" stroke-width="1.6"'+(l.dash?' stroke-dasharray="'+l.dash+'"':'')+'/>'});
  (o.pts||[]).forEach(p=>{const x=X(p.x),y=Y(p.y);
    b+=p.sq?R(x-4,y-4,8,8,p.color):'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="4.2" fill="'+p.color+'"'+(p.hollow?' fill-opacity="0" stroke="'+p.color+'" stroke-width="1.8"':'')+'/>';
    if(p.label&&(!narrow||p.key))b+=T(x+(p.left?-7:7),y+(p.dy||4),p.label,{fs:10.5,a:p.left?'end':'start',fill:p.color,halo:true,w:600})});
  if(o.legend){let lx=L+6,ly=Tp+12;o.legend.forEach(g=>{b+='<circle cx="'+r1(lx+4)+'" cy="'+r1(ly-4)+'" r="4" fill="'+g[1]+'"/>'+T(lx+12,ly,g[0],{fs:11,halo:true});ly+=15})}
  el.innerHTML=SVG(W,H,b,o.label)}

// ---- figure 5: learns less, forgets less
reg(function(){const el=$('lo-f5');if(!el||!D.ranks)return;const NM={'lr3e-5':'lr 3e-5','lr1e-4':'lr 1e-4','robin-sft':'robin-sft','lr1e-3':'lr 1e-3','ep1':'1 epoch','ep4':'4 epochs','ep8':'8 epochs'};
  const OFF={'lr1e-3':{dy:16},'lr3e-5':{dy:16,left:true},'lr1e-4':{dy:-6},'ep1':{dy:12}};
  const K=AX;const pts=D.full_pts.map(p=>Object.assign({x:p[K],y:p.a3,color:CF,label:NM[p.name]||p.name,key:p.name==='robin-sft'},OFF[p.name]||{}));
  D.ranks.forEach(r=>pts.push({x:r[K],y:r.a3,color:CL,label:(r.r===1||r.r===16||r.r===64)?'r'+r.r:'',key:true,left:true,dy:4}));
  pts.push({x:D.base[K],y:D.base.a3,color:'var(--mute)',label:'robin-base',key:true,sq:true});
  const xr=K==='pn'?[1.3,1.62]:[1.3,2.1];
  plane(el,{pts:pts.filter(p=>p.x!=null&&p.x<=xr[1]),x:xr,xs:K==='pn'?0.05:0.2,y:[0,0.45],xLabel:K==='pn'?'story-words loss (right = more forgetting)':null,legend:[['full fine-tuning (lesson 8 runs)',CF],['LoRA, by rank',CL]],
    label:'Each run as a point: plain-story loss across, all three up. Full fine-tuning runs and LoRA runs at ranks 1 to 64.'})});

// ---- figure 6: the guest model's memory
reg(function(){const el=$('lo-f6');if(!el||!D.guest)return;const g=D.guest;
  const grp=(n,k,c)=>({name:n,bars:[{label:'between steps',v:g[k].between,color:c},{label:'peak, 1 × 512',v:g[k].peak1,color:c,op:0.55},{label:'peak, 4 × 512',v:g[k].peak4,color:c,op:0.3}]});
  hbars(el,{unit:' GB',groups:[grp('Full fine-tuning','full',CF),grp('LoRA, rank 16','lora',CL),grp('QLoRA (NF4 base)','qlora',CQ)],
    label:'Qwen2.5-0.5B-Instruct GPU memory for one training step: full, LoRA and QLoRA, between steps and at the peak with batch 1 and 4'})});

// ---- figure 8: model merging on the learn-forget plane
reg(function(){const el=$('lo-f8');if(!el||!D.mm||!D.mm.length)return;
  const K=AX;const path=D.mm.map(m=>[m[K],m.a3]);const pts=D.mm.map(m=>({x:m[K],y:m.a3,color:'var(--c4)',label:'λ = '+m.lam,key:m.lam!==0.25||true,left:m.lam<1&&m.lam!==0.75,dy:m.lam===1?-8:(m.lam===1.25?-8:4)}));
  (D.seeds_full||[]).forEach((s,i)=>pts.push({x:s[K],y:s.a3,color:CF,hollow:true,label:i?'':'3 seeds of full SFT',key:i===0,dy:22,left:true}));
  if(D.soup.soup3)pts.push({x:D.soup.soup3[K],y:D.soup.soup3.a3,color:'var(--c6)',label:'average of the 3',key:true,sq:true});
  if(D.soup.ties3)pts.push({x:D.soup.ties3[K],y:D.soup.ties3.a3,color:'var(--c2)',label:'TIES of the 3',key:true,sq:true,dy:14});
  const xs=pts.map(p=>p.x);plane(el,{lines:[{pts:path,color:'var(--c4)',dash:'5 4'}],pts,x:[Math.min(1.3,Math.min(...xs)-0.05),Math.max(...xs)+0.1],y:[0,0.45],xs:K==='pn'?0.1:0.2,xLabel:K==='pn'?'story-words loss (right = more forgetting)':null,
    legend:[['robin-base + λ × task vector',"var(--c4)"],['full SFT seeds',CF],['merges of the 3 seeds','var(--c6)']],
    label:'Model merging on robin: the task-vector path from robin-base to robin-sft and beyond, the average and the TIES merge of three seeds'})});

// ---- the pipeline, LoRA lit
reg(function(){const el=$('lo-pipe');if(el)LTWD.draw(el,'pipeline',{hl:['sft','lora']})});
})();
