// The Reading tab's figures of lesson 15. Curves come from the course's shared drawings (MWD, src/world/world_draw.js), data from 22_js_mi_data.js (compute.py).
// The tables, the bars, the whisper, the two stories, the dots and the counted dice are drawn here. Colours: what is left or the candidates blue, the truth green,
// what is saved or certified orange, a table without a link grey.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.MI)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:15});
  const anims=[],WD=['cat','dog','sat'],J=[[1,1,2],[2,1,1]],l2=Math.log2,ln=Math.log;
  const blue='var(--c1)',truth='var(--c3)',save='var(--c2)',ink='var(--ink)',mute='var(--mute)',line='var(--line)',soft='var(--soft)';
  const add=(k,n,draw,label)=>{if($('mi-'+k+'c'))anims.push(RD.anim({card:'mi-'+k+'c',ctl:'mi-'+k+'k',list:'sx-m-'+k,n,draw,label,ms:5600}))};
  const R=(x,y,w,h,c,op,s,sw)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="4" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(s?' stroke="'+s+'" stroke-width="'+(sw||1.5)+'"':'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const halo=s=>'<g class="hl">'+s+'</g>',put=(k,s)=>{const e=$('mi-'+k);if(e)e.innerHTML=s};
  // a table of the toddler's pairs: cell(i,j) gives {t, f (fill), o (opacity), s (stroke), w (weight), c (text colour)}
  function table(W,cell,o){const L=54,cw=Math.min(120,(W-L-6-(o.tot?48:0))/3),ch=o.ch||46,x0=L+Math.max(0,(W-L-6-(o.tot?48:0)-3*cw)/2),y0=o.y0||44;let b=T(x0+1.5*cw,y0-26,'next word',{a:'middle',fs:12,fill:mute})+T(x0-10,y0-8,'before',{a:'end',fs:12,fill:mute});
    WD.forEach((w,j)=>b+=T(x0+(j+.5)*cw,y0-8,w,{a:'middle',fs:13,w:600}));
    J.forEach((r,i)=>{b+=T(x0-10,y0+(i+.5)*ch+5,WD[i],{a:'end',fs:13,w:600});r.forEach((v,j)=>{const c=cell(i,j);b+=R(x0+j*cw+2,y0+i*ch+2,cw-4,ch-4,c.f,c.o,c.s||line,c.s?2:1)+T(x0+(j+.5)*cw,y0+(i+.5)*ch+5,c.t,{a:'middle',fs:14,w:c.w||600,fill:c.c||ink})});
      if(o.tot)b+=T(x0+3*cw+24,y0+(i+.5)*ch+5,o.tot[i],{a:'middle',fs:13,fill:mute})});
    if(o.col)o.col.forEach((v,j)=>b+=T(x0+(j+.5)*cw,y0+2*ch+18,v,{a:'middle',fs:13,fill:mute}));
    return {b,x0,cw,y1:y0+2*ch}}

  // 1 keep a column and ask what came before
  add('ce',4,i=>{const el=$('mi-cef'),W=RD.width(el),k=[-1,2,1,0][i],tot=k<0?0:J[0][k]+J[1][k],pr=k<0?[.5,.5]:[J[0][k]/tot,J[1][k]/tot];
    const t=table(W,(a,b)=>({t:J[a][b]+'/8',f:k<0?blue:b===k?blue:soft,o:k<0?.12:b===k?.3:1,s:b===k?blue:0,c:k<0||b===k?ink:mute}),{tot:['4/8','4/8'],col:['3/8','2/8','3/8']});let b=t.b,y=t.y1+44;
    b+=T(8,y,k<0?'word before, if you know nothing':'word before, once you hear '+WD[k],{fs:13,w:600});
    pr.forEach((p,a)=>{const yy=y+12+a*32,w=p*(W-120);b+=T(46,yy+18,WD[a],{a:'end',fs:13,w:600})+R(54,yy,w,24,blue,.7)+T(60+w,yy+17,k<0||k===1?'1/2':Math.abs(p-2/3)<.01?'2/3':'1/3',{fs:13,w:700})});
    el.innerHTML=MWD.svg(W,y+82,b,'The table of word pairs'+(k<0?'':' with the column of '+WD[k]+' kept')+' and the probabilities of the word before');
    put('cen',['Nothing known: 1 bit of surprise at the word before','After hearing sat: 0.918 bits left','After hearing dog: 1 bit left','After hearing cat: 0.918 bits left'][i])},'Next word heard');

  // 2 surprise left and saved
  add('mi',4,i=>{const el=$('mi-mif'),W=RD.width(el),I=.0612781,H=[l2(8/3)*.75+.5,1],S=v=>v/1.62*(W-24),rows=i<2?[[0,i]]:[[0,1],[1,i-2]];let b='';
    [0,1].forEach(r=>{const y=10+r*108,h=H[r],row=rows.find(q=>q[0]===r);b+=halo(T(12,y+13,r?'the word before':'the next word',{fs:13,w:700}));
      if(!row){b+='<rect x="12" y="'+(y+24)+'" width="'+S(h)+'" height="38" rx="4" fill="none" stroke="'+line+'" stroke-dasharray="5 4"/>';return}
      const kn=row[1],l=kn?h-I:h;b+=R(12,y+24,S(l),38,blue,.7)+(kn?R(12+S(l)+1.5,y+24,Math.max(3,S(I)-1.5),38,save,1):'')+halo(T(12+S(l)/2,y+48,(kn?'left ':'')+F(l,3),{a:'middle',fs:14,w:700}))+(kn?T(12+S(h),y+80,'saved 0.061',{a:'end',fs:13,w:700,fill:save}):'')});
    el.innerHTML=MWD.svg(W,208,b,'Bars of surprise in bits, left and saved');
    put('min',['The next word without help: 1.561 bits','1.561 − 1.5 = 0.061 bits saved','The word before without help: 1 bit','1 − 0.939 = 0.061 bits saved: the same'][i])},'Savings');

  // 3 real table, independent table, ratio, terms
  const IND=[3,2,3],RT=[['2/3','1','4/3'],['4/3','1','2/3']],TM=[[-.0731,0,.1038],[.1038,0,-.0731]];
  add('kl',4,i=>{const el=$('mi-klf'),W=RD.width(el),up=(a,b)=>J[a][b]*2>IND[b]?1:J[a][b]*2<IND[b]?-1:0;
    const col=(a,b,t)=>({t,f:up(a,b)>0?save:up(a,b)<0?blue:soft,o:up(a,b)?.35:1,s:up(a,b)>0?save:up(a,b)<0?blue:0});let b='',h;
    if(i<2){const t=table(W,(a,c)=>i?{t:IND[c]+'/16',f:mute,o:.05+.06*IND[c]}:{t:J[a][c]*2+'/16',f:truth,o:.08+.1*J[a][c]*2},{tot:['8/16','8/16'],col:['6/16','4/16','6/16'],ch:58});b=t.b;h=t.y1+30}
    else{const t=table(W,(a,c)=>col(a,c,i===2?RT[a][c]:(TM[a][c]<0?'−':TM[a][c]?'+':'')+F(Math.abs(TM[a][c]),3)),{ch:58});b=t.b;h=t.y1+30}
    el.innerHTML=MWD.svg(W,h,b,['The real table','The table if the words were independent','The real table divided by the independent one','Each cell\'s part of the mutual information'][i]);
    put('kln',['The real table','If the word before told nothing: row total × column total','4/3: a third more often than without a link','Added up: 0.061 bits'][i]);
    put('klp',['Green: how often each pair really comes, in sixteenths.','Grey: how often it would come if the two words were independent. The totals are the same.','Orange: pairs that come more often than without a link. Blue: pairs that come less often.','Each cell: log₂ of the ratio, weighted by how often the pair really comes. In bits.'][i])},'Tables');

  // 4 correlation
  add('co',2,i=>{const el=$('mi-cof'),W=RD.width(el),f=i?x=>x*x:x=>x,g=i?()=>2/3:x=>x;
    el.innerHTML=MWD.plot({width:W,height:Math.min(320,Math.max(240,W*.6)),xr:[-1.4,1.4],yr:[-1.4,1.4],xTicks:[-1,0,1],yTicks:[-1,0,1],xLabel:'X',yLabel:'Y',lines:[{pts:[[-1.35,g(-1.35)],[1.35,g(1.35)]],color:save,dash:true}],points:[-1,0,1].map(x=>({x,y:f(x),color:blue})),label:'Three points and the straight line that fits them best'});
    put('con',i?'Y = X squared: correlation 0, mutual information 0.918 bits':'Y = X: correlation 1')},'Links');

  // 5 the whisper
  add('dp',4,i=>{const el=$('mi-dpf'),W=RD.width(el),B=[[0,1]].concat(MI.whisper),n=11,x0=36,pw=W-x0-8,H=300,yb=H-58,ph=yb-24,bw=pw/n,show=[1,2,3,11][i];let b='';
    [0,.5,1].forEach(v=>b+=Ln(x0,yb-v*ph,W-8,yb-v*ph,line,1)+T(x0-6,yb-v*ph+4,v,{a:'end',fs:11,fill:mute}));
    B.forEach((q,k)=>{const x=x0+k*bw+3,h=q[1]*ph,on=k<show,cur=k===show-1&&i<3;b+=on?R(x,yb-h,bw-6,h,k?blue:truth,cur?.95:.55):'<rect x="'+x+'" y="'+(yb-h)+'" width="'+(bw-6)+'" height="'+h+'" rx="4" fill="none" stroke="'+line+'" stroke-dasharray="4 3"/>';
      if(on&&(k<3||k===5||k===10))b+=halo(T(x+bw/2-3,yb-h-7,F(q[1],3),{a:'middle',fs:12,w:700}));b+=T(x+bw/2-3,yb+17,k?k:'X',{a:'middle',fs:12,fill:mute,w:k<3?700:400})});
    b+=T(x0+bw*1.5,yb+33,'Y',{a:'middle',fs:12,w:700})+T(x0+bw*2.5,yb+33,'Z',{a:'middle',fs:12,w:700})+T(x0+pw/2,yb+52,'child in the row (X: the secret itself)',{a:'middle',fs:12,fill:mute});
    el.innerHTML=MWD.svg(W,H,b,'Bits about the secret that each child\'s word still tells');
    put('dpn',['The secret itself: 1 bit','The first child: 1 − 0.469 = 0.531 bits','The second child: 1 − 0.680 = 0.320 bits','Down with every child, never up'][i])},'Children');

  // 6 two stories
  add('nc',4,i=>{const el=$('mi-ncf'),W=RD.width(el),H=276;let b='';const box=(x,y,w,s,c,on)=>R(x-w/2,y,w,36,c,on?.3:.08,on?c:line,on?2.2:1)+T(x,y+24,s,{a:'middle',fs:15,w:700,fill:on?ink:mute});
    const pw=Math.min(96,W*.25),cx=W*.2,sx=W*.8,yB=22,yC=100;
    b+=T(W/2,14,'the word before',{a:'middle',fs:12,fill:mute})+box(W/2,yB,pw,'cat',truth,1)+T(W/2,yC+24,'candidates',{a:'middle',fs:12,fill:mute});
    const p=i===1?0:i===2?1:-1;b+=box(cx,yC,pw,'sat',blue,p!==1)+box(sx,yC,pw,'dog',blue,p!==0);
    if(p>=0){const q=p?sx:cx,r=p?cx:sx;b+=MWD.arrow(W/2+(p?1:-1)*pw*.35,yB+38,q,yC-4,save,2.4)+halo(T((W/2+q)/2+(p?14:-14),yB+66,p?'1/4':'1/2',{a:p?'start':'end',fs:13,w:700}))+T(q,yC+54,'the partner',{a:'middle',fs:12.5,w:600,fill:save})+T(r,yC+54,'a stranger, '+(p?'3/8':'2/8'),{a:'middle',fs:12.5,fill:mute})}
    const S=[['story one: sat is the partner',4],['story two: dog is the partner',3]];S.forEach((s,k)=>{const y=yC+82+k*48,on=i===3||i===k+1||(i===2&&k===0),w=s[1]/4*(W-90);b+=T(8,y,s[0],{fs:12.5,w:600,fill:on?ink:mute});b+=on?R(8,y+7,w,20,save,k===p||i===3?.85:.4)+T(14+w,y+22,s[1]+'/32',{fs:13,w:700}):'<rect x="8" y="'+(y+7)+'" width="'+w+'" height="20" rx="4" fill="none" stroke="'+line+'" stroke-dasharray="4 3"/>'});
    el.innerHTML=MWD.svg(W,H+2,b,'The word cat, two candidates sat and dog, and how often each story happens');
    put('ncn',['Which one followed cat: sat or dog?','1/2 × 2/8 = 4/32','1/4 × 3/8 = 3/32','4 to 3: sat with 4/7 = 0.571'][i]);
    put('ncp',i===0?'The word before, and the two candidates in random order. The two bars will show how often each story happens.':'Orange arrow: the partner, with its probability after cat. The stranger has the probability it has in general. Bars: how often each story happens.')},'Stories');

  // 7 single games, their average, more candidates
  add('bd',3,i=>{const el=$('mi-bdf'),W=RD.width(el),tr=.0424748,av=.021314;
    const h=Math.min(260,Math.max(200,W*.5));if(i<2){const x0=20,pw=W-40,X=v=>x0+(v+.5)/.9*pw,y=h-94,m={};MI.games2.forEach(g=>{const s=(ln(2)-g[3]).toFixed(5);m[s]=(m[s]||0)+g[2]});let b=Ln(x0,y+46,x0+pw,y+46,mute,1.2);
      [-.4,-.2,0,.2,.4].forEach(v=>b+=Ln(X(v),y+46,X(v),y+51,mute,1)+T(X(v),y+66,F(v,1),{a:'middle',fs:11,fill:mute}));b+=T(x0+pw/2,y+86,'saved in one game, ln 2 − loss, nats',{a:'middle',fs:12,fill:mute});
      Object.entries(m).forEach(([s,p])=>b+='<circle cx="'+X(+s).toFixed(1)+'" cy="'+y+'" r="'+(Math.sqrt(p)*34*Math.min(1,W/480)).toFixed(1)+'" fill="'+blue+'" fill-opacity="'+(i?.25:.6)+'" stroke="'+blue+'"/>');
      b+=Ln(X(tr),30,X(tr),y+46,truth,2.4,1)+halo(T(X(tr)+7,38,'truth 0.0425',{fs:12.5,w:700,fill:truth}));if(i)b+=Ln(X(av),52,X(av),y+46,save,3)+halo(T(X(av)-7,62,'average 0.0213',{a:'end',fs:12.5,w:700,fill:save}));
      el.innerHTML=MWD.svg(W,h+20,b,'Savings of the possible games with two candidates')}
    else{const g=Object.entries(MI.game).map(([k,v])=>[+k,v[2]]);el.innerHTML=MWD.plot({width:W,height:h,logX:true,xr:[1.8,72],yr:[0,.05],xTicks:g.map(v=>v[0]),yTicks:[0,.01,.02,.03,.04,.05],xLabel:'N, number of candidates',yLabel:'nats',legend:true,lines:[{pts:[[1.8,tr],[72,tr]],color:truth,dash:true,name:'truth'},{pts:g,color:save,dots:true,name:'certified: ln N − loss'}],label:'Certified information against the number of candidates'})}
    put('bdn',['One game can save 0.288, or −0.405','The average, 0.0213, stays below the truth','From 0.0213 with 2 candidates to 0.0418 with 64'][i]);
    put('bdp',i<2?'Two candidates, after cat. Blue dots: what each kind of game saves. Green: the true mutual information.':'The same game with more candidates, computed exactly. The horizontal axis doubles at each mark.')},'Savings');

  // 8 the ceiling
  add('cl',4,i=>{const el=$('mi-clf'),W=RD.width(el),I=5.40989;put('clp',i?'Two sensors with 5.41 nats in common. Along the bottom, the number of candidates; each step to the right doubles it. Upwards, nats.':'The second reading. Grey: without help. Green: once the first reading is known, here 0.6. Drawn 8 times narrower, not 223.6 times, so that you can see both.');
    if(!i){const s=.125,bell=(m,s)=>Array.from({length:281},(_,k)=>{const x=m+(k-140)/140*Math.min(3.2,4.5*s);return[x,Math.exp(-(x-m)*(x-m)/2/s/s)/s/Math.sqrt(2*Math.PI)]});
      el.innerHTML=MWD.plot({width:W,height:Math.min(330,Math.max(250,W*.6)),xr:[-3.2,3.2],yr:[0,3.6],xTicks:[-3,-2,-1,0,1,2,3],yTicks:[0,1,2,3],xLabel:'second reading',yLabel:'density',legend:true,lines:[{pts:bell(0,1),color:mute,name:'without help'},{pts:bell(.6,s),color:truth,name:'first reading known'}],label:'A wide bell and a narrow, high bell for the second reading'});put('cln','223.6 times narrower, so ln 223.6 = 5.41 nats');return}
    const g=MI.sensor,L=[{pts:[[1.8,I],[1200,I]],color:truth,name:'truth, 5.41'}];
    if(i)L.push({pts:[[1.8,ln(1.8)],[1200,ln(1200)]],color:mute,dash:true,name:'ceiling, ln N'});if(i>1)L.push({pts:g,color:save,dots:true,name:'certified'});
    el.innerHTML=MWD.plot({width:W,height:Math.min(330,Math.max(250,W*.6)),logX:true,xr:[1.8,1200],yr:[0,7.2],xTicks:W<420?[2,16,128,1024]:[2,4,8,16,32,64,128,256,512,1024],yTicks:[0,1,2,3,4,5,6,7],xLabel:'N, number of candidates',yLabel:'nats',legend:true,lines:L,points:i===1?[{x:223.6,y:I,color:ink,label:'N = 224'}]:i===3?[{x:16,y:g[3][1],color:ink,label:'2.72 at N = 16',dir:[1,1]}]:[],label:'True information, the ceiling and what the game certifies'});
    put('cln',['','No loss can certify more than ln N','On the ceiling first, then slowly towards the truth','2.72 of at most 2.77: the ruler ends here'][i])},'Ceiling');

  // 9 counted dice
  add('pl',4,i=>{const el=$('mi-plf'),W=RD.width(el),n=[0,100,1000,10000][i],M=n?MI.dice[n][0]:null,L=24,c=Math.min(38,(W-L-4)/10),x0=L+(W-L-10*c)/2;let b=T(x0+5*c,12,'second die',{a:'middle',fs:12,fill:mute});
    for(let r=0;r<10;r++){b+=T(x0-6,30+(r+.5)*c+4,r+1,{a:'end',fs:11,fill:mute})+T(x0+(r+.5)*c,26,r+1,{a:'middle',fs:11,fill:mute});for(let k=0;k<10;k++){const v=n?M[r][k]:1,e=n?n/100:1,o=Math.min(1,v/e*.28);b+='<rect x="'+(x0+k*c+1).toFixed(1)+'" y="'+(30+r*c+1).toFixed(1)+'" width="'+(c-2).toFixed(1)+'" height="'+(c-2).toFixed(1)+'" rx="2" fill="'+(n?blue:truth)+'" fill-opacity="'+o.toFixed(3)+'" stroke="'+line+'" stroke-width=".7"/>'+(n&&(n<10000||c>31)?T(x0+(k+.5)*c,30+(r+.5)*c+4,v,{a:'middle',fs:11,w:v>=e*2?700:400}):'')}}
    el.innerHTML=MWD.svg(W,36+10*c,b,n?'Counts of 100 kinds of pairs after '+n+' throws':'Every pair equally likely');
    put('pln',['The truth: 0 nats','100 throws: the table shows 0.510 nats','1,000 throws: 0.049 nats','10,000 throws: 0.004 nats'][i]);
    put('plp',i?'Each cell: how often this pair of sides came. The stronger the colour, the more often, compared with an even table.':'Rows: the first die. Columns: the second. Every cell has the same probability, 1/100.')},'Throws');

  const redraw=()=>anims.forEach(a=>a.redraw());
  RD.onRender(redraw);RD.onResize(redraw);
})();
