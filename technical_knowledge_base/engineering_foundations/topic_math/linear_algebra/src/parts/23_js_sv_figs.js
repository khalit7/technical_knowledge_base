// The flat figures of lesson 9's Reading tab. Matrices, planes and curves come from the course's shared drawings (MWD); hand numbers are worked out here from W, measured ones come from SVD9 (compute.py).
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),F=(v,d)=>MWD.fmt(v,d),D=window.SVD9;
  const strip=$('sv-strip');if(strip)strip.innerHTML=MWD.strip({lesson:9});
  const stat=[],anims=[],B='var(--c1)',O='var(--c2)',G='var(--c3)',U='var(--c4)',M='var(--mute)',r5=Math.sqrt(5),r6=Math.sqrt(6);
  const v1=[-1/r5,2/r5],v2=[2/r5,1/r5],dot=(a,b)=>a[0]*b[0]+a[1]*b[1],out=x=>[r6*dot(v1,x),dot(v2,x)];   // out: W x in the coordinates u1, u2 of its sheet

  // 1 circle in, ellipse out
  if($('sv-cic'))anims.push(RD.anim({card:'sv-cic',ctl:'sv-cik',list:'sx-sv-ci',n:4,ms:5200,label:'Inputs and outputs',draw:i=>{
    const el=$('sv-cif'),w=RD.width(el),st=w<430,u=Math.min(62,st?(w-50)/5.4:(w-104)/8.1),h=2.7*u,c=[],e=[];for(let k=0;k<72;k++){const t=k*Math.PI/36,p=[Math.cos(t),Math.sin(t)];c.push(p);e.push(out(p))}
    const I=[{poly:c,color:G}],Q=[{poly:e,color:G}];
    if(i===1||i===3){I.push({vec:v1,label:'v₁',color:B,w:3});Q.push({vec:out(v1),label:i===1?'2.449 u₁':'',color:B,w:3})}
    if(i===2||i===3){I.push({vec:v2,label:'v₂',color:O,w:3});Q.push({vec:out(v2),label:'',color:O,w:3});if(i===2)Q.push({pt:[.12,.4],label:'1 u₂',color:O,r:.01})}
    if(i===3){I.push({vec:[1,0],label:'(1, 0)',color:U,w:3});const o=out([1,0]);Q.push({vec:o,label:'1.414 long',color:U,w:3},{seg:[o[0],0,o[0],o[1]],color:M,dash:true},{seg:[0,o[1],o[0],o[1]],color:M,dash:true})}
    const a=MWD.plane({width:2.7*u+46,xr:[-1.35,1.35],yr:[-1.35,1.35],height:h,xLabel:'cats (across), dogs (up)',items:I,label:'Inputs of length 1'}),b=MWD.plane({width:5.4*u+46,xr:[-2.7,2.7],yr:[-1.35,1.35],height:h,xLabel:'along u₁ (across), along u₂ (up)',items:Q,label:'Outputs of W on their sheet'});
    el.innerHTML='<div style="display:flex;gap:8px;justify-content:center;align-items:center;flex-direction:'+(st?'column':'row')+'"><div>'+a+'</div><div>'+b+'</div></div>'}}));

  // 3 rank-1 tables
  if($('sv-ryc'))anims.push(RD.anim({card:'sv-ryc',ctl:'sv-ryk',list:'sx-sv-ry',n:4,ms:5400,label:'Adding rank-1 tables',draw:i=>{
    const R=['cat','dog','sat'],W=[[1,0],[0,1],[1,-2]],S=[[.2,-.4],[-.4,.8],[1,-2]],K=[[.8,.4],[.4,.2],[0,0]],b=(title,sub,T,o)=>Object.assign({title,sub,M:T,rows:R,shade:'sign',digits:1},o),nl=RD.width($('sv-ryf'))<500;
    const s=[[b('W','the whole table',W)],
      [b('column','6-part, u₁',[[-1],[2],[-5]],{before:''}),b('row','v₁',[[-1,2]],{rows:null,before:'×'}),b('strong table','÷ 5; stretch 2.449',S,{before:'=',newRow:false})],
      [b('strong table','stretch 2.449',S),b('weak table','stretch 1',K,{before:'+'}),b('W','the sum',W,{before:'=',newRow:false})],
      [b('W','the whole table',W),b('strong table','kept, rank 1',S,{before:'−'}),b('weak table','the error',K,{before:'='})]][i];
    if(i===1)s[0].sub='along u₁';
    MWD.draw($('sv-ryf'),'blocks',{dim:false,blocks:s,label:['W','The strong table: a column times a row','Strong plus weak table gives W','W minus the strong table is the weak table'][i]})}}));

  // 4 stretch against the angle of the input
  stat.push(()=>{const el=$('sv-nof');if(el)MWD.draw(el,'plot',{height:300,xr:[0,180],yr:[0,2.8],xTicks:[0,30,60,90,120,150,180],yTicks:[0,.5,1,1.5,2,2.5],xLabel:'angle of the input, in degrees',yLabel:"output's length",
    fns:[{f:t=>{const a=t*Math.PI/180,o=out([Math.cos(a),Math.sin(a)]);return Math.hypot(o[0],o[1])},color:G}],hlines:[{y:Math.sqrt(3.5),label:'typical: 1.871'}],points:[{x:116.565,y:r6,label:'largest: 2.449',color:B},{x:26.565,y:1,label:'smallest: 1',color:O,dir:[0,1]}],label:'Length of W x for inputs of length 1 in every direction'})});

  // 5 spectra and losses
  stat.push(()=>{const el=$('sv-spf');if(!el||!D)return;const p=a=>a.map((v,i)=>[i+1,v]);MWD.draw(el,'plot',{height:270,xr:[1,128],yr:[0,42],xTicks:[1,32,64,96,128],xLabel:'number of the direction',yLabel:'singular value',lines:[{pts:p(D.W2),name:'last table, 2,000 × 128',color:B},{pts:p(D.W1),name:'first table, 128 × 128',color:O}],vlines:[{x:86,label:'86',color:B},{x:50,label:'50',color:O}],label:'Singular values of the grown model\'s two tables'})});
  stat.push(()=>{const el=$('sv-lof');if(!el||!D)return;MWD.draw(el,'plot',{height:250,xr:[32,128],yr:[2.9,3.8],xTicks:[32,48,64,80,96,112,128],xLabel:'directions kept',yLabel:'loss',lines:[{pts:D.cut2.filter(p=>p[0]>=32),name:'last table cut',color:B,dots:true},{pts:D.cut1.filter(p=>p[0]>=32),name:'first table cut',color:O,dots:true}],hlines:[{y:D.uncut,label:'uncut: 2.959'}],label:'Loss of the grown model against the directions kept'})});

  // 6 a gradient through 20 tables
  stat.push(()=>{const el=$('sv-vaf');if(!el||!D)return;const n={'0.45':'0.45','1':'1','1.41':'√2','2':'2'},c={'0.45':U,'1':O,'1.41':G,'2':B};
    MWD.draw(el,'plot',{height:340,logY:true,xr:[0,20],yr:[1e-12,1e3],xTicks:[0,5,10,15,20],yTicks:[1e3,1,1e-3,1e-6,1e-9,1e-12],xLabel:'tables passed on the way back',yLabel:'length of the gradient',lines:['2','1.41','1','0.45'].map(k=>({pts:D.stack[k].map((v,i)=>[i,v]),name:n[k],color:c[k]})),label:'Gradient length on a log axis: straight lines up, flat, and down'});
    const w=['1,000','1','10⁻³','10⁻⁶','10⁻⁹','10⁻¹²'],t=[...el.querySelectorAll('text')].filter(x=>x.getAttribute('text-anchor')==='end'&&/^[\d.,k]+$/.test(x.textContent));t.forEach((x,i)=>{if(w[i])x.textContent=w[i]})});

  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
