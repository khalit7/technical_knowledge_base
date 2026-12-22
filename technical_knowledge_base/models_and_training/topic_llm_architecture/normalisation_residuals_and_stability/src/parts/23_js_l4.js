// ---- Lesson 4 (Reading tab): the figures. Data: window.L4D (22_js_l4_data.js, written by src/lesson4/make_l4_data.py). ----
(function(){
const D=window.L4D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(640,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||11.5)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+' stroke="var(--card,var(--bg))" stroke-width="3" paint-order="stroke" stroke-linejoin="round">'+esc(String(s))+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?2:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline fill="none" points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" stroke="'+c+'" stroke-width="'+(o.sw||1.6)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+' stroke-linejoin="round"/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,l)};
const fmt=v=>v>=100?Math.round(v).toLocaleString('en-US'):v>=10?v.toFixed(1):v>=1?v.toFixed(2):v>=0.01?v.toFixed(3):v.toPrecision(2);
const C={base:'var(--c1)',noresid:'var(--c2)',nonorm:'var(--c4)',post:'var(--c2)',attn:'var(--c2)',ffn:'var(--c3)',mute:'var(--mute)'};
// generic axes: x linear, y linear or log
function axes(o){const {w,h,l,r,t,b}=o,iw=w-l-r,ih=h-t-b;const ylog=!!o.ylog,y0=ylog?Math.log10(o.ymin):o.ymin,y1=ylog?Math.log10(o.ymax):o.ymax;
  const X=x=>l+(x-o.xmin)/(o.xmax-o.xmin)*iw,Y=y=>t+ih-((ylog?Math.log10(Math.max(y,o.ymin)):y)-y0)/(y1-y0)*ih;let s='';
  (o.yt||[]).forEach(v=>{s+=L(l,Y(v),w-r,Y(v),'var(--line)')+T(l-4,Y(v)+4,o.yfmt?o.yfmt(v):fmt(v),{a:'end',fs:10.5,fill:'var(--mute)'})});
  (o.xt||[]).forEach(v=>{s+=T(X(v),h-b+14,o.xfmt?o.xfmt(v):v,{a:'middle',fs:10.5,fill:'var(--mute)'})});
  if(o.xl)s+=T(l+iw/2,h-2,o.xl,{a:'middle',fs:11,fill:'var(--mute)'});if(o.yl)s+=T(11,t+ih/2,o.yl,{a:'middle',fs:11,fill:'var(--mute)',rot:-90});
  return {X,Y,s,iw,ih}}

