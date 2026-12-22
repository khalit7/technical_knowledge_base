// The figures of lesson 5's Reading tab. Drawn with the course's shared drawings (MWD); the model's numbers come from MW, the bugs' from BPD (out/numbers.json).
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),f3=v=>MWD.fmt(v,3),T=MWD.text,A=MWD.arrow;
  const strip=$('bp-strip');if(strip)strip.innerHTML=MWD.strip({lesson:5});
  const anims=[],stat=[],add=(k,n,draw,label)=>{if($('bp-'+k+'c'))anims.push(RD.anim({card:'bp-'+k+'c',ctl:'bp-'+k+'k',list:'sx-'+k,n,draw:i=>draw($('bp-'+k+'f'),i),label,ms:5200}))},fixed=(k,f)=>{const e=$('bp-'+k+'f');if(e)stat.push(()=>f(e))};
  const G='var(--c2)',B='var(--c1)',M='var(--mute)',Wd=['cat','dog','sat'],F=MW.forward(MW.x,[MW.W1,MW.W2]),Q=MW.softmax(F.z),Yv=MW.oneHot(MW.y,3),dz=Q.map((v,i)=>v-Yv[i]),K=MW.backward(MW.x,[MW.W1,MW.W2],Yv),h=F.inputs[1],
    dh=[0,1,2].map(j=>MW.W2.reduce((s,r,i)=>s+r[j]*dz[i],0)),on=MW.W1.map(r=>r[0]*MW.x[0]+r[1]*MW.x[1]>0),da=dh.map((v,j)=>on[j]?v:0),c=v=>v.map(u=>[u]),U=['unit 1','unit 2','unit 3'];

  // the model, one prediction
  fixed('md',el=>MWD.draw(el,'model',{stage:'two',show:'forward'}));

  // the part of the graph that the first weight can reach. mode 'f': the change on its way forward; 'b': the slopes on their way back
  function graph(el,i,mode){const W=RD.width(el),sm=W<440,cx=W/2,bw=sm?176:210,bh=44,Y=[6,86,166,246,342,440],sw=(W-24)/3,X=[0,1,2].map(k=>4+k*(sw+8)),mid=k=>X[k]+sw/2;let b='';
    const box=(x,y,w,t,v,lit,d,dead)=>'<g'+(dead?' opacity=".55"':'')+'><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+bh+'" rx="9" fill="'+(lit?G:B)+'" fill-opacity="'+(lit?.16:.07)+'" stroke="'+(lit?G:'var(--line)')+'" stroke-width="1.6"/>'+T(x+w/2,y+17,t,{a:'middle',fs:12.5,fill:M})+(d?T(x+w/2-4,y+36,v,{a:'end',fs:15,w:700})+T(x+w/2+4,y+36,d,{fs:sm&&w<130?12.5:14.5,w:700,fill:G}):T(x+w/2,y+36,v,{a:'middle',fs:15,w:700}))+'</g>';
    const fw=mode==='f',L=fw?k=>i>=k:k=>i>=5-k,go=(x1,y1,x2,y2,lit)=>fw?A(x1,y1+2,x2,y2-3,lit?G:M,lit?2.4:1.3):A(x2,y2-2,x1,y1+3,lit?G:'var(--line)',lit?2.4:1.3),lab=(x,y,s,a)=>T(x,y,s,{a:a||'start',fs:sm?12:13,fill:M});
    // rows: 0 weight, 1 product, 2 sum and relu, 3 h1 = the unit's result is folded into row 2, 4 scores, 5 loss
    const t=fw?{w:i>=1?'+ 0.001':'',p:i>=1?'+ 0.002':'',s:i>=2?'+ 0.002':'',h:i>=2?'+ 0.002':'',z:i>=3?['+ 0.004','+ 0','− 0.002']:['','',''],l:i>=4?'+ 0.00448':''}:{w:i>=4?f3(K.grads[0][0][0]):'',p:i>=3?f3(da[0]):'',s:i>=3?f3(da[0]):'',h:i>=2?f3(dh[0]):'',z:i>=1?dz.map(f3):['','',''],l:'1'};
    const lit=fw?{w:i>=1,p:i>=1,s:i>=2,h:i>=2,z:i>=3,l:i>=4}:{w:i>=4,p:i>=3,s:i>=3,h:i>=2,z:i>=1,l:true},bx=cx-bw/2;
    b+=box(bx,Y[0],bw,'weight: unit 1, cats','0.5',lit.w,t.w)+box(bx,Y[1],bw,'× 2 cats','1',lit.p,t.p)+box(bx,Y[2],bw,'sum: + 0 × 1 dog','1',lit.s,t.s)+box(bx,Y[3],bw,'relu gives h₁','1',lit.h,t.h);
    b+=go(cx,Y[0]+bh,cx,Y[1],fw?lit.p:lit.w)+go(cx,Y[1]+bh,cx,Y[2],fw?lit.s:lit.p)+go(cx,Y[2]+bh,cx,Y[3],fw?lit.h:lit.s)+lab(cx+12,(Y[0]+bh+Y[1])/2+5,fw?'':'× 2')+lab(cx+12,(Y[1]+bh+Y[2])/2+5,fw?'':'× 1')+lab(cx+12,(Y[2]+bh+Y[3])/2+5,fw?'on: passes':'× 1 (on)');
    [0,1,2].forEach(k=>{const sx=cx+(k-1)*bw*.3,zero=k===1;b+=go(sx,Y[3]+bh,mid(k),Y[4],(fw?lit.z:lit.h)&&!zero)+box(X[k],Y[4],sw,Wd[k]+"'s score",f3(F.z[k]),lit.z&&(!fw||!zero),t.z[k]);
      b+=T((sx+mid(k))/2+(k===1?10:(k-1)*(sm?16:34)),(Y[3]+bh+Y[4])/2+4,'× '+f3(MW.W2[k][0]),{a:k===0?'end':'start',fs:sm?12:13,fill:M});
      const ex=4+(W-8)*(.2+.3*k);b+=go(mid(k),Y[4]+bh,ex,Y[5],(fw?lit.l:lit.z)&&(!fw||!zero))+(fw?T((mid(k)+ex)/2+(k===0?-9:9),(Y[4]+bh+Y[5])/2+5,'× '+f3(dz[k]),{a:k===0?'end':'start',fs:sm?11.5:13,fill:M}):'')});
    b+=box(4,Y[5],W-8,'softmax, then −ln of sat: the loss','2.408',lit.l,t.l);
    const say=fw?['','0.001 × 2 = 0.002','0.002 × 1 = 0.002','0.002 × 2 and 0.002 × −1','0.00266 + 0.00182 = 0.00448']:['the loss, for itself: 1','q − y','1.330 + 0 + 0.910 = 2.240','2.240 × 1 = 2.240','2.2405 × 2 = 4.481'];
    b+=T(cx,Y[5]+bh+26,say[i],{a:'middle',fs:16,w:700});
    el.innerHTML=MWD.svg(W,Y[5]+bh+38,b,(fw?'A change of 0.001 in one weight on its way to the loss':'The slopes of the loss on their way back to one weight')+', step '+(i+1))}
  add('gr',5,(el,i)=>graph(el,i,'f'),'Box');add('bk',5,(el,i)=>graph(el,i,'b'),'Box');

  // one multiply box
  fixed('bx',el=>{const W=RD.width(el),cx=W/2,sm=W<440,l=sm?62:cx-150,r=W-l,R=(x,y,w,t,v,c)=>'<rect x="'+(x-w/2)+'" y="'+y+'" width="'+w+'" height="48" rx="9" fill="'+B+'" fill-opacity=".08" stroke="var(--line)" stroke-width="1.6"/>'+T(x,y+18,t,{a:'middle',fs:12.5,fill:M})+T(x,y+38,v,{a:'middle',fs:16,w:700});let b='';
    b+=R(l,6,116,'the weight','2')+R(r,6,116,'h₁','1')+'<circle cx="'+cx+'" cy="150" r="24" fill="'+B+'" fill-opacity=".12" stroke="'+B+'" stroke-width="1.8"/>'+T(cx,157,'×',{a:'middle',fs:22,w:700})+R(cx,232,150,'its result','2');
    [[l,-1],[r,1]].forEach(([x,s])=>{b+=A(x-s*22,57,cx+s*18,128,B,1.8)+A(cx+s*32,136,x,58,G,2.4)});b+=A(cx-7,176,cx-7,229,B,1.8)+A(cx+7,230,cx+7,177,G,2.4);
    b+=T(cx+18,208,'arriving: 0.665',{fs:14,w:700,fill:G})+T(4,sm?168:112,'0.665 × 1',{fs:14,fill:M})+T(4,sm?186:130,'= 0.665',{fs:15,w:700,fill:G})+T(W-4,sm?168:112,'0.665 × 2',{a:'end',fs:14,fill:M})+T(W-4,sm?186:130,'= 1.330',{a:'end',fs:15,w:700,fill:G});
    el.innerHTML=MWD.svg(W,288,b,'A multiply box: 0.665 arrives; it hands 0.665 to the weight and 1.330 to h1')});

  // all 15 slopes on tables
  add('al',5,(el,i)=>{const g={color:G},B1=[{title:'x',M:c(MW.x),rows:['cats','dogs'],shade:false,lit:i===4},{title:'W₁',M:MW.W1,rows:U,color:'var(--ink)',shade:false},{title:'h',M:c(h),rows:U,shade:false,lit:i===1||i===3},{title:'W₂',M:MW.W2,rows:Wd,color:'var(--ink)',shade:false,lit:i===2},{title:'q − y',M:c(dz),rows:Wd,...g,lit:true}];
    const B2=[{title:'slopes for W₂',sub:'arriving × h',M:K.grads[1],rows:Wd,...g,lit:i===1,newRow:true},{title:'slopes for h',sub:'down the columns',M:c(dh),rows:U,...g,lit:i===2||i===3},{title:'after relu',sub:'unit 3 is off',M:c(da),rows:U,...g,lit:i===3||i===4},{title:'slopes for W₁',sub:'arriving × x',M:K.grads[0],rows:U,...g,lit:i===4}]
      .map((q,k)=>Object.assign(q,{cell:46},k<i?{}:{M:q.M.map(v=>v.map(()=>'?')),shade:false,lit:false,color:M}));
    MWD.draw(el,'blocks',{blocks:B1.concat(B2),dim:false,align:'left',label:'The backward pass on tables, step '+(i+1)})},'Move');

  // what is kept
  add('kp',6,(el,i)=>{const W=RD.width(el),cx=W/2,n=4,bw=(W-8-3*10)/4,X=k=>4+k*(bw+10),nm=['table 1','relu','table 2','loss'],sh=[['x','2, 1'],['on?','yes yes no'],['h','1, 1, 0'],['q','.665 .245 .090']],back=i===5;let b=T(4,14,back?'backward: last box first':i===0?'the model at rest':'forward',{fs:13,fill:M});
    nm.forEach((t,k)=>{const lit=!back&&k===i-1;b+='<rect x="'+X(k)+'" y="24" width="'+bw+'" height="50" rx="9" fill="'+(back?G:B)+'" fill-opacity="'+(lit||back?.2:.06)+'" stroke="'+(back?G:lit?B:'var(--line)')+'" stroke-width="1.8"/>'+T(X(k)+bw/2,54,t,{a:'middle',fs:13.5,w:700});
      if(k<3)b+=back?A(X(k+1)-1,49,X(k)+bw+1,49,G,2):A(X(k)+bw+1,49,X(k+1)-1,49,i>k+1?B:M,i>k+1?2:1.2);
      const full=k<i;b+='<rect x="'+X(k)+'" y="122" width="'+bw+'" height="62" rx="7" fill="'+B+'" fill-opacity="'+(full?.16:0)+'" stroke="var(--line)" stroke-dasharray="'+(full?'none':'4 4')+'"/>'+(full?T(X(k)+bw/2,144,sh[k][0],{a:'middle',fs:15,w:700})+T(X(k)+bw/2,168,sh[k][1],{a:'middle',fs:bw<92?10.5:13,fill:M}):'')+(full?(back?A(X(k)+bw/2,120,X(k)+bw/2,77,G,2):A(X(k)+bw/2,76,X(k)+bw/2,120,B,1.6)):'')
      +(back?T(X(k)+bw/2,204,'used '+['4th','3rd','2nd','1st'][k],{a:'middle',fs:12.5,w:700,fill:'var(--ink)'}):'')});
    b+=T(cx,232,['kept: nothing yet','kept: 2 numbers','kept: 2 numbers, 3 marks','kept: 5 numbers, 3 marks','kept: 8 numbers, 3 marks (the peak)','then dropped, from the right'][i],{a:'middle',fs:16,w:700});
    el.innerHTML=MWD.svg(W,244,b,'What the forward pass keeps for the backward pass, step '+(i+1))},'Moment');

  // three loss curves
  fixed('bg',el=>{const d=window.BPD.bugs,p=(a,n,col,dash)=>({pts:a.map((v,k)=>[k,v]),name:n,color:col,dash,dots:true});
    MWD.draw(el,'plot',{height:RD.width(el)<440?270:340,xr:[0,5],yr:[.2,100],logY:true,xTicks:[0,1,2,3,4,5],yTicks:[1,10,100],xLabel:'updates',yLabel:'loss',legend:true,lines:[p(d['1_wrong_sign'],'wrong sign','var(--bad)'),p(d['6_detached'],'cut graph','var(--c4)',true),p(d['1_right'],'right slopes',B)],label:'Loss over five updates: wrong sign climbs to 71.4, the cut graph falls to 1.297, right slopes reach 0.365'})});

  const all=()=>stat.forEach(f=>f()),re=()=>{all();anims.forEach(a=>a.redraw())};all();RD.onRender(all);RD.onResize(re);
})();
