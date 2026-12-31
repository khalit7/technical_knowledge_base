// The figures of lesson 6, 2D: the course's shared drawings (OSW) and 40_js_fs_data.js (FSD: the recorded runs, the hand-made schedule, the simulation of rules68.py).
(function(){
  if(!window.OSW||!window.RD||!window.FSD)return;const $=id=>document.getElementById(id),T=OSW.text,D=FSD,N=['trainer','evaluator','notebook'],C={trainer:'var(--c1)',evaluator:'var(--c3)',notebook:'var(--c2)'},M='var(--mute)',L='var(--line)',I='var(--ink)',K='var(--c4)',r1=x=>Math.round(x*10)/10;
  $('fs-strip').innerHTML=OSW.strip({lesson:6});$('fs-place').textContent=OSW.place(6);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?3:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 3"':'')+'/>';
  const dot=(x,y,r,f,s,w)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(w||2)+'"/>',sg=x=>(x>0?'+':'')+x.toFixed(1);
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- hero: the parts of the CPU over six seconds
  fig('fs-hero',W=>{const l=6,w=W-l-8,h=92,X=t=>l+t/6*w;let b='',y=0;
    [['nice 0 and nice 5',[[0,6,.753]],['4.52 s','1.48 s']],['both nice 0, the evaluator sleeps first',[[0,3,1],[3,6,.5]],['4.50 s','1.50 s']]].forEach(([t,S,sum],k)=>{b+=T(l,y+14,t,{fs:13,w:700});y+=22;
      S.forEach(([a,z,p],i)=>{b+=rect(X(a),y,X(z)-X(a),h*p,mix(C.trainer,34),C.trainer,{rx:0});if(p<1)b+=rect(X(a),y+h*p,X(z)-X(a),h*(1-p),mix(C.evaluator,38),C.evaluator,{rx:0})});
      b+=T(X(.15),y+20,'trainer '+sum[0],{w:700,fs:13});b+=T(X(k?3.15:.15),y+h-(k?20:7),'evaluator '+sum[1],{w:700,fs:13});if(k)b+=T(X(.15),y+h-10,'evaluator asleep',{fill:M});y+=h;for(let s=0;s<=6;s++)b+=line(X(s),y,X(s),y+4,M)+T(X(s),y+17,s,{a:'middle',fill:M});y+=26});
    return svg(W,y+12,b+T(W/2,y+8,'seconds',{a:'middle',fill:M}),'First run: trainer 75%, evaluator 25% of the CPU for 6 seconds. Second run: the trainer alone for 3 seconds, then each half.')});

  // ---- ideal machine against turns
  fig('fs-water',W=>{const l=6,w=W-l-8,X=t=>l+t/9*w,h=78;let b='',y=0;b+=T(l,14,'ideal: all three at once, each at 1/3 speed',{fs:13,w:700});y=22;
    N.forEach((n,i)=>{b+=rect(X(0),y+i*h/3,w,h/3,mix(C[n],34),C[n],{rx:0})+T(X(4.5),y+i*h/3+17,n+': 3 ms after 9 ms',{a:'middle',fs:12.5})});y+=h+24;
    b+=T(l,y,'real: one at a time, at full speed',{fs:13,w:700});y+=8;N.forEach((n,i)=>{b+=rect(X(i*3),y,w/3,h,mix(C[n],34),C[n],{rx:0})+T(X(i*3+1.5),y+h/2,n,{a:'middle',w:700,fs:12.5})+T(X(i*3+1.5),y+h/2+17,'3 ms',{a:'middle'})});y+=h;
    [0,3,6,9].forEach(t=>{b+=line(X(t),y,X(t),y+4,M)+T(X(t),y+17,t+(t===9?' ms':''),{a:t===9?'end':t?'middle':'start',fill:M})});return svg(W,y+22,b,'Nine milliseconds on the ideal machine and with turns of 3 ms; each program gets 3 ms in both')});

  // ---- measured parts
  fig('fs-parts',W=>{const l=64,w=W-l-2;let y=2,b='';D.parts.forEach(([k,v])=>{const s=v.reduce((a,c)=>a+c,0);let x=l;b+=T(2,y+22,k,{w:700});v.forEach((q,i)=>{const ww=q/s*w;b+=rect(x,y,ww-2,34,mix(C[N[i]],38),C[N[i]]);const t=q.toFixed(2)+(ww>70?' s':'');if(ww>32)b+=T(x+ww/2-1,y+22,t,{a:'middle',w:700,fs:12.5});else b+=T(x+ww/2-1,y+48,t,{a:'middle',w:700});x+=ww});y+=43});
    return svg(W,y+12,b,D.parts.map(p=>'nice '+p[0]+': '+p[1].map(x=>x.toFixed(2)+' s').join(', ')).join('; '))});

  // ---- CPU time against v
  fig('fs-vfig',W=>{const l=82,w=W-l-60;let y=0,b='';[['CPU time, ms',[98,28,14],98,''],['divided by the weight: v',[14,14,14],20,[7,2,1]]].forEach(([t,v,mx,by])=>{b+=T(2,y+14,t,{fs:13,w:700});y+=22;v.forEach((q,i)=>{const c=C[N[i]];b+=T(2,y+17,N[i])+rect(l,y,q/mx*w,25,mix(c,38),c)+T(l+q/mx*w+7,y+17,q+'',{w:700,fs:13});if(by)b+=T(l+8,y+17,[98,28,14][i]+' / '+by[i]);y+=31});y+=10});
    return svg(W,y-8,b,'CPU times 98, 28, 14 ms; divided by the weights 7, 2, 1 each gives 14')});

  // ---- owed after the first turn
  fig('fs-lagfig',W=>{const l=82,w=W-l-98,X=v=>v/14*w;let y=4,b='';N.forEach((n,i)=>{const id=[9.8,2.8,1.4][i],g=[14,0,0][i],o=g?-4.2:id,c=C[n];b+=T(2,y+20,n,{w:700,fs:12.5});if(g)b+=rect(l,y+5,X(g),22,mix(c,38),c);b+=rect(l,y,X(id),32,'none',I,{d:1,sw:1.5});if(!g)b+=T(l+X(id)+8,y+20,'owed '+sg(o)+' ms',{w:700});else b+=T(l+X(g)+6,y+14,'had 4.2 ms',{w:700})+T(l+X(g)+6,y+29,'too much',{w:700});y+=46});
    [0,7,14].forEach(t=>{b+=line(l+X(t),y-6,l+X(t),y-1,M)+T(l+X(t),y+12,t+(t===14?' ms':''),{a:'middle',fill:M})});return svg(W,y+18,b,'Ideal 9.8, 2.8, 1.4 ms; got 14, 0, 0 ms; owed -4.2, +2.8, +1.4 ms')});

  // ---- the clocks: one row for each program, v as a dot, due as a flag; up to V is shaded
  function clocks(W,s,o){o=o||{};const l=88,mx=17,w=W-l-12,X=v=>l+Math.min(v,mx)/mx*w,rh=46,top=26;let b='';const yb=top+3*rh;
    b+=rect(X(0)-7,top-4,X(s.V)-X(0)+7,3*rh+4,mix(K,16),'none',{rx:0});for(let v=0;v<=16;v+=2)b+=line(X(v),top,X(v),yb,L)+T(X(v),yb+14,v,{a:'middle',fill:M});b+=T(X(mx),yb+30,'values of the clocks v, V and due, not ms',{a:'end',fill:M});b+=line(X(s.V),top-8,X(s.V),yb,K,2.4)+T(Math.max(X(s.V),l+18),12,'V = '+(+s.V.toFixed(1)),{a:X(s.V)>W-46?'end':'middle',w:700,fs:13,fill:K});
    N.forEach((n,i)=>{const c=C[n],y=top+i*rh+20,v=s.v[i],d=s.d[i],on=s.can[i],run=o.pick&&s.who===n;
      if(run)b+=rect(1,y-19,W-2,rh-5,'none',c,{sw:2.2,rx:7});b+=T(8,y-1,n,{w:700,fs:12.5})+T(8,y+15,(Math.abs(s.owed[i])<.05?'even':'owed '+sg(s.owed[i])),{fill:M});
      if(o.due){const far=d>mx;b+=line(X(v),y,X(d),y,c,1.6,1);if(!far)b+=line(X(d),y-11,X(d),y+9,c,2.4)+'<path d="M'+r1(X(d))+' '+(y-11)+'l'+(d>15?-10:10)+' 4l'+(d>15?10:-10)+' 4z" fill="'+c+'"/>'+T(X(d),y+20,'due '+d,{a:d>15?'end':'middle'});else b+=T(X(mx)-1,y+20,'due '+d+' \u2192',{a:'end'})}
      b+=dot(X(v),y,6.5,on?c:'var(--card)',c,2.4)});
    return [b,yb+38]}
  fig('fs-eligfig',W=>{const s=D.sched[3],[b,h]=clocks(W,s);return svg(W,h+22,b+dot(9,h+11,5.5,M,M)+T(20,h+15,'eligible')+dot(94,h+11,5.5,'var(--card)',M)+T(105,h+15,'has had too much: may not run yet'),'At 42 ms V is 4.2; clocks: trainer 4, evaluator 7, notebook 0. Trainer and notebook are eligible')});
  const dA=i=>{const el=$('fs-dr-a'),W=RD.width(el),s=D.sched[i],end=i===10;let [b,h]=clocks(W,s,{due:1,pick:!end});const y=h+30,l=6,w=(W-12)/10;
    b+=T(l,y-8,end?'140 ms: all are even':'at '+s.t+' ms: the '+s.who+' runs next',{w:700,fs:13});
    for(let k=0;k<10;k++){const q=D.sched[k],done=k<i,now=k===i,c=C[q.who];b+=rect(l+k*w,y,w-2,30,done?mix(c,38):now?mix(c,12):'none',done||now?c:L,{sw:now?2.4:1.2,d:now});if(done||now)b+=T(l+k*w+w/2-1,y+20,q.who[0].toUpperCase(),{a:'middle',w:700,fs:13})}
    el.innerHTML=svg(W,y+36,b,s.t+' ms, V '+s.V+'; v '+s.v.join(', ')+'; due '+s.d.join(', ')+'; owed '+s.owed.join(', ')+(end?'':'; next: '+s.who))};
  const aA=RD.anim({card:'fs-fig-a',ctl:'fs-ctl-a',n:11,draw:dA,ms:4800,label:'Step of the schedule',list:'fs-sx-a'});

  // ---- the two worked wake-ups: owed time to the right, too much to the left
  fig('fs-moment',W=>{const l=84,mid=l+(W-l)*.42,u=Math.min((mid-l-34)/2,(W-mid-34)/3.1);let y=0,b='',say=[];
    D.wake.forEach((m,k)=>{b+=T(2,y+14,['0.02 ms of work: at ','1 ms of work: at '][k]+m.t+' ms it wakes up',{fs:13,w:700});y+=22;const y0=y;
      N.forEach((n,i)=>{const v=m.owed[i],c=C[n],on=v>=0;b+=T(2,y+16,n,{fs:12.5})+rect(on?mid:mid+v*u,y,Math.abs(v)*u,22,on?mix(c,42):'none',c,{d:!on})+T(mid+v*u+(on?6:-6),y+16,sg(v),{a:on?'start':'end',w:700});y+=27});
      b+=line(mid,y0-3,mid,y,I,1.4);b+=T(2,y+13,m.first?'only the notebook may be picked: it runs at once':'the notebook may not: the running evaluator goes on',{w:600});y+=32;say.push(N.map((n,i)=>n+' '+sg(m.owed[i])).join(', '))});
    return svg(W,y-8,b,say.join('; '))});

  // ---- what a sleeper is owed
  fig('fs-credit',W=>{const l=34,w=W-l-10,h=96,X=t=>l+t/140*w,lo=-1,hi=4;let y=0,b='';
    D.credit.forEach((c,k)=>{const y0=y+24,Y=v=>y0+(hi-v)/(hi-lo)*h;b+=T(2,y+14,['0.02 ms of work after each sleep','1 ms of work after each sleep'][k],{fs:13,w:700});
      [0,2,4].forEach(v=>{b+=line(l,Y(v),l+w,Y(v),v?L:M)+T(l-6,Y(v)+4,v,{a:'end',fill:M})});let thin='',thick='';c.line.forEach((p,i)=>{const q=c.line[i+1];if(!q)return;const seg='M'+r1(X(p[0]))+' '+r1(Y(p[1]))+'L'+r1(X(q[0]))+' '+r1(Y(q[1]));if(p[2]===1&&q[2]!==0)thick+=seg;else thin+=seg});
      b+='<path d="'+thin+'" fill="none" stroke="'+C.notebook+'" stroke-width="1.6"/><path d="'+thick+'" fill="none" stroke="'+C.notebook+'" stroke-width="4.5"/>';const ym=y0+h+8;c.ups.forEach(([t,wt])=>{b+=dot(X(t),ym,3.4,wt<.1?I:'var(--card)',I,1.4)});const mt=D.wake[k].t;b+=OSW.arrow(X(mt),ym-26,X(mt),ym-7,{c:K,w:2});y=ym+20});
    [0,20,40,60,80,100,120,140].forEach(t=>{b+=T(X(t),y,t,{a:t===140?'end':'middle',fill:M})});b+=T(l+w/2,y+17,'ms (left: ms that it is owed)',{a:'middle',fill:M});
    return svg(W,y+23,b,'With 0.02 ms of work the owed time climbs to 3 ms and stays; with 1 ms of work it goes up and down between -0.4 and 2')});

  // ---- the two rules
  const prog=(id,r)=>fig(id,W=>OSW.cpus({runs:r,end:140,by:'program',width:W}));prog('fs-cfs1',D.cfs);prog('fs-cfs2',D.eevdf);

  // ---- real-time
  fig('fs-rtfig',W=>{const l=4,w=W-8,X=t=>l+t*w;let b=T(l,14,'two ordinary programs',{fs:13,w:700});b+=rect(l,22,w,20,mix(C.trainer,36),C.trainer,{rx:0})+rect(l,42,w,20,mix(C.evaluator,40),C.evaluator,{rx:0})+T(l+8,37,'trainer 0.5 s, in many short turns')+T(l+8,57,'evaluator 0.5 s');
    b+=T(l,90,'the trainer is a real-time program',{fs:13,w:700})+rect(X(0),98,X(.95)-l,40,mix(C.trainer,36),C.trainer,{rx:0})+rect(X(.95),98,w*.05,40,mix(C.evaluator,60),C.evaluator,{rx:0})+T(l+8,123,'trainer 0.95 s')+T(W-4,155,'evaluator 0.05 s',{a:'end',w:700})+T(l,155,'0',{fill:M});return svg(W,160,b,'Of one second: ordinary, half each; real-time trainer 0.95 s, evaluator 0.05 s')});

  const all=()=>{stat.forEach(f=>f())};all();RD.onRender(()=>{all();aA.redraw()});RD.onResize(()=>{all();aA.redraw()});
})();
