// ---- Reading tab figures of lesson 5 (prefix dp). Data: window.DPD (22_js_dp_0data.js, written by src/make_data.py from src/out/*.json).
(function(){
'use strict';
const D=window.DPD;if(!D||!window.RD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const R=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'"'+(o.rx!==undefined?' rx="'+o.rx+'"':' rx="3"')+' fill="'+(o.fill||'none')+'"'+(o.fo!==undefined?' fill-opacity="'+o.fo+'"':'')+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const Ln=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(o.stroke||'var(--mute)')+'" stroke-width="'+(o.sw||1.5)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.arrow?' marker-end="url(#dp-arr)"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const ARR='<defs><marker id="dp-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker></defs>';
const GC=['var(--c1)','var(--c2)','var(--c3)','var(--c4)'];
const f1d=x=>x.toFixed(1),f2d=x=>x.toFixed(2);
const capSteps=(capId,listId,i,n,extra)=>{const items=[...$(listId).children];$(capId).textContent=(i+1)+' of '+n+': '+items[i].textContent+(extra||'')};

// ---------------------------------------------------------------- figure 0: too slow, too big
function f0(){const el=$('dp-f0');if(!el)return;const W=RD.width(el),narrow=W<480,L=narrow?58:70,pw=W-L-10;let b='';
  b+=T(0,13,'Too slow: robin-base on one GPU',{fs:12.5,w:600});
  b+=T(L-6,36,'GPU 0',{fs:12,a:'end',fill:GC[0],w:600})+R(L,23,pw,20,{fill:GC[0],fo:.75})+T(L+pw/2,37,'robin-base: '+Math.round(D.rb_wall)+' s of training',{fs:12,a:'middle',fill:'var(--card)',w:600});
  b+=T(L-6,62,'GPU 1',{fs:12,a:'end',fill:GC[1],w:600})+R(L,49,pw,20,{stroke:'var(--line)',dash:'4 3'})+T(L+pw/2,63,'idle',{fs:12,a:'middle',fill:'var(--mute)'});
  const z=D.big,yb=100,cap=z.gpu_GB,tot=z.states_GB,mx=tot*1.05,X=v=>L+pw*v/mx,parts=[['weights',GC[0]],['gradients',GC[2]],['m',GC[3]],['v','var(--c5)']];
  b+=T(0,yb-12,narrow?'Too big: model states of 2.28B weights':'Too big: '+z.N_txt+' weights, model states on one GPU',{fs:12.5,w:600});
  let x=0;parts.forEach(([n,c],k)=>{const w=z.w_GB;b+=R(X(x),yb,X(x+w)-X(x)-1,26,{fill:c,fo:.75,rx:2});b+=T((X(x)+X(x+w))/2,yb+17,narrow?n.slice(0,4):n,{fs:11.5,a:'middle',fill:'var(--card)',w:600});x+=w});
  b+=Ln(X(cap),yb-6,X(cap),yb+34,{stroke:'var(--bad)',dash:'4 3',sw:2})+T(X(cap)-4,yb+48,'one GPU: '+f1d(cap)+' GB',{fs:11.5,a:'end',fill:'var(--bad)'});
  b+=T(narrow?L:L+pw,narrow?yb+64:yb+48,(narrow?'all four: ':'')+f1d(tot)+' GB',{fs:11.5,a:narrow?'start':'end',w:600});
  b+=T(L-6,yb+17,'GPU 0',{fs:12,a:'end',fill:GC[0],w:600});
  el.innerHTML=SVG(W,yb+(narrow?72:56),b,'robin-base took '+Math.round(D.rb_wall)+' s on GPU 0 while GPU 1 was idle; a 2.28-billion-weight model needs 36.5 GB of model states against 33.7 GB')}

// ---------------------------------------------------------------- figure 1: one DDP step (stepper)
const F1N=5;
function f1draw(i){const el=$('dp-f1');if(!el)return;const W=RD.width(el),narrow=W<480;let b=ARR;
  const colW=(W-24)/2,cell=Math.min(narrow?11:14,(colW-20)/8-2);
  // the batch: 64 squares (8 x 8), windows 0-31 for GPU 0 (top half), 32-63 for GPU 1
  const bx=W/2-(8*(cell+2))/2,by=18;b+=T(W/2,12,'the step\'s batch: 64 windows',{fs:11.5,a:'middle',fill:'var(--mute)'});
  for(let k=0;k<64;k++){const r=Math.floor(k/8),c=k%8,col=i>=1?(k<32?GC[0]:GC[1]):'var(--mute)';b+=R(bx+c*(cell+2),by+r*(cell+2),cell,cell,{fill:col,fo:i>=1?.8:.35,rx:2,cls:i===1?'rd-new':''})}
  const y0=by+8*(cell+2)+22,gh=narrow?150:160;
  for(let g=0;g<2;g++){const x=12+g*(colW),w=colW-12,col=GC[g];
    b+=R(x,y0,w,gh,{stroke:col,sw:1.5,rx:8});b+=T(x+8,y0+16,'GPU '+g+(narrow?'':' (rank '+g+')'),{fs:12,w:600,fill:col});
    b+=R(x+8,y0+24,w-16,26,{fill:'var(--soft)',stroke:'var(--line)'});b+=T(x+w/2,y0+41,i>=4?'robin, updated (same)':'robin: all 27.4M weights',{fs:11.5,a:'middle',w:i>=4?600:400});
    if(i>=1)b+=T(x+w/2,y0+68,'windows '+(g?'32 to 63':'0 to 31'),{fs:11.5,a:'middle',fill:col,cls:i===1?'rd-new':''});
    if(i>=2)b+=R(x+8,y0+78,w-16,24,{fill:col,fo:.18,stroke:col,cls:i===2?'rd-new':''})+T(x+w/2,y0+94,'forward, backward → g'+g,{fs:11.5,a:'middle'});
    if(i>=3)b+=R(x+8,y0+110,w-16,24,{fill:'var(--c3)',fo:.2,stroke:'var(--c3)',cls:i===3?'rd-new':''})+T(x+w/2,y0+126,'g = (g0 + g1) / 2',{fs:11.5,a:'middle',w:600});
    if(i>=4)b+=T(x+w/2,y0+150,'clip, AdamW: same step',{fs:11.5,a:'middle',w:600,fill:'var(--c3)',cls:'rd-new'})}
  if(i===3){const ya=y0+122;b+=Ln(12+colW-18,ya,12+colW+6,ya,{arrow:true,stroke:'var(--ink)',cls:'rd-new'})+Ln(12+colW+6,ya+6,12+colW-18,ya+6,{arrow:true,stroke:'var(--ink)',cls:'rd-new'})}
  el.innerHTML=SVG(W,y0+gh+6,b,'One DDP step on two GPUs, step '+(i+1)+' of '+F1N)}
let a1=null;function f1(){if(!$('dp-f1c'))return;if(!a1)a1=RD.anim({card:'dp-f1c',ctl:'dp-f1k',n:F1N,list:'sx-f1',label:'Step of one DDP step',ms:4200,draw:i=>{f1draw(i);capSteps('dp-f1cap','sx-f1',i,F1N)}});else a1.redraw()}

// ---------------------------------------------------------------- figure 2: DDP against accumulation (curves)
function f2(){const el=$('dp-f2');if(!el||!window.LTWD)return;const E=D.equal,pts=a=>a.map((v,k)=>[(k+1)*20,v]);
  LTWD.draw(el,'lossCurves',{runs:[{name:'one GPU, 2 × 32',points:pts(E.one_gpu_2x32),color:'var(--c1)'},{name:'DDP, 2 × 32 (dots)',points:pts(E.ddp_2x32),color:'var(--c2)',dots:true}],
    xLabel:'step',yLabel:'training loss (nats per token)',yRange:[2,7.5],height:250})}

// ---------------------------------------------------------------- figure 3: ring all-reduce on 4 GPUs (stepper)
const F3N=7,P=['A','B','C','D'];
// state after k ring steps: cell[g][p] = sorted list of GPUs whose numbers are summed in
function ring(k){const S=[];for(let g=0;g<4;g++){S.push([]);for(let p=0;p<4;p++)S[g].push([g])}const sends=[];
  for(let s=0;s<Math.min(k,6);s++){const step=[];const snap=S.map(r=>r.map(c=>c.slice()));
    for(let g=0;g<4;g++){const to=(g+1)%4;if(s<3){const p=((g-1-s)%4+4)%4;S[to][p]=[...new Set(snap[to][p].concat(snap[g][p]))].sort();step.push([g,to,p])}
      else{const p=((g-(s-3))%4+4)%4;S[to][p]=snap[g][p].slice();step.push([g,to,p])}}
    sends.push(step)}
  return {S,last:sends.length?sends[sends.length-1]:[],prev:sends.length>1?sends[sends.length-2]:[]}}
const F3K=[0,1,2,3,4,6,6];
function f3draw(i){const el=$('dp-f3');if(!el)return;const W=RD.width(el),narrow=W<480;let b=ARR;
  const k=F3K[i],st=ring(k),cw=(W-30)/4,ch=narrow?26:30,top=34,lab=0;
  for(let g=0;g<4;g++){const x=24+g*cw;b+=T(x+cw/2-6,16,'GPU '+g,{fs:12,a:'middle',w:600,fill:GC[g]});
    for(let p=0;p<4;p++){const y=top+p*(ch+8),c=st.S[g][p],w=cw-24;
      if(g===0)b+=T(12,y+ch/2+4,P[p],{fs:12,a:'middle',fill:'var(--mute)',w:600});
      c.forEach((src,j)=>{b+=R(x+j*w/c.length,y,w/c.length,ch,{fill:GC[src],fo:.75,rx:0})});
      b+=R(x,y,w,ch,{stroke:c.length===4?'var(--ink)':'var(--line)',sw:c.length===4?2:1,rx:3});
      if(c.length===4)b+=T(x+w/2,y+ch/2+4,'sum',{fs:11,a:'middle',w:600,fill:'var(--card)'})}}
  // arrows for the sends of this step
  const sends=i===5?st.last.concat(st.prev):(k>0&&i!==6?st.last:[]);
  for(const [g,to,p] of sends){const y=top+p*(ch+8)+ch/2,x1=24+g*cw+cw-24,x2=24+to*cw;
    if(to>g)b+=Ln(x1+1,y,x2-2,y,{arrow:true,stroke:'var(--ink)',sw:1.6,cls:'rd-new'});
    else{const yy=top+4*(ch+8)+4;b+='<path d="M'+r1(24+g*cw+(cw-24)/2)+' '+r1(top+p*(ch+8)+ch)+'V'+r1(yy)+'H'+r1(24+(cw-24)/2)+'V'+r1(top+p*(ch+8)+ch+2)+'" fill="none" stroke="var(--ink)" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#dp-arr)" class="rd-new"/>'}}
  const yb=top+4*(ch+8)+22,phase=i===0?'start':i<=3?'reduce-scatter, step '+i+' of 3':i<=5?'all-gather':'done: every GPU has the whole sum';
  const sent='each GPU has sent '+(Math.min(k,6))+' × ¼ of the tensor';
  if(narrow){b+=T(W/2,yb,phase,{fs:11.5,a:'middle',fill:'var(--mute)'})+T(W/2,yb+15,sent,{fs:11.5,a:'middle',fill:'var(--mute)'})}
  else b+=T(W/2,yb,phase+' · '+sent,{fs:11.5,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(W,yb+(narrow?23:8),b,'Ring all-reduce on 4 GPUs, step '+(i+1)+' of '+F3N)}
let a3=null;function f3(){if(!$('dp-f3c'))return;if(!a3)a3=RD.anim({card:'dp-f3c',ctl:'dp-f3k',n:F3N,list:'sx-f3',label:'Step of the ring all-reduce',ms:4200,draw:i=>{f3draw(i);capSteps('dp-f3cap','sx-f3',i,F3N)}});else a3.redraw()}
function colltab(){const t=$('dp-colltab');if(!t||t.dataset.done)return;t.dataset.done=1;
  let h='<tr><th class="n">Size</th><th class="n">all-reduce</th><th class="n">reduce-scatter</th><th class="n">all-gather</th><th class="n">bus bandwidth</th></tr>';
  for(const r of D.coll)h+='<tr><td class="n">'+(r.MiB>=1024?(r.MiB/1024)+' GiB':r.MiB+' MiB')+'</td><td class="n">'+(r.ar<1?r.ar.toFixed(3):r.ar.toFixed(2))+'</td><td class="n">'+(r.rs<1?r.rs.toFixed(3):r.rs.toFixed(2))+'</td><td class="n">'+(r.ag<1?r.ag.toFixed(3):r.ag.toFixed(2))+'</td><td class="n">'+r.bus.toFixed(1)+'</td></tr>';
  t.innerHTML=h}

// ---------------------------------------------------------------- figure 4: where the step's time goes
// figure 4: one step's measured timeline at robin-base's batch (stepper): one GPU, plain DDP, overlap
const F4N=4;
function f4draw(i){const el=$('dp-f4');if(!el)return;const t=D.tl,W=RD.width(el),narrow=W<480,L=narrow?84:124,pw=W-L-(narrow?40:56);let b='';
  const o64=t.one_gpu_64,o32=t.one_gpu_32,d=t.ddp_32,h=t.hand_32,bw32=o32.bwd-o32.fwd,ideal=o32.fwd+Math.max(bw32,t.allreduce_alone_ms)+(o32.step-o32.bwd);
  const mx=o64.step*1.04,X=v=>L+pw*v/mx,H=narrow?18:20;
  const bar=(x0,x1,y,c,lab,o)=>{let r=R(X(x0),y,Math.max(1,X(x1)-X(x0)-0.5),H,Object.assign({fill:c,fo:.8,rx:2},o||{}));if(lab&&X(x1)-X(x0)>(narrow?22:30))r+=T((X(x0)+X(x1))/2,y+H*0.7,lab,{fs:narrow?10:11,a:'middle',fill:'var(--card)',w:600});return r};
  const rows=[];
  rows.push(['one GPU, 64',y=>bar(0,o64.fwd,y,GC[0],'fwd')+bar(o64.fwd,o64.bwd,y,GC[2],'backward')+bar(o64.bwd,o64.step,y,'var(--c5)',''),o64.step,1]);
  rows.push([narrow?'DDP, 32 each':'DDP, 32 each',y=>bar(0,d.fwd,y,GC[0],'fwd')+bar(d.fwd,d.fwd+bw32,y,GC[2],'bwd')+bar(d.fwd+bw32,d.bwd,y,GC[1],narrow?'all-red.*':'all-reduce (inferred)',{fo:.55})+bar(d.bwd,d.step,y,'var(--c5)',''),d.step,1]);
  rows.push([narrow?'hook, 32':'hook overlap, 32 each',y=>bar(0,h.fwd,y,GC[0],'fwd')+bar(h.fwd,h.bwd,y,GC[2],'backward')+bar(h.first,h.comm,y+H+2,GC[1],'all-reduce',{fo:.65})+bar(h.comm,h.step,y,'var(--c5)',''),h.step,2]);
  let y=30;rows.forEach(([n,draw,tot,lanes],k)=>{if(k<=Math.min(i,2)){b+=T(L-6,y+H*0.7,n,{fs:narrow?11:12,a:'end'});b+=draw(y);b+=T(X(tot)+3,y+H*0.7,f1d(tot),{fs:11,w:600})}y+=lanes*(H+2)+10});
  if(i>=3){b+=Ln(X(ideal),24,X(ideal),y-6,{dash:'4 3',stroke:'var(--c3)'});b+=T(X(ideal)+(narrow?3:4),y+8,(narrow?'perfect ':'perfect overlap ')+f1d(ideal)+' ms',{fs:11,fill:'var(--c3)',a:X(ideal)>W*0.6?'end':'start'})}
  // axis
  const ya=y+16;b+=Ln(L,ya,X(o64.step),ya,{stroke:'var(--mute)'});for(let v=0;v<=o64.step;v+=5){b+=Ln(X(v),ya,X(v),ya+4,{stroke:'var(--mute)'});b+=T(X(v),ya+15,v+(v?'':' ms'),{fs:10.5,a:'middle',fill:'var(--mute)'})}
  b+=T(0,14,['One GPU, robin-base\'s 64 windows','DDP: the all-reduce after backward','The hook: sending beside backward','Against perfect overlap'][i],{fs:12.5,w:600});
  el.innerHTML=SVG(W,ya+22,b,'Measured timeline of one robin step: '+['one GPU','plain DDP','overlap','perfect overlap'][i])}
let a4=null;function f4(){if(!$('dp-f4c'))return;if(!a4)a4=RD.anim({card:'dp-f4c',ctl:'dp-f4k',n:F4N,list:'sx-f4',label:'Step of the timeline',ms:4600,draw:i=>{f4draw(i);capSteps('dp-f4cap','sx-f4',i,F4N)}});else a4.redraw()}

// ---------------------------------------------------------------- figure 5: ZeRO stages on heron (stepper)
const F5N=4,F5M=['ddp_view','zero1','zero2','fsdp'];
function f5draw(i){const el=$('dp-f5');if(!el)return;const W=RD.width(el),narrow=W<480,L=narrow?50:58,pw=W-L-(narrow?54:70),Z=D.zero,N=D.N_heron,w4=N*4/1e9;let b='';
  // one moment: the peak, at the end of forward. weights, DDP's gradient buckets, m, v (whole or this GPU's half), then the activations
  const half=[[false,false,false],[false,true,true],[false,true,true],[true,true,true]][i],bk=i===0;
  const mx=Z.ddp_view.peak*1.04,X=v=>L+pw*v/mx;
  const parts=[['weights',GC[0],half[0]?w4/2:w4],...(bk?[['buckets',GC[2],w4]]:[]),['m',GC[3],half[1]?w4/2:w4],['v','var(--c5)',half[2]?w4/2:w4]];
  for(let g=0;g<2;g++){const y=26+g*46;b+=T(L-6,y+16,'GPU '+g,{fs:12,a:'end',w:600,fill:GC[g]});let x=0;
    parts.forEach(([n,c,w])=>{b+=R(X(x),y,X(x+w)-X(x)-1,24,{fill:c,fo:.8,rx:2});const lab=(narrow?n.slice(0,1):n)+(w<w4?' ½':'');if(X(x+w)-X(x)>(narrow?18:34))b+=T((X(x)+X(x+w))/2,y+16,lab,{fs:11,a:'middle',fill:'var(--card)',w:600});x+=w});
    const st=Z[F5M[i]],xa=x+st.act;
    b+=R(X(x),y,X(xa)-X(x)-1,24,{fill:'var(--mute)',fo:.3,stroke:'var(--mute)',dash:'3 3',rx:2});if(X(xa)-X(x)>70)b+=T((X(x)+X(xa))/2,y+16,'activations',{fs:11,a:'middle'});
    b+=T(X(st.peak)+4,y+16,f2d(st.peak)+' GB',{fs:11.5,w:600})}
  const names=['DDP','ZeRO stage 1','ZeRO stage 2','ZeRO stage 3 (FSDP)'];
  b+=T(0,14,names[i]+(narrow?': the peak':': each GPU at the peak, the end of forward'),{fs:12.5,w:600});
  b+=T(0,132,'peak '+f2d(Z[F5M[i]].peak)+' GB'+(i?'; DDP '+f2d(Z.ddp_view.peak):'')+(narrow?'':'; no gradient exists yet'),{fs:11.5,fill:'var(--mute)'});
  el.innerHTML=SVG(W,140,b,'heron memory per GPU at the peak, '+names[i])}
let a5=null;function f5(){if(!$('dp-f5c'))return;if(!a5)a5=RD.anim({card:'dp-f5c',ctl:'dp-f5k',n:F5N,list:'sx-f5',label:'Step of the ZeRO stages',ms:4600,draw:i=>{f5draw(i);capSteps('dp-f5cap','sx-f5',i,F5N)}});else a5.redraw()}

// ---------------------------------------------------------------- figure 6: one FSDP step (stepper)
const F6N=5;
function f6draw(i){const el=$('dp-f6');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';
  const L=narrow?48:56,bw=(W-L-10)/3,bh=30;
  // which blocks are whole on each step: forward block 1 (and 2 prefetched), forward 3, backward (block 2 shown), none
  const whole=[[],[0,1],[2],[1],[]][i],grads=i===3?[2,1]:i===4?[0,1,2]:[];
  const ttl=['Each GPU stores half of every block','Forward: block 1 gathered, block 2 prefetched','Forward: block 3 gathered; blocks 1 and 2 freed','Backward: block 2 gathered again; block 3\'s gradients reduce-scattered','Optimiser step on each GPU\'s halves'][i];
  b+=T(narrow?4:L,14,narrow&&i===3?'Backward: block 2 gathered again;':ttl,{fs:12,w:600});if(narrow&&i===3)b+=T(4,28,'block 3\'s gradients reduce-scattered',{fs:12,w:600});
  for(let g=0;g<2;g++){const y=36+g*(bh+40);b+=T(L-6,y+bh/2+4,'GPU '+g,{fs:12,a:'end',w:600,fill:GC[g]});
    for(let k=0;k<3;k++){const x=L+k*bw+3,w=bw-8,half=w/2,own=g===0?x:x+half,oth=g===0?x+half:x;
      b+=R(own,y,half,bh,{fill:GC[g],fo:i===4?.95:.75,rx:2,cls:i===4?'rd-new':''});
      b+=R(oth,y,half,bh,whole.includes(k)?{fill:GC[1-g],fo:.45,rx:2,cls:'rd-new'}:{stroke:'var(--line)',dash:'4 3',rx:2});
      b+=T(x+w/2,y+bh/2+4,'block '+(k+1),{fs:11.5,a:'middle',w:600,fill:'var(--ink)'});
      if(grads.includes(k))b+=R(own,y+bh+4,half,8,{fill:'var(--c3)',fo:.8,rx:2,cls:'rd-new'})}}
  const yb=36+2*(bh+40)-6;
  const leg=['solid: the half this GPU stores','faded: the other half, gathered for now','dashed: not on this GPU'].concat(grads.length?['green: its share of the gradient']:[]);
  const per=narrow?1:2;for(let k=0;k<leg.length;k++)b+=T(narrow?4:L+(k%per)*(W-L)/2,yb+Math.floor(k/per)*15,leg[k],{fs:11,fill:'var(--mute)'});
  const hgt=yb+Math.ceil(4/per)*15;
  el.innerHTML=SVG(W,hgt,b,'One FSDP step on two GPUs, step '+(i+1)+' of '+F6N)}
let a6=null;function f6(){if(!$('dp-f6c'))return;if(!a6)a6=RD.anim({card:'dp-f6c',ctl:'dp-f6k',n:F6N,list:'sx-f6',label:'Step of one FSDP step',ms:4600,draw:i=>{f6draw(i);capSteps('dp-f6cap','sx-f6',i,F6N)}});else a6.redraw()}

// ---------------------------------------------------------------- figure 7: resume (curves)
function f7(){const el=$('dp-f7');if(!el||!window.LTWD)return;const Rr=D.resume,pts=(m,lo)=>Object.keys(Rr[m]).map(Number).filter(k=>k>=lo).sort((a,b)=>a-b).map(k=>[k,Rr[m][k]]);
  LTWD.draw(el,'lossCurves',{runs:[{name:'full run',points:pts('full',100),color:'var(--mute)',width:3},{name:'resumed',points:pts('resume',151),color:'var(--c1)',dots:true},
      {name:'no optimiser',points:pts('resume_no_opt',151),color:'var(--c2)'},{name:'no data position',points:pts('resume_no_data',151),color:'var(--c3)',dash:'5 3'}],
    vlines:[{x:150,label:'saved'},{x:200,label:'killed'}],xLabel:'step',yLabel:'training loss (nats per token)',height:260})}

function pipe(){const el=$('dp-pipe');if(el&&window.LTWD)LTWD.draw(el,'pipeline',{hl:'pretrain'})}
function all(){f0();f1();f2();f3();colltab();f4();f5();f6();f7();pipe()}
RD.onRender(all);RD.onResize(()=>{f0();if(a1)a1.redraw();f2();if(a3)a3.redraw();if(a4)a4.redraw();if(a5)a5.redraw();if(a6)a6.redraw();f7();pipe()});
if(document.readyState!=='loading')all();else addEventListener('DOMContentLoaded',all);
})();
