// ---- Lesson 10 (Reading tab): the figures. Data: window.L10D (22_js_l10_data.js, written by src/lesson10/make_l10_data.py). ----
(function(){
const D=window.L10D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const P=(pts,c,o)=>{o=o||{};return '<polyline fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+' points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'"/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="l10-figsvg" ')};
const ST='var(--c1)',CA='var(--c2)',MU='var(--mute)',GR='var(--c3)',PU='var(--c4)';
const pct=a=>Math.round(a*100)+'%',mib=x=>(x>=100?Math.round(x):x>=10?Math.round(x*10)/10:Math.round(x*100)/100).toLocaleString('en-US')+' MiB';
const strip=(x,y,w,h,pat,o)=>{o=o||{};const n=pat.length,bw=w/n;let b='';for(let i=0;i<n;i++)b+=R(x+i*bw+0.5,y,Math.max(1,bw-1),h,pat[i]==='a'?CA:ST,{rx:o.rx==null?2:o.rx,op:pat[i]==='a'?1:(o.fop||0.55)});return b};

// 0. lesson 9's copying test, rerun: Pythia-160M, Mamba-130M (and Granite in section 6)
function copy(){const f=el('l10-copy');if(!f)return;const M=['pythia','mamba'].map(k=>D.three[k]).filter(Boolean);if(!M.length)return;
  const w=W(f),h=Math.round(Math.min(250,w*0.56)),ml=44,mr=10,mt=26,mb=36,Ls=M[0].copy.map(c=>c.L),gw=(w-ml-mr)/Ls.length,bw=Math.min(46,gw/3);let b='';
  const Y=a=>mt+(1-a)*(h-mt-mb);[0,0.5,1].forEach(v=>{b+=L(ml,Y(v),w-mr,Y(v),'var(--line)',{d:'2 3'})+T(ml-5,Y(v)+4,pct(v),{fs:11,a:'end',fill:MU})});
  b+=T(6,14,'share of the second copy predicted exactly',{fs:12,fill:MU});
  Ls.forEach((Lx,i)=>{const cx=ml+gw*(i+0.5);b+=T(cx,h-mb+15,Lx.toLocaleString('en-US')+' tokens',{fs:11.5,a:'middle',fill:MU});
    M.forEach((m,j)=>{const c=m.copy[i],x=cx+(j?2:-bw-2),col=j?ST:CA;b+=R(x,Y(c.acc),bw,Y(0)-Y(c.acc),col,{rx:2});b+=T(x+bw/2,Y(c.acc)-4,pct(c.acc),{fs:11.5,a:'middle',w:700,fill:col})})});
  b+=R(ml,h-12,10,10,CA,{rx:2})+T(ml+14,h-3,'Pythia-160M, attention',{fs:11.5})+R(ml+170,h-12,10,10,ST,{rx:2})+T(ml+184,h-3,'Mamba-130M, fixed-size',{fs:11.5});
  put(f,w,h+4,b,'Copying a repeated random text: Pythia-160M against Mamba-130M')}

// 1. the guest redrawn as a hybrid: which layers keep a cache, and how much at each length
const G=D.cache&&D.cache.guest,STEPS=[0,1024,32768,131072,98];
const PATS=[['as built: all attention',[...Array(24)].map(()=>'a').join('')],['1 in 4',[...Array(24)].map((_,i)=>(i+1)%4===0?'a':'f').join('')],['1 in 8',[...Array(24)].map((_,i)=>(i+1)%8===0?'a':'f').join('')]];
function stackfig(i){const f=el('l10-stackfig');if(!f||!G)return;const w=W(f),rowh=66,h=40+rowh*3+34,ml=8,mr=8,sw=Math.min(250,(w-ml-mr)*0.44),bx=ml+sw+16,bwid=w-bx-mr-62;let b='';
  const Tn=STEPS[i],per=G.bytes_per_token_per_layer,fx=G.fixed_bytes_per_layer,MB=1048576;
  b+=T(ml,16,i===0?'the guest\'s 24 blocks, three ways':(i===4?'1 in 4 at about 98 tokens: cache = fixed memory':'memory kept at '+Tn.toLocaleString('en-US')+' tokens'),{fs:13,w:700});
  const vals=PATS.map(([n,p])=>{const na=[...p].filter(c=>c==='a').length,nf=24-na;return {n,p,c:na*per*Tn/MB,f:nf*fx/MB}});
  const mx=Math.max(...vals.map(v=>v.c+v.f),1e-9);
  vals.forEach((v,k)=>{const y=34+k*rowh;b+=T(ml,y+12,v.n,{fs:12,w:600});b+=strip(ml,y+20,sw,22,v.p);
    if(i>0){const sc=bwid/mx,cw=v.c*sc,fw=Math.max(v.f>0?2:0,v.f*sc);b+=R(bx,y+20,cw,22,CA,{cls:'rd-new'})+R(bx+cw,y+20,fw,22,ST,{op:.7,cls:'rd-new'});
      b+=T(bx+cw+fw+5,y+36,mib(v.c+v.f),{fs:12,w:700});
      b+=T(bx,y+56,(v.c?'cache '+mib(v.c):'')+(v.f?(v.c?' + ':'')+'fixed '+mib(v.f):''),{fs:11,fill:MU})}
    else b+=T(bx,y+36,[...v.p].filter(c=>c==='a').length+' attention, '+[...v.p].filter(c=>c==='f').length+' fixed-size',{fs:12,fill:MU})});
  b+=R(ml,h-14,10,10,CA,{rx:2})+T(ml+14,h-5,'attention: keeps a cache',{fs:11.5})+R(ml+178,h-14,10,10,ST,{rx:2,op:.55})+T(ml+192,h-5,'fixed-size: a state',{fs:11.5});
  put(f,w,h,b,'The guest as built and redrawn as two hybrids, with the memory each keeps')}
const aS=el('l10-stack-card')?RD.anim({card:'l10-stack-card',ctl:'l10-stack-ctl',n:5,ms:4600,label:'Step',list:'sx-stack',draw:stackfig}):null;

// 2. wren: held-out loss per pattern (3 seeds) and the name test by distance
const WN=D.wren||{},WCOL={attn:CA,gate:ST,r4:GR,r8mid:PU,r8first:'var(--c5)',r8last:'var(--c6)'};
function lossDots(f,keys,title){const w=W(f),nar=w<520,rows=keys.filter(k=>WN[k]),h=34+rows.length*30+28,ml=nar?118:190,mr=16;if(!rows.length)return;
  const all=rows.flatMap(k=>WN[k].runs.map(r=>r.heldout)),lo=Math.floor((Math.min(...all)-0.004)*100)/100,hi=Math.ceil((Math.max(...all)+0.004)*100)/100;
  const X=v=>ml+(v-lo)/(hi-lo)*(w-ml-mr);let b=T(6,14,title,{fs:12,fill:MU});
  for(let v=lo,i=0;v<=hi+1e-9;v+=0.01,i++){b+=L(X(v),26,X(v),h-24,'var(--line)',{d:'2 3'});if(!nar||i%2===0)b+=T(X(v),h-10,v.toFixed(2),{fs:11,a:'middle',fill:MU})}
  rows.forEach((k,i)=>{const y=40+i*30,rs=WN[k].runs,m=rs.reduce((a,r)=>a+r.heldout,0)/rs.length;b+=T(6,y+4,WN[k].label,{fs:12,w:600});
    if(!nar)b+=strip(ml-62,y-6,48,12,WN[k].pattern,{rx:1});
    b+=L(X(m),y-9,X(m),y+9,WCOL[k]||'var(--ink)',{sw:3});rs.forEach(r=>{b+=C(X(r.heldout),y,4,WCOL[k]||'var(--ink)',{op:.75})});
    b+=T(Math.min(X(m)+8,w-mr-30),y-10,m.toFixed(3),{fs:11,fill:MU})});
  put(f,w,h,b,title)}
function wren(){const f=el('l10-wrenloss');if(f)lossDots(f,['attn','gate','r4','r8mid'],'held-out loss (nats per token), 3 seeds: lower is better');
  const g=el('l10-wrennames');if(!g)return;const ks=['attn','gate','r4','r8mid'].filter(k=>WN[k]&&WN[k].names);if(!ks.length)return;
  const w=W(g),h=Math.round(Math.min(260,w*0.58)),ml=40,mr=96,mt=24,mb=34,ds=WN[ks[0]].names.map(n=>n.d);
  const mx=Math.ceil(Math.max(...ks.flatMap(k=>WN[k].names.map(n=>n.hi)))),mn=Math.floor(Math.min(...ks.flatMap(k=>WN[k].names.map(n=>n.lo)))),X=d=>ml+(d-ds[0])/(ds[ds.length-1]-ds[0])*(w-ml-mr),Y=v=>mt+(1-(v-mn)/(mx-mn))*(h-mt-mb);let b='';
  for(let v=mn;v<=mx;v+=1){b+=L(ml,Y(v),w-mr,Y(v),'var(--line)',{d:'2 3'})+T(ml-5,Y(v)+4,String(v),{fs:11,a:'end',fill:MU})}
  ds.forEach(d=>{b+=T(X(d),h-mb+15,String(d),{fs:11,a:'middle',fill:MU})});b+=T(ml+(w-ml-mr)/2,h-4,'tokens between the name and its second use',{fs:11.5,a:'middle',fill:MU});
  b+=T(4,14,'name recall benefit, nats (higher: more use)',{fs:12,fill:MU});
  const labs=[];ks.forEach((k,j)=>{const c=WCOL[k],N=WN[k].names;N.forEach(n=>{b+=L(X(n.d)+(j-1.5)*3,Y(n.lo),X(n.d)+(j-1.5)*3,Y(n.hi),c,{sw:2})});b+=P(N.map(n=>[X(n.d),Y(n.benefit)]),c,{sw:2.5});N.forEach(n=>{b+=C(X(n.d),Y(n.benefit),3,c)});
    const ln=N[N.length-1];labs.push({y:Y(ln.benefit)+4,t:WN[k].label,c})});
  labs.sort((a,c)=>a.y-c.y);for(let i=1;i<labs.length;i++)if(labs[i].y-labs[i-1].y<14)labs[i].y=labs[i-1].y+14;labs.forEach(l=>{b+=T(w-mr+6,l.y,l.t,{fs:11.5,w:600,fill:l.c})});
  put(g,w,h,b,'Name recall benefit by distance for four wren designs')}

// 3. ratio: Kimi Linear's sweep, and wren
function ratio(){const f=el('l10-ratiofig');if(!f||!D.kimi)return;const w=W(f),h=Math.round(Math.min(250,w*0.56)),half=(w-20)/2,mt=26,mb=40;let b='';
  const pan=(x0,pw,pts,lo,hi,yl,fmt,title)=>{const ml=x0+38,mr=x0+pw-14,X=s=>ml+(s>0?-Math.log2(s):5)/5*(mr-ml),Y=v=>mt+(1-(v-lo)/(hi-lo))*(h-mt-mb);let s=T(x0+2,14,title,{fs:12,w:700});
    yl.forEach(v=>{s+=L(ml,Y(v),mr,Y(v),'var(--line)',{d:'2 3'})+T(ml-4,Y(v)+4,fmt(v),{fs:10.5,a:'end',fill:MU})});
    pts.forEach(p=>{s+=T(X(p.share),h-mb+14,p.lab,{fs:10.5,a:'middle',fill:MU});(p.each||[p.v]).forEach(v=>{s+=C(X(p.share),Y(v),p.each?3:4,p.c||'var(--ink)',{op:p.each?.7:1})});
      if(p.each)s+=L(X(p.share)-8,Y(p.v),X(p.share)+8,Y(p.v),p.c,{sw:3})});
    s+=T(ml+(mr-ml)/2,h-mb+28,'share of mixing layers that are attention',{fs:10.5,a:'middle',fill:MU});
    s+=P(pts.map(p=>[X(p.share),Y(p.v)]),'var(--mute)',{sw:1.2,d:'3 3'});return s};
  const kp=D.kimi.map(k=>({share:k.share,v:k.ppl,lab:k.share===1?'all':(k.share===.5?'1/2':'1/'+Math.round(1/k.share)),c:k.share===1?CA:'var(--ink)'}));
  b+=pan(0,half,kp,5.6,5.85,[5.6,5.7,5.8],v=>v.toFixed(1),'Kimi Linear, perplexity');
  const wk=[['attn',1],['r4',.25],['r8mid',.125],['gate',0]].filter(([k])=>WN[k]);
  if(wk.length){const wp=wk.map(([k,s])=>{const rs=WN[k].runs.map(r=>r.heldout);return {share:s,v:rs.reduce((a,x)=>a+x,0)/rs.length,each:rs,c:WCOL[k],lab:s===1?'all':(s===0?'none':'1/'+Math.round(1/s))}});
    const all=wp.flatMap(p=>p.each),lo=Math.floor((Math.min(...all)-0.005)*100)/100,hi=Math.ceil((Math.max(...all)+0.005)*100)/100,yl=[];for(let v=lo;v<=hi+1e-9;v+=0.01)yl.push(v);
    b+=pan(half+20,half,wp,lo,hi,yl,v=>v.toFixed(2),'our wren, held-out loss')}
  put(f,w,h,b,'Loss against the share of attention layers: Kimi Linear and wren')}

// 4. placement: released patterns, then wren's three placements
function place(){const f=el('l10-placefig');if(!f||!D.configs)return;const w=W(f),ml=8,lw=Math.min(150,w*0.34),sx=ml+lw,sw=w-sx-8;
  const rows=[['Kimi Linear 48B','moonshotai/Kimi-Linear-48B-A3B-Instruct'],['Qwen3-Next 80B','Qwen/Qwen3-Next-80B-A3B-Instruct'],['Waleffe et al. 8B','Waleffe et al. 2024, Mamba-2-Hybrid 8B'],['Jamba 52B','ai21labs/Jamba-v0.1'],['MiniMax-01 456B','MiniMaxAI/MiniMax-Text-01'],['Granite 4.0-H 350M','ibm-granite/granite-4.0-h-350m-base'],['Granite 4.0-H 1B','ibm-granite/granite-4.0-h-1b-base']].filter(r=>D.configs[r[1]]);
  const wr=[['r8first','wren, block 1'],['r8mid','wren, block 5'],['r8last','wren, block 8']].filter(r=>WN[r[0]]);
  const h=20+rows.length*26+(wr.length?34+wr.length*26:0)+6;let b=T(ml,13,'first block',{fs:11,fill:MU})+T(w-8,13,'last block',{fs:11,a:'end',fill:MU});
  rows.forEach(([lab,k],i)=>{const y=22+i*26,c=D.configs[k];b+=T(ml,y+13,lab,{fs:12,w:600});b+=strip(sx,y+2,sw,16,c.pattern,{rx:1});
    b+=T(sx+sw,y+13,'',{})});
  if(wr.length){let y0=22+rows.length*26+10;b+=T(ml,y0+8,'wren, 1 in 8 (held-out loss, mean of 3)',{fs:11.5,w:700,fill:MU});
    wr.forEach(([k,lab],i)=>{const y=y0+16+i*26,rs=WN[k].runs,m=rs.reduce((a,r)=>a+r.heldout,0)/rs.length;b+=T(ml,y+13,lab,{fs:12,w:600});
      const s2=Math.min(sw*0.55,220);b+=strip(sx,y+2,s2,16,WN[k].pattern,{rx:2});b+=T(sx+s2+8,y+14,m.toFixed(3),{fs:12})})}
  put(f,w,h,b,'Where released hybrids and our wren put their attention layers')}

// 5. local and global: memory at 32,768 and 131,072 tokens for the guest redrawn
function local(){const f=el('l10-localfig');if(!f||!D.cache||!D.cache.local_global)return;const w=W(f),G=D.cache.guest.rows,LG=D.cache.local_global;
  const rows=[{n:'as built: all global',c:G[0].cache_mib_32768,c2:G[0].cache_mib_131072,col:CA},{n:'Gemma 2: 1 local : 1 global, window 4,096',c:LG[0].total_mib_32768,c2:LG[0].total_mib_131072,col:GR},
    {n:'Gemma 3: 5 local : 1 global, window 1,024',c:LG[1].total_mib_32768,c2:LG[1].total_mib_131072,col:GR},{n:'hybrid, 1 attention in 4',c:G[1].total_mib_32768,c2:G[1].total_mib_131072,col:ST}];
  const ml=8,h=26+rows.length*46+10,mx=Math.max(...rows.map(r=>r.c2)),bw=w-ml-8;let b=T(ml,14,'memory for one conversation, the guest redrawn',{fs:12,fill:MU});
  rows.forEach((r,i)=>{const y=26+i*46;b+=T(ml,y+11,r.n,{fs:12,w:600});const a=r.c/mx*bw,c=r.c2/mx*bw;
    b+=R(ml,y+16,c,10,r.col,{op:.35})+R(ml,y+28,a,10,r.col);const lab=(x,yy,t,o)=>x+120>w?T(x-5,yy,t,Object.assign({a:'end'},o)):T(x+5,yy,t,o);b+=lab(ml+c,y+25,mib(r.c2)+' at 131,072',{fs:11,fill:c>w-130?'var(--ink)':MU})+lab(ml+a,y+37,mib(r.c)+' at 32,768',{fs:11})});
  put(f,w,h,b,'Memory kept by local and global layers against a hybrid')}

// 6. what the attention layers do: wren 1 in 4, Granite
function heads(){const f=el('l10-headsfig');if(!f||!D.r4_heads)return;const w=W(f),ks=Object.keys(D.r4_heads).sort((a,b)=>a-b),nh=D.r4_heads[ks[0]][0].length,ns=D.r4_heads[ks[0]].length;
  const ml=108,cw=Math.min(54,(w-ml-10)/nh),chh=24,h=30+ks.length*ns*(chh+3)+ks.length*10+30;let b=T(6,14,'copy score per head, name test (%)',{fs:12,fill:MU});
  let y=28;ks.forEach(k=>{D.r4_heads[k].forEach((sc,s)=>{b+=T(6,y+16,'block '+(+k+1)+', seed '+s,{fs:11.5,w:s?400:600});
    sc.forEach((v,j)=>{b+=R(ml+j*cw,y,cw-2,chh,CA,{op:Math.max(0.06,v),rx:2});b+=T(ml+j*cw+(cw-2)/2,y+16,Math.round(v*100)+'',{fs:11,a:'middle',fill:v>0.55?'#fff':'var(--ink)'})});y+=chh+3});y+=10});
  for(let j=0;j<nh;j++)b+=T(ml+j*cw+(cw-2)/2,y+4,'h'+j,{fs:10.5,a:'middle',fill:MU});
  put(f,w,y+12,b,'Copy score of each head in the attention blocks of the 1-in-4 wren')}
function removal(){const f=el('l10-rmfig');if(!f||!D.r8_remove)return;const w=W(f),R4=D.r8_remove,base=R4[0].base;
  const ml=128,mr=40,rowh=22,h=34+R4.length*rowh+30,mx=Math.ceil(Math.max(...R4.map(r=>r.hi),base||0)),X=v=>ml+Math.max(0,v)/mx*(w-ml-mr);let b=T(6,14,'name benefit at 128 tokens, one block removed',{fs:12,fill:MU});
  if(base!=null)b+=L(X(base),24,X(base),h-26,'var(--ink)',{d:'4 3'})+T(X(base),h-12,'nothing removed '+base.toFixed(2),{fs:11,a:'middle'});
  R4.forEach((r,i)=>{const y=30+i*rowh,c=r.kind==='a'?CA:ST;b+=T(6,y+13,'block '+(r.block+1)+(r.kind==='a'?', attention':''),{fs:12,w:r.kind==='a'?700:400});
    b+=R(ml,y+2,X(r.benefit128)-ml,rowh-6,c,{op:r.kind==='a'?1:.6});b+=L(X(r.lo),y+rowh/2-1,X(r.hi),y+rowh/2-1,'var(--ink)',{sw:1.2});
    b+=T(X(Math.max(r.hi,r.benefit128))+4,y+13,r.benefit128.toFixed(2),{fs:11})});
  put(f,w,h,b,'Name recall when one block of the 1-in-8 wren is removed')}
function granite(){const f=el('l10-granitefig');if(!f||!D.granite||!D.granite.remove)return;const g=D.granite,w=W(f),n=g.remove.length,ml=40,mr=8,mt=26,h=200,bw=(w-ml-mr)/n;
  const Y=a=>mt+(1-a)*(h-mt-40);let b=T(6,14,'Granite: copying 256 tokens, one block removed',{fs:12,fill:MU});
  [0,.5,1].forEach(v=>{b+=L(ml,Y(v),w-mr,Y(v),'var(--line)',{d:'2 3'})+T(ml-4,Y(v)+4,pct(v),{fs:10.5,a:'end',fill:MU})});
  if(g.remove_base)b+=L(ml,Y(g.remove_base.acc),w-mr,Y(g.remove_base.acc),'var(--ink)',{d:'4 3'});
  g.remove.forEach((r,i)=>{const a=r.kind==='attention';b+=R(ml+i*bw+0.5,Y(r.acc),Math.max(1,bw-1),Y(0)-Y(r.acc),a?CA:ST,{rx:1,op:a?1:.6});if(a)b+=T(ml+i*bw+bw/2,h-26,String(r.block+1),{fs:10.5,a:'middle',w:700,fill:CA})});
  b+=T(ml,h-8,'block 1',{fs:10.5,fill:MU})+T(w-mr,h-8,'block '+n,{fs:10.5,a:'end',fill:MU});
  put(f,w,h,b,'Granite 4.0-H 350M: copying with each block removed')}

function all(){copy();if(aS)aS.redraw();wren();ratio();place();local();heads();removal();granite()}
RD.onRender(all);RD.onResize(all);all();
})();
