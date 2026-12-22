// The figures of lesson 1. Planes, plots and bars come from the course's shared drawings (MLW); numbers from 22_js_ll_data.js (LLD) and MLW.DATA.
(function(){
  if(!window.MLW||!window.RD||!window.LLD)return;const $=id=>document.getElementById(id),T=MLW.text,F=(v,d)=>MLW.fmt(v,d),D=window.LLD,r1=v=>v.toFixed(1);
  const strip=$('ll-strip');if(strip)strip.innerHTML=MLW.strip({lesson:1});const pl=$('ll-place');if(pl)pl.textContent=MLW.place(1);
  const stat=[],anims=[],times=MLW.DATA.times,O='var(--c2)',B='var(--c1)';
  // the four times with a line and its errors
  function four(el,w,b,label,best){const err=times.map(([x,y])=>({pts:[[x,y],[x,w*x+b]],color:O}));
    MLW.draw(el,'plot',{height:270,xr:[0,4.6],yr:[0,80],xTicks:[0,1,2,3,4],yTicks:[0,20,40,60,80],xLabel:'length, in tens of words',yLabel:'minutes',lines:err,fns:[{f:x=>w*x+b,color:B}].concat(best?[{f:x=>14*x+5,color:'var(--mute)',dash:true}]:[]),
      points:times.map(([x,y])=>({x,y,color:'var(--ink)',label:F(y,0),dir:[1,y>w*x+b?-1:1]})),label})}
  // 1 two sliders
  function f1(){const el=$('ll-f1');if(!el)return;const w=+$('ll-w1').value,b=+$('ll-b1').value,m=times.reduce((s,[x,y])=>s+(y-w*x-b)**2,0)/4;$('ll-w1v').textContent=w;$('ll-b1v').textContent=b;four(el,w,b,'Four messages, the line '+w+' times length plus '+b+' and its errors');$('ll-m1').textContent=F(m,1);$('ll-r1').textContent=F(Math.sqrt(m),1)}
  stat.push(f1);if($('ll-w1')){['ll-w1','ll-b1'].forEach(i=>$(i).addEventListener('input',f1));$('ll-bb').addEventListener('click',()=>{$('ll-w1').value=14;$('ll-b1').value=5;f1()})}
  // 2 descent
  if($('ll-gdc')){const S=[0,1,10,100,1000].map(k=>D.descent.find(r=>r[0]===k));anims.push(RD.anim({card:'ll-gdc',ctl:'ll-gdk',list:'sx-gd',n:5,ms:4200,label:'Gradient descent on four messages',draw:i=>{const[k,w,b,L]=S[i],el=$('ll-gdf');four(el,w,b,'The line after '+k+' steps',true);
    el.insertAdjacentHTML('beforeend','<p class="ll-cap an-cap"><b>'+(i?k.toLocaleString('en-GB')+' step'+(k>1?'s':''):'Start')+'</b>: '+F(w,i?2:0)+' × length + '+F(b,i?2:0)+', mean squared error '+(i?L.toFixed(2):'78')+'</p>')}}))}
  // a scatter of our own: many small points and straight lines. o: {xr, yr, xT, yT, xl, yl, pts:[[x,y,kind]], lines:[{f, color, label, at, dash}], h}
  function scatter(el,o){const W=RD.width(el),x0=52,y0=26,pw=W-x0-12,ph=o.h||300,X=v=>x0+(v-o.xr[0])/(o.xr[1]-o.xr[0])*pw,Y=v=>y0+ph-(v-o.yr[0])/(o.yr[1]-o.yr[0])*ph;let g='',a='',t='',k='',lx=x0;
    (o.key||[]).forEach(([s,u])=>{k+=(u?'<circle cx="'+(lx+6)+'" cy="11" r="5" fill="'+O+'"/>':'<rect x="'+(lx+1)+'" y="6" width="10" height="10" rx="1.5" fill="'+B+'"/>')+T(lx+17,15,s,{fs:12});lx+=MLW.textWidth(s,12)+36});
    o.xT.forEach(v=>{a+=MLW.line(X(v),y0,X(v),y0+ph,'var(--line)',1)+T(X(v),y0+ph+16,F(v,2),{a:'middle',fs:12,fill:'var(--mute)'})});o.yT.forEach(v=>{a+=MLW.line(x0,Y(v),x0+pw,Y(v),v===0&&o.yr[0]<0?'var(--mute)':'var(--line)',1)+T(x0-7,Y(v)+4,F(v,2),{a:'end',fs:12,fill:'var(--mute)'})});
    o.pts.forEach(([x,y,u])=>{const px=X(x),py=Y(y);g+=u?'<circle cx="'+r1(px)+'" cy="'+r1(py)+'" r="'+(o.r||3.2)+'" fill="'+O+'" fill-opacity=".75"/>':'<rect x="'+r1(px-(o.r||2.8))+'" y="'+r1(py-(o.r||2.8))+'" width="'+2*(o.r||2.8)+'" height="'+2*(o.r||2.8)+'" rx="1" fill="'+B+'" fill-opacity=".5"/>'});
    o.lines.forEach(l=>{g+=MLW.line(X(o.xr[0]),Y(l.f(o.xr[0])),X(o.xr[1]),Y(l.f(o.xr[1])),l.color,2.6,l.dash);if(l.label)t+=T(X(l.at[0]),Y(l.at[1]),l.label,{a:l.a||'end',fs:12.5,w:600,cls:'hl'})});const id=el.id+'-c';
    el.innerHTML=MLW.svg(W,y0+ph+42,k+a+'<clipPath id="'+id+'"><rect x="'+x0+'" y="'+y0+'" width="'+r1(pw)+'" height="'+ph+'"/></clipPath><g clip-path="url(#'+id+')">'+g+'</g>'+t+T(x0+pw/2,y0+ph+35,o.xl,{a:'middle',fs:12,fill:'var(--mute)'})+T(13,y0+ph/2,o.yl,{a:'middle',fs:12,fill:'var(--mute)',rot:-90}),o.label)}
  // 3 two parallel lines
  stat.push(()=>{const el=$('ll-wtf');if(el)scatter(el,{xr:[0,75],yr:[0,140],xT:[0,10,20,30,40,50,60,70],yT:[0,20,40,60,80,100,120,140],xl:'length, in words',yl:'minutes to solve',key:[['damaged goods',1],['anything else',0]],pts:D.minutes.map(m=>[m[0],m[2],m[1]]).sort((a,b)=>a[2]-b[2]),lines:[{f:x=>1.38*x+21.1,color:O},{f:x=>1.38*x+6.2,color:B}],label:'260 messages: minutes against words, with one line for damaged goods and a parallel one, 14.9 minutes lower, for all others'})});
  // 4 thirty pairs of weights
  stat.push(()=>{const el=$('ll-twf');if(el)scatter(el,{xr:[.8,2],yr:[-.12,.12],xT:[.8,1,1.2,1.4,1.6,1.8,2],yT:[-.1,-.05,0,.05,.1],xl:'weight of words',yl:'weight of characters',r:4,pts:D.twins.map(t=>[t[0],t[1],0]),lines:[{f:x=>(1.4-x)/5.6,color:'var(--mute)',dash:true,label:'words + 5.6 × characters = 1.40',at:[1.97,.085]}],label:'The two weights in 30 simulated inboxes lie along one slanted line'})});
  // 6 loss against steps in three units
  stat.push(()=>{const el=$('ll-scf'),u=D.units;if(el)MLW.draw(el,'plot',{height:270,logX:true,xr:[1,6000],yr:[45,80],xTicks:[1,10,100,1000],yTicks:[50,60,70,80],xLabel:'steps taken',yLabel:'mean squared error',lines:[{pts:u.words,name:'words',color:'var(--c4)'},{pts:u['tens of words'],name:'tens of words',color:B},{pts:[[1,49],[6000,49]],name:'scaled',color:'var(--c3)'}],label:'Loss against steps: scaled reaches 49 at step 1, tens of words after dozens, words after thousands'})});
  // 7 the sigmoid with the eight messages
  const M=MLW.DATA.messages,sig=z=>1/(1+Math.exp(-z)),hand=(h,m)=>h+2*m-8;
  stat.push(()=>{const el=$('ll-sgf');if(el)MLW.draw(el,'plot',{height:290,xr:[-7,7],yr:[-.06,1.1],xTicks:[-6,-4,-2,0,2,4,6],yTicks:[0,.5,1],xLabel:'score z',yLabel:'probability of urgent, q',fns:[{f:sig,color:'var(--ink)'}],hlines:[{y:.5}],points:M.map(m=>{const z=hand(m.hours,m.marks);return{x:z,y:sig(z),label:m.who,color:m.urgent?O:B,dir:z>0?[1,1]:[-1,-1]}}),label:'The sigmoid curve with the eight messages at their scores'})});
  // 8 updates on the plane
  if($('ll-upc')){const S=[['Start',.5,1,-7,.678,3],['1 step',.8776400,1.1112888,-6.9448691,.319,1],['10 steps',.7992020,1.2751900,-6.9330509,.298,2],['100 steps',.6716903,1.9018253,-6.9526726,.268,2],['100,000 steps',.8648874,2.7355074,-9.3613833,.258,2]];
    anims.push(RD.anim({card:'ll-upc',ctl:'ll-upk',list:'sx-up',n:5,ms:4600,label:'Training on the eight messages',draw:i=>{const[s,a,c,b,L,k]=S[i],el=$('ll-upf');MLW.draw(el,'plane',{height:290,boundary:(h,m)=>a*h+c*m+b,mistakes:true,label:s+': the line where the score is 0, and '+k+' mistakes'});
      el.insertAdjacentHTML('beforeend','<p class="ll-cap an-cap"><b>'+s+'</b>: '+F(a,i?3:1)+' × hours + '+F(c,i?3:0)+' × marks − '+F(-b,i?3:0)+'. Loss '+L.toFixed(3)+', mistakes '+k+'</p>')}}))}
  // 9 two thresholds
  stat.push(()=>{const el=$('ll-bdf');if(el)MLW.draw(el,'plane',{height:290,boundary:hand,boundary2:(h,m)=>hand(h,m)-2.5,...(RD.width(el)>480?{boundaryLabel:'score 0',boundary2Label:'score 2.5'}:{}),mistakes:true,label:'The hand-made model with its boundary at score 0 and at score 2.5'})});
  // 10 three teams
  stat.push(()=>{const el=$('ll-sff');if(el)MLW.draw(el,'bars',{names:['delivery, score 1','payments, score 2','login, score −1'],values:[.2594965,.7053845,.0351190],digits:3,max:1,hl:1,label:'Probabilities of the three teams: 0.259, 0.705, 0.035'})});
  // 11 share urgent against waiting
  stat.push(()=>{const el=$('ll-wtf2');if(el)MLW.draw(el,'plot',{height:250,xr:[0,26],yr:[0,1],xTicks:[0,5,10,15,20,25],yTicks:[0,.25,.5,.75,1],xLabel:'hours waited (average of the group)',yLabel:'share urgent',lines:[{pts:D.wait.map(r=>[r[4],r[3]]),name:'new customers',color:O,dots:true},{pts:D.wait.map(r=>[r[7],r[6]]),name:'regulars',color:B,dots:true}],label:'Share of urgent messages by hours waited: rising for new customers, falling for regulars'})});
  let mode=0;function co(){const el=$('ll-cof');if(!el)return;const pts=MLW.DATA.corners.map(c=>({x:c.long,y:c.regular,urgent:c.urgent}));
    MLW.draw(el,'plane',{height:230,xr:[-.35,1.35],yr:[-.35,1.35],xTicks:[0,1],yTicks:[0,1],xLabel:'long wait (0 or 1)',yLabel:'regular (0 or 1)',points:pts,r:9,mistakes:true,boundary:mode?(l,r)=>2*l+2*r-4*l*r-1+1e-7:(l,r)=>l+r-.5,label:mode?'With the product clue all four cases are right':'A line gets three of the four cases right'});
    $('ll-coc').innerHTML=mode?'<b>With the product clue.</b> The score is 2 × long + 2 × regular − 4 × (regular × long) − 1. Its boundary is no longer one straight line, and all four cases are right.':'<b>A line’s best try</b>, here long + regular − 0.5: it finds both urgent cases (orange) and calls the regular who waited long urgent as well. Wherever you put the line, at least one case is wrong.'}
  stat.push(co);if($('ll-cob'))RD.seg($('ll-cob'),m=>{mode=+m;co()});
  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
  const nb=()=>{const el=$('ll-nbf');if(el)MLW.draw(el,'bars',{names:['1 copy, 3 : 1','2 copies, 9 : 1','3 copies, 27 : 1'],values:[.75,.9,27/28],digits:3,max:1,hl:2,label:'Naive Bayes with one, two and three copies of a clue: 0.75, 0.9, 0.964'})};(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(nb);addEventListener('resize',nb);
})();
