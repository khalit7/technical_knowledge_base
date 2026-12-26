// The figures of lesson 14, 2D: the course's shared drawings (NTW), 40_js_h14_data.js (H14D, recorded) and 45_js_h14_rule.js (H14R).
(function(){
  if(!window.NTW||!window.RD||!window.H14D)return;const $=id=>document.getElementById(id),T=NTW.text,D=H14D,B='var(--c1)',O='var(--c2)',Q='var(--c3)',P='var(--c4)',G='var(--good)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',X_='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('h14-strip').innerHTML=NTW.strip({lesson:14});$('h14-place').textContent=NTW.place(14);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,r,c,o)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o?' '+o:'')+'/>',cross=(x,y,c)=>'<path d="M'+r1(x-5)+' '+r1(y-5)+'l10 10m0 -10l-10 10" stroke="'+(c||X_)+'" stroke-width="2.6" stroke-linecap="round"/>';
  const env=(x,y,c)=>rect(x-9,y-6,18,12,mix(c,30),c,{rx:2})+'<path d="M'+r1(x-9)+' '+r1(y-6)+'l9 7l9 -7" fill="none" stroke="'+c+'" stroke-width="1.3"/>';
  const svg=(W,H,b,l)=>NTW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  fig('h14-map',W=>NTW.map({width:W,show:['laptop','router','middle','front','app','model','customer'],lit:['laptop','app','customer'],say:{laptop:"Ana's",front:'chat.test, the door',customer:"customer.test, Ben's program"}}));
  fig('h14-puz',W=>{const x0=4,X=t=>x0+(W-24)*t/60;let b='';D.naive.tries.forEach(([t],i)=>{const e=D.naive.mails[i];b+=NTW.arrow(X(t)+1,4,X(t)+1,34,{c:B})+rect(X(t)+1,36,X(e)-X(t),22,mix(O,30),O,{rx:3})+env(X(e),80,P)});
    b+=line(x0,62,W-4,62,L,1.4);D.naive.tries.forEach(([t])=>{b+=T(X(t)+1,110,String(Math.round(t)),{a:t?'middle':'start',fs:12,fill:M})});b+=T(W-2,110,'s',{a:'end',fs:12,fill:M})+T(X(0)+10,18,'evt_1',{fs:12,fill:B,w:600})+T(X(25)+8,18,'evt_1',{fs:12,fill:B,w:600})+T(X(10)+8,18,'evt_1',{fs:12,fill:B,w:600})+T(X(50)-4,18,'evt_1',{a:'end',fs:12,fill:B,w:600});
    return svg(W,116,b,'The news evt_1 arrives at 0, 10, 25 and 50 s; each time the program works 8 s and sends a mail')});

  // ---- three needs: the client's row and the service's row on a time axis
  fig('h14-need',W=>{const x0=66,X=f=>x0+(W-x0-8)*f;let b='',y=0;const R=[['1 Ana interrupts','a word and a word, both during one talk',(yy)=>{let s='';for(let i=0;i<9;i++)s+=rect(X(.16+i*.07),yy+27,X(.055)-x0,13,mix(G,45),G,{rx:2});return s+rect(X(0),yy+3,X(.09)-x0,13,mix(B,45),B,{rx:2})+rect(X(.52),yy+3,X(.12)-x0,13,mix(X_,40),X_,{rx:2})+T(X(.66),yy+14,'Stop',{fs:12,w:600,fill:X_})}],
      ['2 A job reports back','then nothing for twenty minutes',(yy)=>rect(X(0),yy+3,X(.09)-x0,13,mix(B,45),B,{rx:2})+line(X(.12),yy+22,X(.84),yy+22,M,1.4,1)+T(X(.48),yy+14,'nobody on the line',{a:'middle',fs:12,fill:M})+rect(X(.88),yy+27,X(.12)-x0,13,mix(G,45),G,{rx:2})+T(X(.86),yy+39,'finished',{a:'end',fs:12,w:600,fill:G})],
      ['3 Ana talks aloud','both, all the time',(yy)=>{let s='';for(let i=0;i<32;i++)s+=rect(X(i/32),yy+3,X(.02)-x0,13,mix(B,45),B,{rx:1})+rect(X(i/32),yy+27,X(.02)-x0,13,mix(G,45),G,{rx:1});return s}]];
    R.forEach(([t,,f])=>{b+=T(1,y+13,t,{fs:13,w:700})+T(1,y+34,'client',{fs:12,fill:B,w:600})+T(1,y+58,'service',{fs:12,fill:G,w:600})+line(x0,y+42,W-4,y+42,L,1)+f(y+20);y+=78});return svg(W,y-8,b,'Three needs: the client says Stop while the service speaks; the service has news after twenty minutes; both speak all the time')});

  fig('h14-open',W=>NTW.ladder({width:W,who:["Ana's laptop",'chat.test'],scale:.5,messages:[{from:0,to:1,at:0,text:'connection, please',kind:'connection'},{from:1,to:0,at:40,text:'yes',kind:'connection'},{from:0,to:1,at:80,text:'GET, Upgrade: websocket',kind:'key'},{from:1,to:0,at:120,text:'101, agreed',kind:'key'},{from:0,to:1,at:160,text:'the question',kind:'question'},{from:1,to:0,at:400,text:'a word',kind:'answer'},{from:1,to:0,at:450,text:'a word',kind:'answer'},{from:0,to:1,at:470,text:'Stop',kind:'bad'}],note:'After 101 either side sends when it likes.'}));

  // ---- animation a: Stop on the line
  const Am=[{from:0,to:1,at:0,text:'the question',kind:'question'},{from:1,to:0,at:240,text:'word 1',kind:'answer'},{from:1,to:0,at:490,text:'word 6',kind:'answer'},{from:0,to:1,at:530,text:'Stop',kind:'bad'},{from:1,to:0,at:540,text:'word 7',kind:'answer'},{from:1,to:0,at:570,text:'stopped after 7',kind:'plain'}];
  const As=[[3,'530: word 6 is on the screen'],[4,'530: Stop leaves the laptop'],[5,'540: word 7 leaves the service'],[5,'570: Stop is there. Word 8 was due at 590.'],[6,'610: Ana knows where it ended']];
  const elA=$('h14-dr-a'),sceneA=(W,i)=>'<div style="font-weight:700;font-size:14px;margin:0 0 6px;min-height:1.4em">'+As[i][1]+'</div>'+NTW.ladder({width:W,who:['Ana','the service'],scale:.42,messages:Am,upTo:As[i][0],waits:[{who:1,from:40,to:240,text:'thinks',kind:'model'}]}),anA=RD.anim({card:'h14-fig-a',ctl:'h14-ctl-a',n:As.length,draw:i=>{elA.innerHTML=sceneA(RD.width(elA),i)},ms:4600,label:'Moment',list:'h14-sx-a'});

  fig('h14-quiet',W=>{const x0=4,X=t=>x0+(W-16)*t/90;let b=T(1,13,'no signs of life',{fs:13,w:700})+rect(X(0),20,X(D.cut)-X(0),20,mix(M,16),M,{rx:3})+T(X(30),34,'silence',{a:'middle',fs:12,fill:I})+cross(X(D.cut)+1,30)+T(X(D.cut)+12,34,'cut',{fs:12.5,w:700,fill:X_})+T(1,66,'a ping every 20 s',{fs:13,w:700})+rect(X(0),73,X(90)-X(0),20,mix(G,14),G,{rx:3});
    D.pings.forEach(t=>{b+=dot(X(t),83,5,G)});[0,20,40,60,80].forEach(t=>{b+=T(X(t),112,String(t),{a:t?'middle':'start',fs:12,fill:M})});b+=T(W-2,112,'s',{a:'end',fs:12,fill:M});return svg(W,118,b,'Without signs of life the line is cut after '+D.cut+' s; with a ping every 20 s it is open after 90 s')});
  fig('h14-copy',W=>{const w=(W-20)/2,x2=W-w-1;let b='';[[1,'Requests',0],[x2,'Lines',1]].forEach(([x,t,k])=>{b+=T(x+w/2,14,t,{a:'middle',fs:13,w:700});[['copy 1',22],['copy 2',92]].forEach(([n,dy],j)=>{const bx=x+w-68,on=j===0;b+=rect(bx,dy,66,44,on?mix(G,16):S,on?G:X_,{d:on?0:1})+T(bx+33,dy+19,n,{a:'middle',fs:12.5,w:700,fill:on?I:M})+T(bx+33,dy+35,on?'runs':'ends',{a:'middle',fs:12,fill:on?G:X_});for(let c=0;c<3;c++){const cy=dy+8+c*14,x1=x+10;b+=dot(x1,cy,4,B);if(on)b+=line(x1+5,cy,bx-2,cy,B,1.5);else if(k)b+=line(x1+5,cy,bx-2,cy,X_,1.5,1)+cross((x1+bx)/2,cy);else b+=line(x1+5,cy,bx-4,44-(2-c)*3+10,B,1.5)}})});return svg(W,142,b,'When copy 2 ends, requests go to copy 1; open lines to copy 2 break')});

  // ---- the roles change
  fig('h14-role',W=>NTW.ladder({width:W,who:["customer's server",'chat service'],times:false,scale:.5,messages:[{from:0,to:1,at:0,text:'POST /v1/jobs, call me at ...',kind:'question'},{from:1,to:0,at:60,text:'202: taken on, job_1',kind:'answer'},{from:1,to:0,at:330,text:'POST /hook: job_1 is finished',kind:'question'},{from:0,to:1,at:390,text:'200: I have it',kind:'answer'}],waits:[{who:1,from:110,to:320,text:'works, twenty minutes',kind:'model'}],note:'Above, the customer asks. Below, the service asks.'}));

  // ---- the recipe on both sides
  fig('h14-mark',W=>{const w=(W-44)/2,x2=W-w-1;let b='';[[1,'chat service',B],[x2,"customer's server",G]].forEach(([x,t,c],k)=>{b+=T(x+w/2,14,t,{a:'middle',fs:13,w:700});['number','time','body'].forEach((s,i)=>{b+=rect(x,22+i*29,w,25,mix(Q,22),Q,{rx:4})+T(x+w/2,39+i*29,s,{a:'middle',fs:12.5})});b+=T(x+w/2,124,'+',{a:'middle',fs:14,w:700})+rect(x,130,w,25,mix(P,30),P,{rx:4})+T(x+w/2,147,'the secret',{a:'middle',fs:12.5,w:600})+NTW.arrow(x+w/2,158,x+w/2,180,{c:M})+rect(x,182,w,27,mix(O,30),O,{rx:4})+T(x+w/2,200,'mark',{a:'middle',fs:13,w:700})});
    [35,64,93,195].forEach(y=>{b+=NTW.arrow(w+4,y,x2-3,y,{c:y===195?O:Q})});b+=line(W/2,130,W/2,155,X_,2.4)+T(W/2,234,'the same? then it is from them',{a:'middle',fs:13,w:700,fill:G});return svg(W,242,b,'Both sides compute a mark from number, time, body and the shared secret; the secret does not travel; the receiver compares')});

  // ---- animation b: two receivers
  const Bs=[['naive',"Ben's program"],['careful','the careful receiver'],['late','the careful one, its first 200 too late']];
  function sceneB(W,i){const [k,t]=Bs[i],R=D[k],x0=4,X=s=>x0+(W-22)*s/60;let b=T(1,15,t,{fs:14,w:700})+T(1,42,'the sender waits',{fs:12.5,w:600,fill:B})+T(1,108,'the receiver works',{fs:12.5,w:600,fill:O})+line(x0,72,W-4,72,L,1)+line(x0,138,W-4,138,L,1);
    R.tries.forEach(([a,z,ok],j)=>{b+=rect(X(a),48,Math.max(4,X(z)-X(a)),20,mix(ok?G:B,34),ok?G:B,{rx:3,c:'rd-new'})+NTW.arrow(X(a)+2,72,X(a)+2,96,{c:B})+(ok?T(X(z)+7,62,'200',{fs:12.5,w:700,fill:G}):cross(X(z)+7,58))});
    R.mails.forEach(m=>{const s=m-8;b+=rect(X(s),114,X(m)-X(s),20,mix(O,30),O,{rx:3,c:'rd-new'})+env(X(m)+2,152,P)});if(k==='late')b+=T(X(10)+8,128,'number known: no work',{fs:12.5,w:600,fill:G});
    [0,10,25,50].forEach(s=>{b+=T(X(s),180,String(s),{a:s?'middle':'start',fs:12,fill:M})});b+=T(W-2,180,'s',{a:'end',fs:12,fill:M});const n=R.tries.length,m=R.mails.length;b+=T(1,206,n+(n>1?' messages, ':' message, ')+m+(m>1?' mails':' mail'),{fs:15,w:700,fill:m>1?X_:G});return svg(W,214,b,t+': '+n+' messages, '+m+' mails')}
  const elB=$('h14-dr-b'),anB=RD.anim({card:'h14-fig-b',ctl:'h14-ctl-b',n:3,draw:i=>{elB.innerHTML=sceneB(RD.width(elB),i)},ms:5200,label:'Run',list:'h14-sx-b'});RD.onResize(()=>{anA.redraw();anB.redraw()});

  fig('h14-snd',W=>{const x0=8,a=450,z=712,X=t=>x0+(W-20)*(t-a)/(z-a);let b='';[['TCP',D.tcp,O],['UDP',D.udp,G]].forEach(([n,A,c],k)=>{const y=k*96;b+=T(1,y+13,n,{fs:13.5,w:700})+line(x0-4,y+62,W-4,y+62,L,1.4);const at={};A.forEach(([i,t])=>{const q=Math.round(t/6);at[q]=(at[q]||0)+1;const h=at[q]-1;b+=dot(X(t),y+56-h*10,4.6,i===25?X_:c)});
      if(!k)b+=T(X(D.tcp[3][1])+(X(644)-X(520))/2,y+50,'nothing',{a:'middle',fs:12.5,w:600,fill:M})+T(X(644)+10,y+22,'six at once',{fs:12.5,w:600,fill:O});else b+=rect(X(540)-6,y+50,12,12,'none',X_,{d:1,rx:6})+T(X(540),y+42,'the gap',{a:'middle',fs:12.5,w:600,fill:X_})});
    [460,520,580,640,700].forEach(t=>{b+=T(X(t),176,String(t),{a:'middle',fs:12,fill:M})});b+=T(W-2,192,'ms since the first packet left',{a:'end',fs:12,fill:M});return svg(W,198,b,'Over TCP no packet is handed over between 520 and 644 ms, then six at once; over UDP one packet is missing and all others come every 20 ms')});

  // ---- the live box: one receiver with a memory
  (function(){const SEC='whsec_demo/webhook/secret/not/a/real/one/1',V={s:$('h14-sec'),a:$('h14-age'),b:$('h14-body'),n:$('h14-new')},out=$('h14-res');let k,seen,mails,news,last;
    const body=()=>'{"type":"job.finished","job":"job_'+k+'","answer":"The sky is blue."}',esc=RD.esc;
    function reset(){k=1;seen=[];mails=0;news=0;last=null;V.s.value=SEC;V.a.value='0';V.n.checked=false;V.b.value=body();show()}
    function show(){const head='<div class="h14-big"><div><div class="k">messages received</div><div class="v">'+news+'</div></div><div><div class="k">mails sent</div><div class="v">'+mails+'</div></div></div>';
      if(!last){out.innerHTML=head+'<p class="say">Nothing sent yet. The next message has the number evt_'+k+'.</p>';return}
      const {m,r}=last,row=(t,v)=>'<div class="h14-ln'+(v===null?' no':'')+'">'+t+' '+(v===null?'not reached':v)+'</div>',yes=s=>'<span class="ok">'+s+'</span>',no=s=>'<span class="nok">'+s+'</span>';
      out.innerHTML=head+'<div class="h14-ln">number '+esc(m.number)+', time '+m.time+'<br>mark that came: <span class="h14-mk">'+esc(m.mark)+'</span><br>mark computed: <span class="h14-mk">'+r.mine+'</span></div>'+row('1 the same mark?',r.markOk?yes('yes'):no('no'))+row('2 at most five minutes old?',r.markOk?(r.ageOk?yes('yes'):no('no')):null)+row('3 a new number?',r.status===200?(r.known?'no, seen before':yes('yes')):null)+
        '<p class="say'+(r.status===200?'':' bad')+'"><b>Status '+r.status+'.</b> '+(r.fresh?'Written down, and one mail goes out.':r.status===200?'The sender may be content. Nothing else happens.':r.markOk?'Genuine, but too old: perhaps a copy.':'Not believed: something was changed on the way, or the sender does not have the secret.')+'</p>'}
    $('h14-send').addEventListener('click',()=>{const now=Math.floor(Date.now()/1000),t=now-(+V.a.value),m={number:'evt_'+k,time:V.n.checked?now:t,body:V.b.value,mark:H14R.mark('evt_'+k,t,body(),V.s.value)},r=H14R.receive(m,now,SEC,seen);news++;if(r.fresh){seen.push(m.number);mails++}last={m,r};show()});
    $('h14-next').addEventListener('click',()=>{k++;V.b.value=body();last=null;show()});$('h14-reset').addEventListener('click',reset);reset()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
