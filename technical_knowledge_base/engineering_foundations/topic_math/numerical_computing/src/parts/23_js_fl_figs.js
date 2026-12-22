// The figures of lesson 18's Reading tab. Drawn with the course's shared drawings (MWD); measured curves come from window.FLD (src/compute.py), the rest is worked out here in fp32 with Math.fround.
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),T=MWD.text,L=MWD.line;
  const strip=$('fl-strip');if(strip)strip.innerHTML=MWD.strip({lesson:18});
  const anims=[],stat=[],add=(k,n,draw,label)=>{if($('fl-'+k+'c'))anims.push(RD.anim({card:'fl-'+k+'c',ctl:'fl-'+k+'k',list:'sx-'+k,n,draw:i=>draw($('fl-'+k+'f'),i),label,ms:5200}))},fixed=(k,f)=>{const e=$('fl-'+k+'f');if(e)stat.push(()=>f(e))};
  const O='var(--c2)',B='var(--c1)',M='var(--mute)',G='var(--c3)',INK='var(--ink)',r1=v=>Math.round(v*10)/10;
  const box=(x,y,w,h,c,o,s)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="6" fill="'+c+'" fill-opacity="'+o+'" stroke="'+(s||'var(--line)')+'" stroke-width="1.5"/>';
  const num=v=>v!==v?'nan':v===Infinity?'inf':v===-Infinity?'−inf':String(v).replace('-','−');

  // 1. the toy's numbers on a line, power by power
  const row=e=>[0,1,2,3].map(f=>(1+f/4)*Math.pow(2,e)),LOW=[0,.0625,.125,.1875],GRP=[row(0),row(1),row(2).concat(row(3)),row(-1).concat(row(-2)),LOW];
  add('ln',5,(el,i)=>{const W=RD.width(el),x0=14,pw=W-28;let b='';
    const line=(y,max,ticks,title)=>{const X=v=>x0+v/max*pw;b+=T(x0-8,y-46,title,{fs:12.5,w:600,fill:M})+L(x0,y,x0+pw,y,M,1.4);
      ticks.forEach(t=>{b+=L(X(t),y+3,X(t),y+8,M,1)+T(X(t),y+22,t,{a:t===0?'start':t===max?'end':'middle',fs:12,fill:M})});
      GRP.slice(0,i+1).forEach((g,k)=>g.forEach(v=>{if(v>max)return;const n=k===i,h=n?26:18;b+='<line class="'+(n?'rd-new':'')+'" x1="'+r1(X(v))+'" x2="'+r1(X(v))+'" y1="'+(y-h)+'" y2="'+y+'" stroke="'+(n?O:B)+'" stroke-width="'+(n?3:2)+'"/>'}))};
    line(64,16,[0,2,4,6,8,10,12,14,16],'the whole line');line(168,2,[0,.25,.5,1,1.5,2],'enlarged: 0 to 2');
    b+=T(W/2,228,['1, 1.25, 1.5, 1.75: gap 0.25','2, 2.5, 3, 3.5: gap 0.5','gap 1, then gap 2; the last number is 14','gap 0.125, then gap 0.0625','0, 0.0625, 0.125, 0.1875: the same gap down to 0'][i],{a:'middle',fs:W<400?13:15,w:700});
    el.innerHTML=MWD.svg(W,240,b,'The numbers of the six-bit format on a line, step '+(i+1))},'Power');

  // 2. bits to scale, and range
  fixed('ft',el=>{const W=RD.width(el),F=[['fp16',5,10,-14,65504],['bf16',8,7,-126,3.39e38],['fp32',8,23,-126,3.4e38]],n0=44,u=(W-n0-4)/32;let b='',y=6;
    F.forEach(([n,e,f])=>{b+=T(0,y+19,n,{fs:13.5,w:700});let x=n0;[[1,O,''],[e,B,e],[f,G,f]].forEach(([k,c,t])=>{b+='<rect x="'+r1(x+.8)+'" y="'+y+'" width="'+r1(k*u-1.6)+'" height="28" rx="4" fill="'+c+'" fill-opacity=".22" stroke="'+c+'" stroke-width="1.3"/>'+(t?T(x+k*u/2,y+19,t,{a:'middle',fs:13,w:700}):'');x+=k*u});y+=38});
    y+=22;b+=T(0,y,'the sizes each can hold',{fs:12.5,w:600,fill:M});y+=10;const X=v=>n0+(v+38)/77*(W-n0-14);
    F.forEach(([n,,,lo,hi])=>{const a=X(lo*Math.log10(2)),z=X(Math.log10(hi));b+=T(0,y+16,n,{fs:13.5,w:700})+'<rect x="'+r1(a)+'" y="'+(y+4)+'" width="'+r1(z-a)+'" height="16" rx="4" fill="'+B+'" fill-opacity=".45"/>';y+=28});
    b+=L(n0,y,W-8,y,M,1.2);for(let t=-35;t<=35;t+=7){b+=L(X(t),y,X(t),y+5,M,1);if(W>430||t%14===0)b+=MWD.text(X(t),y+20,'10'+String(t).replace('-','⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]),{a:'middle',fs:12,fill:M})}
    el.innerHTML=MWD.svg(W,y+30,b,'Bits of fp16, bf16 and fp32 to scale, and the range of sizes each can hold')});

  // 3. 0.1 + 0.2 and 0.3 between the same two neighbours (positions from out/numbers.json: tenths)
  fixed('rd',el=>{const W=RD.width(el),R=[['fp16',.5,.8,'the tie goes down: not equal',0,1],['bf16',.75,.6,'both go up: equal',1,1],['fp32',.75,.6,'both go up: equal',1,1],['fp64',.5,.2,'the tie goes up: not equal',1,0]],x0=56,pw=W-x0-14;let b='';
    b+=T(x0,14,'lower neighbour',{fs:12,fill:M})+T(x0+pw,14,'upper neighbour',{a:'end',fs:12,fill:M});
    R.forEach(([n,s,t,say,us,ut],k)=>{const y=66+k*92,X=v=>x0+v*pw;b+=T(0,y+5,n,{fs:14,w:700})+L(X(0),y,X(1),y,M,1.4);
      [0,1].forEach(v=>{b+=L(X(v),y-11,X(v),y+11,INK,3)});
      const dot=(v,up,c,dy,txt)=>{const x=X(v),e=X(up),d=e>x?1:-1;b+='<circle cx="'+r1(x)+'" cy="'+(y+dy)+'" r="5.5" fill="'+c+'"/>'+MWD.arrow(x+d*8,y+dy,e-d*5,y+dy,c,2)+T(x,y+dy+(dy<0?-10:20),txt,{a:'middle',fs:12.5,w:600,fill:c})};
      dot(s,us,O,-15,'0.1 + 0.2');dot(t,ut,B,14,'0.3');b+=T(X(ut?0:1)+(ut?8:-8),y+34,say,{a:ut?'start':'end',fs:12.5,w:600})});
    el.innerHTML=MWD.svg(W,66+3*92+44,b,'Where 0.1 + 0.2 and 0.3 are rounded to in four formats: equal in bf16 and fp32, not equal in fp16 and fp64')});

  // 4. the ceilings of e to the z
  fixed('ov',el=>{const W=RD.width(el),n0=46,pw=W-n0-18,X=v=>n0+v/1100*pw,F=[['fp16',11.09],['bf16',88.72],['fp32',88.72],['fp64',709.78]],y0=44;let b='';
    F.forEach(([n,v],k)=>{const y=y0+k*46;b+=T(0,y+19,n,{fs:14,w:700})+'<rect x="'+n0+'" y="'+y+'" width="'+r1(X(v)-n0)+'" height="28" rx="4" fill="'+B+'" fill-opacity=".5"/>'+T(X(v)+(v<20?X(30.2)-X(v)+6:7),y+19,v,{fs:13.5,w:700})});
    const y1=y0+4*46;[[30.2,'30.2','start'],[1000,'1000','middle']].forEach(([v,t,a])=>{b+='<line x1="'+r1(X(v))+'" x2="'+r1(X(v))+'" y1="24" y2="'+y1+'" stroke="'+O+'" stroke-width="2" stroke-dasharray="6 4"/>'+T(X(v)-(a==='start'?6:0),16,t,{a,fs:13.5,w:700,fill:O})});
    b+=L(n0,y1,n0+pw,y1,M,1.2);[0,200,400,600,800,1000].forEach(t=>{b+=L(X(t),y1,X(t),y1+5,M,1)+T(X(t),y1+19,t,{a:'middle',fs:12,fill:M})});b+=T(n0+pw/2,y1+38,'score z',{a:'middle',fs:12.5,fill:M});
    el.innerHTML=MWD.svg(W,y1+48,b,'Largest score whose exponential fits: 11.09 in fp16, 88.72 in bf16 and fp32, 709.78 in fp64')});

  // 5. the variance in two orders
  const f=Math.fround,xs=[10000.1,10000.2,10000.3].map(f),sq=xs.map(v=>f(v*v)),mean=f(f(f(xs[0]+xs[1])+xs[2])/3),ms=f(f(f(sq[0]+sq[1])+sq[2])/3),sm=f(mean*mean),dv=xs.map(v=>f(v-mean)),two=f(f(f(f(dv[0]*dv[0])+f(dv[1]*dv[1]))+f(dv[2]*dv[2]))/3),cm=v=>String(v).replace(/\B(?=(\d{3})+(?!\d))/g,',').replace('-','−');
  add('va',5,(el,i)=>{const W=RD.width(el),cw=(W-12)/2,x2=cw+12,s=W<400,fs=s?12.5:15;let b='';
    const cell=(x,y,ls,lit,on,w,gap)=>{const h=16+ls.length*20,C=x>0||w?B:O;b+=on?'<g>'+box(x,y,w||cw,h,lit?C:B,lit?.18:.07,lit?C:null)+ls.map((t,k)=>T(x+(w||cw)/2,y+22+k*20,t,{a:'middle',fs,w:k===0&&ls.length>3||ls.length===1?700:500})).join('')+(gap?T(x+(w||cw)/2,y+h+15,gap,{a:'middle',fs:12,fill:M}):'')+'</g>':box(x,y,w||cw,h,B,0)+T(x+(w||cw)/2,y+h/2+5,'…',{a:'middle',fs:15,fill:M})};
    cell(0,2,['10,000.0996   10,000.2002   10,000.2998'],i===0,true,W,'gap here: 0.001');
    b+=T(cw/2,78,'square first',{a:'middle',fs:14,w:700})+T(x2+cw/2,78,'subtract the mean first',{a:'middle',fs:s?12.5:14,w:700});
    cell(0,88,['the squares'].concat(sq.map(cm)),i===1,i>=1,0,'gap here: 8');cell(x2,88,['the distances'].concat(dv.map(v=>MWD.fmt(v,4))),i===3,i>=3,0,'gap here: 0.00000001 or less');
    cell(0,210,['mean of squares',cm(ms),'square of the mean',cm(sm)],i===1||i===2,i>=1);cell(x2,210,['their squares'].concat(dv.map(v=>MWD.fmt(f(v*v),5))),i===4,i>=4);
    cell(0,322,['difference: '+cm(f(ms-sm))],i===2,i>=2);cell(x2,322,['mean: '+two.toFixed(5)],false,i>=4);
    el.innerHTML=MWD.svg(W,362,b,'The variance of three numbers computed in two orders, step '+(i+1))},'Step');

  // 6. running means of the losses
  fixed('sm',el=>{const d=window.FLD;MWD.draw(el,'plot',{height:RD.width(el)<440?270:330,logX:true,xr:[10,447290],yr:[0,3.8],yTicks:[0,1,2,3],xLabel:'words added so far',yLabel:'mean loss so far',legend:true,lines:[{pts:d.true,name:'true',color:G},{pts:d.fp16,name:'fp16 total',color:B},{pts:d.bf16,name:'bf16 total',color:O}],label:'Mean loss so far against the number of words: the true mean settles at 2.95, the fp16 mean falls to 0.077 and the bf16 mean to 0.013'})});

  // 7. the loss two ways
  const Z=[1000,999,0],E1=Z.map(v=>f(Math.exp(v))),S1=E1.reduce((a,v)=>f(a+v)),q1=E1.map(v=>f(v/S1)),D=Z.map(v=>v-1000),E2=D.map(v=>f(Math.exp(v))),S2=E2.reduce((a,v)=>f(a+v)),l1=q1.map(v=>-Math.log(v)),l2=Z.map((v,k)=>1000-v+Math.log(S2)),W3=['cat','dog','sat'];
  add('ls',5,(el,i)=>{const W=RD.width(el),n0=30,cw=(W-n0-12)/2,X=[n0,n0+cw+12],s=W<400,fs=s?13:15;let b=T(X[0]+cw/2,14,'as written',{a:'middle',fs:14,w:700})+T(X[1]+cw/2,14,'largest score first',{a:'middle',fs:14,w:700});
    const F3=v=>v!==v||!isFinite(v)?num(v):MWD.fmt(v,3);
    const rowb=(y,t,side,vals,on,lit)=>{b+=T(X[side],y,t,{fs:12,fill:M});const one=vals.length===1,h=30;if(one){const bad=on&&!isFinite(vals[0]);b+=box(X[side],y+6,cw,h,bad?O:B,on?(lit||bad?.2:.08):0,bad?O:lit&&on?B:null)+T(X[side]+cw/2,y+27,on?F3(vals[0]):'…',{a:'middle',fs,w:700,fill:bad?O:INK});return}
      vals.forEach((v,k)=>{const bad=on&&!isFinite(v),yy=y+6+k*28;b+=box(X[side],yy,cw,24,bad?O:B,on?(lit||bad?.2:.08):0,bad?O:lit&&on?B:null)+T(X[side]+cw/2,yy+17,on?F3(v):'…',{a:'middle',fs,w:600,fill:bad?O:INK});if(side===0)b+=T(n0-6,yy+17,W3[k],{a:'end',fs:12,fill:M})})};
    rowb(38,'scores',0,Z,true,i===0);rowb(38,'scores',1,Z,true,i===0);
    b+=T(X[0],156,'(nothing to do)',{fs:12,fill:M});rowb(156,'minus 1000',1,D,i>=1,i===1);
    rowb(274,'e to each',0,E1,i>=2,i===2);rowb(274,'e to each',1,E2,i>=2,i===2);
    rowb(392,'total',0,[S1],i>=3,i===3);rowb(392,'total',1,[S2],i>=3,i===3);
    rowb(456,s?'loss':'loss = −ln(share of total)',0,l1,i>=4,i===4);rowb(456,s?'loss':'loss = distance + ln(total)',1,l2,i>=4,i===4);
    el.innerHTML=MWD.svg(W,550,b,'The loss for the scores 1000, 999, 0 as written and with the largest score taken out, step '+(i+1))},'Step');

  // 8. one bad text in a batch of three
  const X3=[[2,1],[1000,999],[1,1]],Y3=[2,0,1],step=Wt=>{const z=X3.map(x=>Wt.map(r=>f(f(r[0]*x[0])+f(r[1]*x[1])))),e=z.map(r=>r.map(v=>f(Math.exp(v)))),q=e.map(r=>{const t=r.reduce((a,v)=>f(a+v));return r.map(v=>f(v/t))}),g=[0,1,2].map(w=>[0,1].map(j=>f(X3.reduce((a,x,k)=>a+(q[k][w]-(Y3[k]===w?1:0))*x[j],0)/3)));return{z,e,q,g}};
  const W0=[[1,0],[0,1],[1,-2]],P=step(W0),W1=W0.map((r,w)=>r.map((v,j)=>f(v-.1*P.g[w][j]))),P2=step(W1),tr=A=>A[0].map((_,j)=>A.map(r=>r[j]));
  window.FL_SPREAD={W1,q2:P2.q};
  add('sp',5,(el,i)=>{const W=RD.width(el),sm3=W<430,c3=['short','long','short'],F3=v=>typeof v==='string'?v:!isFinite(v)?num(v):Math.abs(v)>=100?String(Math.round(v)).replace('-','−'):MWD.fmt(v,3),n0=40,cw=Math.min(130,(W-n0-8)/3);let b='',y=4;
    const tab=(title,A,cols,on,lit)=>{b+=T(n0,y+12,title,{fs:13,w:700,fill:on?INK:M});cols.forEach((t,j)=>{b+=T(n0+(j+.5)*cw,y+28,t,{a:'middle',fs:12,fill:M})});A.forEach((r,k)=>{b+=T(n0-6,y+50+k*24,W3[k],{a:'end',fs:12,fill:M});r.forEach((v,j)=>{const bad=on&&!isFinite(v);b+='<rect x="'+r1(n0+j*cw)+'" y="'+(y+33+k*24)+'" width="'+r1(cw)+'" height="24" fill="'+(bad?O:B)+'" fill-opacity="'+(on?(bad?.28:lit?.16:.06):0)+'" stroke="var(--line)"/>'+T(n0+(j+.5)*cw,y+50+k*24,on?F3(v):'·',{a:'middle',fs:13,w:bad?700:500,fill:bad?O:INK})})});y+=116};
    tab('scores, one column per text',tr(P.z),c3,true,i===0);tab('e to each',tr(P.e),c3,i>=1,i===1);tab(i>=2?'probabilities; the mean loss is nan':'probabilities',tr(P.q),c3,i>=2,i===2);
    tab('slopes of the six weights',P.g,['cats','dogs'],i>=3,i===3);tab(sm3?'after one update: probabilities':'after one update, 4 weights are nan: probabilities',tr(P2.q),c3,i>=4,i===4);
    el.innerHTML=MWD.svg(W,y,b,'How nan spreads from one text to the whole model, step '+(i+1))},'Step');

  // Build it: the nudge
  fixed('nu',el=>{const d=window.FLD.nudge,p=(a,n,c)=>({pts:a.map(([k,v])=>[Math.pow(10,k),v]),name:n,color:c});MWD.draw(el,'plot',{height:RD.width(el)<440?280:350,logX:true,logY:true,xr:[1e-10,.1],yr:[1e-12,2],xTicks:[1e-10,1e-8,1e-6,1e-4,1e-2],yTicks:[1e-12,1e-9,1e-6,1e-3,1],xLabel:'size of the nudge',yLabel:'error, as a share of the slope',legend:true,vlines:[{x:.00492,color:O},{x:6.06e-6,color:B}],lines:[p(d.float32,'fp32',O),p(d.float64,'fp64',B)],label:'Error of a nudged slope against the size of the nudge: lowest near 0.01 in fp32 and near 0.00001 in fp64'});
    const sup=v=>'10'+String(Math.round(Math.log10(v))).replace('-','⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]),t=[...el.querySelectorAll('text')].filter(e=>e.getAttribute('font-size')==='11'),yl=[1e-12,1e-9,1e-6,1e-3,1],xl=[1e-10,1e-8,1e-6,1e-4,1e-2];
    t.slice(0,5).forEach((e,k)=>{e.textContent=yl[k]===1?'1':sup(yl[k])});t.slice(5).forEach((e,k)=>{e.textContent=sup(xl[k])})});

  const all=()=>stat.forEach(f=>f()),re=()=>{all();anims.forEach(a=>a.redraw())};all();RD.onRender(all);RD.onResize(re);
})();
