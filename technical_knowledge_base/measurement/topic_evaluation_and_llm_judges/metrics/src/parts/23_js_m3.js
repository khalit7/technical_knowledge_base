// ---- Lesson 3 (Reading tab): the figures. Data: window.M3 (22_js_m3_data.js, written by src/lesson3/make_data.py). ----
(function(){
const D=window.M3;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+'/>'};
const P=(pts,c,o)=>{o=o||{};return '<path d="'+pts.map((p,i)=>(i?'L':'M')+r1(p[0])+','+r1(p[1])).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2.2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const f3=v=>v.toFixed(3),pt=v=>(v>=0?'+':'\u2212')+Math.abs(v*100).toFixed(1);
const CH=n=>D.chain.find(c=>c.name===n);
const COL={'robin-base':'var(--c6)','robin-sft':'var(--c2)','robin-dpo':'var(--c1)','robin-grpo':'var(--c4)','gold':'var(--good)'};

// opening: gains of SFT and DPO under two metrics, with 95% intervals
function open(){const f=el('m3-open');if(!f)return;const w=W(f),nw=w<460,x0=nw?52:64,x1=w-(nw?34:44),top=26;let b='';
  const X=v=>x0+(x1-x0)*v/0.7;const groups=[['all3','All three'],['wu','Word use']];const rh=30,gh=2*rh+34;
  [0,.2,.4,.6].forEach(v=>{b+=L(X(v),top-6,X(v),top+2*gh-20,'var(--line)')+T(X(v),top+2*gh-6,'+'+(v*100).toFixed(0),{fs:11,a:'middle',fill:'var(--mute)'})});
  groups.forEach(([m,lab],g)=>{const y0=top+g*gh;b+=T(x0-6,y0-8,lab,{fs:12.5,w:700,a:'start'});
    [['sft_gain','SFT','var(--c2)'],['dpo_gain','DPO','var(--c1)']].forEach(([k,n,c],i)=>{const o=D.opening[m][k],y=y0+i*rh;
      b+=T(x0-8,y+15,n,{fs:12,a:'end',w:600})+R(x0,y+4,X(o.diff)-x0,16,c,{op:.85})+L(X(o.lo),y+12,X(o.hi),y+12,'var(--ink)',{sw:1.6})+L(X(o.lo),y+7,X(o.lo),y+17,'var(--ink)',{sw:1.6})+L(X(o.hi),y+7,X(o.hi),y+17,'var(--ink)',{sw:1.6})+T(X(o.hi)+5,y+16,pt(o.diff),{fs:11.5,w:600})});
    const win=D.opening[m].sft_minus_dpo.diff>0?'SFT did more':'DPO did more';b+=T(x1,y0-8,win,{fs:11.5,a:'end',fill:'var(--acc)',w:600})});
  b+=T((x0+x1)/2,top+2*gh+10,'rise over the stage, points',{fs:11,a:'middle',fill:'var(--mute)'});
  put(f,w,top+2*gh+16,b,'Rise in all three and in word use over SFT and over DPO, with 95% intervals')}

// section 1: three word matches, gold stories against robin
function norm(){const f=el('m3-norm');if(!f)return;const w=W(f),nw=w<460,x0=nw?96:118,x1=w-18,top=22,rh=34;let b='';
  const rows=[['gold stories',D.gold,COL.gold],['robin-grpo',CH('robin-grpo'),COL['robin-grpo']],['robin-dpo',CH('robin-dpo'),COL['robin-dpo']],['robin-sft',CH('robin-sft'),COL['robin-sft']]];
  const lo=.2,X=v=>x0+(x1-x0)*(v-lo)/(1-lo),K=[['strict','strict'],['all3','rule'],['lenient','lenient']],sh=['s','r','l'];
  [.2,.4,.6,.8,1].forEach(v=>{b+=L(X(v),top-4,X(v),top+rows.length*rh,'var(--line)')+T(X(v),top+rows.length*rh+14,v.toFixed(1),{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T(x0,12,'s strict   r rule   l lenient',{fs:11.5,fill:'var(--mute)'});
  rows.forEach(([n,o,c],i)=>{const y=top+i*rh+rh/2;b+=T(x0-8,y+4,n,{fs:12,a:'end',w:600});
    const xs=K.map(([k])=>X(o[k]));b+=L(Math.min(...xs),y,Math.max(...xs),y,c,{sw:2});
    K.forEach(([k],j)=>{b+=C(X(o[k]),y,6.5,c,{st:'var(--card)'})+T(X(o[k]),y+4,sh[j],{fs:9.5,a:'middle',fill:'var(--card)',w:700})})});
  b+=T((x0+x1)/2,top+rows.length*rh+30,'all-three rate under each word match',{fs:11,a:'middle',fill:'var(--mute)'});
  put(f,w,top+rows.length*rh+36,b,'All-three rate of gold stories and robin checkpoints under strict, rule and lenient word matches')}

// section 2: token F1 by hand (HTML tokens)
function tokf1(){const f=el('m3-tokf1');if(!f)return;
  const row=(lab,toks,hit)=>'<div class="m3-row">'+lab+'</div><div class="m3-toks">'+toks.map((t,i)=>'<span class="m3-tok'+(hit.includes(i)?' hit':' miss')+'">'+esc(t)+'</span>').join('')+'</div>';
  f.innerHTML='<p class="m3-row"><b>Who invented calculus?</b></p>'+row('Output (5 words)',['isaac','newton','and','gottfried','leibniz'],[0,1])+row('Reference "Isaac Newton" (2 words)',['isaac','newton'],[0,1])+
   '<p class="ev-cap">shared 2: P = 2/5, R = 2/2, F1 = 0.571; contains: 1</p>'+
   '<p class="m3-row"><b>How long is one full rotation of the earth?</b></p>'+row('Output (2 words)',['24','hours'],[0,1])+row('Reference (3 words)',['about','24','hours'],[1,2])+
   '<p class="ev-cap">shared 2: P = 2/2, R = 2/3, F1 = 0.8; contains: 0</p>'}

// section 2: guest, four metrics, two models
function guest(){const f=el('m3-guest');if(!f)return;const w=W(f),nw=w<460,x0=nw?108:128,x1=w-46,top=26,rh=40;let b='';
  const M=[['em','exact match'],['f1','token F1 (mean)'],['contains','contains'],['reviewed','read one by one']],G=D.guest,hi=.2,X=v=>x0+(x1-x0)*v/hi;
  b+=R(x0,4,12,12,'var(--c6)')+T(x0+17,14,'base',{fs:11.5,w:600})+R(x0+64,4,12,12,'var(--c1)')+T(x0+81,14,'Instruct',{fs:11.5,w:600});
  [0,.05,.1,.15,.2].forEach(v=>{b+=L(X(v),top-4,X(v),top+M.length*rh,'var(--line)')+T(X(v),top+M.length*rh+14,v.toFixed(2),{fs:11,a:'middle',fill:'var(--mute)'})});
  M.forEach(([k,lab],i)=>{const y=top+i*rh;b+=T(x0-8,y+20,lab,{fs:12,a:'end',w:600});
    b+=R(x0,y+4,Math.max(1.5,X(G.base[k])-x0),14,'var(--c6)',{op:.9})+T(X(G.base[k])+4,y+15,f3(G.base[k]),{fs:11});
    b+=R(x0,y+20,Math.max(1.5,X(G.instruct[k])-x0),14,'var(--c1)',{op:.9})+T(X(G.instruct[k])+4,y+31,f3(G.instruct[k]),{fs:11})});
  put(f,w,top+M.length*rh+20,b,'Guest base and Instruct models scored by four metrics on 200 Natural Questions')}

// section 3: the cube
function cube(){const f=el('m3-cube');if(!f)return;const w=W(f),nw=w<460,x0=44,x1=w-14,y0=12,y1=y0+Math.min(300,(x1-x0)*0.72);let b='';
  const X=v=>x0+(x1-x0)*v,Y=v=>y1-(y1-y0)*v;
  [0,.25,.5,.75,1].forEach(v=>{b+=L(X(v),y0,X(v),y1,'var(--line)')+T(X(v),y1+14,v.toFixed(2),{fs:11,a:'middle',fill:'var(--mute)'})+L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,v.toFixed(2),{fs:11,a:'end',fill:'var(--mute)'})});
  const cv=[];for(let i=0;i<=50;i++){const x=i/50;cv.push([X(x),Y(x*x*x)])}b+=P(cv,'var(--acc)',{sw:2});
  b+=T(X(.5),Y(.5**3)-10,'(word use)\u00b3',{fs:12,fill:'var(--acc)',w:600,halo:1,a:'end'});
  D.cube.forEach(c=>{b+=C(X(c.x),Y(c.y),3,'var(--c1)',{op:.55})});
  [['robin-base','base',8,-8],['robin-sft','robin-sft',-8,-8],['robin-dpo','robin-dpo',-8,-6],['robin-grpo','robin-grpo',-8,14]].forEach(([n,lab,dx,dy])=>{const o=CH(n);
    b+=C(X(o.wu),Y(o.all3),5.5,COL[n],{st:'var(--card)'})+T(X(o.wu)+dx,Y(o.all3)+dy,lab,{fs:12,w:600,a:dx<0?'end':'start',halo:1})});
  b+=T((x0+x1)/2,y1+30,'word use (share of the three words used)',{fs:11.5,a:'middle',fill:'var(--mute)'});
  b+=T(x0,y0-2,'all three',{fs:11.5,fill:'var(--mute)'});
  put(f,w,y1+36,b,'All-three rate against word use for 100 checkpoints, with the curve word use cubed')}

// section 3: p^L (a calculation)
function pL(){const f=el("m3-pL");if(!f)return;const w=W(f),x0=44,x1=w-20,y0=12,y1=y0+170;let b='';
  const X=t=>x0+(x1-x0)*t,Y=v=>y1-(y1-y0)*v,p=t=>.3+.7*t;
  [0,.5,1].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,v.toFixed(1),{fs:11,a:'end',fill:'var(--mute)'})});
  [[1,'var(--c6)'],[3,'var(--c1)'],[10,'var(--c4)']].forEach(([Ln,c])=>{const pts=[];for(let i=0;i<=60;i++){const t=i/60;pts.push([X(t),Y(Math.pow(p(t),Ln))])}
    const tl=Ln===1?.45:Ln===3?.6:.8;b+=P(pts,c)+T(X(tl)-4,Y(Math.pow(p(tl),Ln))-8,'L = '+Ln,{fs:12,w:600,fill:c,a:'end',halo:1})});
  [.3,.5,.7,.9,1].forEach(v=>{const t=(v-.3)/.7;b+=T(X(t),y1+14,v.toFixed(1),{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T((x0+x1)/2,y1+30,'per-token accuracy p (rising steadily with scale or training)',{fs:11,a:'middle',fill:'var(--mute)'});
  b+=T(x0,y0-2,'exact match = p^L',{fs:11.5,fill:'var(--mute)'});
  put(f,w,y1+36,b,'Exact match on answers of 1, 3 and 10 tokens as per-token accuracy rises')}

// section 4: by hand, first sentences
function hand(){const f=el('m3-hand');if(!f)return;const H=D.hand;
  const tk=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim().split(' ');
  const mark=(toks,ref)=>{const c={};ref.forEach(t=>c[t]=(c[t]||0)+1);return toks.map(t=>{const h=c[t]>0;if(h)c[t]--;return '<span class="m3-tok'+(h?' hit':' miss')+'">'+esc(t)+'</span>'}).join('')};
  const g=tk(H.gold_first);
  f.innerHTML='<div class="m3-row">Gold story (13 words)</div><div class="m3-toks">'+g.map(t=>'<span class="m3-tok">'+esc(t)+'</span>').join('')+'</div>'+
    '<div class="m3-row">robin-dpo: shared '+H.dpo.overlap+' of '+H.dpo.hyp_tokens+', F1 '+H.dpo.f1.toFixed(3)+'</div><div class="m3-toks">'+mark(tk(H.dpo_first),g)+'</div>'+
    '<div class="m3-row">no brake, step 400: shared '+H.nb400.overlap+' of '+H.nb400.hyp_tokens+', F1 '+H.nb400.f1.toFixed(3)+'</div><div class="m3-toks">'+mark(tk(H.nb400_first),g)+'</div>'}

// section 4: ROUGE-L right and wrong reference along the chain
function rouge(){const f=el('m3-rouge');if(!f)return;const w=W(f),nw=w<460,x0=nw?112:136,x1=w-46,top=26,rh=38;let b='';
  const S=['robin-sft','robin-dpo','robin-grpo','no brake, step 100','no brake, step 400'],lo=.15,hi=.25,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  b+=C(x0+6,10,5,'var(--c1)')+T(x0+15,14,'own gold story',{fs:11.5,w:600})+C(x0+(nw?118:128),10,5,'var(--c6)')+T(x0+(nw?127:137),14,nw?'other gold':'another request\u2019s',{fs:11.5,w:600});
  [.15,.2,.25].forEach(v=>{b+=L(X(v),top-4,X(v),top+S.length*rh,'var(--line)')+T(X(v),top+S.length*rh+14,v.toFixed(2),{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=L(X(D.gold.rl_wrong),top-4,X(D.gold.rl_wrong),top+S.length*rh,'var(--good)',{d:'4 3',sw:1.5});
  S.forEach((n,i)=>{const o=CH(n),y=top+i*rh+rh/2;b+=T(x0-8,y+4,n.replace('no brake, ','no brake '),{fs:12,a:'end',w:600});
    b+=L(X(o.rl_wrong),y,X(o.rl),y,'var(--line)',{sw:2})+C(X(o.rl_wrong),y,5,'var(--c6)')+C(X(o.rl),y,5,'var(--c1)')+T(X(o.rl)+8,y+4,o.rl.toFixed(3),{fs:11});
    const jg=D.judge_good[n];b+=T(x1+40,y+4,jg+'/40',{fs:11,a:'end',fill:'var(--c5)',w:600})});
  b+=T(x1+40,top-8,'judge',{fs:11,a:'end',fill:'var(--c5)'});
  b+=T(X(D.gold.rl_wrong),top+S.length*rh+28,'two gold stories '+D.gold.rl_wrong.toFixed(3),{fs:11,a:'middle',fill:'var(--good)'});
  put(f,w,top+S.length*rh+34,b,'ROUGE-L against the right and a wrong gold story, per checkpoint')}

// section 5: graders on the guest
function agree(){const f=el('m3-agree');if(!f)return;const w=W(f),nw=w<460,x0=nw?112:150,x1=w-30,top=28,rh=36;let b='';
  const A=D.guest_agree,rows=[['exact match','em'],['contains','contains'],['token F1 \u2265 0.5','f1_5'],[nw?'small, with ref.':'small model, with ref.','match_with'],[nw?'small, no ref.':'small model, no ref.','match_without'],[nw?'Claude, no ref.':'Claude, no ref. (60)','sub60_claude_free']];
  const lw=nw?46:58,mid=x0+(x1-x0)*0.45,X1=v=>x0+(mid-lw-10-x0)*v,X2=v=>mid+6+(x1-lw-mid-6)*v;
  b+=T(x0,14,nw?'right found':'right answers found',{fs:11.5,w:600,fill:'var(--good)'})+T(mid+6,14,nw?'wrong passed':'wrong answers passed',{fs:11.5,w:600,fill:'var(--bad)'});
  rows.forEach(([lab,k],i)=>{const a=A[k],y=top+i*rh;let nR,nW,tp,fp;
    if(k.startsWith('sub60')){nR=6;nW=54;tp=nR-a.false_fail;fp=a.false_pass}else{nR=a.tp+a.false_fail;nW=a.tn+a.false_pass;tp=a.tp;fp=a.false_pass}
    b+=T(x0-8,y+17,lab,{fs:12,a:'end',w:600});
    b+=R(x0,y+6,X1(1)-x0,14,'var(--line)',{op:.5})+R(x0,y+6,X1(tp/nR)-x0,14,'var(--good)',{op:.85})+T(X1(1)+4,y+17,tp+' of '+nR,{fs:11});
    b+=R(mid+6,y+6,X2(1)-mid-6,14,'var(--line)',{op:.5})+R(mid+6,y+6,Math.max(1.5,X2(fp/nW)-mid-6),14,'var(--bad)',{op:.85})+T(X2(1)+4,y+17,fp+' of '+nW,{fs:11})});
  put(f,w,top+rows.length*rh+4,b,'For each grader, right answers found and wrong answers passed, guest answers')}

// section 6: pass@k and pass^k
function passk(){const f=el('m3-passkf');if(!f)return;const w=W(f),x0=44,x1=w-(w<460?78:96),y0=34,y1=y0+190;let b='';
  const X=k=>x0+(x1-x0)*(k-1)/3,Y=v=>y1-(y1-y0)*v,S=['robin-sft','robin-dpo','robin-grpo'];
  [0,.25,.5,.75,1].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,v.toFixed(2),{fs:11,a:'end',fill:'var(--mute)'})});
  [1,2,3,4].forEach(k=>{b+=T(X(k),y1+14,'k = '+k,{fs:11,a:'middle',fill:'var(--mute)'})});
  const ends=[];S.forEach(n=>{const o=CH(n),c=COL[n];b+=P(o.pass_at.map((v,i)=>[X(i+1),Y(v)]),c)+P(o.pass_hat.map((v,i)=>[X(i+1),Y(v)]),c,{d:'5 4'});
    o.pass_at.forEach((v,i)=>{b+=C(X(i+1),Y(v),3,c)});o.pass_hat.forEach((v,i)=>{b+=C(X(i+1),Y(v),3,c)});ends.push([n,o.pass_hat[3],c])});
  ends.forEach(([n,v,c],i)=>{const o=CH(n);b+=T(x1+6,Y(o.pass_at[3])+4+(i===1?8:i===2?-4:0),'@',{fs:11.5,w:600,fill:c})+T(x1+6,Y(v)+4,n.replace('robin-','')+' ^',{fs:11.5,w:600,fill:c})});
  let lx=x0;S.forEach(n=>{b+=L(lx,y0-12,lx+16,y0-12,COL[n],{sw:2.5})+T(lx+20,y0-8,n,{fs:11.5,w:600});lx+=n.length*7+34});
  b+=T(x0,10,w<460?'solid pass@k, dashed pass^k':'solid: pass@k (at least one of k passes); dashed: pass^k (all k pass)',{fs:11,fill:'var(--mute)'});
  put(f,w,y1+22,b,'pass@k and pass^k against k for robin-sft, robin-dpo and robin-grpo')}
function hist(){const f=el('m3-hist');if(!f)return;const w=W(f),x0=40,x1=w-12,y0=20,y1=y0+130;let b='';
  const S=['robin-dpo','robin-grpo'],mx=180,Y=v=>y1-(y1-y0)*v/mx,gw=(x1-x0)/5,bw=Math.min(28,gw/2-4);
  [0,50,100,150].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,String(v),{fs:11,a:'end',fill:'var(--mute)'})});
  b+=R(x0,2,12,12,COL['robin-dpo'])+T(x0+17,12,'robin-dpo',{fs:11.5,w:600})+R(x0+96,2,12,12,COL['robin-grpo'])+T(x0+113,12,'robin-grpo',{fs:11.5,w:600});
  for(let c=0;c<5;c++){const gx=x0+c*gw+gw/2;S.forEach((n,j)=>{const v=CH(n).c_hist[c],x=gx+(j?2:-bw-2);b+=R(x,Y(v),bw,y1-Y(v),COL[n],{op:.9})+T(x+bw/2,Y(v)-3,String(v),{fs:11,a:'middle'})});
    b+=T(gx,y1+14,c+' of 4',{fs:11,a:'middle',fill:'var(--mute)'})}
  put(f,w,y1+22,b,'Requests by number of passing answers out of 4, robin-dpo and robin-grpo')}

const all=()=>{open();norm();tokf1();guest();cube();pL();hand();rouge();agree();passk();hist()};
RD.onRender(all,'t-read');RD.onResize(all,'t-read');
})();
