// The figures of lesson 13. Plots, axes and text helpers come from the course's shared drawings (MLW); numbers from 22_js_sm_data.js (SMD, written by compute.py figs).
// Colours of the course: urgent --c2, not urgent --c1. By-hand numbers are computed here from the rules printed in the text.
(function(){
  if(!window.MLW||!window.RD||!window.SMD)return;const $=id=>document.getElementById(id),F=(v,d)=>MLW.fmt(v,d),D=window.SMD,O='var(--c2)',B='var(--c1)',G='var(--c3)',M='var(--mute)',T=MLW.text,L=MLW.line,AR=MLW.arrow,INK='var(--ink)';
  const strip=$('sm-strip');if(strip)strip.innerHTML=MLW.strip({lesson:13});const pl=$('sm-place');if(pl)pl.textContent=MLW.place(13);
  const stat=[],anims=[],fig=(id,f)=>stat.push(()=>{const el=$(id);if(el)f(el)}),wide=el=>Math.max(280,Math.floor(RD.width(el)));
  const choose=(id,first,f)=>{let m=first;stat.push(()=>f(m));if($(id))RD.seg($(id),v=>{m=v;f(m)})};
  const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r||7)+'" fill="'+(o.f||'var(--soft)')+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+' stroke="'+(o.s||'var(--line)')+'" stroke-width="'+(o.w||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const A='it is urgent , not a question'.split(' '),Z='it is a question , not urgent'.split(' '),num=w=>w==='urgent'?1:w==='question'?-1:0;
  // 1 what a counter sees
  const TX={puzzle:[A,Z],history:['so far , sent , found , checked , lost , that is all'.split(' '),'so far , sent , lost , checked , found , that is all'.split(' ')]};let who='puzzle',run=1;
  const grams=(w,n)=>{const c=new Map();for(let i=0;i+n<=w.length;i++){const k=w.slice(i,i+n).join(' ');c.set(k,(c.get(k)||0)+1)}return c};
  function seen(){const el=$('sm-cnf');if(!el)return;const c=TX[who].map(w=>grams(w,run));let own=0;
    el.innerHTML='<div class="sm-two">'+c.map((m,i)=>'<div><p class="sm-pt">'+(i?'not urgent':'urgent')+'</p>'+[...m].sort((a,b)=>a[0]<b[0]?-1:1).map(([k,v])=>{const o=c[1-i].get(k)!==v;own+=o;return '<div class="sm-gr'+(o?' own '+(i?'b':'a'):'')+'"><span>'+RD.esc(k)+'</span><span>'+v+'</span></div>'}).join('')+'</div>').join('')+'</div>';
    $('sm-cnc').textContent=own?'The two lists differ, so a model that counts these can give two answers.':'The two lists are equal: one input, one answer, for two messages that need different ones.'}
  stat.push(seen);if($('sm-cnp'))RD.seg($('sm-cnp'),v=>{who=v;seen()});if($('sm-cnb'))RD.seg($('sm-cnb'),v=>{run=+v;seen()});
  // 2 words to numbers
  fig('sm-emf',el=>{const W=wide(el),n=A.length,g=5,cw=(W-g*(n-1))/n;let s='';A.forEach((w,i)=>{const x=i*(cw+g),v=num(w),c=v>0?O:v<0?B:M;s+=T(W<420&&i===n-1?W:x+cw/2,16,w,{a:W<420&&i===n-1?'end':'middle',fs:W<420?12:13.5,w:v?650:400})+AR(x+cw/2,24,x+cw/2,46,M,1.4)+box(x+cw*.1,50,cw*.8,34,v?{f:c,op:.2,s:c,w:1.8}:{})+T(x+cw/2,72,F(v,0),{a:'middle',fs:14,w:600})});
    s+=L(cw*.1,104,W-cw*.5,104,M,1.3)+AR(W-cw*.6,104,W-2,104,M,1.6)+T(W/2,124,'read in this order',{a:'middle',fs:12.5,fill:M});el.innerHTML=MLW.svg(W,130,s,'Seven words and their numbers: it 0, is 0, urgent 1, comma 0, not 0, a 0, question -1')});
  // 3 two lanes, one network
  const states=w=>{let h=0;return w.map(x=>h=Math.tanh(2*h+num(x)))},SA=states(A),SZ=states(Z);
  if($('sm-lac'))anims.push(RD.anim({card:'sm-lac',ctl:'sm-lak',list:'sx-lanes',n:7,ms:4200,label:'The state after each word',draw:i=>{const el=$('sm-laf');if(!el)return;const W=wide(el),n=7,g=W<420?6:12,cw=(W-g*(n-1))/n,sm=cw<48;let s='';
    [[A,SA,0,'urgent'],[Z,SZ,152,'not urgent']].forEach(([w,h,y,name],q)=>{s+=T(0,y+14,(q?'second':'first')+' message',{fs:12.5,fill:M});
      w.forEach((t,k)=>{const x=k*(cw+g),on=k<=i,v=h[k],c=v>0?O:v<0?B:M,nw=k===i;s+=T(sm&&k===n-1?W:x+cw/2,y+40,t,{a:sm&&k===n-1?'end':'middle',fs:sm?12:13,w:nw?700:num(t)?600:400,fill:on?INK:M})+AR(x+cw/2,y+47,x+cw/2,y+64,on?M:'var(--dim)',1.3);
        s+='<g class="'+(nw?'rd-new':'')+'">'+box(x,y+68,cw,42,on?{f:Math.abs(v)<1e-9?'var(--soft)':c,op:Math.abs(v)<1e-9?1:.12+.3*Math.abs(v),s:nw?INK:c,w:nw?2:1.3}:{f:'var(--card)',d:1})+(on?T(x+cw/2,y+94,F(v,sm?2:3),{a:'middle',fs:sm?12:14,w:650}):'')+'</g>';if(k&&on)s+=AR(x-g-1,y+89,x+1,y+89,INK,1.3)});
      if(i===6)s+=T(W,y+130,F(h[6],3)+(q?' is below 0: ':' is above 0: ')+name,{a:'end',fs:13,w:650})});
    el.innerHTML=MLW.svg(W,290,s,'After word '+(i+1)+': first message '+F(SA[i],3)+', second message '+F(SZ[i],3))}}));
  // 4 the flat part
  const f=x=>Math.tanh(2*x),R0=(()=>{let h=1;for(let i=0;i<99;i++)h=f(h);return h})(),sl=x=>2*(1-f(x)**2);
  fig('sm-flf',el=>MLW.draw(el,'plot',{height:230,xr:[-1.25,1.25],yr:[-1.1,1.15],xTicks:[-1,-.5,0,.5,1],yTicks:[-1,0,1],xLabel:'state',yLabel:'next state',fns:[{f,color:B}],tangents:[{x:0,y:0,slope:2,span:.7,color:M},{x:R0,y:R0,slope:sl(R0),span:.55,color:O}],points:[{x:0,y:0,color:M,label:'factor 2',dir:[1,1]},{x:R0,y:R0,color:O,label:el.clientWidth<420?'0.166':'factor 0.166',dir:[-1,-1]}],label:'The curve tanh of twice the state: steep at 0 with slope 2, almost flat at 0.957 with slope 0.166'}));
  const line=(k,c,n,w)=>({pts:D.slopes[k].map((v,i)=>[i,v]),name:n,color:c,w});
  fig('sm-slf',el=>MLW.draw(el,'plot',{height:230,logY:true,xr:[0,40],yr:[2e-13,3],xTicks:[0,10,20,30,40],yTicks:[1e-12,1e-9,1e-6,1e-3,1],xLabel:'filler words before this one',lines:[line('plain',O)],label:'The slope falls in a straight line on a scale of powers of ten, from 1 at the last word to 7 times 10 to the minus 13 at the first'}));
  // 5 the memory, three words
  const GA=[['urgent',0,.98,1,1],['the',1,.98,.02,.5],['shop',.99,.98,.02,-.5]];
  if($('sm-gac'))anims.push(RD.anim({card:'sm-gac',ctl:'sm-gak',n:4,ms:4600,label:'The memory word by word',draw:i=>{const el=$('sm-gaf');if(!el)return;const W=wide(el),ym=52,x0=30,xk=W*.36,xp=W*.68,x1=W-30;let s='';
    const last=i===3,[w,m,k,a,c]=last?['',.96,.98,0,0]:GA[i],out=last?.98**40:k*m+a*c;
    s+=T(4,14,last?'forty filler words later, if nothing is added':'word: '+w,{fs:14,w:650});
    s+=L(58,ym,W-60,ym,G,3)+box(0,ym-19,58,38,{f:'var(--card)',s:G,w:1.8})+T(29,ym+5,last?'1':F(m,2),{a:'middle',fs:15,w:650})+T(29,ym+36,'memory',{a:'middle',fs:12,fill:M});
    s+='<circle cx="'+xk+'" cy="'+ym+'" r="17" fill="var(--card)" stroke="'+G+'" stroke-width="1.8"/>'+T(xk,ym+6,'×',{a:'middle',fs:18,w:650})+AR(xk,ym+62,xk,ym+20,M,1.6)+T(xk,ym+80,'keep '+(last?'0.98, 40 times':F(k,2)),{a:'middle',fs:13.5,w:600});
    s+='<circle cx="'+xp+'" cy="'+ym+'" r="17" fill="var(--card)" stroke="'+G+'" stroke-width="1.8"/>'+T(xp,ym+6,'+',{a:'middle',fs:18,w:650});if(!last)s+=AR(xp,ym+62,xp,ym+20,M,1.6)+T(xp,ym+80,'add '+F(a,2)+' × '+F(c,1),{a:'middle',fs:13.5,w:600});
    s+='<g class="rd-new">'+box(W-60,ym-19,58,38,{f:G,op:.2,s:G,w:2})+T(W-31,ym+5,F(out,2),{a:'middle',fs:15,w:650})+'</g>';
    const bx=8,bw=W-16;s+=T(bx,ym+116,'the new memory, on a scale from 0 to 1',{fs:12.5,fill:M})+box(bx,ym+124,bw,14,{r:4})+'<rect x="'+bx+'" y="'+(ym+124)+'" width="'+bw*out+'" height="14" rx="4" fill="'+G+'"/>';
    el.innerHTML=MLW.svg(W,ym+144,s,'Memory '+F(m,2)+' becomes '+F(out,2));
    $('sm-gat').textContent=['0.98 × 0 + 1 × 1 = 1. The add gate is open: "urgent" is written.','0.98 × 1 + 0.02 × 0.5 = 0.99. A filler word: keep almost all, add almost nothing.','0.98 × 0.99 − 0.02 × 0.5 = 0.96. The same again.','A memory of 1, kept at 0.98 forty times and nothing added: 0.45 is left. The slope shrinks by the same factor.'][i]}}));
  fig('sm-s2f',el=>MLW.draw(el,'plot',{height:250,logY:true,xr:[0,40],yr:[2e-13,3],xTicks:[0,10,20,30,40],yTicks:[1e-12,1e-9,1e-6,1e-3,1],xLabel:'filler words before this one',lines:[line('LSTM, keep 0.98',G,'LSTM, keeps 0.98',3),line('LSTM, keep 0.73',B,'keeps 0.73'),line('LSTM, PyTorch','var(--c4)','keeps 0.5'),line('plain',O,'plain')],label:'At the first word the slope is about 1 for the LSTM that keeps 0.98, 0.0003 for 0.73, 10 to the minus 8 for 0.5 and 7 times 10 to the minus 13 for the plain network'}));
  // every run as a dot, on evenly spaced places
  const dots=(el,o)=>{const W=wide(el),x0=o.x0||44,h=o.h||180,y0=10,n=o.cols.length,cw=(W-x0-6)/n,Y=v=>y0+(o.y1-v)/(o.y1-o.y0)*(h-y0);let s='';
    o.ticks.forEach(t=>{s+=L(x0,Y(t),W-6,Y(t),'var(--line)',1)+T(x0-7,Y(t)+4,(o.pc?F(100*t,0)+'%':F(t,1)),{a:'end',fs:12,fill:M})});if(o.dash)s+=L(x0,Y(o.dash),W-6,Y(o.dash),M,1.5,true);
    o.cols.forEach((c,i)=>{const cx=x0+(i+.5)*cw;c.sets.forEach((q,j)=>{const hw=Math.min(cw*.36,34)/(c.sets.length>1?2:1),mx=cx+(c.sets.length>1?(j?hw*1.15:-hw*1.15):0);q.v.forEach((v,k)=>{s+='<circle cx="'+(mx+(q.v.length>1?(k/(q.v.length-1)-.5)*2*hw:0))+'" cy="'+Y(v)+'" r="4" fill="'+q.c+'" fill-opacity=".75"><title>'+F(v,3)+'</title></circle>'})});
      String(c.name).split('|').forEach((t,r)=>{s+=T(cx,h+18+r*15,t,{a:'middle',fs:12,fill:M})})});if(o.xLabel)s+=T((x0+W)/2,h+36,o.xLabel,{a:'middle',fs:12,fill:M});el.innerHTML=MLW.svg(W,h+(o.xLabel?42:o.rows?14+15*o.rows:26),s,o.label)};
  choose('sm-dob','plain',m=>{const el=$('sm-dof');if(el)dots(el,{y0:.4,y1:1.03,ticks:[.5,.75,1],pc:1,xLabel:'filler words after the first word',cols:['20','40','80','200'].map(n=>({name:n,sets:[{v:D.memory[m][n],c:m==='plain'?O:m==='LSTM, keep 0.98'?G:B}]})),label:m+': runs that learned at 20, 40, 80, 200 fillers: '+['20','40','80','200'].map(n=>D.memory[m][n].filter(v=>v>=.99).length).join(', ')})});
  // 6 the neck
  fig('sm-nkf',el=>{const W=wide(el),t='4711'.split(''),bw=Math.min(40,W*.082),yT=26,yS=78,x0=4;let s=T(x0,14,'encoder reads',{fs:12.5,fill:M})+T(W-4,14,'decoder writes',{a:'end',fs:12.5,fill:M});
    t.forEach((d,i)=>{const x=x0+i*(bw+7),lst=i===3;s+=box(x,yT,bw,26)+T(x+bw/2,yT+18,d,{a:'middle',fs:14,w:600})+AR(x+bw/2,yT+28,x+bw/2,yS-2,M,1.3)+box(x,yS,bw,30,lst?{f:O,op:.25,s:O,w:2}:{f:'var(--card)',d:1})+(i?AR(x-8,yS+15,x,yS+15,INK,1.2):'')});
    const xa=x0+4*(bw+7),xb=W-4-4*(bw+7)+7;s+=AR(xa,yS+15,xb-3,yS+15,O,3)+T((xa+xb)/2,yS+42,'one list',{a:'middle',fs:13,w:650})+T((xa+xb)/2,yS+58,'of 32 numbers',{a:'middle',fs:12,fill:M});
    t.forEach((d,i)=>{const x=xb+i*(bw+7);s+=box(x,yS,bw,30)+(i?AR(x-8,yS+15,x,yS+15,INK,1.2):'')+AR(x+bw/2,yS-1,x+bw/2,yT+29,M,1.3)+box(x,yT,bw,26)+T(x+bw/2,yT+18,d,{a:'middle',fs:14,w:600})});
    el.innerHTML=MLW.svg(W,yS+66,s,'The encoder reads four digits; only its last state goes to the decoder, which writes them')});
  fig('sm-nlf',el=>{const n=[8,10,12,14,16,20];dots(el,{y0:0,y1:1.03,ticks:[0,.5,1],pc:1,xLabel:'digits in the number',cols:n.map(k=>({name:k,sets:[{v:D.neck['32'][k],c:O}].concat(D.neck['64'][k]?[{v:D.neck['64'][k],c:M}]:[])})),label:'With 32 numbers the share of whole numbers right falls as they grow longer; with 64 the fall comes later'})});
  fig('sm-cpf',el=>dots(el,{y0:0,y1:1.03,ticks:[0,.5,1],pc:1,xLabel:'digits in the number',cols:[6,12,16,20,24,26].map(k=>({name:k,sets:[{v:D.neck['32'][k],c:O},{v:D.neck.look[k],c:G}]})),label:'With a look back every trained length is copied; with one list the long numbers fail'}));
  // 7 one look back
  const ST=[[1,0],[-1,1],[0,1]],Q=[2,1],SC=ST.map(h=>h[0]*Q[0]+h[1]*Q[1]),EX=SC.map(Math.exp),SU=EX.reduce((a,b)=>a+b),SH=EX.map(v=>v/SU),AV=[0,1].map(k=>ST.reduce((a,h,i)=>a+SH[i]*h[k],0)),P=h=>'('+h.map(v=>F(v,v%1?3:0)).join(', ')+')';
  if($('sm-lkc'))anims.push(RD.anim({card:'sm-lkc',ctl:'sm-lkk',list:'sx-look',n:4,ms:5200,label:'Attention step by step',draw:i=>{const el=$('sm-lkf');if(!el)return;const W=wide(el),g=12,cw=(W-2*g)/3;let s='';
    ['urgent','the','shop'].forEach((w,k)=>{const x=k*(cw+g),c=x+cw/2;s+=T(c,16,w,{a:'middle',fs:14,w:600})+box(x,24,cw,34,{f:B,op:.12,s:B})+T(c,46,P(ST[k]),{a:'middle',fs:14,w:650});
      if(i>=1)s+='<g class="'+(i===1?'rd-new':'')+'">'+AR(c,60,c,80,M,1.4)+T(c,98,'score '+F(SC[k],0),{a:'middle',fs:14,w:i===1?700:500})+'</g>';
      if(i>=2){const h=70*SH[k];s+='<g class="'+(i===2?'rd-new':'')+'"><rect x="'+(c-cw*.22)+'" y="'+(182-h)+'" width="'+cw*.44+'" height="'+Math.max(1.5,h)+'" rx="3" fill="'+G+'"/>'+T(c,176-h,F(SH[k],3),{a:'middle',fs:13.5,w:650})+'</g>'}});
    if(i<=1)s+=box(W/2-62,132,124,30,{f:O,op:.15,s:O})+T(W/2,152,'question (2, 1)',{a:'middle',fs:13.5,w:650});
    if(i>=2)s+=L(0,182,W,182,M,1.2);if(i===2)s+=T(W/2,202,'shares: together 1',{a:'middle',fs:12.5,fill:M});
    if(i===3)s+='<g class="rd-new">'+[0,1,2].map(k=>AR(k*(cw+g)+cw/2,186,W/2+(k-1)*30,214,G,1+5*SH[k])).join('')+box(W/2-70,218,140,32,{f:G,op:.2,s:G,w:2})+T(W/2,239,P(AV),{a:'middle',fs:14.5,w:650})+'</g>';
    el.innerHTML=MLW.svg(W,256,s,['Three states','Scores 2, -1, 1','Shares 0.705, 0.035, 0.259','The weighted average is 0.670, 0.295'][i])}}));
  // 8 waiting
  choose('sm-wab','0',m=>{const el=$('sm-waf');if(!el)return;const W=wide(el),n=6,at=m==='1',r=15,yb=196,dx=(W-50)/(n-1),X=i=>25+i*dx,Y=i=>at?70:150-i*22;let s='';
    for(let i=0;i<n;i++){s+=box(X(i)-17,yb-13,34,26)+T(X(i),yb+5,'w'+(i+1),{a:'middle',fs:12.5});if(at)for(let j=0;j<n;j++)s+=L(X(j),yb-14,X(i),Y(i)+r,i===2?G:'var(--line)',i===2?2:1);else{s+=L(X(i),yb-14,X(i),Y(i)+r,M,1.2);if(i)s+=AR(X(i-1)+r*.8,Y(i-1)-r*.6,X(i)-r*.9,Y(i)+r*.5,O,2)}}
    for(let i=0;i<n;i++)s+='<circle cx="'+X(i)+'" cy="'+Y(i)+'" r="'+r+'" fill="var(--card)" stroke="'+(at?G:O)+'" stroke-width="2"/>'+T(X(i),Y(i)+5,at?'1':String(i+1),{a:'middle',fs:13,w:650});
    s+=T(0,14,'number in the circle: when it can be computed',{fs:12.5,fill:M});el.innerHTML=MLW.svg(W,214,s,at?'All six words are computed in step 1':'Word six must wait for step 6');
    $('sm-wac').textContent=at?'In training every word looks at the words directly (green: word 3), and all are computed in the same step. The lines are the cost: 6 × 6 = 36.':'Each state needs the one before it. Six words, six steps, whatever the machine.'});
  // 8 the puzzle by hand: every word asks, with and without a list for the first place
  const PW={urgent:[1,0,0],not:[0,1,0],question:[-1,0,0]},ask=(ws,p)=>{const X=ws.map((w,i)=>[PW[w][0],PW[w][1],i?0:p]);return X.map(q=>{const e=X.map(k=>Math.exp(q[0]*k[0]+q[1]*k[1]+q[2]*k[2])),s=e.reduce((a,b)=>a+b);return e.reduce((a,v,i)=>a+v/s*X[i][0],0)})};
  choose('sm-pub','0',m=>{const el=$('sm-puf');if(!el)return;const W=wide(el),x0=78,mid=x0+(W-x0-46)/2,sc=(W-x0-46)/2/(+m?1:.75);let s='',av=[];
    [['urgent','not','question'],['question','not','urgent']].forEach((ws,q)=>{const y=q*142,v=ask(ws,+m),a=v.reduce((x,b)=>x+b)/3;av.push(a);s+=T(0,y+14,'"'+ws.join(' ')+'"',{fs:13,w:650});
      [...ws.map((w,i)=>[w,v[i]]),['average',a]].forEach(([w,z],i)=>{const yy=y+26+i*25,c=Math.abs(z)<1e-9?M:z>0?O:B,l=Math.abs(z)*sc,g=i===3;if(g)s+=L(0,yy-1,W,yy-1,'var(--line)',1);
        s+=T(0,yy+16,w,{fs:13,w:g?700:400})+'<rect x="'+(z<0?mid-l:mid)+'" y="'+(yy+4)+'" width="'+Math.max(1.5,l)+'" height="15" rx="3" fill="'+c+'"'+(g?'':' fill-opacity=".45"')+'/>'+T(z<-1e-9?mid-l-5:mid+l+6,yy+16,Math.abs(z)<1e-9?'0':F(z,3),{a:z<-1e-9?'end':'start',fs:12.5,w:g?700:500})});s+=L(mid,y+26,mid,y+124,M,1.2)});
    el.innerHTML=MLW.svg(W,272,s,'Averages '+av.map(a=>F(Math.abs(a)<1e-9?0:a,3)).join(' and '));$('sm-puc').textContent=m==='1'?'The first word keeps more of itself, so the two averages differ: above 0 is urgent, below 0 is not.':'The same three bars in another order, so the same average: 0 for both messages.'});
  fig('sm-orf',el=>dots(el,{y0:.6,y1:1.02,ticks:[.6,.7,.8,.9,1],dash:.675,rows:2,h:190,cols:[['word|counts','counts',M],['neigh-|bours','neighbours',M],['recur-|rent','RNN',O],['attention,|no places','without places',B],['attention,|places','with places',G]].map(([n,k,c])=>({name:n,sets:[{v:D.words[k],c}]})),label:'Word counts and attention without places stay near 0.675, neighbours reach 0.90, the recurrent network 1.000 and attention with places 0.998'}));
  const all=()=>stat.forEach(f=>{try{f()}catch(e){console.error(e)}});RD.onRender(all);all();RD.onResize(()=>{all();anims.forEach(a=>a.redraw())});
})();
