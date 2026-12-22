// The flat figures of lesson 10. Planes, blocks and curves come from the course's shared drawings (MWD). The bowls are computed here; the runs on the
// eight examples and on the grown model are in GDD (written by src/compute.py).
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),D=window.GDD,stat=[],anims=[],B='var(--c1)',O='var(--c2)',G='var(--c3)',U='var(--c4)',M='var(--mute)',I='var(--ink)';
  const strip=$('gd-strip');if(strip)strip.innerHTML=MWD.strip({lesson:10});
  const fig=(id,f)=>stat.push(()=>{const el=$(id);if(el)f(el)}),pts=(a,k)=>a.slice(0,k||1e9).map((v,i)=>[i,v]);

  // start: three step sizes
  fig('gd-stf',el=>MWD.draw(el,'plot',{height:300,xr:[0,40],yr:[1,1.7],xTicks:[0,10,20,30,40],xLabel:'updates',yLabel:'average loss',hlines:[{y:1.0397,label:'lowest possible, 1.040'}],
    lines:[{pts:pts(D.gap['1']),name:'step 1',color:G},{pts:pts(D.gap['2']),name:'step 2',color:B},{pts:pts(D.gap['2.5']),name:'step 2.5',color:O}],label:'Loss after each update for steps 1, 2 and 2.5'}));

  // 1: w cubed and its slope
  fig('gd-sef',el=>MWD.draw(el,'plot',{height:210,xr:[0,2],yr:[-.5,6],xLabel:'w',yLabel:'w³',fns:[{f:w=>w*w*w,color:B}],tangents:[.5,1,1.5].map(w=>({x:w,y:w*w*w,slope:3*w*w,span:w>1.2?.5:.7,color:M})),points:[{x:.5,y:.125,label:'slope 0.75',dir:[0,-1]},{x:1,y:1,label:'slope 3',dir:[-1,-1]},{x:1.5,y:3.375,label:'slope 6.75',dir:[-1,-1]}],label:'The curve w cubed with three tangents'}));
  fig('gd-se2',el=>MWD.draw(el,'plot',{height:210,xr:[0,2],yr:[-1,12],xLabel:'w',yLabel:'slope, 3w²',fns:[{f:w=>3*w*w,color:B}],tangents:[{x:1,y:3,slope:6,span:1.1,color:O}],points:[{x:.5,y:.75,color:M},{x:1,y:3,label:'steepness 6',dir:[-1,-1]},{x:1.5,y:6.75,color:M}],label:'The slope of w cubed, and its tangent at 1'}));

  // 2: line, bowl, real
  fig('gd-taf',el=>MWD.draw(el,'plot',{height:330,xr:[0,4],yr:[0,2],xTicks:[0,1,2,3,4],xLabel:'step η',yLabel:'loss after one update',fns:[{f:e=>1.62831-.496421*e,name:'line',color:M,dash:true},{f:e=>1.62831-.496421*e+.0960845*e*e,name:'bowl',color:O}],lines:[{pts:D.one,name:'real loss',color:B}],
    points:[{x:0,y:1.62831},{x:1.464,y:1.2236,label:'lowest at 1.46',color:B,dir:[1,-1]},{x:2.583,y:.9871,label:'lowest at 2.58',color:O,dir:[0,1]}],label:'Loss after one update: the line, the bowl and the real loss'}));

  // 3: the one-weight bowl
  const ET=[.1,.25,.4,.5,.6];
  if($('gd-lic'))anims.push(RD.anim({card:'gd-lic',ctl:'gd-lik',list:'sx-gd-li',n:5,ms:5000,label:'Step size',draw:i=>{const k=1-4*ET[i],p=[1];for(let j=0;j<4;j++)p.push(p[j]*k);
    const big=i===4,R=big?4.2:1.3,Y=big?33:3.3,q=p.map(w=>[w,2*w*w]);
    MWD.draw($('gd-lif'),'plot',{height:330,xr:[-R,R],yr:[-.04*Y,Y],xLabel:'w',yLabel:'2w²',fns:[{f:w=>2*w*w,color:M}],lines:[{pts:q,color:i>3?O:B,w:1.6}],
      points:q.map((v,j)=>({x:v[0],y:v[1],color:j?(i>3?O:B):I,label:j===0?'start':j===1?'1':j===2&&i!==3&&i!==1?'2':j===4&&i>3?'4':j===3&&i>3?'3':'',dir:[v[0]<0?-1:1,-.4]})),label:'Step '+ET[i]+' on the bowl: '+p.map(v=>MWD.fmt(v,3)).join(', ')})}}));

  // 4: columns of the Hessian
  if($('gd-hec'))anims.push(RD.anim({card:'gd-hec',ctl:'gd-hek',list:'sx-gd-he',n:4,ms:5200,label:'Hessian, column by column',draw:i=>{const c=v=>v.map(x=>[x]),b=(title,sub,M,o)=>Object.assign({title,sub,M,shade:false,digits:0},o);
    const s=[[b('weights','where you stand',c([1,1])),b('gradient','slopes for a, b',c([0,6]),{before:'→',color:B})],
      [b('gradient','at (2, 1)',c([4,2]),{color:B}),b('gradient','at (1, 1)',c([0,6]),{before:'−',color:B}),b('column 1','change for a',c([4,-4]),{before:'=',color:O,hl:[[0,0],[1,0]]})],
      [b('gradient','at (1, 2)',c([-4,16]),{color:B}),b('gradient','at (1, 1)',c([0,6]),{before:'−',color:B}),b('column 2','change for b',c([-4,10]),{before:'=',color:O,hl:[[0,0],[1,0]]})],
      [b('column 1','per unit of a',c([4,-4]),{color:O}),b('column 2','per unit of b',c([-4,10]),{color:O}),b('H','the Hessian',[[4,-4],[-4,10]],{before:'→',color:G,hl:[[0,1],[1,0]]})]][i];
    MWD.draw($('gd-hef'),'blocks',{dim:false,blocks:s,label:['At (1, 1) the gradient is (0, 6)','Moving a by 1 changes the gradient by (4, -4)','Moving b by 1 changes it by (-4, 10)','The two columns make the Hessian'][i]})}}));

  // 5: around the limit, and the curvature along the bounce
  const sci=el=>{[...el.querySelectorAll('text')].forEach(t=>{const v={'1':'1','0.01':'0.01','0.0001':'10⁻⁴','0.000001':'10⁻⁶','0.0000':'10⁻⁶','0.000':'10⁻⁶'}[t.textContent];if(v&&t.getAttribute('text-anchor')==='end')t.textContent=v})};
  fig('gd-tof',el=>{MWD.draw(el,'plot',{height:310,logX:true,logY:true,xr:[1,1000],yr:[1e-6,1],xTicks:[1,10,100,1000],yTicks:[1e-6,1e-4,.01,1],xLabel:'updates',yLabel:'above the lowest loss',lines:[['2',B],['2.06',G],['2.07',U],['2.5',O]].map(q=>({pts:D.long[q[0]],name:'step '+q[0],color:q[1]})),label:'Height above the lowest loss for steps 2, 2.06, 2.07 and 2.5'});sci(el)});
  fig('gd-bof',el=>MWD.draw(el,'plot',{height:210,xr:[0,1],yr:[0,1.1],yTicks:[0,.5,1],xTicks:[0,.5,1],xLabel:'from one end of the bounce to the other',yLabel:'curvature',lines:[{pts:D.bounce,color:O}],hlines:[{y:.8,label:'average 0.80 = 2 ÷ 2.5'}],areas:[],label:'Curvature between the two ends of the bounce'}));

  // 6 and 7: the ravine from above
  const ring=h=>{const p=[];for(let k=0;k<72;k++){const t=k*Math.PI/36;p.push([Math.sqrt(2*h)*Math.cos(t),Math.sqrt(2*h/10)*Math.sin(t)])}return{poly:p,color:M}};
  const walk=(e,b,n)=>{let w=[10,1],v=[0,0];const o=[w];for(let k=0;k<n;k++){v=[b*v[0]+w[0],b*v[1]+10*w[1]];w=[w[0]-e*v[0],w[1]-e*v[1]];o.push(w)}return o};
  // both axes have the same scale: the ravine is as narrow as it looks
  const ravine=(el,paths,label,yr)=>{const W=RD.width(el),x0=34,pw=W-x0-10,xr=[-2,11],u=pw/(xr[1]-xr[0]),uy=u,H=(yr[1]-yr[0])*uy,X=a=>x0+(a-xr[0])*u,Y=b=>8+(yr[1]-b)*uy,n=v=>v.toFixed(1);let s='<clipPath id="'+el.id+'-c"><rect x="'+x0+'" y="8" width="'+n(pw)+'" height="'+n(H)+'"/></clipPath><rect x="'+x0+'" y="8" width="'+n(pw)+'" height="'+n(H)+'" fill="none" stroke="var(--line)"/>';
    for(const b of W<460?[-2,0,2]:[-2,-1,0,1,2])if(b>=yr[0]&&b<=yr[1])s+=MWD.text(x0-6,Y(b)+4,String(b).replace('-','−'),{a:'end',fs:11,fill:M});for(const a of [0,2,4,6,8,10])s+=MWD.text(X(a),H+24,String(a),{a:'middle',fs:11,fill:M});
    s+=MWD.text(x0+pw/2,H+42,'a, along the ravine',{a:'middle',fs:12,fill:M})+'<g transform="translate(11 '+n(8+H/2)+') rotate(-90)">'+MWD.text(0,0,'b, across',{a:'middle',fs:12,fill:M})+'</g><g clip-path="url(#'+el.id+'-c)">';
    for(const h of [5,20,55,110])s+='<path d="'+ring(h).poly.map((p,i)=>(i?'L':'M')+n(X(p[0]))+' '+n(Y(p[1]))).join('')+'Z" fill="'+M+'" fill-opacity=".05" stroke="'+M+'" stroke-opacity=".55"/>';
    for(const p of paths){s+='<path d="'+p.w.map((q,i)=>(i?'L':'M')+n(X(q[0]))+' '+n(Y(q[1]))).join('')+'" fill="none" stroke="'+p.color+'" stroke-width="2"/>';p.w.forEach((q,i)=>{s+='<circle cx="'+n(X(q[0]))+'" cy="'+n(Y(q[1]))+'" r="'+(i?3.4:5)+'" fill="'+(i?p.color:I)+'"/>'})}
    s+='<circle cx="'+n(X(0))+'" cy="'+n(Y(0))+'" r="5" fill="'+G+'" stroke="var(--card)" stroke-width="2"/></g><g class="hl">'+MWD.text(X(0),Y(0)+20,'bottom',{a:'middle',fs:12,w:600})+MWD.text(X(10),Y(1)-10,'start',{a:'middle',fs:12,w:600})+'</g>';el.innerHTML=MWD.svg(W,H+48,s,label)};
  if($('gd-coc'))anims.push(RD.anim({card:'gd-coc',ctl:'gd-cok',list:'sx-gd-co',n:4,ms:5000,label:'Step size on the ravine',draw:i=>{const e=[0,.1,2/11,.21][i];ravine($('gd-cof'),[{w:i?walk(e,0,i>2?9:23):[[10,1]],color:i>2?O:B}],['The ravine from above','Step 0.1: b is gone at once, a creeps','Step 2/11: a shrinking zigzag','Step 0.21: a growing zigzag'][i],[-2.6,2.6])}}));
  fig('gd-mof',el=>ravine(el,[{w:walk(.2,0,12),color:O},{w:walk(.2,.5,12),color:B}],'Step 0.2 without momentum bounces; with momentum 0.5 it settles',[-1.9,1.9]));
  fig('gd-mo2',el=>MWD.draw(el,'plot',{height:200,xr:[0,30],yr:[1,1.7],xTicks:[0,10,20,30],xLabel:'updates',yLabel:'average loss',lines:[{pts:pts(D.mom.plain,31),name:'no momentum',color:O},{pts:pts(D.mom.momentum,31),name:'β = 0.5',color:B}],label:'Step 2.5 on the eight examples without and with momentum'}));

  // 8: the grown model around its limit
  fig('gd-hvf',el=>{if(D.grown)MWD.draw(el,'plot',{height:320,xr:[0,60],yr:[2.4,4.4],xTicks:[0,20,40,60],xLabel:'updates',yLabel:'loss',lines:[{pts:pts(D.grown['4']),name:'4 times the limit',color:O,w:1.6},{pts:pts(D.grown['1.5']),name:'1.5 times',color:U},{pts:pts(D.grown['0.9']),name:'0.9 times',color:B}],label:'The grown model just below and above its predicted limit'})});

  const redraw=()=>{stat.forEach(f=>{try{f()}catch(e){window.__jsErr&&__jsErr(e.message)}});anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
