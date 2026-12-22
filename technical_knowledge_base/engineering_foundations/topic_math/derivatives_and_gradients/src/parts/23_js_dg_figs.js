// The figures of lesson 4. Curves, planes and blocks come from the course's shared drawings (MWD, src/world/world_draw.js); numbers from MW, DGD (compute.py) or plain arithmetic.
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),f3=v=>MWD.fmt(v,3),T=MWD.text;
  const strip=$('dg-strip');if(strip)strip.innerHTML=MWD.strip({lesson:4});
  const small=el=>RD.width(el)<440,H=(el,a,b)=>small(el)?a:b;
  const anims=[],stat=[];
  const add=(card,ctl,list,n,draw,label)=>{if($(card))anims.push(RD.anim({card,ctl,list,n,draw,label,ms:5200}))};
  const fixed=(id,f)=>{if($(id))stat.push(()=>f($(id)))};
  const G='var(--c2)',B='var(--c1)',M='var(--mute)';

  // 1 zooming in on w squared at 3
  const D=[1,.1,.01,.001,1],SL=['7','6.1','6.01','6.001','6'];
  add('dg-zmc','dg-zmk','sx-zm',5,i=>{const el=$('dg-zmf'),d=D[i],last=i===4,x0=3,y0=9,f=w=>w*w,x1=3+d,y1=f(x1);
    MWD.draw(el,'plot',{height:H(el,250,330),xr:[3-.45*d,3+1.35*d],yr:[9-3.2*d,9+9.4*d],xTicks:[3,3+d],yTicks:[9,+(9+3*d).toFixed(6),+(9+6*d).toFixed(6)],xLabel:'w'+(i&&!last?', '+[0,'10','100','1,000'][i]+' times closer':''),yLabel:'w²',legend:true,
      fns:[{f,name:'the curve',color:B}].concat(last?[{f:w=>9+6*(w-3),name:'tangent, slope 6',color:G}]:[{f:w=>9+(y1-9)/d*(w-3),name:'joins the points, slope '+SL[i],color:G,dash:true}]),
      lines:last?[]:[{pts:[[x0,y0],[x1,y0],[x1,y1]],color:M,w:1.4}],
      points:[{x:x0,y:y0,label:'(3, 9)',color:B,dir:[-1,-1]}].concat(last?[]:[{x:x1,y:y1,label:'('+(+x1.toFixed(4))+', '+(+y1.toFixed(6))+')',color:B,dir:[-1,-1]}]),label:'The curve w squared near (3, 9) with a nudge of '+d+': slope '+SL[i]})},'Nudge size');

  // 2 the product rule as a rectangle, nudge drawn as 0.5
  fixed('dg-prf',el=>{const W=Math.min(RD.width(el),560),u=(W-92)/6.5,x=(RD.width(el)-W)/2+64,y=26,w=6*u,h=3*u,d=.5*u,r=(a,b,c,e,col,o)=>'<rect x="'+a+'" y="'+b+'" width="'+c+'" height="'+e+'" fill="'+col+'" fill-opacity="'+o+'" stroke="'+col+'" stroke-width="1.5"/>';
    el.innerHTML=MWD.svg(RD.width(el),h+d+66,r(x,y,w,h,B,.14)+r(x,y+h,w,d,G,.3)+r(x+w,y,d,h,'var(--c4)',.3)+r(x+w,y+h,d,d,M,.35)+
      T(x+w/2,y+h/2+5,'3 × 6 = 18',{a:'middle',fs:16,w:700})+T(x+w/2,y+h+d/2+5,'6 × Δw',{a:'middle',fs:14,w:700})+T(x+w+d/2+5,y+h/2,'3 × Δw',{a:'middle',fs:14,w:700,rot:-90})+
      T(x+w/2,y-9,'w + 4 = 6',{a:'middle',fs:13,fill:M})+T(x-8,y+h/2+4,'w + 1',{a:'end',fs:13,fill:M})+T(x-8,y+h/2+20,'= 3',{a:'end',fs:13,fill:M})+T(x-8,y+h+d/2+4,'Δw',{a:'end',fs:13,fill:M})+T(x+w+d/2,y-9,'Δw',{a:'middle',fs:13,fill:M})+
      T(x+w+d,y+h+d+20,'corner: Δw × Δw',{a:'end',fs:13,fill:M}),'A rectangle 3 by 6 whose sides both grow by a nudge: two strips and a small corner')});

  // 3 tangents of e^w, 2^w and ln
  const ex=[{f:Math.exp,n:'e to the w',x:0,s:1},{f:Math.exp,n:'e to the w',x:1,s:Math.E},{f:w=>Math.pow(2,w),n:'2 to the w',x:1,s:2*Math.LN2},{f:w=>w<=0?NaN:Math.log(w),n:'ln w',x:.5,s:2,ln:1},{f:w=>w<=0?NaN:Math.log(w),n:'ln w',x:2,s:.5,ln:1}];
  add('dg-exc','dg-exk','sx-ex',5,i=>{const el=$('dg-exf'),c=ex[i],y=c.f(c.x);
    MWD.draw(el,'plot',{height:H(el,250,330),xr:c.ln?[0,4]:[-2,2],yr:c.ln?[-3,2]:[-.6,5],xTicks:c.ln?[0,1,2,3,4]:[-2,-1,0,1,2],yTicks:c.ln?[-3,-2,-1,0,1,2]:[0,1,2,3,4,5],xLabel:'w',legend:true,
      fns:[{f:c.f,name:c.n,color:B}].concat(i===2?[{f:Math.exp,name:'e to the w',color:'var(--dim)',dash:true}]:[]),tangents:[{x:c.x,y,slope:c.s,span:1.5/Math.sqrt(1+c.s*c.s/2),color:G}],
      lines:c.ln?[]:[{pts:[[c.x,0],[c.x,y]],color:M,dash:true,w:1.4}],points:[{x:c.x,y,color:B,label:(c.ln?'':'height '+f3(y)+', ')+'slope '+f3(c.s),dir:c.ln?[1,1]:[-1,-1]}],label:c.n+' at '+c.x+': slope '+f3(c.s)})},'Points');

  // 4 a nudge through two boxes
  add('dg-chc','dg-chk','sx-ch',4,i=>{const el=$('dg-chf'),W=RD.width(el),sm=W<440,cx=W/2,bw=Math.min(250,W*.62),ys=[26,82,158,214,290],lit=[i>=1,i>=1,i>=2];let b='';
    const num=(y,v,nm,dv,on)=>T(cx-14,y+6,nm+' = '+v,{a:'end',fs:sm?16:18,w:700})+(on?T(cx+14,y+6,dv,{fs:sm?14:16,w:700,fill:G}):T(cx+14,y+6,'no nudge yet',{fs:12,fill:M})),
      box=(y,t,s,on)=>'<rect x="'+(cx-bw/2)+'" y="'+(y-22)+'" width="'+bw+'" height="46" rx="10" fill="'+(on?G:B)+'" fill-opacity="'+(on?.18:.1)+'" stroke="'+(on?G:B)+'" stroke-width="1.6"/>'+T(cx,y-2,t,{a:'middle',fs:15,w:700})+T(cx,y+16,s,{a:'middle',fs:13,fill:on?'var(--ink)':M});
    b+=num(ys[0],2,'w','+ 0.001',lit[0])+box(ys[1],'u = 3w − 1','slope 3',i>=1)+num(ys[2],5,'u','+ 0.003',lit[1])+box(ys[3],'f = u²','slope 2u = 10',i>=2)+num(ys[4],25,'f','+ 0.03',lit[2]);
    [[ys[0]+12,ys[1]-25],[ys[1]+26,ys[2]-14],[ys[2]+12,ys[3]-25],[ys[3]+26,ys[4]-14]].forEach(([a,c],k)=>{b+=MWD.arrow(cx,a,cx,c,(k<2?i>=1:i>=2)?G:M,(k<2?i>=1:i>=2)?2.4:1.6)});
    b+=T(cx,336,i===3?'0.03 ÷ 0.001 = 30 = 3 × 10':'',{a:'middle',fs:17,w:700,fill:'var(--ink)'});
    el.innerHTML=MWD.svg(W,350,b,'A nudge passes through two functions with slopes 3 and 10')},'Nudge');

  // 5 the bowl from above: rings of equal height, the gradient at (1, 1), and six ways to face
  const dirs=[null,{u:[1,0],n:'east',s:2},{u:[Math.SQRT1_2,Math.SQRT1_2],n:'north-east',s:8/Math.SQRT2},{u:[2,6].map(v=>v/Math.sqrt(40)),n:'along the gradient',s:Math.sqrt(40)},{u:[3,-1].map(v=>v/Math.sqrt(10)),n:'along the contour',s:0},{u:[-2,-6].map(v=>v/Math.sqrt(40)),n:'against the gradient',s:-Math.sqrt(40)}],
    ring=h=>Array.from({length:90},(_,k)=>{const t=k/90*2*Math.PI;return[Math.sqrt(h)*Math.cos(t),Math.sqrt(h/3)*Math.sin(t)]});
  add('dg-gdc','dg-gdk','sx-gd',6,i=>{const el=$('dg-gdf'),d=dirs[i],k=1/Math.sqrt(40);
    MWD.draw(el,'plane',{xr:[-2.6,2.6],yr:[-1.7,2.3],height:H(el,280,400),xLabel:'a (east)',yLabel:'b (north)',items:[1,2.5,4,7].map(h=>({poly:ring(h),color:h===4?'var(--c3)':M}))
      .concat([{pt:[0,0],label:'bottom',color:M,r:4},{vec:[2*k,6*k],from:[1,1],color:G,label:i===3?'gradient, slope 6.325':'gradient',w:3.2}],d&&i!==3?[{vec:d.u.map(v=>v*.9),from:[1,1],color:B,label:'slope '+f3(d.s),w:3}]:[],[{pt:[1,1],color:'var(--ink)',r:5}]),label:'Contours of a squared plus 3 b squared, seen from above'});
    $('dg-gdt').textContent=d?'Facing '+d.n+': slope '+f3(d.s)+'. The blue arrow is the direction you face, drawn long to be seen.':'Rings at heights 1, 2.5, 4 and 7. You stand on the green one, height 4.';if(i===3)$('dg-gdt').textContent='Facing along the gradient: slope 6.325, the steepest of all.'},'Directions');

  // 6 the road from the scores to the loss
  add('dg-rdc','dg-rdk','sx-rd',6,i=>{const el=$('dg-rdf'),W=RD.width(el),sm=W<440,side=sm?34:52,cw=(W-side-20)/3,bh=46,Y=[8,96,184,272,360],X=k=>4+k*(cw+8),wide=3*cw+16;let b='';
    const on=i<5?0:2,L=k=>i>=k||i===5,col=v=>v?G:'var(--line)',wn=['cat','dog','sat'];
    const box=(x,y,w,t,v,lit,dv)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+bh+'" rx="9" fill="'+(lit?G:B)+'" fill-opacity="'+(lit?.16:.07)+'" stroke="'+(lit?G:'var(--line)')+'" stroke-width="1.6"/>'+T(x+w/2,y+18,t,{a:'middle',fs:12.5,fill:M})+T(x+w/2,y+37,v+(dv?' ':''),{a:dv?'end':'middle',fs:15,w:700})+(dv?T(x+w/2+3,y+37,dv,{fs:sm?11:13,w:700,fill:G}):'');
    const arr=(x,y1,y2,lit,s,left)=>MWD.arrow(x,y1+2,x,y2-3,lit?G:M,lit?2.4:1.3)+(lit&&s?T(x+(left?-8:8),(y1+y2)/2+5,s,{a:left?'end':'start',fs:13,w:700,fill:'var(--ink)'}):'');
    const z=[2,1,0],e=z.map(Math.exp),p=i===5?[1,1,'0.090','0.090']:['7.389',1,'0.090','0.665'];
    z.forEach((v,k)=>{const h=k===on;b+=box(X(k),Y[0],cw,wn[k]+"'s score",v,h&&i>0,'')+box(X(k),Y[1],cw,'e to it',f3(e[k]),h&&L(1)&&i>0,'')+arr(X(k)+cw/2,Y[0]+bh,Y[1],h&&L(1)&&i>0,'slope '+p[0],k===2)+arr(X(k)+cw/2,Y[1]+bh,Y[2],h&&L(2),'slope 1',k===2)});
    b+=box(X(0),Y[2],wide,'total','11.107',L(2),i>=2&&i<5?'+ 0.00739':'')+arr(X(0)+wide/2,Y[2]+bh,Y[3],L(3),'slope 1 ÷ 11.107 = 0.090')+box(X(0),Y[3],wide,'ln(total)','2.408',L(3),i>=3&&i<5?'+ 0.000665':'')+arr(X(0)+wide/2,Y[3]+bh,Y[4],L(4),'slope 1')+box(X(0),Y[4],wide,"loss = ln(total) − sat's score",'2.408',L(4),i===4?'+ 0.000665':'');
    const sx=X(2)+cw,rx=W-10,lit=i===5,c=lit?G:M;b+='<path d="M'+(sx+1)+' '+(Y[0]+bh/2)+'H'+rx+'V'+(Y[4]+bh/2)+'" fill="none" stroke="'+c+'" stroke-width="'+(lit?2.4:1.3)+'"/>'+MWD.arrow(rx,Y[4]+bh/2,sx+4,Y[4]+bh/2,c,lit?2.4:1.3)+T(rx-8,(Y[2]+Y[3])/2+bh/2-22,lit?'subtracted, slope −1':'subtracted',{a:'middle',fs:12.5,w:lit?700:500,fill:lit?'var(--ink)':M,rot:-90});
    b+=T(X(0)+wide/2,Y[4]+bh+26,i<4?(i===0?'':(on===0&&i>=1?'cat + 0.001':'')):i===4?'7.389 × 1 × 0.090 = 0.665':'1 × 1 × 0.090 − 1 = −0.910',{a:'middle',fs:16,w:700});
    el.innerHTML=MWD.svg(W,Y[4]+bh+38,b,'From the three scores through their powers, the total and its ln to the loss')},'Road');

  // 6b the outer product
  fixed('dg-opf',el=>{const b=MW.backward(MW.x,[MW.W],MW.oneHot(MW.y,3)).grads[0],g=[b[0][1],b[1][1],b[2][1]],wd=['cat','dog','sat'];
    MWD.draw(el,'blocks',{blocks:[{title:'q − y',sub:'one per word',M:g.map(v=>[v]),rows:wd,color:G},{title:'xᵀ',sub:'the counts',M:[[2,1]],cols:['cats','dogs'],before:'×',shade:false},{title:'gradient for W',sub:'one slope per weight',M:b,rows:wd,cols:['cats','dogs'],before:'=',color:G}],label:'The column q minus y times the row x gives the table of six slopes'})});

  // 7 the loss along one update, and the promise
  fixed('dg-lnf',el=>{const b=MW.backward(MW.x,[MW.W],MW.oneHot(MW.y,3)).grads,g2=b[0].flat().reduce((s,v)=>s+v*v,0),L=s=>MW.loss(MW.x,MW.update([MW.W],b,s),MW.oneHot(MW.y,3)),L0=L(0);
    MWD.draw(el,'plot',{height:H(el,250,280),xr:[0,1.05],yr:[-1.5,2.8],xTicks:[0,.2,.4,.6,.8,1],yTicks:[-1,0,1,2],xLabel:'step size η',yLabel:'loss after the update',legend:true,fns:[{f:L,name:'the real loss',color:B},{f:s=>L0-g2*s,name:'the promise',color:G,dash:true}],points:[0,.1,.3,1].map(s=>({x:s,y:L(s),label:f3(L(s)),color:B,dir:s?[1,-1]:[1,0]}))})});

  // 7b the same with the world's eight examples: a lowest point, then up again
  fixed('dg-l8f',el=>{const X=[[2,1],[2,1],[2,1],[2,1],[0,1],[0,1],[0,1],[0,1]],Y=[0,1,2,2,0,0,1,2].map(v=>MW.oneHot(v,3)),g=[MW.meanGrad(X,[MW.W],Y)[0]],L=s=>MW.meanLoss(X,MW.update([MW.W],g,s),Y);
    MWD.draw(el,'plot',{height:H(el,220,240),xr:[0,5.3],yr:[.9,2.6],xTicks:[0,1,2,3,4,5],yTicks:[1,1.5,2,2.5],xLabel:'step size η',yLabel:'average loss',fns:[{f:L,name:'average loss',color:B}],points:[0,.5,1.5,3,5].map(s=>({x:s,y:L(s),label:f3(L(s)),color:B,dir:s===1.5?[0,-1]:s===5?[-1,1]:s===3?[1,-1]:[1,1]})),label:'Average loss of eight examples after one update, against the step size'})});

  // 8 the error of a nudged slope
  fixed('dg-erf',el=>{const l=Math.log10,E=window.DGD.error;  // log10 of both on ordinary axes, then the tick -3 is written 1e-3
    MWD.draw(el,'plot',{height:H(el,280,380),xr:[-13.3,-.7],yr:[-12.4,-1.6],xTicks:[-13,-11,-9,-7,-5,-3,-1],yTicks:[-12,-10,-8,-6,-4,-2],xLabel:'size of the nudge (log axis)',yLabel:'error of the slope (log axis)',lines:[{pts:E.map(r=>[l(r[0]),l(r[1])]),name:'one-sided',color:M,dots:true},{pts:E.map(r=>[l(r[0]),l(r[2])]),name:'two-sided',color:B,dots:true}],vlines:[{x:-5,label:'0.00001',color:G}],label:'Error of one-sided and two-sided slopes against the size of the nudge'});
    el.innerHTML=el.innerHTML.replace(/>−(\d+)<\/text>/g,'>1e−$1</text>')});

  // 9 a corner and four level places
  const relu=w=>Math.max(0,w),K=[{f:relu,n:'relu(w)',x:0,t:'corner'},{f:relu,n:'relu(w)',x:-1,t:'flat, slope 0'},{f:w=>w*w,n:'w²',x:0,t:'bottom, slope 0'},{f:w=>-w*w,n:'−w²',x:0,t:'top, slope 0'},{f:w=>w*w*w,n:'w³',x:0,t:'pause, slope 0'}];
  add('dg-kkc','dg-kkk','sx-kk',5,i=>{const el=$('dg-kkf'),c=K[i],y=c.f(c.x);
    MWD.draw(el,'plot',{height:H(el,240,320),xr:[-2,2],yr:i===3?[-2.6,1.4]:i===4?[-2.4,2.4]:[-1.2,2.6],xTicks:[-2,-1,0,1,2],yTicks:[-2,-1,0,1,2].filter(v=>i>2||v>-2),xLabel:'w',legend:true,fns:[{f:c.f,name:c.n,color:B}],
      lines:i===0?[{pts:[[-.9,0],[0,0]],color:G,name:'slope 0 from the left',w:4.5},{pts:[[0,0],[.9,.9]],color:'var(--c4)',name:'slope 1 from the right',w:4.5}]:[],tangents:i?[{x:c.x,y,slope:0,span:1.2,color:G}]:[],points:[{x:c.x,y,label:c.t,color:B,dir:i===3?[1,-1]:[1,1]}],label:c.n+': '+c.t})},'Places');

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};
  RD.onRender(redraw);RD.onResize(redraw);
})();
