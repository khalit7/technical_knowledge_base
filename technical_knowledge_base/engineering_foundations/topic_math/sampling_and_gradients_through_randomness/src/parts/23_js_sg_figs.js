// The Reading tab's figures of lesson 19. The random numbers are the world's stream MW.rng(7), so every draw here is the draw of compute.py (check_stages.mjs compares them).
// Colours: the model and its draws blue, the truth or the target green, random numbers, noise and slopes orange, rivals purple.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.SG)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:19});
  const anims=[],WD=['cat','dog','sat'],P=[.25,.25,.5],Z=[2,1,0],Q=MW.softmax(Z),K=[0,1,2];
  const model='var(--c1)',truth='var(--c3)',err='var(--c2)',rival='var(--c4)',ink='var(--ink)',mute='var(--mute)',line='var(--line)',soft='var(--soft)';
  const add=(k,n,draw,label)=>{if($('sg-'+k+'c'))anims.push(RD.anim({card:'sg-'+k+'c',ctl:'sg-'+k+'k',list:'sx-'+k,n,draw,label,ms:5600}))};
  const R=(x,y,w,h,c,op,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="3" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(o||'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const halo=s=>'<g class="hl">'+s+'</g>',set=(id,s)=>{$(id).innerHTML=s},N3=n=>n.toLocaleString('en-US'),D3=(v,d)=>v.toFixed(d||3).replace('-','−'); // D3 keeps the last zeros
  const r=MW.rng(7),U=Float64Array.from({length:300000},()=>r()),stack=u=>u<Q[0]?0:u<Q[0]+Q[1]?1:2,words=Array.from({length:100000},(_,i)=>stack(U[i]));
  const frac=(w,n)=>{const c=[0,0,0];for(let i=0;i<n;i++)c[w[i]]++;return c.map(v=>v/n)};
  const gum=Array.from({length:100000},(_,i)=>K.map(k=>-Math.log(-Math.log(U[3*i+k])))),top=a=>a.indexOf(Math.max(...a)),gw=gum.map(g=>top(g.map((v,k)=>v+Z[k])));
  // fractions of the three words as bars, with a tick at the target
  function fr(W,y,v,target,col,tcol){const L=38,pw=W-L-104;return K.map(k=>{const yy=y+k*32;return T(L-7,yy+16,WD[k],{a:'end',fs:13})+R(L,yy,pw,22,soft)+R(L,yy,pw*v[k],22,col||model,.85)+Ln(L+pw*target[k],yy-3,L+pw*target[k],yy+25,tcol||ink,2.4)+T(L+pw+8,yy+16,D3(v[k])+' ('+D3(target[k])+')',{fs:12})}).join('')}
  const chips=(W,y,list,n,w0)=>{const cw=Math.min(46,(W-4)/w0);return list.map((k,i)=>R(2+(i%w0)*cw,y+Math.floor(i/w0)*30,cw-4,24,[model,truth,err][k],.2,i===n?' stroke="'+ink+'" stroke-width="1.8"':'')+T(2+(i%w0)*cw+cw/2-2,y+17+Math.floor(i/w0)*30,WD[k],{a:'middle',fs:12.5,w:600})).join('')};

  // 1 stacking
  const ND=[0,1,2,3,4,12,100000];
  add('dr',7,i=>{const W=RD.width($('sg-drf')),n=ND[i],X=u=>6+(W-12)*u;let b='',c=0;
    K.forEach(k=>{b+=R(X(c),30,X(c+Q[k])-X(c)-1.5,40,model,[.45,.28,.62][k])+halo(T((X(c)+X(c+Q[k]))/2,55,WD[k],{a:'middle',fs:13,w:700}));c+=Q[k]});
    [[0,'0','start'],[Q[0],'0.665','middle'],[Q[0]+Q[1],'0.910','end'],[1,'1','end']].forEach(([v,s,a])=>{b+=Ln(X(v),70,X(v),77,mute,1)+T(X(v),90,s,{a,fs:11.5,fill:mute})});
    if(n&&n<=12)for(let j=0;j<n;j++){const last=j===n-1&&n<=4;b+=Ln(X(U[j]),last?14:24,X(U[j]),74,err,last?3:1.8)}
    if(n&&n<=4){const u=U[n-1];b+=halo(T(Math.min(W-24,Math.max(20,X(u))),11,F(u,3),{a:'middle',fs:12.5,w:700,fill:err}))}
    if(n>12)b+=R(X(0),24,X(1)-X(0),5,err,.9);
    b+=fr(W,112,n?frac(words,n):[0,0,0],Q);set('sg-drf',MWD.svg(W,212,b,'Random numbers on the stacked probabilities, '+n+' draws'));
    set('sg-drn',n===0?'No draw yet':n<=4?'Draw '+n+': <i>u</i> = '+F(U[n-1],3)+' gives <b>'+WD[words[n-1]]+'</b>':N3(n)+' draws: '+frac(words,n).map(v=>D3(v)).join(', '))},'Draws');

  // 2 score plus noise
  add('gu',5,i=>{const W=RD.width($('sg-guf'));let b='';
    set('sg-gup',i<4?'Blue: the score. Orange: the noise added to it (to the left if it is negative). Upright line: the sum.':'Blue: how often each word had the largest sum. Upright tick and number in brackets: the softmax probability.');
    if(i===4){set('sg-guf',MWD.svg(W,200,fr(W,50,frac(gw,100000),Q),'Fractions of 100,000 Gumbel draws'));set('sg-gun','100,000 draws: '+frac(gw,100000).map(v=>D3(v)).join(', '));return}
    const L=38,pw=W-L-14,X=v=>L+pw*(v+1.8)/6.4,g=i===0?[0,0,0]:gum[i===3?1:0],s=g.map((v,k)=>v+Z[k]),win=top(s);
    for(let v=-1;v<=4;v++)b+=Ln(X(v),4,X(v),178,v?line:mute,1)+T(X(v),194,F(v),{a:'middle',fs:11.5,fill:mute});
    K.forEach(k=>{const y=10+k*56;b+=T(L-7,y+20,WD[k],{a:'end',fs:13,w:i!==1&&k===win?700:400})+R(X(0),y,X(Z[k])-X(0),14,model,.8);
      if(i)b+=R(Math.min(X(Z[k]),X(s[k])),y+17,Math.abs(X(s[k])-X(Z[k])),12,err,.85);
      if(i!==1)b+=Ln(X(s[k]),y-3,X(s[k]),y+33,ink,k===win?3.4:1.6);
      const lab=i===0?'score '+Z[k]:i===1?'noise '+F(g[k],3):'sum '+F(s[k],3)+(k===win?', the largest':''),right=X(Math.max(s[k],Z[k]))+7,wide=MWD.textWidth(lab,12);b+=halo(T(right+wide>W?W-2:right,y+(right+wide>W?44:27),lab,{a:right+wide>W?'end':'start',fs:12,w:k===win&&i!==1?700:400}))});
    set('sg-guf',MWD.svg(W,200,b,'Scores and noise of the three words'));
    set('sg-gun',['The scores 2, 1, 0: cat is on top','Noise: '+g.map(v=>D3(v)).join(', '),'Sums: '+s.map(v=>D3(v)).join(', ')+': <b>sat</b>','Sums: '+s.map(v=>D3(v)).join(', ')+': <b>cat</b>'][i])},'Draws');

  // 3 the running average in its funnel
  const run=[];{let c=0;for(let n=1;n<=100000;n++){c+=words[n-1]===2;if(n<30||n%Math.max(1,Math.floor(n/60))===0)run.push([n,c/n])}}
  const NM=[12,100,10000,100000],q=Q[2],sd=Math.sqrt(q*(1-q));
  add('mc',4,i=>{const W=RD.width($('sg-mcf')),H=Math.min(320,Math.max(250,W*.58)),L=46,B=H-44,n=NM[i],X=v=>L+(W-L-14)*Math.log10(v)/5,Y=v=>8+(B-8)*(1-v/.4);let b='',up='',dn='';
    [0,.1,.2,.3,.4].forEach(v=>{b+=Ln(L,Y(v),W-14,Y(v),line,1)+T(L-7,Y(v)+4,F(v,v?1:0),{a:'end',fs:11.5,fill:mute})});
    (W<420?[1,10,100,1000,100000]:[1,10,100,1000,10000,100000]).forEach(v=>{b+=T(X(v),B+17,N3(v),{a:v===100000?'end':'middle',fs:11.5,fill:mute})});
    for(let e=0;e<=5.001;e+=.05){const s=sd/Math.sqrt(10**e);up+=(e?'L':'M')+X(10**e).toFixed(1)+' '+Y(q+s).toFixed(1);dn='L'+X(10**e).toFixed(1)+' '+Y(Math.max(0,q-s)).toFixed(1)+dn}
    b+='<path d="'+up+dn+'Z" fill="'+truth+'" fill-opacity=".2"/>'+Ln(L,Y(q),W-14,Y(q),truth,1.8,1);
    const pts=run.filter(v=>v[0]<=n);b+='<path d="'+pts.map((v,k)=>(k?'L':'M')+X(v[0]).toFixed(1)+' '+Y(v[1]).toFixed(1)).join('')+'" fill="none" stroke="'+model+'" stroke-width="2.2"/>';
    const e=frac(words,n)[2];b+='<circle cx="'+X(n)+'" cy="'+Y(e)+'" r="5" fill="'+model+'" stroke="var(--card)" stroke-width="2"/>'+T((L+W)/2,H-6,'draws so far',{a:'middle',fs:12,fill:mute});
    set('sg-mcf',MWD.svg(W,H,b,'Average reward of the first '+n+' draws'));set('sg-mcn',N3(n)+' draws: '+D3(e,i>1?4:3)+', standard error '+F(sd/Math.sqrt(n),[3,4,5,5][i]))},'Draws');

  // 4 weights
  const WT=K.map(k=>P[k]/Q[k]);
  add('is',4,i=>{const el=$('sg-isf'),W=RD.width(el);
    if(i<3)el.innerHTML=MWD.bars({width:W,names:WD,series:[[{name:'the model\'s draws',values:Q,color:model}],[{name:'weight',values:WT,color:err}],[{name:'draws × weight',values:Q.map((v,k)=>v*WT[k]),color:model},{name:'the toddler',values:P,color:truth}]][i],digits:3,max:i===1?6:.72,label:'Shares of the words, weights, and weighted shares'});
    else{const cw=Math.min(46,(W-4)/6),H=150;let b=T(2,14,'the 12 draws, and reward × weight of each',{fs:12.5,fill:mute});words.slice(0,12).forEach((k,j)=>{const x=2+(j%6)*(W-4)/6,y=26+Math.floor(j/6)*62,w=(W-4)/6-6;b+=R(x,y,w,50,k===2?err:soft,k===2?.25:1)+T(x+w/2,y+20,WD[k],{a:'middle',fs:13,w:600})+T(x+w/2,y+40,k===2?F(WT[2],3):'0',{a:'middle',fs:12.5,fill:k===2?ink:mute,w:k===2?700:400})});el.innerHTML=MWD.svg(W,H,b,'Twelve draws with their weighted rewards')}
    set('sg-isn',['<i>q</i> = (0.665, 0.245, 0.090)','<i>p</i> ÷ <i>q</i> = (0.376, 1.022, 5.554)','<i>q</i> × weight = (0.25, 0.25, 0.5) = <i>p</i>','5.554 ÷ 12 = 0.463 (truth 0.5)'][i]);
    set('sg-isp',['How often each word comes when the model speaks.','Above 1: the model says the word too seldom. Below 1: too often. (Another scale than before.)','Blue: the model\'s draws, each counted with its weight. Green: the toddler\'s own probabilities.','Only a sat has a reward, and it counts 5.554 times.'][i])},'Weights');

  // 5 the push of each draw
  const S=K.map(w=>K.map(k=>(k===w)-Q[k])),RW=[0,0,1];window.SG_LIVE={words,gw,Q,WT,S};
  add('sf',4,i=>{const W=RD.width($('sg-sff')),w=[2,0,1][i],avg=i===3,L=38,m=avg?.1:1,X=v=>L+(W-L-8)*(v/m+1.0)/2.05;let b=Ln(X(0),4,X(0),158,mute,1.2);
    K.forEach(k=>{const y=10+k*50,g=avg?Q[2]*S[2][k]:S[w][k],v=avg?g:g*RW[w],bar=(v,c,op,o)=>R(Math.min(X(0),X(v)),y,Math.abs(X(v)-X(0)),30,c,op,o);
      b+=T(L-7,y+20,WD[k],{a:'end',fs:13});if(!avg)b+=bar(g,mute,.1,' stroke="'+mute+'" stroke-dasharray="4 3"');if(v)b+=bar(v,err,.85);
      const lab=v||avg?F(v,3):F(g,3)+' × 0 = 0',tx=g>0?X(0)-8:X(0)+8;b+=halo(T(tx,y+20,lab,{a:g>0?'end':'start',fs:12.5,w:700,fill:v?ink:mute}))});
    set('sg-sff',MWD.svg(W,164,b,avg?'The average push on the three scores':'The push of one draw on the three scores'));
    set('sg-sfn',avg?'Average over all draws, ten times magnified':'Drawn: <b>'+WD[w]+'</b> (probability '+F(Q[w],3)+'), reward '+RW[w])},'Draws');

  // 6 what one draw says about the slope of sat's score
  add('ba',3,i=>{const W=RD.width($('sg-baf')),b0=i?10+q:0,v=K.map(k=>([10,10,11][k]-b0)*S[k][2]),rg=i===2?[-.15,.95]:[-2,11],L=40,X=u=>L+(W-L-14)*(u-rg[0])/(rg[1]-rg[0]),Y=p=>24+150*(1-p);let b='';
    [0,.5,1].forEach(p=>{b+=Ln(L,Y(p),W-14,Y(p),line,1)+T(L-7,Y(p)+4,F(p,p%1?1:0),{a:'end',fs:11.5,fill:mute})});(i===2?[0,.2,.4,.6,.8]:[-2,0,2,4,6,8,10]).forEach(u=>{b+=T(X(u),191,F(u,i===2&&u?1:0),{a:'middle',fs:11.5,fill:mute})});
    b+=T((L+W)/2,209,'what one draw says',{a:'middle',fs:12,fill:mute});const both=Q[0]+Q[1];
    b+=R(X(v[0])-6,Y(both),12,Y(0)-Y(both),err,.85)+R(X(v[2])-6,Y(q),12,Y(0)-Y(q),err,.85)+Ln(X(q*(1-q)),16,X(q*(1-q)),Y(0),truth,2,1);
    b+=halo(T((i===1?X(v[0]):X(q*(1-q)))+(i===1?11:8),Y(both)+14,'cat or dog: '+F(v[0],3),{fs:12.5,w:600})+T(Math.min(X(v[2])+6,W-4),Y(q)-8,'sat: '+F(v[2],i?3:2),{a:i===1?'start':'end',fs:12.5,w:600}));
    set('sg-baf',MWD.svg(W,214,b,'Values of one draw and how often they come'));set('sg-ban',['Rewards 10, 10, 11: standard deviation 3.123','Minus 10.09, same scale: one spike, 0.008; the other, 0.828','Magnified: standard deviation 0.235'][i])},'Baseline');

  // 7 dice inside, dice outside, and the spread of one draw's slope
  const box=(x,y,w,s,o)=>{o=o||{};return R(x-w/2,y-17,w,34,o.c||soft,o.op||1,' stroke="'+(o.s||line)+'" stroke-width="'+(o.s?2:1)+'"')+T(x,y+5,s,{a:'middle',fs:13,w:600})};
  const arr=(x1,y1,x2,y2,c,d)=>{const a=Math.atan2(y2-y1,x2-x1),h=t=>(x2-8*Math.cos(a+t)).toFixed(1)+' '+(y2-8*Math.sin(a+t)).toFixed(1);return Ln(x1,y1,x2-5*Math.cos(a),y2-5*Math.sin(a),c||mute,2,d)+'<path d="M'+x2.toFixed(1)+' '+y2.toFixed(1)+'L'+h(.45)+'L'+h(-.45)+'Z" fill="'+(c||mute)+'"/>'};
  function hist(W,k,name,sdv){const D=SG.hist,v=D[k],lo=-12,hi=16,X=u=>8+(W-16)*(u-lo)/(hi-lo),base=172;let b='';D.edges.slice(0,-1).forEach((e,j)=>{if(e>=lo&&e<hi)b+=R(X(e)+.5,base-v[j]*340,X(e+1)-X(e)-1,v[j]*340,err,.8)});
    [-10,-5,0,2,5,10,15].forEach(u=>{b+=T(X(u),base+16,F(u),{a:'middle',fs:11.5,fill:u===2?ink:mute,w:u===2?700:400})});b+=Ln(8,base,W-8,base,mute,1)+Ln(X(2),14,X(2),base,truth,2,1);return MWD.svg(W,base+24,b,name)}
  add('re',5,i=>{const el=$('sg-ref'),W=RD.width(el),w=Math.min(104,W/3-22),x=[w/2+3,W/2,W-w/2-3];let b='';
    if(i<3){if(i===0)b=box(x[0],90,w,'μ')+box(x[1],90,w,'dice',{c:err,op:.22,s:err})+box(x[2],90,w,'x → x²')+arr(x[0]+w/2+2,90,x[1]-w/2-2,90)+arr(x[1]+w/2+2,90,x[2]-w/2-2,90)+T(x[1],134,'no slope through here',{a:'middle',fs:12.5,fill:err,w:600});
      else{const m=i===1?'1':'1.01',X0=i===1?'1.5':'1.51',v=i===1?'2.25':'2.2801';b=box(x[0],50,w,'μ = '+m,i===2?{s:model}:{})+box(x[0],130,w,'ε = 0.5',{c:err,op:.22,s:err})+box(x[1],90,w,'x = '+X0,{s:model})+box(x[2],90,w,i===1?'x² = 2.25':'2.2801')+arr(x[0]+w/2+2,56,x[1]-w/2-2,82,i===2?model:mute)+arr(x[0]+w/2+2,124,x[1]-w/2-2,98)+arr(x[1]+w/2+2,90,x[2]-w/2-2,90,i===2?model:mute)+T(x[0],166,'the dice',{a:'middle',fs:12.5,fill:err,w:600})+T(x[1],124,'μ + ε',{a:'middle',fs:12.5,fill:mute});
        if(i===2)b+=T((x[1]+x[2])/2,60,'slope 2x = 3',{a:'middle',fs:12.5,w:700,fill:model})}
      el.innerHTML=MWD.svg(W,196,b,['The dice inside the function','The dice outside the function','A nudge passes through'][i])}
    else el.innerHTML=hist(W,i===3?'path':'score','How often one draw says which slope');
    set('sg-ren',['The dice sit between <i>μ</i> and <i>x</i>','<i>x</i> = 1 + 0.5 = 1.5','(2.2801 − 2.25) ÷ 0.01 = 3.01','Through the chain rule: standard deviation 2','Score function: standard deviation 5.5'][i]);
    set('sg-rep2',i<3?'Orange: where the randomness is. Blue: the path of the nudge.':'What one draw says about the slope, 4 million draws. Dashed: the truth, 2. Same scale in both pictures.'+(i===4?' '+F(100*(1-SG.hist.score.reduce((a,v,j)=>a+(SG.hist.edges[j]>=-12&&SG.hist.edges[j]<16?v:0),0)),0)+'% of the draws lie outside it.':''))},'Dice');

  // 8 soft words
  const sum2=gum[1].map((v,k)=>v+Z[k]),TS=[null,1,.5,.1];
  add('so',5,i=>{const el=$('sg-sof'),W=RD.width(el);
    if(i<4){const v=i?MW.softmax(sum2.map(s=>s/TS[i])):[1,0,0];el.innerHTML=MWD.bars({width:W,names:WD,series:[{name:i?'share in the soft word':'the drawn word',values:v,color:model}],digits:3,max:1.1,label:'Shares of the three words'});set('sg-son',(i?'<i>T</i> = '+TS[i]+': ':'The largest: ')+'('+v.map(u=>i?D3(u):F(u)).join(', ')+')')}
    else{const rows=[['T = 1',SG.soft['1'],model],['T = 0.5',SG.soft['0.5'],model],['T = 0.1',SG.soft['0.1'],model],['section 6',{slope:.0819,sd:.2347},rival]],L=70,X=v=>L+(W-L-10)*(v+.32)/.8;let b='';[-.2,0,.2,.4].forEach(v=>{b+=Ln(X(v),4,X(v),168,line,1)+T(X(v),186,F(v,v?1:0),{a:'middle',fs:11.5,fill:mute})});b+=Ln(X(.0819),4,X(.0819),168,truth,2,1);
      rows.forEach(([n,o,c],k)=>{const y=24+k*40;b+=T(L-8,y+4,n,{a:'end',fs:12.5})+Ln(X(o.slope-o.sd),y,X(o.slope+o.sd),y,c,7)+'<circle cx="'+X(o.slope)+'" cy="'+y+'" r="5.5" fill="'+c+'" stroke="var(--card)" stroke-width="2"/>'});el.innerHTML=MWD.svg(W,192,b,'Average slope and spread for three temperatures');set('sg-son','Averages 0.0876, 0.0873, 0.0822; truth 0.0819')}
    set('sg-sop',i<4?'The same noise in every picture, only <i>T</i> changes.':'Dot: the average slope for sat\'s score. Thick line: one standard deviation of a single draw to each side. Purple: the score function with its baseline. The biases, up to 0.006, are too small to see here.')},'Temperature');

  // 9 two walks
  const H=[[.25,.25,.5],[.5,.25,.25],[.5,.25,.25]],LONG=[.4,.25,.35],hab=[],met=[];{let c=0;for(let t=0;t<100000;t++){c=MW.draw(H[c],U[t]);hab.push(c)}c=0;for(let t=0;t<100000;t++){const o=K.filter(k=>k!==c)[U[2*t]<.5?0:1];if(U[2*t+1]<Math.min(1,Math.exp(Z[o]-Z[c])))c=o;met.push(c)}}
  Object.assign(window.SG_LIVE,{hab,met,frac});
  add('mk',6,i=>{const W=RD.width($('sg-mkf')),h=i<2,n=[12,100000,1,2,12,100000][i],w=h?hab:met,tg=h?LONG:Q;let b=T(2,14,n>12?'the first 12 of '+N3(n)+' steps':'steps so far',{fs:12.5,fill:mute})+chips(W,22,w.slice(0,Math.min(12,n)),n<12?n-1:-1,6);
    b+=fr(W,100,frac(w,n),tg,h?truth:model);set('sg-mkf',MWD.svg(W,200,b,'A walk over the three words and its fractions'));
    set('sg-mkn',['The habit, 12 steps from cat','The habit, 100,000 steps: '+frac(hab,100000).map(v=>D3(v)).join(', '),'Propose dog: 0.062 is below 0.368, go','Propose sat: 0.699 is above 0.368, stay','Metropolis, 12 steps','Metropolis, 100,000 steps: '+frac(met,100000).map(v=>D3(v)).join(', ')][i]);
    set('sg-mkp',(h?'Green: the toddler\'s habit.':'Blue: the walk built from the scores.')+' Bars: fractions of the visits. Upright tick and number in brackets: where they should settle.')},'Steps');

  // the steep step of section 7's aside, drawn when the aside opens
  const step=()=>{const el=$('sg-step');if(!el||!el.clientWidth)return;const w=RD.width(el),f=x=>1/(1+Math.exp(-50*(x-1)));
    el.innerHTML=MWD.plot({width:w,height:Math.min(230,Math.max(190,w*.4)),xr:[-2,4],yr:[0,1.1],xTicks:[-2,-1,0,1,2,3,4],yTicks:[0,.5,1],xLabel:'x, the drawn number',yLabel:'reward',lines:[{pts:Array.from({length:601},(_,k)=>[-2+k/100,f(-2+k/100)]),color:err}],areas:[{f:x=>Math.exp(-((x-1)**2)/2)/Math.sqrt(2*Math.PI),a:-2,b:4,color:model}],label:'A steep step at 1, over the bell the draws come from'})+'<p class="pz-cap">Orange: the reward. Blue: the bell the draws come from.</p>'};
  if($('sg-step'))$('sg-step').closest('details').addEventListener('toggle',step);
  const redraw=()=>{step();anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
