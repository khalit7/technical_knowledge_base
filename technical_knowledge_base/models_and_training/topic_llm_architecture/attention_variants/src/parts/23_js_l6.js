// ---- Lesson 6 (Reading tab): the 2D figures. Data: window.L6D (22_js_l6_data.js, written by src/lesson6/make_l6_data.py). Fig. 4 is the 3D stage 44_js_sc_mla.js. ----
(function(){
const D=window.L6D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(String(s))+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r1(r)+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const P=(pts,c,o)=>{o=o||{};return '<polyline points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="l6-figsvg" ')};
const QC='var(--c1)',KC='var(--c4)',VC='var(--c3)',AC='var(--acc)',MU='var(--mute)';
const n0=x=>String(x).replace('-','−'),f3=v=>v.toFixed(3),int=v=>v.toLocaleString('en-US');

// 1. numbers kept per token per layer, against the token vector's width
function size(){const f=el('l6-size');if(!f)return;const w=W(f),nw=w<470,S=D.sizes,mx=Math.max(...S.map(s=>Math.max(s.kept,s.row)));
  const lw=nw?96:128,x0=lw,x1=w-46,rh=nw?44:40;let b='',y=8;
  S.forEach((s,i)=>{const X=v=>x0+(x1-x0)*v/mx;b+=T(lw-8,y+15,s.name,{fs:nw?11.5:12.5,a:'end',w:600});if(s.note)b+=T(lw-8,y+30,s.note,{fs:11,a:'end',fill:MU});
    b+=R(x0,y+4,X(s.kept)-x0,18,s.hyp?'none':KC,{op:s.hyp?1:.8,st:s.hyp?KC:null,d:s.hyp?'4 3':null})+T(X(s.kept)+5,y+17,int(s.kept),{fs:12,w:600});
    b+=L(X(s.row),y,X(s.row),y+28,'var(--ink)',{sw:2})+T(X(s.row),y+40,'vector '+int(s.row),{fs:11,a:'middle',fill:MU});y+=rh+14});
  put(f,w,y,b,'Numbers kept per token per layer against the width of the token vector')}

// 2. MQA by hand (stepper): two heads, one shared key and value per word
const TOY=D.toy;
function mqa(i){const f=el('l6-mqa-fig');if(!f)return;const w=W(f),nw=w<470,words=['dog','bone','the'],rows=[[0,2],[2,0],[1,0]],M=TOY.mqa;
  const x0=nw?6:10,cw=(w-x0-8)/3,top=24;let b=T(x0,14,['three words; "the" asks','head 1 asks with query 2','head 2 asks the same keys with −2','head 2 brings back the shared values','head C (lesson 2) is gone'][i],{fs:12,fill:MU});
  words.forEach((wd,k)=>{const x=x0+k*cw+4,c=x+cw/2-4,ask=k===2;
    b+=R(x,top,cw-8,38,ask?'var(--acc2)':'var(--soft)',{st:ask?AC:'var(--line)',rx:7})+T(c,top+16,wd,{fs:13.5,a:'middle',w:700})+T(c,top+32,'('+rows[k].join(', ')+')',{fs:12,a:'middle',fill:MU});
    const yk=top+48;b+=R(x+4,yk,cw-16,40,'none',{st:'var(--line)',rx:6})+T(c,yk+16,'key '+n0(M.head1.k[k]),{fs:12.5,a:'middle',w:600,fill:KC})+T(c,yk+33,'value '+M.head1.v[k],{fs:12.5,a:'middle',w:600,fill:VC});
    [['head1',1],['head2',2]].forEach(([h,n],j)=>{const yb=yk+52+j*96,on=(n===1&&i>=1)||(n===2&&i>=2),wt=M[h].weights_last[k];
      if(on){const bh=Math.max(2,52*wt);b+=R(c-16,yb+58-bh,32,bh,n===1?QC:'var(--c2)',{op:.85,cls:((n===1&&i===1)||(n===2&&i===2))?'rd-new':''})+T(c,yb+72,wt<.001?wt.toFixed(4):wt.toFixed(3),{fs:12,a:'middle',w:600})}
      else b+=R(c-16,yb+6,32,52,'none',{st:'var(--line)',d:'3 3'})});});
  const yq=top+48+52;[['head1',1,'query 2'],['head2',2,'query −2']].forEach(([h,n,q],j)=>{const y=yq+j*96+90;
    b+=T(x0,y,'head '+n+' ('+q+')',{fs:12,w:700,fill:n===1?QC:'var(--c2)'});
    if((n===1&&i>=1)||(n===2&&i>=3))b+=T(x0+(nw?100:120),y,'brings back '+f3(M[h].out_last),{fs:12,w:600,fill:VC,cls:(n===2&&i===3)||(n===1&&i===1)?'rd-new':''})});
  if(i>=4)b+=T(x0,yq+2*96+92,'head C brought back 0.667 of dog\'s second number: no shared value holds it',{fs:nw?11:12,w:600,fill:'var(--bad)',cls:'rd-new'});
  put(f,w,yq+2*96+100,b,'Multi-query attention worked by hand, step '+(i+1))}
const ma=el('l6-mqa-card')?RD.anim({card:'l6-mqa-card',ctl:'l6-mqa-ctl',n:5,ms:4600,label:'Step',list:'sx-l6-mqa',draw:mqa}):null;

// 3. the guest's groups: 14 query heads wired to 2 key-value heads
function groups(){const f=el('l6-groups');if(!f)return;const w=W(f),nw=w<470,G=D.guest,H=G.heads,K=G.kv_heads,g=H/K;
  const x0=12,x1=w-12,dx=(x1-x0)/H,yq=34,yk=150;let b=T(x0,14,H+' query heads',{fs:12,w:600,fill:QC});
  for(let h=0;h<H;h++){const x=x0+dx*(h+.5),kx=x0+(x1-x0)*(Math.floor(h/g)+.5)/K;b+=L(x,yq+10,kx,yk-14,Math.floor(h/g)?'var(--c2)':QC,{op:.55,sw:1.5})+C(x,yq,Math.min(10,dx*.36),Math.floor(h/g)?'var(--c2)':QC,{op:.9})+T(x,yq+4,h+1,{fs:nw?9.5:11,a:'middle',fill:'var(--card)',w:700})}
  for(let k=0;k<K;k++){const kx=x0+(x1-x0)*(k+.5)/K,bw=Math.min(150,(x1-x0)/K-20);b+=R(kx-bw/2,yk-14,bw/2-2,30,KC,{op:.85,rx:5})+T(kx-bw/4-1,yk+5,'key',{fs:12,a:'middle',fill:'var(--card)',w:700})+R(kx+2,yk-14,bw/2-2,30,VC,{op:.85,rx:5})+T(kx+bw/4+1,yk+5,'value',{fs:12,a:'middle',fill:'var(--card)',w:700})+T(kx,yk+34,'key-value head '+(k+1)+': 64 + 64',{fs:11.5,a:'middle',fill:MU})}
  b+=T(x0,yk+62,'kept per token per layer: '+K+' × 2 × 64 = '+(K*128)+' numbers',{fs:12,w:600})+T(x0,yk+80,'without sharing: '+H+' × 2 × 64 = '+int(H*128),{fs:12,fill:MU});
  put(f,w,yk+90,b,'The guest: 14 query heads in 2 groups of 7, each group reading one key-value head')}

// 4. what sharing costs: wren runs (3 seeds each) and uptraining
function cost(){const f=el('l6-costfig');if(!f)return;const w=W(f),nw=w<470,V=D.runs;const ks=V.map(v=>v.losses).flat(),lo=Math.min(...ks),hi=Math.max(...ks),pad=(hi-lo)*.25+.002;
  const lw=nw?118:150,x0=lw,x1=w-14,X=v=>x0+(x1-x0)*(v-(lo-pad))/((hi+pad)-(lo-pad)),rh=34;let b='',y=22;
  b+=T(x0,12,'held-out loss (lower is better)',{fs:11.5,fill:MU});
  const tk=[];for(let t=Math.ceil((lo-pad)*100)/100;t<=hi+pad;t+=.01)tk.push(t);const st=Math.max(1,Math.ceil(tk.length/(nw?4:6)));
  tk.forEach((t,j)=>{if(j%st)return;b+=L(X(t),y-2,X(t),y+V.length*rh,'var(--line)',{op:.6})+T(X(t),y+V.length*rh+14,t.toFixed(2),{fs:11,a:'middle',fill:MU})});
  V.forEach(v=>{b+=T(lw-8,y+13,v.name,{fs:12,a:'end',w:600})+T(lw-8,y+27,'keeps '+v.kept,{fs:11,a:'end',fill:MU});
    const m=v.losses.reduce((a,c)=>a+c,0)/v.losses.length;b+=L(X(Math.min(...v.losses)),y+12,X(Math.max(...v.losses)),y+12,KC,{sw:2,op:.5});
    v.losses.forEach(l=>{b+=C(X(l),y+12,4,KC,{op:.85})});b+=L(X(m),y+3,X(m),y+21,'var(--ink)',{sw:2});y+=rh});
  put(f,w,y+22,b,'Held-out loss of wren with different numbers of key-value heads, three runs each')}
function up(){const f=el('l6-up');if(!f)return;const w=W(f),nw=w<470,U=D.up,mx=Math.max(...U.map(u=>Math.max(u.before,u.after)));
  const lw=nw?92:120,x0=lw,x1=w-(nw?46:140),X=v=>x0+(x1-x0)*v/mx,rh=46;let b='',y=6;
  U.forEach(u=>{b+=T(lw-8,y+14,u.name,{fs:12,a:'end',w:600});b+=R(x0,y+3,X(u.before)-x0,14,'var(--bad)',{op:.55})+T(X(u.before)+4,y+14,f3(u.before)+(nw?'':' converted'),{fs:11.5});
    b+=R(x0,y+20,X(u.after)-x0,12,KC,{op:.85})+T(X(u.after)+4,y+30,f3(u.after)+(nw?'':' after '+D.up_steps+' steps'),{fs:11.5});
    if(u.after_hi!=null)b+=R(x0,y+35,X(u.after_hi)-x0,12,KC,{op:.4})+T(X(u.after_hi)+4,y+45,f3(u.after_hi)+(nw?'':' at the peak rate'),{fs:11.5});y+=rh+12});
  put(f,w,y,b,'Uptraining: wren converted from MHA, before and after a few more steps')}

// 5. how many directions of the keys and values are needed
function rank(){const f=el('l6-rank');if(!f)return;const w=W(f),nw=w<520,K=D.rank,pan=[['robin','robin: 1,024 kept per layer'],['guest','the guest: 256 kept per layer']];
  const gw=nw?w-12:(w-26)/2,gh=190;let b='';
  pan.forEach(([k,ttl],pi)=>{const ox=nw?6:6+pi*(gw+14),oy=nw?pi*(gh+40):0,Rk=K[k],rs=Rk.ranks,ls=rs.map(r=>Rk.loss[r]),lo=Rk.full,hi=Math.max(...ls),
      x0=ox+40,x1=ox+gw-8,y0=oy+28,y1=oy+gh-26,lx=r=>x0+(x1-x0)*Math.log2(r/rs[0])/Math.log2(rs[rs.length-1]/rs[0]),ly=v=>y1-(y1-y0)*(v-lo+.02)/(hi-lo+.04);
    b+=T(ox,oy+14,ttl,{fs:12,w:700});
    [lo,(lo+hi)/2,hi].forEach(v=>{b+=L(x0,ly(v),x1,ly(v),'var(--line)',{op:.6})+T(x0-4,ly(v)+4,v.toFixed(2),{fs:11,a:'end',fill:MU})});
    b+=L(x0,ly(lo),x1,ly(lo),'var(--ink)',{d:'5 4'});
    b+=P(rs.map(r=>[lx(r),ly(Rk.loss[r])]),KC,{sw:2.2});rs.forEach(r=>{b+=C(lx(r),ly(Rk.loss[r]),3.6,KC)+T(lx(r),y1+16,r,{fs:11,a:'middle',fill:MU})});
    b+=T((x0+x1)/2,y1+30,'directions kept, r',{fs:11,a:'middle',fill:MU})});
  put(f,w,nw?2*(gh+40):gh+14,b,'Held-out loss against the number of directions of keys and values kept, robin and the guest')}

// 7. overlap by layer, and the swap test
function overlap(){const f=el('l6-overlap');if(!f)return;const w=W(f),O=D.overlap,n=O.same.length,mx=Math.max(...O.same,...O.diff),x0=36,x1=w-10,y0=10,y1=170,X=i=>x0+(x1-x0)*i/(n-1),Y=v=>y1-(y1-y0)*v/Math.max(.1,Math.ceil(mx*10)/10);
  let b='';[0,Math.ceil(mx*10)/20,Math.ceil(mx*10)/10].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)',{op:.6})+T(x0-4,Y(v)+4,v.toFixed(2),{fs:11,a:'end',fill:MU})});
  b+=P(O.diff.map((v,i)=>[X(i),Y(v)]),MU,{sw:2,d:'5 3'})+P(O.same.map((v,i)=>[X(i),Y(v)]),AC,{sw:2.4});
  [1,6,12,18,24].forEach(l=>{b+=T(X(l-1),y1+15,l,{fs:11,a:'middle',fill:MU})});b+=T((x0+x1)/2,y1+29,'layer',{fs:11,a:'middle',fill:MU});
  b+=T(X(n-1),Y(O.same[n-1])-8,'same group',{fs:11.5,a:'end',w:600,fill:AC})+T(X(n-1),Y(O.diff[n-1])+16,'different groups',{fs:11.5,a:'end',fill:MU});
  put(f,w,y1+36,b,'Overlap of attention weights between heads of the same group and of different groups, by layer of the guest')}
