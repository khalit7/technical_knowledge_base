// The figures of lesson 6, 2D, with the course's shared drawings (PTW). Numbers: lesson6/l6.json and card.json, checked by lesson6/check_numbers.py.
// DLS.sim: the loader's own scheme (batch b goes to worker b mod w, 2 batches a worker on order, a new one for each batch taken), with equal pages and no cost for passing on.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',Y='var(--c6)',G='var(--good)',R='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('dl-strip').innerHTML=PTW.strip({lesson:6});$('dl-place').textContent=PTW.place(6);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const cell=(x,y,w,h,v,c,o)=>{o=o||{};return rect(x+1,y+1,w-2,h-2,c?mix(c,28):'var(--card)',o.s||c||'var(--dim)',{rx:4,sw:o.sw,d:o.d})+T(x+w/2,y+h/2+4.8,v,{fs:o.fs||14,a:'middle',w:600})};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(640,RD.width(el)))})};

  // ---- the loader's scheme in time
  function sim(w,page,step,n){const mk=8*page,make=[],use=[],take=[],fin=[],free=Array(Math.max(1,w)).fill(0);let t=0,ready=0,pages=0;
    for(let b=0;b<n;b++){let s;if(!w){s=t;fin[b]=s+mk}else{s=Math.max(free[b%w],b<2*w?0:take[b-2*w]);fin[b]=s+mk;free[b%w]=fin[b]}
      make.push({b,w:w?b%w:0,from:s,to:fin[b]});if(w){if(fin[b]<=t)ready++;pages+=Math.max(0,Math.min(8,Math.floor((t-s)/page+1e-9)))}
      const at=Math.max(t,fin[b]);use.push({b,ask:t,from:at,to:at+step});take[b]=at;t=at+step}
    return {make,use,ready,pages,wait:use.reduce((a,u)=>a+u.from-u.ask,0)}}
  function lanes(W,w,page,step,end,o){const lb=(q,b)=>(Math.min(q.to,end)-q.from)/end*W>20?String(b):'',s=sim(w,page,step,60),cut=l=>l.filter(q=>q.from<end&&q.to>q.from).map(q=>({...q,to:Math.min(q.to,end)})),
      model=s.use.flatMap(u=>[{from:u.ask,to:u.from,kind:w?'wait':'other',label:w?'':lb({from:u.ask,to:u.from},u.b)},{from:u.from,to:u.to,kind:'work',label:lb(u,u.b)}]);
    const L=[{name:w?'your program and the model':'your program: makes a batch, then the step',bars:cut(model)}];for(let i=0;i<w;i++)L.push({name:'worker '+i,bars:cut(s.make.filter(m=>m.w===i).map(m=>({from:m.from,to:m.to,kind:'other',label:lb(m,m.b)})))});
    return PTW.lanes({lanes:L,end,unit:'ms',width:W,...o})}
  window.DLS={sim,lanes};

  // the opening: how often the next batch was ready, on the card
  fig('dl-f-open',W=>{let b='';[['no worker',0],['one worker',0],['two workers',99]].forEach(([n,k],i)=>{const y=i*58,w=W-4;b+=T(2,y+14,n+': ready '+k+' of 100 times',{fs:13,w:700})+rect(2,y+20,w,26,mix(O,30),O,{rx:4});if(k)b+=rect(2,y+20,Math.max(3,w*k/100),26,mix(B,45),B,{rx:k>5?4:0})});return PTW.svg(W,168,b,'No worker: ready 0 of 100 times. One worker: 0. Two workers: 99')});

  // section 1: nine characters, five windows
  const S=[2,0,0,1,0,2,0,0,2],CH='seehesees';
  fig('dl-f-win',W=>{const nw=70,c=Math.min(52,(W-nw-4)/9),h=30;let b=T(2,42,'text',{fs:13,w:600});S.forEach((v,i)=>{b+=T(nw+i*c+c/2,14,String(i),{fs:12,a:'middle',fill:M})+cell(nw+i*c,20,c,h,CH[i]+(c>34?' '+v:''),'')});
    for(let k=0;k<5;k++){const y=64+k*36;b+=T(2,y+20,'item '+k,{fs:13,w:600});for(let j=0;j<4;j++)b+=cell(nw+(k+j)*c,y,c,h,S[k+j],B);b+=cell(nw+(k+4)*c,y,c,h,S[k+4],'',{s:G,sw:2.4})}
    return PTW.svg(W,246,b,'Item 0 covers places 0 to 3 and place 4 for y; item 4 covers places 4 to 7 and place 8 for y')});

  // section 2: from numbers to batches
  const da=$('dl-dr-a'),ORD=[4,0,1,3,2],win=k=>[S.slice(k,k+4),S.slice(k+1,k+5)];
  const drawA=i=>{const W=Math.min(640,RD.width(da)),c=Math.min(52,(W-90)/5);let b=T(2,16,'the order',{fs:13,w:700});
    ORD.forEach((v,j)=>{const on=(i>=1&&i<=3&&j<2)||(i===4),col=i===4?(j<2?B:j<4?Y:O):on?B:'';b+=cell(2+j*c,24,c,34,v,col)});
    if(i===4){[[0,2,'batch 0',B],[2,2,'batch 1',Y],[4,1,'the rest',O]].forEach(([a,n,s])=>{b+=T(2+(a+n/2)*c,76,s,{fs:12.5,a:'middle',w:600})})}
    const q=Math.min(38,(W-86)/9),x0=66,x1=x0+4*q+20,row=(y,k)=>T(2,y+21,'item '+k,{fs:13,w:600})+win(k)[0].map((v,j)=>cell(x0+j*q,y,q,32,v,B)).join('')+win(k)[1].map((v,j)=>cell(x1+j*q,y,q,32,v,G)).join('');
    if(i>=2&&i<4)b+='<g class="'+(i===2?'rd-new':'')+'">'+T(x0,100,'x',{fs:13,w:700})+T(x1,100,'y',{fs:13,w:700})+row(108,4)+row(146,0)+'</g>';
    if(i===3)b+='<g class="rd-new">'+PTW.arrow(x0+2*q,182,x0+2*q,206,{c:'var(--ink)',w:2})+PTW.arrow(x1+2*q,182,x1+2*q,206,{c:'var(--ink)',w:2})+[[x0,0],[x1,1]].map(([x,z])=>rect(x-4,210,4*q+8,72,'none',z?G:B,{sw:2})+[4,0].map((k,r)=>win(k)[z].map((v,j)=>cell(x+j*q,214+r*32,q,32,v,z?G:B)).join('')).join('')+T(x+2*q,300,z?'y (2, 4)':'x (2, 4)',{fs:12.5,a:'middle',w:600})).join('')+T(2,250,'batch 0',{fs:13,w:700})+'</g>';
    if(i===4)b+='<g class="rd-new">'+[['batch 0','items 4 and 0','(2, 4)',B],['batch 1','items 1 and 3','(2, 4)',Y],['batch 2','item 2 alone','(1, 4)',O]].map(([n,t,s,col],r)=>rect(2,104+r*56,W-4,46,mix(col,16),col)+T(14,104+r*56+28,n+': '+t,{fs:14,w:600})+T(W-14,104+r*56+28,s,{fs:14,a:'end',w:600})).join('')+'</g>';
    da.innerHTML=PTW.svg(W,306,b,['Five shuffled numbers','The first two numbers, 4 and 0','Items 4 and 0','Items 4 and 0 stacked to x and y of the shape (2, 4)','Batches of 2, 2 and 1 items'][i])};
  RD.anim({card:'dl-fig-a',ctl:'dl-ctl-a',n:5,ms:4200,list:'dl-sx-a',label:'Step',draw:drawA});

  // section 3: padding
  fig('dl-f-pad',W=>{const nw=52,c=Math.min(86,(W-nw-4)/3),X=[[2,0,0],[1,0,0],[2,0,0]],REAL=[2,1,3],LS=[['0.9808','2.3026','2.3026'],['0.9163','2.3026','2.3026'],['0.9808','2.3026','1.2040']],W3=['see','he','sees'];let b='';
    [['x, shape (3, 3)',X],['the loss at each place',LS]].forEach(([t,D],k)=>{const y=k*142;b+=T(2,y+14,t,{fs:13,w:700});D.forEach((r,i)=>{b+=T(2,y+42+i*36,W3[i],{fs:13,w:600});r.forEach((v,j)=>{b+=cell(nw+j*c,y+22+i*36,c,34,v,j<REAL[i]?B:O,{d:j>=REAL[i]})})})});
    return PTW.svg(W,276,b,'Fillers: the third place of see, the second and third of he. Each has the number 0 and the loss 2.3026')});

  // section 4: lanes
  [0,1,2].forEach(w=>fig('dl-f-l'+w,W=>lanes(W,w,10,50,450)));
  // the queue
  const db=$('dl-dr-b'),ST=[{t:0,m:['waits',''],w:[[0,2],[1,3]],r:[]},{t:80,m:['step with batch','0'],w:[[2,4],[3]],r:[1]},{t:130,m:['step with batch','1'],w:[[2,4],[3,5]],r:[]},{t:180,m:['step with batch','2'],w:[[4,6],[5]],r:[3]},{t:230,m:['step with batch','3'],w:[[4,6],[5,7]],r:[]}];
  const drawB=i=>{const W=Math.min(640,RD.width(db)),s=ST[i],x=Math.min(118,W*.3),c=44;let b=T(2,18,s.t+' ms',{fs:17,w:700});
    b+=T(x,48,'being made',{fs:12.5,fill:M})+T(x+100,48,'on order',{fs:12.5,fill:M});
    s.w.forEach((q,k)=>{const y=56+k*50;b+=T(2,y+26,'worker '+k,{fs:13,w:600});b+=cell(x+12,y,c,40,q[0],Y,{fs:15});b+=q[1]===undefined?T(x+122,y+25,'none',{fs:13,a:'middle',fill:M}):cell(x+100,y,c,40,q[1],'',{fs:15,d:1})});
    b+=T(2,186,'ready',{fs:13,w:600})+rect(x,162,W-x-4,40,'var(--soft)',L);b+=s.r.length?s.r.map((v,k)=>cell(x+12+k*(c+4),162,c,40,v,B,{fs:15})).join(''):T(x+14,187,'empty',{fs:13,fill:M});
    b+=T(2,246,'the model',{fs:13,w:600})+rect(x,220,W-x-4,42,i?mix(B,20):mix(O,16),i?B:O,{d:!i})+T(x+14,246,s.m.join(' ').trim(),{fs:14,w:600});
    b+=T(2,290,'used: '+(i<2?'none yet':Array.from({length:i-1},(_,k)=>k).join(', ')),{fs:13,fill:M});
    db.innerHTML=PTW.svg(W,298,b,s.t+' ms: worker 0 makes '+s.w[0][0]+', worker 1 makes '+s.w[1][0]+'; ready: '+(s.r.join(', ')||'none')+'; the model '+s.m.join(' '))};
  RD.anim({card:'dl-fig-b',ctl:'dl-ctl-b',n:5,ms:4600,list:'dl-sx-b',label:'Time',draw:drawB});

  // section 5: copies
  fig('dl-f-copy',W=>{const w=Math.min(190,(W-16)/2),x2=W-w-2,c=W/2,bw=Math.min(230,W-8);let b=rect(c-bw/2,2,bw,62,mix(O,16),O)+T(c,25,'your program',{fs:13,a:'middle',w:700})+T(c,48,'data.asked = 0',{fs:14,a:'middle',w:600});
    [[2,'worker 0','items 0, 1, 4, 5'],[x2,'worker 1','items 2, 3, 6, 7']].forEach(([x,n,t],k)=>{const m=x+w/2;b+=PTW.arrow(c+(k?30:-30),68,m,112,{c:'var(--ink)',w:2})+rect(x,116,w,84,mix(B,16),B)+T(m,138,n,{fs:13,a:'middle',w:700})+T(m,161,'its copy: 0 to 4',{fs:14,a:'middle',w:600})+T(m,184,t,{fs:12.5,a:'middle',fill:M})});
    b+=T(c,104,'a copy each',{fs:12.5,a:'middle',fill:M});return PTW.svg(W,204,b,'Your program keeps asked = 0; each worker counts from 0 to 4 in its own copy')});

  // section 7: three rounds of copy and step. Python hands over at once; from ordinary memory it stays until the copy is done
  const PIN={o:10.5,p:7.6,w:45.5};   // ms of a copy without and with pinned memory, and of the work: card.json
  [['dl-f-t0','ordinary memory',PIN.o,true],['dl-f-t1','pinned memory, non_blocking=True',PIN.p,false]].forEach(([id,n,c,stay])=>fig(id,W=>{const end=3*(PIN.o+PIN.w)+3,py=[],card=[];let t=0;for(let b=0;b<3;b++){const at=t,done=t+c;if(stay)py.push({from:b?at-PIN.w:0,to:done,kind:'wait',label:String(b)});else py.push({from:4*b,to:4*b+2.5,kind:'call',label:''});card.push({from:at,to:done,kind:'other',label:''},{from:done,to:done+PIN.w,kind:'work',label:'step '+b});t=done+PIN.w}
    return PTW.lanes({lanes:[{name:n+': Python',bars:py},{name:'the card',bars:card}],end,unit:'ms',width:W})}));

  // section 8: a stream and two workers
  fig('dl-f-iter',W=>{const nw=72,c=Math.min(56,(W-nw-4)/6);let b='';[['each reads everything: 12 items',()=>1],['shared out: 6 items',(n,k)=>n%2===k]].forEach(([t,f],g)=>{const y=g*124;b+=T(2,y+14,t,{fs:13,w:700});[0,1].forEach(k=>{b+=T(2,y+46+k*42,'worker '+k,{fs:13,w:600});for(let n=0;n<6;n++)b+=cell(nw+n*c,y+24+k*42,c,36,f(n,k)?n:'',f(n,k)?(k?Y:B):'',{d:!f(n,k)})})});
    return PTW.svg(W,234,b,'Above, both workers hand out 0 to 5. Below, worker 0 hands out 0, 2, 4 and worker 1 hands out 1, 3, 5')});

  // Try it
  const lab=()=>{const v=k=>+$('dl-r-'+k).value,p=v('page'),s=v('step'),w=v('work'),r=sim(w,p,s,100),box=(k,x)=>'<div><div class="k">'+k+'</div><div class="v">'+x+'</div></div>';
    $('dl-v-page').textContent=p+' ms';$('dl-v-step').textContent=s+' ms';$('dl-v-work').textContent=w;
    $('dl-lab-out').innerHTML=box('next batch ready',r.ready+' of 100')+box('the model waits, all in all',PTW.num(r.wait)+' ms')+box('time for a batch / time of a step',8*p+' / '+s+' = '+(+(8*p/s).toFixed(2)));
    $('dl-lab-fig').innerHTML=lanes(Math.min(900,RD.width($('dl-lab-fig'))),w,p,s,Math.max(200,8*p+6*s))};
  ['page','step','work'].forEach(k=>$('dl-r-'+k).addEventListener('input',lab));stat.push(lab);
  const all=()=>{stat.forEach(f=>f());drawA(0+(+$('dl-ctl-a-s').value));drawB(+$('dl-ctl-b-s').value)};stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);
})();
