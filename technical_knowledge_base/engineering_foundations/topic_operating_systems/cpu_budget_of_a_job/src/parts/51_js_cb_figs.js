// The figures of lesson 7, 2D: the course's shared drawings (OSW) and 40_js_cb_data.js (CBD: the recorded runs).
(function(){
  if(!window.OSW||!window.RD||!window.CBD)return;const $=id=>document.getElementById(id),T=OSW.text,D=CBD,A='var(--c1)',E='var(--c3)',Y='var(--c5)',K='var(--c4)',M='var(--mute)',L='var(--line)',BAD='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10;
  $('cb-strip').innerHTML=OSW.strip({lesson:7});$('cb-place').textContent=OSW.place(7);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 3"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.2}),svg=OSW.svg,stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the puzzle: clock and CPU time
  fig('cb-hero',W=>{const left=88,mx=D.hero[0][2],X=v=>v/mx*(W-left-56);let y=2,b='';
    D.hero.forEach(([n,c,u])=>{b+=T(2,y+13,n+' threads'+(n===16?' (PyTorch’s own choice)':''),{fs:13.5,w:700});y+=22;
      [['on the clock',c,A],['CPU time',u,K]].forEach(([t,v,col])=>{b+=T(2,y+16,t,{fs:12.5})+rect(left,y,X(v),23,mix(col,40),col)+T(left+X(v)+6,y+16,v.toFixed(1)+' s',{w:700,fs:12.5});y+=29});y+=10});
    return svg(W,y-6,b,D.hero.map(([n,c,u])=>n+' threads: '+c+' s on the clock, '+u+' s of CPU time').join('; '))});

  // ---- who looks where
  fig('cb-who',W=>{const bw=(W-16)/3,by=118,bh=70;let b='';const xs=[1,8+bw,15+2*bw];
    [['the machine','32 CPUs',A],['the affinity','32 CPUs',E],['the limit','2 CPUs',BAD]].forEach(([t,v,c],i)=>{b+=rect(xs[i],by,bw,bh,mix(c,14),c,{rx:8,sw:i===2?2.4:1.6})+T(xs[i]+bw/2,by+25,t,{a:'middle',fs:13})+T(xs[i]+bw/2,by+50,v,{a:'middle',fs:17,w:700})});
    [[0,['os.cpu_count()']],[1,['process_cpu_count()','NumPy','PyTorch']]].forEach(([i,L0])=>{L0.forEach((s,k)=>{b+=T(xs[i]+bw/2,by-38-(L0.length-1-k)*19,s,{a:'middle',fs:12.5,w:600})});b+=arr(xs[i]+bw/2,by-30,xs[i]+bw/2,by-5,i?E:A)});
    b+=T(xs[2]+bw/2,by-38,'nobody looks',{a:'middle',fs:13,w:700,fill:BAD})+T(xs[2]+bw/2,by+bh+20,'your job has this',{a:'middle',fs:12.5,w:600});
    return svg(W,by+bh+30,b,'os.cpu_count reads the machine, 32 CPUs. process_cpu_count, NumPy and PyTorch read the affinity, 32. Nobody reads the limit, 2, and that is what the job has.')});

  // ---- the budget by hand: 8 threads, two periods
  const UP=[0,10,25,100,125],run=u=>[[0,Math.min(25,u)],[100,Math.min(125,u)]].filter(s=>s[1]>s[0]),SAY=['a period begins: 8 threads run','80 of 200 ms are used','the budget is empty: all stop','stopped for 75 ms: the CPUs are free','a new budget at 100, used up again at 125'];
  const dA=i=>{const el=$('cb-dr-a'),W=RD.width(el),left=64,end=130,X=t=>left+t/end*(W-left-8),rh=17,top=26,yb=top+8*(rh+4),u=[1.2,10,25,100,125][i];let b=T(2,14,SAY[i],{fs:13.5,w:700,fill:i===2||i===3?BAD:'var(--ink)'});
    for(let t=0;t<=125;t+=25)b+=line(X(t),top-3,X(t),yb,L)+T(X(t),yb+13,t||'0 ms',{a:'middle',fill:M});b+=line(X(100),top-6,X(100),yb+2,K,2.4);
    for(let k=0;k<8;k++){const y=top+k*(rh+4);b+=T(2,y+13,'thread '+(k+1),{fs:12});run(u).forEach(([a,z])=>{b+=rect(X(a),y,X(z)-X(a),rh,mix(A,42),A,{rx:2})});if(u>25)b+=rect(X(25)+1.5,y+3,X(Math.min(100,u))-X(25)-3,rh-6,'none',BAD,{rx:2,d:1,sw:1})}
    const lft=[200,120,0,0,0][i],y=yb+28,bw=W-left-8;
    b+=T(2,y+17,'budget',{fs:12.5,w:700})+rect(left,y,bw,24,'none',K)+rect(left,y,bw*lft/200,24,mix(K,40),K)+T(left+8,y+17,lft+' of 200 ms left',{fs:12.5,w:700});
    el.innerHTML=svg(W,y+28,b,'Step '+(i+1)+': '+SAY[i]+'; '+lft+' of 200 ms of budget left')};
  const aA=RD.anim({card:'cb-fig-a',ctl:'cb-ctl-a',n:5,draw:dA,ms:4600,label:'Moment of the period',list:'cb-sx-a'});

  // ---- twenty requests
  fig('cb-req',W=>{const left=48,H=150,top=16,mx=120,Y=v=>top+H*(1-v/mx),w=(W-left-4)/20;let b='';[0,40,80,120].forEach(v=>{b+=line(left,Y(v),W-2,Y(v),v===40?G:L,v===40?2:1,v===40)+T(left-6,Y(v)+4,v+' ms',{a:'end',fill:M})});
    D.req.forEach((v,i)=>{const s=v>45;b+=rect(left+i*w+1.5,Y(v),w-3,Y(0)-Y(v),mix(s?BAD:A,36),s?BAD:A,{rx:2,sw:1})});[1,5,10,15,20].forEach(n=>{b+=T(left+(n-.5)*w,Y(0)+15,n,{a:'middle',fill:M})});
    b+=rect(left,Y(0)+24,11,11,mix(BAD,36),BAD,{rx:2})+T(left+17,Y(0)+34,'stopped on the way')+rect(left+150,Y(0)+24,11,11,mix(A,36),A,{rx:2})+T(left+167,Y(0)+34,'not stopped');return svg(W,Y(0)+42,b,'Milliseconds per request: '+D.req.join(', '))});

  // ---- periods with a stop
  fig('cb-thr',W=>{const s=19,per=Math.floor((W-2)/s);let y=2,b='';D.thr.forEach(([n,p,t])=>{b+=T(2,y+13,n+' threads: '+t+' of '+p+' periods with a stop',{fs:13.5,w:700});y+=22;for(let i=0;i<p;i++){const x=1+(i%per)*s,yy=y+Math.floor(i/per)*s,bad=i>=p-t;b+=rect(x,yy,s-3,s-3,mix(bad?BAD:A,bad?30:18),bad?BAD:A,{rx:2,sw:1});if(bad)b+='<path d="M'+(x+4)+' '+(yy+4)+'l8 8m0 -8l-8 8" stroke="'+BAD+'" stroke-width="1.6"/>'}y+=Math.ceil(p/per)*s+14});return svg(W,y-8,b,D.thr.map(([n,p,t])=>n+' threads: '+t+' of '+p).join('; '))});

  // ---- busy waiting, a sketch
  fig('cb-spin',W=>{const left=66,X=t=>left+t/100*(W-left-8);let b='<defs><pattern id="cbst" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="var(--card)"/><rect width="3" height="7" fill="var(--bad)" opacity=".55"/></pattern></defs>',y=2;
    const grp=(t,rows,end)=>{b+=T(2,y+13,t,{fs:13.5,w:700});y+=22;const y0=y;rows.forEach(([n,z])=>{b+=T(2,y+14,n,{fs:12})+rect(X(0),y,X(z)-X(0),18,mix(A,42),A,{rx:2});if(end-z>1)b+=rect(X(z),y,X(end)-X(z),18,'url(#cbst)',BAD,{rx:2,sw:1});y+=22});b+=line(X(end),y0-3,X(end),y,K,2.2);b+=T(Math.min(X(end),W-90),y+13,'all are done',{a:end>80?'end':'start',fill:K,w:600});y+=26};
    grp('2 threads: long pieces, short waits',[['thread 1',88],['thread 2',92]],92);grp('many threads: short pieces, long waits',[['thread 1',14],['thread 2',17],['thread 3',13],['thread 4',46],['thread 5',15],['thread 6',12],['thread 7',18],['thread 8',14]],46);
    b+=rect(2,y,12,12,mix(A,42),A,{rx:2})+T(20,y+11,'computes')+rect(100,y,12,12,'url(#cbst)',BAD,{rx:2})+T(118,y+11,'waits busily');return svg(W,y+18,b,'Two threads finish nearly together. With many threads seven are done early and wait busily for one that is late.')});

  // ---- all threads
  fig('cb-dots',W=>{let y=2,b='';const s=11,box=(x,yy,w,n,t,c)=>{const per=Math.max(1,Math.floor((w-12)/s));let g=T(x+7,yy+15,t+': '+n,{fs:12.5,w:700});for(let i=0;i<n;i++)g+='<circle cx="'+r1(x+12+(i%per)*s)+'" cy="'+r1(yy+28+Math.floor(i/per)*s)+'" r="4" fill="'+c+'"/>';return [g,28+Math.ceil(n/per)*s]};
    D.many.forEach((m,k)=>{const tot=m.reduce((a,c)=>a+c,0);b+=T(2,y+13,(k?'OMP_NUM_THREADS=1':'nothing set')+': '+tot+' threads',{fs:13.5,w:700});y+=21;const cols=W>430?4:2,w=(W-2-8*(cols-1))/cols,[g,h]=box(1,y,W-2,m[0],'trainer',A);b+=rect(1,y,W-2,h,'none',A,{rx:8})+g;y+=h+8;let hh=0;
      m.slice(1).forEach((n,i)=>{const x=1+(i%cols)*(w+8),yy=y+Math.floor(i/cols)*(hh+8),[q,h2]=box(x,yy,w,n,'worker '+i,Y);hh=h2;b+=rect(x,yy,w,h2,'none',Y,{rx:8})+q});y+=Math.ceil(4/cols)*(hh+8)+10});
    return svg(W,y-10,b,D.many.map((m,k)=>(k?'OMP_NUM_THREADS=1':'nothing set')+': trainer '+m[0]+', workers '+m.slice(1).join(', ')).join('; '))});

  // ---- two judges
  fig('cb-two',W=>{const left=74;let y=2,b='';[['steps per second',1,A,Math.max,'best'],['the middle step, ms',2,K,Math.min,'looks best']].forEach(([t,j,c,pick,say])=>{const v=D.sweep.filter(r=>j===1||r[0]<16).map(r=>r[j]),mx=j===1?Math.max(...v):D.mid16[1],bst=pick(...v);b+=T(2,y+13,t,{fs:13.5,w:700});y+=21;
      D.sweep.forEach(r=>{if(j===2&&r[0]===16){const s=(W-left-118)/mx,a=D.mid16;b+=T(2,y+14,'16 threads',{fs:12.5})+rect(left+a[0]*s,y,(a[1]-a[0])*s,18,'none',c,{rx:2,d:1})+T(left+a[1]*s+6,y+14,Math.round(a[0])+' to '+Math.round(a[1]),{fs:12.5});y+=23;return}const w=r[j]/mx*(W-left-118),on=r[j]===bst;b+=T(2,y+14,r[0]+(r[0]>1?' threads':' thread'),{fs:12.5,w:on?700:400})+rect(left,y,w,18,mix(c,on?55:20),c,{rx:2,sw:on?2:1})+T(left+w+6,y+14,Math.round(r[j])+(on?', '+say:''),{fs:12.5,w:on?700:400});y+=23});y+=12});
    return svg(W,y-12,b,D.sweep.map(r=>r[0]+' threads: '+r[1]+' steps per second, middle step '+(r[0]===16?D.mid16.map(Math.round).join(' to '):r[2])+' ms').join('; '))});

  // ---- the trainer's time
  fig('cb-load',W=>{const left=78,mx=88,X=v=>v/mx*(W-left-50);let y=2,b='';D.load.forEach(([q,rows])=>{b+=T(2,y+13,'limit of '+q+' CPUs',{fs:13.5,w:700});y+=21;const y0=y;rows.forEach(([n,ms,r,qu,s])=>{const a=X(ms*r/100),c=X(ms*qu/100),z=X(ms);b+=T(2,y+14,n+(n===1?' worker':' workers'),{fs:12.5})+rect(left,y,z,18,'none',M,{rx:2,d:1,sw:1})+rect(left,y,a,18,mix(A,45),A,{rx:2,sw:1})+(c>1?rect(left+a,y,c,18,mix(K,45),K,{rx:2,sw:1}):'')+T(left+z+6,y+14,Math.round(ms)+' ms',{fs:12.5,w:700});y+=23});
      b+=line(left+X(20),y0-3,left+X(20),y,G,2,1);y+=12});b+=rect(2,y,12,12,mix(A,45),A,{rx:2})+T(19,y+11,'on a CPU')+rect(88,y,12,12,mix(K,45),K,{rx:2})+T(105,y+11,'in the queue')+rect(190,y,12,12,'none',M,{rx:2,d:1})+T(207,y+11,'asleep');
    return svg(W,y+18,b,D.load.map(([q,rows])=>'limit '+q+': '+rows.map(r=>r[0]+' workers '+Math.round(r[1])+' ms per step, asleep '+r[4]+'%').join(', ')).join('; '))});

  // ---- limit and share
  fig('cb-shares',W=>{let y=2,b='';const X=v=>v/100*(W-4);D.share.forEach(([n,how,j,o],i)=>{if(i%2===0){b+=T(2,y+13,n,{fs:13.5,w:700});y+=21}j=Math.min(100,j);o=Math.min(100-j,o);
      b+=T(2,y+12,how==='both'?'both busy':'the job alone',{fs:12.5,fill:M});y+=17;b+=rect(2,y,X(100),24,'none',M,{rx:2,d:1,sw:1})+rect(2,y,X(j),24,mix(A,45),A,{rx:2})+(o>1?rect(2+X(j),y,X(o),24,mix(E,45),E,{rx:2}):'')+T(10,y+17,'job '+j+'%',{fs:12.5,w:700})+(o>8?T(2+X(j)+8,y+17,'other '+o+'%',{fs:12.5,w:700}):'')+(100-j-o>20?T(W-10,y+17,'idle',{a:'end',fs:12.5,fill:M}):'');y+=30;if(i%2)y+=9});
    return svg(W,y-8,b,D.share.map(([n,h,j,o])=>n+', '+(h==='both'?'both busy':'alone')+': job '+j+'%, other '+o+'%').join('; '))});

  RD.onRender(()=>{stat.forEach(f=>f());aA.redraw&&aA.redraw()});RD.onResize&&RD.onResize(()=>{stat.forEach(f=>f());aA.redraw&&aA.redraw()});
  // a right-column card taller than the window is not sticky: a sticky one would hide its own bottom
  const fit=()=>document.querySelectorAll('.tab .s3side').forEach(s=>{s.style.position='';if(innerWidth>=1100&&s.offsetHeight>innerHeight-70)s.style.position='static'});RD.onRender(()=>setTimeout(fit,0));addEventListener('resize',()=>setTimeout(fit,60));addEventListener('load',fit);
})();
