// ---- Reading tab figures of lesson 6 (prefix mp). Data: window.MPD (22_js_mp_0data.js, written by src/make_data.py).
// The pipeline simulator below is the same algorithm as src/pipe_sim.py (check_page.mjs compares their results).
(function(){
'use strict';
const D=window.MPD;if(!D||!window.RD)return;
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const R=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'"'+(o.rx!==undefined?' rx="'+o.rx+'"':' rx="3"')+' fill="'+(o.fill||'none')+'"'+(o.fo!==undefined?' fill-opacity="'+o.fo+'"':'')+(o.stroke?' stroke="'+o.stroke+'"':'')+(o.sw?' stroke-width="'+o.sw+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const fmtI=n=>Math.round(n).toLocaleString('en-GB');
const pc=x=>Math.round(100*x)+'%';
const GC=['var(--c1)','var(--c2)','var(--c3)','var(--c4)'];
const HATCH='<defs><pattern id="mp-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--soft)"/><line x1="0" y1="0" x2="0" y2="6" stroke="var(--line)" stroke-width="2.4"/></pattern></defs>';

// ---------------------------------------------------------------- the pipeline simulator (same as src/pipe_sim.py)
function tasks(p,m,v,sched){const L=[];for(let r=0;r<p;r++)L.push([]);
  if(sched==='gpipe'){for(let r=0;r<p;r++){for(let i=0;i<m;i++)L[r].push(['F',r,i]);for(let i=0;i<m;i++)L[r].push(['B',r,i])}}
  else if(sched==='1f1b'){for(let r=0;r<p;r++){const w=Math.min(p-r-1,m),s=[];for(let i=0;i<w;i++)s.push(['F',r,i]);
    for(let j=0;j<m-w;j++){s.push(['F',r,w+j]);s.push(['B',r,j])}for(let j=m-w;j<m;j++)s.push(['B',r,j]);L[r]=s}}
  else{const tot=m*v,ch=(k,f)=>{const c=Math.floor((k%(p*v))/p);return f?c:v-c-1},mb=k=>Math.floor(k/(p*v))*p+k%p;
    for(let r=0;r<p;r++){const w=Math.min((p-r-1)*2+(v-1)*p,tot),s=[];for(let k=0;k<w;k++)s.push(['F',ch(k,true)*p+r,mb(k)]);
      for(let j=0;j<tot-w;j++){s.push(['F',ch(w+j,true)*p+r,mb(w+j)]);s.push(['B',ch(j,false)*p+r,mb(j)])}
      for(let j=tot-w;j<tot;j++)s.push(['B',ch(j,false)*p+r,mb(j)]);L[r]=s}}
  return L}
function simulate(p,m,v,sched){const S=p*v,L=tasks(p,m,v,sched),done=new Map(),free=new Array(p).fill(0),ptr=new Array(p).fill(0),tr=[];
  const dur={F:1/v,B:2/v},held=new Array(p).fill(0),peak=new Array(p).fill(0);for(let r=0;r<p;r++)tr.push([]);
  let left=L.reduce((a,x)=>a+x.length,0);const key=(k,s,i)=>k+s+'_'+i;
  while(left){let prog=false;for(let r=0;r<p;r++){if(ptr[r]>=L[r].length)continue;const [k,s,i]=L[r][ptr[r]];
      let deps=k==='F'?(s>0?[key('F',s-1,i)]:[]):[key('F',s,i)].concat(s<S-1?[key('B',s+1,i)]:[]);
      if(deps.every(d=>done.has(d))){const t0=Math.max(free[r],...deps.map(d=>done.get(d))),t1=t0+dur[k];done.set(key(k,s,i),t1);free[r]=t1;ptr[r]++;left--;prog=true;
        tr[r].push({k,s,i,t0,t1});held[r]+=k==='F'?1:-1;peak[r]=Math.max(peak[r],held[r]/v)}}
    if(!prog)throw new Error('pipeline deadlock '+sched)}
  const Tt=Math.max(...free),ideal=m*3;return {time:Tt,idle:(Tt-ideal)/Tt,peak,tr}}
window.MPSIM=simulate;

// timeline drawing: rows are GPUs, boxes forward (blue) and backward (green), numbers are micro-batches
function timeline(el,p,m,v,sched,o){o=o||{};const W=RD.width(el),narrow=W<480,res=simulate(p,m,v,sched);
  const lab=narrow?40:54,pr=o.peak?(narrow?34:54):6,pw=W-lab-pr,rh=narrow?22:26,gap=6,Tt=res.time,X=t=>lab+t/Tt*pw;let b=HATCH;
  for(let r=0;r<p;r++){const y=8+r*(rh+gap);b+=T(lab-6,y+rh/2+4,'GPU '+r,{fs:11.5,a:'end',fill:'var(--mute)'});
    b+=R(lab,y,pw,rh,{fill:'url(#mp-hatch)',rx:2});
    for(const t of res.tr[r]){const x=X(t.t0),w=X(t.t1)-X(t.t0),chunk=Math.floor(t.s/p),col=t.k==='F'?'var(--c1)':'var(--c3)';
      b+=R(x+0.5,y+1,w-1,rh-2,{fill:col,fo:chunk?0.45:0.85,rx:2});
      if(w>=(narrow?9:11))b+=T(x+w/2,y+rh/2+4,String(t.i+1),{fs:narrow?10.5:11.5,a:'middle',fill:chunk?'var(--ink)':'var(--card)',w:600})}
    if(o.peak)b+=T(W-2,y+rh/2+4,(narrow?'':'holds ')+(Math.round(res.peak[r]*10)/10),{fs:11,a:'end',fill:'var(--ink)'})}
  if(o.band){const x0=X(o.band[0]),x1=X(o.band[1]);b+=R(x0,2,x1-x0,p*(rh+gap)+2,{fill:'var(--acc)',fo:.12,stroke:'var(--acc)',rx:4,cls:'rd-new'})}
  const yb=8+p*(rh+gap);
  b+=T(lab,yb+12,'time →',{fs:11,fill:'var(--mute)'});
  b+=R(lab+48,yb+3,12,10,{fill:'var(--c1)',fo:.85})+T(lab+64,yb+12,'forward',{fs:11,fill:'var(--mute)'});
  b+=R(lab+118,yb+3,12,10,{fill:'var(--c3)',fo:.85})+T(lab+134,yb+12,'backward',{fs:11,fill:'var(--mute)'});
  if(!narrow)b+=R(lab+194,yb+3,12,10,{fill:'url(#mp-hatch)'})+T(lab+210,yb+12,'idle',{fs:11,fill:'var(--mute)'});
  if(o.peak)b+=T(W-2,yb+12,narrow?'held':'micro-batches held',{fs:11,a:'end',fill:'var(--mute)'});
  el.innerHTML=SVG(W,yb+20,b,'Pipeline timeline: '+p+' stages, '+m+' micro-batches, '+sched);return res}

// ---------------------------------------------------------------- figure 0: the two walls
function f0(){const el=$('mp-f0');if(!el)return;const W=RD.width(el),narrow=W<480,L=narrow?92:118,pw=W-L-8,c=D.counts.llama;let b='';
  const bar=(y,frac,col,label,val)=>R(L,y,pw*frac,18,{fill:col,fo:.8})+T(L-6,y+13,label,{fs:12,a:'end'})+T(L+pw*frac+(frac>0.7?-4:4),y+13,val,{fs:12,a:frac>0.7?'end':'start',w:600,fill:frac>0.7?'var(--card)':'var(--ink)'});
  b+=T(0,12,'Too few sequences',{fs:12.5,w:600});
  b+=bar(20,1,'var(--c4)','GPUs',fmtI(c.gpus));
  b+=bar(44,c.seqs_per_step/c.gpus,'var(--c1)','sequences',fmtI(c.seqs_per_step)+(narrow?'':' per step (1 in 8)'));
  b+=T(0,92,'One sequence is big (this wall has another way round)',{fs:12.5,w:600});
  const mx=c.act_seq_GB*1.04;
  b+=bar(100,c.act_seq_GB/mx,'var(--c2)','activations',Math.round(c.act_seq_GB)+' GB');
  b+=bar(124,c.layer_inputs_seq_GB/mx,'var(--c5)',narrow?'recomputed':'with recomputation',c.layer_inputs_seq_GB.toFixed(1)+' GB');
  b+=bar(148,80/mx,'var(--c3)','one H100','80 GB');
  b+='<line x1="'+r1(L+pw*80/mx)+'" x2="'+r1(L+pw*80/mx)+'" y1="96" y2="170" stroke="var(--bad)" stroke-dasharray="3 3"/>';
  el.innerHTML=SVG(W,180,b,'Llama 3 405B: 16,384 GPUs against 2,048 sequences; 575 GB of activations against 80 GB')}

// ---------------------------------------------------------------- figure 1: tensor parallelism stepper
const F1N=5;
function f1draw(i){const el=$('mp-f1');if(!el)return;const W=RD.width(el),narrow=W<480;let b='';
  const lane=narrow?96:112,top=26,gapL=narrow?34:40;
  // widths: proportional to the matrix's columns (512 -> u)
  const lw=narrow?0:0,avail=W-8-(narrow?54:64);const u=avail/7.2;const xX=4,xW=xX+u+10,xH=xW+2*u*0.9+10,xD=xH+2*u*0.9+10,xZ=xD+u+10,xS=xZ+u+14;
  const th=narrow?46:56;
  for(let r=0;r<2;r++){const y=top+r*(lane+gapL),col=GC[r],cy=y+(lane-th)/2;
    b+=T(xX,y-4,'GPU '+r,{fs:12,w:600,fill:col});
    b+=R(xX,cy,u,th,{fill:'var(--mute)',fo:.35,stroke:'var(--mute)'})+(narrow?T(xX+u/2,cy+th/2+4,'X',{fs:12,a:'middle',w:600}):T(xX+u/2,cy+th/2-2,'X',{fs:12,a:'middle',w:600})+T(xX+u/2,cy+th/2+12,'tokens × 512',{fs:10.5,a:'middle',fill:'var(--ink)'}));
    // W_up slice: 512 x 1024 (height ~ u, width 2u*0.9)
    const wh=Math.min(lane-8,u*1.1),wy=y+(lane-wh)/2,ww=2*u*0.9;
    if(i>=1){b+=R(xW,wy,ww,wh,{fill:col,fo:.75,cls:i===1?'rd-new':''})+T(xW+ww/2,wy+wh/2-2,'W_up,'+r,{fs:11.5,a:'middle',w:600,fill:'var(--card)'})+T(xW+ww/2,wy+wh/2+12,narrow?'512×1,024':'512 × 1,024',{fs:narrow?9.5:11,a:'middle',fill:'var(--card)'});}
    else b+=R(xW,wy,ww,wh,{stroke:'var(--line)',dash:'4 3'})+T(xW+ww/2,wy+wh/2+4,'W_up',{fs:11.5,a:'middle',fill:'var(--mute)'});
    // H slice: tokens x 1024
    if(i>=1){const hc=i>=2?'var(--c5)':col;b+=R(xH,cy,ww,th,{fill:hc,fo:i>=2?.55:.35,stroke:col,cls:i===1||i===2?'rd-new':''})+T(xH+ww/2,cy+th/2-2,(i>=2&&!narrow?'GELU(':'')+'H'+r+(i>=2&&!narrow?')':''),{fs:11.5,a:'middle',w:600})+T(xH+ww/2,cy+th/2+12,narrow?(i>=2?'GELU':'×1,024'):'tokens × 1,024',{fs:narrow?9.5:11,a:'middle',fill:'var(--mute)'})}
    else b+=R(xH,cy,ww,th,{stroke:'var(--line)',dash:'4 3'});
    // W_down slice: 1024 x 512 (taller than wide)
    const dh=Math.min(lane-4,u*1.6),dy=y+(lane-dh)/2;
    if(i>=3)b+=R(xD,dy,u,dh,{fill:col,fo:.75,cls:i===3?'rd-new':''})+T(xD+u/2,dy+dh/2-2,narrow?'W_dn':'W_dn,'+r,{fs:narrow?10:11,a:'middle',w:600,fill:'var(--card)'})+T(xD+u/2,dy+dh/2+12,narrow?'rows':'1,024 × 512',{fs:narrow?9.5:10.5,a:'middle',fill:'var(--card)'});
    else b+=R(xD,dy,u,dh,{stroke:'var(--line)',dash:'4 3'})+T(xD+u/2,dy+dh/2+4,'W_down',{fs:11,a:'middle',fill:'var(--mute)'});
    // partial Z
    if(i>=3)b+=R(xZ,cy,u,th,{fill:col,fo:.3,stroke:col,dash:i>=4?'':'4 2',cls:i===3?'rd-new':''})+T(xZ+u/2,cy+th/2-2,'Z'+r,{fs:12,a:'middle',w:600})+T(xZ+u/2,cy+th/2+12,'partial',{fs:11,a:'middle',fill:'var(--mute)'});
    else b+=R(xZ,cy,u,th,{stroke:'var(--line)',dash:'4 3'});
    // arrows
    const ay=y+lane/2;for(const [x0,x1] of [[xX+u,xW],[xW+ww,xH],[xH+ww,xD],[xD+u,xZ]])b+='<path d="M'+r1(x0+1)+' '+r1(ay)+'H'+r1(x1-2)+'" stroke="var(--mute)" stroke-width="1.2"/>';
    if(i>=4)b+=R(xS,cy,W-xS-4,th,{fill:'var(--c6)',fo:.55,stroke:'var(--c6)',cls:'rd-new'})+T(xS+(W-xS-4)/2,cy+th/2-2,'Z',{fs:12.5,a:'middle',w:600})+T(xS+(W-xS-4)/2,cy+th/2+12,'full',{fs:11,a:'middle',fill:'var(--ink)'})}
  if(i>=4){const y0=top+(lane)/2,y1=top+lane+gapL+lane/2,xm=xZ+u+6;b+='<path class="rd-new" d="M'+r1(xm)+' '+r1(y0)+'H'+r1(xm+4)+'V'+r1(y1)+'H'+r1(xm)+'" fill="none" stroke="var(--acc)" stroke-width="2"/>';
    b+=T(xm-6,top+lane+gapL/2+4,narrow?'all-reduce':'all-reduce: Z0 + Z1',{fs:11.5,a:'end',w:600,fill:'var(--acc)',cls:'rd-new'})}
  if(i===2)b+=T(xH+u*0.9,top+lane+gapL/2+4,'no communication',{fs:11.5,a:'middle',fill:'var(--good)',cls:'rd-new'});
  const H=top+2*lane+gapL+8;el.innerHTML=SVG(W,H,b,'Tensor parallelism on robin MLP, step '+(i+1))}
let a1=null;function f1(){if(!$('mp-f1c'))return;if(!a1){const items=[...$('sx-f1').children];
  a1=RD.anim({card:'mp-f1c',ctl:'mp-f1k',n:F1N,list:'sx-f1',label:'Step of the tensor-parallel MLP',ms:4600,draw:i=>{f1draw(i);$('mp-f1cap').textContent=(i+1)+' of '+F1N+': '+items[i].textContent}})}else a1.redraw()}

// ---------------------------------------------------------------- figure 2: pipeline, one batch vs micro-batches
let f2m=1;function f2(){const el=$('mp-f2');if(!el)return;const res=timeline(el,4,f2m,1,'gpipe');
  $('mp-f2cap').textContent=(f2m===1?'One batch through 4 stages: ':'8 micro-batches through 4 stages (GPipe): ')+'each GPU idle '+pc(res.idle)+' of the step; formula (p − 1)/(m + p − 1) = 3/'+(f2m+3)+'.'}

// ---------------------------------------------------------------- figure 3: robin's measured idle share
function f3(){const el=$('mp-f3');if(!el||!window.LTWD)return;const S=D.pp.sweep,ms=[1,2,4,8,16];
  const pts=(s,g)=>ms.map(m=>[m,S[s+'_m'+m][g]]);
  LTWD.draw(el,'lossCurves',{runs:[{name:'formula 1/(m + 1)',points:ms.map(m=>[m,1/(m+1)]),color:'var(--mute)',dash:'5 4'},
      {name:'1F1B, GPU 0',points:pts('1f1b','idle0'),color:'var(--c1)'},{name:'1F1B, GPU 1',points:pts('1f1b','idle1'),color:'var(--c2)'},
      {name:'GPipe, GPU 0 (dots)',points:pts('gpipe','idle0'),color:'var(--c4)',dots:true}],
    logX:true,xLabel:'micro-batches per step, m',yLabel:'idle share',yRange:[0,0.7],xFmt:v=>String(v),yFmt:v=>Math.round(v*100)+'%',height:240})}

// ---------------------------------------------------------------- figure 4: three schedules, 4 stages, 8 micro-batches (stepper)
const F4N=5;
function f4draw(i){const el=$('mp-f4');if(!el)return;
  const sched=i===0?'gpipe':i===4?'interleaved':'1f1b',v=i===4?2:1;let band=null;
  if(sched==='1f1b'){const r=simulate(4,8,1,'1f1b'),g0=r.tr[0],fb=g0.find(t=>t.k==='B'),lf=g0.filter(t=>t.k==='F').pop();
    band=i===1?[0,fb.t0]:i===2?[fb.t0,lf.t1]:[lf.t1,r.time]}
  return timeline(el,4,8,v,sched,{peak:true,band})}
let a4=null;function f4(){if(!$('mp-f4c0'))return;if(!a4){const items=[...$('sx-f4').children];
  a4=RD.anim({card:'mp-f4c0',ctl:'mp-f4k',n:F4N,list:'sx-f4',label:'Step of the pipeline schedules',ms:5200,draw:i=>{const res=f4draw(i);
    $('mp-f4cap').textContent=(i+1)+' of '+F4N+': '+items[i].textContent+' (Held at the peak, GPUs 0 to 3: '+res.peak.map(x=>Math.round(x*10)/10).join(', ')+'; idle '+pc(res.idle)+'.)'}})}else a4.redraw()}

// ---------------------------------------------------------------- figure 4b: robin's measured memory, GPU 0
function f4b(){const el=$('mp-f4b');if(!el)return;const S=D.pp.sweep,ms=[1,2,4,8,16],W=RD.width(el),narrow=W<480;
  const L=narrow?34:44,pw=W-L-8,ph=150,top=10,top0=Math.max(...ms.map(m=>S['gpipe_m'+m].mem0)),stp=top0>8?4:top0>4?2:1,mx=Math.ceil(top0*1.08/stp)*stp;let b='';
  for(let v=0;v<=mx+1e-9;v+=stp){const y=top+ph-ph*v/mx;b+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--line)"/>'+T(L-4,y+4,String(v),{fs:11,a:'end',fill:'var(--mute)'})}
  const gw=pw/ms.length,bw=Math.min(26,gw*0.34);
  ms.forEach((m,k)=>{const x=L+k*gw+gw/2;[['gpipe','var(--c4)'],['1f1b','var(--c1)']].forEach(([s,c],j)=>{const val=S[s+'_m'+m].mem0,h=ph*val/mx;
      b+=R(x-bw-1+j*(bw+2),top+ph-h,bw,h,{fill:c,fo:.8,rx:2})+(narrow?'':T(x-bw/2-1+j*(bw+2),top+ph-h-4,val.toFixed(2),{fs:10.5,a:'middle',fill:'var(--mute)'}))});
    b+=T(x,top+ph+14,'m = '+m,{fs:11.5,a:'middle'})});
  b+=T(L,top+ph+30,'GB above the weights, GPU 0',{fs:11,fill:'var(--mute)'});
  b+=R(L,top+ph+37,11,10,{fill:'var(--c4)',fo:.8})+T(L+15,top+ph+46,'GPipe',{fs:11,fill:'var(--mute)'})+R(L+64,top+ph+37,11,10,{fill:'var(--c1)',fo:.8})+T(L+79,top+ph+46,'1F1B',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(W,top+ph+52,b,'robin GPU 0 peak memory above weights, GPipe against 1F1B');
  $('mp-f4bcap').textContent='Peak memory on GPU 0 above its weights, micro-batches of 32 windows: GPipe '+ms.map(m=>S['gpipe_m'+m].mem0.toFixed(2)).join(', ')+' GB; 1F1B '+ms.map(m=>S['1f1b_m'+m].mem0.toFixed(2)).join(', ')+' GB, for m = 1, 2, 4, 8, 16. Most of it is activations held for the backward pass; it also includes the gradients and temporary buffers, which is our reading of why 1F1B\'s peak creeps up with m although it never holds more than 2 micro-batches (not measured separately).'}

// ---------------------------------------------------------------- figure 4c: the bubble widget (formula; never autoplays)
function f4c(){const el=$('mp-f4cb');if(!el)return;const p=+$('mp-p').value,m=+$('mp-m').value,v=+$('mp-v').value;
  $('mp-pv').textContent=p;$('mp-mv').textContent=m;$('mp-vv').textContent=v;
  const W=RD.width(el),narrow=W<480,L=narrow?92:120,pw=W-L-50;let b='';
  const rows=[['GPipe',(p-1)/(m+p-1),'var(--c4)','holds '+m],['1F1B',(p-1)/(m+p-1),'var(--c1)','holds ≤ '+Math.min(p,m)],[narrow?'Interleaved':'Interleaved, v = '+v,(p-1)/(v*m+p-1),'var(--c3)',(narrow?'v = '+v+': ':'')+(v>1?v+'× the sends':'plain 1F1B')]];
  rows.forEach(([n,x,c,note],k)=>{const y=6+k*34;b+=T(L-6,y+14,n,{fs:12,a:'end'})+R(L,y+2,pw,16,{fill:'var(--soft)'})+R(L,y+2,pw*x,16,{fill:c,fo:.8})+T(L+pw*x+4,y+15,pc(x),{fs:12,w:600});
    b+=T(L,y+31,note,{fs:11,fill:'var(--mute)'})});
  el.innerHTML=SVG(W,6+3*34+4,b,'Idle share for p='+p+', m='+m+', v='+v);
  $('mp-f4ccap').textContent='Idle share of the step, (p − 1)/(v m + p − 1): GPipe and 1F1B '+pc((p-1)/(m+p-1))+', interleaved '+pc((p-1)/(v*m+p-1))+'. Defaults: Llama 3 405B at 16,384 GPUs, 16 stages and 16 micro-batches per pipeline. Megatron\'s interleaved schedule also needs m to be a multiple of p.'}

// ---------------------------------------------------------------- figure 5: context parallelism, ring attention on 2 GPUs
let f5mode='bal';const F5N=4;
function f5draw(i){const el=$('mp-f5');if(!el)return;const W=RD.width(el),narrow=W<480,n=4,own=f5mode==='bal'?[0,1,1,0]:[0,0,1,1];
  const lab=narrow?52:66,side=Math.min(W-lab-10,narrow?250:300),c=side/n,top=20;let b='';
  b+=T(lab+side/2,12,'keys (chunks of 64 tokens) →',{fs:11,a:'middle',fill:'var(--mute)'});
  const lit=(q,k)=>{if(i===0||i===2&&false)return false;const g=own[q],h=own[k];if(i===1||i===2)return g===h;return true};
  for(let q=0;q<n;q++){const y=top+q*c;b+=T(lab-6,y+c/2+4,(narrow?'q':'queries ')+q,{fs:11,a:'end',fill:GC[own[q]],w:600});
    for(let k=0;k<n;k++){const x=lab+k*c;if(k>q){b+=R(x+1,y+1,c-2,c-2,{stroke:'var(--line)',dash:'3 3',rx:2});continue}
      const on=lit(q,k),col=GC[own[q]],fo=on?0.8:0.12;
      if(k<q)b+=R(x+1,y+1,c-2,c-2,{fill:col,fo,stroke:col,rx:2,cls:on&&(i===1||i===3)&&(i===1?own[k]===own[q]:own[k]!==own[q])?'rd-new':''});
      else b+='<path d="M'+r1(x+1)+' '+r1(y+1)+'L'+r1(x+1)+' '+r1(y+c-1)+'L'+r1(x+c-1)+' '+r1(y+c-1)+'Z" fill="'+col+'" fill-opacity="'+fo+'" stroke="'+col+'"/>'}}
  for(let k=0;k<n;k++)b+=T(lab+k*c+c/2,top+n*c+14,'k'+k,{fs:11,a:'middle',fill:GC[own[k]]});
  // work per GPU
  const pairs=D.ring.cp2[f5mode==='bal'?'pairs_balanced':'pairs_halves'];
  const yb=top+n*c+26;
  [0,1].forEach(g=>{b+=T(lab+(g?side/2+6:0),yb+12,'GPU '+g+': '+fmtI(pairs[g])+' pairs',{fs:12,w:600,fill:GC[g]})});
  if(i===2){b+=T(lab+side/2,yb+30,'GPUs swap their keys and values',{fs:11.5,a:'middle',fill:'var(--acc)',cls:'rd-new'})}
  el.innerHTML=SVG(W,yb+(i===2?36:20),b,'Context parallelism on robin window, '+(f5mode==='bal'?'balanced chunks':'plain halves')+', step '+(i+1))}
let a5=null;function f5(){if(!$('mp-f5c'))return;if(!a5){const items=[...$('sx-f5').children];
  a5=RD.anim({card:'mp-f5c',ctl:'mp-f5k',n:F5N,list:'sx-f5',label:'Step of ring attention',ms:4600,draw:i=>{f5draw(i);
    const pr=D.ring.cp2[f5mode==='bal'?'pairs_balanced':'pairs_halves'];$('mp-f5cap').textContent=(i+1)+' of '+F5N+': '+items[i].textContent+(i===3?' Work: '+fmtI(pr[0])+' and '+fmtI(pr[1])+' query-key pairs.':'')}})}else a5.redraw()}

// ---------------------------------------------------------------- figure 6: expert parallelism on 4 GPUs
const F6N=5;
function f6draw(i){const el=$('mp-f6');if(!el)return;const W=RD.width(el),narrow=W<480,n=4,gw=(W-8)/n,top=24;let b='';
  const per=16,cols=4,dot=Math.min(9,(gw-24)/cols/2.2);
  const ep=D.counts.robin.ep,bh=16+Math.ceil(Math.round(ep.hot_tokens/64)/cols)*dot*2.3+20;
  for(let g=0;g<n;g++){const x=4+g*gw;b+=R(x+3,top,gw-6,bh,{fill:'var(--soft)',stroke:i===2?GC[g]:'var(--line)',sw:i===2?2:1})+T(x+gw/2,top-8,'GPU '+g,{fs:12,a:'middle',w:600})+T(x+gw/2,top+bh-8,'expert '+g,{fs:11.5,a:'middle',fill:GC[g],w:600});
    let toks=[];
    if(i===0||i===3){for(let k=0;k<per;k++)toks.push(k%4)}
    else if(i===1||i===2){for(let k=0;k<per;k++)toks.push(g)}
    else{const cnt=g===0?Math.round(ep.hot_tokens/64):Math.round((4*ep.tokens_per_gpu-ep.hot_tokens)/3/64);for(let k=0;k<cnt;k++)toks.push(g)}
    toks.forEach((e,k)=>{const cx=x+gw/2+((k%cols)-(cols-1)/2)*dot*2.3,cy=top+16+Math.floor(k/cols)*dot*2.3;b+='<circle class="'+(i===1||i===3||i===4?'rd-new':'')+'" cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(dot)+'" fill="'+GC[e]+'" fill-opacity=".85"/>'})}
  const yb=top+bh+16;
  const note=['each dot: 64 tokens; colour: the expert the router chose','dispatch: each GPU keeps 256 tokens, sends 768 (786 KB)','each expert runs on the 1,024 tokens that chose it','combine: results return to their tokens\' GPUs',narrow?'GPU 0 runs '+fmtI(ep.hot_tokens)+' tokens, the others 819':'40% choose expert 0: GPU 0 runs '+fmtI(ep.hot_tokens)+' tokens, the others about 819'][i];
  b+=T(W/2,yb,note,{fs:11.5,a:'middle',fill:i===4?'var(--bad)':'var(--mute)',cls:'rd-new'});
  el.innerHTML=SVG(W,yb+8,b,'Expert parallelism on four GPUs, step '+(i+1))}
let a6=null;function f6(){if(!$('mp-f6c'))return;if(!a6){const items=[...$('sx-f6').children];
  a6=RD.anim({card:'mp-f6c',ctl:'mp-f6k',n:F6N,list:'sx-f6',label:'Step of expert parallelism',ms:4600,draw:i=>{f6draw(i);$('mp-f6cap').textContent=(i+1)+' of '+F6N+': '+items[i].textContent}})}else a6.redraw()}

// ---------------------------------------------------------------- figure 7: Llama 3 405B's layout
function f7(){const el=$('mp-f7');if(!el)return;const W=RD.width(el),narrow=W<480,lab=narrow?54:62,pw=W-lab-4,sw=pw/16,lay=D.counts.layout.l405_8k_16k,ex=D.counts.mesh.ex_coords;let b='';
  const rows=[0,1,'…',9,'…',127],rh=narrow?18:22;
  b+=T(lab,10,narrow?'stages 0 … 15, one server each →':'stage 0 … 15 (one server each, 8 GPUs = TP group) →',{fs:11,fill:'var(--mute)'});
  rows.forEach((d,k)=>{const y=16+k*(rh+4);if(d==='…'){b+=T(lab+pw/2,y+rh/2+4,'⋮',{fs:14,a:'middle',fill:'var(--mute)'});return}
    b+=T(lab-6,y+rh/2+4,'copy '+d,{fs:11,a:'end',fill:d===ex.dp?'var(--acc)':'var(--mute)',w:d===ex.dp?600:400});
    for(let s=0;s<16;s++){const x=lab+s*sw;b+=R(x+1,y,sw-2,rh,{fill:'var(--soft)',stroke:'var(--line)',rx:2});
      const cw=(sw-4)/4,ch=(rh-4)/2;for(let t=0;t<8;t++){const hot=d===ex.dp&&s===ex.pp&&t===ex.tp;b+=R(x+2+(t%4)*cw,y+2+Math.floor(t/4)*ch,cw-1,ch-1,{fill:hot?'var(--bad)':'var(--c1)',fo:hot?1:.45,rx:1})}}});
  let y=16+rows.length*(rh+4)+6;
  b+=T(lab,y+8,'GPU 1,234: TP slice '+ex.tp+', stage '+ex.pp+', copy '+ex.dp,{fs:11.5,fill:'var(--bad)',w:600});
  y+=22;const L=narrow?58:62,bw=W-L-(narrow?96:80),tc=lay.t_comp;
  const items=[['TP',lay.comm.TP,lay.t.TP,'NVLink'],['PP',lay.comm.PP,lay.t.PP,'network'],['DP',lay.comm.DP,lay.t.DP,'network'],['step',null,tc,'41% MFU']];
  b+=T(L,y+6,narrow?'seconds per step (GB per GPU)':'seconds per step at peak link speed (bytes per GPU per step)',{fs:11,fill:'var(--mute)'});
  items.forEach(([n,gb,t,link],k)=>{const yy=y+14+k*22,c=n==='step'?'var(--c5)':n==='TP'?'var(--c1)':n==='PP'?'var(--c3)':'var(--c4)';
    b+=T(L-6,yy+12,n,{fs:12,a:'end'})+R(L,yy,bw*t/tc,15,{fill:c,fo:.8,rx:2})+T(L+bw*t/tc+4,yy+12,(t<0.1?t.toFixed(2):t.toFixed(2))+' s'+(gb!==null?' ('+(gb<10?gb.toFixed(2):gb.toFixed(1))+' GB)':''),{fs:11.5})});
  el.innerHTML=SVG(W,y+14+4*22+4,b,'Llama 3 405B layout: TP 8 inside servers, 16 pipeline stages, 128 data-parallel copies')}

function pipe(){const el=$('mp-pipe');if(el&&window.LTWD)LTWD.draw(el,'pipeline',{hl:'pretrain'})}
function all(){f0();f1();f2();f3();f4();f4b();f4c();f5();f6();f7();pipe()}
const m2=$('mp-f2m');if(m2)RD.seg(m2,v=>{f2m=+v;f2()});
const m5=$('mp-f5m');if(m5)RD.seg(m5,v=>{f5mode=v;if(a5)a5.reset(F5N)});
['mp-p','mp-m','mp-v'].forEach(id=>{const e=$(id);if(e)e.addEventListener('input',f4c)});
RD.onRender(all);RD.onResize(()=>{f0();if(a1)a1.redraw();f2();f3();if(a4)a4.redraw();f4b();f4c();if(a5)a5.redraw();if(a6)a6.redraw();f7();pipe()});
if(document.readyState!=='loading')all();else addEventListener('DOMContentLoaded',all);
})();
