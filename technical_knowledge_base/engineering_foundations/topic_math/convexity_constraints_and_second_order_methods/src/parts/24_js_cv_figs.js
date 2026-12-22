// The flat figures of lesson 11. Curves come from the course's shared drawings (MWD); the maps are drawn here with the same scale on both axes.
// The runs on the eight examples are in CVD (written by src/compute.py).
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),D=window.CVD,stat=[],anims=[],B='var(--c1)',O='var(--c2)',G='var(--c3)',U='var(--c4)',M='var(--mute)',I='var(--ink)',n=v=>v.toFixed(1);
  const strip=$('cv-strip');if(strip)strip.innerHTML=MWD.strip({lesson:11});
  const fig=(id,f)=>stat.push(()=>{const el=$(id);if(el)f(el)}),pts=a=>a.map((v,i)=>[i,v]);

  // start: five people, two models
  const C5=[B,O,G,U,'var(--c5)'];
  fig('cv-stf',el=>MWD.draw(el,'plot',{height:210,xr:[0,40],yr:[1,3.2],xTicks:[0,10,20,30,40],yTicks:[1,2,3],xLabel:'updates',yLabel:'average loss',lines:D.one.map((a,i)=>({pts:pts(a),color:C5[i]})),hlines:[{y:1.0397,label:''}],label:'Five starts of the three-word model, all ending at 1.040'}));
  fig('cv-st2',el=>MWD.draw(el,'plot',{height:270,xr:[0,200],yr:[1.02,1.2],xTicks:[0,50,100,150,200],yTicks:[1.05,1.1,1.15,1.2],xLabel:'updates',yLabel:'average loss',lines:[0,1,2,3,4].map(i=>({pts:pts(D.two[i]),color:C5[i]})),hlines:[{y:1.0397,label:'1.040'},{y:1.0692,label:'1.069'},{y:1.0986,label:'1.099'}],label:'Five starts of the two-layer model, ending at 1.040, 1.069 and 1.099'}));

  // 1: chords
  if($('cv-chc'))anims.push(RD.anim({card:'cv-chc',ctl:'cv-chk',list:'sx-cv-ch',n:4,ms:5000,label:'Chord',draw:i=>{const el=$('cv-chf');
    if(i<3)MWD.draw(el,'plot',{height:330,xr:[-2,3.4],yr:[-.6,10],xTicks:[-2,-1,0,1,2,3],xLabel:'w',yLabel:'w²',fns:[{f:w=>w*w,color:B}],lines:[{pts:[[-1,1],[3,9]],color:O}].concat(i?[{pts:[[i===1?1:0,i===1?1:0],[i===1?1:0,i===1?5:3]],color:M,dash:true}]:[]),
      points:[{x:-1,y:1,label:'A, height 1',color:I,dir:[-1,1]},{x:3,y:9,label:'B, height 9',color:I,dir:[-1,-1]}].concat(i===1?[{x:1,y:5,label:'chord 5',color:O,dir:[-1,-1]},{x:1,y:1,label:'graph 1',color:B,dir:[1,1]}]:i===2?[{x:0,y:3,label:'chord 3',color:O,dir:[-1,-1]},{x:0,y:0,label:'graph 0',color:B,dir:[1,-1]}]:[]),label:'The graph of w squared and the chord from -1 to 3'});
    else MWD.draw(el,'plot',{height:330,xr:[-1.5,1.5],yr:[-.15,1.6],xTicks:[-1,0,1],yTicks:[0,.5,1,1.5],xLabel:'both weights, a = b',yLabel:'loss',fns:[{f:t=>(t*t-1)*(t*t-1),color:B}],lines:[{pts:[[-1,0],[1,0]],color:O},{pts:[[0,0],[0,1]],color:M,dash:true}],points:[{x:-1,y:0,label:'(−1, −1)',color:I,dir:[-1,-1]},{x:1,y:0,label:'(1, 1)',color:I,dir:[1,-1]},{x:0,y:0,label:'chord 0',color:O,dir:[1,-1]},{x:0,y:1,label:'graph 1',color:B,dir:[1,-1]}],label:'Two valleys: the chord runs below the graph'})}}));

  // 2: the real losses along a line between two weight tables
  const T=[0,.5,1],mid=(a)=>a[30][1];
  fig('cv-lif',el=>MWD.draw(el,'plot',{height:230,xr:[-.25,1.25],yr:[1,4],xTicks:T,yTicks:[1,2,3,4],xLabel:'share of the second table',yLabel:'loss',lines:[{pts:D.line,color:B},{pts:[[0,1.6283],[1,3.1294]],color:O}],points:[{x:0,y:1.6283,color:I},{x:1,y:3.1294,color:I},{x:.5,y:2.379,color:O,label:'chord',dir:[-1,-1]},{x:.5,y:2.052,color:B,label:'loss',dir:[1,1]}],label:'The three-word loss stays under its chord'}));
  fig('cv-li2',el=>MWD.draw(el,'plot',{height:230,xr:[-.25,1.25],yr:[1.02,1.12],xTicks:T,yTicks:[1.02,1.04,1.06,1.08,1.1],xLabel:'share of the twin',yLabel:'loss',lines:[{pts:D.twin,color:B},{pts:[[0,1.03972],[1,1.03972]],color:O}],points:[{x:0,y:1.03972,color:I,label:'copy',dir:[1,1]},{x:1,y:1.03972,color:I,label:'twin',dir:[1,1]},{x:.5,y:1.03972,color:O,label:'chord',dir:[0,1]},{x:.5,y:1.0962,color:B,label:'loss',dir:[1,-1]}],label:'The two-layer loss rises above the chord between a model and its twin'}));

  // 3: flat means lowest; no lowest point
  fig('cv-glf',el=>{const h=x=>3-1.1*x+.15*x*x;MWD.draw(el,'plot',{height:230,xr:[-.6,5],yr:[0,4],xTicks:[0,1,2,3,4],yTicks:[0,1,2,3,4],xLabel:'distance from A',yLabel:'height',fns:[{f:h,color:B}],lines:[{pts:[[0,3],[4,1]],color:O}],points:[{x:0,y:3,label:'A',color:I,dir:[1,-1]},{x:4,y:1,label:'B',color:I,dir:[1,-1]}],label:'A convex graph from A at height 3 to B at height 1, below its chord'})});
  fig('cv-gl2',el=>MWD.draw(el,'plot',{height:190,xr:[-1,6],yr:[0,2.8],xTicks:[0,2,4,6],yTicks:[0,1,2],xLabel:'w',yLabel:'',fns:[{f:w=>Math.exp(-w),color:B}],label:'A falling convex curve that never reaches 0'}));

  // maps with equal scales. o: xr, yr, xt, yt, xl, yl, rings [{cx,cy,rx,ry,rot,c}], body(X,Y) -> svg
  const map=(el,o)=>{const W=RD.width(el),x0=38,sc=Math.min((W-x0-12)/(o.xr[1]-o.xr[0]),(o.maxH||360)/(o.yr[1]-o.yr[0])),pw=sc*(o.xr[1]-o.xr[0]),H=sc*(o.yr[1]-o.yr[0]),X=a=>x0+(a-o.xr[0])*sc,Y=b=>8+(o.yr[1]-b)*sc,cid=el.id+'-c';
    let s='<clipPath id="'+cid+'"><rect x="'+x0+'" y="8" width="'+n(pw)+'" height="'+n(H)+'"/></clipPath><rect x="'+x0+'" y="8" width="'+n(pw)+'" height="'+n(H)+'" fill="none" stroke="var(--line)"/>';
    for(const a of o.xt)s+=MWD.text(X(a),H+24,MWD.fmt(a),{a:'middle',fs:11,fill:M});for(const b of o.yt)s+=MWD.text(x0-6,Y(b)+4,MWD.fmt(b),{a:'end',fs:11,fill:M});
    s+=MWD.text(x0+pw/2,H+42,o.xl,{a:'middle',fs:12,fill:M})+'<g transform="translate(11 '+n(8+H/2)+') rotate(-90)">'+MWD.text(0,0,o.yl,{a:'middle',fs:12,fill:M})+'</g><g clip-path="url(#'+cid+')">';
    for(const r of o.rings){let d='';for(let k=0;k<=90;k++){const t=k*Math.PI/45,u=r.rx*Math.cos(t),v=r.ry*Math.sin(t),c=Math.cos(r.rot||0),q=Math.sin(r.rot||0);d+=(k?'L':'M')+n(X(r.cx+u*c-v*q))+' '+n(Y(r.cy+u*q+v*c))}s+='<path d="'+d+'Z" fill="'+(r.c||M)+'" fill-opacity="'+(r.fo===undefined?.04:r.fo)+'" stroke="'+(r.c||M)+'" stroke-opacity="'+(r.c?1:.5)+'" stroke-width="'+(r.w||1)+'"/>'}
    s+=o.body(X,Y,sc)+'</g>';el.innerHTML=MWD.svg(x0+pw+10,H+48,s,o.label)};
  const dot=(X,Y,a,b,c,r)=>'<circle cx="'+n(X(a))+'" cy="'+n(Y(b))+'" r="'+(r||5)+'" fill="'+c+'" stroke="var(--card)" stroke-width="1.5"/>',tx=(X,Y,a,b,s,dx,dy,an,c)=>'<g class="hl">'+MWD.text(X(a)+dx,Y(b)+dy,s,{a:an||'middle',fs:12.5,w:600,fill:c||I})+'</g>';
  const arrow=(X,Y,a,b,da,db,c)=>{const x=X(a),y=Y(b),x2=X(a+da),y2=Y(b+db),t=Math.atan2(y2-y,x2-x),h=9;return '<path d="M'+n(x)+' '+n(y)+'L'+n(x2)+' '+n(y2)+'" stroke="'+c+'" stroke-width="2.4" fill="none"/><path d="M'+n(x2)+' '+n(y2)+'L'+n(x2-h*Math.cos(t-.45))+' '+n(y2-h*Math.sin(t-.45))+'L'+n(x2-h*Math.cos(t+.45))+' '+n(y2-h*Math.sin(t+.45))+'Z" fill="'+c+'"/>'};
  const line=(X,Y,p,c,w,dash)=>'<path d="'+p.map((q,i)=>(i?'L':'M')+n(X(q[0]))+' '+n(Y(q[1]))).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(w||2)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';

  // 4: the budget line. The arrow is minus the gradient (the way down), a tenth of its length
  const P=[null,[1,2],[3,0],[2,1]];
  if($('cv-coc'))anims.push(RD.anim({card:'cv-coc',ctl:'cv-cok',list:'sx-cv-co',n:4,ms:5600,label:'Along the budget line',draw:i=>{const hs=[1.5,5,12,16,28];
    map($('cv-cof'),{xr:[-.6,7],yr:[-1.3,4.3],xt:[0,1,2,3,4,5,6],yt:[-1,0,1,2,3,4],xl:'a',yl:'b',rings:hs.map(h=>({cx:5,cy:2,rx:Math.sqrt(h),ry:Math.sqrt(h/3),fo:.03,c:i===3&&h===12?B:i>0&&i<3&&h===16?B:undefined,w:1.8})),label:['The loss from above and the line a + b = 3','At (1, 2) the way down points along the line','At (3, 0) the way down points back','At (2, 1) the ring touches the line'][i],
      body:(X,Y)=>{let s=line(X,Y,[[-1,4],[4.6,-1.6]],'var(--c3)',3)+dot(X,Y,5,2,I)+tx(X,Y,5,2,'bottom, loss 0',0,-10,'middle')+tx(X,Y,0,3,'a + b = 3',10,-4,'start',G);const p=P[i];if(p){if(i===3)s+=arrow(X,Y,p[0],p[1],1.7,1.7,'var(--c4)')+tx(X,Y,p[0]+1.7,p[1]+1.7,'gradient of used',-8,-6,'end','var(--c4)');const g=[-2*(p[0]-5)/10,-6*(p[1]-2)/10];s+=arrow(X,Y,p[0],p[1],g[0]*1.3,g[1]*1.3,O)+dot(X,Y,p[0],p[1],I,5.5)+tx(X,Y,p[0],p[1],'loss '+(i===3?12:16),-10,18,'end');
        if(i===3)s+=tx(X,Y,p[0]+.78,p[1]+.78,'way down',10,8,'start',O)}return s}})}}));

  // 5: price of the budget
  fig('cv-muf',el=>{const f=c=>c<7?.75*(7-c)*(7-c):0;MWD.draw(el,'plot',{height:330,xr:[0,9],yr:[-1,30],xTicks:[1,3,5,7,9],yTicks:[0,3,12,27],xLabel:'budget',yLabel:'best loss',fns:[{f,color:B}],tangents:[{x:3,y:12,slope:-6,span:1.9,color:O}],points:[{x:1,y:27,label:'price 9',dir:[1,-1]},{x:3,y:12,label:'price 6',dir:[1,-1]},{x:5,y:3,label:'price 3',dir:[1,-1]},{x:7,y:0,label:'price 0',dir:[1,-1]}],label:'The best loss falls with the budget; its slope at 3 is -6'})});

  // 6: the disc. error = 0.06 + 5u^2 + 4uv + 2v^2 around (0.6, 0.5); eigenvalues of [5 2; 2 2] are 6 and 1, axes (2, 1) and (1, -2)
  const K=[[.2,.38353,.23001,4.23,.67386],[.43265,.54286,.37143,1,.13878],[1,.6,.5,0,.06]],rot=Math.atan2(1,2);
  if($('cv-kkc'))anims.push(RD.anim({card:'cv-kkc',ctl:'cv-kkk',list:'sx-cv-kk',n:3,ms:5600,label:'Limit on the squared length',draw:i=>{const k=K[i],ring=(e,c)=>({cx:.6,cy:.5,rx:Math.sqrt((e-.06)/6),ry:Math.sqrt(e-.06),rot,fo:.03,c,w:1.8});
    map($('cv-kkf'),{xr:[-.35,1.3],yr:[-.35,1.25],xt:[0,.5,1],yt:[0,.5,1],xl:'w₁, seconds per "cat"',yl:'w₂, seconds per "dog"',maxH:380,rings:[{cx:0,cy:0,rx:Math.sqrt(k[0]),ry:Math.sqrt(k[0]),c:O,fo:.1,w:2.2},ring(.1),ring(.3),ring(1.1)].concat(i<2?[ring(k[4],B)]:[]),label:'Limit '+k[0].toFixed(3)+', best weights ('+k[1].toFixed(3)+', '+k[2].toFixed(3)+'), price '+k[3],
      body:(X,Y)=>dot(X,Y,.6,.5,G)+(i<2?tx(X,Y,.6,.5,'free answer',9,-6,'start'):'')+dot(X,Y,k[1],k[2],I,5.5)+tx(X,Y,k[1],k[2],'price '+MWD.fmt(k[3],2),i<2?-9:9,i<2?18:-8,i<2?'end':'start')+tx(X,Y,0,0,'limit '+MWD.fmt(k[0],3),0,4,'middle',O)})}}));

  // 7: the turned bowl 2a^2 - 4ab + 5b^2 with the jump split along its eigenvectors (2, 1) and (1, -2), curvatures 2 and 12; and the first jump
  fig('cv-nwf',el=>{const w=[[3,-1]];for(let k=0;k<14;k++){const [a,b]=w[k];w.push([a-(4*a-4*b)/7,b-(-4*a+10*b)/7])}
    map(el,{xr:[-1.2,4],yr:[-1.6,2.5],xt:[-1,0,1,2,3],yt:[-1,0,1,2],xl:'a',yl:'b',maxH:350,rings:[1,5,15,35].map(h=>({cx:0,cy:0,rx:Math.sqrt(h),ry:Math.sqrt(h/6),rot:Math.atan2(1,2)})),label:"Newton's jump from (3, -1) to (0, 0) is minus (1, -2) and minus (2, 1); plain descent zigzags",body:(X,Y)=>line(X,Y,w,O,1.6)+w.slice(1).map(q=>dot(X,Y,q[0],q[1],O,3)).join('')+arrow(X,Y,3,-1,-1,2,U)+arrow(X,Y,2,1,-1.93,-.965,U)+arrow(X,Y,3,-1,-2.92,.973,B)+dot(X,Y,0,0,G)+dot(X,Y,3,-1,I)+tx(X,Y,3,-1,'start (3, −1)',0,20)+tx(X,Y,0,0,'bottom',-8,-10,'end')+tx(X,Y,2.5,0,'−(1, −2)',10,4,'start',U)+tx(X,Y,1.25,.62,'−(2, 1)',0,-10,'middle',U)})});
  fig('cv-nw2',el=>MWD.draw(el,'plot',{height:260,xr:[0,1.1],yr:[.5,2.6],xTicks:[0,.5,1],yTicks:[.5,1,1.5,2,2.5],xLabel:'part of the jump',yLabel:'loss',hlines:[{y:1.0397,label:'lowest possible, 1.040'}],lines:[{pts:D.jump.map(q=>[q[0],q[1]]),name:'real loss',color:B},{pts:D.jump.map(q=>[q[0],q[2]]),name:'the bowl',color:O}],points:[{x:1,y:2.1726,color:B,label:'2.173',dir:[-1,-1]},{x:1,y:.6388,color:O,label:'0.639',dir:[-1,1]},{x:.5,y:1.1344,color:B,label:'1.134',dir:[0,-1]}],label:'Along the first jump the bowl falls to 0.639, the real loss rises to 2.173'}));

  // 8: the race
  // the shared plot writes very small ticks as 0.0000; they come in the order of yTicks, lowest first
  const sci=el=>{const small=['10⁻⁸','10⁻⁶','10⁻⁴'];el.querySelectorAll('text').forEach(t=>{if(t.getAttribute('text-anchor')==='end'&&/^0\.000/.test(t.textContent)&&small.length)t.textContent=small.shift()})};
  fig('cv-raf',el=>{MWD.draw(el,'plot',{height:320,logY:true,xr:[0,40],yr:[1e-8,1],xTicks:[0,10,20,30,40],yTicks:[1e-8,1e-6,1e-4,.01,1],xLabel:'updates',yLabel:'above the lowest loss',lines:[{pts:pts(D.race.gd).filter(q=>q[1]>1e-9),name:'descent',color:O},{pts:pts(D.race.lbfgs).filter(q=>q[1]>1e-9),name:'L-BFGS',color:G},{pts:pts(D.race.newton).filter(q=>q[1]>1e-11),name:'Newton',color:B}],label:'Height above the lowest loss for three methods'});sci(el)});

  const redraw=()=>{stat.forEach(f=>{try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}});anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
