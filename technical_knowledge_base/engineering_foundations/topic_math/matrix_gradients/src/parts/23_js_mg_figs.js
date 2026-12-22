// The figures of lesson 6's Reading tab. Drawn with the course's shared drawings (MWD); every number is computed here from the model's weights (MW) and checked by check_stages.mjs against the text.
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),T=MWD.text,A=MWD.arrow,f=(v,d)=>MWD.fmt(v,d===undefined?3:d);
  const strip=$('mg-strip');if(strip)strip.innerHTML=MWD.strip({lesson:6});
  const anims=[],stat=[],add=(k,n,draw,label)=>{if($('mg-'+k+'c'))anims.push(RD.anim({card:'mg-'+k+'c',ctl:'mg-'+k+'k',list:'sx-'+k,n,draw:i=>draw($('mg-'+k+'f'),i),label,ms:5600}))},fixed=(k,d)=>{const e=$('mg-'+k+'f');if(e)stat.push(()=>d(e))};
  const G='var(--c2)',B='var(--c1)',M='var(--mute)',I='var(--ink)',Wd=['cat','dog','sat'],In=['cats','dogs'],Tx=['text 1','text 2'],W=MW.W,z=[2,1,0],q=MW.softmax(z),J=q.map((a,i)=>q.map((b,j)=>(i===j?a:0)-a*b)),
    mm=(P,Q)=>P.map(r=>Q[0].map((_,j)=>r.reduce((s,v,k)=>s+v*Q[k][j],0))),tr=P=>P[0].map((_,j)=>P.map(r=>r[j])),hide=P=>P.map(r=>r.map(()=>'?')),col=v=>v.map(u=>[u]);
  // a block that is not known yet: question marks, grey
  const seen=(on,b)=>on?b:Object.assign({},b,{M:hide(b.M),shade:false,lit:false,color:M}),blocks=(el,bs,label)=>MWD.draw(el,'blocks',{blocks:bs,dim:false,align:'left',label});

  // 1: nudging one score fills one column of softmax's Jacobian
  add('sj',4,(el,i)=>blocks(el,[{title:'z',sub:'scores',M:col(z.map((v,k)=>k===i-1?v+' + 0.001':String(v))),rows:Wd,cell:86,shade:false,lit:true,hl:i?[[i-1,0]]:[]},{title:'q',sub:'probabilities',M:col(q),rows:Wd,shade:false,before:'softmax'},
    {title:'J',sub:'one column per nudged score',M:J.map(r=>r.map((v,j)=>j<i?v:'?')),rows:Wd,cols:Wd,newRow:true,shade:'sign',cell:66,color:I,lit:i>0,hl:i?[0,1,2].map(r=>[r,i-1]):[]}],'Softmax Jacobian, '+i+' of 3 columns filled'),'Column');

  // 2: a row of slopes through softmax, then through W
  const g=[[0,0,-1/q[2]]],s=mm(g,J),gx=mm(s,W);
  add('vjp',4,(el,i)=>{const nr=RD.width(el)<590,cw=nr?58:52;blocks(el,[{title:'g',sub:'slopes for q',M:g,cols:Wd,color:G,cell:cw,shade:'sign',lit:i===0,rowLabel:'Through softmax'},{title:'J',sub:'softmax, 3 × 3',M:J,rows:Wd,cols:Wd,color:I,before:'×',shade:false,cell:nr?70:56,newRow:nr,hl:i===1?[[0,0],[1,0],[2,0]]:[]},
    seen(i>0,{title:'g J',sub:'slopes for the scores',M:s,cols:Wd,color:G,cell:cw,before:'=',newRow:nr,shade:'sign',lit:i===1||i===2,hl:i===1?[[0,0]]:[]}),
    ...(nr?[]:[seen(i>0,{title:'g J',sub:'slopes for the scores',M:s,cols:Wd,color:G,cell:cw,newRow:true,shade:'sign',rowLabel:'Through the weights',lit:i===2})]),{title:'W',sub:'its own Jacobian, 3 × 2',M:W,rows:Wd,cols:In,color:I,before:'×',newRow:nr,shade:false,rowLabel:nr?'Through the weights':undefined},seen(i>2,{title:'g J W',sub:'slopes for x',M:gx,cols:In,color:G,cell:58,before:'=',shade:'sign',lit:i===3})],'Slopes going back through softmax and W, step '+(i+1))},'Step');

  // 3: one table per text, and their sum
  const X=[[2,1],[0,1]],Q=mm(X,tr(W)).map(r=>MW.softmax(r)),Gm=Q.map((r,t)=>r.map((v,k)=>v-(k===[2,0][t]?1:0))),one=t=>Gm[t].map(a=>X[t].map(b=>a*b)),all=mm(tr(Gm),X);
  add('lin',4,(el,i)=>blocks(el,[{title:'X',sub:'inputs',M:X,rows:Tx,cols:In,shade:false,lit:true,hl:i===1?[[0]]:i===2?[[1]]:[]},{title:'G = Q − Y',sub:'slopes arriving',M:Gm,rows:Tx,cols:Wd,color:G,shade:'sign',lit:true,hl:i===1?[[0]]:i===2?[[1]]:[]},
    seen(i>0,{title:'text 1',sub:'its column × its row',M:one(0),rows:Wd,cols:In,color:G,newRow:true,shade:'sign',lit:i===1,hl:i===3?[[2,1]]:[]}),seen(i>1,{title:'text 2',sub:'its column × its row',M:one(1),rows:Wd,cols:In,color:G,before:'+',shade:'sign',lit:i===2,hl:i===3?[[2,1]]:[]}),
    seen(i>2,{title:'Gᵀ X',sub:'slopes for W',M:all,rows:Wd,cols:In,color:G,before:'=',newRow:true,shade:'sign',lit:true,hl:[[2,1]]})],'Slopes of the weights from two texts, step '+(i+1)),'Step');

  // 4: which products fit
  fixed('sha',el=>{const w=RD.width(el),u=w<360?15:18,H0=54,rowsD=[['5 texts',[['Gᵀ',3,5],['X',5,2]],1,'fits: 3 × 2'],['',[['Gᵀ',3,5],['Xᵀ',2,5]],0,'5 does not meet 2'],['2 texts',[['Gᵀ',3,2],['X',2,2]],1,'fits: 3 × 2'],['',[['Gᵀ',3,2],['Xᵀ',2,2]],2,'fits too, and is wrong']];let y=6,b='';
    rowsD.forEach(([t,ps,ok,say])=>{if(t){b+=T(2,y+13,t,{fs:13.5,w:700});y+=24}const h=Math.max(...ps.map(p=>p[1]))*u;let x=2;
      ps.forEach((p,k)=>{const pw=p[2]*u,ph=p[1]*u,c=k?B:G;b+='<rect x="'+x+'" y="'+(y+(h-ph)/2)+'" width="'+pw+'" height="'+ph+'" rx="3" fill="'+c+'" fill-opacity=".16" stroke="'+c+'" stroke-width="1.6"/>'+T(x+pw/2,y+h/2+5,p[0],{a:'middle',fs:14,w:700})+T(x+pw/2,y+h+15,p[1]+' × '+p[2],{a:'middle',fs:12,fill:M});x+=pw+(k?14:12)});
      const c=ok===1?'var(--good)':'var(--bad)';x=2+(t==='5 texts'||ps[0][2]===5?5+(5):4)*u+34;b+=T(x,y+h/2+5,(ok===1?'✓ ':ok===2?'! ':'✗ ')+say,{fs:13,w:600,fill:c});y+=h+30});
    el.innerHTML=MWD.svg(w,y,b,'Products of the slopes and the inputs, with 5 texts and with 2')});

  // 5: a bias, copied and added
  const sum=[tr(Gm).map(r=>r[0]+r[1])];
  add('bro',3,(el,i)=>blocks(el,[{title:'b',sub:'one number per word',M:[[0,0,0]],cols:Wd,shade:false,cell:62,lit:i===0},{title:'copies',sub:'one per text, added to the scores',M:[[0,0,0],[0,0,0]],rows:Tx,cols:Wd,shade:false,cell:62,before:'→',newRow:true,lit:i===0},
    seen(i>0,{title:'G',sub:'slopes for the copies',M:Gm,rows:Tx,cols:Wd,color:G,cell:62,digits:4,newRow:true,shade:'sign',lit:i===1}),seen(i>1,{title:'slopes for b',sub:'the rows, added',M:sum,cols:Wd,color:G,cell:62,digits:4,before:'→',newRow:true,shade:'sign',lit:true})],'A bias forwards and backwards, step '+(i+1)),'Step');

  // 6: layer norm forwards (left, downwards) and backwards (right, upwards)
  const x=[2,1,0,-1],av=v=>v.reduce((p,c)=>p+c,0)/v.length,c=x.map(v=>v-av(x)),sp=Math.sqrt(av(c.map(v=>v*v))),o=c.map(v=>v/sp),gn=[.3,-.3,-.9,.2],along=av(gn.map((v,k)=>v*o[k])),d1=gn.map((v,k)=>(v-o[k]*along)/sp),d2=d1.map(v=>v-av(d1));
  add('norm',5,(el,i)=>{const w=RD.width(el),cw=(w-18)/2,rh=104,bw=cw/4;let b='';
    const panel=(X0,Y0,t,v,on,lit,colr,mx,d)=>{b+=T(X0,Y0+13,t,{fs:13,w:700,fill:on?I:M});const mid=Y0+58,u=26/mx;b+='<line x1="'+X0+'" x2="'+(X0+cw)+'" y1="'+mid+'" y2="'+mid+'" stroke="var(--line)" stroke-width="1.4"/>';
      v.forEach((a,k)=>{const cx=X0+bw*(k+.5);if(!on){b+=T(cx,mid-5,'?',{a:'middle',fs:13,fill:M});return}const h=Math.abs(a)*u,up=a>=0;b+='<rect x="'+(cx-bw*.3)+'" y="'+(up?mid-h:mid)+'" width="'+bw*.6+'" height="'+Math.max(h,1)+'" rx="2" fill="'+colr+'" fill-opacity="'+(lit?.75:.3)+'"/>'+T(cx,up?mid-h-4:mid+h+12,f(a,d),{a:'middle',fs:w<400?11:12,w:lit?700:400})})};
    const arrow=(X0,Y0,up,t,on)=>{b+=up?A(X0+16,Y0+18,X0+16,Y0,on?G:M,2):A(X0+16,Y0,X0+16,Y0+18,on?B:M,2);b+=T(X0+30,Y0+13,t,{fs:12,fill:M})};
    const R=cw+18,y=k=>4+k*(rh+22);
    panel(0,y(0),'x',x,true,i===0,B,1.6,3);arrow(0,y(0)+rh-6,false,'− average 0.5',i===0);panel(0,y(1),'c',c,true,i===0,B,1.6,3);arrow(0,y(1)+rh-6,false,'÷ spread 1.118',i===1);panel(0,y(2),'output o',o,i>=1,i===1,B,1.6,3);
    panel(R,y(2),'g arrives',gn,i>=2,i===2,G,1,3);arrow(R,y(1)+rh-6,true,'− along o, ÷ spread',i===3);panel(R,y(1),'slopes for c',d1,i>=3,i===3,G,1,3);arrow(R,y(0)+rh-6,true,'− average',i===4);panel(R,y(0),'slopes for x',d2,i>=4,i===4,G,1,3);
    el.innerHTML=MWD.svg(w,y(2)+rh-4,b,'Layer norm forwards and backwards, step '+(i+1))},'Step');

  // 7: forward mode for the temperature
  const dz=z.map(v=>-v),dq=J.map(r=>r.reduce((s,v,k)=>s+v*dz[k],0));
  add('jvp',3,(el,i)=>blocks(el,[{title:'T',sub:'value',M:[[1]],shade:false,cell:62,lit:i===0},{title:'rate',sub:'per unit of T',M:[[1]],color:'var(--c5)',cell:62,shade:'sign',before:'and',lit:i===0},
    {title:'z ÷ T',sub:'value',M:col(z),rows:Wd,shade:false,cell:62,newRow:true,lit:i===1},seen(i>0,{title:'rate',sub:'−z',M:col(dz),color:'var(--c5)',cell:62,shade:'sign',before:'and',lit:i===1}),
    {title:'q',sub:'value',M:col(q),rows:Wd,shade:false,cell:62,newRow:true,lit:i===2},seen(i>1,{title:'rate',sub:'J × (−z)',M:col(dq),color:'var(--c5)',cell:62,shade:'sign',before:'and',lit:i===2})],'Rates of change carried forwards from the temperature, step '+(i+1)),'Step');

  const redraw=()=>{anims.forEach(a=>a.redraw());stat.forEach(d=>d())};stat.forEach(d=>d());RD.onRender(()=>stat.forEach(d=>d()));RD.onResize(redraw);
  window.MGF={J,s,gx,Gm,all,sum:sum[0],o,d1,d2,dq};
})();
