// The flat figures of lesson 8. Matrices, planes, bars and curves come from the course's shared drawings (MWD); every point is computed here from the habit.
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),F=(v,d)=>MWD.fmt(v,d),D=window.EGD;
  const strip=$('eg-strip');if(strip)strip.innerHTML=MWD.strip({lesson:8});
  const stat=[],anims=[],B='var(--c1)',O='var(--c2)',G='var(--c3)',U='var(--c4)',M='var(--mute)';
  const mv=(m,v)=>m.map(r=>r.reduce((s,a,i)=>s+a*v[i],0));
  const P=[[.25,.5,.5],[.25,.25,.25],[.5,.25,.25]],A=[[.25,.5],[.75,.5]];

  // 1 the habit's bars, word by word
  if($('eg-chc'))anims.push(RD.anim({card:'eg-chc',ctl:'eg-chk',list:'sx-eg-ch',n:5,ms:4600,label:'Words later',draw:i=>{let q=[1,0,0];for(let k=0;k<i;k++)q=mv(P,q);
    MWD.draw($('eg-chf'),'bars',{names:['cat','dog','sat'],max:1,digits:4,series:[{name:i?i+(i>1?' words':' word')+' after "cat"':'"cat" was just said',values:q,color:B},{name:'the long run',values:[.4,.25,.35],color:G}],label:'Probabilities of cat, dog and sat '+i+' words after cat, and the long run'})}}));

  // 2 the plane: which arrows turn
  if($('eg-vcc'))anims.push(RD.anim({card:'eg-vcc',ctl:'eg-vck',list:'sx-eg-vc',n:5,ms:5200,label:'Arrows under A',draw:i=>{
    const it=[{seg:[1.25,-.25,-.25,1.25],color:M,dash:true}],s=[.4,.6];
    if(i===0)it.push({seg:[-.35,0,1.25,0],color:M,w:1.2},{pt:[1,0],label:'cat was said',color:B},{pt:[0,1],label:'another word',color:B},{pt:[.5,.5],label:'half and half',color:B});
    if(i===1)it.push({vec:[1,0],label:'(1, 0)',color:B},{vec:[.25,.75],label:'(0.25, 0.75)',color:O});
    if(i===2)it.push({vec:s,label:'(0.4, 0.6) stays',color:G,w:3.4});
    if(i===3)it.push({line:[0,0,1,-1],color:U,w:1.2},{vec:[1,-1],label:'(1, −1)',color:U},{vec:[-.25,.25],label:'(−0.25, 0.25)',color:O,w:3.4});
    if(i===4){it.push({vec:s,color:G,w:3});let q=[1,0];['start','1 word','2 words'].forEach((l,k)=>{it.push({pt:q,label:l,color:k?O:B});q=mv(A,q)})}
    MWD.draw($('eg-vcf'),'plane',{xr:i===3?[-.6,1.25]:[-.35,1.25],yr:i===3?[-1.15,.6]:[-.35,1.25],height:430,xLabel:'cat',yLabel:'another word',items:it,label:['Every pair of probabilities lies on one line','(1, 0) is turned to (0.25, 0.75)','(0.4, 0.6) is sent to itself','(1, -1) becomes a quarter as long and flips','The points jump from side to side towards (0.4, 0.6)'][i]})}}));

  // 3 lambda by slider: where A - lambda I sends the unit square
  function lm(){const el=$('eg-lmf');if(!el)return;const l=Math.round(+$('eg-lm').value*100)/100,m=[[.25-l,.5],[.75,.5-l]],d=m[0][0]*m[1][1]-m[0][1]*m[1][0],a=[m[0][0],m[1][0]],b=[m[0][1],m[1][1]],z=Math.abs(d)<1e-9;
    const it=[{poly:[[0,0],a,[a[0]+b[0],a[1]+b[1]],b],color:B},{vec:a,label:'(1, 0) lands here',color:B,w:2},{vec:b,label:'(0, 1) lands here',color:U,w:2}];if(z)it.push({vec:l>0?[.4,.6]:[.7,-.7],label:'sent to (0, 0)',color:O,w:3.2});
    MWD.draw(el,'plane',{xr:[-1.4,1.6],yr:[-1.1,2.1],height:400,items:it,label:'The unit square under A minus '+l+' times the identity'});$('eg-lmv').textContent=F(l,2);
    $('eg-lmc').innerHTML='Determinant: ('+F(.25-l,2)+') × ('+F(.5-l,2)+') − 0.375 = <b>'+F(Math.round(d*1e6)/1e6,4)+'</b>.'+(z?' The box is flat: λ = '+F(l,2)+' is an eigenvalue.':'')}
  stat.push(lm);if($('eg-lm')){$('eg-lm').addEventListener('input',lm);[['eg-lm1',1],['eg-lm2',-.25]].forEach(([i,v])=>$(i).addEventListener('click',()=>{$('eg-lm').value=v;lm()}))}

  // 4 V, Lambda, V inverse, one after the other
  if($('eg-dgc'))anims.push(RD.anim({card:'eg-dgc',ctl:'eg-dgk',list:'sx-eg-dg',n:5,ms:5200,label:'Diagonalisation',draw:i=>{
    const c=v=>v.map(x=>[x]),b=(title,sub,M,o)=>Object.assign({title,sub,M,shade:false,digits:2},o),V=[[.4,1],[.6,-1]],Vi=[[1,1],[.6,-.4]],L=[[1,0],[0,-.25]],hl=[[0,0],[1,0]];
    const s=[[b('A','one word',A),b('q','cat was said',c([1,0]),{before:'×'}),b('A q','?',c(['?','?']),{before:'='})],
      [b('V⁻¹','which mix?',Vi,{color:U}),b('q','cat was said',c([1,0]),{before:'×'}),b('amounts','of each',c([1,.6]),{before:'=',hl,color:U})],
      [b('Λ','scale',L,{color:O}),b('amounts','before',c([1,.6]),{before:'×',color:U}),b('amounts','after',c([1,-.15]),{before:'=',hl,color:U})],
      [b('V','mix again',V,{color:G}),b('amounts','after',c([1,-.15]),{before:'×',color:U}),b('A q','one word later',c([.25,.75]),{before:'=',hl})],
      [b('Λ²⁰','scale 20 times',[[1,0],[0,'0.000…']],{color:O}),b('amounts','before',c([1,.6]),{before:'×',color:U}),b('amounts','after',c([1,'0.000…']),{before:'=',color:U}),b('A²⁰ q','20 words later',c([.4,.6]),{before:'→',hl,newRow:RD.width($('eg-dgf'))<560})]][i];
    MWD.draw($('eg-dgf'),'blocks',{dim:false,blocks:s,label:['A times (1, 0)','V inverse gives the amounts (1, 0.6)','Lambda gives (1, -0.15)','V gives (0.25, 0.75)','Twenty words: (0.4, 0.6)'][i]})}}));

  // 5 distance to the long run, three-word and 2,000-word habit
  stat.push(()=>{const el=$('eg-pwf');if(!el||!D)return;MWD.draw(el,'plot',{height:320,logY:true,yr:[1e-8,1],xr:[0,20],xTicks:[0,5,10,15,20],yTicks:[1,.01,.0001,1e-6,1e-8],xLabel:'words said after "cat"',yLabel:'on the wrong words',
    lines:[{pts:D.off.big.map((v,i)=>[i,v]),name:'2,000 words',color:B,dots:true},{pts:D.off.small.map((v,i)=>[i,v]),name:'three words',color:O,dash:true,dots:true}],label:'Distance to the long run falls along straight lines on a log axis'});
    const z=[...el.querySelectorAll('text')].filter(t=>/^0\.0+$/.test(t.textContent));['10⁻⁶','10⁻⁸'].forEach((k,i)=>{if(z[i])z[i].textContent=k})});

  // 6 turn, stretch, turn back
  if($('eg-spc'))anims.push(RD.anim({card:'eg-spc',ctl:'eg-spk',list:'sx-eg-sp',n:4,ms:5000,label:'Turn, stretch, turn back',draw:i=>{
    const r=Math.sqrt(5),Vt=[[2/r,1/r],[-1/r,2/r]],V=[[2/r,-1/r],[1/r,2/r]],f=[v=>v,v=>mv(Vt,v),v=>{const w=mv(Vt,v);return[w[0],6*w[1]]},v=>{const w=mv(Vt,v);return mv(V,[w[0],6*w[1]])}][i],e1=f([2/r,1/r]),e2=f([-1/r,2/r]),c=[];for(let k=0;k<72;k++){const t=k*Math.PI/36;c.push(f([Math.cos(t),Math.sin(t)]))}
    const big=i>1,R=big?6.4:1.6;MWD.draw($('eg-spf'),'plane',{xr:[-R,R].map(v=>v*(big?.75:1)),yr:[-R,R],height:430,items:[{poly:c,color:G},{vec:e2,label:big?'6 times as long':'eigenvalue 6',color:O,w:3},{vec:e1,label:big?'as long as before':'eigenvalue 1',color:B,w:3}],label:['The circle and the two eigenvectors','Turned so that the eigenvectors lie on the axes','Stretched by 1 across and by 6 up','Turned back: the result of S'][i]})}}));

  // 8 four phrases and the sign of the product
  const X=[[-2,-1],[-1,-2],[1,2],[2,1]],nm=['(0, 1)','(1, 0)','(3, 4)','(4, 3)'],pts=()=>X.map((p,i)=>({pt:p,label:nm[i],color:'var(--ink)',r:6}));
  stat.push(()=>{const el=$('eg-cvf');if(el)MWD.draw(el,'plane',{xr:[-3,3],yr:[-3,3],height:420,xLabel:'cats − 2',yLabel:'dogs − 2',items:[{poly:[[0,0],[3,0],[3,3],[0,3]],color:G},{poly:[[0,0],[-3,0],[-3,-3],[0,-3]],color:G},{poly:[[0,0],[-3,0],[-3,3],[0,3]],color:O},{poly:[[0,0],[3,0],[3,-3],[0,-3]],color:O}].concat(pts()),label:'Four phrases, all in the two corners where the product is positive'})});
  // 9 the two principal directions
  stat.push(()=>{const el=$('eg-paf');if(!el)return;const s=X.map(p=>{const m=(p[0]+p[1])/2;return{seg:[p[0],p[1],m,m],color:M,dash:true}});
    MWD.draw(el,'plane',{xr:[-3,3],yr:[-3,3],height:420,xLabel:'cats − 2',yLabel:'dogs − 2',items:[{line:[0,0,1,1],color:B,w:1}].concat(s,pts(),[{vec:[1.5,1.5],label:'first, 90%',color:B,w:3.4},{vec:[.5,-.5],label:'second, 10%',color:O,w:3.4}]),label:'The first principal direction runs along (1, 1), the second along (1, -1)'})});
  // 9 the map of words
  stat.push(()=>{const el=$('eg-mpf');if(!el||!D)return;const W=RD.width(el),H=Math.min(620,Math.max(480,W*.95)),xr=[-2.35,1.85],yr=[-1.5,2.35],sx=W/(xr[1]-xr[0]),sy=(H-24)/(yr[1]-yr[0]),k=Math.min(sx,sy),x0=(W-k*(xr[1]-xr[0]))/2,X=v=>x0+(v-xr[0])*k,Y=v=>4+(yr[1]-v)*k,h=k*(yr[1]-yr[0]);let b='',t='';
    const n=v=>v.toFixed(1),fs=W<460?11.5:12.5,box=[];b+='<line x1="'+n(X(xr[0]))+'" y1="'+n(Y(0))+'" x2="'+n(X(xr[1]))+'" y2="'+n(Y(0))+'" stroke="var(--line)"/><line x1="'+n(X(0))+'" y1="4" x2="'+n(X(0))+'" y2="'+n(4+h)+'" stroke="var(--line)"/>';
    D.cloud.forEach(p=>{if(p[0]>xr[0]&&p[0]<xr[1]&&p[1]>yr[0]&&p[1]<yr[1])b+='<circle cx="'+n(X(p[0]))+'" cy="'+n(Y(p[1]))+'" r="1.6" fill="var(--mute)" opacity=".38"/>'});
    const hit=q=>box.some(r=>q[0]<r[2]&&q[2]>r[0]&&q[1]<r[3]&&q[3]>r[1]);D.map.forEach(w=>{const x=X(w[1]),y=Y(w[2]);box.push([x-3,y-3,x+3,y+3])});
    D.map.forEach(w=>{const x=X(w[1]),y=Y(w[2]),l=MWD.textWidth(w[0],fs);let best=null;for(const R of [7,15,24,34]){for(const a of [0,180,-45,45,-135,135,-90,90]){const c=Math.cos(a*Math.PI/180),s=Math.sin(a*Math.PI/180),cx=x+c*(R+l/2*Math.abs(c)),cy=y+s*(R+3),q=[cx-l/2-1,cy-fs/2,cx+l/2+1,cy+fs/2];if(q[0]>1&&q[2]<W-1&&q[1]>3&&q[3]<h+4&&!hit(q)){best=[cx,cy,q,R];break}}if(best)break}
      b+='<circle cx="'+n(x)+'" cy="'+n(y)+'" r="4" fill="'+B+'" stroke="var(--card)" stroke-width="1.5"/>';if(best){box.push(best[2]);if(best[3]>10)b+='<line x1="'+n(x)+'" y1="'+n(y)+'" x2="'+n(best[0])+'" y2="'+n(best[1])+'" stroke="var(--mute)" stroke-width=".8"/>';t+=MWD.text(best[0],best[1]+fs*.35,w[0],{a:'middle',fs,w:600})}});
    el.innerHTML=MWD.svg(W,h+24,b+'<g class="hl">'+t+'</g>'+MWD.text(W/2,h+20,'first principal direction (7.7%) →',{a:'middle',fs:12,fill:'var(--mute)'})+'<g transform="translate(11 '+n(h/2)+') rotate(-90)">'+MWD.text(0,0,'second (7.0%) →',{a:'middle',fs:12,fill:'var(--mute)'})+'</g>','Words along the first two principal directions')});

  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
