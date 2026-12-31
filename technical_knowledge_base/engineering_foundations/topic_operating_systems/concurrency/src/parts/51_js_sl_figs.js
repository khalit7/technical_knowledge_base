// The figures of lesson 12, 2D: the course's shared drawings (OSW) and 40_js_sl_data.js (SLD: the recorded runs).
(function(){
  if(!window.OSW||!window.RD||!window.SLD)return;const $=id=>document.getElementById(id),T=OSW.text,D=SLD,C1='var(--c1)',C3='var(--c3)',M='var(--mute)',L='var(--line)',BAD='var(--bad)',r1=x=>Math.round(x*10)/10,fmt=n=>n.toLocaleString('en-GB');
  $('sl-strip').innerHTML=OSW.strip({lesson:12});$('sl-place').textContent=OSW.place(12);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},WHO=['thread 1','thread 2'];

  // ---- hero: five starts of count.py against 2,000,000
  fig('sl-hero',W=>{let y=2,b='';D.count.forEach((n,i)=>{const w=W-4,x=n/2e6*w;b+=rect(2,y,w,34,mix(BAD,7),BAD,{rx:3,d:1})+rect(2,y,x,34,mix(C1,38),C1,{rx:3})+T(10,y+22,fmt(n),{w:700,fs:13.5});const m=fmt(2e6-n),r=w-x;b+=T(2+x+r/2,y+22,r>112?m+' lost':m,{a:'middle',w:600});y+=43});
    return svg(W,y-4,b,'Results of five starts: '+D.count.map(fmt).join(', ')+'; each should be 2,000,000')});

  // ---- the memory of count.py
  fig('sl-memfig',W=>{const g=10,bw=(W-24-g)/2,H=330;let b=rect(1,1,W-2,H-2,'none','var(--ink)',{rx:10,sw:1.6})+T(12,21,'one process: count.py',{fs:13,w:700});
    b+=rect(12,34,W-24,92,mix('var(--c4)',13),'var(--c4)',{sw:1.8})+T(22,54,'shared: there once, for both threads',{w:700});
    b+=rect(22,66,Math.min(150,W*.4),44,'var(--card)','var(--c4)',{rx:5,sw:2})+T(32,93,'steps',{fs:14,w:700})+T(Math.min(172,W*.4+22)+10,84,'line, add,',{})+T(Math.min(172,W*.4+22)+10,101,'open files',{});
    [0,1].forEach(k=>{const x=12+k*(bw+g),c=k?C3:C1;b+=OSW.arrow(x+bw/2,182,k?Math.min(150,W*.4)-6:52,113,{c:c,w:2.4})+rect(x,184,bw,132,mix(c,13),c,{sw:1.8})+T(x+10,204,WHO[k],{fs:13,w:700});
      b+=rect(x+9,214,bw-18,42,'var(--card)',c,{rx:5})+T(x+16,232,'stack',{w:600})+T(x+16,248,k?'i = 90,211':'i = 412,876',{mono:1})+rect(x+9,263,bw-18,42,'var(--card)',c,{rx:5})+T(x+16,281,'registers',{w:600})+T(x+16,297,k?'611,940':'503,087',{mono:1})});
    return svg(W,H,b,'One process. Shared once: steps, line, add, open files. Thread 1 and thread 2 each have their own stack with their own i, and their own registers.')});

  // ---- a lost addition by hand
  const RA=[{t:0,text:'read: 20',value:'20'},{t:1,text:'read: 20',value:'20'},{t:0,text:'add 8: 28 in its register',value:'20'},{t:0,text:'write 28',value:'28'},{t:1,text:'add 5: 25 in its register',value:'28'},{t:1,text:'write 25',value:'25',bad:true}];
  const dA=i=>{const el=$('sl-dr-a');el.innerHTML=OSW.threads({who:WHO,middle:'counter',start:'20',rows:RA,upTo:i+1,lost:'20 + 8 + 5 should be 33. The 8 is lost.',width:RD.width(el)})};
  const aA=RD.anim({card:'sl-fig-a',ctl:'sl-ctl-a',n:6,draw:dA,ms:3600,label:'Step of the two threads',list:'sl-sx-a'});

  // ---- the reader is the scheduler
  let order=[];const seen=new Set(),ADD=[8,5];
  const play=()=>{let c=20;const reg=[0,0],at=[0,0],rows=[];order.forEach(t=>{const k=at[t]++;if(k===0){reg[t]=c;rows.push({t:t,text:'read: '+c,value:''+c})}else if(k===1){reg[t]+=ADD[t];rows.push({t:t,text:'add '+ADD[t]+': '+reg[t]+' in its register',value:''+c})}else{const lost=c!==reg[t]-ADD[t];c=reg[t];rows.push({t:t,text:'write '+c,value:''+c,bad:lost})}});return {c:c,at:at,rows:rows}};
  const dY=()=>{const el=$('sl-yfig'),s=play(),done=order.length===6,say=$('sl-ysay');el.innerHTML=OSW.threads({who:WHO,middle:'counter',start:'20',rows:s.rows,width:RD.width(el)});if(done)seen.add(order.join(''));
    $('sl-y1').disabled=s.at[0]>2;$('sl-y2').disabled=s.at[1]>2;say.className='say'+(done&&s.c!==33?' bad':'');
    say.textContent=done?(s.c===33?'33: right. One thread was completely done before the other one read.':s.c+': wrong. The '+(s.c===28?5:8)+' is lost.')+' You have tried '+seen.size+' of the 20 possible orders.':'The counter is '+s.c+'. '+(6-order.length)+' steps to go. Can you reach 33? And what else can come out?'};
  const go=t=>{if(play().at[t]<3){order.push(t);dY()}};$('sl-y1').onclick=()=>go(0);$('sl-y2').onclick=()=>go(1);$('sl-y0').onclick=()=>{order=[];dY()};

  // ---- how often is it wrong
  fig('sl-rarefig',W=>{const left=74,w=W-left-2;let y=20,b=T(2,12,'additions by each thread',{fill:M});D.rare.forEach(([n,k])=>{const x=k/3000*w,inside=x>120;b+=T(left-8,y+22,fmt(n),{a:'end',w:600,fs:12.5})+rect(left,y,w,32,'var(--soft)','none',{rx:3})+(k?rect(left,y,Math.max(2,x),32,mix(BAD,38),BAD,{rx:3}):'')+T(left+(inside?10:Math.max(2,x)+8),y+21,k?fmt(k)+' wrong':'0 wrong',{w:700});y+=40});
    return svg(W,y-4,b,D.rare.map(r=>fmt(r[0])+' additions: '+r[1]+' of 3,000 rounds wrong').join('; '))});

  // ---- the same with a lock
  fig('sl-lockfig',W=>OSW.threads({who:WHO,middle:'counter',start:'20',rows:[{t:0,text:'takes the lock',value:'20'},{t:0,text:'reads 20',value:'20'},{t:1,text:'wants the lock: must wait',value:'20'},{t:0,text:'adds 8, writes 28',value:'28'},{t:0,text:'gives the lock back',value:'28'},{t:1,text:'takes the lock',value:'28'},{t:1,text:'reads 28',value:'28'},{t:1,text:'adds 5, writes 33',value:'33'},{t:1,text:'gives the lock back',value:'33'}],lost:'33: nothing is lost.',width:W}));

  // ---- the price
  fig('sl-pricefig',W=>{const N=['1 thread, no lock','1 thread, a lock each time','2 threads, a lock each time','4 threads, a lock each time','2 threads, own sums'],mx=Math.max(...D.times.map(t=>t[3])),w=W-66;let y=2,b='';D.times.forEach((t,i)=>{const c=i>1&&i<4?BAD:C1,x=t[3]/mx*w,v=t[3]<20?t[3].toFixed(1):Math.round(t[3]);b+=T(2,y+12,N[i],{fs:12.5,w:600})+rect(2,y+18,Math.max(2,x),22,mix(c,38),c,{rx:3})+T(2+Math.max(2,x)+7,y+34,v+' ms',{w:700,fs:12.5});y+=50});
    return svg(W,y-4,b,D.times.map((t,i)=>N[i]+': '+t[3]+' ms').join('; '))});

  // ---- a lock with a race; the atomic exchange
  fig('sl-at1',W=>OSW.threads({who:WHO,middle:'taken',start:'0',rows:[{t:0,text:'looks: 0, free',value:'0'},{t:1,text:'looks: 0, free',value:'0'},{t:0,text:'writes 1, goes in',value:'1'},{t:1,text:'writes 1, goes in',value:'1',bad:true}],lost:'Both hold "the" lock.',width:W}));
  fig('sl-at2',W=>OSW.threads({who:WHO,middle:'taken',start:'0',rows:[{t:0,text:'exchange: writes 1, gets 0. Goes in',value:'1'},{t:1,text:'exchange: writes 1, gets 1. Tries again',value:'1'},{t:0,text:'is done, writes 0',value:'0'},{t:1,text:'exchange: writes 1, gets 0. Goes in',value:'1'}],width:W}));

  // ---- the futex lock
  const RB=[{t:0,text:'0 becomes 1: has the lock',value:'1'},{t:1,text:'finds 1, writes 2',value:'2'},{t:1,text:'wait(number, 2): the kernel lets it sleep',value:'2'},{t:0,text:'writes 0, gets 2: wake(number, 1)',value:'0'},{t:1,text:'awake: writes 2, gets 0: has the lock',value:'2'},{t:1,text:'writes 0, gets 2: wake(number, 1), nobody there',value:'0'}];
  const dB=i=>{const el=$('sl-dr-b');el.innerHTML=OSW.threads({who:WHO,middle:'number',start:'0',rows:RB,upTo:i+1,lost:'0 free, 1 taken, 2 taken and somebody may sleep',width:RD.width(el)})};
  const aB=RD.anim({card:'sl-fig-b',ctl:'sl-ctl-b',n:6,draw:dB,ms:4400,label:'Step of the futex lock',list:'sl-sx-b'});

  // ---- the GIL stays with a stopped thread; Python's own handover
  fig('sl-gil1',W=>OSW.threads({who:WHO,middle:'counter; GIL',start:'20; thread 1',rows:[{t:0,text:'reads 20',value:'20; thread 1'},{t:0,text:'the kernel stops it',value:'20; thread 1'},{t:1,text:'wants to run Python: no GIL, sleeps',value:'20; thread 1'},{t:0,text:'goes on: adds 1, writes 21',value:'21; thread 1'},{t:0,text:'end of the loop\u2019s body: gives up the GIL',value:'21; free'},{t:1,text:'takes the GIL, reads 21',value:'21; thread 2'}],lost:'Nothing is lost.',width:W}));
  fig('sl-gil2',W=>OSW.threads({who:WHO,middle:'counter; GIL',start:'20; thread 1',rows:[{t:0,text:'reads 20',value:'20; thread 1'},{t:0,text:'calls int, then gives up the GIL',value:'20; free'},{t:1,text:'takes the GIL, adds for 5 ms',value:'150,020; thread 2'},{t:1,text:'gives up the GIL',value:'150,020; free'},{t:0,text:'takes the GIL, adds 1 to its 20, writes 21',value:'21; thread 1',bad:true}],lost:'150,000 additions are lost.',width:W}));

  // ---- the GIL: once with one thread, once each with two
  fig('sl-gilfig',W=>{const mx=Math.max(...D.gil.flatMap(g=>[g[1],g[2]])),w=W-62;let y=2,b='';D.gil.forEach(([n,a,z])=>{b+=T(2,y+12,n.replace(', Python without the GIL (3.14)',', without the GIL'),{fs:12.5,w:600});const c=z>1.6*a?BAD:C3;[[a,C1],[z,c]].forEach(([v,k],i)=>{b+=rect(2,y+18+i*20,v/mx*w,17,mix(k,38),k,{rx:3})+T(2+v/mx*w+6,y+31+i*20,v.toFixed(2)+' s',{w:i?700:400})});y+=70});
    return svg(W,y-6,b,D.gil.map(g=>g[0]+': one thread '+g[1].toFixed(2)+' s, two threads with twice the work '+g[2].toFixed(2)+' s').join('; '))});

  const all=()=>{stat.forEach(f=>f());dY()};all();RD.onRender(()=>{all();aA.redraw();aB.redraw()});RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