// Fig. 1a: training loss, with and without residual connections (3 seeds each); 1b: gradient reaching each block
function f1(){const fa=el('l4-f1a'),fb=el('l4-f1b');if(!fa)return;const w=W(fa),F=D.f1;
  let h=210,A=axes({w,h,l:40,r:10,t:10,b:30,xmin:0,xmax:3051,ymin:1.5,ymax:8,yt:[2,4,6,8],xt:[0,1000,2000,3000],xl:'training step',yl:'loss'});let b=A.s;
  b+=L(A.X(0),A.Y(F.unigram),A.X(3051),A.Y(F.unigram),'var(--mute)',{d:'4 3'})+T(A.X(3051)-2,A.Y(F.unigram)-5,'counting tokens only: '+F.unigram.toFixed(3),{a:'end',fs:10.5,fill:'var(--mute)'});
  [['base','with residual connections'],['noresid','without']].forEach(([k,lab],i)=>{F.loss[k].forEach(rows=>{b+=PL(rows.map(([s,l])=>[A.X(s),A.Y(Math.min(l,8))]),C[k],{sw:1.3,op:.85})});
    const last=F.loss[k][0][F.loss[k][0].length-1];b+=T(A.X(1500),A.Y(k==='base'?2.3:6.6),lab,{a:'middle',fs:11.5,w:700,fill:C[k]})});
  put(fa,w,h,b,'Training loss of wren with and without residual connections, three runs each');
  const steps=[1,10,100],bw=w;h=200;const B=axes({w:bw,h,l:48,r:10,t:22,b:34,xmin:0,xmax:3,ymin:1e-6,ymax:10,ylog:true,yt:[1e-6,1e-4,1e-2,1],yfmt:v=>v===1?'1':v===1e-2?'0.01':v===1e-4?'0.0001':'0.000001',yl:'gradient'});b=B.s;
  const gw=B.iw/3;steps.forEach((st,si)=>{const x0=B.X(si);b+=T(x0+gw/2,h-34+14,'step '+st,{a:'middle',fs:11,fill:'var(--mute)'});
    ['base','noresid'].forEach((k,ki)=>{F.grad[k][st].forEach((v,bi)=>{const x=x0+6+ki*(gw-12)/2+bi*((gw-12)/2-4)/6,bw2=Math.max(2,((gw-12)/2-4)/6-1.5);
      const y=B.Y(Math.max(v,1e-6));b+=R(x,y,bw2,B.Y(1e-6)-y,C[k],{op:v<1e-6?.25:.85,rx:1})})})});
  b+=T(B.X(0)+2,14,'each bar: one block, 1 to 6 left to right',{fs:10.5,fill:'var(--mute)'});
  b+=R(B.X(3)-150,6,10,8,C.base)+T(B.X(3)-136,14,'with',{fs:10.5})+R(B.X(3)-96,6,10,8,C.noresid)+T(B.X(3)-82,14,'without',{fs:10.5});
  put(fb,bw,h,b,'Gradient reaching each block at steps 1, 10 and 100, with and without residual connections, seed 0');
  const g=F.grad;el('l4-f1cap').innerHTML='<b>Top:</b> loss on each training batch, every 25 steps, three runs of each kind; the dashed line is the loss of guessing each token by how common it is. <b>Bottom:</b> length of the gradient of each block\'s numbers (log scale), seed 0. Block 1 gets '+fmt(g.base[100][0])+' with residual connections at step 100 and '+(g.noresid[100][0]<1e-6?'under 0.000001':fmt(g.noresid[100][0]))+' without; at step 10 without, block 1 gets '+fmt(g.noresid[10][0])+' and block 6 '+fmt(g.noresid[10][5])+'. At step 1 the model without residual connections gets more ('+fmt(g.noresid[1][0])+' against '+fmt(g.base[1][0])+' at block 1): the collapse comes after training starts.'}

// Fig. 2: robin's stream length after the embedding and each sub-layer, and the length of each write
function f2(){const f=el('l4-f2');if(!f)return;const w=W(f),F=D.f2,n=F.stream.length,h=250;
  const A=axes({w,h,l:36,r:8,t:14,b:58,xmin:0,xmax:n,ymin:0,ymax:90,yt:[0,20,40,60,80],yl:'length'});let b=A.s;const bw=A.iw/n;
  F.stream.forEach((v,i)=>{const x=A.X(i)+bw*.12,ww=bw*.76,kind=i===0?'e':(i%2?'a':'f');b+=R(x,A.Y(v),ww,A.Y(0)-A.Y(v),'var(--c1)',{op:.28});
    if(i>0){const wv=F.write[i];b+=R(x+ww*.25,A.Y(wv),ww*.5,A.Y(0)-A.Y(wv),kind==='a'?C.attn:C.ffn,{op:.9})}
    const lab=i===0?'emb':(i%2?'A':'F')+Math.ceil(i/2);b+=T(x+ww/2,h-58+13,lab,{a:'middle',fs:w<420?8.5:10,fill:'var(--mute)'})});
  b+=T(A.X(0),h-26,w<480?'emb: the row; A1, F1: block 1\'s two layers':'emb: the row; A1, F1: block 1\'s attention and feed-forward layer, and so on',{fs:10.5,fill:'var(--mute)'});
  {const n=w<480,x1=n?62:130,x2=n?160:236;b+=R(A.X(0),h-16,10,8,'var(--c1)',{op:.28})+T(A.X(0)+14,h-8,n?'stream':'the stream after it',{fs:10.5})+R(A.X(0)+x1,h-16,10,8,C.attn)+T(A.X(0)+x1+14,h-8,'attention write',{fs:10.5})+R(A.X(0)+x2,h-16,10,8,C.ffn)+T(A.X(0)+x2+14,h-8,'feed-forward write',{fs:10.5});}
  b+=T(A.X(n)-2,A.Y(F.stream[n-1])-5,fmt(F.stream[n-1]),{a:'end',fs:11,w:700});b+=T(A.X(2)+bw/2,A.Y(F.stream[2])-5,fmt(F.stream[2]),{a:'middle',fs:11,w:700});
  put(f,w,h,b,"Robin's stream length after each layer, and the length of each layer's write");
  el('l4-f2cap').innerHTML='Median over 12,288 held-out tokens. Pale bars: the stream\'s length after each layer; solid bars: the length of what that layer added (orange attention, green feed-forward). The stream: '+F.stream.map(fmt).join(', ')+'. The writes: '+F.write.slice(1).map(fmt).join(', ')+'. Lengths of a sum do not add up: two writes that point different ways partly cancel.'}


