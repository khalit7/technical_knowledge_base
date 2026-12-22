// The Reading tab's figures of lesson 13. Curves and bars come from the course's shared drawings (MWD, src/world/world_draw.js), data from 22_js_ml_data.js (compute.py).
// The likelihood bars, the sideways bells and the reliability diagram are drawn here. Colours: model blue, truth and targets green, slopes and errors orange, rivals purple.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.ML)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:13});
  const anims=[],stat=[],WD=['cat','dog','sat'],P=[.25,.25,.5],Q=MW.softmax([2,1,0]),ln=Math.log;
  const model='var(--c1)',truth='var(--c3)',err='var(--c2)',rival='var(--c4)',gold='var(--mw-p5)',ink='var(--ink)',mute='var(--mute)',line='var(--line)';
  const add=(k,list,n,draw,label)=>{if($('ml-'+k+'c'))anims.push(RD.anim({card:'ml-'+k+'c',ctl:'ml-'+k+'k',list,n,draw,label,ms:5600}))};
  const R=(x,y,w,h,c,op)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="3" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,c,r)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+(r||5)+'" fill="'+c+'" stroke="var(--card)" stroke-width="2"/>',halo=s=>'<g class="hl">'+s+'</g>';

  // 1 the product, factor by factor, on a log axis
  const came=[0,1,2,2],prod=q=>came.map((w,i)=>came.slice(0,i+1).reduce((a,k)=>a*q[k],1)),A=prod(Q),B=prod(P);window.ML_PROD=[A,B];
  add('lk','sx-lk',4,i=>{const el=$('ml-lkf'),W=RD.width(el),L=6,pw=W-70,X=v=>L+pw*(1+Math.log10(v)/3),top=46;let b='';
    came.forEach((w,k)=>{const cw=Math.min(66,(W-12)/4-6),x=L+k*(cw+6);b+='<rect x="'+x+'" y="2" width="'+cw+'" height="26" rx="7" fill="'+(k<=i?truth:'var(--soft)')+'" fill-opacity="'+(k<=i?.22:1)+'" stroke="'+(k===i?truth:line)+'" stroke-width="'+(k===i?2:1)+'"/>'+T(x+cw/2,20,k<=i?WD[w]:'?',{a:'middle',fs:13,w:600,fill:k<=i?ink:mute})});
    const H=top+134;[1,.1,.01,.001].forEach(v=>{b+=Ln(X(v),top,X(v),H,line,1)+T(X(v),H+15,String(v),{a:v===.001?'start':'middle',fs:11,fill:mute})});
    [['lesson 0\'s model',A,Q,model],['states the true habit',B,P,truth]].forEach(([n,p,q,c],k)=>{const y=top+8+k*64;b+=halo(T(L+3,y+11,n+': '+came.slice(0,i+1).map(w=>F(q[w],q===P?2:3)).join(' × '),{fs:12.5,w:600}))+R(X(.001),y+18,X(p[i])-X(.001),22,c,.85)+halo(T(X(p[i])+6,y+34,F(p[i],i===3?(k?4:5):i===2?4:3),{fs:13,w:700}))});
    el.innerHTML=MWD.svg(W,H+20,b,'The products of the probabilities both models gave to the first '+(i+1)+' words');
    const r=A[i]/B[i];$('ml-lkn').innerHTML='The first '+(i?(i+1)+' words':'word')+': '+(r>1?'lesson 0\'s model is ahead, '+F(r,1)+' to 1':'the honest model is ahead, '+F(1/r,1)+' to 1')},'Words that came');

  // 2 the hill and the valley
  const like=s=>((1-s)/2)**2*s*s,loss=s=>-(.5*ln((1-s)/2)+.5*ln(s)),SS=[.2,.5,.8];
  add('kn','sx-kn',3,i=>{const s=SS[i],w=RD.width($('ml-knf')),t=[0,.2,.4,.5,.6,.8,1],h=Math.min(170,Math.max(140,w*.32));
    $('ml-knf').innerHTML=MWD.plot({width:w,height:h,xr:[0,1],yr:[0,.018],yTicks:[0,.005,.01,.015],xTicks:t,yLabel:'likelihood',fns:[{f:like,color:truth}],vlines:[{x:s,color:mute}],points:[{x:s,y:like(s),color:ink}],label:'Likelihood of the four words against the probability of sat'});
    const pad=Math.round(MWD.textWidth('0.005',11)-MWD.textWidth('2.5',11));$('ml-kng').style.paddingLeft=pad+'px'; // both plots start at the same place
    $('ml-kng').innerHTML=MWD.plot({width:w-pad,height:h,xr:[0,1],yr:[.8,2.6],yTicks:[1,1.5,2,2.5],xTicks:t,xLabel:'s, the probability of sat',yLabel:'average loss',fns:[{f:x=>x<=0||x>=1?NaN:loss(x),color:model}],vlines:[{x:s,color:mute}],points:[{x:s,y:loss(s),color:ink}],label:'Average minus ln against the probability of sat'});
    $('ml-knn').innerHTML='<i>s</i> = '+s+': likelihood '+F(like(s),4)+', loss '+F(loss(s),3)},'Models');

  // 3 descent to the counts
  const DS=[0,1,2,5,10];
  add('co','sx-co',5,i=>{const k=DS[i],q=ML.descent[k],el=$('ml-cof');el.innerHTML=MWD.bars({width:RD.width(el),names:WD,series:[{name:'model',values:q,color:model},{name:'counted',values:P,color:truth}],digits:3,max:.72,label:'Model against counted fractions after '+k+' updates'});
    $('ml-con').innerHTML=(k?k+(k===1?' update':' updates'):'Start')+': loss '+F(ML.loss[k],3)+'. Slopes '+q.map((v,j)=>{const d=v-P[j];return Math.abs(d)<5e-4?'0':d.toFixed(3).replace('-','−')}).join(', ')},'Updates');

  // 4 a proper loss and an improper one
  add('ho','sx-ho',4,i=>{const el=$('ml-hof'),w=RD.width(el),lin=s=>.75-s/4,on=i<2?[i?1:.5,lin(i?1:.5),rival]:[i===2?.5:.6,loss(i===2?.5:.6),model];
    el.innerHTML=MWD.plot({width:w,height:Math.min(320,Math.max(250,w*.62)),xr:[0,1],yr:[.4,2.2],yTicks:[.5,1,1.5,2],xTicks:[0,.25,.5,.75,1],xLabel:'s, the probability the model gives to sat',yLabel:'average loss over the habit',fns:[{f:x=>x<=0||x>=1?NaN:loss(x),color:model,name:'minus ln'},{f:lin,color:rival,name:'1 minus the probability'}],vlines:[{x:.5,color:truth,label:'the truth: 0.5'}],points:[{x:on[0],y:on[1],color:on[2]}],label:'Average of both losses against the probability of sat'});
    $('ml-hon2').innerHTML=['1 minus the probability: 0.625 at the truth, still falling','1 minus the probability: lowest at <i>s</i> = 1, with 0.5','Minus ln: lowest at the truth, with 1.040','Minus ln: at <i>s</i> = 0.6 already '+F(loss(.6),3)][i]},'Lies');

  // 5 sideways bells
  const XS=[1,2,3],YS=[2,3,7],WS=[null,1,2,29/14],nd=e=>Math.exp(-e*e/2)/Math.sqrt(2*Math.PI);
  add('no','sx-no',4,i=>{const el=$('ml-nof'),W=RD.width(el),H=Math.min(390,Math.max(320,W*.7)),x0=42,y0=12,pw=W-x0-10,ph=H-y0-44,X=v=>x0+v/3.9*pw,Y=v=>y0+ph-(v+2.5)/12.2*ph,w=WS[i];let b='';
    for(let v=-2;v<=8;v+=2)b+=Ln(x0,Y(v),x0+pw,Y(v),line,1)+T(x0-7,Y(v)+4,F(v),{a:'end',fs:11,fill:mute});b+=Ln(x0,Y(0),x0+pw,Y(0),mute,1.2);XS.forEach(v=>{b+=T(X(v),y0+ph+16,v,{a:'middle',fs:11,fill:mute})});
    b+=T(x0+pw/2,y0+ph+34,'words in the phrase',{a:'middle',fs:12,fill:mute})+T(12,y0+ph/2,'seconds',{a:'middle',fs:12,fill:mute,rot:-90});let sq=0;
    if(w){XS.forEach((x,k)=>{const m=w*x,wd=.72/3.9*pw/.4;let p='M'+X(x).toFixed(1)+' '+Y(m-3.2).toFixed(1);for(let e=-3.2;e<=3.21;e+=.1)p+='L'+(X(x)+nd(e)*wd).toFixed(1)+' '+Y(m+e).toFixed(1);b+='<path d="'+p+'Z" fill="'+gold+'" fill-opacity=".3" stroke="'+gold+'" stroke-width="1.2"/>'});b+=Ln(X(0),Y(0),X(3.8),Y(3.8*w),model,2.4);
      XS.forEach((x,k)=>{const e=YS[k]-w*x;sq+=e*e;if(Math.abs(e)>.03)b+=Ln(X(x),Y(w*x),X(x),Y(YS[k]),err,3);b+=dot(X(x),Y(w*x),model,3.5)+halo(T(X(x)+(e>.03?-9:11),Y(YS[k]-e/2)+(Math.abs(e)<.1?20:4),Math.abs(e)<1e-9?'0':F(e,i===3?2:0),{a:e>.03?'end':'start',fs:12.5,w:700,fill:err}))})}
    XS.forEach((x,k)=>{b+=dot(X(x),Y(YS[k]),truth,6);if(!w)b+=halo(T(X(x)+11,Y(YS[k])+4,YS[k]+' s',{fs:12.5,w:600}))});
    el.innerHTML=MWD.svg(W,H,b,w?'Predictions with weight '+F(w,3)+', a bell around each and the errors':'Three measured times');
    window.ML_SQ=sq;$('ml-non').innerHTML=w?'<i>w</i> = '+F(w,i===3?3:0)+': ½ × '+F(sq,i===3?3:0)+' + 2.757 = '+F(sq/2+1.5*ln(2*Math.PI),3):'Phrases of 1, 2 and 3 words took 2, 3 and 7 seconds.'},'Weights');

  // 6 squared error through a sigmoid
  const sg=z=>1/(1+Math.exp(-z));
  if($('ml-slf'))stat.push(()=>{const el=$('ml-slf'),w=RD.width(el),q=sg(-5);el.innerHTML=MWD.plot({width:w,height:Math.min(330,Math.max(260,w*.62)),xr:[-7,5],yr:[-.3,7],yTicks:[0,1,2,3,4,5,6,7],xTicks:[-6,-5,-4,-2,0,2,4],xLabel:'z, the score of yes (the answer is yes)',yLabel:'loss',fns:[{f:z=>-ln(sg(z)),color:model,name:'minus ln q'},{f:z=>(1-sg(z))**2,color:rival,name:'squared error'}],
    tangents:[{x:-5,y:-ln(q),slope:q-1,span:2.4,color:err,label:'slope −0.993'},{x:-5,y:(1-q)**2,slope:2*(q-1)*q*(1-q),span:2.4,color:err,label:'slope −0.013'}],points:[{x:-5,y:-ln(q),color:model},{x:-5,y:(1-q)**2,color:rival}],label:'Both losses against the score, with their slopes at minus 5'})});

  // 7 likelihood, prior and their sum
  const D=(w,k)=>k*(62-58*w+14*w*w)/2,PR=w=>w*w/2;
  add('pr','sx-pr',4,i=>{const el=$('ml-prf'),w=RD.width(el),k=i===3?10:1,m=[29/14,0,29/15,290/141][i],fn=[],pt=[];
    if(i!==1)fn.push({f:x=>D(x,k),color:model,name:i===3?'data, ten times':'data'}),pt.push({x:29/14,y:D(29/14,k),color:model});
    if(i>=1)fn.push({f:PR,color:rival,name:'prior'}),pt.push({x:0,y:0,color:rival});
    if(i>=2)fn.push({f:x=>D(x,k)+PR(x),color:ink,name:'sum'}),pt.push({x:m,y:D(m,k)+PR(m),color:ink});
    el.innerHTML=MWD.plot({width:w,height:Math.min(320,Math.max(250,w*.6)),xr:[-1,4],yr:i===3?[0,60]:[0,16],xTicks:[-1,0,1,2,3,4],xLabel:'w',yLabel:'minus ln (no constants)',legend:true,fns:fn,points:pt,label:'Minus ln of the likelihood and the prior against the weight'});
    $('ml-prn').innerHTML=['The data alone: 29 ÷ 14 = 2.071','The prior alone: 0','Both: 29 ÷ 15 = 1.933','Ten times the data: 290 ÷ 141 = 2.057'][i]},'Data and prior');

  // 8 the reliability diagram
  function rel(el,g,i){const W=RD.width(el),s=Math.min(W-64,360),x0=(W-s)/2+16,y0=8,X=v=>x0+v*s,Y=v=>y0+s-v*s;let b='';
    [0,.2,.4,.6,.8,1].forEach(v=>{b+=Ln(x0,Y(v),x0+s,Y(v),line,1)+T(x0-7,Y(v)+4,F(v),{a:'end',fs:11,fill:mute})+T(X(v),y0+s+16,F(v),{a:'middle',fs:11,fill:mute})});
    b+=Ln(X(0),Y(0),X(1),Y(1),truth,2,1)+T(x0+s/2,y0+s+34,'claimed for the favourite word',{a:'middle',fs:12,fill:mute})+T(x0-36,y0+s/2,'how often it came',{a:'middle',fs:12,fill:mute,rot:-90});
    if(g){g.forEach(v=>{if(i===1)b+=Ln(X(v[1]),Y(v[1]),X(v[1]),Y(v[2]),err,3)});b+='<path d="'+g.map((v,k)=>(k?'L':'M')+X(v[1]).toFixed(1)+' '+Y(v[2]).toFixed(1)).join('')+'" fill="none" stroke="'+model+'" stroke-width="2"/>';g.forEach(v=>{b+=dot(X(v[1]),Y(v[2]),model,5.5)});
      if(i===1)b+=halo(T(X(.851)+10,Y(.629)+15,'0.629',{fs:12.5,w:700}))}
    else b+=halo(T(X(.52),Y(.72),'too modest',{a:'end',fs:13,w:600,fill:mute})+T(X(.55),Y(.3),'claims too much',{fs:13,w:600,fill:mute}));
    el.innerHTML=MWD.svg(W,y0+s+42,b,'Reliability diagram')}
  add('ca','sx-ca',4,i=>{const el=$('ml-caf');
    if(i===2){const w=RD.width(el);el.innerHTML=MWD.plot({width:w,height:Math.min(330,Math.max(260,w*.62)),xr:[.75,2.05],yr:[2.9,3.7],yTicks:[3,3.2,3.4,3.6],xTicks:[.8,1,1.2,1.4,1.6,1.8,2],xLabel:'T, dividing the spoiled scores',yLabel:'average loss, other half',lines:[{pts:ML.curve,color:model,dots:true}],points:[{x:ML.T,y:ML.curve.find(c=>c[0]===ML.T)[1],color:ink,label:'T = 1.446'}],label:'Average loss of the fitting half against the temperature'})}
    else rel(el,[null,ML.over,0,ML.fixed][i],i);
    $('ml-can').innerHTML=['On the diagonal: honest','Spoiled: claims 0.529, right 0.362, loss 3.199','Lowest at <i>T</i> = 1.446, loss 2.956 on these stories','Repaired: claims 0.356, right 0.362, loss 2.944'][i];
    $('ml-cap').innerHTML=['The dashed line is honesty: claimed equals true.','Each dot is one group of words. The orange bars are the distances to the diagonal.','1,100 stories, 222,064 words. The dots are the temperatures that were tried; the black one is the fit.','The same groups for the 1,099 stories that had no part in choosing <i>T</i>.'][i]},'Repair');

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};
  RD.onRender(redraw);RD.onResize(redraw);
})();
