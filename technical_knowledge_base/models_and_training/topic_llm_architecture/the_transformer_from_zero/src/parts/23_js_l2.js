// ---- Lesson 2 (Reading tab): the figures. Data: window.L2D (22_js_l2_data.js, written by src/lesson2/make_l2_data.py). ----
(function(){
const D=window.L2D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="4" paint-order="stroke" stroke-linejoin="round"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#l2ar)"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const DEF='<defs><marker id="l2ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="l2-figsvg" ')};
const pc=v=>(v*100).toFixed(v<.1?1:0)+'%',w_=s=>s.trim()||s,f3=v=>v.toFixed(3);
const QC='var(--c1)',KC='var(--c4)',VC='var(--c3)',AT='var(--c2)',ST='var(--c1)';

// 1. two sentences, two models: the five likeliest next words
function pair(){const f=el('l2-pair');if(!f)return;const w=W(f),nw=w<470,P=D.pair,cols=[['noattn','without attention'],['base','with attention']],rows=[['threw','"… so Tim threw the"'],['ate','"… so Tim ate the"']];
  const gx=nw?6:10,cw=(w-gx)/2,rh=19,bh=5*rh+30;let b='';
  cols.forEach((c,ci)=>{const x=ci*(cw+gx);b+=T(x+2,14,'wren '+c[1],{fs:12.5,w:700,fill:ci?AT:'var(--mute)'});
    rows.forEach((r,ri)=>{const y=26+ri*(bh+8);b+=T(x+2,y+12,r[1],{fs:11.5,fill:'var(--mute)'});const lw=nw?44:56,mx=Math.max(...P.base.threw.concat(P.base.ate,P.noattn.threw).map(t=>t[1]));
      P[c[0]][r[0]].forEach((t,k)=>{const yy=y+20+k*rh,n=w_(t[0]),hot=n==='bone'||n==='fish',bw=(cw-lw-48)*t[1]/mx;b+=T(x+lw-4,yy+12,n,{fs:nw?11:12,a:'end',w:hot?700:400});b+=R(x+lw,yy+2,Math.max(1.5,bw),rh-6,hot?AT:'var(--mute)',{op:hot?.9:.45});b+=T(x+lw+bw+4,yy+12,pc(t[1]),{fs:11})})})});
  put(f,w,26+2*(bh+8),b,'The five likeliest next words after two sentences, for wren without and with attention')}

// 2. one head by hand (stepper)
function toy(i){const f=el('l2-toy');if(!f)return;const t=D.toy.head1,w=W(f),nw=w<470,words=['dog','bone','the'],rows=[[0,2],[2,0],[1,0]];
  const x0=nw?6:10,cw=(w-x0-8)/3,top=30;let b='';
  b+=T(x0,14,i===0?'three words, the last one asking':'the last "the" reads all three',{fs:12,fill:'var(--mute)'});
  words.forEach((wd,k)=>{const x=x0+k*cw+4,c=x+cw/2-4,ask=k===2;
    b+=R(x,top,cw-8,40,ask?'var(--acc2)':'var(--soft)',{st:ask?'var(--acc)':'var(--line)',rx:7})+T(c,top+17,wd,{fs:13.5,a:'middle',w:700})+T(c,top+33,'('+rows[k].join(', ')+')',{fs:12,a:'middle',fill:'var(--mute)'});
    const yk=top+58;
    if(i>=1){b+=T(c,yk+12,'key '+String(t.k[k]).replace('-','−'),{fs:12.5,a:'middle',w:600,fill:KC,cls:i===1?'rd-new':''})+T(c,yk+30,'value '+t.v[k],{fs:12.5,a:'middle',w:600,fill:VC,cls:i===1?'rd-new':''})}
    else b+=R(x+6,yk,cw-20,36,'none',{st:'var(--line)',d:'3 3'});
    const ys=yk+52;
    if(i>=3){const sc=t.scores[2][k];b+=T(c,ys+12,(nw?'':'score ')+'2 × '+String(t.k[k]).replace('-','−')+' = '+String(sc).replace('-','−'),{fs:nw?11.5:12.5,a:'middle',cls:i===3?'rd-new':''})}
    const yw=ys+24,wt=t.weights[2][k];
    if(i>=4){const bh=Math.max(2,70*wt);b+=R(x+cw/2-22,yw+72-bh,36,bh,AT,{op:.85,cls:i===4?'rd-new':''})+T(c,yw+88,wt<.001?wt.toFixed(4):wt.toFixed(3),{fs:12.5,a:'middle',w:600,cls:i===4?'rd-new':''})}
    else b+=R(x+cw/2-22,yw+2,36,70,'none',{st:'var(--line)',d:'3 3'})});
  const yb=top+58+52+24+100;
  if(i>=2){b+=R(x0+2*cw+4,yb,cw-8,26,'none',{st:QC,rx:6,cls:i===2?'rd-new':''})+T(x0+2*cw+cw/2,yb+17,'query 2',{fs:12.5,a:'middle',w:700,fill:QC,cls:i===2?'rd-new':''})}
  if(i>=5){b+=T(x0,yb+17+(nw?32:0),'brings back 0.881 × 2 + 0.119 × 1 = '+f3(t.out[2]),{fs:12.5,w:700,fill:VC,cls:i===5?'rd-new':''})}
  if(i>=6){const y=yb+(nw?64:40);b+=T(x0,y+12,'writes (1.880, 0) into the stream: (1, 0) becomes (2.880, 0)',{fs:nw?11.5:12.5,w:600,fill:AT,cls:'rd-new'})}
  put(f,w,yb+(nw?84:60),b,'One attention head worked by hand, step '+(i+1))}
const ta=el('l2-toy-card')?RD.anim({card:'l2-toy-card',ctl:'l2-toy-ctl',n:7,ms:4400,label:'Step',list:'sx-l2-toy',draw:toy}):null;

// 3a. the masked score matrix and its weights
function mask(){const f=el('l2-mask');if(!f)return;const w=W(f),nw=w<470,t=D.toy.head1,words=['dog','bone','the'],lw=nw?36:44,gw=(w-2*lw-26)/2,cs=Math.min(gw/3,64),top=34;let b='';
  [['scores',t.scores,v=>String(v).replace('-','−')],['weights',t.weights,v=>v<.001&&v>0?v.toFixed(4):v.toFixed(3)]].forEach((g,gi)=>{const x0=lw+gi*(gw+lw+26);b+=T(x0,14,g[0],{fs:12.5,w:700});
    words.forEach((wd,k)=>{b+=T(x0+k*cs+cs/2,top-6,wd,{fs:11.5,a:'middle',fill:'var(--mute)'});b+=T(x0-5,top+k*cs+cs/2+4,wd,{fs:11.5,a:'end',fill:'var(--mute)'})});
    for(let r=0;r<3;r++)for(let c=0;c<3;c++){const hid=c>r,v=g[1][r][c],x=x0+c*cs,y=top+r*cs;
      b+=R(x+1,y+1,cs-2,cs-2,hid?'var(--dim)':gi?AT:'var(--soft)',{op:hid?.6:gi?(.12+.85*v):1,st:'var(--line)',rx:4});
      b+=T(x+cs/2,y+cs/2+4,hid?(gi?'0':'−∞'):g[2](v),{fs:cs<44?11:12.5,a:'middle',w:600})}});
  put(f,w,top+3*cs+6,b,'The toy score matrix with the causal mask, and the weights')}

// 3b. largest weight against head width, with and without the division
function scale(){const f=el('l2-scale');if(!f)return;const w=W(f),nw=w<470,ks=Object.keys(D.rnd),x0=nw?60:74,x1=w-10,rh=36,top=26;let b=T(x0,14,'largest of 128 weights, average',{fs:11.5,fill:'var(--mute)'});
  ks.forEach((k,i)=>{const y=top+i*rh,r=D.rnd[k];b+=T(x0-6,y+19,'width '+k,{fs:12,a:'end',w:600});
    [[r.top_unscaled,'var(--c5)','not divided'],[r.top_scaled,AT,'divided by √'+k]].forEach((q,j)=>{const bw=(x1-x0-70)*q[0];b+=R(x0,y+2+j*15,Math.max(1.5,bw),12,q[1],{op:.85});b+=T(x0+bw+5,y+12+j*15,q[0].toFixed(2)+(i===ks.length-1||nw?'':'  '+q[2]),{fs:11})})});
  const y=top+ks.length*rh+6;b+=R(x0,y,12,12,'var(--c5)')+T(x0+17,y+10,'not divided',{fs:11.5})+R(x0+100,y,12,12,AT)+T(x0+117,y+10,'divided by √(width)',{fs:11.5});
  put(f,w,y+18,b,'Average largest softmax weight over 128 random keys, by head width')}

// 4. robin's last block: where each head looks from the last "the"
function heads(){const f=el('l2-heads');if(!f)return;const w=W(f),nw=w<470,H=D.block8,toks=D.tokens,lw=nw?52:70,cw=(w-lw-4)/H.length,ch=nw?20:22,top=20;let b='';
  H.forEach((r,h)=>{b+=T(lw+h*cw+cw/2,14,'head '+(h+1),{fs:nw?10.5:11.5,a:'middle',fill:h===3?'var(--ink)':'var(--mute)',w:h===3?700:400})});
  toks.forEach((t,j)=>{const y=top+j*ch;b+=T(lw-5,y+ch/2+4,t,{fs:nw?11:12,a:'end',w:t.trim()==='bone'?700:400});
    H.forEach((r,h)=>{const v=r[j];b+=R(lw+h*cw+1,y+1,cw-2,ch-2,AT,{op:Math.min(1,.04+v*1.3),rx:2});if(v>=.25)b+=T(lw+h*cw+cw/2,y+ch/2+4,v.toFixed(2),{fs:nw?10.5:11,a:'middle',w:600,fill:'var(--ink)',halo:1})})});
  put(f,w,top+toks.length*ch+4,b,'Attention weights of the eight heads of robin\'s block 8 from the last token')}

// 5. the shapes of one layer
function shapes(){const f=el('l2-shapes');if(!f)return;const w=W(f),nw=w<470,S=[['x','1, 11, 512',''],['q = x @ Wq.T','1, 11, 512',''],['view','1, 11, 8, 64','h'],['transpose','1, 8, 11, 64','h'],['scores q @ kᵀ','1, 8, 11, 11','h'],['weights @ v','1, 8, 11, 64','h'],['transpose, reshape','1, 11, 512',''],['output projection','1, 11, 512','']];
  const bh=nw?34:36,gap=nw?12:14,bx=nw?118:170,bw=w-bx-6;let b='';
  S.forEach((s,i)=>{const y=6+i*(bh+gap);b+=T(bx-8,y+bh/2+4,s[0],{fs:nw?11:12,a:'end',fill:'var(--mute)'});b+=R(bx,y,bw,bh,s[2]?'var(--soft)':'var(--card)',{st:s[2]?AT:'var(--line)',sw:s[2]?1.6:1,rx:7});
    const parts=s[1].split(', '),y0=y+bh/2+5;
    // draw the shape with the head axis in colour
    let xs=bx+12;b+=T(xs,y0,'(',{fs:13.5,w:600});xs+=6;parts.forEach((p,k)=>{const head=(s[2]&&((s[1].startsWith('1, 8')&&k===1)||(s[1]==='1, 11, 8, 64'&&k===2)));const str=p+(k<parts.length-1?', ':'');b+=T(xs,y0,str,{fs:13.5,w:600,fill:head?AT:'var(--ink)'});xs+=str.length*7.6});b+=T(xs,y0,')',{fs:13.5,w:600});
    if(i<S.length-1)b+=L(bx+bw/2,y+bh,bx+bw/2,y+bh+gap-1,'var(--mute)',{arr:1})});
  put(f,w,6+S.length*(bh+gap)-gap+4,b,'Shapes through one attention layer of robin')}

// 6a. copying: second copy with heads switched off
function copy(){const f=el('l2-copy');if(!f)return;const w=W(f),nw=w<470,C=D.copy,x0=nw?118:168,x1=w-(nw?96:120);let b='';const mx=Math.max(C.g.first,C.r.first)*1.05;
  [['guest',C.g,'12'],['robin',C.r,'3']].forEach((m,mi)=>{const y=6+mi*(nw?150:144);b+=T(2,y+12,m[0]==='guest'?'the guest, Qwen2.5-0.5B':'robin',{fs:12.5,w:700});
    const rows=[['first copy',m[1].first,'var(--mute)'],['second copy',m[1].second,AT],['second, '+m[2]+' best off',m[1].best,'var(--c5)'],['second, '+m[2]+' random off',m[1].rand,'var(--c6)']];
    rows.forEach((r,k)=>{const yy=y+22+k*28,X=v=>x0+(x1-x0)*v/mx;b+=T(x0-6,yy+14,r[0],{fs:nw?11:12,a:'end'});
      if(Array.isArray(r[1])){b+=R(X(0),yy+3,X(r[1][1])-X(0),16,r[2],{op:.35})+R(X(0),yy+3,X(r[1][0])-X(0),16,r[2],{op:.85});b+=T(X(r[1][1])+5,yy+15,r[1][0].toFixed(2)+' (to '+r[1][1].toFixed(2)+')',{fs:11})}
      else{b+=R(X(0),yy+3,X(r[1])-X(0),16,r[2],{op:.85});b+=T(X(r[1])+5,yy+15,r[1].toFixed(2),{fs:11})}})});
  const y=6+2*(nw?150:144)-6;b+=T(2,y,'loss on each copy (lower: easier to guess)',{fs:11.5,fill:'var(--mute)'});
  put(f,w,y+6,b,'Loss on the first and second copy of a repeated random sequence, with copying heads or random heads switched off')}

// 6b. parking: the guest's weight on the first token, block by block
function park(){const f=el('l2-parkfig');if(!f)return;const w=W(f),nw=w<470,G=D.park.g,Rb=D.park.r,x0=36,x1=w-8,h=nw?176:196,y0=26,y1=h-30,X=(i,n)=>x0+(x1-x0)*(i+.5)/n,Y=v=>y1-(y1-y0)*v;let b='';
  [0,.25,.5,.75,1].forEach(v=>{b+=L(x0,Y(v),x1,Y(v))+T(x0-5,Y(v)+4,v.toFixed(2).replace(/0$/,'').replace(/\.0$/,'').replace(/\.$/,''),{fs:11,a:'end',fill:'var(--mute)'})});
  const bw=(x1-x0)/G.length-3;G.forEach((v,i)=>{b+=R(X(i,G.length)-bw/2,Y(v),bw,y1-Y(v),AT,{op:.85,rx:2});if(i%(nw?4:2)===0||i===G.length-1)b+=T(X(i,G.length),y1+14,String(i+1),{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T(x0,14,'average weight on the first token, by block (the guest)',{fs:11.5,fill:'var(--mute)'})+T((x0+x1)/2,h-4,'block',{fs:11.5,a:'middle',fill:'var(--mute)'});
  // robin, for comparison
  const y2=h+18,h2=nw?96:104,yy1=y2+h2-26,YY=v=>yy1-(yy1-y2-18)*v,bw2=(x1-x0)/Rb.length-6;b+=T(x0,y2+8,'robin: the same, on its start token',{fs:11.5,fill:'var(--mute)'});
  [0,.5,1].forEach(v=>{b+=L(x0,YY(v),x1,YY(v))+T(x0-5,YY(v)+4,String(v),{fs:11,a:'end',fill:'var(--mute)'})});
  Rb.forEach((v,i)=>{b+=R(X(i,Rb.length)-bw2/2,YY(v),bw2,yy1-YY(v),'var(--c6)',{op:.85,rx:2})+T(X(i,Rb.length),yy1+14,String(i+1),{fs:11,a:'middle',fill:'var(--mute)'})});
  put(f,w,yy1+20,b,'Average attention weight on the first token, by block, for the guest and for robin')}

const all=()=>{pair();mask();scale();heads();shapes();copy();park()};
RD.onRender(all,'t-read');RD.onResize(()=>{all();if(ta)ta.redraw()},'t-read');
})();
