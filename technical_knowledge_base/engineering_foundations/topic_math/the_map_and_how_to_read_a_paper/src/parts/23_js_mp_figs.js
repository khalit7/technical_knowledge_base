// The Reading tab's figures. Model numbers come from the world (MW), the rest from compute.py (MP); check_stages.mjs compares them with out/numbers.json.
// Colours: the model blue, the truth green, KL and mistakes orange, the reference grey.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.MP)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d),N=window.MP;
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:22});
  const anims=[],model='var(--c1)',grad='var(--c2)',truth='var(--c3)',other='var(--c4)',mute='var(--mute)',line='var(--line)',ink='var(--ink)',soft='var(--soft)';
  const add=(k,n,draw,label)=>anims.push(RD.anim({card:'mp-'+k+'c',ctl:'mp-'+k+'k',list:'sx-'+k,n,draw,label,ms:5200}));
  const R=(x,y,w,h,c,op,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="3" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(o||'')+'/>';
  const D3=(v,d)=>v.toFixed(d==null?3:d).replace('-','−'),set=(id,s)=>{$(id).innerHTML=s},WD=['cat','dog','sat'],q=MW.softmax([2,1,0]);

  // 1 the trace with the parts
  const LIT=[[],['x','z','q'],['gz','gW'],['W'],['newW'],['q','y','loss'],['loss'],['q']];
  add('mo',8,i=>{MWD.draw($('mp-mof'),'model',{width:RD.width($('mp-mof')),parts:true,lit:LIT[i]})},'Steps');

  // 2 one number, four times: all four stay in place, the ones to come are faint
  add('ce',4,i=>{const box=$('mp-cef'),W=RD.width(box),two=W>=460,w=two?(W-12)/2:W,cards=[];
    const wrap=(k,t,s)=>'<div style="min-width:0;border:1px solid '+(k===i?'var(--acc)':line)+';border-radius:10px;padding:8px 10px;opacity:'+(k<=i?1:.28)+'"><div class="pz-pt">'+t+'</div>'+MWD.svg(w-22,96,k<=i?s:'',t)+'</div>',iw=w-22;
    const L=(iw-92),big=(x,y,s)=>T(x,y,s,{fs:18,w:700});
    cards.push(wrap(0,'A surprise',q.map((v,j)=>T(26,20+j*20,WD[j],{a:'end',fs:12,fill:mute})+R(32,9+j*20,(iw-90)*v,14,model,j===2?1:.35)+T(38+(iw-90)*v,20+j*20,D3(v),{fs:12,w:j===2?700:400})).join('')+big(2,88,'−ln 0.090 = 2.408')));
    cards.push(wrap(1,'A likelihood',R(2,14,iw-4,18,soft,1,' stroke="'+line+'"')+R(2,14,(iw-4)*q[2],18,model)+T((iw-4)*q[2]+8,28,'probability of the data: 0.090',{fs:12,w:600})+T(2,54,'the largest it could be: 1',{fs:12,fill:mute})+big(2,88,'−ln 0.090 = 2.408')));
    cards.push(wrap(2,'A floor plus a KL',T(2,14,'truth: sat for certain (0, 0, 1)',{fs:12,fill:truth,w:600})+R(2,24,iw-4,22,grad,.8)+T(iw/2,39,'KL 2.408',{a:'middle',fs:12.5,w:700,fill:'var(--card)'})+T(2,62,'floor 0: nothing to draw',{fs:12,fill:mute})+big(2,88,'0 + 2.408 = 2.408')));
    const cw=(iw-16)/3;cards.push(wrap(3,'Which partner?',[2,1,0].map((s,j)=>{const x=1+j*(cw+7),on=j===2;return R(x,6,cw,50,on?truth:soft,on?.18:1,' stroke="'+(on?truth:line)+'" stroke-width="'+(on?2:1)+'"')+T(x+cw/2,24,'score '+s,{a:'middle',fs:12})+T(x+cw/2,40,D3(q[j]),{a:'middle',fs:13,w:700})+T(x+cw/2,52,on?'partner':'stranger',{a:'middle',fs:10.5,fill:mute})}).join('')+big(2,88,'−ln 0.090 = 2.408')));
    box.innerHTML='<div style="display:grid;grid-template-columns:'+(two?'1fr 1fr':'1fr')+';gap:12px">'+cards.join('')+'</div>'},'Steps');

  // 3 curvature
  const v2=q[2]*(1-q[2]),at=d=>MW.softmax([2,1,d]),lnf=n=>{let s=0;for(let k=2;k<=n;k++)s+=Math.log(k);return s};
  add('cu',3,i=>{const W=RD.width($('mp-cuf')),H=250;set('mp-cut',['The loss, when only sat\'s score moves','The KL from the old probabilities to the new','The share of sat in 100 words, if its probability is 0.090'][i]);
    const o=[{height:H,xr:[-2.5,2.5],yr:[0,5],fns:[{f:d=>-Math.log(at(d)[2]),name:'sat came',color:model},{f:d=>-Math.log(at(d)[0]),name:'cat came',color:other}],vlines:[{x:0}],points:[{x:0,y:-Math.log(q[2]),label:'curvature 0.082',color:model},{x:0,y:-Math.log(q[0]),label:'curvature 0.082',color:other}],xLabel:'change d of sat\'s score',yLabel:'loss',label:'The loss against the change of the score of sat, for two words that came'},
      {height:H,xr:[-1,1],yr:[0,.055],fns:[{f:d=>MW.kl(q,at(d)),name:'exact KL',color:grad},{f:d=>.5*v2*d*d,name:'½ × 0.082 × d²',color:ink,dash:true}],points:[{x:.5,y:MW.kl(q,at(.5)),label:'d = 0.5',color:grad}],xLabel:'change d of sat\'s score',yLabel:'KL, nats',label:'The KL and its bowl'},null][i];
    if(o){set('mp-cuf',MWD.plot(Object.assign({width:W},o)));return}
    let b='';const n=100,p=Array.from({length:23},(_,k)=>Math.exp(lnf(n)-lnf(k)-lnf(n-k)+k*Math.log(q[2])+(n-k)*Math.log(1-q[2]))),m=Math.max(...p),x0=10,bw=(W-20)/23,h=H-60,y0=20,X=s=>x0+(s*100+.5)*bw,se=Math.sqrt(v2/n);
    b+=R(X(q[2]-se),y0-4,X(q[2]+se)-X(q[2]-se),h+4,model,.13);p.forEach((v,k)=>{b+=R(x0+k*bw+1,y0+h-h*v/m,bw-2,h*v/m,model,.85)});for(const k of [0,5,10,15,20])b+=T(x0+(k+.5)*bw,y0+h+16,(k/100).toFixed(2),{a:'middle',fs:11,fill:mute});
    b+='<line x1="'+x0+'" x2="'+(W-10)+'" y1="'+(y0+h)+'" y2="'+(y0+h)+'" stroke="'+mute+'"/>'+T(W/2,y0+h+36,'share of sat among 100 words',{a:'middle',fs:12,fill:mute})+T(Math.min(X(q[2]+se)+8,W-150),y0+10,'0.090 ± 0.029',{fs:13,w:700})+T(Math.min(X(q[2]+se)+8,W-150),y0+27,'one standard error',{fs:12,fill:mute});
    set('mp-cuf',MWD.svg(W,H+24,b,'How the share of sat scatters among 100 words'))},'Steps');

  // 4 three walks in the ravine
  add('wa',3,i=>{const W=RD.width($('mp-waf')),H=230,x0=30,x1=W-14,X=a=>x0+(a+2)/13.5*(x1-x0),Y=c=>H/2-14-c*62;let b='';
    for(const L of [.5,2,5,10,20,35,55]){const ra=Math.sqrt(2*L),rb=Math.sqrt(2*L/10);b+='<ellipse cx="'+X(0).toFixed(1)+'" cy="'+Y(0)+'" rx="'+(X(ra)-X(0)).toFixed(1)+'" ry="'+(Y(0)-Y(rb)).toFixed(1)+'" fill="none" stroke="'+line+'" stroke-width="1.3"/>'}
    const id='mpwa',P=[N.walk.gd,N.walk.mo,[[10,1],[0,0]]],C=[model,grad,truth],nm=['gradient descent: 23 updates','momentum: 12 updates','Newton: 1 jump'];
    b='<clipPath id="'+id+'"><rect x="'+(x0-14)+'" y="4" width="'+(x1-x0+24)+'" height="'+(H-40)+'"/></clipPath><g clip-path="url(#'+id+')">'+b+'</g>';
    for(let k=0;k<=i;k++){const op=k===i?1:.25;b+='<g opacity="'+op+'"><polyline points="'+P[k].map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'" fill="none" stroke="'+C[k]+'" stroke-width="2.2"/>'+P[k].map(p=>'<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="3.2" fill="'+C[k]+'"/>').join('')+'</g>'}
    b+='<circle cx="'+X(0).toFixed(1)+'" cy="'+Y(0)+'" r="4" fill="none" stroke="'+ink+'" stroke-width="2"/>'+T(X(10),Y(1)-10,'start',{a:'middle',fs:12,w:600})+T(X(0),Y(0)+82,'bottom',{a:'middle',fs:12,fill:mute})+T(x0-12,H-8,nm[i],{fs:14,w:700,fill:C[i]});
    set('mp-waf',MWD.svg(W,H,b,nm[i]))},'Steps');

  // 5 reward minus price times KL
  const pol=s=>[(1-s)*q[0]/(q[0]+q[1]),(1-s)*q[1]/(q[0]+q[1]),s],obj=(s,b)=>s-b*(s<=0||s>=1?(s>=1?-Math.log(q[2]):-Math.log(1-q[2])):MW.kl(pol(s),q)),best=b=>b<1e-9?1:(e=>e/(e+(1-q[2])/q[2]))(Math.exp(1/b)),sl=$('mp-rls');
  const drawR=()=>{const b=+sl.value/20,W=RD.width($('mp-rlf')),s=best(b),lo=Math.min(-.3,obj(1,b));set('mp-rln','β = '+b.toFixed(2)+': best at sat '+D3(s)+', objective '+D3(obj(s,b)));
    set('mp-rlf',MWD.plot({width:W,height:240,xr:[0,1],yr:[Math.max(-.6,lo),1.05],fns:[{f:x=>x,name:'reward alone',color:mute,dash:true},{f:x=>obj(x,b),name:'reward − β × KL',color:model}],points:[{x:s,y:obj(s,b),color:model,r:6},{x:q[2],y:q[2],color:ink}],xLabel:'probability of sat in the new model',yLabel:'objective',label:'The objective against the probability of sat, for the price '+b.toFixed(2)}))};
  sl.addEventListener('input',drawR);
  window.MP_LIVE={kl5:MW.kl(q,at(.5)),half5:.125*v2,best1:best(1),obj1:obj(best(1),1),v2,bestB:best};
  const redraw=()=>{anims.forEach(a=>a.redraw());drawR()};RD.onRender(redraw);RD.onResize(redraw);
})();