// Fig. 3a: one sub-layer, pre-norm and post-norm; 3b: every wren run's held-out loss by recipe
function f3(){const fa=el('l4-f3a'),fb=el('l4-f3b');if(!fa)return;const w=W(fa);let h=190,b='';
  const row=(y,post)=>{const x0=14,x1=w-14,mid=(x0+x1)/2;let s=T(x0,y-34,post?'post-norm: x ← norm(x + f(x))':'pre-norm: x ← x + f(norm(x))',{fs:12,w:700,fill:post?C.post:'var(--c1)'});
    s+=L(x0,y,x1,y,'var(--c1)',{sw:3});s+=T(x0,y+16,'stream in',{fs:10.5,fill:'var(--mute)'})+T(x1,y+16,'stream out',{fs:10.5,a:'end',fill:'var(--mute)'});
    const bx=post?x0+40:x0+50,px=post?mid+10:mid+40;
    // branch: up from the stream, through (norm), layer, back down to +
    s+=L(bx,y,bx,y-22,'var(--mute)')+L(bx,y-22,px,y-22,'var(--mute)')+L(px,y-22,px,y-4,'var(--mute)');
    if(!post){s+=R(bx+8,y-31,44,18,'var(--acc2)',{st:'var(--c1)',rx:4})+T(bx+30,y-18,'norm',{fs:10.5,a:'middle',w:700})}
    s+=R(post?bx+20:bx+64,y-31,46,18,'var(--soft)',{st:'var(--mute)',rx:4})+T(post?bx+43:bx+87,y-18,'layer',{fs:10.5,a:'middle',w:700});
    s+='<circle cx="'+r1(px)+'" cy="'+r1(y)+'" r="7" fill="var(--bg)" stroke="var(--ink)"/>'+T(px,y+4,'+',{fs:12,a:'middle',w:700});
    if(post){s+=R(px+22,y-9,44,18,'var(--acc2)',{st:'var(--c1)',rx:4})+T(px+44,y+4,'norm',{fs:10.5,a:'middle',w:700})}
    return s};
  b+=row(60,false)+row(150,true);put(fa,w,h,b,'One sub-layer in pre-norm and in post-norm');
  const P=D.place,rows=[['base','pre-norm, the course recipe'],['post','post-norm, the course recipe'],['base_w0','pre-norm, no warmup'],['post_w0','post-norm, no warmup'],['base_lr1e-3','pre-norm, learning rate 0.001'],['post_lr1e-3','post-norm, learning rate 0.001'],['post_w1500','post-norm, warmup 1,500 steps']].filter(r=>P[r[0]]&&P[r[0]].length);
  const rh=22;h=rows.length*rh+44;const lw=w<460?150:190;const A=axes({w,h,l:lw,r:12,t:6,b:34,xmin:1.7,xmax:6.3,ymin:0,ymax:1,xt:[2,3,4,5,6],xl:'held-out loss (one dot per run)'});b=A.s;
  b+=L(A.X(6.0055),6,A.X(6.0055),h-34,'var(--mute)',{d:'3 3'});
  rows.forEach(([k,lab],i)=>{const y=12+i*rh+rh/2;b+=T(lw-6,y+4,lab,{a:'end',fs:w<460?10:11,fill:k.startsWith('post')?C.post:'var(--c1)'});b+=L(lw,y,w-12,y,'var(--line)');
    P[k].forEach((v,j)=>{b+='<circle cx="'+r1(A.X(v))+'" cy="'+r1(y+(j%3-1)*3)+'" r="4" fill="'+(k.startsWith('post')?C.post:'var(--c1)')+'" opacity=".8"/>'})});
  put(fb,w,h,b,'Held-out loss of every wren run, pre-norm and post-norm, by training recipe');
  el('l4-f3cap').innerHTML='<b>Top:</b> in pre-norm the main line holds only the addition; in post-norm the stream itself goes through the norm after each addition. <b>Bottom:</b> one dot per wren run (seeds 0, 1, 2, and more for post-norm at the course recipe); the dashed line is 6.005, guessing each token by how common it is. '+rows.map(([k,lab])=>lab+': '+P[k].map(v=>v.toFixed(3)).join(', ')).join('; ')+'.'}


