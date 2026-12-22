// The Reading tab's figures of lesson 14. Curves come from the course's shared drawings (MWD, src/world/world_draw.js), data from 22_js_xe_data.js (compute.py).
// The question tree, the area blocks, the split loss and the ranked bars are drawn here. Colours: model blue, truth green, the mistake orange, rivals purple.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.XE)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:14});
  const anims=[],stat=[],WD=['cat','dog','sat'],P=[.25,.25,.5],D=[.5,.25,.25],Q=MW.softmax([2,1,0]),ln=Math.log,l2=v=>-Math.log2(v);
  const model='var(--c1)',truth='var(--c3)',err='var(--c2)',rival='var(--c4)',ink='var(--ink)',mute='var(--mute)',line='var(--line)';
  const add=(k,n,draw,label)=>{if($('xe-'+k+'c'))anims.push(RD.anim({card:'xe-'+k+'c',ctl:'xe-'+k+'k',list:'sx-x-'+k,n,draw,label,ms:5600}))};
  const R=(x,y,w,h,c,op,s)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="3" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(s?' stroke="'+s+'" stroke-width="1.5"':'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const halo=s=>'<g class="hl">'+s+'</g>';

  // 1 surprise against probability
  const SU=[[1,'certain: 0 bits',mute],[.5,'sat, by the habit: 1 bit',truth],[.25,'cat, dog, by the habit: 2 bits',truth],[Q[2],'sat, by the model: 3.473 bits',model]];
  add('su',4,i=>{const el=$('xe-suf'),w=RD.width(el),s=SU[i];el.innerHTML=MWD.plot({width:w,height:Math.min(330,Math.max(250,w*.66)),xr:[0,1.04],yr:[0,4.4],xTicks:[0,.25,.5,.75,1],yTicks:[0,1,2,3,4],xLabel:'probability the word had',yLabel:'surprise, bits',fns:[{f:x=>x<.03||x>1?NaN:l2(x),color:ink}],
      points:SU.slice(0,i+1).map((v,k)=>({x:v[0],y:Math.max(0,l2(v[0])),color:v[2]})),vlines:[{x:s[0],color:mute}],label:'Surprise in bits against probability'});
    $('xe-sun').innerHTML=s[1]},'Words');

  // 2 the question tree
  const TR=[['sat','cat','dog'],['cat','dog','sat']],PR={cat:.25,dog:.25,sat:.5};
  add('en',4,i=>{const el=$('xe-enf'),W=RD.width(el),bad=i===3,o=TR[bad?1:0],deep=i!==0,xs=[W*.2,W*.5,W*.82],H=258;let b='';
    const node=(x,y,s)=>{const w=MWD.textWidth(s,13)+22;return R(x-w/2,y-14,w,28,'var(--soft)',1,mute)+T(x,y+5,s,{a:'middle',fs:13,w:600})};
    const x1=W*.42,x2=(xs[1]+xs[2])/2,y1=22,y2=94,ya=112,yb=176;
    const leaf=(x,y,w,n)=>{const c=PR[w]*16,on=i>=2;return R(x-34,y,68,28,truth,.22,truth)+T(x,y+19,w,{a:'middle',fs:14,w:700})+T(x,y+46,w==='sat'?'comes 1/2':'comes 1/4',{a:'middle',fs:12,fill:mute})+T(x,y+63,on?c+' × '+n+' = '+c*n:n+(n>1?' questions':' question'),{a:'middle',fs:12.5,w:600})};
    b+=Ln(x1,y1+14,xs[0],ya,truth,2)+Ln(x1,y1+14,x2,y2-14,mute,2)+halo(T((x1+xs[0])/2-8,(y1+ya)/2,'yes',{a:'end',fs:12,fill:mute})+T((x1+x2)/2+8,(y1+y2)/2-2,'no',{fs:12,fill:mute}));
    b+=node(x1,y1,'Is it '+o[0]+'?')+leaf(xs[0],ya,o[0],1);
    if(deep){b+=Ln(x2,y2+14,xs[1],yb,truth,2)+Ln(x2,y2+14,xs[2],yb,truth,2)+halo(T((x2+xs[1])/2-8,(y2+yb)/2+10,'yes',{a:'end',fs:12,fill:mute})+T((x2+xs[2])/2+8,(y2+yb)/2+10,'no',{fs:12,fill:mute}))+node(x2,y2,'Is it '+o[1]+'?')+leaf(xs[1],yb,o[1],2)+leaf(xs[2],yb,o[2],2)}
    else b+=R(x2-62,y2-14,124,28,'var(--soft)',1,line)+T(x2,y2+5,'cat or dog',{a:'middle',fs:13,fill:mute});
    el.innerHTML=MWD.svg(W,H,b,'A tree of yes or no questions, starting with '+o[0]);
    $('xe-enn').innerHTML=['Half of the time one question is enough','Every word can be reached in 1 or 2 questions','16 moments: 8 + 8 + 8 = 24 questions, 1.5 per word','16 moments: 4 + 8 + 16 = 28 questions, 1.75 per word'][i]},'Questions');
  if($('xe-hsf'))stat.push(()=>{const el=$('xe-hsf'),w=RD.width(el),h=s=>s<=0?1:s>=1?0:s*l2(s)+(1-s)*l2((1-s)/2);el.innerHTML=MWD.plot({width:w,height:Math.min(270,Math.max(220,w*.52)),xr:[0,1.02],yr:[0,1.8],xTicks:[0,.25,.5,.75,1],yTicks:[0,.5,1,1.5],xLabel:'s, the probability of sat',yLabel:'entropy, bits',fns:[{f:s=>s>1?NaN:h(s),color:truth}],points:[{x:1/3,y:h(1/3),color:mute,label:'even: 1.585'},{x:.5,y:1.5,color:truth},{x:.98,y:h(.98),color:mute}],label:'Entropy of a three-word habit against the probability of sat'})});

  // 3 how often times how surprised
  const CE=[[P,'the truth asks','Area 1.5 bits: the entropy',truth],[D,'you ask, believing "dog"','Area 1.75 bits: the cross-entropy',rival],[Q,'the model asks','Area 2.391 bits = 1.658 nats: the loss',model]];
  add('ce',3,i=>{const el=$('xe-cef'),W=RD.width(el),H=Math.min(330,Math.max(270,W*.7)),x0=40,y0=14,pw=W-x0-8,ph=H-y0-50,Y=v=>y0+ph-v/4*ph,c=CE[i];let b='',x=x0;
    for(let v=0;v<=4;v++)b+=Ln(x0,Y(v),x0+pw,Y(v),line,1)+T(x0-7,Y(v)+4,v,{a:'end',fs:11,fill:mute});
    P.forEach((p,k)=>{const w=p*pw,s=l2(c[0][k]);b+=R(x+1.5,Y(s),w-3,Y(0)-Y(s),c[3],.55,c[3])+(i?Ln(x+1.5,Y(l2(P[k])),x+w-1.5,Y(l2(P[k])),truth,2.5,1):'')+halo(T(x+w/2,Math.min(Y(s)+18,Y(0)-6),F(s,i===2?3:0),{a:'middle',fs:13,w:700}))+T(x+w/2,y0+ph+17,WD[k],{a:'middle',fs:13,w:600})+T(x+w/2,y0+ph+33,p===.5?'1/2':'1/4',{a:'middle',fs:12,fill:mute});x+=w});
    b+=T(12,y0+ph/2,'surprise, bits',{a:'middle',fs:12,fill:mute,rot:-90});
    if(i)b+=halo(T(x0+pw-6,y0+10,'dashed: the truth\'s own',{a:'end',fs:12,fill:truth,w:600}));
    el.innerHTML=MWD.svg(W,H,b,'Blocks as wide as each word is frequent and as high as its surprise: '+c[1]);
    $('xe-cen').innerHTML=c[2]},'Beliefs');

  // 4 floor and mistake
  const H0=1.5*ln(2),KT=P.map((p,k)=>p*ln(p/Q[k]));window.XE_KL=[H0,KT];
  const split=(el,rows)=>{const W=RD.width(el),lw=Math.max(...rows.map(r=>MWD.textWidth(r[0],13)))+12,pw=W-lw-52,S=v=>v/1.75*pw,rh=rows.length>2?38:58;let b='';
    rows.forEach((r,k)=>{const y=8+k*rh,h=rows.length>2?24:34,m=r[1];b+=T(lw-8,y+h/2+5,r[0],{a:'end',fs:13,w:600})+R(lw,y,S(H0),h,truth,.75)+(m>.002?R(lw+S(H0)+1.5,y,S(m),h,err,.9):'')+(rows.length<3?halo(T(lw+S(H0)/2,y+h/2+5,'floor 1.040',{a:'middle',fs:13,w:700})+(m>.3?T(lw+S(H0)+S(m)/2,y+h/2+5,F(m,3),{a:'middle',fs:13,w:700}):'')):'')+T(lw+S(H0+m)+6,y+h/2+5,F(H0+m,3),{fs:13,w:700})});
    el.innerHTML=MWD.svg(W,8+rows.length*rh,b,'Average losses split into floor and mistake')};
  add('kl',4,i=>{const el=$('xe-klf');
    if(i===0)split(el,[['honest',0]]);else if(i===1)split(el,[['honest',0],['model',KT[0]+KT[1]+KT[2]]]);
    else if(i===3)split(el,XE.descent.map((d,k)=>[[0,1,2,5,10][k]+(k===1?' update':' updates'),d[1]]));
    else{const W=RD.width(el),S=v=>v/1.11*(W-168),x0=104+S(.245),rows=WD.map((w,k)=>[w,KT[k]]).concat([['sum',KT[0]+KT[1]+KT[2]]]);let b='';rows.forEach((r,k)=>{const y=8+k*42+(k===3?8:0),v=r[1],w=S(Math.abs(v));b+=T(38,y+19,r[0],{a:'end',fs:13,w:600})+R(v<0?x0-w:x0,y,Math.max(w,1.5),28,v<0?truth:err,k===3?1:.7)+T(v<0?x0-w-6:x0+w+6,y+19,(v<0?'−':'+')+F(Math.abs(v),3),{a:v<0?'end':'start',fs:13,w:700})});b+=Ln(x0,2,x0,184,mute,1.4)+Ln(8,133,W-8,133,line,1);el.innerHTML=MWD.svg(W,188,b,'Weighted extra surprise per word, in nats')}
    $('xe-kln').innerHTML=['The honest model: 1.040, all of it floor','1.658 = 1.040 + 0.618','−0.245 + 0.005 + 0.857 = 0.618 (before rounding)','Ten updates: the mistake falls from 0.618 to 0.0001'][i];
    $('xe-klp').innerHTML=['Green: the toddler\'s entropy, in nats.','Green: the toddler\'s entropy. Orange: the KL divergence. In nats.','Each word\'s share of the KL divergence, in nats. Green, to the left: the model does better than the honest one. Orange, to the right: worse.','Average loss after 0, 1, 2, 5 and 10 updates with a step size of 1. Green: the toddler\'s entropy. Orange: the KL divergence.'][i]},'Loss');
  const lnw=$('xe-lnw');if(lnw){const g=()=>{if(!lnw.open)return;const el=$('xe-lnf'),w=Math.min(460,RD.width(el));el.innerHTML=MWD.plot({width:w,height:240,xr:[0,3],yr:[-2.2,2],xTicks:[0,1,2,3],yTicks:[-2,-1,0,1,2],xLabel:'x = q ÷ p',yLabel:'',legend:true,fns:[{f:x=>x-1,color:err,name:'x − 1'},{f:x=>x<=.05?NaN:ln(x),color:model,name:'ln x'}],points:P.map((p,k)=>({x:Q[k]/p,y:ln(Q[k]/p),color:model})),label:'ln x lies below x minus 1 and touches it at 1'})};lnw.addEventListener('toggle',g);stat.push(g)}

  // 5 two hills, one bell
  const nd=(x,m,s)=>Math.exp(-(x-m)*(x-m)/(2*s*s))/(s*Math.sqrt(2*Math.PI)),mix=x=>.5*nd(x,-2,.6)+.5*nd(x,2,.6);
  add('di',3,i=>{const el=$('xe-dif'),w=RD.width(el),f=i===1?XE.fwd:XE.rev,fn=[{f:mix,color:truth,name:'truth'}];if(i)fn.push({f:x=>nd(x,f[0],f[1]),color:i===1?model:rival,name:i===1?'forward KL':'reverse KL'});
    el.innerHTML=MWD.plot({width:w,height:Math.min(320,Math.max(240,w*.6)),xr:[-6,6],yr:[0,.72],xTicks:[-6,-4,-2,0,2,4,6],yTicks:[0,.2,.4,.6],xLabel:'the number',yLabel:'density',legend:true,fns:fn,areas:[{f:i===1?x=>nd(x,f[0],f[1]):mix,a:-.5,b:.5,color:i===1?model:truth}],label:'A density with two hills'+(i?' and the best single normal':'')});
    $('xe-din').innerHTML=['The truth: 0.6% of its area lies between −0.5 and 0.5','Forward: mean 0, standard deviation 2.088, 18.9% in the valley','Reverse: mean 1.997, standard deviation 0.605'][i]},'Directions');

  // ranked bars: rows [name, value, colour, printed]
  const rank=(el,rows,mx,label,head)=>{const W=RD.width(el),lw=Math.max(...rows.map(r=>MWD.textWidth(r[0],13)))+12,vw=Math.max(...rows.map(r=>MWD.textWidth(r[3],13)))+10,pw=W-lw-vw,t=head?24:4;let b=head?T(0,14,head,{fs:13,w:600}):'';
    rows.forEach((r,k)=>{const y=t+k*30,w=r[1]/mx*pw;b+=T(lw-8,y+17,r[0],{a:'end',fs:13})+R(lw,y,w,22,r[2],.8)+T(lw+w+6,y+17,r[3],{fs:13,w:700})});return MWD.svg(W,t+rows.length*30+2,b,label)};
  if($('xe-ppf'))stat.push(()=>{const el=$('xe-ppf'),W=RD.width(el),rows=[['even guess',2000,mute,'2,000'],['word counts',XE.yard['single-word frequencies'],mute,'222'],['last word',XE.yard['last word only, counts'],mute,'38.7'],['grown model',19.1136,model,'19.1']],lw=Math.max(...rows.map(r=>MWD.textWidth(r[0],13)))+12,pw=W-lw-46,S=v=>Math.log10(v)/Math.log10(2000)*pw,H=4+4*36;let b='';
    [1,10,100,1000].forEach(v=>{b+=Ln(lw+S(v),0,lw+S(v),H,line,1)+T(lw+S(v),H+16,v===1000?'1,000':v,{a:'middle',fs:11,fill:mute})});
    rows.forEach((r,k)=>{const y=6+k*36,w=S(r[1]);b+=T(lw-8,y+18,r[0],{a:'end',fs:13,w:k===3?700:400})+R(lw,y,w,25,r[2],k===3?.9:.4)+T(lw+w+6,y+18,r[3],{fs:13,w:700})});
    el.innerHTML=MWD.svg(W,H+38,b+T(lw+pw/2,H+34,'perplexity (log scale)',{a:'middle',fs:12,fill:mute}),'Perplexity of three simple guesses and of the grown model')});
  if($('xe-bbf'))stat.push(()=>{const el=$('xe-bbf'),a=XE.real.en.gpt2,c=XE.real.code.gpt2;el.innerHTML=rank(el,[['Darwin',a[0],rival,F(a[0],1)],['C code',c[0],rival,F(c[0],1)]],a[0],'Perplexity of GPT-2 on two texts','perplexity, per token')+'<div style="height:14px"></div>'+rank(el,[['Darwin',a[1],model,F(a[1],3)],['C code',c[1],model,F(c[1],3)]],c[1],'Bits per byte of GPT-2 on two texts','bits per byte')});
  if($('xe-flf'))stat.push(()=>{const el=$('xe-flf'),rows=Object.entries(XE.comp).map(([k,v])=>[k.split(' ')[0],v,rival,F(v,2)]).concat([['GPT-2',XE.real.en.gpt2[1],model,F(XE.real.en.gpt2[1],3)],['Qwen2.5-0.5B',XE.real.en['Qwen2.5-0.5B'][1],model,XE.real.en['Qwen2.5-0.5B'][1].toFixed(3)]]).sort((a,b)=>b[1]-a[1]);
    rows.push(['the floor',.0,truth,'?']);el.innerHTML=rank(el,rows,rows[0][1],'Bits per byte of five compression programs and two language models')});

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};
  RD.onRender(redraw);RD.onResize(redraw);
})();
