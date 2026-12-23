// ---- Lesson 7 (Reading tab): the figures. Data: window.L7 (40_js_l7_data.js, written by src/lesson7/make_data.py). ----
// SVG sized from the card's measured width; drawn when the Reading tab opens and on resize. Two steppers (RD.anim): the gold
// slice (step list sx-l7gold) and the Rogan-Gladen correction on MT-Bench (sx-l7rg).
(function(){
const D=window.L7;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||4)+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const DPO='var(--c1)',GRPO='var(--c2)',TIE='var(--dim)',G='var(--mute)',NONE='var(--soft)';
const col=v=>v==='x'?DPO:v==='y'?GRPO:v==='t'?TIE:NONE;
const f3=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(3),pm=x=>(x>=0?'+':'\u2212')+Math.abs(x).toFixed(3);
// a legend row that wraps at maxw; returns {s, h} (svg and the height used beyond the first line)
const legendW=(x,y,items,fs,maxw)=>{fs=fs||11.5;let s='',xx=x,yy=y;items.forEach(([c,t,o])=>{const iw=15+t.length*fs*0.56+14;if(maxw&&xx>x&&xx+iw>maxw){xx=x;yy+=18}
  s+=R(xx,yy-10,11,11,c,o||{});s+=T(xx+15,yy,t,{fs:fs,fill:G});xx+=iw});return {s:s,h:yy-y}};
const legend=(x,y,items,fs)=>legendW(x,y,items,fs).s;
const tiles=D.tiles;

// 1. the gold slice, a stepper
const GOLD_CAP=[
 'The 80 pairs of the gold slice, one tile per request, in request order. Nothing is labelled yet.',
 'The word rule decides 11 pairs (tiles with a dark border): robin-grpo\'s story wins 10, robin-dpo\'s 1.',
 'Opus, robin-dpo\'s story first: its verdict fills the top half of each of the other 69 tiles.',
 'Opus, the stories swapped: the bottom half. Same verdict both times on 59 of 69; 10 differ (marked with a dot).',
 'The labels: a story wins only if both orders pick it, the 10 that differ become ties. robin-dpo 40, robin-grpo 28, tie 12.'];
function gold(i){const f=el('l7-goldf');if(!f)return;const w=W(f),cols=w<480?8:10,rows=Math.ceil(tiles.length/cols);
  const gap=4,tw=Math.min(54,(w-12-gap*(cols-1))/cols),th=Math.min(40,tw*0.8),x0=(w-(cols*tw+(cols-1)*gap))/2,y0=8;let b='';
  tiles.forEach((t,k)=>{const cx=x0+(k%cols)*(tw+gap),cy=y0+Math.floor(k/cols)*(th+gap),rule=t[2]==='w';
    let top=NONE,bot=NONE,mark=false;
    if(rule&&i>=1){top=bot=col(t[1])}
    else if(!rule){if(i>=2)top=col(t[3]);if(i>=3)bot=col(t[4]);if(i>=3&&t[3]!==t[4])mark=true;if(i>=4){top=bot=col(t[1])}}
    b+=R(cx,cy,tw,th/2,top,{rx:0})+R(cx,cy+th/2,tw,th/2,bot,{rx:0});
    b+=R(cx,cy,tw,th,'none',{st:rule&&i>=1?'var(--ink)':'var(--line)',sw:rule&&i>=1?2:1});
    if(mark&&i>=3)b+=C(cx+tw-6,cy+6,3,'var(--ink)');
    if(tw>=44)b+=T(cx+3,cy+th-4,String(t[0]),{fs:10.5,fill:i>=1&&(top!==NONE)?'var(--card)':G});});
  let y=y0+rows*(th+gap)+16;
  const lg=legendW(6,y,[[DPO,'robin-dpo\'s story better'],[GRPO,'robin-grpo\'s'],[TIE,'tie'],[NONE,'not labelled yet',{st:'var(--line)'}]],11.5,w-6);b+=lg.s;y+=lg.h;
  if(i>=4){y+=20;const n={x:0,y:0,t:0};tiles.forEach(t=>n[t[1]]++);b+=T(6,y,'Labels: robin-dpo '+n.x+', robin-grpo '+n.y+', tie '+n.t+'; robin-grpo better on '+n.y+'/80 = '+(n.y/80).toFixed(2),{fs:12.5,w:600})}
  put(f,w,y+8,b,'The gold slice built in steps');
  const cap=f.parentNode.querySelector('.an-cap');if(cap)cap.textContent=GOLD_CAP[i]}
(function(){const f=el('l7-goldf');if(!f)return;const c=document.createElement('p');c.className='an-cap';f.after(c);
  const a=RD.anim({card:'l7-gold-card',ctl:'l7-gold-ctl',n:GOLD_CAP.length,draw:gold,list:'sx-l7gold',label:'Gold slice step'});
  RD.onResize(()=>a.redraw())})();

// 2. confusion matrices, Claude or Qwen
let cmMode='c';
function cm(){const f=el('l7-cmf');if(!f)return;const w=W(f),j=D.judges[cmMode==='c'?'sonnet_base':'qwen7b_base'],name=cmMode==='c'?'Claude':'Qwen';
  const lw=Math.min(150,Math.max(112,w*0.3)),cw=Math.min(130,(w-lw-12)/2),ch=58,x0=lw,y0=44;let b='';
  b+=T(6,16,'Does '+name+' say robin-grpo\'s story is better?',{fs:12,w:600});
  b+=T(x0+cw/2,38,'yes',{fs:12,a:'middle',fill:G})+T(x0+cw*1.5,38,'no',{fs:12,a:'middle',fill:G});
  const cells=[[j.tp,'right yes','var(--good)'],[j.fn,'missed','var(--bad)'],[j.fp,'false yes','var(--bad)'],[j.tn,'right no','var(--good)']];
  const rl=[['gold: robin-grpo','better ('+j.m1+')'],['gold: not','('+j.m0+')']];
  for(let r=0;r<2;r++){b+=T(x0-8,y0+r*ch+ch/2-3,rl[r][0],{fs:11.5,a:'end',fill:G})+T(x0-8,y0+r*ch+ch/2+12,rl[r][1],{fs:11.5,a:'end',fill:G});
    for(let c=0;c<2;c++){const v=cells[r*2+c],x=x0+c*cw,y=y0+r*ch;
      b+=R(x+2,y+2,cw-4,ch-4,v[2],{op:.12+.5*v[0]/Math.max(j.m0,1),st:'var(--line)'});
      b+=T(x+cw/2,y+ch/2+2,String(v[0]),{fs:20,a:'middle',w:700})+T(x+cw/2,y+ch/2+18,v[1],{fs:10.5,a:'middle',fill:G})}}
  let y=y0+2*ch+22;
  b+=T(6,y,'Sensitivity '+j.tp+'/'+j.m1+' = '+j.sens.toFixed(3),{fs:12.5,w:600});y+=18;b+=T(6,y,'Specificity '+j.tn+'/'+j.m0+' = '+j.spec.toFixed(3),{fs:12.5,w:600});y+=18;
  b+=T(6,y,'J = '+j.sens.toFixed(3)+' + '+j.spec.toFixed(3)+' \u2212 1 = '+f3(j.J),{fs:12.5});y+=18;
  b+=T(6,y,'Accuracy '+(j.tp+j.tn)+'/80 = '+j.acc.toFixed(3),{fs:12.5});y+=18;
  b+=T(6,y,'A judge that always says no: accuracy 52/80 = 0.650, J = 0',{fs:11.5,fill:G});
  put(f,w,y+8,b,name+' confusion matrix')}
(function(){const m=el('l7-cm-mode');if(m)RD.seg(m,v=>{cmMode=v;cm()})})();

// forest plot of changes in J (levers)
function forest(id,rows,band){const f=el(id);if(!f)return;const w=W(f),lw=Math.min(210,w*0.42),x0=lw+6,x1=w-14,rh=30,y0=24;
  const lo=-0.7,hi=0.45,X=v=>x0+(v-lo)/(hi-lo)*(x1-x0);let b='';
  if(band)b+=R(X(-band),y0-6,X(band)-X(-band),rows.length*rh+2,'var(--dim)',{op:.45,rx:0});
  b+=L(X(0),y0-10,X(0),y0+rows.length*rh,'var(--ink)');
  [-0.6,-0.4,-0.2,0.2,0.4].forEach(v=>{b+=L(X(v),y0-6,X(v),y0+rows.length*rh,'var(--line)',{d:'2 3'})+T(X(v),y0+rows.length*rh+14,pm(v).replace('.000','.0').replace(/0+$/,''),{fs:10.5,a:'middle',fill:G})});
  b+=T(X(0),y0+rows.length*rh+14,'0',{fs:10.5,a:'middle',fill:G});
  b+=T(X(0),12,'change in J',{fs:11,a:'middle',fill:G});
  rows.forEach((r,k)=>{const y=y0+k*rh+rh/2,v=D.levers[r[0]];if(!v)return;const c=r[2]||'var(--acc)';
    b+=T(6,y-2,r[1],{fs:11.5,w:600})+T(6,y+11,'J '+f3(v[0])+' \u2192 '+f3(v[1]),{fs:10.5,fill:G});
    b+=L(X(v[3]),y,X(v[4]),y,c,{sw:2.4})+L(X(v[3]),y-5,X(v[3]),y+5,c,{sw:1.5})+L(X(v[4]),y-5,X(v[4]),y+5,c,{sw:1.5});
    b+='<circle cx="'+r1(X(v[2]))+'" cy="'+r1(y)+'" r="4.5" fill="'+c+'"/>'});
  put(f,w,y0+rows.length*rh+22,b,'Changes in J with 95% intervals')}
const told=()=>forest('l7-toldf',[['sonnet_ref','Claude + reference','var(--c4)'],['qwen7b_ref','Qwen + reference'],['qwen7b_rubric','Qwen + anchored rubric'],['qwen7b_check','Qwen + checklist'],['qwen7b_built','Qwen + rubric and reference']]);
const ask=()=>forest('l7-askf',[['sonnet_base_order0','Claude, one order only','var(--c4)'],['qwen7b_noreason','Qwen, verdict only'],['qwen7b_base_order0','Qwen, one order (dpo first)'],['qwen7b_base_order1','Qwen, one order (grpo first)'],['qwen7b_sample3','Qwen, three samples']],D.rerun_band);

// 5. the jury
function jury(){const f=el('l7-juryf');if(!f)return;const w=W(f),lw=Math.min(150,w*0.34),x0=lw+6,x1=w-50,bh=22;let b='',y=8;
  const js=[['Claude','sonnet_base','var(--c4)'],['Qwen 7B','qwen7b_base','var(--acc)'],['Qwen 1.5B','qwen1.5b_base','var(--acc)'],['Jury (majority)','jury','var(--c5)']];
  const X=v=>x0+Math.max(0,v)/0.7*(x1-x0);
  js.forEach(([n,k,c])=>{const J=D.judges[k].J;b+=T(6,y+bh/2+4,n,{fs:12,w:600})+R(x0,y+2,X(J)-x0,bh-4,c,{op:.85})+T(X(J)+6,y+bh/2+4,f3(J),{fs:12,w:600});y+=bh+6});
  b+=T(6,y+10,'J on the 80 pairs',{fs:11,fill:G});y+=30;
  // the 25 pairs where Claude says robin-grpo, by the other two
  const S=tiles.filter(t=>t[5]==='y'),grp={};S.forEach(t=>{const q=t[6],s=t[7];const k=(q==='y'||s==='y')?'one of them robin-grpo':(q==='x'||s==='x')?'Qwen 7B robin-dpo':'both tie or unreadable';grp[k]=(grp[k]||[]).concat([t])});
  b+=T(6,y,'The '+S.length+' pairs where Claude says robin-grpo,',{fs:12,w:600})+T(6,y+16,'by what the two open judges said:',{fs:12,w:600});y+=26;
  const tw=18;
  ['one of them robin-grpo','both tie or unreadable','Qwen 7B robin-dpo'].forEach(k=>{const g=grp[k]||[];if(!g.length)return;let x=6;
    b+=T(6,y+12,g.length+': '+k+(k==='one of them robin-grpo'?' (kept by the jury)':''),{fs:11,fill:G});y+=18;
    g.forEach(t=>{b+=R(x,y,tw,tw,t[1]==='y'?GRPO:t[1]==='x'?DPO:TIE,{op:.9,st:k==='one of them robin-grpo'?'var(--ink)':'none',sw:2});x+=tw+3});y+=tw+8});
  y+=14;
  const lj=legendW(6,y,[[GRPO,'gold: robin-grpo'],[DPO,'gold: robin-dpo'],[TIE,'gold: tie']],11.5,w-6);b+=lj.s;y+=lj.h;
  put(f,w,y+8,b,'Jury against its members')}

// 6. Rogan-Gladen on MT-Bench, a stepper
const M=D.mtb;
const RG_CAP=[
 'GPT-4 judges all 1,081 comparisons: GPT-3.5-turbo wins '+(100*M.p).toFixed(1)+'%. The usual report.',
 'A random 100 with expert labels: '+M.tp+' right wins, '+M.fn+' missed, '+M.fp+' false wins, '+M.tn+' right losses. q\u2081 = '+M.q1.toFixed(3)+', q\u2080 = '+M.q0.toFixed(3)+'.',
 'Corrected: ('+M.p.toFixed(3)+' + '+M.q0.toFixed(3)+' \u2212 1) / ('+M.q0.toFixed(3)+' + '+M.q1.toFixed(3)+' \u2212 1) = '+(100*M.corrected.est).toFixed(1)+'%, interval '+(100*M.corrected.lo).toFixed(1)+'% to '+(100*M.corrected.hi).toFixed(1)+'%.',
 'The truth, all 1,081 expert labels: '+(100*M.truth).toFixed(1)+'%. Raw off by '+(100*(M.p-M.truth)).toFixed(1)+' points; corrected by '+(100*(M.corrected.est-M.truth)).toFixed(1)+'.',
 'The 100 labels used alone: '+(100*M.labels_alone.est).toFixed(1)+'%, interval '+(100*M.labels_alone.lo).toFixed(1)+'% to '+(100*M.labels_alone.hi).toFixed(1)+'%: narrower than the corrected one.'];
function rg(i){const f=el('l7-rgf');if(!f)return;const w=W(f),x0=18,x1=w-18,X=v=>x0+(v-0.3)/0.7*(x1-x0);let b='',y=20;
  // the 100 labels as a small grid
  if(i>=1){const cells=[[M.tp,'var(--good)','right win'],[M.fn,'var(--bad)','missed win'],[M.fp,'var(--c5)','false win'],[M.tn,'var(--dim)','right loss']];
    const s=Math.min(12,(w-20)/25-1.5);let k=0;cells.forEach(([n,c])=>{for(let j=0;j<n;j++){b+=R(x0+(k%25)*(s+1.5),y+Math.floor(k/25)*(s+1.5),s,s,c,{rx:1.5});k++}});
    y+=4*(s+1.5)+14;const lg=legendW(x0,y,cells.map(c=>[c[1],c[0]+' '+c[2]]),11,w-6);b+=lg.s;y+=lg.h+18}
  else{b+=T(x0,y+12,'Gold slice not drawn yet',{fs:11.5,fill:G});y+=30}
  // number line
  const ly=y+38;b+=L(x0,ly,x1,ly,'var(--ink)');[0.3,0.4,0.5,0.6,0.7,0.8,0.9,1].forEach(v=>{b+=L(X(v),ly-4,X(v),ly+4,'var(--ink)')+T(X(v),ly+18,Math.round(v*100)+'%',{fs:10.5,a:'middle',fill:G})});
  b+=T(x0,ly+34,'GPT-3.5-turbo\'s win share',{fs:11,fill:G});
  const mk=(v,c,lab)=>'<circle cx="'+r1(X(v))+'" cy="'+r1(ly)+'" r="5.5" fill="'+c+'"/>'+T(X(v)-5,ly-10,lab,{fs:11,a:'end',fill:c,w:600});
  const bar=(lo,hi,c,yy)=>L(X(lo),yy,X(hi),yy,c,{sw:4})+L(X(lo),yy-5,X(lo),yy+5,c,{sw:1.5})+L(X(hi),yy-5,X(hi),yy+5,c,{sw:1.5});
  b+=mk(M.p,'var(--c4)','raw '+(100*M.p).toFixed(1)+'%');
  if(i>=3)b+=L(X(M.truth),ly-8,X(M.truth),ly+96,'var(--good)',{sw:2,d:'5 3'})+T(X(M.truth)+5,ly-10,'truth '+(100*M.truth).toFixed(1)+'%',{fs:11,fill:'var(--good)',w:600});
  if(i>=2){b+=bar(M.corrected.lo,M.corrected.hi,'var(--acc)',ly+50)+'<circle cx="'+r1(X(M.corrected.est))+'" cy="'+r1(ly+50)+'" r="4.5" fill="var(--acc)"/>'+T(X(M.corrected.lo)-6,ly+54,'corrected '+(100*M.corrected.est).toFixed(1)+'%',{fs:11,a:'end',fill:'var(--acc)',w:600})}
  if(i>=4)b+=bar(M.labels_alone.lo,M.labels_alone.hi,'var(--c5)',ly+82)+'<circle cx="'+r1(X(M.labels_alone.est))+'" cy="'+r1(ly+82)+'" r="4.5" fill="var(--c5)"/>'+T(X(M.labels_alone.lo)-6,ly+86,'labels alone '+(100*M.labels_alone.est).toFixed(1)+'%',{fs:11,a:'end',fill:'var(--c5)',w:600});
  put(f,w,ly+100,b,'The correction on MT-Bench');
  const cap=f.parentNode.querySelector('.an-cap');if(cap)cap.textContent=RG_CAP[i]}
(function(){const f=el('l7-rgf');if(!f)return;const c=document.createElement('p');c.className='an-cap';f.after(c);
  const a=RD.anim({card:'l7-rg-card',ctl:'l7-rg-ctl',n:RG_CAP.length,draw:rg,list:'sx-l7rg',label:'Correction step'});
  RD.onResize(()=>a.redraw())})();

// 8. break-even curve
function be(){const f=el('l7-bef');if(!f)return;const w=W(f),h=220,x0=44,x1=w-14,y0=12,y1=h-34,B=D.break_even;
  const X=q=>x0+(q-0.55)/0.44*(x1-x0),Y=s=>y1-Math.min(s,0.3)/0.3*(y1-y0);let b='';
  [0,0.1,0.2,0.3].forEach(s=>{b+=L(x0,Y(s),x1,Y(s),'var(--line)')+T(x0-6,Y(s)+4,s.toFixed(1),{fs:10.5,a:'end',fill:G})});
  [0.6,0.7,0.8,0.9].forEach(q=>{b+=T(X(q),y1+16,q.toFixed(1),{fs:10.5,a:'middle',fill:G})});
  b+=T((x0+x1)/2,h-4,'sensitivity = specificity q',{fs:11,a:'middle',fill:G});
  b+='<path d="'+B.curve.filter(c=>c[1]<=0.3).map((c,k)=>(k?'L':'M')+r1(X(c[0]))+','+r1(Y(c[1]))).join('')+'" fill="none" stroke="var(--acc)" stroke-width="2.2"/>';
  b+=L(x0,Y(B.se_labels),x1,Y(B.se_labels),'var(--c5)',{sw:1.8,d:'6 4'})+T(x1,Y(B.se_labels)-6,'labels alone '+B.se_labels.toFixed(3),{fs:11,a:'end',fill:'var(--c5)',w:600});
  b+=L(X(B.q),y0,X(B.q),y1,'var(--ink)',{d:'2 3'})+T(X(B.q)+4,y0+12,'q = '+B.q.toFixed(3)+' (J '+B.J.toFixed(3)+')',{fs:11,w:600});
  const cq=(D.judges.sonnet_base.J+1)/2;b+=L(X(cq),y0+20,X(cq),y1,'var(--c4)',{d:'4 3'})+T(X(cq)-4,y0+34,'Claude\'s J '+D.judges.sonnet_base.J.toFixed(3),{fs:11,a:'end',fill:'var(--c4)',w:600});
  b+=T(x0+4,y0+4,'SE of corrected rate',{fs:10.5,fill:G});
  put(f,w,h,b,'Break-even between judge and labels')}

const all=()=>{cm();told();ask();jury();be()};
RD.onRender(all);RD.onResize(all);
})();