// Fig. 4: the guest's direct pushes on the answer, by block (mean over facts), with the running total; lens rank
function f4(){const f=el('l4-f4');if(!f||!D.facts)return;const w=W(f),F=D.facts,n=24,h=300;
  let cum=F.embed,cs=[cum];for(let i=0;i<n;i++){cum+=F.attn[i]+F.ffn[i];cs.push(cum)}
  const A=axes({w,h:200,l:34,r:8,t:16,b:26,xmin:0,xmax:n,ymin:-1,ymax:24,yt:[0,5,10,15,20],yl:'logit'});let b=A.s;const bw=A.iw/n;
  b+=L(A.X(0),A.Y(0),A.X(n),A.Y(0),'var(--mute)');
  for(let i=0;i<n;i++){const x=A.X(i)+bw*.1,ww=bw*.38;[[F.attn[i],C.attn,0],[F.ffn[i],C.ffn,1]].forEach(([v,c,j])=>{const y0=A.Y(0),y=A.Y(v);b+=R(x+j*ww*1.05,Math.min(y,y0),ww,Math.abs(y-y0),c,{rx:1})});
    if((i+1)%4===0||i===0)b+=T(A.X(i)+bw/2,200-26+13,i+1,{a:'middle',fs:10,fill:'var(--mute)'})}
  b+=PL(cs.map((v,i)=>[A.X(i),A.Y(v)]),'var(--c1)',{sw:2});b+=T(A.X(n)-2,A.Y(cs[n])-6,'running total '+cs[n].toFixed(1),{a:'end',fs:11,w:700,fill:'var(--c1)'});
  b+=T(A.X(0)+2,12,'block',{fs:10.5,fill:'var(--mute)'})+R(A.X(0)+50,4,10,8,C.attn)+T(A.X(0)+64,12,'attention',{fs:10.5})+R(A.X(0)+128,4,10,8,C.ffn)+T(A.X(0)+142,12,'feed-forward',{fs:10.5});
  const B=axes({w,h:100,l:34,r:8,t:206,b:-200+8,xmin:0,xmax:n,ymin:1,ymax:2e5,ylog:true,yt:[1,100,10000],yfmt:v=>v===1?'1':v===100?'100':'10,000'});
  // lens rank panel drawn below (y from 216 to 290)
  const Y2=v=>216+70-(Math.log10(Math.max(1,v))/Math.log10(2e5))*70;let s2=T(34,212,"answer's rank through the lens (median), log scale",{fs:10.5,fill:'var(--mute)'});
  [1,100,10000].forEach(v=>{s2+=L(34,Y2(v),w-8,Y2(v),'var(--line)')+T(30,Y2(v)+4,v===1?'1':v===100?'100':'10,000',{a:'end',fs:10,fill:'var(--mute)'})});
  s2+=PL(F.lens.map((v,i)=>[A.X(i),Y2(v)]),'var(--c4)',{sw:2});
  put(f,w,h,b+s2,"Each block's direct push on the answer, averaged over the guest's facts, with the running total and the answer's rank");
  el('l4-f4cap').innerHTML='Mean over '+F.n+' facts. Bars: each block\'s attention (orange) and feed-forward (green) share of the answer\'s score against the average token, with the final norm\'s divisor held at its end value; line: the running total, from the token\'s row ('+F.embed.toFixed(2)+'). Shares of blocks 17 to 24, attention: '+F.attn.slice(16).map(v=>v.toFixed(2)).join(', ')+'; feed-forward: '+F.ffn.slice(16).map(v=>v.toFixed(2)).join(', ')+'. Bottom: the answer\'s rank among 151,936 tokens read with the logit lens after each block (0 is the row): '+F.lens.map(v=>Math.round(v).toLocaleString('en-US')).join(', ')+'.'}

