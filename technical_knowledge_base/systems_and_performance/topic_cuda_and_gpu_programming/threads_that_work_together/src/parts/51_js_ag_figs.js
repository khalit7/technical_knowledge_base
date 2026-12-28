// The figures of lesson 4, 2D: the course's shared drawings (CUW) and 50_js_ag_data.js (AGD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.AGD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=AGD,A='var(--c1)',L='var(--c2)',K='var(--c3)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('ag-strip').innerHTML=CUW.strip({lesson:4});$('ag-place').textContent=CUW.place(4);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>'<g'+(o&&o.c?' class="'+o.c+'"':'')+'>'+CUW.arrow(x1,y1,x2,y2,{c:c,w:(o&&o.w)||2.2})+'</g>',mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o));
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the five sums and the right one
  fig('ag-hero',W=>{const R=D.starts.map((v,i)=>['start '+(i+1),v,B]).concat([['right',D.right,G]]),x0=62,xn=W-2,w=xn-x0-104;let b='';R.forEach(([n,v,c],k)=>{const y=4+k*30+(k===5?8:0);b+=T(2,y+15,n,{fs:13,w:k===5?700:0})+rect(x0,y+2,w,18,mix(c,6),LN,{rx:3})+rect(x0,y+2,Math.max(1.5,w*v/D.right),18,mix(c,60),c,{rx:v<100?0:3})+T(xn,y+15.5,v.toLocaleString('en-US',{minimumFractionDigits:2}),{a:'end',fs:13,w:700,fill:I})});return CUW.svg(W,192,b,'Five sums: '+D.starts.join(', ')+'. Right: '+D.right)});

  // ---- animation A: the lost addition
  const loss=[3,7,12,20],N4=['A','B','C','D'],q=null;
  const SA=[{sum:0,saw:[q,q,q,q],wr:[q,q,q,q],note:'sum = 0, four threads, each with its own loss'},{sum:0,saw:[0,q,q,q],wr:[q,q,q,q],go:[0,'r'],note:'A reads 0'},{sum:0,saw:[0,0,q,q],wr:[q,q,q,q],go:[1,'r'],note:'B reads 0, too'},{sum:3,saw:[0,0,q,q],wr:[3,q,q,q],go:[0,'w'],note:'A writes 0 + 3 = 3'},{sum:7,saw:[0,0,q,q],wr:[3,7,q,q],go:[1,'w'],lost:1,note:'B writes 0 + 7 = 7. The 3 is lost'},{sum:19,saw:[0,0,7,q],wr:[3,7,19,q],go:[2,'w'],lost:1,note:'C reads 7, writes 7 + 12 = 19'},{sum:39,saw:[0,0,7,19],wr:[3,7,19,39],go:[3,'w'],lost:1,end:1,note:'D reads 19, writes 39. Right: 42'}];
  function sceneA(W,s){const sw=Math.min(150,W*.4),cw=(W-2)/4,y1=112;let b=mid(W/2,14,'sum[0], one place in device memory',{fs:12.5,w:600})+rect(W/2-sw/2,22,sw,40,mix(s.end?B:L,18),s.end?B:L,{sw:1.8})+mid(W/2,48,String(s.sum),{fs:19,w:700});
    N4.forEach((n,i)=>{const x=1+i*cw,c=x+cw/2,on=s.go&&s.go[0]===i,lost=s.lost&&i===0;b+=rect(x+3,y1,cw-6,104,mix(on?L:A,on?22:8),on?L:A,{sw:on?2.2:1.1,rx:8})+mid(c,y1+19,'thread '+n,{fs:W<360?12:13,w:700})+mid(c,y1+39,'loss '+loss[i],{fs:12.5});
      b+=mid(c,y1+63,s.saw[i]===null?'':'read '+s.saw[i],{fs:12.5,fill:I})+mid(c,y1+85,s.wr[i]===null?'':'wrote '+s.wr[i],{fs:12.5,w:700,fill:lost?B:I})+(lost?'<path d="M'+r1(c-26)+' '+(y1+81)+'h52" stroke="'+B+'" stroke-width="2"/>':'');
      if(on){const r=s.go[1]==='r',tx=W/2+(c-W/2)*.28;b+=r?arr(tx,65,c,y1-3,A,{c:'rd-new'}):arr(c,y1-2,tx,66,s.note.includes('lost')?B:G,{c:'rd-new'})}});
    const [n,y]=say(W,y1+114,s.note,s.lost?B:null);return CUW.svg(W,y,b+n,s.note)}

  // ---- the queue
  fig('ag-places',W=>CUW.bars({width:W,bars:[{name:'1 place',us:r1(D.t.atomic),kind:'wrong'},{name:'2 places',us:r1(D.t.p2),kind:'calculate'},{name:'8 places',us:r1(D.t.p8),kind:'calculate'},{name:'1,048,576 places, one for each thread',us:r1(D.t.own),kind:'calculate'}]}));

  // ---- shared memory: two blocks
  const L4=i=>i*7%23*.25,row=(x,y,w,vals,c,o)=>{o=o||{};const cw=w/vals.length;return vals.map((v,i)=>{const on=o.lit===i;return rect(x+i*cw+1,y,cw-2,27,v===''?'none':mix(on?L:c,on?34:16),on?L:c,{sw:on?2.4:1.1,rx:3,d:o.dash&&o.dash(i),c:o.fresh&&o.fresh(i)?'rd-new':''})+mid(x+(i+.5)*cw,y+18,String(v),{fs:cw<30?11:12.5,w:on||o.bold?700:0,fill:o.ink?o.ink(i):I})}).join('')};
  fig('ag-smem',W=>{const n=6;let b='',y=2;[0,1].forEach(k=>{b+=rect(1,y,W-2,132,mix(K,7),K,{rx:10,sw:1.3})+T(11,y+20,'thread block '+k,{fs:13,w:700})+T(W-11,y+20,'its own s, 1,024 bytes',{a:'end',fs:12.5});const V=[...Array(n)].map((_,t)=>L4(k*256+t)),w=W-60,cw=w/n;
      b+=T(10,y+47,'t',{fs:12.5,w:700})+V.map((_,t)=>mid(36+(t+.5)*cw,y+47,String(t),{fs:12.5,w:t===5?700:0})).join('')+arr(36+5.5*cw,y+52,36+5.5*cw,y+66,L);b+=T(10,y+86,'s',{fs:12.5,w:700})+row(36,y+68,w,V,G,{lit:5})+T(W-20,y+86,'...',{fs:13});
      const s=CUW.wrap('thread 5: number '+k+' × 256 + 5 = '+(k*256+5)+', s[5] = '+V[5],W-20,12.5);b+=s.map((q,i)=>T(11,y+(s.length>1?110:116)+i*15,q,{fs:12.5,w:600})).join('');y+=142});return CUW.svg(W,y-6,b,'Two thread blocks, each with an array s of its own. s[5] is '+L4(5)+' in block 0 and '+L4(261)+' in block 1')});

  // ---- animation B: one round, without and with the barrier
  const X=[2,5,11,4,1,9,8,17],O=60,up=[2,5,11,4,O,O,O,O],SB=[{s:Array(8).fill(O),note:'every place holds an old 60'},{s:up,f:[0,1,2,3],note:'threads 0 to 3 have written; 4 to 7 have not'},{s:up,rd:[0,4],res:[62,'','',''],bad:1,note:'without a barrier: thread 0 reads the old 60. 2 + 60 = 62, wrong'},{s:up,bar:4,note:'with a barrier: threads 0 to 3 wait'},{s:X,f:[4,5,6,7],bar:8,note:'threads 4 to 7 have written and arrived: the barrier opens'},{s:X,res:[3,14,19,21],bar:9,note:'now reading is safe: 3, 14, 19, 21'}];
  function sceneB(W,s){const x0=1,w=W-2,cw=w/8,old=i=>s.s[i]===O;let b=T(1,13,'threads',{fs:12.5,w:600});for(let i=0;i<8;i++)b+=mid(x0+(i+.5)*cw,32,String(i),{fs:13,w:700});
    b+=T(1,54,'shared memory s',{fs:12.5,w:600})+row(x0,60,w,s.s,A,{lit:s.rd?s.rd[1]:undefined,dash:old,ink:i=>old(i)?M:I,fresh:i=>s.f&&s.f.includes(i)});
    // the barrier, and who stands at it
    const yb=112,n=s.bar||0;if(n){const open=n>=8;b+='<path d="M1 '+yb+'H'+(W-1)+'" stroke="'+(open?G:B)+'" stroke-width="4"'+(open?' stroke-dasharray="2 9"':'')+' stroke-linecap="round"/>';for(let i=0;i<8;i++)if(i<Math.min(n,8)&&n<9)b+='<circle cx="'+r1(x0+(i+.5)*cw)+'" cy="'+(yb-11)+'" r="6" fill="'+mix(L,60)+'" stroke="'+L+'"/>';b+=T(1,yb+19,open?'barrier: all 8 arrived':'barrier: 4 of 8 arrived',{fs:12.5,w:600,fill:open?G:B})}else b+=T(W-1,yb+5,'no barrier',{a:'end',fs:12.5,fill:M});
    b+=T(x0+.5*cw+9,152,'result: my number + the number 4 places further',{fs:12.5,w:600})+row(x0,158,w/2,s.res||['','','',''],s.bad?B:G,{bold:1,dash:i=>!s.res||s.res[i]==='',fresh:i=>s.res&&s.res[i]!==''});
    if(s.rd){const a=x0+.5*cw,e=x0+4.5*cw;b+='<path class="rd-new" d="M'+r1(e)+' 89V99H'+r1(a)+'V155" fill="none" stroke="'+B+'" stroke-width="2.2"/>'}
    const [nn,y]=say(W,196,s.note,s.bad?B:n>=8?G:null);return CUW.svg(W,y,b+nn,s.note)}

  // ---- animation C: halving
  const RR=[X,[3,14,19,21,1,9,8,17],[22,35,19,21,1,9,8,17],[57,35,19,21,1,9,8,17]],SC=[{r:0,note:'8 numbers. Barrier'},{r:1,note:'half = 4: four additions. Barrier'},{r:2,note:'half = 2: two additions. Barrier'},{r:3,note:'half = 1: one addition'},{r:3,end:1,note:'s[0] = 57: 3 rounds, 4 + 2 + 1 = 7 additions'}];
  function sceneC(W,s){const lw=W<430?0:62,w=W-2-lw,cw=w/8,H=62,y0=lw?22:34;let b='';for(let i=0;i<8;i++)b+=mid(1+lw+(i+.5)*cw,13,'s['+i+']',{fs:cw<40?11:12.5,fill:M});
    for(let r=0;r<4;r++){const y=y0+r*H,on=r<=s.r,h=8>>r,x=1+lw;b+=lw?T(1,y+18,r?'round '+r:'losses',{fs:12.5,w:600,fill:on?I:M}):'';
      b+=row(x,y,w,on?RR[r]:Array(8).fill(''),r&&on?G:A,{dash:i=>!on||i>=h,ink:i=>i<h?I:M,bold:0,lit:s.end&&r===3?0:undefined,fresh:i=>r===s.r&&r>0&&i<h&&!s.end});
      if(r&&on)for(let i=0;i<h;i++){const a=x+(i+.5)*cw,e=x+(i+h+.5)*cw,yt=y-H+28;b+=arr(a,yt+1,a,y-2,r===s.r?L:M,{w:1.6})+'<path d="M'+r1(e)+' '+yt+'L'+r1(a+5)+' '+r1(y-5)+'" stroke="'+(r===s.r?L:M)+'" stroke-width="1.6" fill="none"/>'}}
    const [n,y]=say(W,y0+4*H-22,s.note,s.end?G:null);return CUW.svg(W,y,b+n,s.note)}
  const play=(k,S,f,label)=>{const el=$('ag-dr-'+k),a=RD.anim({card:'ag-fig-'+k,ctl:'ag-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:5200,label:label,list:'ag-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',SA,sceneA,'Step of the four threads');play('b',SB,sceneB,'Step of the barrier');play('c',SC,sceneC,'Round');

  // ---- from a million to one
  fig('ag-tree',W=>{const n=W<420?3:4,g=8,bw=(W-2-(n-1)*g)/n,nm=n===3?['0','1','4,095']:['0','1','2','4,095'],S=[701,705.25,703.75],val=k=>k===n-1?'its sum':num(S[k]);let b='';nm.forEach((m,k)=>{const x=1+k*(bw+g),c=x+bw/2;b+=rect(x,2,bw,62,mix(K,9),K,{rx:8})+mid(c,20,bw<130?'block '+m:'thread block '+m,{fs:12.5,w:700})+mid(c,38,'256 losses',{fs:12.5})+mid(c,55,'8 rounds',{fs:12.5,fill:M})+arr(c,66,c,88,K)+rect(x+4,91,bw-8,30,mix(G,18),G)+mid(c,111,val(k),{fs:13,w:700})+arr(c,123,W/2+(c-W/2)*.35,166,L)});
      b+=T(1,150,'atomicAdd',{fs:12.5,w:700,fill:L})+rect(W/2-90,169,180,36,mix(G,24),G,{sw:2})+mid(W/2,192,'sum[0] = 2,883,582.25',{fs:13.5,w:700});return CUW.svg(W,208,b,'4,096 thread blocks each make one sum of 256 losses, then 4,096 atomic additions make the total 2,883,582.25')});
  fig('ag-bars',W=>CUW.bars({width:W,bars:[{name:'one atomic addition per loss',us:r1(D.t.atomic),kind:'wrong'},{name:'one per thread block',us:r1(D.t.halving),kind:'calculate'}]}));

  // ---- where the 8 warps of a block stand. rows: [label, what of each warp is there]; 0 nothing, 1 the whole warp, 2 and 3 its left and right half, -1 finished
  const stand=(P,label)=>W=>{const cw=(W-2)/8;let b='',y=0;P.forEach(([n,rows,v,c])=>{b+=T(1,y+15,n,{fs:13,w:700});rows.forEach(([l,R],j)=>{const yy=y+24+j*50;b+=T(1,yy+11,l,{fs:12.5,fill:M});R.forEach((q,i)=>{const x=1+i*cw+2,w=cw-4,half=q>1,C=half?B:A,x1=x+(q===3?w/2:0),w1=half?w/2:w;if(q)b+=(q<0?rect(x1,yy+17,w1,24,'none',M,{rx:4,d:1}):rect(x1,yy+17,w1,24,mix(C,20),C,{rx:4}))+mid(x1+w1/2,yy+33.5,String(i),{fs:12.5,w:q<0?400:700,fill:q<0?M:I})})});
      const [t1,y2]=say(W,y+24+rows.length*50,v,c);b+=t1;y=y2+18});return CUW.svg(W,y-16,b,label)};
  const e8=k=>Array(8).fill(k);
  fig('ag-arms',stand([['1. t % 2 == 0',[['at the first line',e8(2)],['at the second line',e8(3)]],'every warp at two lines: hangs',B],['2. t < 128',[['at the first line',[1,1,1,1,0,0,0,0]],['at the second line',[0,0,0,0,1,1,1,1]]],'every warp whole: opens',G],['3. t < 64',[['at the only line',[1,1,0,0,0,0,0,0]],['finished',[0,0,-1,-1,-1,-1,-1,-1]]],'all that still count have arrived: opens',G]],'Three kernels. 1: every warp stands half at the first and half at the second line, and the kernel hangs. 2: warps 0 to 3 stand at the first line and 4 to 7 at the second, and the barrier opens. 3: warps 0 and 1 stand at the only line, 2 to 7 are finished, and it opens'));
  const arms2=stand([['Behind the last line, round 8',[['at the barrier in the loop: thread 0',[2,0,0,0,0,0,0,0]],['at the new barrier: threads 1 to 31 (others finished)',[3,-1,-1,-1,-1,-1,-1,-1]]],'warp 0 at two lines: hangs',B]],'Round 8: thread 0 of warp 0 stands at the barrier in the loop, threads 1 to 31 at the new one; warps 1 to 7 have finished');
  const br=$('ag-break'),draw2=()=>{if(br.open)$('ag-arms2').innerHTML=arms2(RD.width($('ag-arms2')))};br.addEventListener('toggle',draw2);stat.push(draw2);

  // ---- the chain of thread blocks
  fig('ag-chain',W=>{const nm=['0','1','...','1,019'],pad=10,w=(W-2-2*pad)/4,bw=Math.min(w-20,92);let b=rect(1,1,W-2,96,mix(K,7),K,{rx:10,sw:1.5})+T(11,20,'on the card: 1,020 rooms, all taken',{fs:12.5,w:700});nm.forEach((m,k)=>{const x=1+pad+k*w,c=x+bw/2;b+=m==='...'?mid(c,63,'...',{fs:16,w:700}):rect(x,38,bw,42,mix(A,18),A)+mid(c,56,W<420?m:'block '+m,{fs:12.5,w:700})+mid(c,72,'waits',{fs:12,fill:M});if(k<3)b+=arr(x+bw+2,59,x+w-3,59,B)});
      const c=1+pad+3*w+bw/2;b+=arr(c,99,c,136,B)+T(c-10,121,'waits for',{a:'end',fs:12.5,fill:B,w:600})+rect(W-1-Math.min(210,W-4),139,Math.min(210,W-4),44,'none',L,{d:1,sw:1.8})+T(W-12,158,'block 1,020: outside',{a:'end',fs:13,w:700})+T(W-12,175,'waits for a free room',{a:'end',fs:12.5});return CUW.svg(W,188,b,'Blocks 0 to 1,019 fill the card and each waits for the next; block 1,020 has no room and is waited for')});

  // ---- the live box: the reader is the one who decides the order. The same rules as lesson4/orders.py
  const LOSS=[3,7,12,20],OLD=60,LEN={plain:[2,2,2,2],atomic:[1,1,1,1],nobarrier:[3,2,1,1],barrier:[3,2,1,1]};
  const start=w=>({way:w,pos:[0,0,0,0],mem:w==='plain'||w==='atomic'?[0]:[OLD,OLD,OLD,OLD],saw:[null,null,null,null],log:'Nobody has begun.'});
  const waits=(s,t)=>s.way==='barrier'&&((s.pos[t]===1&&s.pos.some(p=>p<1))||(s.pos[t]===2&&s.pos[1]<2)),done=(s,t)=>s.pos[t]===LEN[s.way][t],may=s=>[0,1,2,3].filter(t=>!done(s,t)&&!waits(s,t));
  const next=(s,t)=>{const p=s.pos[t];if(s.way==='plain')return p?'write '+s.saw[t]+' + '+LOSS[t]:'read the sum';if(s.way==='atomic')return 'atomicAdd '+LOSS[t];return p===0?'write s['+t+'] = '+LOSS[t]:'add s['+(t+(p===1?2:1))+'] to s['+t+']'};
  function step(s,t){const p=s.pos[t],n={way:s.way,pos:s.pos.slice(),mem:s.mem.slice(),saw:s.saw.slice()},m=n.mem;n.pos[t]++;
    if(s.way==='plain'){if(!p){n.saw[t]=m[0];n.log='Thread '+t+' reads '+m[0]+'.'}else{m[0]=s.saw[t]+LOSS[t];n.log='Thread '+t+' writes '+s.saw[t]+' + '+LOSS[t]+' = '+m[0]+(s.mem[0]!==s.saw[t]?', over the '+s.mem[0]+' of somebody else.':'.')}}
    else if(s.way==='atomic'){m[0]+=LOSS[t];n.log='Thread '+t+' adds '+LOSS[t]+' in one go: '+m[0]+'.'}
    else if(!p){m[t]=LOSS[t];n.log='Thread '+t+' puts its loss '+LOSS[t]+' into s['+t+'].'}
    else{const o=t+(p===1?2:1),v=m[o],old=s.pos[o]<1,early=!old&&p===2&&s.pos[1]<2;m[t]+=v;n.log='Thread '+t+' adds s['+o+'] = '+v+(old?', the old number: too early!':early?', before round 1 was done there: too early!':'.')+' Now s['+t+'] is '+m[t]+'.'}
    return n}
  window.AGB={start,step,may,next};
  let S=start('plain'),timer=0;const WAY=[['plain','+='],['atomic','atomicAdd'],['nobarrier','shared, no barrier'],['barrier','shared, with barriers']];
  function live(){$('ag-way').innerHTML=WAY.map(([k,n])=>'<button data-m="'+k+'"'+(k===S.way?' class="on"':'')+'>'+n+'</button>').join('');
    const el=$('ag-box'),W=RD.width(el),sh=S.mem.length>1,cw=(W-2)/4,end=[0,1,2,3].every(t=>done(S,t)),ok=S.mem[0]===42;let b=T(1,13,sh?'shared memory s, old numbers dashed':'sum[0]',{fs:12.5,w:600});
    if(sh)b+=S.mem.map((v,i)=>{const old=S.pos[i]<1;return rect(1+i*cw+3,20,cw-6,38,mix(end&&!i?(ok?G:B):A,old?0:20),end&&!i?(ok?G:B):A,{d:old,sw:end&&!i?2.4:1.2})+mid(1+(i+.5)*cw,45,String(v),{fs:17,w:700,fill:old?M:I})}).join('');else b+=rect(W/2-60,20,120,38,mix(end?(ok?G:B):L,20),end?(ok?G:B):L,{sw:2})+mid(W/2,45,String(S.mem[0]),{fs:18,w:700});
    LOSS.forEach((v,t)=>{const x=1+t*cw,c=x+cw/2,d=done(S,t),w=waits(S,t);b+=rect(x+3,72,cw-6,68,mix(d?G:w?B:A,9),d?G:w?B:A,{rx:8})+mid(c,90,'thread '+t,{fs:12.5,w:700})+mid(c,108,'loss '+v,{fs:12.5})+mid(c,128,d?'finished':w?'waits':S.saw[t]!==null?'read '+S.saw[t]:'ready',{fs:12.5,w:600,fill:d?G:w?B:I})});
    el.innerHTML=CUW.svg(W,144,b,'Places: '+S.mem.join(', ')+'. '+S.log);
    $('ag-go').innerHTML=LOSS.map((_,t)=>{const d=done(S,t),w=waits(S,t);return '<button data-t="'+t+'"'+(d||w?' disabled':'')+'><b>thread '+t+'</b><br>'+(d?'finished':w?'waits at the barrier':next(S,t))+'</button>'}).join('');
    const p=$('ag-say');p.className='say'+(end&&!ok?' bad':'');p.innerHTML=S.log+(end?(ok?' <b>End: 42, right.</b>':' <b>End: '+S.mem[0]+', wrong. Right is 42.</b>'):'')}
  const stop=()=>{clearTimeout(timer);timer=0};
  $('ag-way').addEventListener('click',e=>{const x=e.target.closest('button');if(x){stop();S=start(x.dataset.m);live()}});
  $('ag-go').addEventListener('click',e=>{const x=e.target.closest('button');if(x&&!x.disabled){stop();S=step(S,+x.dataset.t);live()}});
  $('ag-again').addEventListener('click',()=>{stop();S=start(S.way);live()});
  $('ag-rand').addEventListener('click',()=>{stop();S=start(S.way);live();const go=()=>{const m=may(S);if(!m.length)return;S=step(S,m[Math.floor(Math.random()*m.length)]);live();timer=setTimeout(go,RD.RM?0:650)};timer=setTimeout(go,RD.RM?0:500)});
  stat.push(live);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
