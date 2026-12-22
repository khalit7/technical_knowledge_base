// The figures of lesson 2. Planes and bars come from the course's shared drawings (MWD, src/world/world_draw.js); numbers from MW, VCD (src/compute.py) or plain arithmetic.
(function(){
  if(!window.MWD||!window.RD||!window.VCD)return;const $=id=>document.getElementById(id),D=window.VCD,T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('vc-strip');if(strip)strip.innerHTML=MWD.strip({lesson:2});
  const small=el=>RD.width(el)<440,H=(el,a,b)=>small(el)?a:b,anims=[],stat=[];
  const add=(k,n,draw,label)=>{if($('vc-'+k+'c'))anims.push(RD.anim({card:'vc-'+k+'c',ctl:'vc-'+k+'k',list:'sx-'+k,n,draw,label,ms:5200}))};
  const fixed=(id,f)=>{if($(id))stat.push(()=>f($(id)))};
  const INK='var(--ink)',CAT='var(--c1)',DOG='var(--c3)',SAT='var(--c2)',MUT='var(--mute)',SH='var(--c4)',AX={xLabel:'cats',yLabel:'dogs'};
  const x=MW.x,ROW={cat:[1,0],dog:[0,1],sat:[1,-2]},COL={cat:CAT,dog:DOG,sat:SAT},dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),len=a=>Math.sqrt(dot(a,a));

  // 1 a vector as an arrow
  add('va',6,i=>{const X=(o)=>Object.assign({vec:[2,1],label:'x = (2, 1)',color:INK,w:3.2},o),it=[
      [{seg:[0,0,2,0],color:MUT,dash:true,label:'2 right'},{seg:[2,0,2,1],color:MUT,dash:true,label:'1 up'},X()],
      [X({dash:true,w:2,color:MUT}),{vec:[1,0],label:'cat',color:CAT},{vec:[0,1],from:[1,0],label:'dog',color:DOG},{vec:[1,0],from:[1,1],label:'cat',color:CAT}],
      [X({dash:true,w:2,color:MUT}),{vec:[0,1],label:'dog',color:DOG},{vec:[1,0],from:[0,1],label:'cat',color:CAT},{vec:[1,0],from:[1,1],label:'cat',color:CAT}],
      [{vec:[6,3],label:'3x = (6, 3)',color:SH},X()],
      [{vec:[-2,-1],label:'−x = (−2, −1)',color:SH},X()],
      [X(),{vec:[1,-2],label:'(1, −2)',color:SAT},{vec:[1,3],from:[1,-2],label:'x − (1, −2) = (1, 3)',color:SH}]][i],el=$('vc-vaf');
    MWD.draw(el,'plane',Object.assign({height:H(el,300,380),xr:i===3?[-1,7]:[-3,4.5],yr:i===3?[-1,4]:[-2.5,2.5],items:it},AX))},'Vector');

  // 2 the dot product, pair by pair
  add('dt',4,i=>{const w=['cat','dog','sat','sat'][i],r=ROW[w],a=i===3?[1,2]:x,s=dot(a,r),el=$('vc-dtf'),c=(v)=>F(v);
    $('vc-dtt').innerHTML='<table class="vc-t rd-new"><thead><tr><th></th><th class="n">cats</th><th class="n">dogs</th><th class="n">sum</th></tr></thead><tbody><tr><td>x</td><td class="n">'+a[0]+'</td><td class="n">'+a[1]+'</td><td></td></tr><tr><td>'+w+'\'s row</td><td class="n">'+c(r[0])+'</td><td class="n">'+c(r[1])+'</td><td></td></tr><tr class="on"><td>product</td><td class="n">'+c(a[0]*r[0])+'</td><td class="n">'+c(a[1]*r[1])+'</td><td class="n"><b>'+c(s)+'</b></td></tr></tbody></table>';
    MWD.draw(el,'plane',Object.assign({height:H(el,270,330),xr:[-1,3],yr:[-2.4,2.4],items:Object.keys(ROW).map(k=>({vec:ROW[k],label:k+' '+['(1, 0)','(0, 1)','(1, −2)'][Object.keys(ROW).indexOf(k)],color:k===w?COL[k]:MUT,w:k===w?3.2:1.4})).concat([{vec:a,label:'x = ('+a.join(', ')+')',color:INK,w:3.2}])},AX))},'Dot product');

  // 2b the same on 32 numbers: two lists, then their products
  function rows(el,R){const W=RD.width(el),L=4,n=32,bw=(W-2*L)/n,h=small(el)?74:92;let b='',y=0;
    for(const r of R){const m=r.max,mid=y+24+h/2;b+=T(L,y+15,r.name,{fs:13,w:600})+(r.note?T(W-L,y+15,r.note,{a:'end',fs:12.5,fill:MUT}):'');
      r.v.forEach((v,k)=>{const q=Math.abs(v)/m*(h/2-2);b+='<rect x="'+(L+k*bw+1).toFixed(1)+'" y="'+(v>=0?mid-q:mid).toFixed(1)+'" width="'+(bw-2).toFixed(1)+'" height="'+Math.max(.8,q).toFixed(1)+'" rx="1.5" fill="'+(r.sign?(v>=0?DOG:SAT):r.color)+'"><title>'+(k+1)+': '+F(v)+'</title></rect>'});
      b+=MWD.line(L,mid,W-L,mid,MUT,1);y+=h+36}
    return MWD.svg(W,y,b,R.map(r=>r.name+(r.note?', '+r.note:'')).join('; '))}
  const V=D.v,pr=(a,b)=>V[a].map((v,k)=>v*V[b][k]),mx=1,mp=Math.max(...pr('cat','dog').concat(pr('cat','sat')).map(Math.abs)),li=(k,o)=>({name:k,v:V[k],color:COL[k],max:mx,...o});
  add('rl',4,i=>{const w=i<2?'dog':'sat',R=[li('cat'),li(w)];R.push(i%2?{name:'product, pair by pair',v:pr('cat',w),max:mp,sign:true,note:w==='dog'?'sum 1.2977':'sum 0.1885'}:{name:'product, pair by pair',v:pr('cat',w).map(()=>0),max:1,sign:true,note:'next step'});$('vc-rlf').innerHTML=rows($('vc-rlf'),R)},'32 products');

  // 3 length
  fixed('vc-lnf',el=>MWD.draw(el,'plane',Object.assign({height:H(el,240,330),xr:[-.5,3],yr:[-.5,1.7],items:[{square:[[2,0],[-1,0],[0,1]]},{seg:[0,0,2,0],color:CAT,w:3,label:'2'},{seg:[2,0,2,1],color:DOG,w:3,label:'1'},{vec:[2,1],label:'x, length √5 = 2.236',color:INK,w:3.2}]},AX)));

  // 4 the shadow
  add('sh',6,i=>{const w=['cat','cat','cat','dog','sat','cat'][i],r=i===5?[-1,0]:ROW[w],s=dot(x,r)/len(r),u=r.map(v=>v/len(r)),foot=u.map(v=>v*s),el=$('vc-shf'),it=[{line:[0,0,r[0],r[1]],color:'var(--dim)',dash:true}];
    if(i===0)it.push({angle:[[1,0],[2,1]],r:46,label:'26.6°'});
    if(i>0){it.push({seg:[2,1,foot[0],foot[1]],color:MUT,dash:true});if(Math.abs(s)>.01)it.push({seg:[0,0,foot[0],foot[1]],color:SH,w:8,label:'shadow '+F(s)},{square:[foot,[-foot[0],-foot[1]],[x[0]-foot[0],x[1]-foot[1]]]});else it.push({square:[[0,0],[2,1],[1,-2]]},{pt:[0,0],color:SH,label:'shadow 0'})}
    it.push({vec:r,label:i===5?'cat turned round':w,color:COL[w],w:3.2},{vec:[2,1],label:'x',color:INK,w:3.2});
    MWD.draw(el,'plane',Object.assign({height:H(el,300,380),xr:[-2,3.4],yr:[-2.4,2],items:it},AX));
    el.insertAdjacentHTML('beforeend','<p class="vc-cap">'+(i<2?'x is 2.236 long.':(s<0?'−':'')+F(Math.abs(s))+' ÷ 2.236 = <b>'+F(s/len(x))+'</b>, the cosine of x with '+(i===5?'(−1, 0)':w+'\'s row')+'.')+'</p>')},'Shadow');

  // 5 ranking by dot product and by cosine
  const bar=(id,L,max,lab)=>fixed(id,el=>MWD.draw(el,'bars',{names:L.map(v=>v[0]),values:L.map(v=>v[1]),digits:3,max,hl:L.findIndex(v=>v[0]==='cat'),label:lab}));
  bar('vc-nda',D.dot,1.45,'Six highest dot products with cat');bar('vc-ndb',D.cos,1.1,'Six highest cosines with cat');

  // 6 projection
  add('pr',5,i=>{const c=[null,1,2,1.5,1.5][i],el=$('vc-prf'),it=[{line:[0,0,1,1],color:'var(--dim)',dash:true,label:'c × (1, 1)'}];
    if(c){const p=[c,c],e=[2-c,1-c];it.push({seg:[c,c,2,1],color:SAT,w:3,label:'error'});if(i===4)it.push({square:[p,[-1,-1],e]});it.push({pt:p,color:SH,r:6,label:'('+c+', '+c+')'})}
    it.push({vec:[2,1],label:'x = (2, 1)',color:INK,w:3.2});MWD.draw(el,'plane',Object.assign({height:H(el,280,360),xr:[-.5,3.2],yr:[-.5,2.6],items:it},AX));
    el.insertAdjacentHTML('beforeend','<p class="vc-cap">'+(c?'c = '+c+', error ('+F(2-c)+', '+F(1-c)+'), length <b>'+F(Math.hypot(2-c,1-c))+'</b>'+(i===4?', dot product with (1, 1): <b>0</b>':''):'Which c brings the point closest to the tip of x?')+'</p>')},'Projection');

  // Build it: nearest words
  const B=$('vc-nnb');let word='cat';if(B){B.innerHTML=Object.keys(D.near).map(w=>'<button type="button" data-m="'+w+'"'+(w==='cat'?' class="on"':'')+'>'+w+'</button>').join('');
    RD.seg(B,m=>{word=m;stat.forEach(g=>g())});
    fixed('vc-nnf',el=>{const L=D.near[word];MWD.draw(el,'bars',{names:L.map(v=>v[0]),values:L.map(v=>v[1]),digits:3,max:1.1,label:'Six nearest words to '+word});$('vc-nnc').textContent='The six words of the grown model with the highest cosine to "'+word+'": '+L.map(v=>v[0]+' '+F(v[1],3)).join(', ')+'.'})}

  // 7 histograms of the cosine of random pairs
  fixed('vc-hif',el=>{const W=RD.width(el),L=8,h=small(el)?92:112,X=v=>L+(v+1)/2*(W-2*L);let b='',y=0;
    for(const d of [3,32,768]){const c=D.hist[d],m=Math.max(...c),y0=y+34+h,lim=2/Math.sqrt(d);b+=T(L,y+16,d+' dimensions',{fs:13.5,w:700});
      if(d>3){b+='<rect x="'+X(-lim).toFixed(1)+'" y="'+(y+26)+'" width="'+(X(lim)-X(-lim)).toFixed(1)+'" height="'+(h+8)+'" fill="var(--hl)" opacity=".75"/>'+T(W-L,y+16,'95 of 100 within ±'+F(lim),{a:'end',fs:12.5,fill:MUT})}
      c.forEach((v,k)=>{if(!v)return;const q=v/m*h*(d===3?.45:.96),w=(W-2*L)/c.length;b+='<rect x="'+(X(-1)+k*w+.5).toFixed(1)+'" y="'+(y0-q).toFixed(1)+'" width="'+(w-1).toFixed(1)+'" height="'+q.toFixed(1)+'" fill="'+CAT+'"/>'});
      if(d===32)for(const[v,t,a,o]of[[.0764,'cat, sat','start',8],[.8274,'cat, dog','middle',0]]){b+=MWD.line(X(v),y+(o?40:46),X(v),y0,SAT,2,true)+'<text class="hl" x="'+(X(v)+(o?6:0)).toFixed(1)+'" y="'+(y+(o?48:40))+'" font-size="12" font-weight="600" fill="var(--ink)" text-anchor="'+a+'">'+t+'</text>'}
      b+=MWD.line(L,y0,W-L,y0,MUT,1.2);y+=h+44}
    for(const v of [-1,-.5,0,.5,1])b+=T(X(v),y+8,F(v),{a:v===-1?'start':v===1?'end':'middle',fs:11.5,fill:MUT});b+=T(W/2,y+27,'cosine of the pair',{a:'middle',fs:12,fill:MUT});
    el.innerHTML=MWD.svg(W,y+34,b,'Histograms of the cosines of random pairs in 3, 32 and 768 dimensions')});

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
  // Advanced: the three unit shapes
  const shapes=()=>{const el=$('va-nf');if(!el)return;const c=Array.from({length:72},(_,k)=>[Math.cos(k*Math.PI/36),Math.sin(k*Math.PI/36)]);
    MWD.draw(el,'plane',{height:H(el,280,340),xr:[-1.6,1.6],yr:[-1.4,1.4],items:[{poly:[[1,1],[-1,1],[-1,-1],[1,-1]],color:DOG},{poly:c,color:CAT},{poly:[[1,0],[0,1],[-1,0],[0,-1]],color:SAT},{pt:[1,0],color:INK,label:'(1, 0)'},{pt:[.5,.5],color:INK,label:'(0.5, 0.5)'}],label:'Unit shapes of the L1, L2 and max norms'})};
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(shapes);addEventListener('resize',()=>{const t=$('t-adv');if(t&&!t.hidden)shapes()});
})();
