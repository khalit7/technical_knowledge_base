// The flat figures of lesson 7: strengths (3), the normal equations (5), the two sliders (6), the ridge path (7). Blocks and curves come from the course's shared drawings (MWD).
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('rk-strip');if(strip)strip.innerHTML=MWD.strip({lesson:7});
  const stat=[],anims=[],r1=v=>v.toFixed(1);

  // 3 strengths of the scores and of the first matrix
  stat.push(()=>{const el=$('rk-rkf'),D=window.RKD;if(!el||!D)return;MWD.draw(el,'plot',{height:300,logY:true,yr:[1e-5,1e4],xr:[1,260],xTicks:[1,64,128,192,256],yTicks:[1e4,100,1,.01,.0001],xLabel:'direction, strongest first',yLabel:'strength',
    lines:[{pts:D.scores.map((v,i)=>[i+1,v]),name:'table of scores',color:'var(--c1)'},{pts:D.W1.map((v,i)=>[i+1,v]),name:'first matrix',color:'var(--c4)',dash:true}],hlines:[{y:D.tol,label:'tolerance 0.51'}],label:'Strengths of 1,000 by 2,000 scores: 128 of them large, then a drop to rounding errors'})});

  // 5 from three equations to two
  if($('rk-nmc'))anims.push(RD.anim({card:'rk-nmc',ctl:'rk-nmk',list:'sx-rk-nm',n:4,ms:5200,label:'Normal equations',draw:i=>{
    const W=[[1,0],[0,1],[1,-2]],Wt=[[1,0,1],[0,1,-2]],s=[[0],[0],[1]],B=o=>Object.assign({shade:false},o),e2=[[''],['']],WW=[['',''],['','']];
    const top=[B({title:'W',sub:'3 × 2',M:W,cols:['cats','dogs']}),B({title:'x',sub:'unknown',M:[['x₁'],['x₂']],cols:[''],before:'×'}),B({title:'s',sub:'out of reach',M:s,cols:[''],before:'=',color:'var(--c2)'})];
    const b=i===0?top:i===1?[B({title:'Wᵀ',sub:'2 × 3',M:Wt,rows:['cats','dogs'],shade:true}),B({title:'W',sub:'3 × 2',M:W,cols:['cats','dogs'],before:'×'}),B({title:'WᵀW',sub:'2 × 2',M:[[2,-2],[-2,5]],rows:['cats','dogs'],cols:['cats','dogs'],before:'=',newRow:true,hl:[[0,0],[0,1],[1,0],[1,1]]})]:
      i===2?[B({title:'Wᵀ',sub:'2 × 3',M:Wt,rows:['cats','dogs'],shade:true}),B({title:'s',sub:'what we want',M:s,cols:[''],before:'×',color:'var(--c2)'}),B({title:'Wᵀs',sub:'2 × 1',M:[[1],[-2]],cols:[''],before:'=',hl:[[0,0],[1,0]]})]:
      [B({title:'WᵀW',sub:'2 × 2',M:[[2,-2],[-2,5]]}),B({title:'x',sub:'unknown',M:[['x₁'],['x₂']],before:'×'}),B({title:'Wᵀs',sub:'2 × 1',M:[[1],[-2]],before:'='}),B({title:'x',sub:'solved',M:[['1/6'],['−1/3']],before:'→',newRow:true,color:'var(--good)',hl:[[0,0],[1,0]]})];
    MWD.draw($('rk-nmf'),'blocks',{dim:false,blocks:b,label:['W x = s has no solution','W transpose times W','W transpose times s','The normal equations and their solution'][i]})}}));

  // 6 two sliders: predicted and measured seconds, the sum of squares, the two slopes
  const X=[[2,1],[0,1],[1,0]],y=[1.8,.4,.4],NM=['"cat dog cat"','"dog"','"cat"'];
  function ls(){const el=$('rk-lsf');if(!el)return;const w=[+$('rk-w1').value,+$('rk-w2').value],p=X.map(r=>r[0]*w[0]+r[1]*w[1]),er=y.map((v,i)=>v-p[i]),W=RD.width(el),L=W<420?92:108,mx=3.7,u=(W-L-14)/mx,h=46;$('rk-w1v').textContent=F(w[0],2);$('rk-w2v').textContent=F(w[1],2);
    let b='';for(let v=0;v<=3;v++)b+='<line x1="'+r1(L+v*u)+'" y1="4" x2="'+r1(L+v*u)+'" y2="'+(3*h+6)+'" stroke="var(--line)"/>'+T(L+v*u,3*h+21,v+(v===3?' seconds':''),{a:'middle',fs:11.5,fill:'var(--mute)'});
    X.forEach((_,i)=>{const Y=i*h+12;b+=T(L-8,Y+17,NM[i],{a:'end',fs:13})+'<rect x="'+L+'" y="'+Y+'" width="'+r1(Math.max(1,p[i]*u))+'" height="18" rx="3" fill="var(--c1)" fill-opacity=".45"/>';
      if(Math.abs(er[i])>1e-9)b+='<line x1="'+r1(L+p[i]*u)+'" y1="'+(Y+9)+'" x2="'+r1(L+y[i]*u)+'" y2="'+(Y+9)+'" stroke="var(--c2)" stroke-width="5"/>';
      b+='<circle cx="'+r1(L+y[i]*u)+'" cy="'+(Y+9)+'" r="6" fill="var(--c3)" stroke="var(--card)" stroke-width="2"/>'+T(Math.min(W-78,L+Math.max(p[i],y[i])*u+12),Y+14,'error '+F(Math.round(er[i]*100)/100,2),{fs:12.5,w:600})});
    el.innerHTML=MWD.svg(W,3*h+28,b,'Predicted and measured seconds for three phrases');
    const g=j=>2*X.reduce((t,r,i)=>t-r[j]*er[i],0),z=(v,d)=>F(Math.abs(v)<5e-7?0:+v.toFixed(d),d);$('rk-lsq').textContent=z(er.reduce((t,v)=>t+v*v,0),3);$('rk-ls1').textContent=z(g(0),2);$('rk-ls2').textContent=z(g(1),2)}
  stat.push(ls);if($('rk-w1')){['rk-w1','rk-w2'].forEach(i=>$(i).addEventListener('input',ls));$('rk-lsb').addEventListener('click',()=>{$('rk-w1').value=.6;$('rk-w2').value=.5;ls()})}

  // 7 three almost parallel lines and the path of the ridge weights
  let al=0;const rw=a=>{const d=-3/(1+a),t=15201/(15201+a);return[(t+d)/2,(t-d)/2]};
  function rg(){const el=$('rk-rgf');if(!el)return;const W=RD.width(el),xr=[-1.6,1.4],yr=[-.4,2.6],S=Math.min(W-46,430),u=S/3,x0=34+(W-46-S)/2,Xp=v=>x0+(v-xr[0])*u,Y=v=>8+(yr[1]-v)*u;let g='',ax='',t='';
    for(let v=-1;v<=1;v++){g+='<line x1="'+r1(Xp(v))+'" y1="8" x2="'+r1(Xp(v))+'" y2="'+r1(8+S)+'" stroke="'+(v?'var(--line)':'var(--mute)')+'"/>';ax+=T(Xp(v),S+24,F(v,0),{a:'middle',fs:11.5,fill:'var(--mute)'})}
    for(let v=0;v<=2;v++){g+='<line x1="'+r1(x0)+'" y1="'+r1(Y(v))+'" x2="'+r1(x0+S)+'" y2="'+r1(Y(v))+'" stroke="'+(v?'var(--line)':'var(--mute)')+'"/>';ax+=T(x0-7,Y(v)+4,F(v,0),{a:'end',fs:11.5,fill:'var(--mute)'})}
    [[50,50,50],[50,51,52],[51,50,49]].forEach(q=>{const f=x=>(q[2]-q[0]*x)/q[1];g+='<line x1="'+r1(Xp(-1.6))+'" y1="'+r1(Y(f(-1.6)))+'" x2="'+r1(Xp(1.4))+'" y2="'+r1(Y(f(1.4)))+'" stroke="var(--c1)" stroke-width="1.5" opacity=".75"/>'});
    const pts=[];for(let k=-3;k<=7;k+=.05)pts.push(rw(Math.pow(10,k)));g+='<path d="M'+[rw(0)].concat(pts).map(p=>r1(Xp(p[0]))+' '+r1(Y(p[1]))).join('L')+'" fill="none" stroke="var(--c4)" stroke-width="3.2"/>';
    const w=rw(al);t+='<circle cx="'+r1(Xp(.5))+'" cy="'+r1(Y(.5))+'" r="6" fill="var(--c3)" stroke="var(--card)" stroke-width="2"/><circle cx="'+r1(Xp(w[0]))+'" cy="'+r1(Y(w[1]))+'" r="8" fill="none" stroke="var(--c4)" stroke-width="3.5"/>';
    t+='<g class="hl">'+T(Xp(.5)+12,Y(.5)-8,'truth',{fs:13,w:600,fill:'var(--c3)'})+T(Xp(w[0])+(al>50?-13:14),Y(w[1])+(al>50?19:-7),'('+F(w[0],al?3:0)+', '+F(w[1],al?3:0)+')',{fs:13,w:600,a:al>50?'end':'start'})+'</g>';
    el.innerHTML=MWD.svg(W,S+32,'<clipPath id="rk-rgcl"><rect x="'+r1(x0)+'" y="8" width="'+r1(S)+'" height="'+r1(S)+'"/></clipPath><g clip-path="url(#rk-rgcl)">'+g+'</g>'+ax+t,'The weights that ridge finds, for alpha = '+al);
    $('rk-rgc').innerHTML='<b>'+({0:'α = 0: plain least squares, (−1, 2). It fits all three measured times exactly.',1:'α = 1: (−0.250, 1.250). The difference has halved.',9:'α = 9: (0.350, 0.650). No negative time any more.',99:'α = 99: (0.482, 0.512), next to the truth.',15201:'α = 15,201: (0.250, 0.250). Too much: both weights are half of what they should be.'})[al]+'</b>'}
  stat.push(rg);if($('rk-rgb'))RD.seg($('rk-rgb'),m=>{al=+m;rg()});

  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
