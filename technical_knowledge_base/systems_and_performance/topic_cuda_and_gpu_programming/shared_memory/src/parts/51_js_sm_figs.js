// The figures of lesson 8, 2D: the course's shared drawings (CUW) and 50_js_sm_data.js (SMD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.SMD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=SMD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('sm-strip').innerHTML=CUW.strip({lesson:8});$('sm-place').textContent=CUW.place(8);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>'<g'+(o&&o.c?' class="'+o.c+'"':'')+'>'+CUW.arrow(x1,y1,x2,y2,{c:c,w:(o&&o.w)||2.2})+'</g>',mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o));
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  fig('sm-hero',W=>CUW.bars({width:W,bars:[{name:'our plain kernel',us:D.us.plain,limit:D.limit,kind:'wrong'},{name:'the library, cuBLAS',us:D.us.lib,limit:D.limit,kind:'calculate'}]}));

  // ---- the matrices of paper: B above, A to the left, the result between them
  const a=[[3,3,0,3,1,3,2],[2,1,1,1,1,1,1],[1,1,0,1,0,2,0],[2,3,0,3,1,1,3]],b=[[4,3,4,0,3,1],[0,1,2,3,2,0],[4,1,2,0,4,3],[4,3,4,2,4,3],[1,4,4,1,3,2],[2,2,3,1,4,0],[0,3,4,0,3,0]];
  const grid=(x,y,s,m,st)=>m.map((R,i)=>R.map((v,j)=>{const q=st(i,j)||{};return rect(x+j*s+1,y+i*s+1,s-2,s-2,mix(q.c||M,q.p===undefined?6:q.p),q.c||LN,{rx:3,sw:q.sw||1,c:q.n?'rd-new':''})+(v===''?'':mid(x+(j+.5)*s,y+(i+.5)*s+4.5,String(v),{fs:s<26?12:13.5,w:q.w||0,fill:q.i||I}))}).join('')).join('');
  function mats(W,sa,sb,sr,va,vb,vr,lab){const s=Math.min(32,Math.floor((W-14)/13)),x0=Math.floor((W-13*s-12)/2),xb=x0+7*s+12,yb=20,ya=yb+7*s+12+16;
    return {s,x0,xb,yb,ya,h:ya+4*s,g:T(xb,13,lab?lab[1]:'B, 7 × 6',{fs:12.5,w:700})+grid(xb,yb,s,vb||b,sb)+T(x0,ya-5,lab?lab[0]:'A, 4 × 7',{fs:12.5,w:700})+grid(x0,ya,s,va||a,sa)+T(xb,ya-5,lab?lab[2]:'the result, 4 × 6',{fs:12.5,w:700})+grid(xb,ya,s,vr,sr)}}
  const none=[0,1,2,3].map(()=>Array(6).fill(''));
  fig('sm-one',W=>{const vr=none.map(r=>r.slice());vr[0][0]=31;const m=mats(W,(i,j)=>i===0?{c:A,p:28,w:700}:0,(i,j)=>j===0?{c:O,p:28,w:700}:0,(i,j)=>!i&&!j?{c:G,p:28,w:700,sw:2}:0,a,b,vr);
    const [n,y]=say(W,m.h+10,'12 + 0 + 0 + 12 + 1 + 6 + 0 = 31');return CUW.svg(W,y,m.g+n,'Row 0 of A and column 0 of B make the first result, 31')});
  fig('sm-often',W=>{const s6=a.map(r=>r.map(()=>6)),s4=b.map(r=>r.map(()=>4)),m=mats(W,(i,j)=>({c:A,p:i===0&&j===0?50:24,w:i+j?0:700,sw:i+j?1:2.4}),(i,j)=>({c:O,p:i===0&&j===0?46:16,w:i+j?0:700,sw:i+j?1:2.4}),(i,j)=>i===0&&j===0?{c:G,p:30}:i===0?{c:A,p:22}:j===0?{c:O,p:22}:0,s6,s4,none,['A: each read 6 times','B: 4 times','24 threads']);
    const [n,y]=say(W,m.h+10,'28 × 6 + 42 × 4 = 168 + 168 = 336 reads');return CUW.svg(W,y,m.g+n,'Each number of A is read by 6 threads, each number of B by 4. The first number of A is needed by the six threads of row 0')});

  // ---- one step of k: warps as bands, one number of A for each row of threads, 16 of B for all
  fig('sm-step',W=>{const s=Math.min(19,Math.floor((W-96)/16)),x0=30,y0=66,g=16*s;let q=T(x0,13,'B, row k: 16 numbers, needed by all 8 warps',{fs:12.5,w:700,fill:I});for(let j=0;j<16;j++)q+=rect(x0+j*s+1,24,s-2,s-2,mix(O,70),O,{rx:3});q+=arr(x0+g/2,24+s+2,x0+g/2,y0-3,O);
    for(let i=0;i<16;i++){const w=i>>1,on=w===0;q+=rect(2,y0+i*s+1,s-2,s-2,mix(A,on?75:22),A,{rx:3});for(let j=0;j<16;j++)q+=rect(x0+j*s+1,y0+i*s+1,s-2,s-2,mix(on?L:K,on?60:w%2?12:28),on?L:'none',{rx:2})}
    for(let w=0;w<8;w++)q+=T(x0+g+7,y0+(2*w+1)*s+4,'warp '+w,{fs:12.5,w:w?0:700});let y=y0+g+16;q+=T(2,y,'A, column k: one number for each row of threads',{fs:12.5,w:700});
    const [n,y2]=say(W,y+9,'warp 0 requests 2 numbers of A, which no other warp of this thread block needs, and 16 of B, which every warp needs');return CUW.svg(W,y2,q+n,'256 threads in 8 warps of two rows. Each row of threads needs one number of A, so the 16 threads that share it are in one warp. All rows need the same 16 numbers of B, so all 8 warps request them')});
  // ---- the instructions of 16 steps of k, one square each
  fig('sm-ins',W=>{const G1=[['multiply and add',G,D.ps.p.mul,D.ps.t.mul],['requests to the caches',B,D.ps.p.req,D.ps.t.req],['reads of a in shared memory',A,0,D.ps.t.four],['reads of b in shared memory',O,0,D.ps.t.one],['writes into the tiles, barriers',K,0,4],['other',M,D.ps.p.rest,D.ps.t.rest]],per=16,s=Math.min(13,Math.floor((W-14)/2/per)),x2=W/2+5;let q=T(2,14,'plain: '+D.ps.p.all,{fs:13.5,w:700})+T(x2,14,'in tiles: '+D.ps.t.all,{fs:13.5,w:700}),y=26;
    G1.forEach(([n,c,p,t])=>{q+=T(2,y+11,n,{fs:12.5});y+=17;[[2,p],[x2,t]].forEach(([x,v])=>{for(let i=0;i<Math.ceil(v);i++)q+=rect(x+(i%per)*s,y+Math.floor(i/per)*s,s-1.5,s-1.5,mix(c,55),c,{rx:2,sw:.8});if(!v)q+=T(x,y+s-2,'none',{fs:12,fill:M})});y+=Math.max(1,Math.ceil(Math.max(p,t)/per))*s+8});
    return CUW.svg(W,y,q,G1.map(g=>g[0]+': '+g[2]+' plain, '+g[3]+' in tiles').join('; '))});

  // ---- one SM, a thread block, two tiles
  fig('sm-smem',W=>{const s=Math.min(9,Math.floor((W-60)/34)),t=16*s,g=W-20-2*t,x1=10,x2=W-10-t,dots=(x,y,c,hi)=>{let o='';for(let i=0;i<16;i++)for(let j=0;j<16;j++)o+='<rect x="'+(x+j*s+.5)+'" y="'+(y+i*s+.5)+'" width="'+(s-1)+'" height="'+(s-1)+'" fill="'+mix(c,hi(i,j)?90:26)+'"/>';return o};
    const y1=26,xm=(W-t)/2;let q=rect(1,1,W-2,2*t+142,mix(K,6),K,{rx:12,sw:1.4})+T(11,18,'one SM',{fs:13,w:700});
    q+=dots(xm,y1+18,K,(i,j)=>i===5&&j===3)+mid(W/2,y1+11,'thread block: 16 × 16 threads',{fs:12.5,w:600});const ys=y1+18+t+34;
    q+=rect(6,ys-14,W-12,t+66,mix(G,7),G,{rx:9})+T(13,ys+t+44,'its shared memory: 2,048 bytes',{fs:12.5,w:700});const yt=ys+26;
    q+=T(x1+2,yt-6,'tile of A: a',{fs:12.5})+T(x2,yt-6,'tile of B: b',{fs:12.5})+dots(x1,yt,A,(i,j)=>i===5)+dots(x2,yt,O,(i,j)=>j===3)+arr(x1+t*.7,yt-20,xm+3.5*s-6,y1+20+t,A)+arr(x2+3.5*s,yt-20,xm+3.5*s+14,y1+20+t,O);
    const [n,y]=say(W,2*t+152,'Marked: the thread in row 5, column 3 reads row 5 of a and column 3 of b');return CUW.svg(W,y,q+n,'One SM with a thread block of 256 threads and two tiles of 256 numbers in its shared memory')});

  // ---- animation A
  const S1=[[12,12,18],[12,8,12]],S2=[[31,31,43],[19,17,23]],S3=[[31,37,51],[19,20,27]],Z=[[0,0,0],[0,0,0]];
  const SA=[{k:null,s:Z,f:0,note:'2 rows of A, 3 columns of B. All sums are 0'},{k:[0,3],s:Z,f:15,note:'fetch: 6 + 9 = 15 numbers'},{k:[0,3],s:S1,f:15,calc:1,note:'calculate: 3 products for each thread. The first: 12 + 0 + 0 = 12'},{k:[3,6],s:S1,f:30,note:'fetch the next pair: 6 + 9 = 15 more'},{k:[3,6],s:S2,f:30,calc:1,note:'calculate: the first thread adds 12 + 1 + 6 = 19'},{k:[6,7],s:S2,f:35,note:'fetch the last pair: 2 + 3 = 5 more'},{k:[6,7],s:S3,f:35,calc:1,note:'calculate: six results are finished'}];
  function sceneA(W,s){const inK=k=>s.k&&k>=s.k[0]&&k<s.k[1],past=k=>s.k&&k<s.k[0],st=(c,need,k)=>!need?{i:M}:inK(k)?{c:c,p:s.calc?22:46,w:700,sw:2.2,n:!s.calc}:past(k)?{c:c,p:6}:{c:c,p:14},vr=none.map(r=>r.slice());s.s.forEach((R,i)=>R.forEach((v,j)=>vr[i][j]=v));
    const m=mats(W,(i,j)=>st(A,i<2,j),(i,j)=>st(O,j<3,i),(i,j)=>i<2&&j<3?{c:G,p:s.calc?40:16,w:700,sw:s.calc?2.2:1.2,n:!!s.calc}:0,a,b,vr);
    let q=m.g;const y0=m.h+10,sw=Math.min(26,(W-20)/12);q+=rect(1,y0,W-2,3*sw+32,mix(G,7),G,{rx:9})+T(10,y0+17,'shared memory',{fs:12.5,w:700})+T(W-10,y0+17,'fetched so far: '+s.f,{a:'end',fs:12.5,w:700});
    if(s.k){const w=s.k[1]-s.k[0],xa=W/2-3*sw-18,xb=W/2+18;q+=mid(xa-12,y0+26+1.5*sw,'a',{w:700})+grid(xa,y0+24,sw,a.slice(0,2).map(r=>r.slice(s.k[0],s.k[1])),()=>({c:A,p:30,n:!s.calc}))+mid(xb+3*sw+14,y0+26+1.5*sw,'b',{w:700})+grid(xb,y0+24,sw,b.slice(s.k[0],s.k[1]).map(r=>r.slice(0,3)),()=>({c:O,p:30,n:!s.calc}))}else q+=mid(W/2,y0+30+1.5*sw,'empty',{fill:M});
    const [n,y]=say(W,y0+3*sw+42,s.note,s.calc?G:null);return CUW.svg(W,y,q+n,s.note)}

  fig('sm-round',W=>{const s=[],R=[[3,2,4],[5,3,3],[2,2,5]],bar=[5,10,13,18],q=(r,f,t,k,x)=>t>f&&s.push({row:r,from:f,to:t,kind:k,text:x});R.forEach(([f,g,c],r)=>{q(r,0,f,'read','fetch');q(r,f,5,'wait','wait');q(r,5,5+c,'calculate','calculate');q(r,5+c,10,'wait','wait');q(r,10,10+g,'read','fetch');q(r,10+g,13,'wait','wait');q(r,13,13+c,'calculate','calculate');q(r,13+c,18,'wait','wait')});
    // a drawing of its own: the shared timeline has an axis with units, and these are none
    const L=62,X=t=>L+t/18*(W-L-4),rh=46;let o='';['thread 0','thread 1','thread 2'].forEach((n,i)=>o+=T(1,22+i*rh+18,n,{fs:12.5,w:600}));s.forEach(p=>{const x=X(p.from),w=X(p.to)-x,c=p.kind==='read'?A:p.kind==='calculate'?K:M;o+=rect(x+1,24+p.row*rh,w-2,28,p.kind==='wait'?'none':mix(c,34),c,{rx:4,d:p.kind==='wait'})+(CUW.textWidth(p.text,12)<w-6?mid(x+w/2,24+p.row*rh+18.5,p.text,{fs:12,fill:p.kind==='wait'?M:I}):'')});
    bar.forEach((t,i)=>{const x=X(t)-(i===3?1:0);o+='<path d="M'+r1(x)+' 18V'+(24+3*rh-12)+'" stroke="'+B+'" stroke-width="3"/>'});[[0,10,'first pair of tiles'],[10,18,'second pair']].forEach(([f,t,n])=>o+=mid(X((f+t)/2),12,n,{fs:12.5,w:700}));
    const y=24+3*rh+4;[[A,'fetch',0],[K,'calculate',0],[M,'wait at a barrier',1]].reduce((x,[c,n,d])=>{o+=rect(x,y,14,12,d?'none':mix(c,34),c,{rx:3,d:d})+T(x+19,y+11,n,{fs:12.5});return x+30+CUW.textWidth(n,12.5)*1.08},1);o+=T(1,y+32,'red line: a barrier, everybody has arrived',{fs:12.5});
    return CUW.svg(W,y+38,o,'Three threads in two rounds. Each round: fetch, barrier, calculate, barrier. Fast threads wait for slow ones at each barrier')});
  fig('sm-gains',W=>{let q='',y=2;D.rows.forEach(([n,p,t,pc])=>{const w=W-4,g=pc<95;q+=T(1,y+12,n,{fs:12.5,w:700});y+=18;[[p,100,M,'plain'],[t,pc,g?G:L,'tiles']].forEach(([v,c,col,l])=>{q+=rect(2,y,w,17,'none',LN,{rx:3})+rect(2,y,w*Math.min(100,c)/100,17,mix(col,34),col,{rx:3})+T(8,y+13,l+': '+v,{fs:12,w:600});y+=20});y+=9});return CUW.svg(W,y-6,q,D.rows.map(r=>r[0]+': plain '+r[1]+', tiles '+r[2]).join('; '))});

  // ---- the shape, to scale
  fig('sm-shapes',W=>{const wide=W>=430,cw=wide?(W-24)/2:W-2,s=Math.min(cw/2-8,110),one=(x0,y0,R,C,n,sum)=>{const x=x0+(cw-2*s-8)/2,yA=y0+22+s+8,xB=x+s+8,f=v=>Math.max(2,v/512*s);
      return mid(x0+cw/2,y0+13,n,{fs:13,w:700})+rect(xB,y0+22,s,s,mix(O,7),O,{rx:0})+rect(xB,y0+22,f(C),s,mix(O,70),O,{rx:0})+rect(x,yA,s,s,mix(A,7),A,{rx:0})+rect(x,yA,s,f(R),mix(A,70),A,{rx:0})+rect(xB,yA,s,s,mix(G,7),G,{rx:0})+rect(xB,yA,f(C),f(R),mix(G,90),G,{rx:0})+mid(x+s/2,yA+s/2+5,'A',{w:700})+mid(xB+s*.75,y0+22+s/2+5,'B',{w:700})+mid(xB+s/2,yA+s/2+5,'results',{fs:12.5})+mid(x0+cw/2,yA+s+18,sum,{fs:12.5,w:600})},h=2*s+62;
    const q=one(1,0,16,16,'16 × 16','16 rows + 16 columns = 32')+one(wide?cw+22:1,wide?0:h,1,256,'1 × 256','1 row + 256 columns = 257');return CUW.svg(W,wide?h-6:2*h-6,q,'A square block of 16 by 16 results needs 16 rows and 16 columns; a strip of 1 by 256 needs 1 row and 256 columns, half of B')});

  // ---- animation B: four banks
  const BC=[A,O,K,L],SB=[{w:4,note:'number i lies in bank i % 4'},{w:4,pick:[4,5,6,7],note:'row 1: four banks, 1 turn'},{w:4,pick:[1,5,9,13],note:'column 1: all in bank 1, 4 turns'},{w:5,note:'5 places in each row: number i still lies in bank i % 4'},{w:5,pick:[1,6,11,16],note:'column 1: four banks, 1 turn'}];
  function sceneB(W,s){const c=Math.min(46,(W-60)/5),x0=(W-s.w*c)/2,h=c*.78;let q=T(1,13,'the tile, 4 rows of '+s.w+' places',{fs:12.5,w:700});for(let r=0;r<4;r++)for(let k=0;k<s.w;k++){const i=r*s.w+k,on=s.pick&&s.pick.includes(i),un=k>=4,col=BC[i%4];q+=rect(x0+k*c+1.5,20+r*h+1.5,c-3,h-3,mix(col,on?62:un?5:22),col,{rx:4,sw:on?2.8:1.1,d:un})+mid(x0+(k+.5)*c,20+r*h+h/2+5,un?'·':String(i),{fs:13.5,w:on?700:0})}
    const y1=20+4*h+16,bw=(W-2)/4,n=[0,1,2,3].map(k=>s.pick?s.pick.filter(i=>i%4===k):[]);q+=T(1,y1+8,'the banks, and what each has to give, turn by turn',{fs:12.5,w:700});for(let k=0;k<4;k++){const x=1+k*bw;q+=rect(x+2,y1+16,bw-4,22,mix(BC[k],34),BC[k],{rx:5})+mid(x+bw/2,y1+31.5,'bank '+k,{fs:12.5,w:700});for(let j=0;j<4;j++){const v=n[k][j];q+=rect(x+6,y1+43+j*25,bw-12,22,v===undefined?'none':mix(BC[k],50),v===undefined?LN:BC[k],{rx:4,d:v===undefined,c:v===undefined?'':'rd-new'})+(v===undefined?'':mid(x+bw/2,y1+58.5+j*25,String(v),{fs:13,w:700}))}}
    const t=Math.max(...n.map(x=>x.length)),[m,y]=say(W,y1+148,s.note,!s.pick?null:t>1?B:G);return CUW.svg(W,y,q+m,s.note)}
  const play=(k,S,f,label,ms)=>{const el=$('sm-dr-'+k),q=RD.anim({card:'sm-fig-'+k,ctl:'sm-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:ms||5200,label:label,list:'sm-sx-'+k});RD.onResize(()=>q.redraw())};
  play('a',SA,sceneA,'Step of the thread block');play('b',SB,sceneB,'Step of the banks');

  // ---- the live box. The rules are the text's; the verdicts are checked against lesson8/out/limits.txt
  const SH=[['the GPT’s wide layer: 512 × 256 × 1,024',512,256,1024],['the GPT’s last matmul: 512 × 256 × 43',512,256,43],['4,096 × 4,096 × 4,096',4096,4096,4096],['on paper: 4 × 7 × 6',4,7,6]],TS=[8,16,32,64,80,128],PS=[1,4,16];
  const calc=(m,t,p)=>{const [,r,k,c]=SH[m],up=x=>Math.ceil(x/t),blocks=up(r)*up(c),plain=2*r*k*c,got=blocks*2*t*up(k)*t,threads=t*t/p,bytes=8*t*t;return {plain,got,blocks,threads,bytes,times:plain/got,say:bytes>101376?'refused':threads>1024?'refused threads':bytes>49152?'permission':'runs'}};
  window.SMB={calc};
  const opt=(id,A0,f,v)=>{$(id).innerHTML=A0.map((x,i)=>'<option value="'+i+'"'+(i===v?' selected':'')+'>'+f(x)+'</option>').join('');$(id).addEventListener('change',live)};
  function live(){const m=+$('sm-shp').value,t=TS[+$('sm-T').value],p=PS[+$('sm-P').value],q=calc(m,t,p),box=(k,v)=>'<div><div class="k">'+k+'</div><div class="v">'+v+'</div></div>',ok=q.say==='runs'||q.say==='permission';
    $('sm-big').innerHTML=box('reads, plain kernel',num(q.plain))+box('fetched, in tiles',num(q.got))+box('threads in a thread block',num(q.threads))+box('shared memory of a thread block',num(q.bytes)+' bytes');
    const e=$('sm-say');e.className='say'+(ok?'':' bad');const f=q.times;
    e.innerHTML=(q.say==='runs'?'<b>It may be launched.</b> ':q.say==='permission'?'<b>It may be launched</b>, but only as dynamic shared memory and with the permission: more than 49,152 bytes. ':q.say==='refused'?'<b>Refused:</b> more than 101,376 bytes of shared memory. In a <code>__shared__</code> array the compiler stops; at the launch it is "invalid argument". ':'<b>Refused:</b> '+num(q.threads)+' threads, and at most 1,024 are allowed. The launch says "invalid argument". Let each thread make more results. ')+(f>=1?'In tiles, '+(f>=100?num(Math.round(f)):f.toFixed(1))+' times fewer numbers are fetched than the plain kernel reads. This is not a time.':'These tiles are larger than the matrices: mostly empty places.')}
  opt('sm-shp',SH,x=>x[0],0);opt('sm-T',TS,x=>x+' × '+x,1);opt('sm-P',PS,x=>x===1?'1':x+' ('+Math.sqrt(x)+' × '+Math.sqrt(x)+')',0);stat.push(live);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
