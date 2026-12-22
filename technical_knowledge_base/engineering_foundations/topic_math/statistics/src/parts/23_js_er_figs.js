// The figures of lesson 16. Random tests come from the world's generator (MW.rng(28), the same stream as in compute.py), exact distributions are computed here,
// everything measured on the grown model comes from 22_js_er_data.js (compute.py).
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.ER)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d),G=(v,d)=>v.toFixed(d).replace('-','−');
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:16});
  const anims=[],stat=[],P=[.25,.25,.5],LS=MW.softmax([2,1,0]).map(q=>-Math.log(q)),MU=LS.reduce((s,v,i)=>s+v*P[i],0),SD1=Math.sqrt(LS.reduce((s,v,i)=>s+P[i]*(v-MU)**2,0));
  const truth='var(--c3)',model='var(--c1)',gold='var(--mw-p5)',ink='var(--ink)',mute='var(--mute)',line='var(--line)',bad='var(--c2)',purple='var(--c4)',WC=['var(--c1)','var(--c6)','var(--c3)'];
  const add=(k,n,draw,label)=>{if($('er-'+k+'c'))anims.push(RD.anim({card:'er-'+k+'c',ctl:'er-'+k+'k',list:'sx-'+k,n,draw,label,ms:5200}))};
  const fixed=(id,f)=>{if($(id))stat.push(()=>f($(id),RD.width($(id))))};
  const R=(x,y,w,h,c,op,st)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(st?' stroke="'+st+'" stroke-width="1.6"':'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const Dot=(x,y,r,c)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+c+'" stroke="var(--card)" stroke-width="1.2"/>',halo=s=>'<g class="hl">'+s+'</g>';

  // a frame with an x axis. o: {xr, xt, xl, h, yt, yr, yl, yf, xf}; draw(X, Y, y0, y1) gives the marks
  function frame(el,o,draw){const W=RD.width(el),H=o.h||Math.min(290,Math.max(220,W*.6)),L=o.yl?48:14,pw=W-L-12,y0=12,ph=H-y0-(o.xl?42:24),X=v=>L+(v-o.xr[0])/(o.xr[1]-o.xr[0])*pw,Y=v=>y0+ph-v/(o.yr||1)*ph;let b='';
    for(const v of o.yt||[])b+=Ln(L,Y(v),L+pw,Y(v),line,1)+T(L-6,Y(v)+4,o.yf?o.yf(v):F(v),{a:'end',fs:11,fill:mute});
    b+=draw(X,Y,y0,y0+ph,W);b+=Ln(L,y0+ph,L+pw,y0+ph,mute,1.2);for(const v of o.xt||[])b+=Ln(X(v),y0+ph,X(v),y0+ph+4,mute)+T(X(v),y0+ph+16,o.xf?o.xf(v):F(v),{a:'middle',fs:11,fill:mute});
    if(o.xl)b+=T(L+pw/2,y0+ph+34,o.xl,{a:'middle',fs:12,fill:mute});if(o.yl)b+=T(12,y0+ph/2,o.yl,{a:'middle',fs:12,fill:mute,rot:-90});el.innerHTML=MWD.svg(W,H,b,o.label)}
  const step=(bars,from,w,X,Y)=>{let p='M'+X(from).toFixed(1)+' '+Y(0).toFixed(1);bars.forEach((h,k)=>{p+='V'+Y(h).toFixed(1)+'H'+X(from+(k+1)*w).toFixed(1)});return p+'V'+Y(0).toFixed(1)};
  // exact probabilities of the sum of n steps 0, 1, 2 with 1/4, 1/4, 1/2
  const dist=n=>{let a=[1];for(let i=0;i<n;i++){const c=new Array(a.length+2).fill(0);a.forEach((v,j)=>P.forEach((p,k)=>{c[j+k]+=v*p}));a=c}return a};

  // 1 a sentence's losses
  const S=ER.sent,ord=S.losses.map((v,i)=>i).sort((a,b)=>S.losses[a]-S.losses[b]);
  add('se',5,i=>frame($('er-sef'),{h:290,xr:[-.6,12.6],yr:10.4,yt:[0,2,4,6,8],yl:'loss',label:i?'The 13 losses sorted':'The 13 losses in the order of the text'},(X,Y,y0,y1,W)=>{const w=X(1)-X(0),o=i?ord:S.losses.map((v,k)=>k);let b='';
    o.forEach((k,j)=>{const v=S.losses[k],on=i===2&&j===6||i===4&&(j===3||j===9)||i===3&&v>S.mean;b+=R(X(j)-w*.38,Y(v),w*.76,y1-Y(v),on?gold:model,on?.95:.5)+(W>430?T(X(j),y1+15,v.toFixed(2),{a:'middle',fs:10.5,fill:mute}):'');
      if(i===0)b+=halo(T(X(j)+4,Math.min(Y(v)-6,y1-6),S.words[k],{fs:12,w:600,rot:-90}))});
    if(i===2)b+=halo(T(X(6),Y(1.49)-9,'1.49',{a:'middle',fs:14,w:700}))+T(X(2.5),Y(2.4),'6 smaller',{a:'middle',fs:13,fill:mute})+T(X(9.5),Y(8.3),'6 larger',{a:'middle',fs:13,fill:mute});
    if(i===3)b+=Ln(X(-.6),Y(S.mean),X(12.6),Y(S.mean),ink,1.8,1)+halo(T(X(-.4),Y(S.mean)-7,'mean 2.88',{fs:13,w:700}));
    if(i===4)b+=halo(T(X(3),Y(.82)-9,'0.82',{a:'middle',fs:14,w:700}))+halo(T(X(9)-6,Y(5.42)-9,'5.42',{a:'middle',fs:14,w:700}))+T(X(1.5),Y(2.2),'3 steps',{a:'middle',fs:12.5,fill:mute})+T(X(6),Y(6.6),'9 steps',{a:'middle',fs:12.5,fill:mute})+MWD.arrow(X(0),Y(1.9),X(3),Y(1.9),mute,1.4)+MWD.arrow(X(0),Y(6.3),X(9),Y(6.3),mute,1.4);
    return b})||($('er-sen').innerHTML=['One loss for each of the 13 words.','The same losses, smallest first.','Median: the seventh of 13, <b>1.49</b>','Mean: 37.46 ÷ 13 = <b>2.88</b>','0.25 quantile <b>0.82</b>, 0.75 quantile <b>5.42</b>'][i]),'Losses of a sentence');
  fixed('er-pif',(el,w)=>frame(el,{h:Math.min(270,Math.max(215,w*.55)),xr:[0,14],yr:.145,yt:[0,.05,.1],yl:'fraction of losses',xt:[0,2,4,6,8,10,12,14],xl:'loss of one word',label:'Histogram of the held-out losses with median, mean and 0.9 quantile'},(X,Y,y0,y1)=>{let b='';ER.bars.forEach((h,k)=>{b+=R(X(k*.5)+.5,Y(h),X(.5)-X(0)-1,y1-Y(h),model,.45)});
    [[ER.med,'median 2.43',y0+12,-1],[ER.mean,'mean 2.95',y0+12,1],[ER.q90,'0.9 quantile 6.31',y0+48,1]].forEach(([v,s,y,d])=>{b+=Ln(X(v),y-8,X(v),y1,v===ER.mean?ink:gold,2,v===ER.mean)+halo(T(X(v)+d*6,y,s,{a:d<0?'end':'start',fs:12.5,w:600}))});return b}));

  // 2 and 5: the stream of tests
  const r=MW.rng(28),tests=[];for(let j=0;j<100;j++){const c=[0,0,0];for(let i=0;i<16;i++)c[MW.draw(P,r())]++;const m=c.reduce((s,v,k)=>s+v*LS[k],0)/16,sd=Math.sqrt(c.reduce((s,v,k)=>s+v*(LS[k]-m)**2,0)/15),h=ER.t15*sd/4;tests.push({c,m,sd,lo:m-h,hi:m+h,ok:m-h<=MU&&MU<=m+h,k:c[1]+2*c[2]})}
  window.ER_TESTS=tests;const XT=[1,1.5,2],NT=[1,2,10,100,100],mark=(X,y0,y1,lab)=>Ln(X(MU),y0,X(MU),y1,truth,1.8,1)+(lab?halo(T(X(MU)+6,y0+10,'truth 1.658',{fs:12.5,w:600,fill:truth})):'');
  const d16=dist(16);
  add('te',5,i=>{frame($('er-tef'),{h:270,xr:[.9,2.25],yr:i===4?.13:1,yt:i===4?[0,.05,.1]:[],yl:i===4?'probability':'',xt:XT,xl:'average loss of 16 words',label:'Averages of '+NT[i]+' tests'},(X,Y,y0,y1)=>{let b='';const g=1/16;
      if(i===4)d16.forEach((p,k)=>{const x=LS[0]+k*g;if(x>.9&&x<2.25)b+=R(X(x-g/2)+.6,Y(p),X(g)-X(0)-1.2,y1-Y(p),gold,.6)});
      else{const seen={},rr=Math.min(6.5,(X(g)-X(0))*.42);tests.slice(0,NT[i]).forEach((t,j)=>{const n=seen[t.k]=(seen[t.k]||0)+1,y=y1-rr-2-(n-1)*rr*2.05,nw=j<2;b+='<g class="'+(i&&j>=NT[i-1]?'rd-new':'')+'">'+Dot(X(t.m),y,rr,nw?bad:gold)+'</g>';if(i<2&&j<=i)b+=halo(T(X(t.m),y-14,G(t.m,3),{a:'middle',fs:13,w:700}))})}
      return mark(X,y0,y1,1)+b});
    $('er-ten').innerHTML=['Test 1: 2 cats, 6 dogs, 8 sats. Average <b>1.783</b>','Test 2: 5 cats, 5 dogs, 6 sats. Average <b>1.470</b>','Ten tests of the same model.','100 tests: from <b>1.095</b> to <b>1.970</b>','Mean 1.658, standard deviation <b>0.207</b>'][i]},'Tests');

  // 3 the width
  const NS=[4,16,64,256],DS=NS.map(dist);
  add('wi',4,i=>{const n=NS[i],se=SD1/Math.sqrt(n),D=DS[i],top=Math.max(...D)*1.18;frame($('er-wif'),{h:260,xr:[.3,2.55],yr:top,xt:[.5,1,1.5,2,2.5],xl:'average loss of '+n+' words',label:'Sampling distribution for '+n+' words'},(X,Y,y0,y1)=>{let b=R(X(MU-se),y0+16,X(MU+se)-X(MU-se),y1-y0-16,gold,.22);D.forEach((p,k)=>{const g=1/n,x=LS[0]+k*g;if(p>top*2e-4&&x-g/2>.25)b+=R(X(x-g/2)+(n<64?.6:0),Y(p),X(g)-X(0)-(n<64?1.2:0),y1-Y(p),gold,.75)});return b+mark(X,y0,y1,1)});
    $('er-win').innerHTML='<b>'+n+' words:</b> standard error 0.829 ÷ '+Math.sqrt(n)+' = <b>'+G(se,3)+'</b>'},'Words per test');

  // 4 squares
  add('sq',3,i=>{const el=$('er-sqf'),W=RD.width(el),u=Math.min((W-60)/2.5,165),x0=(W-2*u)/2,X=v=>x0+(v-LS[0])*u,c=i===1?MU:LS[1],y=1.25*u+34;let b=Ln(X(LS[0])-20,y,X(LS[2])+20,y,mute,1.3);
    const sq=(l,c,col,op)=>{const s=Math.abs(l-c)*u,x=Math.min(X(l),X(c));return R(x,y-s,s,s,col,op,col)},lab=(l,c,t)=>halo(T((X(l)+X(c))/2,y-Math.abs(l-c)*u/2+5,t,{a:'middle',fs:14,w:700}));
    if(i===2)b+=R(X(LS[0]),y-1.25*u,1.25*u,1.25*u,'none',1,truth)+R(X(MU),y-.75*u,.75*u,.75*u,'none',1,truth);
    const col=i===1?truth:gold;b+=sq(LS[0],c,col,.3)+sq(LS[2],c,col,.3)+lab(LS[0],c,i===1?'1.5625':'1')+lab(LS[2],c,i===1?'0.5625':'1');
    b+=Ln(X(c),y-1.25*u-8,X(c),y+10,ink,1.8,1)+T(X(c),y-1.25*u-14,i===1?'true mean 1.658':'their average 1.408',{a:'middle',fs:12.5,w:600});
    [0,2].forEach(k=>{b+=Dot(X(LS[k]),y,8,WC[k])+T(X(LS[k]),y+25,F(LS[k],3),{a:'middle',fs:12.5,w:600})});el.innerHTML=MWD.svg(W,y+34,b,'Two losses and the squares of their distances');
    $('er-sqn').innerHTML=['Sum of squares about their own average: 1 + 1 = <b>2</b>','Sum of squares about the truth: 1.5625 + 0.5625 = <b>2.125</b>','<b>2</b> (filled) is less than <b>2.125</b> (outlined).'][i]},'Sums of squares');

  // 5 the intervals
  const NC=[1,2,10,100];add('ci',4,i=>{const n=NC[i],el=$('er-cif'),rh=n<=10?31:3.4;frame(el,{h:420,xr:[.35,2.65],xt:[1,1.5,2,2.5],xl:'loss',label:n+' intervals'},(X,Y,y0,y1)=>{let b='';tests.slice(0,n).forEach((t,j)=>{const y=y0+24+(j+.5)*rh,c=t.ok?model:bad;b+='<g class="'+(i&&j>=NC[i-1]?'rd-new':'')+'">'+Ln(X(t.lo),y,X(t.hi),y,c,n<=10?3:t.ok?1.3:2.6)+Dot(X(t.m),y,n<=10?4.5:t.ok?1.7:3,c)+'</g>';
      if(n<=2)b+=T(X(t.lo),y-8+(j?22:0),G(t.lo,3),{a:'middle',fs:12})+T(X(t.hi),y-8+(j?22:0),G(t.hi,3),{a:'middle',fs:12});if(!t.ok)b+=halo(T(t.lo>MU?X(t.hi)+6:X(t.lo)-6,y+4,'test '+(j+1),{a:t.lo>MU?'start':'end',fs:12,w:600,fill:bad}))});return Ln(X(MU),y0+14,X(MU),y1,truth,1.8,1)+b+halo(T(X(MU),y0+8,'truth 1.658',{a:'middle',fs:12.5,w:600,fill:truth}))});
    const k=tests.slice(0,n).filter(t=>t.ok).length;$('er-cin').innerHTML='<b>'+k+' of '+n+'</b> '+(n===1?'interval catches':'intervals catch')+' the truth.'},'Confidence intervals');

  // 6 resamples of test A
  const BA=ER.boot,W16=[...'ccddddddssssssss'],LA=W16.map(c=>LS['cds'.indexOf(c)]);
  add('bo',4,i=>{const el=$('er-bof'),W=RD.width(el),L=6,cw=(W-2*L)/16,q=BA.first[i===1?0:5].places,H=250;let b='';
    W16.forEach((c,j)=>{const k='cds'.indexOf(c),x=L+j*cw,off=i===1&&!q[j];b+=R(x+1,8,cw-2,26,WC[k],off?.08:.32)+T(x+cw/2,26,c,{a:'middle',fs:13,w:600,fill:off?mute:ink});if(i===1)b+=q[j]?T(x+cw/2,52,q[j]+'×',{a:'middle',fs:12.5,w:q[j]>1?700:400}):T(x+cw/2,52,'0',{a:'middle',fs:12.5,fill:mute})});
    const y=H-42,x0=26,pw=W-52,X=v=>x0+(v-1.15)/(2.42-1.15)*pw,mean=LA.reduce((a,v)=>a+v,0)/16;b+=Ln(x0,y,x0+pw,y,mute,1.2);[1.2,1.4,1.6,1.8,2,2.2,2.4].forEach(v=>{b+=Ln(X(v),y,X(v),y+4,mute)+T(X(v),y+17,F(v),{a:'middle',fs:11,fill:mute})});b+=T(W/2,H-6,'average loss',{a:'middle',fs:12,fill:mute});
    if(i===3){const m=Math.max(...BA.p);BA.x.forEach((v,k)=>{const h=BA.p[k]/m*(y-78);if(h>.3)b+=R(X(v)-pw/20/2+1,y-h,pw/20-2,h,model,.5)})}
    b+=Ln(X(mean),64,X(mean),y,ink,1.6,1)+halo(T(X(mean)+6,74,'the sample: 1.783',{fs:12,w:600}));
    if(i===1)b+=Dot(X(BA.first[0].mean),y-9,7,model)+halo(T(X(BA.first[0].mean)-10,y-22,'1.720',{a:'middle',fs:13,w:700}));
    if(i===2)BA.first.forEach((f,j)=>{b+=Dot(X(f.mean),y-9,7,model)+(j===3||j===4?halo(T(X(f.mean),y-22,G(f.mean,3),{a:'middle',fs:12.5,w:600})):'')});
    el.innerHTML=MWD.svg(W,H,b,'The sample and its resamples');$('er-bon').innerHTML=['The sample: average <b>1.783</b>','One resample: average <b>1.720</b>','Six resamples: from <b>1.470</b> to <b>2.095</b>','4,000 resamples: standard deviation <b>0.174</b>'][i]},'Resamples');
  add('mo',2,i=>{const h=ER.H[i?'largest':'median'],end=h.from+h.step*h.boot.length,top=Math.max(...h.boot,...h.true)*1.14;frame($('er-mof'),{h:250,xr:[h.from,end],yr:top,yt:i?[0,.2,.4,.6]:[0,.05,.1,.15],yl:'fraction',xt:i?[8,10,12,14,16,18,20,22]:[1.8,2,2.2,2.4,2.6,2.8,3,3.2],xl:(i?'largest':'median')+' loss of 400 words',label:'Bootstrap and true distribution of the '+(i?'largest loss':'median')},(X,Y,y0,y1)=>{let b='';h.boot.forEach((p,k)=>{b+=R(X(h.from+k*h.step)+.4,Y(p),X(h.step)-X(0)-.8,y1-Y(p),model,.4)});return b+'<path d="'+step(h.true,h.from,h.step,X,Y)+'" fill="'+truth+'" fill-opacity=".16" stroke="'+truth+'" stroke-width="2"/>'+(i?halo(T(X(13.3),Y(.5),'63% are exactly 12.55',{fs:12.5,w:600})):'')});
    $('er-mon').innerHTML=i?'Largest: bootstrap <b>0.62</b>, truth <b>1.74</b>':'Median: bootstrap <b>0.130</b>, truth <b>0.140</b>'},'Median and largest');

  // 7 stories
  fixed('er-clf',(el,w)=>{const s=ER.st,top=Math.max(...s.real,...s.mixed)*1.12;frame(el,{h:270,xr:[1.6,4.4],yr:top,yt:[0,.1,.2],yl:'fraction of stories',xt:[2,2.5,3,3.5,4],xl:'average loss of a story',label:'Story averages, real and dealt at random'},(X,Y,y0,y1)=>{let b='';s.real.forEach((p,k)=>{b+=R(X(1.6+k*.1)+.5,Y(p),X(.1)-X(0)-1,y1-Y(p),purple,.5)});return b+'<path d="'+step(s.mixed,1.6,.1,X,Y)+'" fill="none" stroke="'+ink+'" stroke-width="2"/>'+halo(T(X(3.22),Y(top*.8),w<430?'random: 0.180':'dealt at random: sd 0.180',{fs:w<430?11.5:12.5,w:600}))+halo(T(X(3.42),Y(top*.36),'real: sd 0.363',{fs:w<430?11.5:12.5,w:600,fill:purple}))})});

  // 8 seeds
  add('sd',5,i=>{const m=ER.seeds.reduce((a,v)=>a+v,0)/5,wide=[0,ER.seedSd,ER.seedSd/Math.sqrt(5),2.7764*ER.seedSd/Math.sqrt(5),1.96*ER.seStory],nm=['','sd ± 0.0020','SE ± 0.0009','95% interval ± 0.0024','other stories ± 0.0145'];
    frame($('er-sdf'),{h:270,xr:[2.934,2.9665],xt:[2.94,2.95,2.96],xf:v=>v.toFixed(2),xl:'held-out loss',label:'Five training runs and their error bars'},(X,Y,y0,y1)=>{let b=Ln(X(m),y0+4,X(m),y1,mute,1.2,1);ER.seeds.forEach(v=>{b+=Dot(X(v),y0+20,6,model)});b+=T(X(2.9535),y0+24,'five runs',{fs:12.5,fill:mute});
      for(let k=1;k<=i;k++){const y=y0+20+k*43,c=k===4?purple:gold,a=X(m-wide[k]),e=X(m+wide[k]);b+='<g class="'+(k===i?'rd-new':'')+'">'+Ln(a,y,e,y,c,4)+Ln(a,y-7,a,y+7,c,2.4)+Ln(e,y-7,e,y+7,c,2.4)+(k===4?halo(T(X(m),y-12,nm[k],{a:'middle',fs:12.5,w:600})):T(e+9,y+4,nm[k],{fs:12.5,w:600}))+'</g>'}return b});
    $('er-sdn').innerHTML=['Five runs, mean <b>2.9498</b>','Standard deviation: how far one run lands','Standard error: how well the mean is known','Interval: 2.776 standard errors','The luck of the stories: not visible in the seeds'][i]},'Error bars over seeds');

  // 9 batches
  const BM=[2,8,32],one=ER.one,o1=one.reduce((a,v)=>a+v,0)/8,o2=Math.sqrt(one.reduce((a,v)=>a+(v-o1)**2,0)/8);
  add('ba',3,i=>{const B=BM[i],h=ER.HB[B],top=Math.max(...h)*1.16;frame($('er-baf'),{h:260,xr:[-1,.15],yr:top,xt:[-1,-.8,-.6,-.4,-.2,0],xl:'slope of the batch',label:'Slopes of random batches of '+B},(X,Y,y0,y1)=>{let b='';h.forEach((p,k)=>{const x=-1+k*.05;b+=R(X(x)+.5,Y(p),X(.05)-X(0)-1,y1-Y(p),x>-1e-9?bad:model,.6)});return b+Ln(X(0),y0+18,X(0),y1,mute,1)+Ln(X(o1),y0+4,X(o1),y1,ink,1.8,1)+halo(T(X(o1)-6,y0+12,'all eight: −0.312',{a:'end',fs:12.5,w:600}))});
    $('er-ban').innerHTML='Batches of '+B+': standard error 0.478 ÷ √'+B+' = <b>'+G(o2/Math.sqrt(B),3)+'</b>'},'Batch size');

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
