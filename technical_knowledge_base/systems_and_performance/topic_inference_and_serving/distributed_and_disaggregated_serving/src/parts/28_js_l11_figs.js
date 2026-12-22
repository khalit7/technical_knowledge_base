// ---- Lesson 11's figures (Reading tab). Numbers come from window.L11 (28_js_l11_data.js, written by src/code/mg_numbers.py from src/runs/ and the world). ----
(function(){
const $=id=>document.getElementById(id),T=RD.t,esc=RD.esc,D=window.L11||{};
const F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const box=(x,y,w,h,fill,stroke,rx,extra)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,+w).toFixed(1)+'" height="'+Math.max(0,+h).toFixed(1)+'" rx="'+(rx==null?4:rx)+'" fill="'+fill+'" stroke="'+(stroke||'none')+'"'+(extra||'')+'/>';
const line=(x1,y1,x2,y2,c,w,dash)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(w||1.2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const dot=(x,y,r,c)=>'<circle cx="'+(+x).toFixed(1)+'" cy="'+(+y).toFixed(1)+'" r="'+r+'" fill="'+c+'"/>';
const path=(pts,c,w,dash)=>'<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(w||2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const put=(el,W,h,b,lab)=>{el.innerHTML=RD.svg(W,Math.ceil(h),b,lab)};
function legend(items,x,y,W){let b='',lx=x,ly=y;items.forEach(it=>{const w=it.l.length*6.4+28;if(lx+w>W&&lx>x){lx=x;ly+=17}
  b+=(it.line?line(lx,ly-4,lx+14,ly-4,it.c,2,it.dash):box(lx,ly-10,12,10,it.f||it.c,it.o||'none',2))+T(lx+19,ly,esc(it.l),{fs:11.5,fill:'var(--mute)'});lx+=w});return {b,y:ly+8}}
// axes with log or linear scales; returns helpers
function axes(W,o){const l=o.l||44,pad=10,top=o.top||24,H=o.h||180,lg=(v,a,b)=>Math.log(v/a)/Math.log(b/a),li=(v,a,b)=>(v-a)/(b-a);
  const sx=v=>l+(W-l-pad)*(o.xlog?lg:li)(v,o.x[0],o.x[1]),sy=v=>top+H-H*(o.ylog?lg:li)(v,o.y[0],o.y[1]);let b=T(4,12,o.title,{fs:12,w:700});
  o.yt.forEach(v=>{b+=line(l,sy(v),W-pad,sy(v),'var(--line)',1,'2 3')+T(l-5,sy(v)+4,o.yf?o.yf(v):F(v),{fs:11,a:'end',fill:'var(--mute)'})});
  o.xt.forEach(v=>{b+=T(sx(v),top+H+15,F(v),{fs:11,a:'middle',fill:'var(--mute)'})});b+=T(W-pad,top+H+30,o.xl,{fs:11,a:'end',fill:'var(--mute)'});
  return {sx,sy,b,bot:top+H+30}}


// colours: one card grey, copies green, split by width blue, split by depth purple, crossing orange
const C={one:'var(--mute)',rep2:'var(--c3)',tp2:'var(--c1)',pp2:'var(--c4)',fp8:'var(--c5)',b14tp2:'var(--c1)',b14pp2:'var(--c4)',b14fp8:'var(--c5)'};
const X='var(--c2)';
// grouped bars: groups [{t,u,d,rows:[{k,n,v,x}]}]
function bars(el,groups,lab){const W=RD.width(el),nar=W<440,l=nar?104:132,rr=nar?88:104,rh=18,g=6;let y=4,b='';
  groups.forEach(gr=>{b+=T(4,y+12,esc(gr.t),{fs:12.5,w:700});y+=21;const mx=Math.max(...gr.rows.map(r=>r.v));
    gr.rows.forEach(r=>{const w=(W-l-rr)*r.v/mx;b+=T(l-7,y+rh/2+4,esc(r.n),{fs:11.5,a:'end'})+box(l,y,w,rh,C[r.k],'none',3)+T(l+w+6,y+rh/2+4,F(r.v,gr.d)+(r.x?' ('+r.x+')':''),{fs:11.5,w:600});y+=rh+g});y+=10});
  put(el,W,y,b,lab)}
on('l11-puz',el=>D.puz&&bars(el,D.puz,'The 7B on two cards as copies and as one split model'));

// throughput against time per token, one line per layout, points labelled with the number of users
function frontier(el,S,o){const W=RD.width(el),nar=W<440;const A=axes(W,{title:o.title,xlog:1,x:o.x,y:o.y,h:o.h||220,yt:o.yt,xt:o.xt,xl:o.xl,l:48});let b=A.b;
  S.forEach(s=>{b+=path(s.p.map(p=>[A.sx(p[1]),A.sy(p[2])]),C[s.k],2);s.p.forEach((p,i)=>{b+=dot(A.sx(p[1]),A.sy(p[2]),3.6,C[s.k])});});
  S.forEach(s=>s.p.forEach((p,i)=>{if((s.lab||[]).includes(p[0]))b+=T(A.sx(p[1])+(i?0:7),A.sy(p[2])+(i?s.dy||-8:s.d0||4),F(p[0])+(i?'':' user'+(p[0]>1?'s':'')),{fs:11,a:i?'middle':'start',fill:C[s.k],w:600})}));
  const lg=legend(S.map(s=>({c:C[s.k],l:s.n,line:1})),6,A.bot+18,W);put(el,W,lg.y,b+lg.b,o.title)}
on('l11-cur',el=>D.cur&&frontier(el,D.cur,{title:'Tokens a second, all users together',x:[5.5,72],y:[0,D.curmax],yt:[0,2000,4000,6000,8000].filter(v=>v<=D.curmax),xt:[6,10,20,40,60],xl:'ms per token for one user (left is faster)'}));
on('l11-c14',el=>D.c14&&frontier(el,D.c14,{title:'The 14B: tokens a second, all users together',x:[9.5,130],y:[0,D.c14max],yt:[0,1000,2000,3000,4000].filter(v=>v<=D.c14max),xt:[10,20,40,80,120],xl:'ms per token for one user (left is faster)'}));

// ---- section 2: one layer's two matrices on two cards, stepped
(function(){const el=$('l11-tp');if(!el)return;const M=D.hand;if(!M)return;
  const cap=$('l11-tpcap');
  function mat(x,y,c,rows,fills){let b='';rows.forEach((r,i)=>r.forEach((v,j)=>{b+=box(x+j*c,y+i*c,c-2,c-2,fills?fills(i,j):'var(--soft)','var(--line)',3)+(v===''?'':T(x+j*c+(c-2)/2,y+i*c+c/2+4,v,{fs:12.5,a:'middle',w:600}))}));return b}
  const blue=()=>'color-mix(in srgb,var(--c1) 22%,var(--card))',green=()=>'color-mix(in srgb,var(--c3) 22%,var(--card))',or=()=>'color-mix(in srgb,var(--c2) 26%,var(--card))';
  function draw(i){const W=RD.width(el),c=Math.max(15,Math.min(27,(W-76)/14)),g=16;let b='',y=22;
    const row=(y,o)=>{let x=6,s='';const mid=y+o.B.length*c/2;const put1=(m,f,t)=>{const h=m.length*c;s+=T(x,y-6,t,{fs:11,fill:'var(--mute)'})+mat(x,y+(o.B.length*c-h)/2,c,m,f);x+=m[0].length*c};
      const op=t=>{s+=T(x+g/2-1,mid+4,t,{fs:14,a:'middle',fill:'var(--mute)'});x+=g};
      put1(o.x,null,'in');op('×');put1(o.A,o.fa,o.la);op('=');put1(o.h,o.fa,'middle');op('×');put1(o.B,o.fb||o.fa,o.lb);op('=');put1(o.o,o.fo,o.lo);return {s,x,mid}};
    const q=(m)=>m.map(r=>r.map(()=>'?'));
    if(i===0){b+=T(6,12,'One card holds both matrices',{fs:12.5,w:700});y+=20;const r=row(y,{x:M.x,A:M.A,h:M.h,B:M.B,o:M.out,la:'widen',lb:'narrow',lo:'out',fo:null});b+=r.s;y+=4*c+16}
    else {[0,1].forEach(k=>{const f=k?green:blue;b+=T(6,y-8,'Card '+k,{fs:12.5,w:700,fill:k?'var(--c3)':'var(--c1)'});y+=20;
        const r=row(y,{x:M.x,A:M['A'+k],h:i>=2?M['h'+k]:q(M['h'+k]),B:M['B'+k],o:i>=4?M.out:i>=3?M['p'+k]:q(M['p'+k]),la:'its columns',lb:'its rows',lo:i>=4?'out':'part',fa:f,fo:i>=4?or:f});b+=r.s;
        y+=2*c+30});
      if(i>=3){const yy=y+2;b+=T(6,yy+4,i>=4?'Summed: '+M.p0[0].join(', ')+'  plus  '+M.p1[0].join(', ')+'  gives  '+M.out[0].join(', ')+' on both cards':'Each part is a wrong answer; only their sum is right.',{fs:12.5,w:600,fill:i>=4?'var(--c2)':'var(--ink)'});}
      y+=14}
    put(el,W,Math.max(y,4*c+178),b,'One layer computed on one card and on two');}
  RD.anim({card:'l11-tpcard',ctl:'l11-tpctl',n:5,draw,ms:4200,label:'Step',list:'sx-l11tp'});RD.onResize(()=>{const s=$('l11-tpctl-s');draw(+s.value)});
})();

// ---- section 3: stacked bars, predicted and measured
on('l11-cross',el=>{const Q=D.cross;if(!Q)return;const W=RD.width(el),nar=W<440,l=nar?92:120,rr=60,rh=20,g=7;let y=4,b='';
  const K={half:'var(--c1)',cross:X,other:'var(--dim)',meas:'var(--ink)'};
  Q.forEach(gr=>{b+=T(4,y+12,esc(gr.t),{fs:12.5,w:700});y+=21;const mx=Math.max(...gr.rows.map(r=>r.s.reduce((a,z)=>a+z[1],0)));
    gr.rows.forEach(r=>{let x=l;b+=T(l-7,y+rh/2+4,esc(r.n),{fs:11.5,a:'end'});r.s.forEach(z=>{const w=(W-l-rr)*z[1]/mx;b+=box(x,y,w,rh,K[z[0]],'none',2,z[0]==='meas'?' opacity="0.75"':'');x+=w});
      b+=T(x+6,y+rh/2+4,F(r.s.reduce((a,z)=>a+z[1],0),gr.d)+' ms',{fs:11.5,w:600});y+=rh+g});y+=10});
  const lg=legend([{c:K.half,l:'reading or arithmetic'},{c:K.other,l:'the rest of the step'},{c:X,l:'crossing'},{c:K.meas,l:'measured'}],6,y+10,W);put(el,W,lg.y,b+lg.b,'Where the time goes, one card and two')});

// ---- section 4: memory of each card, to scale
on('l11-room',el=>{const R=D.room;if(!R)return;const W=RD.width(el),nar=W<440,l=nar?92:128,rr=16,rh=20,g=6,mx=D.roommax;let y=4,b='';const sx=v=>(W-l-rr)*v/mx;const y0=y+16;
  R.forEach(gr=>{b+=T(4,y+12,esc(gr.t),{fs:12.5,w:700});y+=21;gr.rows.forEach(r=>{let x=l;b+=T(l-7,y+rh/2+4,esc(r.n),{fs:11.5,a:'end'});b+=box(x,y,sx(r.w),rh,'var(--c1)','none',2)+(sx(r.w)>62?T(x+6,y+rh/2+4,F(r.w,1)+' GiB',{fs:11,fill:'var(--card)',w:600}):'');x+=sx(r.w);
      if(r.kv){b+=box(x,y,sx(r.kv),rh,'var(--c3)','none',2)+(sx(r.kv)>56?T(x+6,y+rh/2+4,F(r.kv,1)+' GiB',{fs:11,fill:'var(--card)',w:600}):'')}else b+=T(l+sx(D.roomcap)+5,y+rh/2+4,'✗',{fs:13,fill:'var(--bad)',w:700});y+=rh+g});y+=8});
  b+=line(l+sx(D.roomcap),y0,l+sx(D.roomcap),y-6,'var(--ink)',1.4,'4 3')+T(l+sx(D.roomcap),y+7,'vLLM may use '+F(D.roomcap,1)+' GiB',{fs:11,a:'end',fill:'var(--mute)'});
  const lg=legend([{c:'var(--c1)',l:'weights'},{c:'var(--c3)',l:'KV cache'}],6,y+26,W);put(el,W,lg.y,b+lg.b,'Memory of each card')});

// ---- section 5: two stages on a time line, stepped
(function(){const el=$('l11-pipe');if(!el)return;
  function draw(i){const W=RD.width(el),l=62,n=6,cw=(W-l-8)/n,rh=36;let b=T(4,12,i<3?'One group of requests, A':'Two groups, A and B',{fs:12.5,w:700}),y=24;
    const shown=[1,2,6,6][i];
    for(let k=0;k<2;k++){const yy=y+k*(rh+18);b+=T(4,yy+rh/2+4,'Card '+k,{fs:12,w:600});
      for(let s=0;s<n;s++){let t='',f='none';const aT=Math.floor(s/2)+1;if(s<shown){if(s%2===k){t='A'+aT;f='var(--c1)'}else if(i===3&&(s>0||k===0)){const bt=k===0?(s+1)/2:s/2;t='B'+bt;f='var(--c4)'}}
        b+=box(l+s*cw+1,yy,cw-3,rh,f,'var(--line)',5,t?'':(s<shown?' stroke-dasharray="4 3"':''))+(t?T(l+s*cw+cw/2,yy+rh/2+5,t,{fs:13,a:'middle',w:700,fill:'var(--card)'}):(s<shown?T(l+s*cw+cw/2,yy+rh/2+4,'waits',{fs:10.5,a:'middle',fill:'var(--mute)'}):''))}}
    const y1=y+rh,y2=y+rh+18;for(let s=0;s<n-1;s++){if(s+1>=shown&&!(i===0&&s===-1))continue;const x=l+(s+1)*cw-1;const down=s%2===0;b+=line(x,down?y1:y2,x,down?y2:y1,X,2.4)}
    const yb=y2+rh+20;for(let s=0;s<n;s+=2)if(s+1<shown)b+=T(l+(s+2)*cw-4,yb,'A'+(s/2+1)+' out',{fs:11,a:'end',fill:'var(--mute)'});
    b+=T(l,yb+18,'time →',{fs:11,fill:'var(--mute)'});put(el,W,yb+26,b,'Two pipeline stages over time')}
  RD.anim({card:'l11-pipecard',ctl:'l11-pipectl',n:4,draw,ms:4200,label:'Step',list:'sx-l11pipe'});RD.onResize(()=>draw(+$('l11-pipectl-s').value));
})();

// ---- section 6: 32 GPUs, 9 routed experts each; one token's eight trips
on('l11-ep',el=>{const W=RD.width(el),n=8,gp=6,cw=(W-gp*(n-1)-4)/n,ch=Math.min(52,cw*.95),home=[1,3],to=[[0,1],[0,4],[0,7],[1,2],[2,5],[2,0],[3,6],[3,3]];let b='',y0=22;b+=T(4,12,'Four servers of 8 GPUs, 9 experts on each GPU',{fs:12.5,w:700});
  const P=(r,c)=>[2+c*(cw+gp),y0+r*(ch+12)];const ctr=q=>{const p=P(q[0],q[1]);return[p[0]+cw/2,p[1]+ch/2]};
  for(let r=0;r<4;r++)for(let c=0;c<n;c++){const p=P(r,c),H=r===home[0]&&c===home[1],Z=to.some(t=>t[0]===r&&t[1]===c);b+=box(p[0],p[1],cw,ch,H?'color-mix(in srgb,var(--c1) 30%,var(--card))':'var(--soft)',H?'var(--c1)':Z?X:'var(--line)',5,Z||H?' stroke-width="1.8"':'');
    const s=(cw-8)/3,u=Math.min(s,(ch-8)/3);for(let e=0;e<9;e++)b+=box(p[0]+(cw-3*u)/2+(e%3)*u+1,p[1]+(ch-3*u)/2+Math.floor(e/3)*u+1,u-2,u-2,Z&&e===(r*3+c)%9?X:'var(--dim)','none',1)}
  const a=ctr(home);to.forEach(t=>{const q=ctr(t),e=(t[0]*3+t[1])%9,u=Math.min((cw-8)/3,(ch-8)/3),z=[q[0]+(e%3-1)*u,q[1]+(Math.floor(e/3)-1)*u];b+=line(a[0],a[1],z[0],z[1],X,1.6)});b+=dot(a[0],a[1],5,'var(--c1)');
  const H=y0+4*(ch+12);const lg=legend([{c:'var(--c1)',l:'the token’s own GPU'},{c:X,l:'its 8 experts, there and back'},{c:'var(--dim)',l:'the other experts'}],6,H+10,W);put(el,W,lg.y,b+lg.b,'One token of a mixture-of-experts model across 32 GPUs')});

// ---- section 7: when tokens arrived for 16 users while four documents came in (measured, repeat 1)
function gaps(el,m){const G=D.gaps&&D.gaps[m];if(!G)return;const W=RD.width(el),l=70,r=8,t0=D.gaps.t0,t1=D.gaps.t1,sx=t=>l+(W-l-r)*(Math.max(t0,Math.min(t1,t))-t0)/(t1-t0),rh=9;let b='',y=18;
  b+=T(l-8,y+9,'documents',{fs:11,a:'end',fill:'var(--mute)'});G.docs.forEach((d,i)=>{b+=box(sx(d[0]),y,Math.max(1,sx(d[1])-sx(d[0])-1),13,'color-mix(in srgb,var(--c5) 45%,var(--card))','var(--c5)',2);const w=sx(d[1])-sx(d[0]);if(w>44)b+=T(sx(d[0])+w/2,y+10.5,F(d[1]-d[0])+' ms',{fs:10.5,a:'middle',w:600})});y+=24;
  G.users.forEach((u,i)=>{if(i===0)b+=T(l-8,y+7,'user 1',{fs:11,a:'end',fill:'var(--mute)'});if(i===15)b+=T(l-8,y+7,'user 16',{fs:11,a:'end',fill:'var(--mute)'});
    b+=line(sx(u.a),y+4,sx(u.b),y+4,'var(--c1)',3);u.g.forEach(g=>{b+=box(sx(g[0]),y,Math.max(1.2,sx(g[1])-sx(g[0])-.8),8,X,'none',1)});y+=rh+3});
  for(let t=Math.ceil(t0/1000);t<=Math.floor(t1/1000);t++)b+=T(sx(t*1000),y+14,t+' s',{fs:11,a:'middle',fill:'var(--mute)'});
  const lg=legend([{c:'var(--c5)',l:'document: sent to first token'},{c:'var(--c1)',l:'tokens every 10 or 11 ms',line:1},{c:X,l:'a pause over 40 ms'}],6,y+34,W);put(el,W,lg.y,b+lg.b,'Arrival of tokens for 16 users')}
on('l11-ga',el=>gaps(el,'rep2'));on('l11-gb',el=>gaps(el,'pd'));
})();
