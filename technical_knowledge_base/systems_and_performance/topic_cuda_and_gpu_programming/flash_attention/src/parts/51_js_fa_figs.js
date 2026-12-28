// The figures of lesson 16, 2D: the course's shared drawings (CUW) and 50_js_fa_data.js (FAD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.FAD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=FAD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('fa-strip').innerHTML=CUW.strip({lesson:16});$('fa-place').textContent=CUW.place(16);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+((o&&o.w)||1)+'"'+(o&&o.d?' stroke-dasharray="5 4"':'')+'/>';
  const mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o));
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const hatch='<defs><pattern id="fa-ht" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="var(--mute)" stroke-width="1.6" opacity=".55"/></pattern></defs>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- opening: to scale, 4,096 numbers = S
  fig('fa-hero',W=>{const S=Math.min(300,W-120),w=S/64,x0=(W-S-3*26-26)/2>0?(W-S-104)/2:1,y=24;let q=hatch,x=x0;['Q','K','V'].forEach((n,i)=>{q+=rect(x,y,w,S,A,null,{rx:0})+mid(x+w/2,16,n,{w:700});x+=22});x+=8;q+=rect(x,y,S,S,mix(L,34),L,{rx:0})+'<path d="M'+r1(x)+' '+y+' L'+r1(x+S)+' '+y+' L'+r1(x+S)+' '+(y+S)+' Z" fill="url(#fa-ht)"/>'+mid(x+S/2,16,'scores',{w:700})+T(x+12,y+S-30,'16,777,216 numbers',{fs:13,w:700,halo:1})+T(x+12,y+S-12,'67 MB',{fs:13,halo:1});x+=S+14;q+=rect(x,y,w,S,G,null,{rx:0})+T(x+w,16,'out',{w:700,a:'end',fs:13}).replace(/x="[\d.]+"/,'x="'+r1(Math.min(W-2,x+w+10))+'"');return CUW.svg(W,y+S+4,q,'Q, K, V and the result are thin strips, the table of scores is a large square')});

  // ---- section 1: bytes
  fig('fa-bytes',W=>{const mx=2150,X=v=>v/mx*(W-4);let q='',y=2;[['scores',[['reads Q, K',34,A],['writes scores',2147,L]]],['hide',[['writes −∞',1073,L]]],['softmax',[['reads scores',2147,L],['writes shares',1074,L]]],['mix',[['reads shares, V',1091,L],['writes the result',34,A]]]].forEach(([n,b])=>{q+=T(1,y+12,n,{fs:13,w:700});y+=18;b.forEach(([t,v,c])=>{const w=Math.max(2,X(v)),s=t+': '+num(v);q+=rect(1,y,w,20,mix(c,40),c,{rx:3})+(v>1000?T(8,y+14.5,s,{fs:12.5,w:600}):T(w+8,y+14.5,s,{fs:12.5,w:600}));y+=24});y+=8});return CUW.svg(W,y-4,q,'Bytes of the four kernels: nearly all are scores and shares')});

  // ---- section 2: shares of the row, shares of each piece
  const E=[2,1,5,10,7,3],PC=[L,A,K];
  const bars=(W,y,v,H,t)=>{const s=(W-20)/6.6,mx=.7;let q='';v.forEach((u,i)=>{const p=i>>1,x=4+i*s+p*s*.3,h=u/mx*H;q+=rect(x+3,y+H-h,s-6,h,mix(PC[p],45),PC[p],{rx:3})+mid(x+s/2,y+H-h-5,t[i],{fs:12.5,w:600})});return q+line(1,y+H,W-1,y+H,M)};
  fig('fa-cut',W=>{let q=T(1,13,'softmax of the whole row',{fs:13,w:700})+bars(W,30,E.map(v=>v/28),110,E.map(v=>v+'/28'));q+=T(1,172,'softmax of each piece alone: wrong',{fs:13,w:700,fill:B})+bars(W,190,E.map((v,i)=>v/(E[i>>1<<1]+E[(i>>1<<1)+1])),110,E.map((v,i)=>v+'/'+(E[i>>1<<1]+E[(i>>1<<1)+1])));[0,1,2].forEach(p=>q+=mid(4+(p*2+1)*(W-20)/6.6+p*(W-20)/22,318,'piece '+(p+1),{fs:12.5}));return CUW.svg(W,324,q,'Shares of the whole row and of each piece alone')});

  // ---- section 3: three pieces by hand
  const val=[18,12,8,23,28,6],ST=[{p:0,s:'1.5',m:'24',b:'2',w:['1','0.5'],n:'weights 1 and 0.5'},{p:1,s:'1.5',m:'24',b:'2',w:null,n:'a new largest score: 10 in place of 2'},{p:1,s:'0.3',m:'4.8',b:'10',w:null,f:'× 2/10',n:'correct: sum and mixture times 0.2'},{p:1,s:'1.8',m:'31.8',b:'10',w:['0.5','1'],n:'add the weights 0.5 and 1'},{p:2,s:'2.8',m:'53.2',b:'10',w:['0.7','0.3'],f:'× 1',n:'the largest stays, add 0.7 and 0.3'},{p:3,s:'2.8',m:'53.2',b:'10',w:null,n:'53.2 / 2.8 = 19'}];
  function sceneA(W,i){const z=ST[i],s=Math.min(62,(W-78)/6.6),x0=74,H=30;let q=T(1,34,'exp(score)',{fs:12})+T(1,68,'value',{fs:12})+T(1,102,'weight',{fs:12});
    for(let k=0;k<6;k++){const p=k>>1,x=x0+k*s+p*s*.28,on=p===z.p,past=p<z.p,c=PC[p];q+=rect(x+1,14,s-3,H,on?mix(c,50):mix(M,past?4:10),on?c:LN,{d:past,sw:on?2:1})+rect(x+1,48,s-3,H,on?mix(c,26):mix(M,past?4:10),on?c:LN,{d:past});if(!past)q+=mid(x+s/2-1,34,String(E[k]),{fs:14,w:on?700:400})+mid(x+s/2-1,68,String(val[k]),{fs:14,w:on?700:400});else q+=mid(x+s/2-1,34,'·',{fs:14,fill:M});if(on&&z.w)q+=rect(x+1,82,s-3,H,mix(c,60),c,{c:'rd-new'})+mid(x+s/2-1,102,z.w[k%2],{fs:14,w:700})}
    const w=(W-12)/3,y=140;q+=T(1,y-8,'what is kept',{fs:12.5,w:700})+(z.f?T(W-2,y-8,'factor '+z.f,{fs:12.5,w:700,fill:L,a:'end'}):'');[['exp(largest)',z.b,O],['sum',z.s,G],['mixture',z.m,G]].forEach(([n,v,c],k)=>{const x=1+k*(w+5),old=ST[i-1],ch=!old||old[['b','s','m'][k]]!==v;q+=rect(x,y,w,52,mix(c,ch?34:12),c,{rx:8,sw:ch?2:1,c:ch?'rd-new':''})+mid(x+w/2,y+17,n,{fs:12.5})+mid(x+w/2,y+41,v,{fs:18,w:700})});
    const [n,y2]=say(W,y+64,z.n,i===5?G:i===1||i===2?L:null);return CUW.svg(W,y2,q+n,z.n)}

  // ---- section 4: the factor
  fig('fa-scale',W=>{const cols=[['made with largest 2',[['2',1],['1',.5]],L],['after × 0.2',[['2',.2],['1',.1]],L],['piece 2, largest 10',[['5',.5],['10',1]],A]],g=(W-20)/3,H=130,y0=30;let q='';cols.forEach(([n,b,c],k)=>{const x=1+k*(g+9);b.forEach(([e,v],j)=>{const w=g/2-8,X=x+j*(g/2)+4;q+=rect(X,y0+H*(1-v),w,H*v,mix(c,k===0?20:50),c,{rx:3,d:k===0})+mid(X+w/2,y0+H*(1-v)-6,String(v),{fs:13,w:700})+mid(X+w/2,y0+H+16,e,{fs:12.5})});CUW.wrap(n,g,12.5).forEach((s,i)=>q+=mid(x+g/2,y0+H+36+i*15,s,{fs:12.5,w:600}))});q+=line(1,y0+H,W-1,y0+H,M);return CUW.svg(W,y0+H+70,q,'Old weights 1 and 0.5 shrink to 0.2 and 0.1 and stand beside 0.5 and 1')});

  // ---- section 5: one turn
  const NB=['thread 5 brings the orange places: 4 × 8 numbers of each tile','warp 0: 16 × 64 scores. Orange: the 32 of thread 5','lanes 4 to 7 share query 129 and find its largest score','sum and mixture × 0.1897, for query 129','the same numbers, now weights; the four lanes add them up','weights @ values, added to the mixture. Orange: what thread 5 owns'];
  function sceneB(W,i){const u=Math.min(2.7,(W-60)/152),t=64*u,x0=(W-(2*t+24))/2+14,x1=x0+t+24,y0=26,y1=y0+t+30;let q='';
    // K above the scores (each column a key), V drawn on its side beside it; scores below, mixture right
    const kk=i===0||i===1,vv=i===0||i===5,ss=i>=1,mm=i===3||i===5;
    q+=rect(x0,y0,t,t,mix(A,kk?26:6),A,{rx:2})+T(x0,y0-7,'k: 64 keys',{fs:12.5,w:700})+rect(x1,y0,t,t,mix(O,vv?26:6),O,{rx:2})+T(x1,y0-7,'v: 64 values',{fs:12.5,w:700});
    if(i===0)[0,16,32,48].forEach(r=>{q+=rect(x0+r*u,y0+40*u,2.2,8*u,L,null,{rx:0,c:'rd-new'})+rect(x1+40*u,y0+r*u,8*u,2.2,L,null,{rx:0,c:'rd-new'})});
    if(i===5)q+='<g class="rd-new">'+Array.from({length:8},(_,n)=>rect(x1+(n*8+2)*u,y0,2*u,t,mix(L,30),null,{rx:0})).join('')+'</g>';
    q+=T(x0,y1-7,i>=4?'s: weights':'s: scores',{fs:12.5,w:700})+T(x1,y1-7,'mix: 64 results',{fs:12.5,w:700});
    for(let w=0;w<4;w++){const Y=y1+w*16*u;q+=rect(x0,Y,t,16*u-1,!w&&ss?mix(i>=4?G:K,26):mix(M,5),!w?K:LN,{rx:2,sw:!w?1.6:1})+rect(x1,Y,t,16*u-1,!w&&mm?mix(G,26):mix(M,5),!w?G:LN,{rx:2,sw:!w?1.6:1});if(w)q+=mid(x0+t/2,Y+8*u+4,'warp '+w,{fs:12,fill:M})+mid(x1+t/2,Y+8*u+4,'warp '+w,{fs:12,fill:M})}
    const own=(x,only)=>Array.from({length:8},(_,n)=>[1,9].filter(r=>!only||r===1).map(r=>rect(x+(n*8+2)*u,y1+r*u,2*u,Math.max(3,u),L,null,{rx:0})).join('')).join('');
    if(i===1||i===4)q+='<g class="rd-new">'+own(x0)+'</g>';if(i===5)q+='<g class="rd-new">'+own(x0)+own(x1)+'</g>';if(i===3)q+='<g class="rd-new">'+rect(x1,y1+u,t,Math.max(3,u),L,null,{rx:0})+'</g>';
    if(i===2)q+='<g class="rd-new">'+Array.from({length:32},(_,c)=>rect(x0+c*2*u,y1+u,2*u-1,5,[mix(L,40),L,mix(A,55),A][c%4],null,{rx:0})).join('')+'</g>';
    q+=T(x0-5,y1+13,'128',{a:'end',fs:11.5,fill:M})+T(x0-5,y1+16*u-2,'143',{a:'end',fs:11.5,fill:M});
    const [n,y2]=say(W,y1+t+10,NB[i],i===3?L:null);return CUW.svg(W,y2,q+n,NB[i])}
  const play=(k,n,f,label,ms)=>{const el=$('fa-dr-'+k),q=RD.anim({card:'fa-fig-'+k,ctl:'fa-ctl-'+k,n:n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||5200,label:label,list:'fa-sx-'+k});RD.onResize(()=>q.redraw())};
  play('a',6,sceneA,'Step of online softmax');play('b',6,sceneB,'Step of one turn',6400);

  // ---- section 6: times
  fig('fa-bars',W=>{const mx=Math.max(...Object.values(D.us)),X=v=>v/mx*(W-4);let q='',y=24;[['plain, four kernels',D.us.plain,L],['our flash, all tiles',D.us.all,A],['our flash',D.us.flash,A],["PyTorch's flash",D.us.torch,G]].forEach(([n,v,c])=>{q+=T(1,y+12,n,{fs:12.5,w:700,halo:1});y+=17;const w=X(v),s=num(Math.round(v))+' µs';q+=rect(1,y,w,22,mix(c,38),c,{rx:3})+(v>2500?T(X(272)+10,y+15.5,s,{fs:12.5,w:600}):T(w+8,y+15.5,s,{fs:12.5,w:600,halo:1}));y+=33});const x=1+X(272);q=line(x,18,x,y-8,G,{w:2,d:1})+q+T(1,12,'at least 272',{fs:12,fill:G,w:600});return CUW.svg(W,y-6,q,'Plain attention needs many times longer than the three kernels without a table')});

  // ---- section 7: tiles of a causal head
  const tl=$('fa-tiles'),sl=$('fa-ml');
  function drawT(){const b=+sl.value,W=RD.width(tl),s=Math.min(42,(W-70)/8),x0=(W-8*s-50)/2+50,y0=36;let q=hatch;$('fa-mlv').textContent=b;q+=mid(x0+4*s,13,'tiles of 64 keys',{fs:12.5,w:700});for(let k=0;k<8;k++)q+=mid(x0+(k+.5)*s,30,String(k*64),{fs:11.5,fill:M});
    for(let r=0;r<8;r++){q+=T(x0-6,y0+(r+.5)*s+4,String(r*64),{a:'end',fs:11.5,fill:r===b?I:M,w:r===b?700:400});for(let k=0;k<8;k++){const x=x0+k*s,y=y0+r*s,me=r===b,c=k<r?K:L;q+=k>r?rect(x+1,y+1,s-2,s-2,'none',me?M:LN,{rx:3,d:1}):rect(x+1,y+1,s-2,s-2,mix(c,me?60:16),me?c:LN,{rx:3,sw:me?2:1});if(k===r)q+='<path d="M'+r1(x+2)+' '+r1(y+2)+' L'+r1(x+s-2)+' '+r1(y+2)+' L'+r1(x+s-2)+' '+r1(y+s-2)+' Z" fill="url(#fa-ht)"/>'}}
    const u=7-b,[n,y2]=say(W,y0+8*s+10,'Queries '+b*64+' to '+(b*64+63)+': '+(b+1)+(b?' turns':' turn')+', '+(u?u+(u>1?' tiles':' tile')+' left out':'nothing left out'));tl.innerHTML=CUW.svg(W,y2,q+n,'Thread block '+b+' needs '+(b+1)+' of 8 tiles')}
  sl.addEventListener('input',drawT);stat.push(drawT);

  // ---- section 5: one score of lane 5 through both products
  fig('fa-one-d',W=>{const c=Math.min(10.5,(W-96)/32),x0=34,gp=(W-x0-4-32*c)/2;let q='',y=0;
    const cell=(x,y,r,k,f)=>rect(x+k*c,y+r*c,c,c,f||L,'var(--card)',{rx:1,sw:.6});
    const box=(x,y,w,h,col,t,n,cs,own,hot)=>{q+=rect(x,y,w*c,h*c,mix(col,12),col,{rx:2});own.forEach(([r,k])=>q+=cell(x,y,r,k,hot&&hot[0]===r&&hot[1]===k?I:null));CUW.wrap(t,w*c+gp*.8,12.5).forEach((s,i,a)=>q+=T(x,y-19-(a.length-1-i)*15,s,{fs:12.5,w:700}));cs.forEach(([k,s])=>q+=mid(x+(k+1)*c,y-5,s,{fs:11,fill:M}));n.forEach((s,i)=>q+=T(x+(s==='s[0]'?2*c:0),y+h*c+15+i*15,s,{fs:12,fill:I}))};
    const rows=(x,y,l)=>l.forEach(([r,s])=>q+=T(x-4,y+(r+.5)*c+4,s,{fs:11,fill:M,a:'end'}));
    const A4=[1,9].flatMap(r=>[2,3,10,11].map(k=>[r,k])),B4=[2,3,10,11].map(r=>[r,1]),C4=[1,9].flatMap(r=>[2,3].map(k=>[r,k])),x1=x0+16*c+gp,x2=x1+8*c+gp,op=(yy)=>{q+=mid(x1-gp/2-(gp<26?0:4),yy,'@',{fs:14,w:700})+mid(x2-gp/2-(gp<26?0:4),yy,'=',{fs:14,w:700})};
    q+=T(1,14,'step 2, first product (left)',{fs:13,w:700,fill:K});y=70;const H=16*c;
    box(x0,y,16,16,A,'16 queries',['a[0]'],[[2,'2, 3'],[10,'10, 11']],A4);rows(x0,y,[[1,'129'],[9,'137']]);
    box(x1,y,8,16,A,'8 keys',['left'],[[1,'65']],B4);box(x2,y,8,16,K,'scores',['s[0]'],[[2,'66, 67']],C4,[1,2]);op(y+H/2);
    const yb=y+H+40;q+=T(x0+3.6*c,yb,'exp in place; right gives the other half',{fs:12.5,w:600});
    const y2=yb+64;q+=T(1,yb+27,'step 6, second product',{fs:13,w:700,fill:K});
    box(x0,y2+8,16,16,G,'weights',['w: s[0] | s[1]'],[[2,'66, 67'],[10,'74, 75']],A4,[1,2]);rows(x0,y2+8,[[1,'129'],[9,'137']]);q+=line(x0+8*c,y2+8,x0+8*c,y2+8+H,K,{w:1.6,d:1});
    box(x1,y2+8,8,16,O,'16 values',['y[0], y[1]'],[[1,'1']],B4);box(x2,y2+8,8,16,G,'results',['mix[0]'],[[2,'2, 3']],C4);op(y2+8+H/2);
    q+='<path d="M'+r1(x2+2*c)+' '+r1(y+1.5*c)+' L'+r1(x2+.9*c)+' '+r1(y+1.5*c)+' L'+r1(x2+.9*c)+' '+r1(yb-18)+' L'+r1(x0+2.5*c)+' '+r1(yb-18)+' L'+r1(x0+2.5*c)+' '+r1(yb+8)+' m-4 -6 l4 6 l4 -6" fill="none" stroke="'+I+'" stroke-width="1.6"/>';
    return CUW.svg(W,y2+8+H+22,q,'Lane 5 gets scores of queries 129 and 137 with keys 66, 67, 74 and 75, and the second product needs just these from it')});

  // ---- section 8: two orders of eight thread blocks on four places
  fig('fa-order',W=>{const X=v=>30+v/7*(W-34);let q=hatch,y=2;
    const run=J=>{const f=[0,0,0,0],o=[];J.forEach(([h,n])=>{const k=f.indexOf(Math.min(...f));o.push([k,f[k],n,h]);f[k]+=n});return [o,f]};
    [['short ones first, head after head',[1,2,3,4].map(n=>[0,n]).concat([1,2,3,4].map(n=>[1,n]))],['longest first, over both heads',[4,4,3,3,2,2,1,1].map((n,i)=>[i%2,n])]].forEach(([t,J])=>{const [o,f]=run(J),e=Math.max(...f);q+=T(1,y+12,t+': '+e+' turns',{fs:12.5,w:700});y+=20;f.forEach((v,k)=>{if(v<e)q+=rect(X(v),y+k*23,X(e)-X(v)-1,20,'url(#fa-ht)',LN,{rx:3})});o.forEach(([k,s,n,h])=>{const c=h?K:A;q+=rect(X(s),y+k*23,X(s+n)-X(s)-1,20,mix(c,40),c,{rx:3})+mid((X(s)+X(s+n))/2,y+k*23+14.5,String(n),{fs:12.5,w:700})});[0,1,2,3].forEach(k=>q+=T(1,y+k*23+14.5,String(k+1),{fs:12,fill:M}));y+=4*23+12});return CUW.svg(W,y-8,q,'Eight thread blocks on four places: 7 turns in the old order, 5 with the longest first')});

  // ---- section 8: what the warps wait for
  fig('fa-waits',W=>{let q='',y=2;[['our flash','flash'],['our flash_wide','wide'],['flash_wide, longest first','long'],["PyTorch's flash",'torch']].forEach(([n,k])=>{const [a,b]=D.waits[k],X=v=>v/100*(W-2);q+=T(1,y+12,n,{fs:12.5,w:700});y+=17;q+=rect(1,y,W-2,30,mix(M,12),LN,{rx:3})+rect(1,y,X(a),30,mix(L,55),L,{rx:3})+rect(1+X(a),y,X(b),30,mix(G,45),G,{rx:3});if(a>8)q+=mid(1+X(a)/2,y+20,Math.round(a)+' %',{fs:12.5,w:700});if(b>8)q+=mid(1+X(a)+X(b)/2,y+20,Math.round(b)+' %',{fs:12.5,w:700});y+=44});return CUW.svg(W,y-10,q,'Our warps wait for dealing, those of PyTorch for busy units')});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