// Fig. 5: rise in loss with one block removed, robin and the guest; and with k middle blocks removed
function f5(){const f=el('l4-f5');if(!f||!D.removal)return;const w=W(f),Rm=D.removal;let b='',y0=0;
  const panel=(vals,label,top,nb)=>{const h=120;const A=axes({w,h:top+h,l:38,r:8,t:top+16,b:22,xmin:0,xmax:nb,ymin:0.05,ymax:20,ylog:true,yt:[0.1,1,10],yfmt:v=>v===0.1?'0.1':v===1?'1':'10'});
    let s=A.s.replace(/<text[^>]*>[^<]*<\/text>/g,m=>m);s+=T(38,top+11,label,{fs:11.5,w:700});const bw=A.iw/nb;
    vals.forEach((v,i)=>{const y=A.Y(Math.max(v,0.05));s+=R(A.X(i)+bw*.15,y,bw*.7,A.Y(0.05)-y,(i===0||i===nb-1)?'var(--c2)':'var(--c1)',{op:.85});
      if(nb<=8||i===0||(i+1)%4===0)s+=T(A.X(i)+bw/2,top+h-22+13,i+1,{a:'middle',fs:10,fill:'var(--mute)'})});return s};
  b+=panel(Rm.robin,'robin: rise in loss (nats), one block removed',0,8);b+=panel(Rm.guest,'the guest: one block removed',140,24);
  const top=290,h2=120,A=axes({w,h:top+h2,l:38,r:8,t:top+16,b:24,xmin:0,xmax:0.9,ymin:0,ymax:8,yt:[0,2,4,6,8],xt:[0,0.25,0.5,0.75],xfmt:v=>Math.round(v*100)+'%',xl:'share of blocks removed from the middle'});
  b+=A.s+T(38,top+11,'several middle blocks removed together',{fs:11.5,w:700});
  [[Rm.robin_k,8,'var(--c4)','robin'],[Rm.guest_k,24,'var(--c3)','guest']].forEach(([K,nb,c,lab])=>{const pts=K.filter(([k])=>k<nb).map(([k,v])=>[A.X(k/nb),A.Y(Math.min(v,8))]);b+=PL(pts,c,{sw:2});const l=pts[pts.length-1];b+=T(l[0]-4,l[1]-6,lab,{a:'end',fs:11,w:700,fill:c})});
  put(f,w,top+h2,b,'Rise in loss with one block removed, for robin and the guest, and with several middle blocks removed');
  const fx=v=>v.toFixed(2);el('l4-f5cap').innerHTML='Mean over three sets of held-out texts; log scale in the top two panels, orange for the first and last block. Robin, block 1 to 8: '+Rm.robin.map(fx).join(', ')+'. The guest, block 1 to 24: '+Rm.guest.map(fx).join(', ')+'. Swapping neighbours, robin: '+Rm.robin_swap.map(fx).join(', ')+'; the guest: '+Rm.guest_swap.map(fx).join(', ')+'. Several middle blocks removed (number: rise), robin: '+Rm.robin_k.map(([k,v])=>k+': '+fx(v)).join(', ')+'; the guest: '+Rm.guest_k.map(([k,v])=>k+': '+fx(v)).join(', ')+'; robin\'s larger sets would include its first or last block.'}

