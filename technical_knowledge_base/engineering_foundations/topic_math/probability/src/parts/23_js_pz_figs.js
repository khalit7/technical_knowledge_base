// The figures of lesson 12. Curves and bars come from the course's shared drawings (MWD, src/world/world_draw.js), random draws from the world's generator (MW.rng, the
// same stream as in compute.py), data from 22_js_pz_data.js. The square of Bayes' rule, the variance line, the table and the histograms are drawn here.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.PZ)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:12});
  const anims=[],stat=[],clouds=[],WD=['cat','dog','sat'],P=[.25,.25,.5],Q=MW.softmax([2,1,0]),LS=Q.map(q=>-Math.log(q)),MU=LS.reduce((s,v,i)=>s+v*P[i],0);
  const truth='var(--c3)',model='var(--c1)',gold='var(--mw-p5)',ink='var(--ink)',mute='var(--mute)',line='var(--line)',sleepy='var(--c4)',playful='var(--c6)';
  const add=(k,list,n,draw,label)=>{if($('pz-'+k+'c'))anims.push(RD.anim({card:'pz-'+k+'c',ctl:'pz-'+k+'k',list,n,draw,label,ms:5200}))};
  const fixed=(id,f)=>{if($(id))stat.push(()=>f($(id),RD.width($(id))))};
  const R=(x,y,w,h,c,op,st)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(st?' stroke="'+st+'" stroke-width="2"':'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const halo=s=>'<g class="hl">'+s+'</g>';

  // 1 and 3: the same 10,000 moments, seed 5
  const r=MW.rng(5),N=[1,10,100,1000,10000],cnt=[0,0,0],pc=[],pl=[],at={};let sumL=0;
  for(let i=1;i<=10000;i++){const w=MW.draw(P,r());cnt[w]++;sumL+=LS[w];if(i<100||i%Math.max(1,Math.floor(i/60))===0||N.includes(i)){pc.push([i,cnt[0]/i]);pl.push([i,sumL/i])}if(N.includes(i))at[i]={c:cnt.slice(),m:sumL/i}}
  window.PZ_STREAM=at;
  const run=(el,pts,i,o)=>{const last=N[i],w=RD.width(el),v=pts.filter(p=>p[0]<=last);
    el.innerHTML=MWD.plot({width:w,height:Math.min(300,Math.max(230,w*.62)),logX:true,xr:[1,10000],yr:o.yr,yTicks:o.yt,xTicks:N,xLabel:'number of moments so far',yLabel:o.yl,lines:[{pts:v.length>1?v:[v[0],v[0]],color:o.color,w:2.4}],hlines:o.h,points:[{x:last,y:v[v.length-1][1],color:o.color}],label:o.label})};
  add('pr','sx-pr',5,i=>{run($('pz-prf'),pc,i,{yr:[0,.75],yt:[0,.25,.5,.75],yl:'fraction with cat',color:truth,h:[{y:.25,color:truth,label:'the habit: 0.25'},{y:Q[0],color:model,label:'the model: 0.665'}],label:'The fraction of cat among the first '+N[i]+' moments'});
    const a=at[N[i]].c;$('pz-prn').innerHTML='<b>'+N[i].toLocaleString('en-GB')+(i?' moments':' moment')+':</b> '+WD.map((n,k)=>n+' '+a[k].toLocaleString('en-GB')).join(', ')+'. Fraction of cat: <b>'+F(a[0]/N[i],i===4?4:3)+'</b>'},'Moments counted');
  add('ex','sx-ex',5,i=>{run($('pz-exf'),pl,i,{yr:[.8,2.6],yt:[1,1.5,2,2.5],yl:'average loss',color:gold,h:[{y:MU,color:ink,label:'expectation: 1.658'}],label:'The average loss of the first '+N[i]+' moments'});
    $('pz-exn').innerHTML='<b>'+N[i].toLocaleString('en-GB')+(i?' moments':' moment')+':</b> average loss <b>'+F(at[N[i]].m,3)+'</b>'},'Average loss');

  // 2 truth against model, and the losses
  fixed('pz-rvf',(el,w)=>{el.innerHTML=MWD.bars({width:w,names:WD.map((n,i)=>n+', loss '+F(LS[i],3)),series:[{name:'truth p',values:P,color:truth},{name:'model q',values:Q,color:model}],digits:3,max:.75,label:'Truth and model for the three words, with the loss of each'})});

  // 4 the variance on a line
  add('va','sx-va',5,i=>{const el=$('pz-vaf'),W=RD.width(el),x0=22,u=Math.min((W-44)/2.5,190),X=v=>x0+(W-44-2.5*u)/2+(v-.2)*u,top=1.25*u+20,y=top,D=LS.map(l=>l-MU),col=[model,'var(--c6)',truth];let b='',H=y+102;
    b+=Ln(X(.2),y,X(2.7),y,mute,1.3);
    if(i>=3)LS.forEach((l,k)=>{const s=Math.abs(D[k])*u,x=D[k]<0?X(l):X(MU);b+=R(x,y-s,s,s,col[k],k===1?.55:.2,col[k])});
    if(i>=3){b+=halo(T(X(LS[0])+.42*u,y-1.25*u+18,'1.5625',{a:'middle',fs:13,w:600}))+halo(T(X(MU)+.375*u,y-.75*u+18,'0.5625',{a:'middle',fs:13,w:600}))+halo(T(X(MU)-.125*u,y-.25*u-6,'0.0625',{a:'middle',fs:12,w:600}))}
    if(i===1||i===2)LS.forEach((l,k)=>{const h=y-22-k*24;b+=MWD.arrow(X(MU),h,X(l),h,col[k],2.4)+halo(T((X(MU)+X(l))/2,h-5,F(D[k],2),{a:'middle',fs:12.5,w:600}))});
    if(i===4){const a=X(MU-.829),c=X(MU+.829);b+=Ln(a,y,c,y,gold,6)}
    b+=Ln(X(MU),y-1.25*u-6,X(MU),y+10,ink,1.8,1);
    LS.forEach((l,k)=>{b+='<circle cx="'+X(l).toFixed(1)+'" cy="'+y+'" r="'+(P[k]===.5?11:7.8)+'" fill="'+col[k]+'" stroke="var(--card)" stroke-width="2"/>'+T(X(l),y+28,F(l,3),{a:'middle',fs:12.5,w:600})+T(X(l),y+44,WD[k]+', '+(P[k]===.5?'1/2':'1/4'),{a:'middle',fs:12,fill:mute})});
    b+=T(X(MU),y+(66),'average 1.658',{a:'middle',fs:12.5,w:600});
    if(i===2)b+=T(W/2,y+92,'weighted average of the distances: 0',{a:'middle',fs:13,w:600});
    if(i===3)b+=T(W/2,y+92,'weighted average of the areas: 0.6875',{a:'middle',fs:13,w:600});
    if(i===4)b+=T(W/2,y+92,'sd 0.829: the gold stretch on each side',{a:'middle',fs:13,w:600});
    el.innerHTML=MWD.svg(W,H+8,b,'The three losses, their average and their distances from it')},'Variance');

  // 5 and 6 the table of 800 moments
  const C=[[100,100,200],[200,100,100]],PH=['"cat dog cat"','"dog"'];
  function table(el,o){const W=RD.width(el),S=W<430,L=S?84:104,cw=(W-L-4)/(3+(o.row?1:0)),rh=54,y0=26;let b='',f=o.f||(v=>String(v));
    WD.concat(o.row?['any']:[]).forEach((n,j)=>{b+=T(L+cw*(j+.5),y0-9,n,{a:'middle',fs:13,w:600,fill:j===3?mute:ink})});
    C.forEach((q,i)=>{const fade=o.keepRow!=null&&o.keepRow!==i;b+=T(L-8,y0+rh*(i+.5)+4,PH[i],{a:'end',fs:S?11.5:13,w:600,fill:fade?mute:ink});
      q.forEach((v,j)=>{const off=fade||o.keepCol!=null&&o.keepCol!==j,on=o.hl&&o.hl.some(h=>h[0]===i&&h[1]===j);b+=R(L+cw*j+2,y0+rh*i+2,cw-4,rh-4,off?'var(--soft)':truth,off?.6:v/200*.42,on?gold:'')+T(L+cw*(j+.5),y0+rh*(i+.5)+5,f(v),{a:'middle',fs:15,w:off?400:600,fill:off?mute:ink})});
      if(o.row)b+=R(L+cw*3+2,y0+rh*i+2,cw-4,rh-4,'none',1,o.rowOn?gold:line)+T(L+cw*3.5,y0+rh*(i+.5)+5,o.rowOn?f(400):'',{a:'middle',fs:15,w:600})});
    let H=y0+rh*2+4;if(o.col){b+=T(L-8,H+rh/2+2,'any',{a:'end',fs:13,w:600,fill:mute});[300,200,300].forEach((v,j)=>{b+=R(L+cw*j+2,H,cw-4,rh-4,'none',1,o.colOn?gold:line)+T(L+cw*(j+.5),H+rh/2+3,o.colOn?f(v):'',{a:'middle',fs:15,w:600})});H+=rh}
    el.innerHTML=MWD.svg(W,H+4,b,'Table of phrases against next words')}
  const e8=v=>v/100+'/8';
  add('jo','sx-jo',4,i=>{table($('pz-jof'),i===0?{row:1,col:1}:{f:e8,row:1,col:1,colOn:i>=2,rowOn:i>=3,hl:i===1?[[0,2]]:i===2?[[0,2],[1,2]]:[]});
    $('pz-jon').innerHTML=['Counts out of 800.','Joint probabilities: the six add up to 8/8 = 1.','Down each column: the probability of the word, whatever the phrase.','Along each row: the probability of the phrase, whatever the word.'][i]},'Joint and marginal');
  add('co','sx-co',4,i=>{table($('pz-cof'),i===0?{}:i===3?{keepCol:2,hl:[[0,2]]}:{keepRow:0,hl:i===2?[[0,2]]:[]});
    $('pz-con').innerHTML=['800 moments.','Given the phrase "cat dog cat": 400 moments are left.','p(sat | "cat dog cat") = 200 ÷ 400 = <b>1/2</b>','p("cat dog cat" | sat) = 200 ÷ 300 = <b>2/3</b>'][i]},'Conditional probability');

  // 7 dog does not care, cat and sat do
  fixed('pz-inf',(el,w)=>{el.innerHTML=MWD.bars({width:w,names:['cat','dog','sat'],series:[{name:'after "cat dog cat"',values:[.25,.25,.5],color:truth},{name:'after "dog"',values:[.5,.25,.25],color:gold},{name:'overall',values:[.375,.25,.375],color:mute}],digits:3,max:.58,hl:1,label:'The probability of each word after either phrase and overall'})});

  // 8 the square
  add('by','sx-by',6,i=>{const el=$('pz-byf'),W=RD.width(el),s=Math.min(W-96,270),x0=(W-s)/2+18,y0=30,a=i===5?.1:.5,sw=s*a,cond=i===3||i===4,X=x0,Y=y0+s;let b='';
    const op=cond?.07:.16;b+=R(X,y0,sw,s,sleepy,op)+R(X+sw,y0,s-sw,s,playful,op);
    if(i>=1){b+=R(X,Y-s*.75,sw,s*.75,sleepy,.55)+R(X+sw,Y-s*.25,s-sw,s*.25,playful,.55)}
    b+=R(X,y0,s,s,'none',1,line)+Ln(X+sw,y0,X+sw,Y,'var(--card)',3);
    b+=T(X+(i===5?0:sw/2),y0-10,'sleepy '+(i===5?'0.1':'1/2'),{a:'middle',fs:13,w:600,fill:sleepy})+T(X+sw+(s-sw)/2,y0-10,'playful '+(i===5?'0.9':'1/2'),{a:'middle',fs:13,w:600,fill:playful});
    if(i>=1)b+=T(X-6,Y-s*.75+4,'3/4',{a:'end',fs:12.5})+T(X+s+6,Y-s*.25+4,'1/4',{fs:12.5})+halo(T(X+sw+(s-sw)/2,Y-s*.25-9,'not sat',{a:'middle',fs:12,fill:mute}));
    if(i>=1&&i<5)b+=halo(T(X+sw/2,Y-s*.375-(i>=2?8:-4),'sat',{a:'middle',fs:13,w:600}))+halo(T(X+sw+(s-sw)/2,Y-s*.125-(i>=2?6:-4),'sat',{a:'middle',fs:13,w:600}));
    if(i>=2&&i<5)b+=halo(T(X+sw/2,Y-s*.375+12,'3/8',{a:'middle',fs:16,w:700}))+halo(T(X+sw+(s-sw)/2,Y-s*.125+13,'1/8',{a:'middle',fs:16,w:700}));
    if(i===5)b+=halo(T(X+sw+8,Y-s*.5,'0.075',{fs:13,w:700,fill:sleepy}))+halo(T(X+sw+(s-sw)/2,Y-s*.125+5,'sat: 0.225',{a:'middle',fs:14,w:700}));
    if(i>=3)b+='<path d="M'+X+' '+(Y-s*.75)+'H'+(X+sw)+'V'+(Y-s*.25)+'H'+(X+s)+'V'+Y+'H'+X+'Z" fill="none" stroke="'+gold+'" stroke-width="3"/>';
    el.innerHTML=MWD.svg(W,Y+10,b,'Unit square of mood against sat');
    $('pz-byn').innerHTML=['Before a word: sleepy and playful, 1/2 each.','How often sat comes: 3/4 when sleepy, 1/4 when playful.','Areas: 3/8 and 1/8.','You heard sat, so only the outlined part is left: 1/2.','Sleepy has 3/8 of the 1/2: <b>3/4</b>.','Sleepy has 0.075 of the 0.3: <b>1/4</b>.'][i]},'Bayes\' rule');

  // histograms with a density on top. o: {bars:[[from, to, height]], f, xr, yr, xt, yt, xl, yl, fill, over}
  function hist(el,o){const W=RD.width(el),H=o.h||Math.min(290,Math.max(220,W*.6)),L=o.yl?46:14,pw=W-L-10,ph=H-(o.xl?50:28),y0=10,X=v=>L+(v-o.xr[0])/(o.xr[1]-o.xr[0])*pw,Y=v=>y0+ph-v/o.yr*ph;let b='';
    for(const v of o.yt||[])b+=Ln(L,Y(v),L+pw,Y(v),line,1)+T(L-6,Y(v)+4,F(v),{a:'end',fs:11,fill:mute});
    for(const[a,c,h,col,op]of o.bars||[])b+='<rect x="'+(X(a)+.5).toFixed(1)+'" y="'+Y(h).toFixed(1)+'" width="'+Math.max(1,X(c)-X(a)-1).toFixed(1)+'" height="'+(y0+ph-Y(h)).toFixed(1)+'" fill="'+(col||truth)+'" fill-opacity="'+(op||.45)+'"/>';
    const path=(a,c)=>{let p='';for(let k=0;k<=160;k++){const x=a+(c-a)*k/160;p+=(k?'L':'M')+X(x).toFixed(1)+' '+Y(o.f(x)).toFixed(1)}return p};
    for(const[a,c,op]of o.area||[])b+='<path d="'+path(a,c)+'L'+X(c).toFixed(1)+' '+(y0+ph)+'L'+X(a).toFixed(1)+' '+(y0+ph)+'Z" fill="'+gold+'" fill-opacity="'+op+'"/>';
    for(const[a,c,h]of o.strips||[])b+=R(X(a),Y(h),X(c)-X(a),y0+ph-Y(h),gold,.45,gold);
    if(o.f&&o.curve!==false)b+='<path d="'+path(o.xr[0],o.xr[1])+'" fill="none" stroke="'+(o.cc||ink)+'" stroke-width="2.2"/>';
    b+=Ln(L,y0+ph,L+pw,y0+ph,mute,1.2);for(const v of o.xt)b+=Ln(X(v),y0+ph,X(v),y0+ph+4,mute)+T(X(v),y0+ph+16,o.xf?o.xf(v):F(v),{a:'middle',fs:11,fill:mute});
    if(o.xl)b+=T(L+pw/2,y0+ph+34,o.xl,{a:'middle',fs:12,fill:mute});if(o.yl)b+=T(11,y0+ph/2,o.yl,{a:'middle',fs:12,fill:mute,rot:-90});
    b+=(o.over?o.over(X,Y,y0+ph):'');el.innerHTML=MWD.svg(W,H,b,o.label)}
  const nd=(m,s)=>x=>Math.exp(-(x-m)*(x-m)/(2*s*s))/(s*Math.sqrt(2*Math.PI)),f0=nd(0,.02);

  // 9 bars, curve, strips
  add('di','sx-de',5,i=>{const el=$('pz-dif'),bars=PZ.start.map((c,k)=>[-.08+k*.01,-.07+k*.01,c/64000/.01,truth,i===0?(k===9?.85:.4):.22]),mids=[0,1,2,3,4].map(k=>.011+k*.002),st=mids.map(m=>[m-.001,m+.001,f0(m)]);
    if(i<3)hist(el,{bars,f:f0,curve:i>=1,xr:[-.08,.08],yr:22,xt:[-.06,-.04,-.02,0,.02,.04,.06],yt:[0,5,10,15,20],xl:'starting number',yl:'height (density)',area:i===2?[[.01,.02,.6]]:[],label:'Bars of the 64,000 starting numbers'+(i?' with their density':''),
      over:(X,Y)=>i===0?halo(T(X(.022),Y(14.7),'9,421 of 64,000',{fs:12.5,w:600}))+halo(T(X(.022),Y(14.7)+16,'height 14.7',{fs:12.5})):i===1?halo(T(X(0)+12,Y(19.95)+1,'19.95 at 0',{fs:12.5,w:600})):halo(T(X(.022),Y(14),'what area?',{fs:13,w:600}))});
    else hist(el,{bars:[],f:f0,xr:[.006,.024],yr:22,xt:[.01,.012,.014,.016,.018,.02],yt:[0,5,10,15,20],xl:'starting number (zoomed in)',yl:'height (density)',strips:st,label:'Five strips under the density between 0.01 and 0.02',
      over:(X,Y,y)=>st.map((q,k)=>halo(T(X(mids[k]),Y(q[2])-9,F(q[2],el.clientWidth<430?1:2),{a:'middle',fs:11.5,w:600}))+(i===4&&el.clientWidth>=430?halo(T(X(mids[k]),y-10,F(q[2]*.002,4).replace(/^0/,''),{a:'middle',fs:11.5,w:600})):'')).join('')});
    $('pz-din').innerHTML=['Area of the dark bar: 0.01 × 14.7 = 0.147.','The curve is the density; the area under all of it is 1.','The gold area is the probability of a number between 0.01 and 0.02.','Each strip: height in its middle × 0.002.','.0343 + .0323 + .0301 + .0278 + .0254 = <b>0.1499</b>'][i]},'Density and strips');

  // 10 the normal curve in units of sd
  fixed('pz-nof',(el,w)=>hist(el,{bars:[],f:nd(0,1),xr:[-3.6,3.6],yr:.46,xt:[-3,-2,-1,0,1,2,3],xf:v=>v===0?'mean':(v>0?'+':'−')+Math.abs(v)+(w<430?'':' sd'),area:[[-3,3,.18],[-2,2,.28],[-1,1,.4]],h:Math.min(320,Math.max(260,w*.62))+(0),xl:w<430?'starting numbers: 1 sd is 0.02':'for the starting numbers: −0.06, −0.04, −0.02, 0, 0.02, 0.04, 0.06',label:'The normal density with one, two and three standard deviations shaded',
    over:(X,Y)=>[[1,.2,'0.683'],[2,.035,'0.954'],[3,.0022,'0.997']].map(([k,h,s],j)=>{const y=[Y(.2),Y(.105),Y(.045)][j];return MWD.arrow(X(0)-26,y,X(-k)+1,y,ink,1.4)+MWD.arrow(X(0)+26,y,X(k)-1,y,ink,1.4)+halo(T(X(0),y+5,s,{a:'middle',fs:14,w:700}))}).join('')+'<circle cx="'+X(1).toFixed(1)+'" cy="'+Y(nd(0,1)(1)).toFixed(1)+'" r="4.5" fill="'+gold+'" stroke="'+ink+'" stroke-width="1.2"/>'+halo(T(X(1)+9,Y(nd(0,1)(1))-3,w<430?'0.607 of top':'0.607 of the top',{fs:12.5,w:600}))}));

  // 11 averages of 1, 2, 4, 30 losses: exact probabilities as areas
  add('av','sx-av',4,i=>{const k=[1,2,4,30][i],a=PZ.avg[k],g=1/k,H=a.p.map(p=>p/g),f=nd(MU,a.sd),top=Math.max(...H,f(MU))*1.12;
    hist($('pz-avf'),{bars:a.x.map((x,j)=>[x-g/2,x+g/2,H[j],gold,.55]),f,xr:[-.3,3.2],yr:top,xt:[0,.5,1,1.5,2,2.5,3],xl:'average loss',label:'The distribution of the average loss of '+k+' moments',over:(X,Y,y)=>Ln(X(MU),14,X(MU),y,ink,1.3,1)});
    $('pz-avn').innerHTML='<b>'+k+(k===1?' moment':' moments')+':</b> mean 1.658, standard deviation <b>'+F(a.sd,3)+'</b>'},'Average of several losses');

  // 11 the losses are not normal
  fixed('pz-lof',(el,w)=>hist(el,{bars:PZ.losses.map((v,j)=>[j*.5,j*.5+.5,v/.5,truth,.5]).filter(b=>b[1]<=14),f:nd(PZ.lossMean,PZ.lossSd),xr:[-5,14],yr:.31,xt:[-4,-2,0,2,4,6,8,10,12,14],yt:[0,.1,.2,.3],xl:'loss of one word',yl:'height (density)',label:'Losses of the grown model against a normal',over:(X,Y)=>(w<430?'':halo(T(X(-4.8),Y(.075),'no loss is ever here',{fs:12,w:600})))+halo(T(X(13.9),Y(.034),'beyond 3 sd',{a:'end',fs:12,w:600}))+Ln(X(10.08),Y(.024),X(10.08),Y(0),ink,1.6,1)}));

  // A2 two clouds
  if($('pz-clf'))clouds.push(()=>{const el=$('pz-clf'),w=RD.width(el);const S=w<430,s=Math.min(230,(w-(S?30:44))/2-24),one=(x0,d,xr,yr,ttl,xl,c,xt,yt)=>{const X=v=>x0+(v-xr[0])/(xr[1]-xr[0])*s,Y=v=>28+s-(v-yr[0])/(yr[1]-yr[0])*s;let b=R(x0,28,s,s,'none',1,line)+T(x0+s/2,16,ttl,{a:'middle',fs:S?11.5:13,w:600});
      for(let i=0;i<d.length;i+=2)if(d[i]>=xr[0]&&d[i]<=xr[1]&&d[i+1]>=yr[0]&&d[i+1]<=yr[1])b+='<circle cx="'+X(d[i]).toFixed(1)+'" cy="'+Y(d[i+1]).toFixed(1)+'" r="'+(S?1.4:1.9)+'" fill="'+c+'" fill-opacity=".5"/>';
      xt.forEach(v=>{b+=T(X(v),28+s+14,F(v),{a:'middle',fs:10.5,fill:mute})});yt.forEach(v=>{b+=T(x0-4,Y(v)+4,F(v),{a:'end',fs:10.5,fill:mute})});return b+T(x0+s/2,28+s+31,xl,{a:'middle',fs:11.5,fill:mute})};
    const a=Math.max(30,(w-2*s-(S?26:38))/2),g=a+s+(S?26:38);el.innerHTML=MWD.svg(w,s+66,one(a,PZ.round.map(v=>v/1000),[-.07,.07],[-.07,.07],'independent',S?'first (up: second)':'first number (up: second)',truth,[-.05,0,.05],[-.05,0,.05])+one(g,PZ.lean,[-9,11],[-9,11],'leaning together',S?'cat (up: dog)':'score of cat (up: dog)',model,[-5,0,5],[-5,0,5]),'A round cloud and a leaning one')});

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};
  RD.onRender(redraw);RD.onResize(redraw);
  if($("pz-clf")){const cl=()=>clouds.forEach(g=>g());RD.onAdv(cl);RD.onAdvResize(cl)}
})();
