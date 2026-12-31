// The figures of lesson 13, 2D: the course's shared drawings (OSW) and 40_js_wd_data.js (WDD: the small machine and the recorded run).
(function(){
  if(!window.OSW||!window.RD||!window.WDD)return;const $=id=>document.getElementById(id),T=OSW.text,D=WDD,C1='var(--c1)',C3='var(--c3)',C4='var(--c4)',M='var(--mute)',L='var(--line)',BAD='var(--bad)',GOOD='var(--good)',INK='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('wd-strip').innerHTML=OSW.strip({lesson:13});$('wd-place').textContent=OSW.place(13);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const lines=(x,y,A,o)=>A.map((t,i)=>T(x,y+i*16,t,o||{})).join(''),svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const ST='step thread',SV='saver thread';

  // ---- hero: two looks, 60 s apart
  fig('wd-hero',W=>{const N=[[ST,C1,D.cpu[0]],[SV,C3,D.cpu[1]]],w=W-4;let y=2,b='';N.forEach(([n,c,t])=>{const h=104;b+=rect(2,y,w,h,mix(c,10),c,{sw:1.6})+T(12,y+20,n,{fs:13,w:700})+T(W-12,y+20,'asleep',{a:'end',w:600,fill:M});
      ['first look','60 s later'].forEach((q,i)=>{const yy=y+32+i*33;b+=rect(10,yy,w-16,27,'var(--card)',L,{rx:4})+T(18,yy+18,q)+T(W-14,yy+18,t.toLocaleString('en-GB')+' ns',{a:'end',w:700,mono:1})});y+=h+10});
    return svg(W,y-6,b,'Two threads, both asleep. CPU time of the step thread '+D.cpu[0]+' ns at both looks, of the saver thread '+D.cpu[1]+' ns at both looks.')});

  // ---- three ways to wait
  fig('wd-askfig',W=>{const w=W-4,rows=[['asks without a pause',0],['asks, naps, asks',1],['sleeps until it is told',2]],late=.86;let y=0,b='',x=t=>2+t*w;rows.forEach(([n,k])=>{b+=T(2,y+13,n,{w:600,fs:12.5});const yy=y+20,h=26;b+=rect(2,yy,w,h,mix(C1,8),L,{rx:3});
      if(k===0)b+=rect(2,yy,late*w,h,mix(C1,55),C1,{rx:3});if(k===1)for(let i=0;i<10;i++)b+=rect(x(i*.105),yy,5,h,mix(C1,60),C1,{rx:1});if(k===2)b+=rect(2,yy,5,h,mix(C1,60),C1,{rx:1});
      const g=k===1?.945:late;b+=rect(x(g),yy,x(1)-x(g),h,mix(GOOD,45),GOOD,{rx:3});y+=62});
    b+='<line x1="'+x(late)+'" x2="'+x(late)+'" y1="16" y2="'+(y-8)+'" stroke="'+INK+'" stroke-width="1.6" stroke-dasharray="4 3"/>'+T(x(late)-5,y+6,'the batch is there',{a:'end',w:600});b+=rect(2,y+16,13,13,mix(C1,55),C1,{rx:2})+T(20,y+27,'looks')+rect(66,y+16,13,13,mix(C1,8),L,{rx:2})+T(84,y+27,'sleeps')+rect(136,y+16,13,13,mix(GOOD,45),GOOD,{rx:2})+T(154,y+27,'works with the batch');
    return svg(W,y+34,b,'Three waits. Asking without a pause: on the CPU until the batch is there. Asking with naps: short looks, and it notices the batch late. Sleeping until told: one look, asleep, and awake as soon as the batch is there.')});

  // ---- the lost wake-up
  const RA=[{t:0,text:'takes the lock, looks: empty',value:'empty'},{t:0,text:'gives the lock back',value:'empty'},{t:1,text:'takes the lock, puts batch 0 in',value:'batch 0'},{t:1,text:'wakes whoever sleeps: nobody',value:'batch 0'},{t:0,text:'goes to sleep',value:'batch 0',bad:true}];
  const dA=i=>{const el=$('wd-dr-a');el.innerHTML=OSW.threads({who:['trainer','loader'],middle:'queue',start:'empty',rows:RA,upTo:i+1,lost:'The trainer sleeps beside a finished batch.',width:RD.width(el)})};
  const aA=RD.anim({card:'wd-fig-a',ctl:'wd-ctl-a',n:5,draw:dA,ms:3800,label:'Step of the two threads',list:'wd-sx-a'});

  // ---- if instead of while: three threads
  fig('wd-iffig',W=>{const R=[['consumer 1',C1,'finds the queue empty and sleeps',0],['loader',C4,'puts one batch in, wakes consumer 1',1],['consumer 2',C3,'comes by, gets the lock first, takes the batch',0],['consumer 1',C1,'has the lock back, does not look again, takes: IndexError',0,1]],nw=86,qw=34;let y=2,b='';
    R.forEach(([n,c,t,q,bad],i)=>{const A=OSW.wrap((i+1)+'. '+t,W-nw-qw-34,12),h=Math.max(34,A.length*16+14),k=bad?BAD:c;b+=rect(2,y,W-qw-12,h,mix(k,bad?26:13),k,{rx:5})+T(10,y+h/2+4,n,{w:700})+lines(nw+10,y+h/2+4-(A.length-1)*8,A)+rect(W-qw-4,y,qw,h,'var(--soft)',L,{rx:4})+T(W-qw/2-4,y+h/2+5,''+q,{a:'middle',w:700,fs:14});y+=h+7});return svg(W,y,b,R.map((r,i)=>(i+1)+', '+r[0]+': '+r[2]+'; batches in the queue '+r[3]).join('; '))});

  // ---- the bounded queue over time (small machine: put, taken, done)
  const Q=D.q,made=Q.put.map((p,i)=>(i?Q.put[i-1]:0)+3),NOW=[3,9,12,15,17,52];
  const SAY=['3 ms: batch 0 goes straight to the trainer','9 ms: 1 and 2 are in, full','12 ms: a place was free, 3 is in','15 ms: 4 is ready, but no place','17 ms: 2 is taken, 4 goes in','52 ms: all seven steps are done'];
  const dB=i=>{const el=$('wd-dr-b'),W=RD.width(el),now=NOW[i],top=40,k=6.6,H=top+52*k+34,y=t=>top+t*k,ax=28,mw=74,cw=(W-ax-mw-14)/2,xl=ax,xm=ax+cw+6,xr=xm+mw+6;let b=T(xl+cw/2,14,'loader',{a:'middle',w:700,fs:13})+T(xm+mw/2,14,'queue',{a:'middle',w:700,fs:13})+T(xr+cw/2,14,'trainer',{a:'middle',w:700,fs:13});
    for(let t=0;t<=50;t+=10)b+='<line x1="'+ax+'" x2="'+(W-2)+'" y1="'+y(t)+'" y2="'+y(t)+'" stroke="'+L+'"/>'+T(ax-5,y(t)+4,t+(t===0?' ms':''),{a:'end',fill:M,fs:11});
    const seg=(x,a,z,c,t,sleep)=>{if(a>=now)return;const e=Math.min(z,now),h=(e-a)*k;b+=rect(x,y(a)+.8,cw,h-1.6,sleep?mix(c,7):mix(c,38),c,{rx:3,d:sleep});if(h>14)b+=T(x+cw/2,y(a)+h/2+4,t,{a:'middle',w:sleep?400:700,fill:sleep?M:INK})};
    Q.put.forEach((p,j)=>{const s=j?Q.put[j-1]:0;seg(xl,s,s+3,C4,''+j);if(p>s+3)seg(xl,s+3,p,C4,'sleeps',1)});seg(xr,0,3,C1,'sleeps',1);Q.taken.forEach((g,j)=>seg(xr,g,Q.done[j],C1,'step '+j));
    const inq=Q.put.map((p,j)=>j).filter(j=>Q.put[j]<=now&&Q.taken[j]>now),bh=26,by=Math.min(Math.max(y(now)-bh/2,top),H-60);b+='<line x1="'+ax+'" x2="'+(W-2)+'" y1="'+y(now)+'" y2="'+y(now)+'" stroke="'+INK+'" stroke-width="1.8"/>';
    [0,1].forEach(s=>{const x=xm+s*(mw/2)+1,j=inq[s];b+=rect(x,by,mw/2-3,bh,j===undefined?'var(--card)':mix(GOOD,35),j===undefined?M:GOOD,{rx:4,d:j===undefined,sw:1.6})+(j===undefined?'':T(x+mw/4-1.5,by+18,''+j,{a:'middle',w:700,fs:14}))});
    b+=T(2,H-8,SAY[i],{w:700,fs:13});el.innerHTML=svg(W,H,b,'Up to '+now+' ms: '+SAY[i]+'. In the queue: '+(inq.length?'batches '+inq.join(' and '):'nothing')+'.')};
  const aB=RD.anim({card:'wd-fig-b',ctl:'wd-ctl-b',n:6,draw:dB,ms:4200,label:'Moment',list:'wd-sx-b'});

  // ---- six downloads, two places
  fig('wd-semfig',W=>{const lw=62,w=(W-lw-4)/3,h=26;let b='';for(let r=0;r<3;r++)b+=T(lw+r*w+w/2,14,'second '+(r+1),{a:'middle',fill:M});for(let i=0;i<6;i++){const y=22+i*32,r=Math.floor(i/2);b+=T(2,y+17,'thread '+(i+1));if(r)b+=rect(lw,y,r*w-2,h,mix(C1,7),C1,{rx:3,d:1})+(r*w>54?T(lw+r*w/2,y+17,'sleeps',{a:'middle',fill:M}):'');b+=rect(lw+r*w,y,w-2,h,mix(C1,40),C1,{rx:3})+T(lw+r*w+w/2,y+17,'file '+(i+1),{a:'middle',w:600})}
    return svg(W,216,b,'Threads 1 and 2 fetch in the first second, 3 and 4 in the second, 5 and 6 in the third; the others sleep until a place is free.')});

  // ---- the deadlock step by step
  const RC=[{t:0,text:'takes model',value:'model: step, log: free'},{t:1,text:'takes log',value:'model: step, log: saver'},{t:0,text:'wants log: sleeps',value:'model: step, log: saver'},{t:1,text:'wants model: sleeps',value:'model: step, log: saver',bad:true}];
  const dC=i=>{const el=$('wd-dr-c');el.innerHTML=OSW.threads({who:[ST,SV],middle:'who holds it',start:'model: free, log: free',rows:RC,upTo:i+1,lost:'Each holds what the other one needs. Both sleep.',width:RD.width(el)})};
  const aC=RD.anim({card:'wd-fig-c',ctl:'wd-ctl-c',n:4,draw:dC,ms:3800,label:'Step of the two threads',list:'wd-sx-c'});

  // ---- the circle
  fig('wd-circle',W=>{const bw=Math.min(118,W*.33),bh=40,H=172,x2=W-bw-2,y2=H-bh-4,B=(x,y,t,c,r)=>rect(x,y,bw,bh,mix(c,14),c,{rx:r,sw:1.8})+T(x+bw/2,y+25,t,{a:'middle',w:700,fs:13}),mid=W/2,A=(x,y,X,Y)=>OSW.arrow(x,y,X,Y,{c:INK,w:2});
    const b=B(2,4,ST,C1,8)+B(x2,4,'log',C4,20)+B(x2,y2,SV,C3,8)+B(2,y2,'model',C4,20)+A(bw+6,24,x2-4,24)+T(mid,16,'waits for',{a:'middle'})+A(x2+bw/2,48,x2+bw/2,y2-4)+T(x2+bw/2-8,H/2+4,'is held by',{a:'end'})+A(x2-4,y2+20,bw+6,y2+20)+T(mid,y2+12,'waits for',{a:'middle'})+A(2+bw/2,y2-4,2+bw/2,48)+T(2+bw/2+8,H/2+4,'is held by');
    return svg(W,H,b,'The step thread waits for log, which is held by the saver thread, which waits for model, which is held by the step thread.')});

  // ---- the reader is the scheduler
  let mode='opp',order=[];const ends={opp:new Map(),same:new Map()},PR={opp:[['model','log'],['log','model']],same:[['model','log'],['model','log']]};
  const play=()=>{const h={model:-1,log:-1},at=[0,0],rows=[],ask=[false,false],val=()=>['model','log'].map(l=>l+': '+(h[l]<0?'free':h[l]?'saver':'step')).join(', ');
    const nxt=t=>{const p=PR[mode][t];return at[t]>3?null:at[t]<2?['take',p[at[t]]]:['give',p[3-at[t]]]},stuck=t=>{const n=nxt(t);return !!n&&n[0]==='take'&&h[n[1]]>=0};
    order.forEach(t=>{const n=nxt(t);if(stuck(t)){ask[t]=true;rows.push({t:t,text:'wants '+n[1]+': sleeps',value:val(),bad:stuck(1-t)});return}ask[t]=false;h[n[1]]=n[0]==='take'?t:-1;at[t]++;rows.push({t:t,text:(n[0]==='take'?'takes ':'gives back ')+n[1],value:val()})});
    return {at,rows,ask,stuck:[stuck(0),stuck(1)],done:at[0]>3&&at[1]>3,dead:stuck(0)&&stuck(1)}};
  const walk=()=>{const keep=order,o=[];order=[];for(const t of keep){if(!play().stuck[t])o.push(t);order=order.concat(t)}order=keep;return o.join('')};
  const dY=()=>{const el=$('wd-yfig'),s=play(),say=$('wd-ysay'),end=s.done||s.dead,E=ends[mode];el.innerHTML=OSW.threads({who:[ST,SV],middle:'who holds it',start:'model: free, log: free',rows:s.rows,width:RD.width(el)});if(end)E.set(walk(),s.dead);
    [0,1].forEach(t=>{$('wd-y'+(t+1)).disabled=end||s.at[t]>3||(s.stuck[t]&&s.ask[t])});say.className='say'+(s.dead?' bad':'');const n=E.size,d=[...E.values()].filter(x=>x).length,all=D[mode].end_well+D[mode].stuck;
    say.textContent=(s.dead?'Stuck: each waits for the lock that the other one holds. ':s.done?'Both are done. ':'')+(end?'You have found '+n+' of the '+all+' ways'+(d?', '+d+' of them stuck.':', none of them stuck.'):order.length?'Go on until both are done, or nobody can move.':mode==='opp'?'Can you get both threads stuck? And can you bring both to the end?':'Both take model first. Try to get them stuck.')};
  const go=t=>{const s=play();if(!s.done&&!s.dead&&s.at[t]<4&&!(s.stuck[t]&&s.ask[t])){order.push(t);dY()}};$('wd-y1').onclick=()=>go(0);$('wd-y2').onclick=()=>go(1);$('wd-y0').onclick=()=>{order=[];dY()};
  $('wd-ymode').querySelectorAll('button').forEach(b=>b.onclick=()=>{mode=b.dataset.m;order=[];$('wd-ymode').querySelectorAll('button').forEach(q=>q.classList.toggle('on',q===b));dY()});

  // ---- one order: arrows between locks
  fig('wd-orderfig',W=>{const g=14,w=(W-g)/2,H=212,cw=Math.min(96,w-40);let b='';[['opposite order',1],['one order',0]].forEach(([n,o],k)=>{const x=k*(w+g),cx=x+w/2,c=o?BAD:GOOD;b+=rect(x+1,1,w-2,H-2,mix(c,6),c)+T(cx,21,n,{a:'middle',w:700,fs:13});[['model',1,38],['log',2,152]].forEach(([l,i,y])=>{b+=rect(cx-cw/2,y,cw,36,mix(C4,14),C4,{rx:18,sw:1.8})+T(cx,y+23,(o?'':i+' ')+l,{a:'middle',w:700,fs:13})});
      const A=(xx,y,Y,t,col,side)=>OSW.arrow(xx,y,xx,Y,{c:col,w:2.4})+T(xx+(side<0?-6:6),117,t,{a:side<0?'end':'start',w:600});b+=o?A(cx-14,78,148,'step',C1,-1)+A(cx+14,148,78,'saver',C3,1):A(cx-14,78,148,'step',C1,-1)+A(cx+14,78,148,'saver',C3,1)});
    return svg(W,H,b,'Opposite order: the step thread goes from model to log, the saver thread from log to model, a circle. One order: both go from lock 1, model, to lock 2, log.')});

  // ---- fork: the lock is copied, its holder is not
  fig('wd-forkfig',W=>{const g=14,w=(W-g)/2,H=232;let b='';[['trainer',0],['worker 0',1]].forEach(([n,k])=>{const x=k*(w+g),c=k?C3:C1;b+=rect(x+1,1,w-2,H-2,mix(c,8),c,{rx:10,sw:1.6})+T(x+12,21,n,{fs:13,w:700});
      b+=rect(x+10,34,w-20,50,mix(k?BAD:GOOD,20),k?BAD:GOOD,{sw:2})+T(x+w/2,55,'lock:',{a:'middle'})+T(x+w/2,74,k?'taken':'free',{a:'middle',w:700,fs:14});
      b+=rect(x+10,96,w-20,54,'var(--card)',c,{rx:5})+T(x+w/2,117,'main thread',{a:'middle',w:700})+T(x+w/2,137,k?'wants the lock, sleeps':'goes on',{a:'middle',fs:w<150?11:12});
      b+=rect(x+10,162,w-20,54,k?'none':'var(--card)',k?M:c,{rx:5,d:k})+T(x+w/2,183,'saver thread',{a:'middle',w:k?400:700,fill:k?M:INK})+T(x+w/2,203,k?'was not copied':'gave the lock back',{a:'middle',fill:k?M:INK,fs:w<150?11:12})});
    return svg(W,H,b,'Trainer: lock free, main thread goes on, saver thread gave the lock back. Worker 0: lock taken, its only thread wants the lock and sleeps, the saver thread was not copied.')});

  // ---- the four questions
  fig('wd-lookfig',W=>{const R=[['1. Working or sleeping?','ps, schedstat','S, and no CPU time in 60 s'],['2. On what kind of thing?','WCHAN','futex: on another thread'],['3. In which line?','py-spy, faulthandler, gdb','line 10 and line 18'],['4. Who should wake it?','your code','the saver thread should wake the step thread, and the step thread the saver thread']],w=W-4;let y=2,b='';
    R.forEach(([q,t,a],i)=>{const A=OSW.wrap(a,w-22,12.5),h=50+A.length*17+4;b+=rect(2,y,w,h,mix(i===3?GOOD:C1,9),i===3?GOOD:C1)+T(12,y+20,q,{fs:13.5,w:700})+T(12,y+38,'with: '+t,{fill:M})+A.map((l,j)=>T(12,y+57+j*17,l,{w:600,fs:12.5})).join('');y+=h;if(i<3){b+=OSW.arrow(W/2,y+1,W/2,y+15,{c:INK,w:2});y+=17}});return svg(W,y+2,b,R.map(r=>r.join(', ')).join('; '))});

  const all=()=>{stat.forEach(f=>f());dY()},re=()=>{all();aA.redraw();aB.redraw();aC.redraw()};all();RD.onRender(re);RD.onResize(re);
})();
