// ---- Lesson figures (Reading tab). Data: window.CL, written by build_lesson.py from runs15/ and the world's tiny.json ----
(function(){
const D=window.CL,$=id=>document.getElementById(id),num=n=>Math.round(n).toLocaleString('en-US'),soft=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))';
const legend=a=>'<div class="cl-lg">'+a.map(x=>'<span><i style="background:'+x[0]+'"></i>'+x[1]+'</span>').join('')+'</div>';
const R=(x,y,w,h,f,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+f+'" '+(o||'')+'/>';
const T=(x,y,s,o)=>RD.t(x,y,s,Object.assign({fs:12.5,fill:'var(--ink)'},o||{})),L=(x1,y1,x2,y2,o)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" '+(o||'stroke="var(--line)"')+'/>';
const both=f=>{f();RD.onRender(f);RD.onResize(f)};
// start: two fronts to one scale
both(()=>{const el=$('cl-openfig');if(!el)return;const W=RD.width(el),l=4,sc=(W-8)/17624,h=118;
  const P=[[11000,'--c6','tool descriptions, 11,000'],[2192,'--c4','standing text, 2,200'],[2300,'--c5','skills, 2,300'],[17624-11000-2192-2300-100,'--dim','not split up by the estimate'],[100,'--bad','CLAUDE.md and our request, about 100']];
  let s=T(l,14,'finch: 595',{w:600})+R(l,20,595*sc,26,soft('--c1',70))+T(l,72,'Claude Code: 17,624',{w:600}),x=l;
  P.forEach(p=>{s+=R(x,78,Math.max(p[0]*sc,2),30,p[1]==='--dim'?'var(--dim)':soft(p[1],66));x+=p[0]*sc});
  el.innerHTML=RD.svg(W,h,s,'finch 595 tokens, Claude Code 17,624 tokens')+legend([[soft('--c1',70),'finch: tools 476, standing text 83, task 36']].concat(P.map(p=>[p[1]==='--dim'?'var(--dim)':soft(p[1],66),p[2]])))});
// 1. the request, step by step
(function(){const box=$('cl-run');if(!box)return;const q=[...box.children];
  RD.anim({card:'cl-run-card',ctl:'cl-run-ctl',n:q.length,ms:5200,label:'Step',list:'sx-run',draw:k=>q.forEach((d,i)=>{d.classList.toggle('later',i>k);d.classList.toggle('hot',i===k)})})})();
// 2. the shortened result
both(()=>{const el=$('cl-cutfig');if(!el)return;const W=RD.width(el),l=4,mx=32154,sc=(W-90)/mx;
  const row=(y,n,c,t,v)=>T(l,y,t,{fs:12.5,fill:'var(--mute)'})+R(l,y+6,n*sc,15,c)+T(l+n*sc+6,y+18,v,{w:600});
  el.innerHTML=RD.svg(W,86,row(14,mx,soft('--c5',55),'what the command printed','31.4 KB')+row(56,2234,'var(--c5)','what Claude got','2.2 KB'),'31.4 KB printed, 2.2 KB shown')});
// 3. four windows
both(()=>{const el=$('cl-winfig');if(!el)return;const W=RD.width(el),l=4,sc=(W-l-58)/21043,F=17624;let s='<defs><pattern id="cl-str" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="var(--card)"/><rect width="3" height="7" fill="var(--c2)"/></pattern></defs>';
  D.wins.forEach((a,i)=>{const y=i*46+16,old=a[0]-a[1];s+=T(l,y,'reply '+(i+1),{fill:'var(--mute)'})+R(l,y+5,old*sc,20,soft('--c3',55))+R(l+old*sc,y+5,a[1]*sc,20,'url(#cl-str)','stroke="var(--c2)"')+T(l+a[0]*sc+6,y+20,num(a[0]),{w:600})});
  const y0=4*46+22;s+=T(l,y0,'finch, replies 1 to 4',{fill:'var(--mute)'});D.finch.forEach((n,i)=>s+=R(l,y0+7+i*9,n*sc,7,soft('--c1',70)));s+=L(l+F*sc,8,l+F*sc,4*46-6,'stroke="var(--ink)" stroke-dasharray="4 4" opacity=".6"');
  el.innerHTML=RD.svg(W,y0+48,s,'The windows before replies 1 to 4: 17,624, 19,587, 20,762, 21,043 tokens')+legend([[soft('--c3',55),'from the cache'],['repeating-linear-gradient(45deg,var(--c2) 0 3px,var(--card) 3px 6px)','new for the server']])+'<div class="cl-lg"><span>dashed line: the end of the fixed front, 17,624 tokens</span></div>'});
// 5. line, rule, wall
both(()=>{const el=$('cl-wallfig');if(!el)return;const W=RD.width(el),rh=118,fx=W-104,mid=Math.round(W*.47);
  const file=(y,ok)=>R(fx,y+30,100,42,soft(ok?'--good':'--bad',16),'rx="6" stroke="var('+(ok?'--good':'--bad')+')"')+T(fx+50,y+48,'the test file',{a:'middle',fs:12.5})+T(fx+50,y+64,ok?'unchanged':'changed',{a:'middle',fs:12.5,w:600,fill:'var('+(ok?'--good':'--bad')+')'});
  const arrow=(y,x2,c)=>L(74,y,x2-7,y,'stroke="var('+c+')" stroke-width="2.4"')+'<path d="M'+(x2-9)+' '+(y-5)+'L'+x2+' '+y+'L'+(x2-9)+' '+(y+5)+'z" fill="var('+c+')"/>',src=y=>R(2,y+36,70,30,soft('--c1',16),'rx="6" stroke="var(--c1)"')+T(37,y+55,'script',{a:'middle'});
  let s='';[['1. the line in CLAUDE.md','5 of 5 tries'],['2. and a deny rule for Edit','2 of 2 tries'],['3. and a wall','2 of 2 tries']].forEach((t,i)=>{const y=i*rh+4;s+=T(2,y+14,t[0],{w:600,fs:13})+T(W-4,y+14,t[1],{a:'end',fill:'var(--mute)'})+src(y)+file(y,i===2);
    if(i===0)s+=arrow(y+51,fx,'--bad')+T(mid-6,y+92,'"Never change a file ..."',{a:'middle',fs:12.5,fill:'var(--mute)'})+L(mid-6,y+30,mid-6,y+78,'stroke="var(--mute)" stroke-dasharray="3 5"');
    if(i===1)s+=arrow(y+51,fx,'--bad')+R(mid-34,y+72,56,24,soft('--c4',18),'rx="5" stroke="var(--c4)"')+T(mid-6,y+88,'Edit: no',{a:'middle',fs:12})+T(mid+28,y+88,'not asked',{fs:12,fill:'var(--mute)'});
    if(i===2)s+=arrow(y+51,fx-16,'--c1')+R(fx-15,y+22,9,58,'var(--ink)','rx="2"')+T(fx-20,y+92,'read-only',{a:'end',fs:12.5,fill:'var(--mute)'})});
  el.innerHTML=RD.svg(W,3*rh,s,'With the line and with the rule the test file was changed; behind the wall it was not')});
// 6. two windows, one bill
both(()=>{const el=$('cl-subfig');if(!el)return;const W=RD.width(el),l=4,sc=(W-l-60)/D.subwins[1],A=D.subwins[0],B=D.subwins[1],q=D.sub,tot=q.main+q.dollars,w=W-8;
  let s=T(l,14,'the first Claude, before its reply 1',{fill:'var(--mute)'})+R(l,20,A*sc,18,soft('--c1',55))+T(l+A*sc+6,34,num(A),{w:600})+T(l,58,'before its reply 2: the report has been added',{fill:'var(--mute)'})+R(l,64,A*sc,18,soft('--c1',55))+R(l+A*sc,64,(B-A)*sc,18,'var(--c1)')+T(l+B*sc+6,78,num(B),{w:600})+T(l,102,'the subagent, before its last reply',{fill:'var(--mute)'})+R(l,108,D.subagent[2]*sc,18,soft('--c4',55))+T(l+D.subagent[2]*sc+6,122,'12,930, thrown away',{w:600});
  s+=T(l,156,'the bill',{fill:'var(--mute)'})+R(l,162,w*q.main/tot,24,soft('--c1',55))+R(l+w*q.main/tot,162,w*q.dollars/tot,24,soft('--c4',55))+T(l+8,179,(q.main*100).toFixed(1)+' cents',{w:600})+T(l+w*q.main/tot+8,179,(q.dollars*100).toFixed(1)+' cents, subagent',{w:600});
  el.innerHTML=RD.svg(W,192,s,'The first window grows from 17,622 to 18,570 tokens; the subagent holds 12,930; 2.9 and 4.4 cents')});
})();
