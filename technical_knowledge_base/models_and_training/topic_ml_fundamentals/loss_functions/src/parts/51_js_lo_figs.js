// The figures of lesson 4. Plots and bars come from the course's shared drawings (MLW). Everything is computed here from the text's own small examples,
// except the inbox averages (IN), which check_numbers.py compares with out/numbers.json.
(function(){
  if(!window.MLW||!window.RD)return;const $=id=>document.getElementById(id),T=MLW.text,F=(v,d)=>MLW.fmt(v,d),B='var(--c1)',O='var(--c2)',M4='var(--c4)',G='var(--mute)',r1=v=>v.toFixed(1),sig=z=>1/(1+Math.exp(-z));
  const IN={dist:[7.8,1.4,1.2,1.0],recall:[.130,.718,.722],precision:[.751,.307,.301],meanq:[.305,.325,.344,.383]};window.LOIN=IN;
  const strip=$('lo-strip');if(strip)strip.innerHTML=MLW.strip({lesson:4});const pl=$('lo-place');if(pl)pl.textContent=MLW.place(4);
  const stat=[],anims=[],big=(k,v,d)=>'<div><div class="k">'+k+'</div><div class="v">'+v+'</div>'+(d?'<div class="k">'+d+'</div>':'')+'</div>',plot=(id,o)=>{const el=$(id);if(el)MLW.draw(el,'plot',o)},sgn=v=>(v>0?'+':'')+F(v,3);
  const slide=(id,f)=>{stat.push(f);const e=$(id);if(e)e.addEventListener('input',f)};
  // 1 mistakes and loss against the base
  const E8=MLW.DATA.messages.map(m=>({u:m.urgent,s:m.hours+2*m.marks})),cnt=b=>E8.filter(e=>(e.s+b>0)!==!!e.u).length,ce8=b=>E8.reduce((a,e)=>a-Math.log(e.u?sig(e.s+b):sig(-e.s-b)),0)/8;
  stat.push(()=>{const st=[];for(let k=0;k<=1000;k++){const b=-14+k/100;st.push([b,cnt(b)])}
    plot('lo-mf1',{height:150,xr:[-14,-4],yr:[0,5.4],xTicks:[-14,-12,-10,-8,-6,-4],yTicks:[0,1,2,3,4,5],lines:[{pts:st,color:O}],points:[{x:-8,y:1,color:'var(--ink)',label:'1 mistake',dir:[1,-1]}],label:'Mistakes against the base: a staircase, flat between jumps'});
    plot('lo-mf2',{height:170,xr:[-14,-4],yr:[0,1.6],xTicks:[-14,-12,-10,-8,-6,-4],yTicks:[0,.5,1,1.5],xLabel:'base',fns:[{f:ce8,color:B}],points:[{x:-8,y:ce8(-8),color:'var(--ink)',label:'0.337',dir:[1,-1]}],label:'Cross-entropy against the base: a smooth valley, lowest a little left of -9'})});
  // 2 price and pull
  slide('lo-e',()=>{const s=$('lo-e');if(!s)return;const e=+s.value,p1={xr:[-20,20],xTicks:[-20,-10,0,10,20]},pa=e?Math.sign(e):0;$('lo-ev').textContent=F(e,0)+' minutes';
    plot('lo-pf1',Object.assign({height:170,yr:[0,420],yTicks:[0,100,200,300,400],fns:[{f:x=>x*x,name:'squared',color:B},{f:Math.abs,name:'absolute',color:M4}],points:[{x:e,y:e*e,color:B},{x:e,y:Math.abs(e),color:M4}],label:'Prices: a parabola and a V'},p1));
    plot('lo-pf2',Object.assign({height:170,yr:[-42,42],yTicks:[-40,-20,0,20,40],xLabel:'error, minutes',fns:[{f:x=>2*x,color:B}],lines:[{pts:[[-20,-1],[0,-1]],color:M4},{pts:[[0,1],[20,1]],color:M4}],points:[{x:e,y:2*e,color:B},{x:e,y:pa,color:M4}],label:'Pulls: a rising line, and two flat pieces at minus 1 and 1'},p1));
    $('lo-pb').innerHTML=big('squared: price, pull',F(e*e,0)+', '+sgn(2*e))+big('absolute: price, pull',F(Math.abs(e),0)+', '+(e?sgn(pa):'0'))});
  // 3 one guess for five times
  const t5=[22,24,54,60,435],abs5=g=>t5.reduce((a,t)=>a+Math.abs(t-g),0)/5,sq5=g=>t5.reduce((a,t)=>a+(t-g)*(t-g),0)/5;
  slide('lo-g',()=>{const s=$('lo-g');if(!s)return;const g=+s.value,x={xr:[10,180],xTicks:[25,54,85,119,150,180]};$('lo-gv').textContent=g;
    plot('lo-gf1',Object.assign({height:140,yr:[80,170],yTicks:[80,110,140,170],fns:[{f:abs5,color:M4}],points:[{x:g,y:abs5(g),color:M4,label:F(abs5(g),1),dir:[1,-1]}],label:'Average absolute error, lowest at 54'},x));
    plot('lo-gf2',Object.assign({height:140,yr:[24000,40000],yTicks:[25000,30000,35000,40000],xLabel:'guess, minutes',fns:[{f:sq5,color:B}],points:[{x:g,y:sq5(g),color:B,label:Math.round(sq5(g)).toLocaleString('en'),dir:[1,-1]}],label:'Average squared error, lowest at 119'},x));
    const up=t5.filter(t=>t>g).length,dn=t5.filter(t=>t<g).length;$('lo-gb').innerHTML=big('absolute: sum of the pulls',up===dn?'0':sgn(up-dn),up+' up, '+dn+' down')+big('squared: sum of the pulls',595-5*g?sgn(2*(595-5*g)):'0','2 × (595 − 5 × guess)')});
  // 4 the line and the fifth message
  if($('lo-olk')){const A=[[1,24],[2,22],[3,54],[4,60]],L=[[14,5],[14,5],[80,-105],[15,9]],COL=[B,B,B,M4];
    anims.push(RD.anim({card:'lo-ol',ctl:'lo-olk',list:'sx-ol',n:4,ms:4800,label:'One outlier and the fitted line, step by step',draw:i=>{const el=$('lo-olf'),W=RD.width(el),x0=44,y0=14,pw=W-x0-14,ph=300,X=x=>x0+x/4.6*pw,Y=v=>y0+ph-(v+60)/520*ph,[w,b]=L[i],f=x=>w*x+b;let s='';
      for(const v of[0,100,200,300,400])s+=MLW.line(x0,Y(v),W-14,Y(v),v?'var(--line)':G,1)+T(x0-7,Y(v)+4,String(v),{a:'end',fs:12,fill:G});for(const v of[1,2,3,4])s+=T(X(v),y0+ph+18,String(v),{a:'middle',fs:12,fill:G});
      s+=T(x0+pw/2,y0+ph+36,'length, in tens of words',{a:'middle',fs:12,fill:G})+T(x0+4,y0+4,'minutes',{fs:12,fill:G});
      if(i>=2)s+=MLW.line(X(.6),Y(14*.6+5),X(4.5),Y(14*4.5+5),G,1.8,true)+T(X(1.9),Y(-34),'dashed: the line before',{fs:12,fill:G});
      s+='<g class="'+(i>1?'rd-new':'')+'">'+MLW.line(X(.6),Y(f(.6)),X(4.5),Y(f(4.5)),COL[i],3)+'</g>';
      const P=i?A.concat([[4,435]]):A;P.forEach(([x,y])=>{const px=X(x);
        if(i<3){const ax=y===435?px-10:px+10,y1=Y(f(x)),y2=Y(y),d=Math.sign(y2-y1),h=Math.min(5,Math.abs(y2-y1)*.7);if(Math.abs(y2-y1)>1.5)s+=MLW.line(ax,y1,ax,y2,O,2.6)+'<path d="M'+r1(ax-h)+' '+r1(y2-d*h)+'L'+r1(ax)+' '+r1(y2)+'L'+r1(ax+h)+' '+r1(y2-d*h)+'" fill="none" stroke="'+O+'" stroke-width="2.2"/>'}
        s+='<circle cx="'+r1(px)+'" cy="'+r1(Y(y))+'" r="5.5" fill="var(--ink)" stroke="var(--card)" stroke-width="1.5"/>';
        if(y===435)s+=T(px-20,Y(y)+4,'435, never closed',{a:'end',fs:12,w:600})});
      const note=['pulls: 10, −22, 14, −2','the fifth pulls with 748','at 10 words: −25 minutes','at 10 words: 24 minutes'][i];s+=T(x0+10,y0+44,['14 × x + 5','14 × x + 5','80 × x − 105','15 × x + 9'][i],{fs:15,w:650,fill:COL[i],cls:'hl'})+T(x0+10,y0+64,note,{fs:13,cls:'hl'});
      if(i>1)s+='<circle cx="'+r1(X(1))+'" cy="'+r1(Y(f(1)))+'" r="9" fill="none" stroke="'+COL[i]+'" stroke-width="2"/>';
      el.innerHTML=MLW.svg(W,y0+ph+44,s,'Five messages and the line; '+note)}}))}
  // 5 Huber
  const hub=e=>Math.abs(e)<=20?e*e/2:20*(Math.abs(e)-10);
  stat.push(()=>{const x={xr:[-60,60],xTicks:[-60,-40,-20,0,20,40,60]};
    plot('lo-hf1',Object.assign({height:180,yr:[0,1250],yTicks:[0,250,500,750,1000,1250],fns:[{f:e=>e*e/2,name:'half the square',color:B},{f:hub,name:'Huber, δ = 20',color:O},{f:Math.abs,name:'absolute',color:M4}],label:'Prices: half the square, Huber, absolute'},x));
    plot('lo-hf2',Object.assign({height:180,yr:[-62,62],yTicks:[-60,-40,-20,0,20,40,60],xLabel:'error, minutes',fns:[{f:e=>e,color:B},{f:e=>Math.max(-20,Math.min(20,e)),color:O}],lines:[{pts:[[-60,-1],[0,-1]],color:M4},{pts:[[0,1],[60,1]],color:M4}],label:'Pulls: the error itself, the error cut at 20, and 1'},x));
    if($('lo-hf3'))MLW.draw($('lo-hf3'),'bars',{names:['squared','absolute','Huber','squared, repaired'],values:IN.dist,digits:1,label:'Typical distance: squared 7.8, absolute 1.4, Huber 1.2, squared after repair 1.0'})});
  // 6 the pull on the score, and the walk
  slide('lo-z',()=>{const s=$('lo-z');if(!s)return;const z=+s.value,q=sig(z),a=1-q,b=2*(1-q)*q*(1-q);$('lo-zv').textContent=F(z,1);
    plot('lo-cf1',{height:230,xr:[-8,6],yr:[0,1.08],xTicks:[-8,-6,-4,-2,0,2,4,6],yTicks:[0,.25,.5,.75,1],xLabel:'score of the urgent message',yLabel:'pull',fns:[{f:v=>1-sig(v),name:'cross-entropy',color:B},{f:v=>2*(1-sig(v))**2*sig(v),name:'squared error on q',color:M4}],points:[{x:z,y:a,color:B},{x:z,y:b,color:M4}],label:'Pull against score: cross-entropy near 1 on the left and falling; squared error a low hump'});
    $('lo-cb').innerHTML=big('q',F(q,q<.01?4:3))+big('cross-entropy pulls',F(a,3))+big('squared error pulls',F(b,3))});
  stat.push(()=>{const w=k=>{const p=[[1,-6]];let z=-6;for(let n=1;n<=1000;n++){const q=sig(z);z+=k?2*(1-q)*q*(1-q):1-q;p.push([n,z])}return p.slice(1)};
    plot('lo-cf2',{height:210,logX:true,xr:[1,1000],yr:[-7,8],xTicks:[1,10,100,1000],yTicks:[-6,-3,0,3,6],xLabel:'steps (each mark is ten times the one before)',yLabel:'score',hlines:[{y:0}],lines:[{pts:w(0),name:'cross-entropy',color:B},{pts:w(1),name:'squared error on q',color:M4}],label:'Score against steps: cross-entropy crosses 0 within ten steps, squared error only after more than a hundred'})});
  // 7 class weights
  slide('lo-w',()=>{const s=$('lo-w');if(!s)return;const w=+s.value,q=18*w/(18*w+82);$('lo-wv').textContent=w;
    plot('lo-wf1',{height:240,xr:[0,1],yr:[0,190],xTicks:[0,.25,.5,.75,1],yTicks:[0,50,100,150],xLabel:'q given to all hundred',yLabel:'total pull',fns:[{f:v=>18*w*(1-v),name:'the 18 urgent, upwards',color:O},{f:v=>82*v,name:'the 82 others, downwards',color:B}],vlines:[{x:.5}],points:[{x:q,y:82*q,color:'var(--ink)',label:'q = '+F(q,3),dir:[1,-1]}],label:'Two lines of total pull crossing at q = '+F(q,3)})});
  stat.push(()=>{const n=['plain, ½','weight 5, ½','plain, 1/6'];[['lo-wf2',IN.recall,'Recall'],['lo-wf3',IN.precision,'Precision']].forEach(([id,v,t])=>{if($(id))MLW.draw($(id),'bars',{names:n,values:v,digits:2,max:1,label:t+': '+v.join(', ')})})});
  // 8 smoothing
  stat.push(()=>{plot('lo-sf1',{height:210,xr:[0,1],yr:[-.15,1.05],xTicks:[0,.25,.5,.75,.9,1],yTicks:[0,.25,.5,.75,1],xLabel:'q',yLabel:'pull on the score',fns:[{f:q=>1-q,name:'target 1',color:B},{f:q=>.9-q,name:'target 0.9',color:M4}],points:[{x:.9,y:0,color:M4,label:'0 at 0.9',dir:[-1,1]}],label:'Pull against q: with target 0.9 it passes 0 at 0.9'});
    plot('lo-sf2',{height:200,xr:[-.02,.44],yr:[0,.45],xTicks:[0,.1,.2,.3,.4],yTicks:[0,.1,.2,.3,.4],xLabel:'smoothing',yLabel:'average q',hlines:[{y:.182,color:'var(--c3)',label:'true share 0.18'}],lines:[{pts:[0,.1,.2,.4].map((x,i)=>[x,IN.meanq[i]]),color:M4,dots:true}],label:'Average q rises with smoothing from 0.31 to 0.38; the true share is 0.18'})});
  // 9 hinge
  stat.push(()=>plot('lo-if1',{height:260,xr:[-2.5,4],yr:[0,3.6],xTicks:[-2,-1,0,1,2,3,4],yTicks:[0,1,2,3],xLabel:'margin: score towards the true answer',yLabel:'price',fns:[{f:m=>Math.max(0,1-m),name:'hinge',color:O},{f:m=>Math.log(1+Math.exp(-m)),name:'cross-entropy',color:B}],points:[{x:1,y:0,color:O,label:'0 from here on',dir:[1,-1]}],label:'Hinge falls in a straight line to 0 at margin 1; cross-entropy bends towards 0'}));
  // 10 one pair
  let ra=1,rb=2,rp=null;function f10(){const el=$('lo-rf1');if(!el)return;const W=RD.width(el),X=v=>24+(v+.5)/4*(W-48),y=60,g=ra-rb,q=sig(g);let s=MLW.line(20,y,W-20,y,G,1.4);for(const v of[0,1,2,3])s+=MLW.line(X(v),y-4,X(v),y+4,G,1.2)+T(X(v),y+22,String(v),{a:'middle',fs:12,fill:G});
    if(rp)[[rp[0],ra,O],[rp[1],rb,B]].forEach(([a,b,c])=>{const d=Math.sign(b-a),yy=c===O?y-14:y+34;s+=MLW.line(X(a),yy,X(b),yy,c,2.4)+'<path d="M'+r1(X(b)-d*6)+' '+(yy-4)+'L'+r1(X(b))+' '+yy+'L'+r1(X(b)-d*6)+' '+(yy+4)+'" fill="none" stroke="'+c+'" stroke-width="2.2"/>'});
    s+='<circle cx="'+r1(X(ra))+'" cy="'+y+'" r="8" fill="'+O+'" stroke="var(--card)" stroke-width="1.5"/><rect x="'+r1(X(rb)-7)+'" y="'+(y-7)+'" width="14" height="14" rx="2" fill="'+B+'" stroke="var(--card)" stroke-width="1.5"/>'+T(X(ra),y-26,'Nadia '+F(ra,3),{a:'middle',fs:13,w:600})+T(X(rb),y+54,'Rosa '+F(rb,3),{a:'middle',fs:13,w:600})+T(W-20,y+76,'score',{a:'end',fs:12,fill:G});
    el.innerHTML=MLW.svg(W,y+84,s,'Nadia at '+F(ra,3)+', Rosa at '+F(rb,3));$('lo-rb').innerHTML=big('gap',F(g,3))+big('price',F(-Math.log(q),3))+big('pull',F(1-q,3))}
  stat.push(f10);if($('lo-rs')){$('lo-rs').onclick=()=>{const p=1-sig(ra-rb);rp=[ra,rb];ra+=p;rb-=p;if(rb<-.3||ra>3.3){ra=1;rb=2;rp=null}f10()};$('lo-r0').onclick=()=>{ra=1;rb=2;rp=null;f10()}}
  const redraw=()=>{stat.forEach(f=>f());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);redraw();
})();
