// ---- Lesson figures (Reading tab). Data: window.CW, written by build_lesson.py from runs6/facts6.json and the world's tiny.json ----
(function(){
const D=window.CW,$=id=>document.getElementById(id),num=n=>Math.round(n).toLocaleString('en-US');
const PART=[['front','--c6','tools, standing text, task'],['own','--c1','what the model wrote'],['res','--c5','results']],soft=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))';
const legend=a=>'<div class="cw-lg">'+a.map(x=>'<span><i style="background:'+x[0]+'"></i>'+x[1]+'</span>').join('')+'</div>',LG=legend(PART.map(p=>[soft(p[1],62),p[2]]));
const R=(x,y,w,h,f,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+f+'" '+(o||'')+'/>';
const T=(x,y,s,o)=>RD.t(x,y,s,Object.assign({fs:12.5,fill:'var(--ink)'},o||{})),L=(x1,y1,x2,y2,o)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" '+(o||'stroke="var(--line)"')+'/>';
const both=f=>{f();RD.onRender(f);RD.onResize(f)};
const segs=(x,y,h,q,sc)=>{let s='',at=x;PART.forEach(p=>{const w=q[p[0]]*sc;if(w>0){s+=R(at,y,w,h,soft(p[1],62));at+=w}});return s};
// 1. start: two readings of one file
both(()=>{const el=$('cw-two');if(!el)return;const W=RD.width(el),q=D.two,l=4,r=4,mx=36000,sc=(W-l-r)/mx,h=176;let s='';
  q.forEach((a,i)=>{const y=18+i*48,t=a.front+a.own+a.res,no=i===2;s+=T(l,y,(i+1)+'. '+a.say,{fill:'var(--mute)'})+R(l,y+6,32768*sc,20,'var(--soft)','rx="3"')+segs(l,y+6,20,a,sc)+(no?'':T(l+t*sc+6,y+21,num(t),{w:600}))});
  s+=L(l+32768*sc,20,l+32768*sc,h-18,'stroke="var(--bad)" stroke-width="2" stroke-dasharray="5 4"')+T(l+32768*sc,h-4,'limit 32,768',{a:'end',fill:'var(--bad)',w:600});
  el.innerHTML=RD.svg(W,h,s,'Tokens sent before replies 1, 2 and 3: 629, 16,961 and about 33,300, over the limit of 32,768')+LG});
// 2. the long try
(function(){if(!$('cw-long'))return;const q=D.long,n=q.length,cum=[];q.reduce((a,b,i)=>cum[i]=a+b.read,0);
  function draw(k){const el=$('cw-long-svg'),W=RD.width(el),h=210,l=44,b=22,t=8,mx=24000,bw=(W-l-4)/n,Y=v=>h-b-v/mx*(h-b-t);let s='';
    [0,10000,20000].forEach(v=>s+=L(l,Y(v),W-4,Y(v))+T(l-6,Y(v)+4,num(v),{a:'end',fs:11.5,fill:'var(--mute)'}));
    q.forEach((a,i)=>{const x=l+i*bw+1,w=bw-2;if(i>k){s+=R(x,Y(a.read),w,h-b-Y(a.read),'none','stroke="var(--line)" stroke-dasharray="2 3"');return}let at=0;PART.forEach(p=>{const v=a[p[0]];s+=R(x,Y(at+v),w,Y(at)-Y(at+v),i===k?'var('+p[1]+')':soft(p[1],62));at+=v});if((i+1)%5===0||i===0)s+=T(x+w/2,h-6,i+1,{a:'middle',fs:11.5,fill:'var(--mute)'})});
    q.forEach((a,i)=>{if(i>k&&((i+1)%5===0))s+=T(l+i*bw+bw/2,h-6,i+1,{a:'middle',fs:11.5,fill:'var(--mute)'})});
    el.innerHTML=RD.svg(W,h,s,'The window before each of 30 replies')+LG;$('cw-long-a').textContent=num(q[k].read);$('cw-long-b').textContent=num(cum[k]);$('cw-long-do').innerHTML='<b>Reply '+(k+1)+'.</b> '+q[k].say}
  const A=RD.anim({card:'cw-long',ctl:'cw-long-ctl',n,draw,ms:900,label:'Reply'});RD.onResize(()=>A.redraw())})();
// 3. blocks of the prefix cache
(function(){if(!$('cw-blk'))return;const q=D.tiny,say=['Nothing is known yet. All 595 tokens are computed.','The first 624 are known: the window of reply 1 and what the model wrote then. One whole block fits into that.','1,193 are known: two whole blocks.','1,263 are known. Still two whole blocks; the third would end at 1,728.'];
  function draw(k){const el=$('cw-blk-svg'),W=RD.width(el),l=4,sc=(W-l-54)/1291,h=4*46+6;let s='<defs><pattern id="cw-str" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="var(--card)"/><rect width="3" height="7" fill="var(--c2)"/></pattern></defs>';
    q.forEach((a,i)=>{const y=i*46+16;s+=T(l,y,'reply '+(i+1),{fill:i<=k?'var(--ink)':'var(--mute)',fs:12});if(i>k){s+=R(l,y+5,a.read*sc,18,'none','stroke="var(--line)" stroke-dasharray="3 3"');return}
      s+=R(l,y+5,a.cached*sc,18,i===k?'var(--c3)':soft('--c3',55))+R(l+a.cached*sc,y+5,(a.read-a.cached)*sc,18,'url(#cw-str)','stroke="var(--c2)"')+T(l+a.read*sc+6,y+19,num(a.read),{w:600})});
    [576,1152].forEach(v=>s+=L(l+v*sc,4,l+v*sc,h-2,'stroke="var(--ink)" stroke-dasharray="4 4" opacity=".55"'));
    el.innerHTML=RD.svg(W,h,s,'Tokens from the cache and tokens computed, at each reply')+legend([[soft('--c3',55),'from the cache'],['repeating-linear-gradient(45deg,var(--c2) 0 3px,var(--card) 3px 6px)','computed at this reply']]);$('cw-blk-do').innerHTML='<b>Reply '+(k+1)+'.</b> '+say[k]}
  const A=RD.anim({card:'cw-blk',ctl:'cw-blk-ctl',n:4,draw,ms:4200,label:'Reply'});RD.onResize(()=>A.redraw())})();
// 4. fixed front against a clock in the front, the long try
if($('cw-clk')&&D.replay){let v='front';const say={fixed:'As recorded. Only the newest part is computed.',front:'The clock stands before nearly everything, so nothing after it can be used again. Every token is computed at every reply.',end:'The clock stands at the end of each new result and stays there. The beginning is untouched.'};
  const f=()=>{const el=$('cw-clk-svg'),q=D.replay[v],n=q.length,W=RD.width(el),h=200,l=44,b=22,t=8,mx=24000,bw=(W-l-4)/n,Y=y=>h-b-y/mx*(h-b-t);let s='',c=0,ms=0;[0,10000,20000].forEach(y=>s+=L(l,Y(y),W-4,Y(y))+T(l-6,Y(y)+4,num(y),{a:'end',fs:11.5,fill:'var(--mute)'}));
    q.forEach((a,i)=>{const x=l+i*bw+1,w=bw-2;s+=R(x,Y(a[1]),w,Y(0)-Y(a[1]),soft('--c3',55))+R(x,Y(a[0]),w,Y(a[1])-Y(a[0]),'var(--c2)');c+=a[0]-a[1];ms+=a[2];if((i+1)%5===0||!i)s+=T(x+w/2,h-6,i+1,{a:'middle',fs:11.5,fill:'var(--mute)'})});
    el.innerHTML=RD.svg(W,h,s,'Tokens computed and tokens from the cache at each reply')+legend([[soft('--c3',55),'from the cache'],['var(--c2)','computed']]);$('cw-clk-a').textContent=num(c);$('cw-clk-b').textContent=(ms/1000).toFixed(1)+' s';$('cw-clk-do').innerHTML=say[v]};
  RD.seg($('cw-clk-seg'),m=>{v=m;f()});both(f)}
// 6. fifteen full windows
both(()=>{const el=$('cw-fullfig');if(!el)return;const W=RD.width(el),q=D.full,nw=W<440?112:128,l=nw+6,r=30,sc=(W-l-r)/32768,rh=21,h=q.length*rh+24;let s='';
  q.forEach((a,i)=>{const y=i*rh+2;s+=T(nw,y+13,a.name,{a:'end',fs:12,fill:a.passed?'var(--good)':'var(--ink)'})+R(l,y,32768*sc,15,'var(--soft)','rx="2"')+segs(l,y,15,a,sc)+T(W-2,y+13,a.replies,{a:'end',fs:12,fill:'var(--mute)'})});
  s+=L(l+32768*sc,0,l+32768*sc,q.length*rh,'stroke="var(--bad)" stroke-width="2" stroke-dasharray="5 4"')+T(l+32768*sc,h-6,'32,768',{a:'end',fs:12,fill:'var(--bad)'});
  el.innerHTML=RD.svg(W,h,s,'The last window of the 15 tries, by part')+LG+'<div class="cw-lg"><span><b style="color:var(--good)">green name</b>: solved all the same</span></div>'});
// 7 and 8. shares with ranges
const bars=(id,rows)=>both(()=>{const el=$(id);if(!el)return;const W=RD.width(el),h=rows.length*44+20,l=4,r=4,sc=(W-l-r)/70;let s='';
  rows.forEach((a,i)=>{const y=i*44+14;s+=T(l,y,a[0],{fs:13})+T(W-r,y,a[1]+' of 230, '+Math.round(a[2]*100)+'%',{a:'end',w:600,fs:13})+R(l,y+6,70*sc,14,'var(--soft)','rx="3"')+R(l,y+6,a[2]*100*sc,14,soft('--c1',62),'rx="3"');const m=y+13;s+=L(l+a[3][0]*100*sc,m,l+a[3][1]*100*sc,m,'stroke="var(--ink)" stroke-width="1.6"')+[0,1].map(j=>L(l+a[3][j]*100*sc,m-5,l+a[3][j]*100*sc,m+5,'stroke="var(--ink)" stroke-width="1.6"')).join('')});
  [0,20,40,60].forEach(v=>s+=T(l+v*sc,h-2,v+'%',{fs:11.5,fill:'var(--mute)',a:v?'middle':'start'}));el.innerHTML=RD.svg(W,h,s,'Share of tries solved, with ranges')});
if(D.pad)bars('cw-padfig',D.pad);if(D.caps)bars('cw-capfig',D.caps);
})();
