// The figures of lesson 3. Plots and bars come from the course's shared drawings (MLW); numbers from 23_js_ev_data.js (EVD) and MLW.DATA.
(function(){
  if(!window.MLW||!window.RD||!window.EVD)return;const $=id=>document.getElementById(id),T=MLW.text,F=(v,d)=>MLW.fmt(v,d),D=window.EVD,r1=v=>v.toFixed(1),O='var(--c2)',B='var(--c1)',M4='var(--c4)';
  const strip=$('ev-strip');if(strip)strip.innerHTML=MLW.strip({lesson:3});const pl=$('ev-place');if(pl)pl.textContent=MLW.place(3);
  const stat=[],anims=[],big=(k,v,d)=>'<div><div class="k">'+k+'</div><div class="v">'+v+'</div>'+(d?'<div class="k">'+d+'</div>':'')+'</div>';
  const E=MLW.DATA.messages.map(m=>({who:m.who,u:m.urgent,z:m.hours+2*m.marks-8})).sort((a,b)=>b.z-a.z);
  const mark=(x,y,u,r)=>u?'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+O+'"/>':'<rect x="'+r1(x-r*.9)+'" y="'+r1(y-r*.9)+'" width="'+r1(r*1.8)+'" height="'+r1(r*1.8)+'" rx="1.5" fill="'+B+'"/>';
  const key=x=>mark(x+7,11,1,5.5)+T(x+18,15,'urgent',{fs:12})+mark(x+84,11,0,5.5)+T(x+95,15,'not urgent',{fs:12});
  const count=t=>{const c={tp:0,fp:0,fn:0,tn:0};E.forEach(e=>c[e.z>t?(e.u?'tp':'fp'):(e.u?'fn':'tn')]++);return c};
  // 1 accuracy and share found
  const who=['silent program','plain line','better line'];
  stat.push(()=>{const a=$('ev-acf1'),b=$('ev-acf2');if(a)MLW.draw(a,'bars',{names:who,values:[.822,.838,.905],digits:3,max:1,label:'Accuracy: 0.822, 0.838, 0.905'});if(b)MLW.draw(b,'bars',{names:who,values:[0,.136,.638],digits:3,max:1,label:'Share of the urgent messages found: 0, 0.136, 0.638'})});
  // 2 eight messages, four boxes
  if($('ev-fck')){const BX=[['tp','true positives','called, and urgent',0,0],['fp','false positives','called, but not urgent',0,1],['fn','false negatives','not called, but urgent',1,0],['tn','true negatives','not called, not urgent',1,1]],at={tp:1,fp:2,fn:3,tn:4};
    anims.push(RD.anim({card:'ev-fc',ctl:'ev-fck',list:'sx-fc',n:5,ms:4200,label:'Sorting eight messages into the four counts',draw:i=>{const el=$('ev-fcf'),W=RD.width(el),x0=0,y0=24,top=92,bw=(W-10)/2,bh=112;let s=key(0),cw=W/8;
      E.forEach((e,k)=>{const c=e.z>0?(e.u?'tp':'fp'):(e.u?'fn':'tn'),done=i>=at[c],x=cw*(k+.5);s+='<g opacity="'+(done?.25:1)+'">'+mark(x,y0+16,e.u,6)+T(x,y0+38,W<420?e.who.slice(0,3):e.who,{a:'middle',fs:12})+T(x,y0+54,F(e.z,0),{a:'middle',fs:12,fill:'var(--mute)'})+'</g>'});
      s+=MLW.line(W/2,y0+2,W/2,y0+58,'var(--ink)',1.6,true);
      BX.forEach(([c,n,d,col,row])=>{const x=col*(bw+10),y=top+row*(bh+10),on=i>=at[c],g=E.filter(e=>(e.z>0?(e.u?'tp':'fp'):(e.u?'fn':'tn'))===c),ok=c==='tp'||c==='tn';
        s+='<rect x="'+r1(x+1)+'" y="'+y+'" width="'+r1(bw-2)+'" height="'+bh+'" rx="9" fill="'+(on?(ok?'var(--open2)':'var(--hl)'):'var(--soft)')+'" stroke="'+(i===at[c]?'var(--ink)':'var(--line)')+'" stroke-width="'+(i===at[c]?1.8:1)+'"/>'+T(x+12,y+21,n,{fs:13,w:600})+T(x+12,y+38,d,{fs:12,fill:'var(--mute)'});
        if(on){s+='<g class="'+(i===at[c]?'rd-new':'')+'">'+T(x+bw-14,y+24,String(g.length),{a:'end',fs:20,w:700});const pw=Math.min(66,(bw-20)/Math.max(2,g.length>2?2:g.length));g.forEach((e,k)=>{const px=x+18+(k%2)*Math.max(pw,58),py=y+59+Math.floor(k/2)*24;s+=mark(px,py,e.u,5.5)+T(px+11,py+4,e.who,{fs:12})});if(!g.length)s+=T(x+12,y+64,'nobody',{fs:12,fill:'var(--mute)'});s+='</g>'}});
      el.innerHTML=MLW.svg(W,top+2*bh+14,s,'The eight messages in order of their scores, and the four boxes; '+['none filled yet','true positives: 3','false positives: 1','false negatives: 0','true negatives: 4'][i])}}))}
  // 3 a threshold on the scores
  function f3(){const el=$('ev-tf');if(!el)return;const t=+$('ev-t').value,W=RD.width(el),X=v=>18+(v+6.4)/12.8*(W-36),y=74,c=count(t);$('ev-tv').textContent=F(t,1);
    let s=key(0)+'<rect x="'+r1(X(t))+'" y="30" width="'+r1(W-18-X(t))+'" height="66" fill="'+O+'" fill-opacity=".12"/>'+MLW.line(18,y+22,W-18,y+22,'var(--mute)',1.2);for(let v=-6;v<=6;v+=2)s+=MLW.line(X(v),y+22,X(v),y+27,'var(--mute)',1)+T(X(v),y+40,F(v,0),{a:'middle',fs:12,fill:'var(--mute)'});
    E.forEach((e,k)=>{const wrong=(e.z>t)!==!!e.u;s+=mark(X(e.z),y,e.u,7)+(wrong?'<circle cx="'+r1(X(e.z))+'" cy="'+y+'" r="12" fill="none" stroke="var(--bad)" stroke-width="2.2"/>':'')+T(X(e.z),y-(k%2?17:31),e.who,{a:'middle',fs:12,cls:'hl'})});
    s+=MLW.line(X(t),28,X(t),y+22,'var(--ink)',2,true)+'<circle cx="'+(W-76)+'" cy="11" r="6" fill="none" stroke="var(--bad)" stroke-width="2.2"/>'+T(W-64,15,'mistake',{fs:12});el.innerHTML=MLW.svg(W,y+62,s+T(W/2,y+57,'score',{a:'middle',fs:12,fill:'var(--mute)'}),'The eight messages on a line of scores, threshold '+t);
    const p=c.tp+c.fp,f=c.tp/(c.tp+.5*(c.fp+c.fn));$('ev-tb').innerHTML=big('TP, FP, FN, TN',c.tp+', '+c.fp+', '+c.fn+', '+c.tn)+big('accuracy',(c.tp+c.tn)+' of 8')+big('precision',p?F(c.tp/p,3):'not defined',p?c.tp+' ÷ '+p:'nobody is called')+big('recall',F(c.tp/3,3),c.tp+' ÷ 3')+big('F1',F(f,3))}
  stat.push(f3);if($('ev-t'))$('ev-t').addEventListener('input',f3);
  // 4 cost by threshold
  stat.push(()=>{const el=$('ev-cof');if(el)MLW.draw(el,'plot',{height:290,xr:[0,1],yr:[0,10000],xTicks:[0,.2,.4,.6,.8,1],yTicks:[0,2500,5000,7500],xLabel:'threshold on q',yLabel:'minutes lost',lines:[{pts:D.cost,color:B}],points:[{x:.1,y:2723,label:'0.1: 2,723',color:O,dir:[1,1]},{x:.5,y:5443,label:'0.5: 5,443',color:O,dir:[-1,-1]}],label:'Minutes lost against the threshold: lowest near 0.1, then climbing'})});
  // 5 ROC path over the 15 pairs
  if($('ev-rck')){const oth=E.filter(e=>!e.u),urg=E.filter(e=>e.u),path=[[0,0]];E.forEach(e=>{const[a,b]=path[path.length-1];path.push(e.u?[a,b+1]:[a+1,b])});const upto=[0,1,2,3,4,8];
    anims.push(RD.anim({card:'ev-rc',ctl:'ev-rck',list:'sx-rc',n:6,ms:4200,label:'The ROC curve of the eight messages, step by step',draw:i=>{const el=$('ev-rcf'),W=RD.width(el),x0=86,y0=10,cw=(W-x0-12)/5,ch=Math.min(66,cw),n=upto[i],h=3*ch,X=a=>x0+a*cw,Y=b=>y0+h-b*ch;let s='';
      for(let a=0;a<5;a++)for(let b=0;b<3;b++){const good=urg[b].z>oth[a].z,seen=path.slice(0,n+1).some((p,k)=>k&&p[0]===a+1&&path[k-1][0]===a);
        s+='<rect x="'+r1(X(a)+1.5)+'" y="'+r1(Y(b+1)+1.5)+'" width="'+r1(cw-3)+'" height="'+r1(ch-3)+'" rx="4" fill="'+(seen?(good?'var(--open2)':'var(--card)'):'var(--soft)')+'" stroke="'+(seen&&!good?'var(--bad)':'var(--line)')+'"'+(seen&&!good?' stroke-width="2" stroke-dasharray="5 4"':'')+'/>';if(seen&&!good)s+=T(X(a)+cw/2,Y(b+1)+ch/2+4,'lost',{a:'middle',fs:12,fill:'var(--bad)'})}
      urg.forEach((e,b)=>{s+=mark(x0-14,Y(b)-ch/2,1,5)+T(x0-24,Y(b)-ch/2+4,e.who,{a:'end',fs:12})});oth.forEach((e,a)=>{s+=mark(X(a)+cw/2,y0+h+15,0,5)+T(X(a)+cw/2,y0+h+35,cw<52?e.who.slice(0,4):e.who,{a:'middle',fs:12})});
      s+='<path d="'+path.slice(0,n+1).map((p,k)=>(k?'L':'M')+r1(X(p[0]))+' '+r1(Y(p[1]))).join('')+'" fill="none" stroke="'+B+'" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="'+r1(X(path[n][0]))+'" cy="'+r1(Y(path[n][1]))+'" r="6.5" fill="'+B+'" stroke="var(--card)" stroke-width="2"/>';
      const[a,b]=path[n];s+=T(x0,y0+h+57,'recall '+b+'/3, false positive rate '+a+'/5',{fs:13,w:600});
      el.innerHTML=MLW.svg(W,y0+h+66,s,'ROC path after '+n+' messages: recall '+b+' of 3, false positive rate '+a+' of 5')}}))}
  // 6 the precision-recall walk
  if($('ev-pck')){const pt=[];let g=0;E.forEach((e,k)=>{g+=e.u?1:0;pt.push([g/3,g/(k+1)])});const upto=[1,2,3,4,8],LB=[['Nadia 1/1',[1,1]],['Lena 2/2',[1,-1]],['Hugo 2/3',[-1,1]],['Omar 3/4',[-1,-1]]];
    anims.push(RD.anim({card:'ev-pc',ctl:'ev-pck',list:'sx-pc',n:5,ms:4200,label:'The precision-recall curve of the eight messages, step by step',draw:i=>{const n=upto[i],el=$('ev-pcf');
      MLW.draw(el,'plot',{height:300,xr:[0,1.08],yr:[0,1.12],xTicks:[0,.25,.5,.75,1],yTicks:[0,.25,.5,.75,1],xLabel:'recall',yLabel:'precision',lines:[{pts:[[0,.375],[1.08,.375]],color:'var(--mute)',dash:true},{pts:pt.slice(0,n),color:B}],points:pt.slice(0,n).map((p,k)=>({x:p[0],y:p[1],color:E[k].u?O:B,label:k<4?LB[k][0]:k===7?'Tom 3/8':'',dir:k<4?LB[k][1]:[-1,1]})),label:'Precision against recall after '+n+' messages'})}}))}
  // 9 average precision as an area, and the weights of the places
  stat.push(()=>{const el=$('ev-apf');if(!el)return;const W=RD.width(el),x0=34,h=92,w=(W-x0-8)/3;let s='';[['Nadia',1,'1/1'],['Lena',1,'2/2'],['Omar',.75,'3/4']].forEach(([a,v,t],k)=>{const x=x0+k*w,y=8+h*(1-v);s+='<rect x="'+r1(x+1)+'" y="'+r1(y)+'" width="'+r1(w-2)+'" height="'+r1(h*v)+'" fill="var(--open2)" stroke="'+B+'" stroke-width="1.4"/>'+T(x+w/2,y+h*v/2+4,t,{a:'middle',fs:13,w:600})+T(x+w/2,h+25,a,{a:'middle',fs:12})});
    s+=MLW.line(x0,8+h,W-8,8+h,'var(--mute)',1.2)+T(x0-6,13,'1',{a:'end',fs:12,fill:'var(--mute)'})+T(x0-6,h+12,'0',{a:'end',fs:12,fill:'var(--mute)'});el.innerHTML=MLW.svg(W,h+32,s,'Three bars, each one third wide, with heights 1, 1 and 0.75: area 0.917')});
  if($('ev-apd'))$('ev-apd').addEventListener('toggle',()=>stat.forEach(f=>f()));
  stat.push(()=>{const el=$('ev-wtf');if(!el)return;const k=[1,2,3,4,5,6,7,8,9,10];MLW.draw(el,'plot',{height:270,xr:[.5,10.5],yr:[0,1.1],xTicks:k,yTicks:[0,.25,.5,.75,1],xLabel:'place in the list',yLabel:'weight',lines:[{pts:k.map(v=>[v,1/Math.log2(v+1)]),name:'1 ÷ log₂(place + 1)',color:B,dots:true},{pts:k.map(v=>[v,1/v]),name:'1 ÷ place',color:M4,dots:true}],label:'Weights by place: with the logarithm 1, 0.631, 0.5 down to 0.289; with 1 over place 1, 0.5, 0.333 down to 0.1'})});
  // 6 ROC and precision-recall, all and rare
  const sh=(el,k,xl,yl,h)=>MLW.draw(el,'plot',{height:190,xr:[0,1],yr:[0,1],xTicks:[0,.25,.5,.75,1],yTicks:[0,.5,1],xLabel:xl,yLabel:yl,lines:[{pts:D[k].all,color:B},{pts:D[k].rare,color:O}],label:h});
  stat.push(()=>{if($('ev-raf1'))sh($('ev-raf1'),'roc','false positive rate','recall','ROC curves of our inbox and of the rarer one, almost the same');if($('ev-raf2'))sh($('ev-raf2'),'pr','recall','precision','Precision against recall: the rarer case lies far lower')});
  // 7 says against happens
  stat.push(()=>{const el=$('ev-caf');if(el)MLW.draw(el,'plot',{height:290,xr:[0,1],yr:[0,1],xTicks:[0,.2,.4,.6,.8,1],yTicks:[0,.2,.4,.6,.8,1],xLabel:'what the model says (average q of the group)',yLabel:'share that was urgent',lines:[{pts:[[0,0],[1,1]],color:'var(--mute)',dash:true},{pts:D.groups.map(g=>[g[3],g[4]]),name:'the better line',color:B,dots:true},{pts:D.groups.map(g=>[g[6],g[7]]),name:'all scores doubled',color:M4,dots:true}],label:'Calibration: the better line lies on the diagonal, the doubled scores above it on the left and below it on the right'})});
  // 8 four times, or five
  let five=0;function f8(){const el=$('ev-rgf');if(!el)return;const t=MLW.DATA.times.concat(five?[MLW.DATA.fifth]:[]),g=x=>14*x+5,e=t.map(([x,y])=>y-g(x)),n=e.length,ab=e.map(Math.abs).sort((a,b)=>a-b),S=e.reduce((s,v)=>s+v*v,0),m=t.reduce((s,p)=>s+p[1],0)/n,S0=t.reduce((s,p)=>s+(p[1]-m)**2,0),off=(x,y)=>y===435?x+.12:x;
    MLW.draw(el,'plot',{height:250,xr:[0,4.6],yr:[0,five?460:80],xTicks:[0,1,2,3,4],yTicks:five?[0,100,200,300,400]:[0,20,40,60,80],xLabel:'length, in tens of words',yLabel:'minutes',lines:t.map(([x,y])=>({pts:[[off(x,y),y],[off(x,y),g(x)]],color:O})),fns:[{f:g,color:B}],points:t.map(([x,y])=>({x:off(x,y),y,color:'var(--ink)',label:five&&y<100?'':F(y,0),dir:[-1,y>g(x)?-1:1]})),label:(five?'Five':'Four')+' messages, the line and its errors'});
    $('ev-rgn').innerHTML=big('median error',F(n%2?ab[(n-1)/2]:(ab[n/2-1]+ab[n/2])/2,1))+big('MAE',F(ab.reduce((s,v)=>s+v,0)/n,1))+big('RMSE',F(Math.sqrt(S/n),1))+big('R²',F(1-S/S0,3))}
  stat.push(f8);if($('ev-rgb'))RD.seg($('ev-rgb'),m=>{five=+m;f8()});
  // 9 the first k
  function f9(){const el=$('ev-lif');if(!el)return;const k=+$('ev-k').value,W=RD.width(el),rh=27;$('ev-kv').textContent=k;let s='<rect x="1" y="1" width="'+(W-2)+'" height="'+(k*rh+2)+'" rx="8" fill="var(--acc2)" stroke="var(--acc)"/>';
    E.forEach((e,i)=>{const y=2+i*rh+rh/2;s+='<g opacity="'+(i<k?1:.45)+'">'+T(26,y+4,String(i+1),{a:'end',fs:13,fill:'var(--mute)'})+mark(46,y,e.u,6)+T(62,y+4,e.who,{fs:13})+T(W*.5,y+4,'score '+F(e.z,0),{fs:12,fill:'var(--mute)'})+T(W-12,y+4,e.u?'urgent':'not urgent',{a:'end',fs:12})+'</g>'});
    el.innerHTML=MLW.svg(W,8*rh+6,s,'The eight messages in order of score, the first '+k+' inside the box');const h=E.slice(0,k).filter(e=>e.u).length;$('ev-lib').innerHTML=big('precision at '+k,F(h/k,3),h+' ÷ '+k)+big('recall at '+k,F(h/3,3),h+' ÷ 3')+big('average precision','0.917','the whole list')}
  stat.push(f9);if($('ev-k'))$('ev-k').addEventListener('input',f9);
  // 10 the averages
  stat.push(()=>{const el=$('ev-maf');if(el)MLW.draw(el,'bars',{names:['urgent','not urgent','macro','weighted','micro'],values:[0,10/13,5/13,50/104,5/8],digits:3,max:1,label:'F1 of the silent program: urgent 0, not urgent 0.769; macro 0.385, weighted 0.481, micro 0.625'})});
  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);redraw();
})();
