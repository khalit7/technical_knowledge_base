// The figures of lesson 7. Networks, planes, plots and bars come from the course's shared drawings (MLW); numbers from 22_js_nn_data.js (NND) and MLW.DATA.
(function(){
  if(!window.MLW||!window.RD||!window.NND)return;const $=id=>document.getElementById(id),F=(v,d)=>MLW.fmt(v,d),D=window.NND,O='var(--c2)',B='var(--c1)',R=v=>Math.max(0,v),sig=v=>1/(1+Math.exp(-v)),M='var(--mute)';
  const strip=$('nn-strip');if(strip)strip.innerHTML=MLW.strip({lesson:7});const pl=$('nn-place');if(pl)pl.textContent=MLW.place(7);
  const stat=[],anims=[],fig=(id,f)=>stat.push(()=>{const el=$(id);if(el)f(el)});
  const choose=(id,first,f)=>{let m=first;stat.push(()=>f(m));if($(id))RD.seg($(id),v=>{m=v;f(m)})};
  // 1 the network on the four cases
  const CASE=['new, short wait','new, long wait','regular, short wait','regular, long wait'];
  if($('nn-nwc'))anims.push(RD.anim({card:'nn-nwc',ctl:'nn-nwk',list:'sx-nw',n:4,ms:4200,label:'The network on four cases',draw:i=>MLW.draw($('nn-nwf'),'network',{corner:i,label:'The network on the case '+CASE[i]})}));
  // 2 three units on hours
  const bent=x=>4-R(x)+R(x-5)+R(x-12);
  fig('nn-bnf',el=>MLW.draw(el,'plot',{height:260,xr:[0,18],yr:[-3,6],xTicks:[0,2,5,8,12,14,18],yTicks:[-2,0,2,4],xLabel:'hours waited',yLabel:'score',fns:[{f:bent,color:B,w:3}],vlines:[{x:5,label:'second unit on'},{x:12,label:'third unit on'}],points:[2,8,14].map(x=>({x,y:bent(x),label:F(bent(x),0),dir:x===8?[0,-1]:[1,-1]})),label:'The score falls from 4 at 0 hours to minus 1 at 5, is flat until 12 and rises again'}));
  fig('nn-plf',el=>MLW.draw(el,'plane',{height:230,xr:[-.35,1.35],yr:[-.35,1.35],xTicks:[0,1],yTicks:[0,1],xLabel:'long wait (0 or 1)',yLabel:'regular (0 or 1)',points:MLW.DATA.corners.map(c=>({x:c.long,y:c.regular,urgent:c.urgent})),r:9,boundary:(l,r)=>2*R(l-r)+2*R(r-l)-1,label:'The four cases; the network says urgent on both sides of a band that holds the two cases that are not urgent'}));
  choose('nn-cpb','3',m=>{const el=$('nn-cpf'),c=D.copies[m];if(!el)return;const g=x=>c.at.reduce((s,a,i)=>s+c.c[i+1]*R(x-a),c.c[0]),folds=c.at.filter(a=>a>0);
    MLW.draw(el,'plot',{height:250,xr:[0,24],yr:[0,.5],xTicks:[0,4,8,12,16,20,24],yTicks:[0,.1,.2,.3,.4,.5],xLabel:'hours waited',yLabel:'probability of urgent',lines:[{pts:D.H.map((h,i)=>[h,D.curve[i]]),name:'the inbox’s own curve',color:'var(--c3)',dash:true}],fns:[{f:g,name:m+(m==='1'?' unit':' units'),color:B}],points:folds.map(a=>({x:a,y:g(a),color:B})),label:'A curve that falls and rises, and its copy with '+m+' units'});
    $('nn-cpc').textContent='The inbox’s curve: all 6,000 messages get the same waiting time, and we average their true probabilities. The first unit switches on at 0. '+(folds.length?'Dots: the '+(folds.length===1?'fold':folds.length+' folds')+' of the others.':'There is no fold inside the picture: a line.')+' Largest gap to the curve: '+c.gap.toFixed(3)+'.'});
  // 3 without the bends
  fig('nn-nof',el=>MLW.draw(el,'plot',{height:270,xr:[0,18],yr:[-14,6],xTicks:[0,2,5,8,12,14,18],yTicks:[-12,-8,-4,0,4],xLabel:'hours waited',yLabel:'score',fns:[{f:bent,name:'with the ReLUs',color:B},{f:x=>x-13,name:'without',color:'var(--c4)',dash:true}],label:'With the ReLUs the score falls, stays flat and rises; without them it is the straight line hours minus 13'}));
  // 4 loss curves of twelve starts
  choose('nn-stb','2',m=>{const el=$('nn-stf'),r=D['runs'+m];if(!el)return;const ok=r.filter(c=>c[c.length-1]<.05).length;
    MLW.draw(el,'plot',{height:280,xr:[0,1500],yr:[0,1.6],xTicks:[0,500,1000,1500],yTicks:[0,.35,.48,.69,1,1.5],xLabel:'training steps',yLabel:'loss on the four cases',lines:r.map(c=>({pts:c.map((v,i)=>[i*15,v]),color:c[c.length-1]<.05?B:O})),label:ok+' of 12 starts with '+m+' units reach a loss near 0'});
    $('nn-stc').innerHTML='The first 12 of the 4,000 starts with '+m+' units. <b>'+ok+' of 12</b> reach 0 (blue); '+(ok===11?'the other one (orange) stops on a plateau.':'the others (orange) stop on a plateau.')});
  // 5 the tent of the tent
  const tent=v=>2*R(v)-4*R(v-.5),dep=(x,k)=>{for(let i=0;i<k;i++)x=tent(x);return x};
  if($('nn-tnc'))anims.push(RD.anim({card:'nn-tnc',ctl:'nn-tnk',list:'sx-tn',n:3,ms:4200,label:'A tent folded again',draw:i=>MLW.draw($('nn-tnf'),'plot',{height:240,xr:[0,1],yr:[-.04,1.12],xTicks:[0,.25,.5,.75,1],yTicks:[0,.5,1],xLabel:'clue x',yLabel:'after layer '+(i+1),lines:[...Array(i).keys()].map(k=>({pts:[...Array(129).keys()].map(j=>[j/128,dep(j/128,k+1)]),color:'var(--dim)'})).concat([{pts:[...Array(129).keys()].map(j=>[j/128,dep(j/128,i+1)]),color:B}]),label:'After '+(i+1)+' layers: '+2**(i+1)+' straight pieces'})}));
  // 6 a bend and its slope
  const AF6={sigmoid:[sig,x=>sig(x)*(1-sig(x)),'<b>Sigmoid.</b> Its slope is 0.25 at 0, the highest it gets, and 0.007 at 5.'],tanh:[Math.tanh,x=>1-Math.tanh(x)**2,'<b>Tanh.</b> Its slope is 1 at 0 and 0.01 at 3: a better middle, the same flat ends.'],relu:[R,x=>x>0?1:0,'<b>ReLU.</b> Its slope is 0 below 0 and 1 above, however large the sum is.']};
  choose('nn-slb','sigmoid',m=>{const el=$('nn-slf'),a=AF6[m];if(!el)return;const s=m==='relu'?{lines:[{pts:[[-6,0],[0,0],[0,1],[6,1]],name:'its slope',color:O}]}:{};
    MLW.draw(el,'plot',Object.assign({height:240,xr:[-6,6],yr:[-1.1,2],xTicks:[-6,-4,-2,0,2,4,6],yTicks:[-1,0,.25,1,2],xLabel:'sum before the bend',fns:[{f:a[0],name:'the bend: '+(m==='relu'?'ReLU':m),color:'var(--ink)'}].concat(m==='relu'?[]:[{f:a[1],name:'its slope',color:O}]),label:'The function and its slope'},s));$('nn-slc').innerHTML=a[2]});
  fig('nn-chf',el=>{let v=2,p=1;const P=[[0,1]];for(let i=1;i<5;i++){const o=sig(v);p*=o*(1-o);P.push([i,p]);v=o}
    MLW.draw(el,'plot',{height:210,logY:true,xr:[0,4],yr:[5e-4,2.5],xTicks:[0,1,2,3,4],yTicks:[.001,.01,.1,1],xLabel:'layers walked through',lines:[{pts:[0,1,2,3,4].map(i=>[i,1]),name:'ReLU, all on',color:B,dots:true},{pts:P,name:'sigmoid',color:O,dots:true}],label:'With ReLU the product stays 1; with sigmoid it falls to 0.0011 after four layers'})});
  // 7 a unit before and after one step
  const U=[[.5,.5,'<b>Before.</b> Weight 0.5, base 0.5: the unit gives 1 and 2.'],[.25,.35,'<b>Step size 0.1.</b> Weight 0.25, base 0.35: it gives 0.6 and 1.1, and is still on for both messages.'],[-2,-1,'<b>Step size 1.</b> Weight −2, base −1: the sums are −3 and −7, so it gives 0 for both. Dead.']];
  choose('nn-ddb','0',m=>{const el=$('nn-ddf'),[w,b,c]=U[+m];if(!el)return;MLW.draw(el,'plot',{height:260,xr:[0,4],yr:[-9.4,3],xTicks:[0,1,2,3,4],yTicks:[-7,-3,0,2],xLabel:'clue',yLabel:'value',legend:true,fns:[{f:x=>w*x+b,name:'the sum',color:M,dash:true},{f:x=>R(w*x+b),name:'after the ReLU',color:B}],points:[1,3].map(x=>({x,y:R(w*x+b),color:B,label:F(R(w*x+b),2),dir:[0,-1]})),label:'The unit’s sum and output for clues 1 and 3'});$('nn-ddc').innerHTML=c+' Dots: the two messages.'});
  const silu=x=>x*sig(x),gelu=x=>AF.BY.gelu.f(x);
  fig('nn-smf',el=>MLW.draw(el,'plot',{height:230,xr:[-4,3],yr:[-.6,3],xTicks:[-4,-3,-2,-1,0,1,2,3],yTicks:[0,1,2,3],xLabel:'sum before the bend',fns:[{f:R,name:'ReLU',color:M,dash:true},{f:gelu,name:'GELU',color:B},{f:silu,name:'SiLU',color:'var(--c4)'}],label:'Three bends: ReLU with a corner, GELU and SiLU smooth with a small dip below 0'}));
  // 8 a gated unit, the four cases
  choose('nn-gtb','1',m=>{const el=$('nn-gtf');if(!el)return;const c=MLW.DATA.corners[+m],g=1-2*c.regular,u=2*c.long-1,s=silu(g),z=s*u;
    el.innerHTML='<div class="nn-gate" role="img" aria-label="Gate sum '+F(g,0)+', after SiLU '+F(s,3)+', value '+F(u,0)+', product '+F(z,3)+'">'+[['gate sum g = 1 − 2 × regular',F(g,0)],['bent: SiLU(g)',F(s,3)],['value u = 2 × long − 1',F(u,0)],['score = SiLU(g) × u',F(z,3)]].map(([k,v],i)=>'<div class="'+(i===3?'y'+(z>0?' u':''):'')+'"><div class="k">'+k+'</div><div class="v">'+v+'</div></div>').join('')+'</div>';
    $('nn-gtc').innerHTML='<b>'+(c.regular?'Regular':'New')+' customer, '+(c.long?'long':'short')+' wait.</b> '+F(s,3)+' × '+(u<0?'(−1)':'1')+' = '+F(z,3)+(z>0?', above 0: urgent.':', below 0: not urgent.')});
  fig('nn-shf',el=>MLW.draw(el,'bars',{names:['SiLU alone','GELU alone','sigmoid gate','gate, no bend','ReLU gate','SwiGLU','GEGLU'],values:[.003,.014,.015,.037,.044,.053,.055],digits:3,max:.06,label:'Loss below ReLU: SiLU 0.003, GELU 0.014, sigmoid gate 0.015, gate without a bend 0.037, ReLU gate 0.044, SwiGLU 0.053, GEGLU 0.055'}));
  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
