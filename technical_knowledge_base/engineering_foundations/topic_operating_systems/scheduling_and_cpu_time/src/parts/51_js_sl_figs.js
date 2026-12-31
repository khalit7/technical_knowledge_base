// The figures of lesson 5, 2D: the course's shared drawings (OSW) and 40_js_sl_data.js (SLD: the recorded runs and the small machine).
(function(){
  if(!window.OSW||!window.RD||!window.SLD)return;const $=id=>document.getElementById(id),T=OSW.text,D=SLD,C={trainer:'var(--c1)',evaluator:'var(--c3)',notebook:'var(--c2)',kernel:'var(--c4)'},M='var(--mute)',L='var(--line)',K=C.kernel,r1=x=>Math.round(x*10)/10;
  $('sl-strip').innerHTML=OSW.strip({lesson:5});$('sl-place').textContent=OSW.place(5);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 3"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- hero: clock against CPU time in the three runs
  fig('sl-hero',W=>{const left=78,mx=Math.max(...D.bars.flat().map(b=>b[1])),X=t=>t/mx*(W-left-52);let y=4,b='',say=[];
    D.bars.forEach((g,i)=>{b+=T(2,y+13,['the trainer alone','two busy programs','a busy one and one that mostly waits'][i],{fs:13,w:700});y+=21;
      g.forEach(([n,clk,cpu])=>{const c=C[n];b+=T(2,y+16,n,{fs:12.5})+rect(left,y,X(clk),23,'none',c,{rx:3,d:1})+rect(left,y,Math.max(2,X(cpu)),23,mix(c,42),c,{rx:3})+T(left+X(clk)+6,y+16,clk.toFixed(1)+' s',{w:700,fs:12.5});y+=29;say.push(n+' '+clk+' s on the clock, '+cpu+' s CPU')});y+=9});
    return svg(W,y-4,b,say.join('; '))});

  // ---- three states
  fig('sl-stfig',W=>{const bw=Math.min(122,W*.34),bh=54,H=262,A=[1,24],B=[W-bw-1,24],S=[(W-bw)/2,196];
    const box=([x,y],t,s,c)=>rect(x,y,bw,bh,mix(c,16),c,{sw:1.8})+T(x+bw/2,y+23,t,{a:'middle',fs:14,w:700})+T(x+bw/2,y+41,s,{a:'middle',fill:M});
    let b=box(A,'ready','wants a CPU',C.trainer)+box(B,'running','on a CPU',C.evaluator)+box(S,'sleeping','waits for something',C.notebook);
    const xa=A[0]+bw,xb=B[0],m=(xa+xb)/2,xr=Math.min(W-62,(B[0]+bw*.55+S[0]+bw*.8)/2+16);b+=arr(xa+3,38,xb-3,38,K)+T(m,30,'its turn',{a:'middle',w:600})+arr(xb-3,64,xa+3,64,K)+T(m,82,'slice over',{a:'middle',w:600});
    b+=arr(B[0]+bw*.55,82,S[0]+bw*.8,192,C.notebook)+T(xr,146,'asks and',{w:600})+T(xr,162,'must wait',{w:600});
    b+=arr(S[0]+bw*.2,192,A[0]+bw*.45,82,K)+T(Math.max(80,(S[0]+bw*.2+A[0]+bw*.45)/2-14),146,'it has come',{a:'end',w:600});
    b+=T(A[0]+bw/2,16,'letter R',{a:'middle',fill:M})+T(B[0]+bw/2,16,'letter R',{a:'middle',fill:M})+T(S[0]+bw+8,228,'letter S',{fill:M});
    return svg(W,H-6,b,'Ready to running: its turn. Running to ready: slice over. Running to sleeping: asks and must wait. Sleeping to ready: it has come.')});

  // ---- by hand
  // the queue at each moment, above the runs and on their time axis (front of the queue on top)
  const withQ=(o,Q)=>{const g=OSW.cpus(o),W=o.width,x0=+g.match(/<line x1="([\d.]+)"/)[1],X=t=>x0+t/o.end*(W-x0-14),up=o.upTo===undefined?o.end:o.upTo;let b=T(2,16,'queue',{fs:13,fill:M});
    Q.filter(q=>q[0]<up).forEach(([a,z,who])=>{z=Math.min(z,up);who.forEach((n,i)=>{b+=rect(X(a)+.5,3+i*18,X(z)-X(a)-1.5,16,mix(C[n],12),C[n],{rx:2,sw:1,d:1})+T((X(a)+X(z))/2,15+i*18,n[0].toUpperCase(),{a:'middle',fs:11,w:700})})});
    return svg(W,Math.max(...Q.map(q=>q[2].length))*18+6,b,'The queue: '+Q.map(q=>q[0]+' to '+q[1]+' '+q[2].join(', ')).join('; '))+g};
  const prog=(s,W,end,up)=>withQ({runs:s.runs,end:end,by:'program',asleep:{notebook:s.asleep},upTo:up,width:W},s.queue);
  fig('sl-fcfs',W=>prog(D.fcfs,W,33));fig('sl-wk1',W=>prog(D.rr,W,24));fig('sl-wk2',W=>prog(D.first,W,24));
  const dA=i=>{const el=$('sl-dr-a');el.innerHTML=prog(D.rr,RD.width(el),33,[3,6,7,10,13,16,17,18,22,23][i])};
  const aA=RD.anim({card:'sl-fig-a',ctl:'sl-ctl-a',n:10,draw:dA,ms:4200,label:'Step of the schedule',list:'sl-sx-a'});

  // ---- the timer
  fig('sl-tick',W=>{const top=46,h=40,X=t=>2+t/6*(W-5),ky=132;let b=T(2,14,'on the CPU:',{fs:13,fill:M});
    [['trainer',0],['evaluator',3]].forEach(([n,t])=>{b+=rect(X(t),top,X(t+3)-X(t),h,mix(C[n],28),C[n],{rx:3})+T(X(t+1.5),top-10,n,{a:'middle',fs:13,w:700})});
    for(let t=1;t<=6;t++){const big=t%3===0,x=X(t)-(t===6?4:0);b+=rect(x-3,top-5,6,h+10,K,'none',{rx:1})+line(x,top+h+7,x,ky-14,K,big?2.4:1.2)+T(t===6?W-3:x,ky,t+' ms',{a:t===6?'end':'middle',w:big?700:400})}
    b+=T(X(1.5),ky+24,'ticks 1 and 2: go on',{a:'middle',fill:M})+T(X(4.5),ky+24,'4 and 5: go on',{a:'middle',fill:M})+T(X(3),ky+46,'tick 3: the slice is over, switch',{a:'middle',w:700,fill:K});
    b+=rect(2,ky+60,11,11,K,'none',{rx:1})+T(19,ky+70,'the kernel, brought in by the timer');return svg(W,ky+78,b,'A tick every millisecond; at the third tick the kernel switches from the trainer to the evaluator')});

  // ---- one switch, step by step
  const VT=[['next','0x4a10'],['rax','812'],['rsp','0x7f20']],VE=[['next','0x51c8'],['rax','37'],['rsp','0x7e90']];
  const dB=i=>{const el=$('sl-dr-b'),W=RD.width(el),cw=Math.min(196,W-8),cx=(W-cw)/2,g=12,mw=(W-g)/2,my=228;let b='';
    const who=i<3?'trainer':'evaluator',inK=i>=1&&i<=4,regs=i<2?VT:i<4?null:VE,cc=inK?K:C[who];
    b+=rect(cx,1,cw,134,mix(cc,14),cc,{sw:2})+T(W/2,20,'the CPU',{a:'middle',fs:13.5,w:700})+T(W/2,37,inK?'kernel mode: the kernel':'user mode: '+who,{a:'middle',fill:M});
    const row=(x,y,w,n,v,c,hl)=>rect(x,y,w,23,hl?mix(c,34):'var(--card)',c,{rx:4,sw:hl?2:1})+T(x+7,y+16,n,{fs:12.5})+T(x+w-7,y+16,v,{a:'end',w:700,fs:12.5});
    VT.forEach(([n],k)=>{const c=regs===VT?C.trainer:regs===VE?C.evaluator:L;b+=row(cx+12,47+k*28,cw-24,n,regs?regs[k][1]:'...',c,i===4||i===5&&k===0)});
    b+=T(W/2,154,'looks up addresses in: '+(i<3?'the trainer\u2019s list':'the evaluator\u2019s list'),{a:'middle',w:i===3?700:400,fs:12.5,fill:i===3?K:'var(--ink)'});
    b+=T(2,my-12,'kept in the kernel\u2019s memory:',{fs:13,w:700});
    [['trainer',VT,i>=1],['evaluator',VE,i<4]].forEach(([n,v,on],k)=>{const x=1+k*(mw+g)-(k?1:0),c=C[n];b+=rect(x,my,mw-1,116,mix(c,on?12:3),on?c:L,{d:!on})+T(x+mw/2,my+18,n,{a:'middle',w:700});if(on)v.forEach(([a,z],j)=>{b+=row(x+7,my+27+j*28,mw-15,a,z,c,i===1&&!k)});else b+=T(x+mw/2,my+68,k?'back in the CPU':'in the CPU',{a:'middle',fill:M})});
    if(i===1)b+=arr(cx+22,161,mw*.72,my-26,C.trainer,3);if(i===4)b+=arr(W-mw*.45,my-6,cx+cw-22,162,C.evaluator,3);
    if(i===2)b+=T(W/2,182,'queue: evaluator is first',{a:'middle',w:700,fill:K,fs:13});
    el.innerHTML=svg(W,my+118,b,'Step '+(i+1)+': '+['the trainer computes','its registers are saved','the scheduler picks the evaluator','the address list changes','the evaluator\u2019s registers come back','the evaluator goes on'][i])};
  const aB=RD.anim({card:'sl-fig-b',ctl:'sl-ctl-b',n:6,draw:dB,ms:4400,label:'Step of the switch',list:'sl-sx-b'});

  // ---- the two counters
  fig('sl-cntfig',W=>{const left=78,mx=Math.max(...D.counts.flat().map(r=>Math.max(r[1],r[2]))),w=W-left-128,X=v=>v/mx*w;let y=4,b='',say=[];
    D.counts.forEach((g,i)=>{b+=T(2,y+13,['the trainer alone','two busy programs','a busy one and a sleeper'][i],{fs:13,w:700});y+=21;
      g.forEach(([n,v,f,q])=>{const vol=v>f,x=vol?v:f,c=C[n],qt=(q>=1?q.toFixed(2):q?q.toFixed(3):'0')+' s in the queue';b+=T(2,y+20,n)+rect(left,y,Math.max(2,X(x)),17,mix(c,42),c,{rx:3})+T(left+X(x)+6,y+13,x+(vol?' voluntary':' forced'),{w:700})+rect(left,y+20,Math.max(2,q/1.5*w),12,'none',c,{rx:2,d:q>.1})+T(left+Math.max(2,q/1.5*w)+6,y+31,qt,{fill:M});y+=40;say.push(n+': '+v+' voluntary, '+f+' forced, '+q+' s in the queue')});y+=7});
    return svg(W,y-4,b,say.join('; '))});

  // ---- nice
  fig('sl-nicefig',W=>{const left=56,w=W-left-2;let y=2,b='';D.nice.forEach(([n,t,e])=>{const a=t/100*w;b+=T(2,y+22,'nice '+n,{w:700})+rect(left,y,a-1,34,mix(C.trainer,36),C.trainer,{rx:3})+rect(left+a+1,y,Math.max(2,w-a-1),34,mix(C.evaluator,46),C.evaluator,{rx:3})+T(left+a/2,y+22,t.toFixed(1)+'%',{a:'middle',w:700,fs:13});if(e>15)b+=T(left+a+(w-a)/2,y+22,e.toFixed(1)+'%',{a:'middle',w:700,fs:13});else b+=T(left+a-7,y+22,e.toFixed(1)+'% \u2192',{a:'end'});y+=44});
    return svg(W,y-6,b,D.nice.map(r=>'nice '+r[0]+': trainer '+r[1]+'%, evaluator '+r[2]+'%').join('; '))});

  // ---- several CPUs
  fig('sl-two',W=>withQ({runs:D.two,end:16,by:'cpu',width:W},D.twoq));
  fig('sl-three',W=>{const left=78,w=W-left-4,X=v=>v/3*w;let y=2,b='';
    D.three.forEach((g,i)=>{b+=T(2,y+14,['our PC, a typical start','the virtual machine, every start'][i],{fs:13,w:700});y+=22;const y0=y;g.forEach((v,k)=>{const c=[C.trainer,C.evaluator,C.notebook][k];b+=T(2,y+15,'program '+(k+1))+rect(left,y,X(v),21,mix(c,38),c,{rx:3})+T(left+8,y+15,v.toFixed(2)+' s',{w:700});y+=26});b+=line(left+X(2),y0-3,left+X(2),y,'var(--ink)',1.6,1);y+=10});
    return svg(W,y-4,b,'CPU time of three busy programs on two CPUs: our PC '+D.three[0].join(', ')+' s; virtual machine '+D.three[1].join(', ')+' s')});

  // ---- load average
  fig('sl-loadfig',W=>{const l=30,r=10,t=12,h=170,X=s=>l+s/240*(W-l-r),Y=v=>t+h-v/4*h;let b='';for(let v=0;v<=4;v++)b+=line(l,Y(v),W-r,Y(v),L)+T(l-7,Y(v)+4,v,{a:'end',fill:M});[0,60,120,180,240].forEach(s=>{b+=T(X(s),t+h+17,s/60,{a:s===240?'end':'middle',fill:M})});b+=T((l+W-r)/2,t+h+33,'minutes after the start',{a:'middle',fill:M});
    b+=line(l,Y(4),W-r,Y(4),M,1.4,1)+T(W-r,Y(4)+15,'4 CPUs',{a:'end',fill:M});
    [['busy',C.trainer,0],['disk',C.notebook,1]].forEach(([k,c,d])=>{const p=[[0,0]].concat(D.load[k]);b+='<path d="M'+p.map(q=>r1(X(q[0]))+' '+r1(Y(q[1]))).join('L')+'" fill="none" stroke="'+c+'" stroke-width="'+(d?2.4:6)+'"'+(d?' stroke-dasharray="7 5"':' opacity=".45"')+'/>'});
    let y=t+h+46;b+=line(4,y+6,30,y+6,C.trainer,6)+T(38,y+11,'three endless loops: CPUs 75% busy',{});y+=21;b+=line(4,y+6,30,y+6,C.notebook,2.4,1)+T(38,y+11,'three waiting for the disk: CPUs 0% busy',{});
    return svg(W,y+18,b,'Load average after 1, 2, 3, 4 minutes: loops '+D.load.busy.map(q=>q[1]).join(', ')+'; disk '+D.load.disk.map(q=>q[1]).join(', '))});

  const all=()=>{stat.forEach(f=>f())};all();RD.onRender(()=>{all();aA.redraw();aB.redraw()});RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