// Fig. 6: the guest's largest numbers by block, and the attention its first token receives
function f6(){const f=el('l4-f6');if(!f||!D.giant)return;const w=W(f),G=D.giant,n=G.first_max.length;
  const A=axes({w,h:220,l:44,r:8,t:14,b:26,xmin:0,xmax:n-1,ymin:0.005,ymax:5000,ylog:true,yt:[0.01,1,100,1000],yfmt:v=>v>=1000?v.toLocaleString('en-US'):String(v),xt:[0,4,8,12,16,20,24],xl:'after block (0: the row)'});let b=A.s;
  [[G.first_max,'var(--c2)','first token, its largest number'],[G.other_max,'var(--c1)','other tokens, their largest number'],[G.median_entry,'var(--mute)','a typical number (median)']].forEach(([v,c,lab],j)=>{b+=PL(v.map((y,i)=>[A.X(i),A.Y(y)]),c,{sw:2});b+=R(A.X(n>12?6:0),A.Y(0.12)+2+j*13,10,3,c)+T(A.X(n>12?6:0)+14,A.Y(0.12)+7+j*13,lab,{fs:10.5})});
  const t2=246,h2=80,Y=v=>t2+h2-v*h2;let s=T(44,t2-2,'attention later tokens give the first token (mean over heads)',{fs:10.5,fill:'var(--mute)'});
  [0,0.5,1].forEach(v=>{s+=L(44,Y(v),w-8,Y(v),'var(--line)')+T(40,Y(v)+4,v,{a:'end',fs:10,fill:'var(--mute)'})});const bw=A.iw/(n-1);
  G.sink.forEach((v,i)=>{s+=R(A.X(i+1)-bw*.35,Y(v),bw*.7,Y(0)-Y(v),'var(--c4)',{op:.8})});
  put(f,w,t2+h2+6,b+s,"The guest's largest stream numbers by block, and the attention its first token receives");
  el('l4-f6cap').innerHTML='16 held-out stories. Top, log scale: the first token\'s largest number after each block: '+G.first_max.map(fmt).join(', ')+'; other tokens\' largest (the median over tokens): '+G.other_max.map(fmt).join(', ')+'; a typical number: '+G.median_entry.map(v=>v.toFixed(2)).join(', ')+'. Bottom: attention weight on the first token in blocks 1 to 24, from tokens at place 16 and later: '+G.sink.map(v=>v.toFixed(2)).join(', ')+'.'}

// Fig. 7: the relay as a table of probabilities, windows of 3 blocks by where the cut is made
function f7(){const f=el('l4-f7');if(!f||!D.relay)return;const w=W(f),Rl=D.relay,cols=[['ffn_subject','feed-forward off at the subject'],['ffn_others','at as many other tokens'],['ffn_last','at the last token'],['attn_subject','attention last to subject blocked'],['attn_others','last to as many others blocked']];
  const lw=62,cw=(w-lw-8)/cols.length,rh=26,top=78,h=top+Rl.windows.length*rh+8;let b='';
  cols.forEach(([k,lab],j)=>{const x=lw+j*cw+cw/2;const words=lab.split(' ');let line='',ls=[];words.forEach(wd=>{if((line+' '+wd).length>(w<460?11:16)){ls.push(line);line=wd}else line=(line?line+' ':'')+wd});ls.push(line);
    ls.slice(0,5).forEach((t,q)=>{b+=T(x,14+q*12,t,{a:'middle',fs:w<460?9.5:10.5,fill:j<3?C.ffn:C.attn,w:600})})});
  Rl.windows.forEach((wn,i)=>{const y=top+i*rh;const [a,c]=wn.split('-').map(Number);b+=T(lw-6,y+17,'blocks '+(a+1)+'-'+(c+1),{a:'end',fs:10.5,fill:'var(--mute)'});
    cols.forEach(([k],j)=>{const v=Rl.rows[k][i],x=lw+j*cw;b+=R(x+2,y+2,cw-4,rh-4,v<0.5?'var(--c2)':'var(--c1)',{op:Math.max(.08,Math.abs(v-Rl.base)/Rl.base*.9),rx:4})+T(x+cw/2,y+17,v.toFixed(2),{a:'middle',fs:11.5,w:v<0.5?700:400})})});
  put(f,w,h,b,'Probability of the answer with feed-forward layers or attention cut at chosen tokens, by window of three blocks');
  el('l4-f7cap').innerHTML='Probability of the answer\'s first token, mean over '+(D.facts?D.facts.n:58)+' facts; with nothing cut, '+Rl.base.toFixed(2)+'. Each row cuts one window of three blocks; each column a choice of tokens. Darker cells moved further from '+Rl.base.toFixed(2)+'; orange cells are below 0.5.'}

const all=()=>{f1();f2();f3();f4();f5();f6();f7();if(window.L4X)window.L4X.forEach(f=>f())};
RD.onRender(all);RD.onResize(all);all();
})();
