// The figures of lesson 15, 2D: the course's shared drawings (CUW) and 50_js_tc_data.js (TCD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.TCD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=TCD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('tc-strip').innerHTML=CUW.strip({lesson:15});$('tc-place').textContent=CUW.place(15);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+(o.k!==undefined?' data-ln="'+o.k+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+((o&&o.w)||1)+'"'+(o&&o.d?' stroke-dasharray="5 4"':'')+'/>';
  const mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o)),arr=(x1,y1,x2,y2,c)=>'<g class="rd-new">'+CUW.arrow(x1,y1,x2,y2,{c:c,w:2})+'</g>';
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const lines=(x,y,W,s,o)=>{const t=CUW.wrap(s,W,(o&&o.fs)||12.5);return [t.map((q,i)=>T(x,y+12+i*16,q,Object.assign({fs:12.5},o))).join(''),y+t.length*16+4]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // the share of a lane, as in section 2 (rows and columns that a lane must hold)
  const g=l=>Math.floor(l/4),p=l=>l%4*2,own={A:(r,k)=>r%8*4+Math.floor(k%8/2),B:(k,c)=>c*4+Math.floor(k%8/2),C:(r,c)=>r%8*4+Math.floor(c/2)};window.TCS={g,p,own};

  // ---- opening: 32 against 2,048 squares
  fig('tc-hero',W=>{const s=(W-2)/64;let q='',y=2,t;[t,y]=lines(1,y,W-4,'FFMA: one multiplication in each thread, 32',{w:700});q+=t;for(let i=0;i<32;i++)q+=rect(1+i*s,y,s-1,s-1,A,null,{rx:1});y+=s+12;[t,y]=lines(1,y,W-4,'HMMA.16816: 2,048',{w:700});q+=t;for(let r=0;r<32;r++)for(let i=0;i<64;i++)q+=rect(1+i*s,y+r*s,s-1,s-1,G,null,{rx:1});return CUW.svg(W,y+32*s+4,q,'32 small squares above, 2,048 below')});

  // ---- section 1: the small team
  const SA=[[3,1,4,2],[5,9,7,6],[8,0,10,11],[12,13,15,14]],SB=[[1,6],[2,5],[3,8],[4,7]],SC=SA.map(r=>[0,1].map(c=>r.reduce((s,a,k)=>s+a*SB[k][c],0)));window.TCX={SA,SB,SC};
  fig('tc-small',W=>{const s=Math.min(46,(W-40)/6.4),gap=s*.4,x0=(W-(6*s+gap))/2,xc=x0+4*s+gap,yb=20,ya=yb+4*s+gap,C4=[A,K,O,L],me=3;let q='';const cell=(x,y,v,t)=>rect(x+1.5,y+1.5,s-3,s-3,mix(C4[t],t===me?46:24),t===me?I:C4[t],{rx:4,sw:t===me?2.4:1})+mid(x+s/2,y+s/2+5,String(v),{fs:14,w:t===me?700:400});
    q+=mid(x0+2*s,ya-8,'A',{fs:14,w:700})+mid(xc+s,14,'B',{fs:14,w:700})+mid(xc+s,ya+4*s+16,'C',{fs:14,w:700});
    SA.forEach((r,i)=>r.forEach((v,k)=>q+=cell(x0+k*s,ya+i*s,v,i%2*2+k%2)));SB.forEach((r,k)=>r.forEach((v,c)=>q+=cell(xc+c*s,yb+k*s,v,c*2+k%2)));SC.forEach((r,i)=>r.forEach((v,c)=>q+=cell(xc+c*s,ya+i*s,v,i%2*2+c)));
    let y=ya+4*s+26,x=x0;C4.forEach((c,t)=>{const w=(6*s+gap)/2,X=x0+t%2*w,Y=y+(t>>1)*20;q+=rect(X,Y,13,13,mix(c,t===me?46:24),t===me?I:c,{rx:3,sw:t===me?2:1})+T(X+19,Y+11,'thread '+t,{fs:12.5,w:t===me?700:400})});return CUW.svg(W,y+42,q,'A 4 by 4, B 4 by 2, C 4 by 2, coloured by the thread that holds each number')});

  // ---- section 2: the real one, pick a lane
  const real=$('tc-real'),sl=$('tc-ln');
  function drawReal(){const l=+sl.value,W=RD.width(real),s=Math.min(19,(W-26)/25),gap=s*.9,x0=(W-(24*s+gap)-20)/2+20,xc=x0+16*s+gap,yb=22,ya=yb+16*s+gap,gg=g(l),pp=p(l);let q='';$('tc-lnv').textContent=l;
    const grid=(x,y,R,N,f,c)=>{let u='';for(let r=0;r<R;r++)for(let k=0;k<N;k++){const o=f(r,k),on=o===l;u+=rect(x+k*s+.5,y+r*s+.5,s-1,s-1,on?mix(c,80):mix(c,Math.floor(o/4)%2?13:6),on?c:LN,{rx:2,k:o})}return u};
    q+=grid(x0,ya,16,16,own.A,A)+grid(xc,yb,16,8,own.B,O)+grid(xc,ya,16,8,own.C,G);
    q+=T(x0,ya-s*.35-3,'A, 16 × 16',{fs:13,w:700})+T(xc,12,'B, 16 × 8',{fs:13,w:700})+T(xc,ya+16*s+15,'C, 16 × 8',{fs:13,w:700});
    [gg,gg+8].forEach(r=>q+=T(x0-4,ya+(r+.5)*s+4,String(r),{a:'end',fs:11.5,w:700}));
    let y=ya+16*s+24,t;const P=[pp,pp+1,pp+8,pp+9];[['A',A,'rows '+gg+' and '+(gg+8)+', columns '+P.slice(0,3).join(', ')+' and '+P[3]],['B',O,'column '+gg+', rows '+P.slice(0,3).join(', ')+' and '+P[3]],['C',G,'rows '+gg+' and '+(gg+8)+', columns '+pp+' and '+(pp+1)]].forEach(([n,c,u])=>{q+=rect(1,y+1,13,13,mix(c,80),c,{rx:3});[t,y]=lines(20,y,W-24,n+': '+u);q+=t;y+=3});
    real.innerHTML=CUW.svg(W,y+2,q,'Lane '+l+' holds 8 numbers of A, 4 of B and 4 of C')}
  sl.addEventListener('input',drawReal);real.addEventListener('click',e=>{const k=e.target.dataset&&e.target.dataset.ln;if(k!==undefined){sl.value=k;drawReal()}});stat.push(drawReal);

  // ---- section 4: ldmatrix
  const NA=['8 × 8 numbers of 16 bits in shared memory','8 lanes, 8 addresses: lane 5 names row 5','lane 5 named row 5 and gets columns 2 and 3 of row 1','lane 5 has its 8 numbers of A: a[0] to a[3]'];
  function sceneA(W,i){let q='',y=4,top='';
    if(i<3){const s=Math.min(30,(W-148)/8),x0=1,x1=x0+8*s+ (W-8*s-2>150?46:30);q+=T(x0,y+10,'a quarter of A',{fs:12.5,w:700})+(i?T(x1,y+10,i===1?'names':'gets',{fs:12.5,w:700}):'');y+=18;
      for(let r=0;r<8;r++)for(let k=0;k<8;k++){const o=own.A(r,k),five=i===2&&o===5,c=r%2?O:A,on=i===1&&r===5;q+=rect(x0+k*s+1,y+r*s+1,s-2,s-2,five?L:i===2&&r<2?mix(c,34):on?mix(L,40):mix(M,9),five||on?L:i===2&&r<2?c:LN,{rx:3,sw:five||on?2:1,c:five||on?'rd-new':''});if(i===2&&r<2&&k%2===0)top+=mid(x0+(k+1)*s,y+(r+.5)*s+4.5,String(o),{fs:12.5,w:700,fill:five?'var(--card)':I})}
      q+=top;if(i)for(let l=0;l<8;l++){const me=l===5;q+=rect(x1,y+l*s+1,W-x1-2,s-2,mix(me?L:M,me?40:9),me?L:LN,{rx:4,sw:me?2:1})+T(x1+6,y+(l+.5)*s+4.5,(W-x1>120?'lane ':'')+l+(i===1?': row '+l:': row '+g(l)+(W-x1>190?', columns ':', ')+p(l)+(W-x1>190?' and ':' ')+(p(l)+1)),{fs:12.5,w:me?700:400});if(i===1)q+=line(x1-3,y+(l+.5)*s,x0+8*s+3,y+(l+.5)*s,me?L:M,{w:me?2.4:1})}
      y+=8*s+8;if(i===2){const [t,y2]=lines(1,y,W-4,'The numbers in rows 0 and 1 are the lanes that get them.',{fill:M});q+=t;y=y2+4}}
    else{const s=Math.min(18,(W-120)/16),x0=(W-16*s)/2;y+=16;q+=mid(x0+4*s,y-5,'columns 0 to 7',{fs:12})+(s>12?mid(x0+12*s,y-5,'8 to 15',{fs:12}):'');for(let r=0;r<16;r++)for(let k=0;k<16;k++){const o=own.A(r,k),five=o===5;q+=rect(x0+k*s+.5,y+r*s+.5,s-1,s-1,five?L:mix(M,((r>>3)+(k>>3))%2?16:7),five?L:LN,{rx:2,c:five?'rd-new':''})}
      [[0,0,'0 to 7','a[0]'],[1,0,'8 to 15','a[1]'],[0,1,'16 to 23','a[2]'],[1,1,'24 to 31','a[3]']].forEach(([r,k,n,a])=>{const X=k?x0+16*s+5:x0-5,o={a:k?'start':'end',fs:12};q+=T(X,y+(r*8+3)*s,'lanes',o)+T(X,y+(r*8+3)*s+15,n,o)+T(X,y+(r*8+3)*s+30,a,Object.assign({w:700,fill:L},o))});y+=16*s+10}
    const [n,y2]=say(W,y,NA[i],i>1?L:null);return CUW.svg(W,y2,q+n,NA[i])}

  // ---- section 5: one turn of the loop
  const NB=['orange: thread 5 fetches 32 numbers, not those of its own result','both tiles are full','4 calls: rows 0 to 63 of a, dealt to the lanes of warp 0. Row 1 goes to the lanes 4 to 7','4 calls: columns 0 to 63 of b, dealt to the same warp. Column 2 goes to the lanes 8 to 11','32 instructions, one for each patch. The first adds 16 products to our result','next turn: columns and rows 16 to 31. After 256 turns our result is complete'];
  function sceneB(W,i){const u=Math.min(1.9,(W-90)/150),th=16*u,x0=(W-(144*u+14))/2,xc=x0+th+14,yb=36,yc=yb+th+34,S=128*u;let q='';const full=i>0;
    q+=T(x0,yc-8,'a',{fs:14,w:700})+T(xc,14,'b: 16 × 128',{fs:12.5,w:700})+rect(x0,yc,th,S,mix(A,full?20:5),A,{rx:2,d:!full})+rect(xc,yb,S,th,mix(O,full?20:5),O,{rx:2,d:!full});
    const w=64*u;for(let k=0;k<4;k++){const X=xc+k%2*w,Y=yc+(k>>1)*w,me=!k;q+=rect(X,Y,w,w,me?mix(G,8):mix(M,4),me?G:LN,{rx:2,sw:me?2:1});if(k||i<4)q+=mid(X+w/2,Y+w/2+4,'warp '+k,{fs:12.5,w:me?700:400,fill:me?I:M})}
    if(i>=4)for(let m=0;m<4;m++)for(let n=0;n<8;n++)q+=rect(xc+n*8*u+1,yc+m*16*u+1,8*u-2,16*u-2,mix(G,i===4?(m+n?34:70):24),G,{rx:1,c:i===4?'rd-new':''});
    if(i===2||i===4)q+=rect(x0,yc,th,w,mix(A,62),A,{rx:2,sw:2,c:'rd-new'});if(i===3||i===4)q+=rect(xc,yb,w,th,mix(O,62),O,{rx:2,sw:2,c:'rd-new'});
    if(i===0){[2,66].forEach(r=>q+=rect(x0+8*u,yc+r*u,8*u,4,L,null,{rx:0,c:'rd-new'}));[0,8].forEach(r=>q+=rect(xc+40*u,yb+r*u,8*u,4,L,null,{rx:0,c:'rd-new'}))}
    // our result, C row 1, column 2, and what it needs: row 1 of a, column 2 of b
    q+=rect(x0,yc+u-1,th,2.5,G,null,{rx:0})+rect(xc+2*u-1,yb,2.5,th,G,null,{rx:0})+rect(xc+2*u-2,yc+u-2,6,6,G,I,{rx:1})+T(xc+4,yb-6,'column 2',{fs:11.5,fill:G,w:600})+T(xc+12,yc+S*0+15,'our result',{fs:12,w:700,fill:I,halo:1})+T(x0-4,yc+u+5,'row 1',{fs:11.5,fill:G,w:600,a:'end'});
    q+=T(xc,yc+S+15,'128 × 128 results',{fs:12.5,w:700});const [n,y2]=say(W,yc+S+26,NB[i],i===4?G:null);return CUW.svg(W,y2,q+n,NB[i])}
  const play=(k,n,f,label,ms)=>{const el=$('tc-dr-'+k),q=RD.anim({card:'tc-fig-'+k,ctl:'tc-ctl-'+k,n:n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||5200,label:label,list:'tc-sx-'+k});RD.onResize(()=>q.redraw())};
  play('a',4,sceneA,'Step of ldmatrix');play('b',6,sceneB,'Step of one turn',5600);

  // ---- section 6
  fig('tc-bars',W=>{const mx=3000,X=v=>v/mx*(W-4);let q='',y=2,t;const y0=36;y=y0;[['lesson 14, ours, ordinary units',2922,M],['lesson 14, cuBLAS, ordinary units',2087,M],['tensor cores, one number per read',D.us.one,A],['matmul_tensor',D.us.ldm,A],['matmul_early',D.us.early,A],['cuBLAS, tensor cores',D.us.blas,G]].forEach(([n,v,c])=>{q+=T(1,y+12,n,{fs:12.5,w:700,halo:1});y+=17;const w=X(v),s=num(Math.round(v))+' µs';q+=rect(1,y,w,22,mix(c,38),c,{rx:3})+(v>2000?T(8,y+15.5,s,{fs:12.5,w:600}):T(w+8,y+15.5,s,{fs:12.5,w:600,halo:1}));y+=33});
    const l=[[535,G,'535'],[1136,B,'1,136']];const back=l.map(([v,c])=>line(1+X(v),y0-6,1+X(v),y-6,c,{w:2,d:1})).join('');q=back+q;q+=T(1+X(535),12,'at least 535: tensor cores',{fs:12,fill:G,w:600,a:X(535)>90?'middle':'start'}).replace(/x="[\d.]+"/,m=>X(535)<90?'x="1"':m)+T(1+X(1136),28,'at least 1,136: ordinary units',{fs:12,fill:B,w:600});return CUW.svg(W,y-4,q,'All kernels beside the least times 535 and 1,136 microseconds')});
  fig('tc-idle',W=>{const mx=Math.max(...Object.values(D.all));let q='',y=2;[['matmul_tensor','ldm'],['matmul_early','early'],['cuBLAS','blas']].forEach(([n,k])=>{q+=T(1,y+12,n,{fs:12.5,w:700});y+=17;const w=D.act[k]/mx*(W-4),a=D.all[k]/mx*(W-4);q+=rect(1,y,a,26,'none',M,{rx:3,d:1})+rect(1,y,w,26,mix(K,40),K,{rx:3})+T(8,y+17.5,'work: '+D.act[k].toFixed(2),{fs:12.5,w:600})+(a+44<W?T(a+7,y+17.5,D.all[k].toFixed(2),{fs:12.5}):T(a-5,y+17.5,D.all[k].toFixed(2),{fs:12.5,a:'end'}));y+=37});return CUW.svg(W,y-6,q,'An average SM has work for a part of the launch')});

  // ---- section 7: the sum that stops
  fig('tc-stuck',W=>{const H=230,l=52,r=12,t=10,b=36,x=v=>l+v/3072*(W-l-r),y=v=>t+(1-v/49152)*(H-t-b);let q='';[0,16384,32768,49152].forEach(v=>q+=line(l,y(v),W-r,y(v),LN)+T(l-5,y(v)+4,num(v),{a:'end',fs:11.5,fill:M}));[0,2048,3072].forEach((v,i)=>q+=T(x(v),H-b+16,num(v),{fs:12,a:['start','middle','end'][i]}));q+=mid((l+W-r)/2,H-3,'products added',{fs:12.5});
    q+='<polyline fill="none" stroke="'+G+'" stroke-width="3" points="'+r1(x(0))+','+r1(y(0))+' '+r1(x(3072))+','+r1(y(49152))+'"/><polyline fill="none" stroke="'+B+'" stroke-width="3" stroke-dasharray="7 4" points="'+r1(x(0))+','+r1(y(0))+' '+r1(x(2048))+','+r1(y(32768))+' '+r1(x(3072))+','+r1(y(32768))+'"/>';q+=T(x(2500)-8,y(43500),'float32',{fs:12.5,w:700,fill:G,a:'end'})+T(x(3072),y(32768)+18,'float16',{fs:12.5,w:700,fill:B,a:'end'});return CUW.svg(W,H,q,'The sum in float16 stops at 32,768, the one in float32 reaches 49,152')});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
