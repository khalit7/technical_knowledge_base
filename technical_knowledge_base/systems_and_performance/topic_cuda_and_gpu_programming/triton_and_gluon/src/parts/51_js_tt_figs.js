// The figures of lesson 18, 2D: the course's shared drawings (CUW) and 50_js_tt_data.js (TTD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.TTD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=TTD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',P='var(--c5)',M='var(--mute)',LN='var(--line)',B='var(--bad)',G='var(--good)',I='var(--ink)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('tt-strip').innerHTML=CUW.strip({lesson:18});$('tt-place').textContent=CUW.place(18);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>'<g'+(o&&o.c?' class="'+o.c+'"':'')+'>'+CUW.arrow(x1,y1,x2,y2,{c:c,w:(o&&o.w)||2.2})+'</g>',mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o));
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},US=v=>(v>=100?num(Math.round(v)):v.toFixed(1))+' µs',mi=v=>String(v).replace('-','−');
  const key=(W,y,L0)=>{let q='';L0.forEach(([c,n,d])=>{q+=rect(2,y,14,12,d?'none':mix(c,34),c,{rx:2,d:d});CUW.wrap(n,W-28,12.5).forEach(t=>{q+=T(23,y+11,t,{fs:12.5});y+=17});y+=2});return [q,y]};

  // ---- who writes what
  fig('tt-hero',W=>{const c=Math.min(110,(W-150)/2),x1=Math.min(W-2*c-6,200),x2=x1+c+6,h=27;let q=mid(x1+c/2,13,'CUDA C++',{fs:12.5,w:700})+mid(x2+c/2-2,13,'Triton',{fs:12.5,w:700}),y=22;
    [['the calculation',1],['which rows it takes',1],['threads and warps',0],['who reads what',0],['shuffles',0],['barriers',0],['shared memory',0]].forEach(([n,you])=>{q+=T(1,y+17,n,{fs:12.5,w:you?700:0})+rect(x1,y,c-2,h-4,mix(L,30),L,{rx:4})+mid(x1+c/2-1,y+16,'you',{fs:12.5})+rect(x2,y,c-2,h-4,mix(you?L:G,you?30:20),you?L:G,{rx:4})+mid(x2+c/2-1,y+16,you?'you':'compiler',{fs:12.5});y+=h});
    return CUW.svg(W,y+2,q,'In CUDA C++ you write everything; in Triton the calculation and the tile, and the compiler writes threads, reads, shuffles, barriers and shared memory')});

  // ---- 1,000 numbers in four tiles
  fig('tt-four',W=>{let q='',y=2;const w=W-3;for(let p=0;p<4;p++){const n=p<3?256:232;q+=T(1,y+12,'program '+p+': places '+num(p*256)+' to '+num(p*256+255),{fs:12.5,w:700});y+=18;q+=rect(1,y,w*n/256,24,mix(A,p%2?34:20),A,{rx:3})+mid(1+w*n/512,y+16.5,n+' numbers',{fs:12.5});if(n<256)q+=rect(1+w*n/256+2,y,w*24/256-3,24,'none',M,{rx:3,d:1});y+=34}
    return CUW.svg(W,y-4,q,'Four programs with 256 places each; the last has 232 numbers and 24 empty places')});

  // ---- animation: program 1 of 3
  const X=[1.5,-2,3,.5,-4,5,2.5,-1,6,-3.5],S=[{k:0,note:'pid = 1: this is program 1'},{k:1,note:'tl.arange(0, 4): 0, 1, 2, 3'},{k:2,note:'i = 1 × 4 + (0, 1, 2, 3) = 4, 5, 6, 7'},{k:3,note:'load: four places of x are read'},{k:4,note:'v * v: all four at once'},{k:5,note:'store: four places of y are written'}];
  function scene(W,s){const n=12,cw=(W-6)/n,ch=28;const row=(y,V,name,on,c)=>{let q=T(2,y+12,name,{fs:12.5,w:700});for(let i=0;i<n;i++){const h=on&&i>=4&&i<8,in_=i<10,v=in_?V[i]:'';q+=rect(3+i*cw+.8,y+19,cw-1.6,ch,in_?mix(h?c:M,h?40:6):'none',h?c:LN,{rx:3,sw:h?2:1,d:!in_,c:h?'rd-new':''})+(v===''||v===undefined?'':mid(3+(i+.5)*cw,y+37.5,mi(v),{fs:Math.min(12,cw*.42)<11?11:12,w:h?700:0}))+mid(3+(i+.5)*cw,y+60,i,{fs:11,fill:M})}return q};
    let q=row(2,X,'x in device memory',s.k>=3,A);const y1=98,al=cw>=40,bw=al?cw:Math.min(58,(W-96)/4),x0=al?3+4*cw:W-4*bw-8,lines=[['0 to 3',[0,1,2,3],1],['i',[4,5,6,7],2],['v',X.slice(4,8),3],['v * v',X.slice(4,8).map(v=>v*v),4]],hh=34+lines.length*32;
    q+=rect(1,y1,W-2,hh,mix(G,6),G,{rx:10})+T(10,y1+19,'program 1: pid = 1',{fs:12.5,w:700});
    lines.forEach(([nm,V,k],r)=>{const y=y1+30+r*32;q+=T(10,y+18,nm,{fs:12.5,w:s.k===k?700:0,fill:s.k>=k?I:M});V.forEach((v,j)=>{q+=rect(x0+j*bw+1.5,y,bw-3,26,s.k>=k?mix(k<3?L:K,s.k===k?40:14):'none',s.k>=k?(k<3?L:K):LN,{rx:4,d:s.k<k,c:s.k===k?'rd-new':''})+(s.k>=k?mid(x0+(j+.5)*bw,y+17.5,mi(v),{fs:12.5,w:s.k===k?700:0}):'')})});
    const y2=y1+hh+28,cx=3+6*cw;if(s.k===3)q+=arr(cx,68,cx,y1-3,A,{c:'rd-new',w:3});if(s.k===5)q+=arr(cx,y1+hh+2,cx,y2+14,K,{c:'rd-new',w:3});
    const Y=X.map((v,i)=>s.k>=5&&i>=4&&i<8?v*v:'');q+=row(y2,Y,'y in device memory',s.k>=5,K);const [t,y]=say(W,y2+72,s.note);return CUW.svg(W,y,q+t,s.note)}
  {const el=$('tt-dr-a'),q=RD.anim({card:'tt-fig-a',ctl:'tt-ctl-a',n:S.length,draw:i=>{el.innerHTML=scene(RD.width(el),S[i])},ms:5000,label:'Step of program 1',list:'tt-sx-a'});RD.onResize(()=>q.redraw())}

  // ---- the end that is not full
  fig('tt-end-fig',W=>{const cw=(W-6)/6,ch=30;let q='',y=2;[['with the mask',1],['without the mask',0]].forEach(([n,m])=>{q+=T(1,y+12,n,{fs:13,w:700});y+=20;q+=T(1,y+12,'program 2’s tile',{fs:12.5});q+='<path d="M'+r1(3+2*cw)+' '+(y+18)+'v-5H'+r1(3+6*cw)+'v5" fill="none" stroke="'+(m?G:B)+'" stroke-width="2"/>';y+=20;
      for(let i=6;i<12;i++){const own=i<10,t=i>=8,x=3+(i-6)*cw,hit=t&&(own||!m),c=!own&&!m?B:t&&own?G:M,v=[6.25,1,36,12.25,m?7:0,m?7:0][i-6];q+=rect(x+1,y,cw-2,ch,mix(c,hit?32:6),hit?c:LN,{rx:4,sw:hit?2:1})+mid(x+cw/2,y+19.5,v,{fs:12.5,w:hit?700:0})+mid(x+cw/2,y+ch+14,i,{fs:11.5,fill:M})}y+=ch+34});
      const [k,y3]=key(W,y-6,[[G,'written by program 2, ours'],[B,'written over somebody else’s 7']]);return CUW.svg(W,y3,q+k,'With the mask program 2 writes places 8 and 9; without it also 10 and 11, which belong to somebody else')});

  // ---- rows for each program: start and bytes
  fig('tt-rows',W=>{const Q=[1,2,4,8,64],max=1000;let q='',y=2;Q.forEach(r=>{const st=2097152/r/2180,ms=D.big[r];q+=T(1,y+12,r+(r===1?' row: ':' rows: ')+US(ms)+' measured',{fs:12.5,w:700});y+=18;[[st,O],[632,A]].forEach(([v,c])=>{q+=rect(1,y,v/max*(W-3),11,mix(c,v>=Math.max(st,632)?50:20),c,{rx:2});y+=13});const x=1+ms/max*(W-3);q+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+(y-28)+'" y2="'+y+'" stroke="'+I+'" stroke-width="2.4"/>';y+=10});
    const [k,y2]=key(W,y,[[O,'start the thread blocks, by hand'],[A,'move the bytes, by hand']]);q+=k+'<line x1="9" x2="9" y1="'+y2+'" y2="'+(y2+13)+'" stroke="'+I+'" stroke-width="2.4"/>'+T(23,y2+11,'measured',{fs:12.5});return CUW.svg(W,y2+18,q,'With one row for each program the start of 962 µs is longest, from two rows on the 632 µs of the bytes')});
  fig('tt-two',W=>{const n=16,s=Math.min(17,(W-12)/n),w=n*s+10;let q=T(1,13,'1 row: 8 rows are 8 thread blocks',{fs:12.5,w:700}),y=20;for(let r=0;r<8;r++){q+=rect(1,y,w,s+4,'none',O,{rx:3});for(let c=0;c<n;c++)q+=rect(6+c*s+.7,y+2.7,s-1.4,s-1.4,mix(A,r%2?34:20),'none',{rx:2});y+=s+7}y+=12;q+=T(1,y+11,'8 rows: one thread block',{fs:12.5,w:700});y+=18;q+=rect(1,y,w,8*s+4,'none',O,{rx:4,sw:2});for(let r=0;r<8;r++)for(let c=0;c<n;c++)q+=rect(6+c*s+.7,y+2.7+r*s,s-1.4,s-1.4,mix(A,r%2?34:20),'none',{rx:2});return CUW.svg(W,y+8*s+8,q,'Eight rows as eight programs, or as one program with a tile of eight rows')});

  // ---- the matmul: A left, B on top, result; program (1, 2), step 3 of 8
  fig('tt-mm',W=>{const s=Math.min(22,(W-24)/25),xB=8*s+14,yA=8*s+52,bx=(x,y,R,C,on,c)=>{let q='';for(let i=0;i<R;i++)for(let j=0;j<C;j++){const v=on(i,j);q+=rect(x+j*s+.5,y+i*s+.5,s-1,s-1,mix(v?c:M,v===2?70:v?24:6),v?c:LN,{rx:1.5,sw:v===2?1.8:1})}return q};
    let q=T(xB,12,'B: 256 x 1,024',{fs:12.5,w:700})+bx(xB,18,8,16,(i,j)=>j===2?(i===2?2:1):0,P)+T(1,yA-6,'A: 512 x 256',{fs:12.5,w:700})+bx(1,yA,8,8,(i,j)=>i===1?(j===2?2:1):0,A)+T(xB,yA-6,'result: 512 x 1,024',{fs:12.5,w:700})+bx(xB,yA,8,16,(i,j)=>i===1&&j===2?2:0,K);
    let y=yA+8*s+12;[[A,'ta: 64 rows x 32 of the inner size (dark: this time around)'],[P,'tb: 32 of the inner size x 64 columns'],[K,'acc: the 64 x 64 results of this program']].forEach(e=>{const [k,y2]=key(W,y,[e]);q+=k;y=y2});return CUW.svg(W,y,q,'Program (1, 2) makes tile (1, 2) of the result from row 1 of tiles of A and column 2 of tiles of B, piece by piece')});
  // ---- the bits of 0.7
  fig('tt-bits',W=>{const b='01100110011001100110011',n=23,s=(W-4)/n;let q=T(1,12,'float32: 0.6999999881',{fs:12.5,w:700}),y=18;const row=(k)=>{for(let i=0;i<n;i++){const on=i<k;q+=rect(2+i*s+.6,y,s-1.2,26,on?mix(i<10?G:A,28):'none',on?(i<10?G:A):B,{rx:2,d:!on})+(on?mid(2+(i+.5)*s,y+17.5,b[i],{fs:11.5}):'')}y+=36};row(23);y+=6;q+=T(1,y+10,'TF32: 0.6997070312',{fs:12.5,w:700});y+=16;row(10);return CUW.svg(W,y,q,'0.7 has 23 bits behind the leading one in float32; TF32 keeps the first 10')});

  // ---- which warp has which scores
  fig('tt-warps',W=>{const C=[A,L,K,P],n=32,s=(W-4)/n;let q=T(1,12,'1 row, tile of 64: one row over two warps',{fs:12.5,w:700}),y=20;for(let c=0;c<n;c++)q+=rect(2+c*s+.4,y,s-.8,18,mix(C[c<16?0:1],40),'none',{rx:1});q+=mid(W/4,y+33,'warp 0',{fs:12.5})+mid(3*W/4,y+33,'warp 1',{fs:12.5});y+=44;const [t,y1]=say(W,y,'the two halves must meet: shared memory and a barrier',B);q+=t;y=y1+14;
    q+=T(1,y+12,'8 rows: two whole rows for each warp',{fs:12.5,w:700});y+=20;for(let r=0;r<8;r++){for(let c=0;c<n;c++)q+=rect(2+c*s+.4,y,s-.8,13,mix(C[r>>1],r%2?26:44),'none',{rx:1});if(r%2)q+=mid(W/2,y+1.5+2.5,'warp '+(r>>1),{fs:12,w:700});y+=14.5}y+=8;const [u,y2]=say(W,y,'each row stays in one warp: shuffles are enough',G);q+=u;return CUW.svg(W,y2,q,'One row of 64 scores is spread over two warps; with eight rows each of four warps has two whole rows')});

  // ---- one row on two warps: the path of the largest score (values of row 4 of softmax.py, from out/queue.txt)
  fig('tt-path',W=>{const [a,b]=D.path,m=+a>+b?a:b,w=(W-14)/2,X=[1,13+w],C=[A,L];let q='',y=2;const lab=(t)=>{q+=T(1,y+12,t,{fs:12.5,w:700});y+=18};
    lab('1 · each warp, 5 shuffles: its own largest');X.forEach((x,i)=>{q+=rect(x,y,w,28,mix(C[i],24),C[i])+mid(x+w/2,y+18.5,'warp '+i+': '+[a,b][i],{fs:12.5,w:700})});y+=28;X.forEach((x,i)=>{q+=arr(x+w/2,y+2,W/2+(i?32:-32),y+44,C[i])});y+=26;q+=T(1,y+14,'2 · write',{fs:12.5,w:700});y+=20;
    [a,b].forEach((v,i)=>{q+=rect(W/2-62+i*62,y,60,28,mix(C[i],30),C[i],{rx:3})+mid(W/2-32+i*62,y+18.5,v,{fs:12.5,w:700})});q+=T(1,y+12,'shared',{fs:12})+T(1,y+26,'memory',{fs:12});y+=38;{const [t,y1]=say(W,y,'3 · barrier: wait until both are there',M);q+=t;y=y1+12}
    lab('4 · each warp reads both back');const lw=(w-6)/4,row=V=>{X.forEach((x,i)=>{q+=rect(x,y,w,30,'none',C[i]);for(let k=0;k<4;k++){const v=V?V:[a,b][k%2],c=C[v===a?0:1];q+=rect(x+3+k*lw+1,y+3,lw-2,24,mix(c,32),c,{rx:3})+mid(x+3+(k+.5)*lw,y+19,v,{fs:Math.min(12,lw*.36)<11?11:12})}});y+=30;X.forEach((x,i)=>{for(let k=0;k<4;k++)q+=mid(x+3+(k+.5)*lw,y+13,k,{fs:11,fill:M})});y+=22};row();
    lab('5 · one shuffle with the neighbour lane');row(m);return CUW.svg(W,y+2,q,'Warp 0 finds '+a+', warp 1 finds '+b+'; both write to shared memory, wait, read both numbers into even and odd lanes, and one shuffle gives every lane '+m)});

  // ---- one slow number
  fig('tt-slow',W=>{const n=16,h=8,s=Math.min(30,(W-10)/n),need=i=>i===5?h:1;let q='',y=2;[['one tile of 16: 8 turns for all',16],['tiles of 4: only one tile waits',4]].forEach(([t,k])=>{q+=T(1,y+12,t,{fs:12.5,w:700});y+=18;for(let r=0;r<h;r++)for(let i=0;i<n;i++){const g=Math.floor(i/k),most=Math.floor(5/k)===g?h:1,x=2+i*s+(k<16?g*2:0);if(r<need(i))q+=rect(x+.7,y+r*12,s-1.4,10.5,mix(i===5?B:G,46),i===5?B:G,{rx:2});else if(r<most)q+=rect(x+.7,y+r*12,s-1.4,10.5,'none',M,{rx:2,d:1})}y+=h*12+16});q+=T(1,y+4,'downwards: turns of the loop',{fs:12.5,fill:M});return CUW.svg(W,y+10,q,'In one tile of 16 all numbers go through 8 turns; with tiles of 4 only the four numbers of one tile do')});

  // ---- the live box: the two entries by section 4's sums, the measured times from out/times.txt
  const NN=[2097152,2048],Q=[1,2,4,8,16,32,64],calc=(n,r)=>({p:n/r,start:n/r/2180,bytes:n*512/1.7e6,m:D[n===NN[0]?'big':'small'][r]});window.TTB={calc};
  const f=v=>v>=100?num(Math.round(v)):v>=.1?v.toFixed(1):'under 0.1',box=(a,b)=>'<div><div class="k">'+a+'</div><div class="v">'+b+'</div></div>';
  $('tt-n').innerHTML=NN.map((x,i)=>'<option value="'+i+'">'+num(x)+'</option>').join('');$('tt-q').innerHTML=Q.map((x,i)=>'<option value="'+i+'">'+x+'</option>').join('');
  function live(){const n=NN[+$('tt-n').value],r=Q[+$('tt-q').value],c=calc(n,r);$('tt-big').innerHTML=box('programs (thread blocks)',num(c.p))+box('start, by hand, µs',f(c.start))+box('bytes, by hand, µs',f(c.bytes))+box('measured, µs',f(c.m));
    $('tt-say').innerHTML=n===2048?'<b>The launch itself decides.</b> Both entries are around 1 µs or less, and a launch from Python takes several µs, whatever the tile.':c.start>c.bytes?'<b>Starting the thread blocks decides.</b> The bytes would allow '+f(c.bytes)+' µs. Give each program more rows.':'<b>The bytes decide.</b> '+f(c.bytes)+' of the '+f(c.m)+' µs are needed for them, '+Math.round(100*c.bytes/c.m)+' %. '+(r>=8?'More rows for each program bring nothing here.':'The start still takes '+f(c.start)+' µs beside them.')}
  ['tt-n','tt-q'].forEach(i=>$(i).addEventListener('change',live));stat.push(live);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
