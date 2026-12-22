// The figures of lesson 1. Curves, blocks and bars come from the course's shared drawings (MWD, src/world/world_draw.js); numbers from MW, FXD or plain arithmetic.
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),f3=v=>MWD.fmt(v,3),T=MWD.text;
  const strip=$('fx-strip');if(strip)strip.innerHTML=MWD.strip({lesson:1});
  const small=el=>RD.width(el)<440,H=(el,a,b)=>small(el)?a:b;
  const anims=[],stat=[];
  const add=(card,ctl,list,n,draw,label)=>{if($(card))anims.push(RD.anim({card,ctl,list,n,draw,label,ms:5200}))};
  const fixed=(id,f)=>{if($(id))stat.push(()=>f($(id)))};

  // 1 a function as a machine, then its graph
  const f=d=>2-2*d,relu=v=>Math.max(0,v);
  function machines(el,chain,first){ // chain: [{name, rule}], values between them
    const W=RD.width(el),n=chain.length,bw=Math.min(150,(W-60*(n+1))/n),h=64,y=24,gap=(W-n*bw)/(n+1);let b='',x=0,v=first;
    const val=(cx,s,t)=>'<circle cx="'+cx+'" cy="'+(y+h/2)+'" r="17" fill="var(--soft)" stroke="var(--line)"/>'+T(cx,y+h/2+5,MWD.fmt(s),{a:'middle',fs:15,w:700})+T(cx,y+h/2+34,t,{a:'middle',fs:12,fill:'var(--mute)'});
    const names=n===1?['d, input','output']:chain[0].name==='f'?['d','f(d)','relu(f(d))']:['d','relu(d)','f(relu(d))'];
    for(let k=0;k<=n;k++){const cx=x+gap/2;b+=val(cx,v,names[k]);if(k<n){const c=chain[k],bx=x+gap;b+=MWD.arrow(cx+18,y+h/2,bx-3,y+h/2,'var(--mute)',1.6);
        b+='<rect x="'+bx+'" y="'+y+'" width="'+bw+'" height="'+h+'" rx="10" fill="var(--c1)" fill-opacity=".14" stroke="var(--c1)" stroke-width="1.6"/>'+T(bx+bw/2,y+27,c.name,{a:'middle',fs:16,w:700})+T(bx+bw/2,y+47,c.rule,{a:'middle',fs:12.5,fill:'var(--mute)'});
        v=c.f(v);x=bx+bw;b+=MWD.arrow(x+2,y+h/2,x+gap/2-19,y+h/2,'var(--mute)',1.6)}}
    return MWD.svg(W,112,b,'Input '+MWD.fmt(first)+' passes through '+chain.map(c=>c.name).join(', then ')+' and comes out as '+MWD.fmt(v))}
  const mf={name:'f',rule:'2 − 2 × d',f},mr={name:'relu',rule:'below 0: 0',f:relu};
  add('fx-fnc','fx-fnk','sx-fn',5,i=>{const m=$('fx-fnm'),p=$('fx-fnp');m.innerHTML=i<3?machines(m,[mf],1):machines(m,i===3?[mf,mr]:[mr,mf],2);
    const dots=[0,1,2,3].map(d=>({x:d,y:f(d),label:'('+d+', '+MWD.fmt(f(d))+')',color:'var(--c1)'})),o={height:H(p,190,250),xr:[0,3.4],yr:[-5,3],xTicks:[0,1,2,3],yTicks:[-4,-2,0,2],xLabel:'d, dogs heard (input)',yLabel:'output'};
    if(i===0)o.points=[dots[1]];else if(i===1)o.points=dots;else if(i===2){o.points=dots;o.fns=[{f,name:'f'}]}
    else if(i===3){o.fns=[{f:d=>relu(f(d)),name:'relu(f(d))',color:'var(--c1)'},{f,name:'f(d) alone',color:'var(--mute)',dash:true}];o.points=[{x:2,y:0,label:'(2, 0)',color:'var(--c1)'}]}
    else{o.fns=[{f:d=>f(relu(d)),name:'f(relu(d))',color:'var(--c2)'},{f:d=>relu(f(d)),name:'relu(f(d))',color:'var(--c1)',dash:true}];o.points=[{x:2,y:-2,label:'(2, −2)',color:'var(--c2)'},{x:2,y:0,label:'(2, 0)',color:'var(--c1)'}]}
    MWD.draw(p,'plot',o)},'Functions');

  // 2 the two loops
  const A=[.5,.1,.8];
  add('fx-lpc','fx-lpk','sx-lp',4,i=>{let s=0,p=1,r='<tr'+(i===0?' class="on"':'')+'><td>start</td><td class="n"></td><td class="n">0</td><td class="n">1</td></tr>';
    A.forEach((a,k)=>{const s0=s,p0=p;s+=a;p*=a;const on=k<i;r+='<tr'+(k===i-1?' class="on rd-new"':'')+'><td>i = '+(k+1)+'</td><td class="n">'+a+'</td><td class="n">'+(on?f3(s0)+' + '+a+' = <b>'+f3(s)+'</b>':'...')+'</td><td class="n">'+(on?f3(p0)+' × '+a+' = <b>'+f3(p)+'</b>':'...')+'</td></tr>'});
    $('fx-lpf').innerHTML='<div class="tw"><table class="fx-t"><thead><tr><th>turn</th><th class="n">item a<sub>i</sub></th><th class="n">Σ: running sum</th><th class="n">Π: running product</th></tr></thead><tbody>'+r+'</tbody></table></div>'+
      '<pre class="fx-code">a = [0.5, 0.1, 0.8]\ntotal, product = 0, 1\nfor item in a:\n    total = total + item        <span class="c"># Σ</span>\n    product = product * item    <span class="c"># Π</span></pre>'},'Loop turn');

  // 3 growth in ever smaller steps
  const NS=[1,2,4,12];
  add('fx-grc','fx-grk','sx-gr',5,i=>{const el=$('fx-grf'),L=[];NS.slice(0,Math.min(i,3)+1).forEach((n,k)=>{const pts=[];let v=1;for(let j=0;j<=n;j++){pts.push([j/n,v]);if(j<n)pts.push([(j+1)/n,v]);v*=1+1/n}L.push({pts,name:n===1?'1 step':n+' steps',color:k===Math.min(i,3)&&i<4?'var(--c1)':'var(--dim)',w:k===i?2.8:1.8})});
    const n=NS[Math.min(i,3)],end=Math.pow(1+1/n,n),o={height:H(el,250,330),xr:[0,1.12],yr:[.9,3],xTicks:[0,.5,1],yTicks:[1,1.5,2,2.5],xLabel:'time (all the growth happens between 0 and 1)',yLabel:'amount',lines:i<4?[L[i]]:[],points:[{x:1,y:end,label:f3(end),color:'var(--c1)'}],hlines:[{y:Math.E,label:'e = 2.718'}],legend:true};
    if(i<4&&i>0)o.lines=[Object.assign({},L[i-1]),L[i]];if(i===4){o.lines=[Object.assign({},L[3])];o.fns=[{f:x=>x<=1?Math.exp(x):NaN,name:'e to the power x',color:'var(--c1)'}];o.points=[{x:1,y:Math.E,color:'var(--c1)'}]}
    MWD.draw(el,'plot',o)},'Growth steps');

  // 4 the graph of ln
  fixed('fx-lnf',el=>MWD.draw(el,'plot',{height:H(el,280,360),xr:[0,8.4],yr:[-5,2.6],xTicks:[0,1,2,3,4,5,6,7,8],yTicks:[-4,-3,-2,-1,0,1,2],xLabel:'x',yLabel:'ln x',fns:[{f:x=>x<=0?NaN:Math.log(x)}],
    points:[{x:Math.exp(2),y:2,label:'(7.389, 2)',dir:[-1,-1]},{x:Math.E,y:1,label:'(2.718, 1)',dir:[-1,-1]},{x:1,y:0,label:'(1, 0)',dir:[1,1]},{x:Math.exp(-1),y:-1,label:'(0.368, −1)',dir:[1,1]},{x:MW.softmax([2,1,0])[2],y:Math.log(MW.softmax([2,1,0])[2]),label:'(0.090, −2.408)',dir:[1,0]}]}));

  // 5 softmax in blocks
  const Z=[2,1,0],WD=['cat','dog','sat'],col=v=>v.map(u=>[u]);
  add('fx-sfc','fx-sfk','sx-sf',5,i=>{const el=$('fx-sff'),z=i===4?Z.map(v=>v+5):Z,e=z.map(Math.exp),t=e.reduce((a,b)=>a+b,0),q=e.map(v=>v/t),lit=k=>k<=i;
    MWD.draw(el,'blocks',{blocks:[{title:'z',sub:i===4?'scores + 5':'scores',M:col(z),rows:WD,shade:false,lit:lit(0)},{title:'eᶻ',sub:'e to each',M:col(e),rows:WD,before:'→',shade:false,lit:lit(1),color:'var(--c5)'},{title:'total',sub:'add them',big:f3(t),before:'→',color:'var(--c5)',lit:lit(2)},{title:'q',sub:'eᶻ ÷ total',M:col(q),rows:WD,bars:true,before:'→',lit:lit(3)}],label:'Softmax of the scores '+z.join(', ')+': probabilities '+q.map(f3).join(', ')})},'Softmax');

  // 6 sigmoid
  const sg=x=>1/(1+Math.exp(-x));
  fixed('fx-sgf',el=>MWD.draw(el,'plot',{height:H(el,240,320),xr:[-6,6],yr:[-.08,1.12],xTicks:[-6,-4,-2,0,2,4,6],yTicks:[0,.25,.5,.75,1],xLabel:'score z',yLabel:'sigmoid(z)',fns:[{f:sg}],hlines:[{y:1},{y:0}],points:[-2,0,1,2].map(x=>({x,y:sg(x),label:f3(sg(x)),dir:[1,1]}))}));

  // 7 the story: product against sum
  const D=window.FXD;
  if(D){const prod=[],sum=[];let p=1,s=0;D.L.forEach(l=>{p*=Math.exp(-l);s+=l;prod.push(p);sum.push(s)});window.FXS={prod,sum};
    const at=[1,10,50,D.zero,D.L.length],sci=v=>{if(v===0)return'0.0';if(v>=.001)return MWD.fmt(v,3);const e=Math.floor(Math.log10(v));return MWD.fmt(v/Math.pow(10,e),2)+' × 10<sup>−'+(-e)+'</sup>'};
    add('fx-stc','fx-stk','sx-st',5,i=>{const el=$('fx-stf'),n=at[i],W=RD.width(el),h=H(el,95,135);
      const o=(ys,yr,yt,lab,c)=>MWD.plot({width:W,height:h,xr:[0,222],yr,xTicks:[1,50,100,150,200],yTicks:yt,xLabel:lab,lines:[{pts:ys.slice(0,n).map((v,k)=>[k+1,v]),color:c}],points:[{x:n,y:ys[n-1],color:c}],label:lab});
      el.innerHTML='<div class="fx-big"><div><div class="k">product of '+n+(n>1?' probabilities':' probability')+'</div><div class="v">'+sci(prod[n-1])+'</div></div><div><div class="k">sum of '+n+(n>1?' losses':' loss')+'</div><div class="v">'+MWD.fmt(sum[n-1],2)+'</div></div><div><div class="k">word '+n+'</div><div class="v">'+RD.esc(D.words[n-1])+'</div></div></div>'+
        o(prod,[0,1],[0,.5,1],'product, word by word','var(--bad)')+o(sum,[0,820],[0,400,800],'sum of losses, word by word','var(--c1)')},'Words read')}
  // 7b the loss of one word
  fixed('fx-lsf',el=>{const q=MW.softmax(Z);MWD.draw(el,'plot',{height:H(el,270,350),xr:[0,1.03],yr:[-.15,6],xTicks:[0,.25,.5,.75,1],yTicks:[0,1,2,3,4,5,6],xLabel:'probability q of the true word',yLabel:'loss, nats',fns:[{f:x=>x<=0||x>1?NaN:-Math.log(x),color:'var(--bad)'}],points:q.map((v,i)=>({x:v,y:-Math.log(v),label:WD[i]+': '+f3(-Math.log(v)),color:'var(--c1)',dir:[1,-1]}))})});

  // 8 log axes: two views of the learning curve; Advanced: two views of Kaplan's power law
  let view=0;const V=[{t:'Held-out loss against updates: a cliff, then nothing?',c:'The grown model (seed 0), 38 measurements. 100,000 is halfway to 200,000. From 7.60 at update 1 to 2.98 at 187,824.'},
    {t:'The same points with updates on a log axis: a wait, a drop, a slowing fall',c:'Equal distances along the bottom are factors of 10. A wait of about 50 updates, a fast drop to 5.06 by update 199, then slower: 3.97 at 1,289, 3.34 at 11,395, nearly flat from 29,000 to 73,804. The step size starts to shrink at update 93,912 (dashed line); the end is 2.98.'},
    {t:'y = x² on two log axes: one step right, two steps up',c:'A step is a factor of ten on either axis. From each point to the next: one step right, two steps up.'}];
  fixed('fx-axf',el=>{$('fx-axt').textContent=V[view].t;$('fx-axc').textContent=V[view].c;
    if(view===2)return MWD.draw(el,'plot',{height:H(el,260,340),logX:true,logY:true,xr:[.5,200],yr:[.1,40000],xTicks:[1,10,100],yTicks:[1,10,100,1000,10000],xLabel:'x (log axis)',yLabel:'y (log axis)',lines:[{pts:[[.8,.64],[199,39601]],color:'var(--c1)'},...[[1,1],[10,100]].map(([x,y])=>({pts:[[x,y],[x*10,y],[x*10,y*100]],color:'var(--mute)',dash:true,w:1.4}))],points:[[1,1,'(1, 1)'],[10,100,'(10, 100)'],[100,1e4,'(100, 10,000)']].map(([x,y,label])=>({x,y,label,dir:x===1?[1,1]:[-1,-1]}))});
    MWD.draw(el,'plot',{height:H(el,240,340),logX:view===1,xr:view===1?[1,2e5]:[0,2e5],yr:[2.5,8],yTicks:[3,4,5,6,7],xLabel:'updates'+(view?' (log axis)':''),yLabel:'loss, nats per word',lines:[{pts:D.curve,dots:true}].concat(view?[{pts:[[93912,2.5],[93912,6]],color:'var(--mute)',dash:true,w:1.4}]:[])})});
  if($('fx-axb'))RD.seg($('fx-axb'),m=>{view=+m;stat.forEach(g=>g())});
  let kv=0;const K=N=>Math.pow(8.8e13/N,.076),KT=['Ordinary axes: a bend that hides the pattern','Two log axes: a straight line'],
    kap=()=>{const el=$('fx-kpf');if(!el||!el.offsetWidth)return;$('fx-kpt').textContent=KT[kv];
      $('fx-kpn').textContent='Loss from the fitted formula against parameters: 2.830 at 0.1 billion, 2.376 at 1 billion, 1.994 at 10 billion, 1.674 at 100 billion. Solid: up to 1.5 billion, the largest model they trained. Dashed, with the grey points: the formula extended beyond their data.'+(kv?' Each step of ten times more parameters goes the same distance down, a factor of 0.839.':'');
      const part=(a,b)=>Array.from({length:160},(_,k)=>{const x=a*Math.pow(b/a,k/159);return[x,K(x*1e9)]});
      MWD.draw(el,'plot',{height:H(el,240,320),logX:!!kv,logY:!!kv,xr:kv?[.08,160]:[0,112],yr:kv?[1.5,3.2]:[1.4,3.2],yTicks:[1.5,2,2.5,3],xTicks:kv?[.1,1,10,100]:[0,25,50,75,100],xLabel:'parameters, billions'+(kv?' (log axis)':''),yLabel:'loss'+(kv?' (log axis)':', nats per token'),
        lines:[{pts:part(.08,1.5),color:'var(--c1)'},{pts:part(1.5,112),color:'var(--mute)',dash:true}],points:[.1,1,10,100].map(b=>({x:b,y:K(b*1e9),label:f3(K(b*1e9)),color:b>1.5?'var(--mute)':'var(--c1)',dir:[1,-1]}))})};
  if($('fx-kpb')){RD.seg($('fx-kpb'),m=>{kv=+m;kap()});const TR=window.TAB_RENDER=window.TAB_RENDER||{};(TR['t-adv']=TR['t-adv']||[]).push(kap);RD.onResize(kap)}

  // 9 two equations in five steps: the formula with the parts of the step lit, and the step's own table or picture under it
  const fr=(a,b)=>'<span class="fr"><span class="nu">'+a+'</span><span class="de">'+b+'</span></span>',P=(k,h,on)=>'<span data-p="'+k+'"'+(on.includes(k)?' class="on"':'')+'>'+h+'</span>',tb=(h,rows,left)=>'<div class="tw rd-new"><table class="fx-t">'+(h?'<thead><tr>'+h.map((c,i)=>'<th'+(i&&!left?' class="n"':'')+'>'+c+'</th>').join('')+'</tr></thead>':'')+'<tbody>'+rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(h&&i&&!left?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
  const q0=MW.softmax(Z),ln=q0.map(Math.log);
  add('fx-e1c','fx-e1k','sx-e1',5,i=>{const on=[['L','S','y','q','ln'],['L','y','q'],['ln','q','y','S','m'],['y','q'],['y','q']][i],el=$('fx-e1f');
    el.innerHTML='<div class="fx-eq fx-an">'+P('L','<i>L</i>',on)+' = '+P('m','−',on)+P('S','Σ<sub><i>i</i></sub>',on)+' '+P('y','<i>y</i><sub><i>i</i></sub>',on)+' '+P('ln','ln',on)+' '+P('q','<i>q</i><sub><i>i</i></sub>',on)+'</div>'+
      [()=>tb(null,[['<i>L</i>','the loss'],['Σ<sub><i>i</i></sub>','add over the words: 1 cat, 2 dog, 3 sat'],['<i>y</i><sub><i>i</i></sub>','1 for the true word, 0 for the others'],['ln','natural log'],['<i>q</i><sub><i>i</i></sub>','the model\'s probability for word i']]),
       ()=>tb(['symbol','numbers it holds','here'],[['<i>y</i>','3','(0, 0, 1)'],['<i>q</i>','3','(0.665, 0.245, 0.090)'],['<i>y</i><sub><i>i</i></sub>, <i>q</i><sub><i>i</i></sub>','1 each','0 and 0.665 for i = 1'],['<i>L</i>','1','one number']],true),
       ()=>tb(['order','do','for sat'],[['1','ln <i>q</i><sub><i>i</i></sub>',f3(ln[2])],['2','times <i>y</i><sub><i>i</i></sub>','1 × ('+f3(ln[2])+')'],['3','add over the words','0 + 0 + ('+f3(ln[2])+')'],['4','flip the sign',f3(-ln[2])]],true),
       ()=>tb(['word','<i>y</i><sub><i>i</i></sub>','<i>q</i><sub><i>i</i></sub>','ln <i>q</i><sub><i>i</i></sub>','<i>y</i><sub><i>i</i></sub> ln <i>q</i><sub><i>i</i></sub>'],WD.map((w,k)=>[w,k===2?1:0,f3(q0[k]),f3(ln[k]),k===2?f3(ln[2]):0]).concat([['<b><i>L</i> = −sum</b>','','','','<b>'+f3(-ln[2])+'</b>']])),
       ()=>tb(['probability of the true word','loss'],[[1,0],[.5,f3(Math.log(2))],[.09,2.408],[.001,f3(Math.log(1e3))],['0.000001',f3(Math.log(1e6))],['towards 0','no limit']])][i]()},'Five steps');
  add('fx-e2c','fx-e2k','sx-e2',5,i=>{const on=[['q','z','T','S','e'],['q','z','T'],['z','T','e','S'],['z','T'],['T']][i],el=$('fx-e2f'),st=(T)=>MW.softmax(Z.map(v=>v/T));
    el.innerHTML='<div class="fx-eq fx-an">'+P('q','<i>q</i><sub><i>i</i></sub>',on)+' = '+fr(P('e','exp',on)+'('+P('z','<i>z</i><sub><i>i</i></sub>',on)+' / '+P('T','<i>T</i>',on)+')',P('S','Σ<sub><i>j</i></sub>',on)+' exp(<i>z</i><sub><i>j</i></sub> / <i>T</i>)')+'</div><div class="fx-sub"></div>';const s=el.lastChild;
    if(i===0)s.innerHTML=tb(null,[['<i>q</i><sub><i>i</i></sub>','the probability of class i'],['<i>z</i><sub><i>i</i></sub>','the score (logit) of class i'],['<i>T</i>','the temperature, normally 1'],['exp(...)','e to the power in the brackets'],['Σ<sub><i>j</i></sub>','add over every class j']]);
    else if(i===1)s.innerHTML=tb(['symbol','numbers it holds','here'],[['<i>z</i>','3','(2, 1, 0)'],['<i>T</i>','1','2'],['the total','1','j is used up'],['<i>q</i>','3','one per class i']],true);
    else if(i===2)s.innerHTML=tb(['order','do'],[['1','divide every score by T'],['2','raise e to each'],['3','add them up: the total'],['4','divide each by the total']],true);
    else if(i===3){const e=Z.map(v=>Math.exp(v/2)),t=e.reduce((a,b)=>a+b);s.innerHTML=tb(['class','<i>z</i><sub><i>i</i></sub>','<i>z</i><sub><i>i</i></sub> / 2','exp','<i>q</i><sub><i>i</i></sub>','at T = 1'],WD.map((w,k)=>[w,Z[k],Z[k]/2,f3(e[k]),'<b>'+f3(e[k]/t)+'</b>',f3(q0[k])]).concat([['total','','',f3(t),1,1]]))}
    else MWD.draw(s,'bars',{names:WD,digits:3,max:1,series:[{name:'T = 0.1',values:st(.1),color:'var(--c2)'},{name:'T = 1',values:st(1),color:'var(--c1)'},{name:'T = 100',values:st(100),color:'var(--c4)'}],label:'Probabilities of cat, dog and sat at three temperatures'})},'Five steps');

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};
  RD.onRender(redraw);RD.onResize(redraw);
})();
