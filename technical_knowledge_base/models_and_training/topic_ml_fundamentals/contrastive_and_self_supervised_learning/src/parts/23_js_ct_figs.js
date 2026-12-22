// The figures of lesson 14. Numbers: CTD (22_js_ct_data.js, written by compute.py) and the hand-worked batch of section 3. Drawings: MLW, and SVG for the tables of colours.
(function(){
  if(!window.MLW||!window.RD||!window.CTD)return;const $=id=>document.getElementById(id),D=window.CTD,B='var(--c1)',O='var(--c2)',I='var(--ink)',M='var(--mute)',F=(v,d)=>MLW.fmt(v,d),T=MLW.text;
  $('ct-strip').innerHTML=MLW.strip({lesson:14});$('ct-place').textContent=MLW.place(14);
  const stat=[],fig=(id,f)=>stat.push(()=>{const el=$(id);if(el)f(el)}),choose=(id,first,f)=>{let m=first;stat.push(()=>f(m));RD.seg($(id),v=>{m=v;f(m)})};
  const rect=(x,y,w,h,fill,stroke,sw)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" rx="3" fill="'+fill+'"'+(stroke?' stroke="'+stroke+'" stroke-width="'+(sw||1)+'"':'')+'/>';
  // one scale for every table of similarities: -1 orange, 0 the card's own colour, 1 blue
  const col=v=>'color-mix(in srgb,'+(v>=0?B:O)+' '+Math.round(Math.min(1,Math.abs(v))*62)+'%,var(--card))';
  const two=v=>{const s=Math.abs(v).toFixed(2);return (v<0&&+s>0?'−':'')+s};
  // 1 one encoder, two messages
  fig('ct-twf',el=>{const w=Math.min(RD.width(el),460),bx=w*.42,bw=w*.2,v=[[.5,-.3,.8,-.6,.2,.7],[.6,-.2,.7,-.5,.3,.6]],tx=['i paid twice','you took the money two times'];let h='';
    [40,130].forEach((y,k)=>{const ws=tx[k].split(' '),ls=k?[ws.slice(0,3).join(' '),ws.slice(3).join(' ')]:[tx[k]];ls.forEach((l,i)=>h+=T(4,y+(i-(ls.length-1)/2)*16+5,l,{fs:13,w:600}));h+=MLW.arrow(w*.31,y,bx-4,y,M,1.6)+MLW.arrow(bx+bw+4,y,w*.71,y,M,1.6);
      v[k].forEach((q,i)=>h+=rect(w*.73+i*(w*.25/6),y-10,w*.25/6-2,20,col(q),'var(--line)'))});
    h+=rect(bx,12,bw,146,'var(--soft)',B,1.8)+T(bx+bw/2,80,'encoder',{a:'middle',fs:13,w:600})+T(bx+bw/2,98,'one set',{a:'middle',fill:M})+T(bx+bw/2,113,'of weights',{a:'middle',fill:M});
    h+=T(w*.86,72,'embeddings',{a:'middle',fill:M})+T(w*.86,90,'should be alike',{a:'middle',fill:M});el.innerHTML=MLW.svg(w,170,h,'Two messages of one thread go through the same encoder and come out as two lists of numbers that should be alike')});
  // 2, 3, 6 the eight by eight squares
  const KIND=['late','address','refund','twice','login','broken','wrong','thanks'],NM=D.names.map(n=>({'parcel is late':'late','wrong address':'address','refund missing':'refund','charged twice':'twice','cannot log in':'login','arrived broken':'broken','wrong item':'wrong','thanks':'thanks'}[n]));
  function square(el,G){const w=Math.min(RD.width(el),470),L=54,c=(w-L)/8;let h='';G.forEach((r,i)=>{h+=T(L-6,22+c*(i+.5)+4,NM[i],{a:'end',w:i===3?700:400});h+=T(L+c*(i+.5),14,String(i+1),{a:'middle',fill:M});
      r.forEach((v,j)=>{h+=rect(L+j*c+1,22+i*c+1,c-2,c-2,col(v),i===j?I:null,1.4);h+=T(L+c*(j+.5),22+c*(i+.5)+4,two(v),{a:'middle',fs:12})})});
    el.innerHTML=MLW.svg(w,24+8*c,h,'Similarities of eight messages, one per problem, with eight others about the same problems; the framed diagonal holds the partners')}
  const SAY={untrained:'<b>Before training:</b> the colours have no pattern. The framed diagonal, where both messages are about the same problem, does not stand out.',pull:'<b>Partners only:</b> everything is as similar as the partners. The whole square is one colour.','T0.1':'<b>With InfoNCE:</b> the diagonal stands out, and strangers are pale or orange.',spread:'<b>Price for spread:</b> the diagonal is near 1, and most strangers are at 0 or below. But look for a dark cell off the diagonal: the largest here is MAX.',full:'<b>With the third part:</b> the diagonal is near 1, and no two problems lie together: the largest cell off the diagonal is MAX.'},HOW=' Row and column 4 are the puzzle: "i paid twice" against "there are two charges on my card". Columns are in the order of the rows. First of five starts; colours from −1 (orange) to 1 (blue).';
  [['ct-sq','untrained'],['ct-s2','T0.1'],['ct-s3','spread']].forEach(([k,f])=>choose(k+'b',f,m=>{square($(k+'f'),D.grid[m]);$(k+'c').innerHTML=SAY[m].replace('MAX',two(Math.max(...D.grid[m].flatMap((r,i)=>r.filter((v,j)=>i!==j)))))+HOW}));
  // 3 the batch of four
  const A=[[1,0],[0,1],[-.8,.6],[.6,-.8]],P=[[.8,.6],[.6,.8],[-.6,.8],[0,-1]],S=A.map(a=>P.map(p=>a[0]*p[0]+a[1]*p[1])),soft=(r,t)=>{const e=r.map(v=>Math.exp(v/t)),s=e.reduce((a,b)=>a+b);return e.map(v=>v/s)},Q=soft(S[0],1);
  if($('ct-bac'))var bat=RD.anim({card:'ct-bac',ctl:'ct-bak',list:'sx-ba',n:4,ms:4200,label:'Row 1 of the batch',draw:i=>{const el=$('ct-baf'),w=Math.min(RD.width(el),460),L=78,c=(w-L)/4,r=34;let h='';
    for(let j=0;j<4;j++)h+=T(L+c*(j+.5),14,'partner '+(j+1),{a:'middle',fill:M});
    S.forEach((R,a)=>{const on=i===0||a===0;h+='<g opacity="'+(on?1:.28)+'">'+T(L-6,20+r*(a+.5)+4,'message '+(a+1),{a:'end',w:i&&a===0?700:400});R.forEach((v,j)=>{h+=rect(L+j*c+1,20+a*r+1,c-2,r-2,col(v),a===j?I:null,1.6)+T(L+c*(j+.5),20+r*(a+.5)+5,F(Math.abs(v)<1e-9?0:v,2),{a:'middle',fs:13})});h+='</g>'});
    const y0=178;if(i>=2){h+=T(L-6,y0+16,'softmax',{a:'end',w:600});Q.forEach((q,j)=>{h+='<g class="rd-new">'+rect(L+j*c+8,y0+58-q*52,c-16,q*52,j?O:B)+T(L+c*(j+.5),y0+74,q.toFixed(3),{a:'middle',fs:13,w:600})+'</g>'})}
    if(i>=3){h+=T(L-6,y0+106,'pull',{a:'end',w:600});Q.forEach((q,j)=>{const x=L+c*(j+.5),up=!j;h+='<g class="rd-new">'+(up?MLW.arrow(x-22,y0+116,x-22,y0+90,B,3):MLW.arrow(x-22,y0+90,x-22,y0+(q>.3?116:q>.15?108:104),O,2.4))+T(x-10,y0+107,up?'+'+(1-Q[0]).toFixed(3):'−'+q.toFixed(3),{fs:13})+'</g>'})}
    el.innerHTML=MLW.svg(w,300,h,'The batch of four, step '+(i+1))}});
  // 4 the temperature
  const TS=[.02,.05,.07,.1,.15,.2,.3,.5,.7,1,1.5,2];
  function temp(){const t=TS[+$('ct-tps').value],q=soft(S[0],t),el=$('ct-tpf'),w=Math.min(RD.width(el),460),c=w/4,H=150;let h='';$('ct-tpv').textContent=t;
    q.forEach((v,j)=>{h+=rect(j*c+12,24+H*(1-v),c-24,Math.max(1,H*v),j?O:B)+T(c*(j+.5),24+H*(1-v)-7,v.toFixed(3),{a:'middle',fs:14,w:600})+T(c*(j+.5),H+42,j?'stranger '+(j+1):'partner',{a:'middle',fs:13})+T(c*(j+.5),H+58,'similarity '+F(S[0][j],2),{a:'middle',fill:M})});
    h+=MLW.line(0,24+H,w,24+H,M,1);el.innerHTML=MLW.svg(w,H+66,h,'Probabilities of the four candidates at temperature '+t);
    $('ct-tpn').innerHTML='<div><div class="k">loss of the row</div><div class="v">'+(-Math.log(q[0])).toFixed(3)+'</div></div><div><div class="k">share of the push on stranger 2</div><div class="v">'+(100*q[1]/(1-q[0])).toFixed(q[1]/(1-q[0])>.995?1:0)+'%</div></div>'}
  if($('ct-tps')){$('ct-tps').addEventListener('input',temp);stat.push(temp)}
  // 5 hidden partners: sixteen pairs, their problems drawn once with a fixed rule
  const PR=[3,0,5,7,3,1,6,2,5,4,0,3,7,2,6,5],hid=PR.reduce((s,a,i)=>s+PR.filter((b,j)=>j!==i&&a===b).length,0);
  choose('ct-fnb','loss',m=>{const el=$('ct-fnf'),w=Math.min(RD.width(el),420),L=54,c=(w-L)/16;let h='';PR.forEach((a,i)=>{h+=T(L-6,8+c*(i+.5)+4,KIND[a],{a:'end'});PR.forEach((b,j)=>{const same=a===b&&i!==j;h+=rect(L+j*c+1,8+i*c+1,c-2,c-2,i===j?B:same&&m==='true'?'var(--c4)':'var(--soft)','var(--line)',.8)})});
    el.innerHTML=MLW.svg(w,12+16*c,h,'A 16 by 16 table of messages against partners');
    $('ct-fnc').innerHTML='Rows are messages (with their problem), columns the 16 partners. Blue: the partner. '+(m==='loss'?'Grey: strangers, 15 in every row, all pushed.':'Purple: '+hid+' of the 240 "strangers" are about the same problem as the row. They are pushed like all the others.')+' An example batch that we made up.'});
  // 7 the hidden word
  choose('ct-hwb','my ___ is late',m=>{const el=$('ct-hwf'),w=Math.min(RD.width(el),440),R=D.hidden[m].slice(0,7),L=70,r=24;let h='';R.forEach(([n,p],i)=>{h+=T(L-8,i*r+17,n,{a:'end',fs:13})+rect(L,i*r+4,Math.max(1,(w-L-52)*p),r-8,B)+T(L+(w-L-52)*p+6,i*r+17,p.toFixed(3),{fs:13})});
    el.innerHTML=MLW.svg(w,7*r+6,h,'Probabilities of the seven most likely words');$('ct-hwc').textContent=(m[0]==='m'?'The rest of the message fits six products. The network divides its answer among them.':'Only one word fits here in our inbox, and the network is sure.')+' The seven likeliest words, average of five starts.'});
  // 8 labels against accuracy
  const WHO=[['probe','probe',B,'0'],['last first','fine-tuned','var(--c3)','7 4'],['scratch','from scratch',O,'2 4'],['counts','word counts','var(--c4)','10 3 2 3']];
  choose('ct-lab','problem',m=>{const el=$('ct-laf'),w=Math.min(RD.width(el),480),L=40,H=230,x=n=>L+16+(w-L-36)*(Math.log10(n)-1)/2,y=v=>14+H*(1-v),luck=m==='problem'?1/8:1/6;let h='';
    [0,.25,.5,.75,1].forEach(v=>h+=MLW.line(L,y(v),w-6,y(v),'var(--line)',1)+T(L-6,y(v)+4,100*v+'%',{a:'end',fill:M}));h+=MLW.line(L,y(luck),w-6,y(luck),M,1.4,'3 4')+T(w-8,y(luck)+15,'luck',{a:'end',fill:M});
    [10,30,100,1000].forEach(n=>h+=T(x(n),H+32,n===1000?'1,000':String(n),{a:'middle'}));h+=T((L+w)/2,H+50,'labelled messages',{a:'middle',fill:M});
    WHO.forEach(([k,,c,d],q)=>{const R=D.labels[m][k],o=(q-1.5)*4;h+='<path d="M'+R.map(a=>(x(a[0])+o).toFixed(1)+' '+y(a[1]).toFixed(1)).join('L')+'" fill="none" stroke="'+c+'" stroke-width="2.4" stroke-dasharray="'+d+'"/>';R.forEach(a=>h+=MLW.line(x(a[0])+o,y(Math.min(1,a[1]+a[2])),x(a[0])+o,y(Math.max(0,a[1]-a[2])),c,1.6)+'<circle cx="'+(x(a[0])+o).toFixed(1)+'" cy="'+y(a[1]).toFixed(1)+'" r="4" fill="'+c+'"/>')});
    WHO.forEach(([,n,c,d],q)=>{const X=L+(q%2)*(w-L)/2,Y=H+72+(q>>1)*18;h+='<path d="M'+X+' '+Y+'h26" stroke="'+c+'" stroke-width="2.6" stroke-dasharray="'+d+'"/>'+T(X+32,Y+4,n,{fs:13})});
    el.innerHTML=MLW.svg(w,H+98,h,'Accuracy against the number of labels for four classifiers');$('ct-lac').textContent='Average of forty runs; the bars show one standard deviation up and down. Fine-tuned: last layer first. The label axis is stretched: 30 is three times 10, and 1,000 is ten times 100.'});
  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(()=>{all();if(bat)bat.redraw()});all();
})();
