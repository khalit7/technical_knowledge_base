// The figures of lesson 9, 2D: the course's shared drawings (CUW) and 50_js_rb_data.js (RBD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.RBD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=RBD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=v=>Math.round(v).toLocaleString('en-US');
  $('rb-strip').innerHTML=CUW.strip({lesson:9});$('rb-place').textContent=CUW.place(9);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+((o&&o.w)||1)+'"'+(o&&o.d?' stroke-dasharray="5 4"':'')+'/>';
  const para=(y,s,W,o)=>{const t=CUW.wrap(s,W-6,(o&&o.fs)||12.5);return [t.map((q,i)=>T(2,y+13+i*17,q,Object.assign({fs:12.5},o))).join(''),y+t.length*17+4]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // horizontal bars, one scale. rows: [name, value, color, text after the value]
  const hbars=(W,rows,aria)=>{const mx=Math.max(...rows.map(r=>r[1]));let y=0,q='';for(const [n,v,c,x] of rows){const [t,y2]=para(y,n+': '+(x||num(v)+' µs'),W);q+=t+rect(2,y2,Math.max(2,v/mx*(W-6)),17,mix(c,45),c);y=y2+27}return CUW.svg(W,y,q,aria)};
  fig('rb-hero',W=>hbars(W,D.shapes.map((r,i)=>[r[0],r[1],i===3?G:i===4?B:A]),'Times of the five shapes'));
  fig('rb-scale',W=>hbars(W,[['one turn of the loop',D.wait.calc,G,D.wait.calc.toFixed(1)+' ns'],['one read from device memory',D.wait.read,A,num(D.wait.read)+' ns']],'A read takes about two hundred times as long as a turn of the calculating loop'));

  // ---- the paper SM: a read is sent in one tick, the answer comes 8 ticks later
  const S=[1,4,9,12],CY=18;
  const run=n=>{const ready=Array(n).fill(0),sent=Array(CY).fill(-1);for(let c=0;c<CY;c++){let w=-1;for(let i=0;i<n;i++)if(ready[i]<=c&&(w<0||ready[i]<ready[w]))w=i;if(w>=0){sent[c]=w;ready[w]=c+9}}return sent};
  RD.anim({card:'rb-hidecard',ctl:'rb-lctl',n:4,ms:4200,label:'Number of warps',list:'rb-sx',draw(i){const el=$('rb-lanes'),W=RD.width(el),n=S[i],sent=run(n),lw=56,cw=(W-lw-4)/CY,rh=17,y0=22;let q=T(lw,14,'tick 1',{fs:12,fill:M})+T(W-4,14,'tick '+CY,{fs:12,fill:M,a:'end'});
    for(let w=0;w<12;w++){const y=y0+w*rh,on=w<n;q+=T(2,y+12.5,'warp '+w,{fs:12,fill:on?'var(--ink)':M});if(!on){q+=line(lw,y+8,W-4,y+8,LN,{d:1});continue}
      let left=0;for(let c=0;c<CY;c++){let f='none',s=LN;if(sent[c]===w){left=8;f=mix(A,85);s=A}else if(left>0){left--;f=mix(M,16)}else{f=mix(O,30);s=O}q+=rect(lw+c*cw+.8,y+1,cw-1.6,rh-3,f,s,{rx:2,c:sent[c]===w?'rd-new':''})}}
    const y=y0+12*rh+12;q+=T(2,y+13,'the SM',{fs:12,w:700});let used=0;for(let c=0;c<CY;c++){const on=sent[c]>=0;if(on)used++;q+=rect(lw+c*cw+.8,y,cw-1.6,18,on?mix(G,75):'none',on?G:B,{rx:2,d:!on})}
    q+=T(2,y+40,n+(n===1?' warp: ':' warps: ')+used+' of '+CY+' ticks used, '+used/2+' of 9',{fs:13.5,w:700});let ly=y+52;[[A,85,'sends a read'],[M,16,'waits for the answer'],[O,30,'could send, but it is not its turn']].forEach(([c,p,t])=>{q+=rect(3,ly+3,13,12,mix(c,p),c===M?LN:c,{rx:2})+T(23,ly+13.5,t,{fs:12.5});ly+=19});
    el.innerHTML=CUW.svg(W,ly+2,q,n+' warps: the SM sends a read in '+used+' of '+CY+' ticks')}});

  // ---- one round of one warp, on paper and for the squares, and the memory's round filled by 13 warps
  fig('rb-round',W=>{const w=W-4,row=(y,ttl,f,c,a,b)=>T(2,y,ttl,{fs:13,w:700})+rect(2,y+9,w,24,mix(K,14),LN)+rect(2,y+9,w*f,24,mix(c,75),c)+T(2,y+51,a,{fs:12.5,fill:c})+T(2+w,y+51,b,{a:'end',fs:12.5});
    const s=25.6/D.wait.read;let q=row(16,'on paper: the busy thing is the SM',1/9,A,'busy 1 tick','round: 1 + 8 = 9 ticks')+row(100,'the squares: the busy thing is the memory',s,G,'busy 25.6 ns','round: '+num(Math.round(D.wait.read))+' ns');
    q+=T(2,184,'the memory, with 13 warps',{fs:13,w:700});for(let i=0;i<13;i++){const x=2+w*s*i,e=Math.min(w*s,2+w-x);q+=rect(x+.8,193,e-1.6,24,mix(G,i%2?50:75),G,{rx:2})+(e>16?T(x+e/2,210,String(i),{a:'middle',fs:11.5}):'')}
    const [n,y2]=para(238,'Each piece is the work for one warp (numbered from 0). 12 warps leave a small gap, 13 fill the round.',W);return CUW.svg(W,y2,q+n,'On paper the SM is busy for 1 of 9 ticks of a round; for the squares the memory is busy for 25.6 of 325 ns, so 13 warps fill the round')});

  // ---- matmul_patch: the results of one thread block with the rows and columns it needs, and one patch enlarged
  fig('rb-patch',W=>{const g=Math.min(208,W-150),s=g/16,kw=34,x0=kw+30,y0=kw+44,R=5,Cc=9,bx=x0+Cc*s,by=y0+R*s;let q=T(x0,14,'b: 128 columns of B, 32 places of k',{fs:12.5,w:700})+rect(x0,24,g,kw,mix(O,14),O)+rect(bx,24,s,kw,mix(O,38),O,{rx:1})+rect(bx,24+kw*.45,s,4,O,O,{rx:1})+rect(2,y0,kw,g,mix(A,14),A)+rect(2,by,kw,s,mix(A,38),A,{rx:1})+rect(2+kw*.45,by,4,s,A,A,{rx:1});
    for(let i=0;i<16;i++)for(let j=0;j<16;j++)q+=rect(x0+j*s+.6,y0+i*s+.6,s-1.2,s-1.2,i===R&&j===Cc?mix(G,85):mix(K,16),i===R&&j===Cc?G:LN,{rx:1.5});
    q+=line(bx+s/2,24+kw,bx+s/2,by,O,{d:1,w:1.5})+line(2+kw,by+s/2,bx,by+s/2,A,{d:1,w:1.5});const tx=x0+g+8;['128 × 128','results, by','16 × 16','threads'].forEach((l,i)=>q+=T(tx,y0+16+i*17,l,{fs:12.5}));q+=T(2,y0+g+16,'a: 128 rows of A, 32 places of k',{fs:12.5,w:700});
    const y1=y0+g+64,c=Math.min(22,(W-120)/10),px=c+46;q+=T(2,y1-26,'the marked thread, one place k',{fs:12.5,w:700});for(let j=0;j<8;j++)q+=rect(px+j*c+1,y1-12,c-2,c-2,mix(O,45),O,{rx:2});for(let i=0;i<8;i++)q+=rect(2+10,y1+c+i*c+1,c-2,c-2,mix(A,45),A,{rx:2});for(let i=0;i<8;i++)for(let j=0;j<8;j++)q+=rect(px+j*c+1,y1+c+i*c+1,c-2,c-2,mix(G,i===2&&j===4?85:26),G,{rx:2,sw:i===2&&j===4?2:.8});
    q+=T(px+8*c+8,y1+4,'8 of b',{fs:12.5})+T(px+8*c+8,y1+c+16,'64 sums',{fs:12.5,w:700});const [n,y2]=para(y1+9*c+8,'Left: 8 numbers of a. Each of them meets each of the 8 of b. The dark sum gets a number of row 2 times a number of column 4. In all 16 reads, 64 products.',W);return CUW.svg(W,y2,q+n,'A thread block makes 128 by 128 results from 128 rows of A and 128 columns of B; one thread makes a patch of 8 by 8 from 8 numbers of each')});

  // ---- what fits
  fig('rb-fit',W=>{const rows=[['places for threads',1536,256,6],['registers',65536,24576,2],['shared memory, bytes',102400,33792,3]];let y=0,q='';rows.forEach(([n,all,one,k])=>{const hit=k===2,c=hit?B:A,w=W-4;q+=T(2,y+14,n+': '+num(all),{fs:13,w:700})+rect(2,y+22,w,34,mix(M,7),LN);for(let i=0;i<k;i++){const bw=one/all*w;q+=rect(2+i*bw+1,y+23,bw-2,32,mix(i<2?K:M,i<2?50:18),i<2?K:M,{d:i>1})+(bw>16?T(2+(i+.5)*bw,y+44,String(i+1),{a:'middle',fs:13,w:700}):'')}
      q+=T(2,y+73,k+' fit'+(hit?': this one runs out first':''),{fs:12.5,w:hit?700:0,fill:hit?B:M});y+=90});const [t,y2]=para(y,'Filled: the 2 thread blocks that are there. Dashed: would fit, if only this counted.',W,{fill:M});return CUW.svg(W,y2,q+t,'Threads would allow 6 thread blocks, registers 2, shared memory 3')});

  // ---- the curve
  fig('rb-curve',W=>{const H=250,l=52,r=10,t=12,b=40,P=D.curve,X=w=>l+w/48*(W-l-r),mx=17000,Y=v=>t+(1-v/mx)*(H-t-b);let q='';for(const v of [0,5000,10000,15000])q+=line(l,Y(v),W-r,Y(v),LN)+T(l-6,Y(v)+4,num(v),{a:'end',fs:12,fill:M});for(const w of [1,8,16,24,32,48])q+=T(X(w),H-b+17,String(w),{a:'middle',fs:12,fill:M});
    q+=T((l+W-r)/2,H-4,'warps on each SM',{a:'middle',fs:12.5})+T(l+4,t+4,'time, µs',{fs:12.5});q+=line(X(12.7),t+14,X(12.7),Y(0),M,{d:1,w:1.6})+line(X(16),t+14,X(16),Y(0),G,{d:1,w:1.6})+T(X(16)+6,t+30,'by hand at least 13,',{fs:12.5,fill:M})+T(X(16)+6,t+47,'in practice about 16',{fs:12.5,fill:G});q+='<path d="M'+P.map(p=>r1(X(p[0]))+' '+r1(Y(p[1]))).join('L')+'" fill="none" stroke="'+A+'" stroke-width="2"/>'+P.map(p=>'<circle cx="'+r1(X(p[0]))+'" cy="'+r1(Y(p[1]))+'" r="4" fill="'+A+'"/>').join('');return CUW.svg(W,H,q,P.map(p=>p[0]+' warps '+num(p[1])+' µs').join('; '))});
  fig('rb-spill',W=>hbars(W,D.caps.map(c=>[(c[0]?'limit '+c[0]:'no limit')+' ('+c[1]+' registers, '+c[2]+' bytes spilled)',c[3],c[2]?B:G]),'Times under register limits'));

  // ---- starts: both scales double
  fig('rb-startfig',W=>{const H=270,l=52,r=12,t=14,b=40,P=D.start,lx=v=>Math.log2(v),X=s=>l+(lx(s)-4)/(9-4)*(W-l-r),y0=lx(200),y1=lx(9000),Y=v=>t+(1-(lx(v)-y0)/(y1-y0))*(H-t-b);let q='';for(const v of [250,500,1000,2000,4000,8000])q+=line(l,Y(v),W-r,Y(v),LN)+T(l-6,Y(v)+4,num(v),{a:'end',fs:12,fill:M});for(const s of [16,32,64,128,256,512])q+=T(X(s),H-b+17,String(s),{a:'middle',fs:12,fill:M});
    q+=T((l+W-r)/2,H-4,'threads in each thread block',{a:'middle',fs:12.5});const pa=(k,c,d)=>'<path d="M'+P.map(p=>r1(X(p[0]))+' '+r1(Y(p[k]))).join('L')+'" fill="none" stroke="'+c+'" stroke-width="2"'+(d?' stroke-dasharray="6 4"':'')+'/>'+P.map(p=>'<circle cx="'+r1(X(p[0]))+'" cy="'+r1(Y(p[k]))+'" r="'+(d?3:4)+'" fill="'+c+'"/>').join('');q+=pa(1,A)+pa(2,O,1);
    q+=T(W-r,Y(1403)-10,'the squares',{a:'end',fs:12.5,w:700,fill:A})+T(X(256)-10,Y(400)+14,'empty kernel',{a:'end',fs:12.5,w:700,fill:O});return CUW.svg(W,H,q,'The empty kernel halves its time with each doubling; the squares follow it up to 64 threads and stay flat from 128. Times in µs')});
  fig('rb-odd',W=>{const s=Math.min(11,(W-60)/32);let q='',y=4;[100,128].forEach(n=>{q+=T(2,y+13,n+' threads: '+n+' of 128 places work',{fs:13,w:700});y+=22;for(let w=0;w<4;w++){for(let i=0;i<32;i++){const on=w*32+i<n;q+=rect(2+i*s,y+w*(s+3),s-1.5,s-1.5,on?mix(A,60):'none',on?A:B,{rx:1.5,sw:.8})}q+=T(2+32*s+6,y+w*(s+3)+s-1,'warp '+w,{fs:12,fill:M})}y+=4*(s+3)+14});return CUW.svg(W,y,q,'In a thread block of 100 threads, 28 of 128 places are empty')});
  const draw=()=>stat.forEach(f=>f());RD.onRender(draw);RD.onResize(draw);draw();
})();
