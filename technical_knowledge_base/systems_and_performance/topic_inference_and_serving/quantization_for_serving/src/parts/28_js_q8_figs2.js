// ---- Lesson 8's figures, part 2: the step split (section 2), the kernels per matrix (3), the sweep (4), the fp8 cache (5),
// quality (6), the summary map. Data: window.L8.
(function(){
const {on,hbars,box,line,C,F}=window.Q8F,T=RD.t,esc=RD.esc,D=window.L8||{};

// ---- section 2: one user's decode step split into kinds, per format
on('q8-step',el=>{const S=D.step;if(!S)return;const W=RD.width(el),narrow=W<480;let b='',y=4;
  const l=narrow?70:96,r=narrow?52:64,bw=W-l-r,mx=Math.max(...S.rows.map(x=>x.step))*1.02,sx=v=>bw*v/mx;
  S.rows.forEach(row=>{let x=l;b+=T(l-6,y+17,esc(row.label),{fs:11.5,a:'end',w:600});
    row.parts.forEach(p=>{const w=sx(p.ms);b+=box(x,y,w,26,S.kinds[p.k].c,'var(--card)',2);if(w>30)b+=T(x+w/2,y+17,F(p.ms,p.ms<1?2:1),{fs:10,a:'middle',fill:S.kinds[p.k].dark?'var(--ink)':'#fff',w:600});x+=w});
    b+=T(x+5,y+17,F(row.step,2)+' ms',{fs:11,w:700});
    const xf=l+sx(row.floor);b+=line(xf,y-3,xf,y+29,'var(--ink)',1.6,'4 3');
    y+=36});
  b+=T(l,y+8,'dashed: the format\u2019s floor (all its multiplied bytes \u00f7 '+F(S.bw)+' GB/s)',{fs:10.5,fill:'var(--mute)'});y+=18;
  let lx=l,ly=y;Object.entries(S.kinds).forEach(([k,v])=>{const w=v.n.length*6.2+22;if(lx+w>W-4){lx=l;ly+=15}b+=box(lx,ly,10,10,v.c,'var(--line)',2)+T(lx+14,ly+9,v.n,{fs:10.5,fill:'var(--mute)'});lx+=w});
  y=ly+18;el.innerHTML=RD.svg(W,y,b,'One user\u2019s decode step split by kernel kind for bf16, fp8 and 4-bit')});

// ---- section 3: GB/s per layer matrix, Marlin against Triton
on('q8-kern',el=>{const K=D.kern;if(!K)return;const W=RD.width(el),narrow=W<480;let b='',y=4;
  const l=narrow?92:128,r=narrow?48:60,bw=W-l-r,mx=K.bw*1.05,sx=v=>bw*v/mx;
  K.mats.forEach(m=>{b+=T(4,y+11,esc(m.label),{fs:11.5,w:700});y+=15;
    [['Marlin',m.marlin,C.awq],['Triton',m.triton,C.awqt]].forEach(([n,v,c])=>{b+=T(l-6,y+13,n+(narrow?'':' ('+F(v.ms,3)+' ms)'),{fs:10.5,a:'end'});b+=box(l,y,sx(v.gbs),18,c,'none',3);b+=T(l+sx(v.gbs)+5,y+13,F(v.gbs),{fs:10.5,w:600});y+=21});y+=6});
  const xb=l+sx(K.bw);b+=line(xb,0,xb,y-4,'var(--bad)',1.5,'5 4')+T(xb-4,y+8,'card: '+F(K.bw)+' GB/s',{fs:10.5,a:'end',fill:'var(--bad)'});y+=14;
  b+=T(narrow?4:l,y+6,narrow?'GB/s = 4-bit bytes \u00f7 kernel time, per layer':'GB/s = the matrix\u2019s 4-bit bytes \u00f7 its kernel\u2019s time, per layer',{fs:10.5,fill:'var(--mute)'});y+=12;
  el.innerHTML=RD.svg(W,y,b,'Read rate of each layer matrix under the Marlin and Triton 4-bit kernels')});

// ---- section 4: tokens a second against users
on('q8-sweep',el=>{const S=D.sweep;if(!S)return;const W=RD.width(el);
  el.innerHTML=INFWD.latencyLoad({width:W,height:W<520?280:330,yLog:false,yLabel:'answer tokens a second',
    series:S.series.map(s=>({name:s.name,c:C[s.k],points:s.points,labels:s.points.map((p,i)=>i===s.points.length-1&&s.k!=='bf16'?F(p[1])+(s.k==='awq'?' (bf16 '+F(S.bf16_256)+')':''):'')})),
    xTicks:[1,16,64,256],label:'Answer tokens a second against users for four ways to store the 7B'})});

// ---- section 5: the fp8 cache, 64 users with 4,096-token prompts
on('q8-kv',el=>{const K=D.kv;if(!K)return;const W=RD.width(el),narrow=W<480;let b='',y=0;
  b+=T(4,y+12,'Cache room, tokens (the load needs '+F(K.need)+')',{fs:12,w:700});y+=18;
  const a=hbars(W,K.rows.map(r=>({label:r.label,v:r.kv,c:C[r.k],note:F(r.kv),mark:K.need})),{top:y,max:Math.max(...K.rows.map(r=>r.kv),K.need)*1.05});b+=a.b;y=a.h+12;
  b+=T(4,y+12,'Requests running at once, most (of 64 users)',{fs:12,w:700});y+=18;
  const c=hbars(W,K.rows.map(r=>({label:r.label,v:r.run,c:C[r.k],note:F(r.run)})),{top:y,max:64*1.05});b+=c.b;y=c.h+12;
  b+=T(4,y+12,'Answer tokens a second',{fs:12,w:700});y+=18;
  const d=hbars(W,K.rows.map(r=>({label:r.label,v:r.tps,c:C[r.k],note:F(r.tps)})),{top:y});b+=d.b;y=d.h+4;
  el.innerHTML=RD.svg(W,y,b,'Cache room, running requests and throughput with a bf16 and an fp8 KV cache')});

// ---- section 6: quality, each format against bf16
on('q8-qual',el=>{const Q=D.qual;if(!Q)return;const W=RD.width(el),narrow=W<480;let b='',y=0;
  b+=T(4,y+12,narrow?'Perplexity (lower is better)':'Perplexity on '+F(Q.n)+' tokens of fixed text (lower is better)',{fs:12,w:700});y+=18;
  const lo=Math.min(...Q.rows.map(r=>r.ppl))*0.99;
  const a=hbars(W,Q.rows.map(r=>({label:r.label,v:r.ppl-lo,c:C[r.k],note:F(r.ppl,3)})),{top:y});b+=a.b;y=a.h+4;
  b+=T(4,y+10,'bars start at '+F(lo,2)+' so the differences show',{fs:10.5,fill:'var(--mute)'});y+=20;
  b+=T(4,y+12,narrow?'Top-1 token differs from bf16 (of '+F(Q.n)+')':'Positions whose most likely next token differs from bf16\u2019s (of '+F(Q.n)+')',{fs:12,w:700});y+=18;
  const c=hbars(W,Q.rows.filter(r=>r.flip!=null).map(r=>({label:r.label,v:r.flip,c:C[r.k],note:F(r.flip)+' ('+F(100*r.flip/Q.n,1)+'%)'})),{top:y,r:110});b+=c.b;y=c.h+4;
  el.innerHTML=RD.svg(W,y,b,'Perplexity and top-1 changes of each stored format against bf16')});

// ---- summary: which format, by what binds
on('q8-sum-svg',el=>{const M=D.summap;if(!M)return;const W=RD.width(el),narrow=W<480;let b='',y=4;
  M.rows.forEach(r=>{const h=narrow?66:54;b+=box(4,y,W-8,h,'var(--soft)',r.c,8);
    b+=T(14,y+18,esc(r.when),{fs:12,w:700});b+=T(14,y+35,esc(r.what),{fs:11.5,fill:'var(--ink)'});
    if(r.num)b+=T(14,y+(narrow?52:49),esc(r.num),{fs:11,fill:'var(--mute)'});y+=h+8});
  el.innerHTML=RD.svg(W,y,b,'Which stored format to serve, by load and by what binds the step')});
})();
