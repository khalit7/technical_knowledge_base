// The figures of lesson 4, 2D: the course's shared drawings (OSW) and 40_js_sg_data.js (SGD, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.SGD)return;const $=id=>document.getElementById(id),T=OSW.text,D=SGD,P='var(--c1)',W0='var(--c5)',W1='var(--c6)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('sg-strip').innerHTML=OSW.strip({lesson:4});$('sg-place').textContent=OSW.place(4);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const code=(x,y,s,o)=>T(x,y,s,Object.assign({mono:1,fs:12.5},o));
  const cross=(x,y,s)=>line(x-s,y-s,x+s,y+s,R,3.4)+line(x-s,y+s,x+s,y-s,R,3.4);
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};if(el)stat.push(d);return d};
  // a box with one or two centred lines
  const box=(x,y,w,h,c,a,b,o)=>{o=o||{};return rect(x,y,w,h,mix(c,o.lit?34:14),c,{sw:o.lit?2.4:1.3,d:o.d})+T(x+w/2,y+(b?h/2-3:h/2+5),a,{a:'middle',w:700,fs:13})+(b?T(x+w/2,y+h/2+14,b,{a:'middle',fs:12,fill:M}):'')};

  // ---- hero: TERM against KILL in time
  fig('sg-hero',W=>{const x=W*.4,w=W-2;let b='';
    [['kill 18: TERM',P],['kill -9: KILL',R]].forEach(([t,c],i)=>{const y=i*150;b+=T(2,y+16,t,{fs:14,w:700})+box(1,y+60,x-6,44,P,'training','step after step');
      b+=arr(x,y+28,x,y+57,c,3)+T(x,y+22,'signal',{a:'middle'});
      if(!i){const a=w-x-6,q=a/2;b+=box(x+6,y+60,q-4,44,P,W>420?'finish the step':'finish','')+box(x+6+q,y+60,q-4,44,G,'save','ckpt.pt')+T(w,y+124,'exit code 0',{a:'end',w:700,fill:G})}
      else b+=rect(x+6,y+60,w-x-10,44,C,L,{d:1})+cross(x+24,y+82,9)+T(x+44,y+87,'nothing more',{fill:M,fs:13})+T(w,y+124,'exit code 137, no checkpoint',{a:'end',w:700,fill:R})});
    return svg(W,282,b,'With TERM the job finishes its step, saves and ends with 0. With KILL nothing more happens: exit code 137, no checkpoint')});

  // ---- senders, kernel, process
  fig('sg-send',W=>{const w=(W-16)/3;let b='';
    [['terminal','Ctrl-C'],['program','kill, docker'],['CPU','reports a fault']].forEach(([a,c],i)=>{const x=1+i*(w+7);b+=box(x,2,w,50,i<2?W1:M,a,c)+arr(x+w/2,54,x+w/2,92,K)+T(x+w/2+7,78,['2','15, 9','11'][i],{w:700,fs:13})});
    b+=rect(1,95,W-2,54,mix(K,16),K,{sw:1.6})+T(W/2,117,'the kernel',{a:'middle',w:700,fs:14})+T(W/2,137,'puts the number into the entry of the process',{a:'middle',fs:12});
    b+=arr(W/2,151,W/2,186,K,3)+box(W/2-90,189,180,50,P,'the process','default action, or its own');
    return svg(W,243,b,'A terminal, another program or a fault reported by the CPU: each goes through the kernel, which passes the number to the process')});

  // ---- stepper A: sent, pending, delivered
  const dA=i=>{const el=$('sg-dr-a'),W=RD.width(el),w=W/2-10;let b='';const run=i<2;
    b+=box(1,2,w,62,P,'trainer',['computes','computes','interrupted','interrupted','ends, or handler'][i],{lit:run||i===4})+box(W-w-1,2,w,62,W1,'a shell',i===0?'its user types kill':i===1?'kill 18':'its work is done',{lit:i===1});
    b+=rect(1,136,W-2,132,mix(K,12),K)+T(12,156,'the kernel',{w:700,fs:13})+rect(10,166,W-20,90,C,K,{rx:5})+T(20,185,'entry of the trainer',{fill:M});
    const c=(W-40)/5;[2,9,11,15,17].forEach((n,j)=>{const on=n===15&&(i===1||i===2);b+=rect(20+j*c,194,c-5,40,on?'var(--hl)':C,on?R:L,{sw:on?2.4:1,rx:4})+T(20+j*c+(c-5)/2,211,n,{a:'middle',w:on?700:400})+T(20+j*c+(c-5)/2,228,on?'mark':'·',{a:'middle',w:700,fill:on?R:M})});
    b+=T(20,250,i===1||i===2?'15 is pending':i>2?'15 taken off: delivered':'no mark',{w:600});
    if(i===1)b+=arr(W-w/2,66,W-w/2,134,W1,3)+T(W-w/2-8,104,'15 for the trainer',{a:'end'});
    if(i===2)b+=arr(w/2,66,w/2,134,K,3)+T(w/2+10,104,'into the kernel');
    if(i===3)b+=T(w/2-20,104,'on the way out: any marks?',{w:600});
    if(i===4)b+=arr(w/2,134,w/2,66,K,3)+T(w/2+10,104,'the action for 15');
    el.innerHTML=svg(W,272,b,['The trainer computes; no mark','kill puts mark 15 into the entry of the trainer','The trainer is interrupted and is in the kernel; 15 still pending','The kernel finds the mark and takes it off','The kernel carries out the action set for 15'][i])};
  const aA=RD.anim({card:'sg-fig-a',ctl:'sg-ctl-a',n:5,draw:dA,ms:4400,label:'Step of the signal',list:'sg-sx-a'});

  // ---- stepper B: the flag
  const dB=i=>{const el=$('sg-dr-b'),W=RD.width(el),w=W/2-8,l1=3,l2=i>=3?3:2,flag=i>=2;let b='';
    b+=T(2,14,'the loop, step 3',{w:700,fs:13});const S=['layer 1: update','layer 2: update','stop? look at the flag','save'],done=[1,i>=3,i>=4,i>=5],now=i<=0?0:i===3?1:i===4?2:i===5?3:-1;
    S.forEach((s,j)=>{const y=22+j*38,lit=j===now;b+=rect(1,y,w+10,32,mix(j===3?G:P,lit?34:done[j]?16:4),done[j]||lit?(j===3?G:P):L,{sw:lit?2.4:1,d:!done[j]&&!lit})+T(11,y+21,s,{w:lit?700:500,fill:done[j]||lit?'var(--ink)':M})});
    const hx=W-w+22,hw=w-24,on=i===1||i===2;b+=T(hx,14,'the handler',{w:700,fs:13})+rect(hx,22,hw,70,mix(K,on?30:5),on?K:L,{sw:on?2.4:1,d:!on})+code(hx+10,50,W<380?'stop=True':'stop = True',{w:i===2?700:400,fill:on?'var(--ink)':M})+T(hx+10,76,on?(i===1?'begins':'returns'):i?'is done':'waits',{fill:M});
    if(i===1)b+=arr(w+13,57,hx-3,57,R,3);if(i===2)b+=arr(hx-3,72,w+13,72,K,3);
    if(i===1)b+=T(hx,110,'TERM came',{w:700,fill:R});
    b+=T(hx,136,'the flag',{fill:M})+T(hx,158,flag?'True':'False',{w:700,fs:18,fill:flag?R:'var(--ink)'});
    b+=line(1,184,W-1,184,L)+[['layer 1',l1],['layer 2',l2]].map(([n,v],j)=>rect(1+j*(W/2),194,W/2-8,44,C,P)+T(12+j*W/2,221,n+' updates',{})+T(j*W/2+W/2-18,223,v,{a:'end',w:700,fs:18})).join('');
    b+=T(2,260,['Half a step: 3 and 2','The program leaves its line','One variable changed, no more','The step is whole: 3 and 3','No new step begins','Saved: 3 and 3'][i],{w:600,fs:13,fill:i<3?'var(--ink)':G});
    el.innerHTML=svg(W,268,b,['Layer 1 updated, layer 2 not; flag False','TERM: the handler begins','The handler sets the flag and returns','Layer 2 is updated','The loop sees the flag','The model is saved with 3 and 3'][i])};
  const aB=RD.anim({card:'sg-fig-b',ctl:'sg-ctl-b',n:6,draw:dB,ms:4000,label:'Step of the clean stop',list:'sg-sx-b'});

  // ---- busy.py in time
  fig('sg-latefig',W=>{const e=+D.busy,x0=8,X=t=>x0+(W-x0-34)*t/2.6;let b=T(x0,16,'the one line, computing in C',{w:700,fs:13})+rect(X(0),24,X(e)-X(0),40,mix(P,20),P,{rx:4})+T((X(0)+X(e))/2,49,'no turn for Python code',{a:'middle'});
    b+=arr(X(.5),112,X(.5),68,R,3)+T(X(.5)-4,128,'0.5 s: TERM sent',{w:600})+T(X(.5)-4,144,'and delivered',{fill:M});
    b+=rect(X(e),24,10,40,G,G,{rx:2})+arr(X(e)+5,176,X(e)+5,68,G,3)+T(X(e)+9,194,D.busy+' s: your handler',{a:'end',w:600,fill:G});
    b+=line(X(.5),160,X(e)-4,160,K,2)+T((X(.5)+X(e))/2,176,'held back: '+(e-.5).toFixed(1)+' s',{a:'middle',w:600});
    b+=line(x0,210,W-6,210,L);[0,1,2].forEach(t=>{b+=line(X(t),207,X(t),214,M)+T(X(t),229,t+' s',{a:t?'middle':'start',fill:M})});
    return svg(W,234,b,'The calculation runs from 0 to '+D.busy+' s. TERM is sent at 0.5 s; the handler runs only at '+D.busy+' s')});

  // ---- TERM and KILL
  fig('sg-killfig',W=>{const w=W/2-8;let b='';[['TERM, 15',P],['KILL, 9',R]].forEach(([t,c],i)=>{const x=i?W-w-1:1,m=x+w/2;b+=T(m,16,t,{a:'middle',w:700,fs:14});
      b+=i?rect(x,26,w,94,C,L,{d:1})+cross(m,62,14)+T(m,106,'no code runs',{a:'middle',w:600}):rect(x,26,w,94,mix(P,14),P,{sw:1.6})+T(m,46,'your program',{a:'middle',fill:M})+rect(x+10,56,w-20,50,C,G,{sw:2})+T(m,78,'handler',{a:'middle',w:700,fs:13})+T(m,96,'sets the flag',{a:'middle'});
      b+=i?'':arr(m,170,m,110,K,3);b+=rect(x,172,w,66,mix(K,16),K,{sw:1.6})+T(m,193,'the kernel',{a:'middle',w:700,fs:13})+T(m,212,i?'takes the process':'calls the function',{a:'middle'})+T(m,228,i?'away':'that you set',{a:'middle'})+arr(m,272,m,241,c,3)+T(m,288,i?'kill -9':'kill',{a:'middle',w:600})});
    return svg(W,294,b,'TERM: the kernel calls your handler. KILL: the kernel removes the process, no code of it runs')});

  // ---- live: grace period
  (function(){const el=$('sg-gracebox'),V={s:8,c:5,g:10};el.innerHTML=[['s','Rest of the step',0,60],['c','Saving the checkpoint',1,60],['g','Grace period',1,90]].map(([k,t,a,z])=>'<label for="sg-g'+k+'">'+t+': <b id="sg-v'+k+'"></b></label><input type="range" id="sg-g'+k+'" min="'+a+'" max="'+z+'" step="1" value="'+V[k]+'" style="width:100%">').join('')+'<p class="say" id="sg-gsay" aria-live="polite"></p>';
    const d=fig('sg-gracefig',W=>{const sum=V.s+V.c,m=Math.max(sum,V.g)*1.08,X=t=>6+(W-12)*t/m,ok=sum<V.g,y=34;let b=T(6,16,'TERM',{w:700})+line(6,20,6,96,R,2.4)+rect(X(0),y,X(V.s)-X(0),34,mix(P,28),P,{rx:3})+rect(X(V.s),y,X(sum)-X(V.s),34,mix(G,26),G,{rx:3});
      if(X(V.s)-X(0)>40)b+=T((X(0)+X(V.s))/2,y+22,'step',{a:'middle',w:600});if(X(sum)-X(V.s)>44)b+=T((X(V.s)+X(sum))/2,y+22,'save',{a:'middle',w:600});
      const g=X(V.g);if(!ok)b+=rect(g,y-3,X(sum)-g+3,40,'color-mix(in srgb,var(--card) 72%,transparent)','none',{rx:0});b+=line(g,24,g,96,R,3,ok)+T(g-6<150?Math.max(g-6,6):g-6,112,(ok?'KILL would come at ':'KILL at ')+V.g+' s',{a:g-6<150?'start':'end',w:700,fill:R});
      return svg(W,120,b,'Step '+V.s+' s, saving '+V.c+' s, grace period '+V.g+' s: '+(ok?'saved in time':'killed before the end'))});
    const say=()=>{['s','c','g'].forEach(k=>$('sg-v'+k).textContent=V[k]+' s');const q=V.s+V.c,ok=q<V.g;$('sg-gsay').innerHTML=V.s+' + '+V.c+' = '+q+' s. '+(ok?'<b>Less than '+V.g+' s: the checkpoint is complete.</b> The job ends by itself, and nobody sends KILL.':q===V.g?'<b>Exactly the grace period: a gamble.</b> Leave some seconds of room.':'<b>More than '+V.g+' s: KILL comes '+(V.g<=V.s?'before the saving has begun':'in the middle of saving')+'.</b> Exit code 137, no complete checkpoint.');$('sg-gsay').classList.toggle('bad',!ok);d()};
    ['s','c','g'].forEach(k=>$('sg-g'+k).addEventListener('input',e=>{V[k]=+e.target.value;say()}));say()})();

  // ---- live: who is number 1
  (function(){const O=D.one,ops=[['bare','no handler'],['job','handler'],['sh','shell script'],['ex','script with exec'],['shinit','--init + script']];let cur='sh';
    $('sg-onebox').innerHTML='<div class="seg" id="sg-os" style="flex-wrap:wrap">'+ops.map(([k,t])=>'<button data-m="'+k+'">'+t+'</button>').join('')+'</div>';
    const tree={bare:[['Python','no handler',0,'dropped']],job:[['Python','handler',1,'sets the flag, saves']],sh:[['the shell','no handler',0,'dropped'],['Python','handler',2,'hears nothing']],ex:[['Python','was the shell',1,'sets the flag, saves']],shinit:[['tiny program','of --init',1,'passes it on'],['the shell','no handler',3,'ended by TERM'],['Python','handler',2,'hears nothing']]};
    const d=fig('sg-onefig',W=>{const t=tree[cur],o=O[cur],bw=Math.min(180,W*.5);let b=T(2,16,'docker stop: TERM to number 1',{w:700,fs:13})+arr(30,24,30,50,R,3);
      t.forEach(([a,s,st,say],j)=>{const y=53+j*72,x=1+j*14,c=st===1?G:st===2?M:R;b+=(j?line(x+16,y-20,x+16,y-2,M,1.6):'')+box(x,y,bw-10,52,/Python/.test(a)?P:W1,(j?'':'1: ')+a,s)+T(x+bw,y+31,say,{w:700,fill:c,fs:W<360?12:13})});
      const y=53+3*72;b+=rect(1,y,W-2,58,mix(o.ck?G:R,12),o.ck?G:R)+T(12,y+24,'stop took '+o.s+' s, exit code '+o.code,{w:700,fs:13.5})+T(12,y+44,o.ck?'checkpoint saved':cur==='bare'?'no checkpoint: it trained on until KILL':cur==='sh'?'no checkpoint: KILL ended both':'no checkpoint: quick, and lost',{fs:13});
      return svg(W,y+62,b,ops.find(x=>x[0]===cur)[1]+': '+t.map(x=>x[0]+' '+x[3]).join('; ')+'; stop took '+o.s+' s, exit code '+o.code)});
    RD.seg($('sg-os'),v=>{cur=v;sel();d()});const sel=()=>$('sg-os').querySelectorAll('button').forEach(q=>q.classList.toggle('on',q.dataset.m===cur));sel()})();

  // ---- live: whom does it reach
  (function(){const ops=[['key','Ctrl-C'],['one','kill the trainer'],['grp','kill -TERM -group'],['nine','kill -9 the trainer']],hit={key:[1,1,1],one:[1,0,0],grp:[1,1,1],nine:[1,0,0]};let cur='key';
    $('sg-groupbox').innerHTML='<div class="seg" id="sg-who" style="flex-wrap:wrap">'+ops.map(([k,t])=>'<button data-m="'+k+'">'+t+'</button>').join('')+'</div>';
    const d=fig('sg-groupfig',W=>{const h=hit[cur],w=W/2-20,sig=cur==='key'?'INT':cur==='nine'?'KILL':'TERM',B=(x,y,n,c,on,s)=>box(x,y,w,54,c,n,s,{lit:on,d:!on});
      let b=box(W/2-85,2,170,40,W1,cur==='key'?'the terminal':'a shell',null)+rect(1,84,W-2,196,'none',M,{d:1})+T(12,104,'the group of the trainer',{fill:M});
      const got=(on,a)=>on?'gets '+sig:a;b+=B(W/2-w/2,114,'trainer',P,h[0],cur==='nine'?'gone at once':got(1))+B(10,212,'worker 0',W0,h[1],got(h[1],cur==='nine'?'left behind':'gets nothing'))+B(W-w-10,212,'worker 1',W1,h[2],got(h[2],cur==='nine'?'left behind':'gets nothing'));
      b+=line(W/2-w/4,169,10+w/2,211,M,1.4)+line(W/2+w/4,169,W-10-w/2,211,M,1.4)+arr(W/2,44,W/2,h[1]?82:112,R,3)+T(W/2+10,66,h[1]?sig+' to the group':sig+' to one number',{w:700,fill:R});
      b+=T(2,302,{key:'All three. Workers should ignore it.',one:'Only the trainer. It ends its workers itself.',grp:'All three. torchrun does this too.',nine:'PyTorch workers notice it after some seconds.'}[cur],{w:600,fs:13});
      return svg(W,310,b,ops.find(x=>x[0]===cur)[1]+': '+['trainer','worker 0','worker 1'].map((n,i)=>n+(h[i]?' gets '+sig:' gets nothing')).join(', '))});
    RD.seg($('sg-who'),v=>{cur=v;sel();d()});const sel=()=>$('sg-who').querySelectorAll('button').forEach(q=>q.classList.toggle('on',q.dataset.m===cur));sel()})();

  // ---- from the code back to the story
  fig('sg-codefig',W=>{let b='';[['143','TERM, default action',['No handler where it arrived:','missing, or a shell in between?'],R],['137','KILL',['Is the handler\'s message in the log?','no: section 7. yes: section 6'],R],['130','INT, default action',['Ctrl-C without a handler for INT:','section 8'],R],['0','ended by itself',['Is the checkpoint there,','and complete?'],G]].forEach(([n,t,q,c],i)=>{const y=2+i*76;b+=rect(1,y,W-2,68,C,L)+rect(1,y,66,68,mix(c,18),c)+T(34,y+41,n,{a:'middle',w:700,fs:20})+T(80,y+20,t,{w:700,fs:13})+q.map((s,j)=>T(80,y+40+j*17,s,{fill:M})).join('')});
    return svg(W,304,b,'143: no handler where TERM arrived. 137: look for the message of the handler. 130: Ctrl-C without a handler. 0: check the checkpoint')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
