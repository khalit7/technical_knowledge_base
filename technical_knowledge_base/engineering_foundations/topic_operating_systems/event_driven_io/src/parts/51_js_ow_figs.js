// The figures of lesson 14, 2D: the course's shared drawings (OSW) and 40_js_ow_data.js (OWD: the recorded runs).
(function(){
  if(!window.OSW||!window.RD||!window.OWD)return;const $=id=>document.getElementById(id),T=OSW.text,D=OWD,C1='var(--c1)',C3='var(--c3)',C4='var(--c4)',M='var(--mute)',L='var(--line)',BAD='var(--bad)',INK='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('ow-strip').innerHTML=OSW.strip({lesson:14});$('ow-place').textContent=OSW.place(14);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const line=(x,y,X,Y,c,o)=>{o=o||{};return '<line x1="'+r1(x)+'" y1="'+r1(y)+'" x2="'+r1(X)+'" y2="'+r1(Y)+'" stroke="'+(c||L)+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const dot=(x,y,r,f,s)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="1.6"/>';
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- hero: memory and the longest wait of the three collectors
  const NM=['a thread for each job','one thread','one thread, slow report'];
  fig('ow-hero',W=>{const w=W-96;let y=0,b='';[['mem','memory','MB',C1],['wait','longest wait','ms',BAD]].forEach(([k,t,u,c],g)=>{const mx=Math.max(...D.hero.map(h=>h[k]));b+=T(2,y+14,t,{w:700,fs:13.5});y+=24;D.hero.forEach((h,i)=>{const v=h[k],x=Math.max(2,v/mx*w),s=v>=10?Math.round(v).toLocaleString('en-GB'):v<1&&k==='mem'?v.toFixed(1):''+v;b+=T(2,y+12,NM[i])+rect(2,y+17,x,18,mix(c,38),c,{rx:3})+T(2+x+7,y+31,s+' '+u,{w:700});y+=43});y+=12});
    return svg(W,y-14,b,D.hero.map((h,i)=>NM[i]+': memory '+h.mem+' MB, longest wait '+h.wait+' ms').join('; '))});

  // ---- time axis with three jobs
  const J=[['job A',3],['job B',1],['job C',2]];
  const axis=(x,y,mx,step,u,H0)=>{let b='';for(let t=0;t<=mx+1e-9;t+=step)b+=line(x(t),H0,x(t),y,L)+T(x(t),y+16,(+t.toFixed(1))+(t+step>mx+1e-9?u:''),{a:t+step>mx+1e-9?'end':'middle',fill:M});return b};
  fig('ow-f1',W=>{const l=52,x=t=>l+t/3.15*(W-l-8);let b=axis(x,152,3,1,' s',6);J.forEach(([n,t],i)=>{const y=30+i*48;b+=T(2,y+4,n,{w:600})+(t<3?rect(x(t),y-9,x(3)-x(t),18,mix(BAD,25),BAD,{rx:3})+T((x(t)+x(3))/2,y+4,(x(3)-x(t)>130?'lies in the pipe: ':'waits ')+(3-t)+' s',{a:'middle',w:600}):line(x(0),y,x(3),y,M,{d:1,w:1.6})+T(x(1.5),y-7,'the thread sleeps here',{a:'middle',fill:M}))+dot(x(t),y,6,C1,'var(--card)')+line(x(3)+(t<3?0:9),y-13,x(3)+(t<3?0:9),y+13,INK,{w:3})});
    return svg(W,174,b,'The thread sleeps in the read of job A until 3 s. The line of job B lies in its pipe from 1 to 3 s, the line of job C from 2 to 3 s.')});
  fig('ow-f2',W=>{const l=70,x=t=>l+t/3.15*(W-l-8);let b=axis(x,152,3,1,' s',6);J.forEach(([n,t],i)=>{const y=30+i*48;b+=T(2,y+4,'thread '+n.slice(-1),{w:600})+line(x(0),y,x(t),y,C3,{d:1,w:2})+T(x(t/2),y-8,'sleeps',{a:'middle',fill:M})+dot(x(t),y,6,C1,'var(--card)')+(t<3?T(x(t)+12,y+4,'prints its line',{}):'')});
    return svg(W,174,b,'Thread B prints at 1 s, thread C at 2 s, thread A at 3 s: each when its line comes.')});
  fig('ow-f2b',W=>{const tot=D.own+D.stacks,w=W-4,a=D.own/tot*w;let b=T(2,12,'a thread for each: '+Math.round(tot)+' MB',{w:700})+rect(2,20,a,40,mix(C1,38),C1,{rx:3})+rect(2+a,20,w-a,40,mix(C4,38),C4,{rx:3})+T(2+a/2,37,'own memory',{a:'middle',w:600})+T(2+a/2,53,D.own.toFixed(1)+' MB',{a:'middle'})+T(2+a+(w-a)/2,37,'kernel stacks',{a:'middle',w:600})+T(2+a+(w-a)/2,53,D.stacks.toFixed(1)+' MB',{a:'middle'});b+=T(2,86,'one thread: '+D.hero[1].mem.toFixed(1)+' MB',{w:700})+rect(2,94,2,22,C1,C1,{rx:0});return svg(W,120,b,'10,000 threads: '+D.own+' MB own memory and '+D.stacks+' MB kernel stacks. One thread: '+D.hero[1].mem+' MB.')});

  // ---- the small machine: five jobs, 16 ms
  const S={1:[4],2:[],3:[4,9],4:[15],5:[]};
  fig('ow-f3',W=>{const l=44,cw=(W-l-4)/16,ch=Math.min(26,cw);let b='';for(let j=1;j<=5;j++){const y=8+(j-1)*(ch+8);b+=T(2,y+ch/2+4,'job '+j,{w:600});for(let t=1;t<=16;t++){const h=S[j].includes(t);b+=rect(l+(t-1)*cw+1.5,y,cw-3,ch,h?C1:'var(--soft)',h?C1:L,{rx:3})}}const Y=8+5*(ch+8)+12;[1,4,9,15].forEach(t=>b+=T(l+(t-.5)*cw,Y,t,{a:'middle',fill:M}));b+=T(l-6,Y,'ms',{a:'end',fill:M});
    return svg(W,Y+6,b,'16 rounds of 5 questions, 80 in all. Only four find a message: jobs 1 and 3 at 4 ms, job 3 at 9 ms, job 4 at 15 ms.')});
  fig('ow-f4',W=>{const l=52,x=t=>l+t/16*(W-l-10),E=[[4,'1 and 3'],[9,'3'],[15,'4']];let b='';E.forEach(([t])=>b+=line(x(t),10,x(t),182,L));for(let j=1;j<=5;j++){const y=20+(j-1)*28;b+=T(2,y+4,'job '+j,{w:600})+line(x(0),y,x(16),y,L);S[j].forEach(t=>b+=dot(x(t),y,6,C1,'var(--card)'))}
    b+=T(2,186,'thread',{w:600});let p=0;E.concat([[16,'']]).forEach(([t,n])=>{b+=line(x(p)+(p?7:0),182,x(t)-(n?7:0),182,C3,{d:1,w:2});if(n)b+=dot(x(t),182,6,C3,'var(--card)')+T(x(t),204,n,{a:'middle',w:700,fs:13});p=t});[0,4,9,15].forEach(t=>b+=T(x(t),224,t+(t?'':' ms'),{a:t?'middle':'start',fill:M}));
    return svg(W,230,b,'The thread sleeps in its question and is woken three times: at 4 ms with jobs 1 and 3, at 9 ms with job 3, at 15 ms with job 4.')});

  // ---- the cost of one question
  fig('ow-f5',W=>{const l=62,r=16,H=236,t0=14,ph=170,pw=W-l-r,x=n=>l+(Math.log10(n)-1)/3*pw,y=v=>t0+ph-(Math.log10(v)-1)/5*ph;let b='';[[100,'0.1 µs'],[1000,'1 µs'],[10000,'10 µs'],[100000,'100 µs'],[1000000,'1,000 µs']].forEach(([v,n])=>b+=line(l,y(v),l+pw,y(v),L)+T(l-6,y(v)+4,n,{a:'end',fill:M}));
    D.time.forEach(([n],i)=>b+=T(x(n),t0+ph+18,n.toLocaleString('en-GB'),{a:i===3?'end':'middle',fill:M}));b+=T(l+pw/2,H-8,'pipes on the list',{a:'middle',fill:M});
    [[1,'poll',BAD],[2,'epoll',C3]].forEach(([k,n,c])=>{b+='<polyline fill="none" stroke="'+c+'" stroke-width="2.4" points="'+D.time.map(d=>r1(x(d[0]))+','+r1(y(d[k]))).join(' ')+'"/>'+D.time.map(d=>dot(x(d[0]),y(d[k]),4,c)).join('');const d=D.time[k===1?2:3];b+=T(x(d[0])-(k===1?10:0),y(d[k])-10,n,{a:'end',w:700,fs:13.5,fill:c})});
    return svg(W,H,b,D.time.map(d=>d[0]+' pipes: poll '+(d[1]/1000).toFixed(1)+' microseconds, epoll '+(d[2]/1000).toFixed(2)).join('; '))});

  // ---- epoll, step by step
  const ST=['registers 1 to 5','asks: which are ready? sleeps','sleeps','awake: "3 is ready"','reads from job 3','asks again, sleeps'];
  const dA=i=>{const el=$('ow-dr-a'),W=RD.width(el),H=322,sl=i===1||i===2||i===5,hot=i>=2&&i<=4,data=i>=2&&i<4;let b=rect(2,2,W-4,62,mix(C1,sl?6:20),C1,{sw:1.8,d:sl})+T(14,22,'the collector, one thread',{w:700,fs:13})+T(14,46,ST[i],{fs:13});
    b+=rect(2,96,W-4,144,mix(C4,8),C4,{sw:1.8})+T(14,116,'the kernel',{w:700,fs:13});const g=8,bw=(W-28-4*g)/5;for(let j=0;j<5;j++){const x=14+j*(bw+g),h=j===2&&hot;b+=rect(x,130,bw,38,h?mix(C1,30):'var(--card)',h?C1:L,{rx:5,sw:h?2:1.2})+T(x+bw/2,147,''+(j+1),{a:'middle',w:700,fs:13})+T(x+bw/2,162,j===2&&data?'bytes':'empty',{a:'middle',fill:j===2&&data?INK:M});
      b+=rect(x+bw/2-23,272,46,26,'var(--card)',j===2&&i===2?C1:L,{rx:5,sw:j===2&&i===2?2:1.2})+T(x+bw/2,289,'job '+(j+1),{a:'middle',w:600})}
    b+=T(14,190,'list 6: 1, 2, 3, 4, 5',{w:600})+T(14,222,'ready list:',{w:600})+rect(88,206,46,24,i>=2&&i<5?mix(C1,38):'var(--card)',i>=2&&i<5?C1:L,{rx:5,sw:1.6})+T(111,222,i>=2&&i<5?'3':'empty',{a:'middle',w:i>=2&&i<5?700:400,fill:i>=2&&i<5?INK:M});
    const cx=14+2*(bw+g)+bw/2;if(i===0)b+=OSW.arrow(cx,66,cx,94,{c:C1,w:2.4});if(i===1||i===5)b+=OSW.arrow(cx,66,cx,94,{c:C1,w:2.4});if(i===2)b+=OSW.arrow(cx,270,cx,171,{c:C1,w:2.4});if(i===3)b+=OSW.arrow(cx,94,cx,66,{c:C4,w:2.4});if(i===4)b+=OSW.arrow(cx,128,cx,66,{c:C1,w:2.4});
    if(i===5)b+=T(146,222,'one more look at 3: empty',{fill:M});
    el.innerHTML=svg(W,H-18,b,'Step '+(i+1)+': the collector '+ST[i]+'. Ready list: '+(i>=2&&i<5?'3':'empty'))};
  const aA=RD.anim({card:'ow-fig-a',ctl:'ow-ctl-a',n:6,draw:dA,ms:4400,label:'Step of epoll',list:'ow-sx-a'});

  // ---- loop.py, step by step
  const SB=[['asks, sleeps','','',''],['handles the door','3','wants to connect',''],['handles the door','3','connected','accept() gives 5'],['asks, sleeps','','connected',''],['handles 5','5','sends "step 50"','recv(100): "job A: step 50"'],['handles 5','5','closes',"recv(100): b'' (the end)"]];
  const dB=i=>{const el=$('ow-dr-b'),W=RD.width(el),s=SB[i],sl=!s[1],five=i>=2;let b='',q=(W-20)/3;['ask','handle','ask again'].forEach((n,k)=>{const on=sl?k===(i?2:0):k===1;b+=rect(2+k*(q+8),2,q,34,on?mix(C1,34):'var(--soft)',on?C1:L,{rx:17,sw:on?2:1.2})+T(2+k*(q+8)+q/2,24,n,{a:'middle',w:on?700:400,fs:13})});
    b+=rect(2,54,W-4,72,mix(C1,sl?6:18),C1,{sw:1.8,d:sl})+T(14,75,'loop.py: '+s[0],{w:700,fs:13})+T(14,97,sl?'':'the question answered: '+s[1],{mono:0})+T(14,115,s[3],{mono:1});
    b+=T(2,152,'on the epoll list (4)',{w:600});const w2=(W-12)/2;b+=rect(2,162,w2,48,s[1]==='3'?mix(C1,34):'var(--card)',s[1]==='3'?C1:L,{sw:s[1]==='3'?2:1.2})+T(14,182,'3: the door',{w:700})+T(14,200,s[1]==='3'?'ready':'nobody there',{fill:M});
    b+=rect(10+w2,162,w2,48,five?(s[1]==='5'?mix(C1,34):'var(--card)'):'none',five?(s[1]==='5'?C1:L):L,{d:!five,sw:s[1]==='5'?2:1.2})+T(22+w2,182,five?'5: job A':'(free)',{w:five?700:400,fill:five?INK:M})+T(22+w2,200,!five?'':s[1]==='5'?'ready':'nothing yet',{fill:M});
    b+=rect(2,250,W-4,40,i?mix(C3,14):'none',i?C3:L,{d:!i})+T(14,275,i?'job A: '+s[2]:'(no job yet)',{w:i?700:400,fill:i?INK:M});if(s[2]&&i!==2&&i!==3){const X=i===1?2+w2/2:10+w2*1.5;b+=OSW.arrow(X,248,X,213,{c:C3,w:2.4})}
    el.innerHTML=svg(W,294,b,'Step '+(i+1)+'. The loop '+s[0]+'. '+(s[1]?'Ready: '+s[1]+'. ':'')+(i?'Job A: '+s[2]+'. ':'')+s[3])};
  const aB=RD.anim({card:'ow-fig-b',ctl:'ow-ctl-b',n:6,draw:dB,ms:4600,label:'Step of the loop',list:'ow-sx-b'});

  // ---- level and edge
  fig('ow-f7',W=>{const R=[['10 bytes came',10,1,1],['4 read, 6 left',6,1,0],['1 more byte came',7,1,1]],cw=Math.min(16,(W-150)/10),c=W-128;let b=T(c+30,14,'level',{a:'middle',w:700})+T(c+96,14,'edge',{a:'middle',w:700});R.forEach(([n,k,l,e],i)=>{const y=26+i*62;b+=T(2,y+14,n,{w:600});for(let j=0;j<10;j++)b+=rect(2+j*cw,y+22,cw-3,20,j<k?mix(C1,42):'none',j<k?C1:L,{rx:2});[[l,c+30],[e,c+96]].forEach(([v,x])=>b+=rect(x-29,y+18,58,28,v?mix(C3,28):mix(BAD,18),v?C3:BAD,{rx:14})+T(x,y+37,v?'ready':'silent',{a:'middle',w:700}))});
    return svg(W,206,b,R.map(r=>r[0]+': level says ready, edge says '+(r[3]?'ready':'nothing')).join('; '))});

  // ---- slow_line.py: planned and real times
  fig('ow-f8a',W=>{const l=66,mx=3,x=t=>l+t/mx*(W-l-14),P=[.5,1,1.5,2],r=D.steps[1];let b=axis(x,150,mx,.5,' s',8);b+=T(2,34,'planned',{w:600})+T(2,82,'it came',{w:600})+T(2,126,'the loop',{w:600});b+=rect(x(.7),111,x(r)-x(.7),24,mix(BAD,25),BAD,{rx:3})+T((x(.7)+x(r))/2,127,'report',{a:'middle',w:700});P.forEach((p,i)=>{const s=D.steps[i];b+=line(x(p),30,x(s),78,M,{d:1,w:1.4})+dot(x(p),30,9,'var(--card)',C1)+T(x(p),34,i,{a:'middle',w:700})+dot(x(s),78,9,i?mix(BAD,30):mix(C3,30),i?BAD:C3)+T(x(s),82,i,{a:'middle',w:700})});
    return svg(W,172,b,'Planned: steps at '+P.join(', ')+' s. They came at '+D.steps.join(', ')+' s. The report held the loop from 0.7 to '+r+' s.')});
  fig('ow-f8',W=>{const N=['inside the loop','in a helper thread','in a helper process'],mx=Math.max(...D.stop.flat()),w=W-80;let y=0,b='';D.stop.forEach((v,i)=>{b+=T(2,y+13,N[i],{w:600});v.forEach((q,k)=>{const Y=y+20+k*17,X=Math.max(2,q/mx*w),c=i===2?C3:BAD;b+=rect(2,Y,X,14,mix(c,38),c,{rx:2})+T(X+9,Y+12,q.toLocaleString('en-GB')+' ms',{w:600})});y+=82});
    return svg(W,y-8,b,D.stop.map((v,i)=>N[i]+': '+v.join(', ')+' ms').join('; '))});

  // ---- epoll against io_uring: who reads
  fig('ow-f9',W=>{const two=W>=470,pw=two?(W-24)/2:W,A=[['epoll',[['>','which are ready?'],['<','4 is ready'],['>','read from 4'],['<','here are the bytes']]],['io_uring',[['>','read from 3, 4 and 5'],['.','the kernel reads'],['<','4 is done'],['.','(bytes already in memory)']]]];let b='';
    A.forEach(([n,R],k)=>{const x=two?k*(pw+24):0,y=two?0:k*262,a=x+30,z=x+pw-30;b+=T(x+pw/2,y+15,n,{a:'middle',w:700,fs:14})+rect(x+2,y+24,66,24,mix(C1,20),C1,{rx:4})+T(x+35,y+40,'program',{a:'middle',w:600})+rect(x+pw-68,y+24,66,24,mix(C4,20),C4,{rx:4})+T(x+pw-35,y+40,'kernel',{a:'middle',w:600})+line(a,y+48,a,y+240,C1,{w:1.6})+line(z,y+48,z,y+240,C4,{w:1.6});
      R.forEach(([d,t],i)=>{const Y=y+84+i*44;b+=T((a+z)/2,Y-8,t,{a:'middle'});if(d==='>')b+=OSW.arrow(a+2,Y,z-3,Y,{c:C1,w:2});if(d==='<')b+=OSW.arrow(z-2,Y,a+3,Y,{c:C4,w:2})})});
    return svg(W,two?246:506,b,'epoll: the program asks which are ready, gets 4, then reads from 4 and gets the bytes. io_uring: the program hands in reads from 3, 4 and 5; the kernel reads and reports that 4 is done, with the bytes already in the program\u2019s memory.')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(()=>{all();aA.redraw();aB.redraw()});RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
