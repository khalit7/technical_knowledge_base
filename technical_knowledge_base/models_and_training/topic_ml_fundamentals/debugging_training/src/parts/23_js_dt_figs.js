// The figures of lesson 11. Plots, axes and text helpers come from the course's shared drawings (MLW); numbers from 22_js_dt_data.js (DTD, written by compute.py page) and out/*.json.
(function(){
  if(!window.MLW||!window.RD||!window.DTD)return;const $=id=>document.getElementById(id),F=(v,d)=>MLW.fmt(v,d),D=window.DTD,O='var(--c2)',B='var(--c1)',M='var(--mute)',G='var(--c3)',P='var(--c4)',T=MLW.text,L=MLW.line,AR=MLW.arrow;
  const strip=$('dt-strip');if(strip)strip.innerHTML=MLW.strip({lesson:11});const pl=$('dt-place');if(pl)pl.textContent=MLW.place(11);
  const stat=[],fig=(id,f)=>stat.push(()=>{const el=$(id);if(el)f(el)}),wide=el=>Math.max(280,Math.floor(RD.width(el)));
  const bin=a=>a.map((v,i)=>[i*6+3.5,v]),AX={xr:[0,260],xTicks:[0,50,100,150,200,250],xLabel:'step'};
  const SH=.48,flat=(y,x1)=>[[0,y],[x1||260,y]],guess=x=>({pts:flat(.693,x),name:'a guess: 0.693',color:M,dash:true,w:1.6}),share=x=>({pts:flat(SH,x),name:'always the share: 0.48',color:G,dash:true,w:1.8});
  const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r===undefined?8:o.r)+'" fill="'+(o.f||'var(--soft)')+'" stroke="'+(o.s||'var(--line)')+'" stroke-width="'+(o.w||1.2)+'"/>'};
  // start: the two runs
  fig('dt-twf',el=>MLW.draw(el,'plot',{...AX,height:270,yr:[.2,.75],yTicks:[.2,.3,.4,.5,.6,.7],yLabel:'training loss',lines:[{pts:bin(D.curve.shuf),name:'run A',color:B,w:2.6},{pts:bin(D.curve.dead),name:'run B',color:O,w:2.6}],label:'Run B falls more slowly than run A at first; from step 70 on both lie at 0.47 to 0.48'}));
  // 1 healthy
  fig('dt-okf',el=>MLW.draw(el,'plot',{...AX,height:290,yr:[.2,.8],yTicks:[.2,.3,.4,.5,.6,.7,.8],yLabel:'training loss',lines:[guess(),share(),{pts:flat(.303),name:'last good run, held-out: 0.303',color:P,dash:true,w:1.6},{pts:bin(D.curve.ok),name:'healthy run',color:B,w:3}],label:'The healthy run starts near 0.69, crosses 0.48 after about 15 steps and ends near 0.29'}));
  // 2 averages by label
  fig('dt-lbf',el=>{const W=wide(el),R=[['right labels',15.0,9.8],['suspect run',10.9,10.7]],x0=8,bw=Math.min(74,(W-60)/5),H=150,y0=40;let s='';
    R.forEach((r,i)=>{const cx=W*(i?.74:.26);[1,2].forEach(k=>{const h=r[k]/16*H,x=cx+(k===1?-bw-4:4);s+='<rect x="'+x+'" y="'+(y0+H-h)+'" width="'+bw+'" height="'+h+'" rx="3" fill="'+(k===1?O:B)+'"/>'+T(x+bw/2,y0+H-h-7,F(r[k],1),{a:'middle',fs:14,w:650})});s+=T(cx,y0+H+20,r[0],{a:'middle',fs:13.5,w:600})});
    s+=L(x0,y0+H,W-x0,y0+H,M,1.2)+'<rect x="8" y="4" width="11" height="11" rx="2" fill="'+O+'"/>'+T(24,14,'urgent',{fs:12.5})+'<rect x="82" y="4" width="11" height="11" rx="2" fill="'+B+'"/>'+T(98,14,'not urgent; hours waited',{fs:12.5});
    el.innerHTML=MLW.svg(W,y0+H+28,s,'Average hours waited: 15.0 and 9.8 with right labels, 10.9 and 10.7 in the suspect run')});
  // 3 one batch
  const five=a=>a.map((v,i)=>[i*5+1,v]).filter(p=>p[0]<=200);
  fig('dt-obf',el=>MLW.draw(el,'plot',{height:270,xr:[0,200],xTicks:[0,50,100,150,200],xLabel:'step on the same 16 messages',yr:[-.02,.78],yTicks:[0,.2,.4,.6],yLabel:'loss',lines:[{pts:five(D.one.dead),name:'run B',color:O,w:2.8},{pts:five(D.one.shuf),name:'run A',color:B,w:2.8},{pts:five(D.one.ok),name:'healthy',color:G,w:2,dash:true}],label:'Run A falls to almost 0 within 100 steps, like the healthy network; run B stays at 0.693'}));
  // 5 four faults
  const CV={big:['step size 1.0','In the first six steps the loss is about 62 on average, far above the picture. Then it settles on the share and stays.'],small:['step size 0.000003','Almost nothing moves: from 0.69 to 0.68 in 260 steps.'],sorted:['sorted by label','Calm messages: the loss sinks. Then the urgent ones come and it jumps, once in every pass. The first jump, to 6.9, leaves the picture.'],noz:['never cleared','It falls faster than its cleared twin (dashed), stops at about step 110, and climbs, because the stored sum keeps growing.']};
  let cv='big';const drawCv=()=>{const el=$('dt-cvf');if(!el)return;const y1=cv==='sorted'?2:1,cl=a=>bin(a).map(p=>[p[0],Math.min(p[1],y1)]),ls=[guess(),share(),{pts:bin(D.curve.ok),name:'healthy',color:M,w:2}];if(cv==='noz')ls.push({pts:bin(D.curve.clr),name:'cleared twin',color:B,w:2.2,dash:true});ls.push({pts:cl(D.curve[cv]),name:CV[cv][0],color:O,w:3});
    MLW.draw(el,'plot',{...AX,height:290,yr:[0,y1],yTicks:y1===2?[0,.5,1,1.5,2]:[0,.2,.4,.6,.8,1],yLabel:'training loss',lines:ls,label:CV[cv][0]+': '+CV[cv][1]});$('dt-cvc').textContent=CV[cv][1]};
  stat.push(drawCv);if($('dt-cvb'))RD.seg($('dt-cvb'),v=>{cv=v;drawCv()});
  // 4 update ratio, powers of ten: ring = first step, dot = step 50
  fig('dt-inf',el=>{const W=wide(el),R=[['healthy','0.04, then 0.009',.0398,.0087,B],['A, labels mixed up','0.04, then 0.005',.0398,.005,B],['B, dead units','exactly 0',0,0,O],['copy','exactly 0',0,0,O],['tiny steps','0.00004, then 0.00003',.00004,.000034,O],['huge steps','13, then 0.003',13.3,.0029,O]],x0=12,pw=W-24,lo=-6,hi=2,X=v=>v?x0+(Math.log10(v)-lo)/(hi-lo)*pw:x0,rh=42,top=6;let s='';
    s+='<rect x="'+X(.0087)+'" y="'+top+'" width="'+(X(.0398)-X(.0087))+'" height="'+(R.length*rh)+'" fill="'+G+'" fill-opacity=".16"/>';
    [[-6,'0.000001'],[-4,'0.0001'],[-2,'0.01'],[0,'1'],[2,'100']].forEach(t=>{const x=x0+(t[0]-lo)/(hi-lo)*pw;s+=L(x,top,x,top+R.length*rh,'var(--line)',1)+T(x,top+R.length*rh+17,t[1],{a:t[0]===-6?'start':t[0]===2?'end':'middle',fs:12,fill:M})});
    R.forEach((r,i)=>{const y=top+i*rh;s+=T(x0+2,y+15,r[0]+': '+r[1],{fs:13,w:600,cls:'hl'})+(r[2]?L(X(r[2]),y+27,X(r[3]),y+27,r[4],3)+'<circle cx="'+X(r[2])+'" cy="'+(y+27)+'" r="6" fill="var(--card)" stroke="'+r[4]+'" stroke-width="2.4"/>':'')+'<circle cx="'+X(r[3])+'" cy="'+(y+27)+'" r="6" fill="'+r[4]+'"/>'});
    el.innerHTML=MLW.svg(W,top+R.length*rh+24,s,'Update ratios at the first step and at step 50: healthy 0.04 and 0.009, run A 0.04 and 0.005, run B 0, copied optimiser 0, step size 0.000003 about 0.00004, step size 1.0 13 and 0.003')});
  // 6 the leak
  fig('dt-lkf',el=>{const W=wide(el),R=[['six clues, test',.303,B],['six clues, in use',.303,B],['with the extra clue, test',.126,O],['with the extra clue, in use',.568,O]],x0=8,pw=W-60,X=v=>x0+v/.62*pw,rh=46,top=24;let s='';
    R.forEach((r,i)=>{const y=top+i*rh;s+=T(x0,y+13,r[0],{fs:13,w:600})+'<rect x="'+x0+'" y="'+(y+19)+'" width="'+(X(r[1])-x0)+'" height="15" rx="3" fill="'+r[2]+'"/>'+T(X(r[1])+7,y+31,F(r[1],3),{fs:13.5,w:650,cls:'hl'})});
    s+=L(X(.48),top-4,X(.48),top+4*rh-6,G,1.8,true)+T(X(.48),14,'always the share: 0.480',{a:'middle',fs:12.5,w:600});el.innerHTML=MLW.svg(W,top+4*rh,s,'With the extra clue the loss is 0.126 in the test and 0.568 in use; without it 0.303 in both')});
  // 7 pairs
  fig('dt-prf',el=>{const W=wide(el),H=280,a=D.pairs.ok,b=D.pairs.b32,y0=26,Y=v=>y0+(.345-v)/(.345-.275)*(H-50),xa=W*.27,xb=W*.75;let s='';
    [.28,.3,.32,.34].forEach(t=>{s+=L(40,Y(t),W-8,Y(t),'var(--line)',1)+T(34,Y(t)+4,F(t,2),{a:'end',fs:12,fill:M})});
    a.forEach((v,i)=>{const w=b[i]<v;s+='<line x1="'+xa+'" y1="'+Y(v)+'" x2="'+xb+'" y2="'+Y(b[i])+'" stroke="'+(w?B:O)+'" stroke-width="1.5" stroke-opacity=".75"/><circle cx="'+xa+'" cy="'+Y(v)+'" r="3.4" fill="'+(w?B:O)+'"/><circle cx="'+xb+'" cy="'+Y(b[i])+'" r="3.4" fill="'+(w?B:O)+'"/>'});
    s+=T(xa,14,'batch 64',{a:'middle',fs:13,w:650})+T(xb,14,'batch 32',{a:'middle',fs:13,w:650})+T(8,H-4,'held-out loss',{fs:12,fill:M});el.innerHTML=MLW.svg(W,H,s,'32 pairs of held-out losses; batch 32 is lower in 26 of them')});
  // 8 the path: the six checks with the numbers of the sections; check 4 stands beside check 3
  const lines=(x,y,a,o)=>a.map((t,i)=>T(x,y+i*16,t,o)).join('');
  fig('dt-trf',el=>{const W=wide(el),Q=[[['1 First loss','about right?'],['scale of the clues,','start, loss function']],[['2 Do labels and','clues fit?'],['units of the clues,','wrong labels']],[['3 Sixteen messages','learned by heart?'],['4 Look inside: units,','weights, perfect answer']],[['5 Does the curve fall','below the share?'],['order of the data, step','size, useless clues']],[['6 Held-out and new','messages good?'],['overfitting, a leak,','wrong measure']]],gap=32,qw=(W-gap)*.49,ew=W-gap-qw,h=52,vg=30;let s='';
    Q.forEach((q,i)=>{const y=4+i*(h+vg),in4=i===2;s+=box(1,y,qw-1,h,{f:'var(--card)',s:B,w:1.8})+lines(qw/2,y+22,q[0],{a:'middle',fs:12.5,w:650})+box(qw+gap,y,ew-1,h,{s:in4?B:O,w:in4?1.8:1.2,f:in4?'var(--card)':undefined})+lines(qw+gap+ew/2,y+22,q[1],{a:'middle',fs:12,w:in4?650:undefined})+AR(qw+2,y+h/2,qw+gap-3,y+h/2,O,1.7)+T(qw+gap/2-1,y+h/2-7,'no',{a:'middle',fs:12.5,w:650});
      s+=AR(qw/2,y+h+2,qw/2,y+h+vg-3,B,1.7)+T(qw/2+9,y+h+19,'yes',{fs:12.5,w:650})});
    const y=4+5*(h+vg);s+=T(qw/2,y+13,'done: write it down',{a:'middle',fs:13,w:650});el.innerHTML=MLW.svg(W,y+20,s,'Six checks in order. Each no leads to its own suspects; a no at check 3 leads to check 4; each yes leads to the next check')});
  // 8 run C: four views, chosen by the reader
  let seen=0;const CS={0:'The curve of run C ends on the line of the share, like runs A and B. It does not say why.',3:'Check 3: sixteen messages, 200 steps, and the loss does not leave 0.693.',5:'The first 8 of the 64 messages with perfect scores. Only the green cells should count; the code averages all of them.',6:'With one change, the same start and the same batches give a healthy run.'};
  const drawCs=()=>{const el=$('dt-csf');if(!el)return;$('dt-csc').textContent=CS[seen];
    if(seen===3)return MLW.draw(el,'plot',{height:270,xr:[0,200],xTicks:[0,50,100,150,200],xLabel:'step on the same 16 messages',yr:[-.02,.78],yTicks:[0,.2,.4,.6],yLabel:'loss',lines:[{pts:five(D.one.bc),name:'run C',color:O,w:3},{pts:five(D.one.ok),name:'healthy',color:G,w:2,dash:true}],label:CS[3]});
    if(seen===5){const W=wide(el),n=8,c=Math.min(30,(W-90)/n),x0=(W-n*c)/2+16,y0=40,u=[1,0,0,1,0,0,0,0];let s=T(x0+n*c/2,16,'labels (first 8 of 64)',{a:'middle',fs:12.5,w:600})+'<g transform="translate('+(x0-26)+','+(y0+n*c/2)+') rotate(-90)">'+T(0,0,'scores',{a:'middle',fs:12.5,w:600})+'</g>';
      for(let i=0;i<n;i++){s+=T(x0+i*c+c/2,y0-6,u[i]?'1':'0',{a:'middle',fs:12,fill:M})+T(x0-6,y0+i*c+c/2+4,u[i]?'+':'−',{a:'end',fs:13,fill:M});for(let j=0;j<n;j++){const bad=u[i]!==u[j];s+='<rect x="'+(x0+j*c+1)+'" y="'+(y0+i*c+1)+'" width="'+(c-2)+'" height="'+(c-2)+'" rx="3" fill="'+(i===j?G:bad?O:'var(--soft)')+'"/>'+T(x0+j*c+c/2,y0+i*c+c/2+4,bad?'20':'0',{a:'middle',fs:11.5,fill:i===j||bad?'var(--card)':M,w:600})}}
      el.innerHTML=MLW.svg(W,y0+n*c+8,s,CS[5]);return}
    const ls=[guess(),share()];if(seen===6)ls.push({pts:bin(D.curve.ok),name:'repaired',color:B,w:3});ls.push({pts:bin(D.curve.bc),name:'run C',color:O,w:3});
    MLW.draw(el,'plot',{...AX,height:270,yr:[.2,.8],yTicks:[.2,.4,.6,.8],yLabel:'training loss',lines:ls,label:CS[seen]})};
  stat.push(drawCs);if($('dt-csb'))RD.seg($('dt-csb'),v=>{seen=+v;drawCs()});
  const all=()=>stat.forEach(f=>f());RD.onRender(all);all();let w0=innerWidth,tm=0;addEventListener('resize',()=>{clearTimeout(tm);tm=setTimeout(()=>{if(innerWidth!==w0){w0=innerWidth;all()}},150)});
})();
