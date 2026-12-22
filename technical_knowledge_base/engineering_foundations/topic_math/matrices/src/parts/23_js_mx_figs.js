// The figures of lesson 3. Matrices as blocks come from the course's shared drawings (MWD, src/world/world_draw.js); the planes are drawn here, with labels placed by hand.
(function(){
  if(!window.MWD||!window.RD||!window.MW)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('mx-strip');if(strip)strip.innerHTML=MWD.strip({lesson:3});
  const anims=[],stat=[],WD=['cat','dog','sat'],CT=['cats','dogs'],Wm=[[1,0],[0,1],[1,-2]],X=[[2,1],[0,1]],PH=['"cat dog cat"','"dog"'];
  const add=(card,ctl,list,n,draw,label)=>{if($(card))anims.push(RD.anim({card:card,ctl,list,n,draw,label,ms:5200}))};
  const col=v=>v.map(u=>[u]),mul=(A,B)=>A.map(r=>B[0].map((_,j)=>r.reduce((s,v,k)=>s+v*B[k][j],0))),ap=(A,p)=>[A[0][0]*p[0]+A[0][1]*p[1],A[1][0]*p[0]+A[1][1]*p[1]];
  const cat='var(--c1)',dog='var(--c3)',sat='var(--c2)',ink='var(--ink)',I=[[1,0],[0,1]],allRows=[[0],[1],[2]],colHl=(j,n)=>Array.from({length:n||3},(_,i)=>[i,j]);
  const B=(o,x)=>Object.assign({shade:false},o,x||{});
  const shp=(el,h)=>{if(el)el.innerHTML=h.replace('→','<span class="ar">→</span>')},on=s=>'<b class="in">'+s+'</b>';

  // 1 matrix times vector, by rows and by columns
  add('mx-mvc','mx-mvk','sx-mv',5,i=>{const z=[2,1,0].map((v,k)=>i===0||i>=3&&i<4?'':i===1&&k>0?'':v),E3=[[''],[''],['']];
    const hl=i===1?[[0]]:i===2?allRows:i===3?colHl(0):i===4?colHl(1):[];
    MWD.draw($('mx-mvf'),'blocks',{dim:false,blocks:[
      B({title:'W',sub:'3 × 2',M:Wm,rows:WD,cols:CT,hl,shade:true}),B({title:'x',sub:'input',M:[[2],[1]],cols:[''],before:'×',hl:i===3?[[0]]:i===4?[[1]]:i?[[0],[1]]:[]}),B({title:'z = W x',sub:'scores',M:col(z),rows:WD,cols:[''],before:'=',hl:i===1?[[0]]:i===2||i===4?allRows:[]}),
      B({title:'2 ×',sub:'cats column',M:i>=3?col([1,0,1]):E3,newRow:true,rowLabel:'By columns: a mix of the two columns',color:cat}),B({title:'1 ×',sub:'dogs column',M:i>=4?col([0,1,-2]):E3,before:'+',color:dog}),
      B({title:'',sub:'2 × cats',M:i>=3?col([2,0,2]):E3,before:'=',color:cat}),B({title:'',sub:'1 × dogs',M:i>=4?col([0,1,-2]):E3,before:'+',color:dog}),B({title:'z',sub:'the sum',M:i>=4?col([2,1,0]):E3,before:'=',hl:i===4?allRows:[]})],
      label:'W times x: the scores 2, 1, 0 by rows and by columns'})},'Matrix times vector');

  // 2 matrix times matrix
  add('mx-mmc','mx-mmk','sx-mm',5,i=>{const R=[[2,0],[1,1],[0,-2]],vis=(r,c)=>i>=2||i===1&&c===0;
    MWD.draw($('mx-mmf'),'blocks',{dim:false,blocks:[B({title:'W',sub:'3 × 2',M:Wm,rows:WD,cols:CT,shade:true,hl:i===3?[[2]]:i===1||i===2?allRows:[]}),
      B({title:'two inputs',sub:'2 × 2, one per column',M:[[2,0],[1,1]],rows:CT,cols:['first','second'],before:'×',cell:46,hl:i===1?colHl(0,2):i===2||i===3?colHl(1,2):[]}),
      B({title:'scores',sub:'3 × 2, one per column',M:R.map((r,a)=>r.map((v,c)=>vis(a,c)?v:'')),rows:WD,cols:['first','second'],before:'=',cell:46,hl:i===1?colHl(0):i===2?colHl(1):i===3?[[2,1]]:[]})],label:'W times a matrix with two inputs as columns'});
    shp($('mx-mms'),i<4?'(3 × 2) times (2 × 2) → 3 × 2':'(3 × '+on('2')+') times ('+on('2')+' × 2) → 3 × 2: the inner 2 is gone')},'Matrix times matrix');

  // 3 transpose and batch
  add('mx-trc','mx-trk','sx-tr',4,i=>{const Wt=[[1,0,1],[0,1,-2]],Z=mul(X,Wt),b=[B({title:'X',sub:'2 × 2: phrases by counts',M:X,rows:PH,cols:CT})];
    if(i<2)b.push(B({title:'W',sub:'3 × 2: words by counts',M:Wm,rows:WD,cols:CT,before:i?'×':'and',shade:true}));
    else{b.push(B({title:'Wᵀ',sub:'2 × 3: counts by words',M:Wt,rows:CT,cols:WD,before:i===3?'×':'and',shade:true,hl:i===2?[[0,2],[1,2]]:[]}));
      if(i===3)b.push(B({title:'Z = X Wᵀ',sub:'2 × 3: phrases by words',M:Z,rows:PH,cols:WD,before:'=',newRow:true,hl:[[0]]}))}
    if(i===2)b.push(B({title:'W',sub:'as it was',M:Wm,rows:WD,cols:CT,newRow:true,shade:true,hl:[[2]]}));
    MWD.draw($('mx-trf'),'blocks',{dim:false,blocks:b,label:'The batch X, the weights W and W transpose'});
    shp($('mx-trs'),['X is 2 × 2, W is 3 × 2','(2 × '+on('2')+') times ('+on('3')+' × 2): no','W is 3 × 2, W<sup>T</sup> is 2 × 3','(2 × '+on('2')+') times ('+on('2')+' × 3) → 2 × 3'][i])},'Transpose and batch');

  // 4 the broadcasting bug
  add('mx-bcc','mx-bck','sx-bc',6,i=>{const p=[1,2,3],e3=()=>[['','',''],['','',''],['','','']],P=p.map(a=>p.map(()=>a)),Q=p.map(()=>p),D=p.map(a=>p.map(b=>a-b)),diag=[[0,0],[1,1],[2,2]];let b;
    if(i===5)b=[B({title:'pred',sub:'(3,)',M:[p]}),B({title:'truth',sub:'(3,)',M:[p],before:'−',color:dog}),B({title:'error',sub:'(3,)',M:[[0,0,0]],before:'=',color:'var(--good)'}),B({title:'loss',sub:'mean of squares',big:'0',newRow:true,color:'var(--good)'})];
    else{b=[B({title:'pred',sub:i>=1?'(3, 1) → (3, 3)':'(3, 1)',M:i>=1?P:col(p)}),B({title:'truth',sub:i>=2?'(1, 3) → (3, 3)':'(3,) → (1, 3)',M:i>=2?Q:[p],before:'−',color:dog}),B({title:i===4?'error²':'error',sub:i>=3?'(3, 3)':'?',M:i>=3?(i===4?D.map(r=>r.map(v=>v*v)):D):e3(),before:'=',color:'var(--bad)',hl:i===3?diag:[]})];
      b.push(B({title:'loss',sub:'mean of the nine squares',big:i===4?'1.333':'...',newRow:true,color:'var(--bad)'}))}
    MWD.draw($('mx-bcf'),'blocks',{dim:false,blocks:b,label:'pred minus truth, repeated to three by three'})},'Broadcasting');

  // ---- a plane with labels placed by hand. o: {w, maxH, xr, yr, A (sends the grid), vecs:[{v, from, label, color, dash, at:[dx, dy, anchor]}], poly:[{p, color}], lines:[{a, b, color, label, at:[x, y, anchor]}], pts:[{p, label, color, at}], tick, xLabel, yLabel}
  let kid=0;
  function pl(o){const tk0=o.tick||1,W=o.w,xr=o.xr,yr=o.yr,L=o.yLabel?(tk0<1?54:42):24,u=Math.min((W-L-8)/(xr[1]-xr[0]),(o.maxH||430)/(yr[1]-yr[0])),pw=u*(xr[1]-xr[0]),ph=u*(yr[1]-yr[0]),x0=L+(W-L-8-pw)/2,y0=8,Xp=v=>x0+(v-xr[0])*u,Y=v=>y0+(yr[1]-v)*u,id='mxp'+(++kid),tk=o.tick||1;
    const ln=(a,b,c,w,dash,op)=>'<line x1="'+Xp(a[0]).toFixed(1)+'" y1="'+Y(a[1]).toFixed(1)+'" x2="'+Xp(b[0]).toFixed(1)+'" y2="'+Y(b[1]).toFixed(1)+'" stroke="'+c+'" stroke-width="'+w+'"'+(dash?' stroke-dasharray="6 5"':'')+(op?' opacity="'+op+'"':'')+'/>',seq=(a,b)=>{const r=[];for(let v=Math.ceil(a/tk-1e-9)*tk;v<=b+1e-9;v+=tk)r.push(Math.round(v*100)/100);return r};
    let g='',ax='',top='',lab='';const A=o.A,moved=A&&JSON.stringify(A)!==JSON.stringify(I);
    for(const v of seq(...xr)){g+=ln([v,yr[0]],[v,yr[1]],'var(--line)',1,0,moved?.7:0);ax+=T(Xp(v),y0+ph+15,F(v,1),{a:'middle',fs:11,fill:'var(--mute)'})}
    for(const v of seq(...yr)){g+=ln([xr[0],v],[xr[1],v],'var(--line)',1,0,moved?.7:0);ax+=T(x0-6,Y(v)+4,F(v,1),{a:'end',fs:11,fill:'var(--mute)'})}
    if(A)for(let v=-12;v<=12;v++)g+=ln(ap(A,[v,-12]),ap(A,[v,12]),'var(--c1)',1.1,0,.38)+ln(ap(A,[-12,v]),ap(A,[12,v]),'var(--c1)',1.1,0,.38);
    g+=ln([xr[0],0],[xr[1],0],'var(--mute)',1.3)+ln([0,yr[0]],[0,yr[1]],'var(--mute)',1.3);
    const put=(p,s,at,c)=>{lab+='<g class="hl">'+T(Xp(p[0])+at[0],Y(p[1])+at[1],s,{a:at[2]||'start',fs:13,w:600,fill:c||ink})+'</g>'};
    for(const q of o.poly||[]){g+='<path d="M'+q.p.map(p=>Xp(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('L')+'Z" fill="'+q.color+'" fill-opacity="'+(q.op||.2)+'" stroke="'+q.color+'" stroke-width="'+(q.sw||2)+'"'+(q.dash?' stroke-dasharray="5 4"':'')+'/>';if(q.label)put(q.lp,q.label,q.at||[0,5,'middle'])}
    for(const q of o.lines||[]){g+=ln(q.a,q.b,q.color,2.4,q.dash);if(q.label)put(q.lp,q.label,q.at||[6,0])}
    for(const q of o.vecs||[]){const f=q.from||[0,0],e=[f[0]+q.v[0],f[1]+q.v[1]];top+='<g'+(q.dash?' opacity=".55"':'')+'>'+MWD.arrow(Xp(f[0]),Y(f[1]),Xp(e[0]),Y(e[1]),q.color,q.dash?2.2:3,!!q.dash)+'</g>';if(q.label)put(e,q.label,q.at)}
    for(const q of o.pts||[]){top+='<circle cx="'+Xp(q.p[0]).toFixed(1)+'" cy="'+Y(q.p[1]).toFixed(1)+'" r="5" fill="'+(q.color||ink)+'" stroke="var(--card)" stroke-width="2"/>';if(q.label)put(q.p,q.label,q.at)}
    if(o.xLabel)ax+=T(x0+pw/2,y0+ph+32,o.xLabel,{a:'middle',fs:12,fill:'var(--mute)'});if(o.yLabel)ax+=T(12,y0+ph/2,o.yLabel,{a:'middle',fs:12,fill:'var(--mute)',rot:-90});
    return MWD.svg(W,y0+ph+(o.xLabel?40:22),'<clipPath id="'+id+'"><rect x="'+x0.toFixed(1)+'" y="'+y0+'" width="'+pw.toFixed(1)+'" height="'+ph.toFixed(1)+'"/></clipPath><g clip-path="url(#'+id+')">'+g+top+'</g>'+ax+lab,o.label||'A plane')}
  const mix=(P,Q,t)=>P.map((r,i)=>r.map((v,j)=>v+(Q[i][j]-v)*t)),rot=t=>{const a=t*Math.PI/2,c=Math.cos(a),s=Math.sin(a);return[[c,-s],[s,c]]};
  // when a step is played forward, run its motion once; otherwise draw its end
  let raf=0;const move=(card,f)=>{cancelAnimationFrame(raf);if(!$(card).classList.contains('rd-fwd')||RD.RM){f(1);return}const t0=performance.now(),go=t=>{const k=Math.min(1,(t-t0)/1100);f(k*k*(3-2*k));if(k<1)raf=requestAnimationFrame(go)};f(0);raf=requestAnimationFrame(go)};

  // 6 a 2 x 2 matrix as a map of the plane; the last step gives its numbers their meaning (the batch X)
  add('mx-mpc','mx-mpk','sx-mp',6,i=>{const el=$('mx-mpf'),w=RD.width(el),S=w<440,m=i===5,base={w,maxH:400,xr:[-1.7,3.3],yr:[-2.6,1.9],xLabel:m?'score after "cat dog cat"':'first number',yLabel:m?'score after "dog"':'second number'};
    $('mx-mpn').textContent=['Before the map: the arrows (1, 0) and (0, 1) and the ordinary grid.','Dashed: (1, 0) before. Solid: where A sends it, (2, 0).','Dashed: (1, 0) and (0, 1) before. Solid: where they land, (2, 0) and (1, 1).','Faint grid: before. Blue grid: where A sends it. Its lines are still straight, parallel and evenly spaced.','(1, −2) lands on (0, −2): one blue arrow, then two green arrows backwards.','The same picture for the batch X: each arrow is a word, drawn at its two scores.'][i];
    const n=(a,b)=>m?a+' '+b:b,c0={v:[1,0],from:[0,-.09],color:cat,dash:1},d0={v:[0,1],color:dog,dash:1},c1={v:[2,0],color:cat,label:n('cat','(2, 0)'),at:[S?-30:4,S?-9:-9]},d1={v:[1,1],color:dog,label:n('dog','(1, 1)'),at:[7,-7]},p1={v:[0,-2],color:sat,label:n('sat','(0, −2)'),at:[-9,4,'end']};
    if(i===0)el.innerHTML=pl(Object.assign(base,{A:I,vecs:[{v:[1,0],color:cat,label:'(1, 0)',at:[8,-8]},{v:[0,1],color:dog,label:'(0, 1)',at:[8,-6]}]}));
    else if(i===1)move('mx-mpc',t=>{el.innerHTML=pl(Object.assign({},base,{vecs:[c0,Object.assign({},c1,{v:[1+t,0],label:t<1?'':c1.label})]}))});
    else if(i===2)move('mx-mpc',t=>{el.innerHTML=pl(Object.assign({},base,{vecs:[c0,d0,c1,Object.assign({},d1,{v:[t,1],label:t<1?'':d1.label})]}))});
    else if(i===3)move('mx-mpc',t=>{const A=mix(I,X,t);el.innerHTML=pl(Object.assign({},base,{A,vecs:[Object.assign({},c1,{v:ap(A,[1,0]),label:t<1?'':c1.label}),Object.assign({},d1,{v:ap(A,[0,1]),label:t<1?'':d1.label})]}))});
    else el.innerHTML=pl(Object.assign(base,{A:X,vecs:[c1,d1].concat(m?[]:[{from:[2,0],v:[-1,-1],color:dog,dash:1},{from:[1,-1],v:[-1,-1],color:dog,dash:1},{v:[1,-2],color:sat,dash:1,label:'(1, −2) before',at:[9,4]}],[p1])}))},'A matrix as a map');

  // 7 two orders
  const St=[[2,0],[0,1]],Tu=[[0,-1],[1,0]],FL=[[0,0],[0,2],[1,2],[1,1.2],[.12,1.2],[.12,0]];
  add('mx-cpc','mx-cpk','sx-cp',4,i=>{const a=$('mx-cpa'),b=$('mx-cpb'),st=t=>mix(I,St,t);
    $('mx-cpta').innerHTML=['Stretch, then turn: the start','1. stretch','2. turn','turn × stretch: columns (0, 2) and (−1, 0)'][i];$('mx-cptb').innerHTML=['Turn, then stretch: the start','1. turn','2. stretch','stretch × turn: columns (0, 1) and (−2, 0)'][i];
    const one=(el,A,done)=>{const w=RD.width(el),c=ap(A,[1,2]),vec=i===3?[{v:ap(A,[1,0]),color:cat},{v:ap(A,[0,1]),color:dog}]:[];
      el.innerHTML=pl({w,maxH:230,xr:[-4.6,2.7],yr:[-.8,2.8],A:i?A:null,poly:[{p:FL.map(p=>ap(A,p)),color:'var(--c4)',op:.35}],vecs:vec,pts:[{p:c,color:'var(--c4)',label:done?'('+F(c[0])+', '+F(c[1])+')':'',at:[0,-10,'middle']}],label:'The flag, its corner at '+F(c[0],1)+', '+F(c[1],1)})};
    move('mx-cpc',t=>{const d=t===1;if(i===0){one(a,I,d);one(b,I,d)}else if(i===1){one(a,st(t),d);one(b,rot(t),d)}else if(i===2){one(a,mul(rot(t),St),d);one(b,mul(st(t),Tu),d)}else{one(a,mul(Tu,St),true);one(b,mul(St,Tu),true)}})},'Two orders');

  // 8 two equations, two lines
  const L2=Math.LN2;
  add('mx-svc','mx-svk','sx-sv',3,i=>{const el=$('mx-svf'),w=RD.width(el),S=w<440,o={w,maxH:390,xr:[-1.6,.9],yr:[-1.9,.6],tick:.5,xLabel:'w₁, cat\'s weight for cats',yLabel:'w₂, cat\'s weight for dogs'};
    o.lines=[{a:[-2,4-2*L2],b:[2,-4-2*L2],color:cat,label:'2w₁ + w₂ = −1.386',lp:[-.9,1.8-2*L2],at:[12,2,'start']}];
    if(i>0)o.lines.push({a:[-3,-L2],b:[3,-L2],color:dog,label:'w₂ = −0.693',lp:[.88,-L2],at:[0,-9,'end']});
    if(i===2)o.pts=[{p:[-L2/2,-L2],label:'(−0.347, −0.693)',at:[-8,22,'end']}];
    el.innerHTML=pl(Object.assign(o,{label:'The weights that give cat its wanted scores'}))},'Two equations');

  // 9 areas
  const V=[{A:X,t:'The batch X: every area doubles',c:'det = 2 × 1 − 1 × 0 = 2. The dashed square of area 1 becomes the slanted box with corners (0, 0), (2, 0), (3, 1) and (1, 1): base 2, height 1.',xr:[-1.3,3.5],yr:[-1.2,2.3],lp:[1.5,.5],s:'area 2'},
    {A:[[1,1],[2,2]],t:'Second phrase twice the first: the plane collapses onto a line',c:'The counts are (1, 1) and (2, 2), and det = 1 × 2 − 1 × 2 = 0. Both arrows land on (1, 2), the square on a piece of a line, and so does the whole grid. No way back.',xr:[-1.6,3.6],yr:[-1.3,4.4],lp:[1.15,1.35],s:'area 0'},
    {A:St,t:'Stretch: twice as wide, twice the area',c:'det = 2 × 1 − 0 × 0 = 2.',xr:[-1.3,3.5],yr:[-1.2,2.3],lp:[1.5,.5],s:'area 2'},
    {A:Tu,t:'Quarter turn: areas do not change',c:'det = 0 × 0 − (−1) × 1 = 1.',xr:[-2.2,2.6],yr:[-1.2,2.3],lp:[-.5,.5],s:'area 1'},
    {A:[[1,1],[0,1]],t:'Shear: the top slides sideways, the area stays',c:'The matrix with rows (1, 1) and (0, 1): det = 1 × 1 − 1 × 0 = 1. Same base, same height.',xr:[-1.3,3.5],yr:[-1.2,2.3],lp:[1,.5],s:'area 1'},
    {A:[[-1,0],[0,1]],t:'Mirror: same area, turned over',c:'The matrix with rows (−1, 0) and (0, 1): det = −1 × 1 − 0 × 0 = −1. The minus sign says that left and right are swapped.',xr:[-2.2,2.6],yr:[-1.2,2.3],lp:[-.5,.5],s:'area 1'}];
  let view=0;const det=()=>{const el=$('mx-dtf');if(!el)return;const v=V[view],A=v.A,w=RD.width(el),sq=[[0,0],[1,0],[1,1],[0,1]];$('mx-dtt').textContent=v.t;$('mx-dtc').textContent=v.c;
    el.innerHTML=pl({w,maxH:360,xr:v.xr,yr:v.yr,A,poly:[{p:sq,color:'var(--mute)',op:.08,dash:1,sw:1.5},{p:sq.map(p=>ap(A,p)),color:'var(--c5)',op:.38,label:v.s,lp:v.lp,at:view===1?[8,0,'start']:undefined}],vecs:[{v:ap(A,[1,0]),color:cat},{v:ap(A,[0,1]),color:dog,dash:view===1}],label:v.t})};
  stat.push(det);if($('mx-dtb'))RD.seg($('mx-dtb'),m=>{view=+m;det()});

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};
  RD.onRender(redraw);RD.onResize(redraw);
})();