function swap(){const f=el('l6-swap');if(!f)return;const w=W(f),nw=w<470,S=D.swap,names=['its groupmate','other group','switched off'],mx=Math.max(...S.a,...S.b);
  const lw=nw?92:110,x0=lw,x1=w-56,X=v=>x0+(x1-x0)*v/mx,rh=38;let b='',y=4;
  names.forEach((nm,i)=>{b+=T(lw-8,y+18,nm,{fs:12,a:'end',w:600});b+=R(x0,y+2,X(S.a[i])-x0,13,i===0?AC:i===1?MU:'var(--bad)',{op:.85})+T(X(S.a[i])+4,y+13,S.a[i].toFixed(4),{fs:11})+R(x0,y+18,X(S.b[i])-x0,13,i===0?AC:i===1?MU:'var(--bad)',{op:.45})+T(X(S.b[i])+4,y+29,S.b[i].toFixed(4),{fs:11});y+=rh});
  b+=T(x0,y+12,'dark: first 24 stories; light: the other 24 (the repeat)',{fs:11,fill:MU});
  put(f,w,y+18,b,'Average rise of the loss when a head is replaced by its groupmate, by a head of the other group, or switched off')}

const all=()=>{size();groups();cost();up();rank();overlap();swap()};
RD.onRender(all,'t-read');RD.onResize(()=>{all();if(ma)ma.redraw()},'t-read');
})();
