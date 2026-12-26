// The figures of lesson 6, 2D: the course's shared drawings (NTW), 40_js_l6_data.js (L6D, recorded) and 45_js_l6_toy.js (L6T, calculated).
(function(){
  if(!window.NTW||!window.RD||!window.L6D||!window.L6T)return;const $=id=>document.getElementById(id),T=NTW.text,D=L6D,B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('l6-strip').innerHTML=NTW.strip({lesson:6});$('l6-place').textContent=NTW.place(6);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,n)=>(n?'<g class="rd-new">':'<g>')+NTW.arrow(x1,y1,x2,y2,{c:c,w:2.4})+'</g>',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const para=(x,y,w,t,o)=>{const Q=NTW.wrap(t,w,(o||{}).fs||12.5);return {n:Q.length,b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join('')}};
  const say=(W,y,t,ok)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10;return {h,b:rect(.5,y,W-1,h,mix(ok?G:M,14),ok?G:L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const box=(x,y,w,h,t,sub,c)=>rect(x,y,w,h,c?mix(c,16):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+5),t,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12,fill:M}):'');

  fig('l6-map',W=>NTW.map({show:['laptop','router','middle','front'],path:['laptop','router','middle','front'],lit:['middle'],say:{middle:'here the listener records'},width:W,aria:'Ana’s laptop, the home router, the middle router where the listener records, and the front proxy of chat.test'}));

  // ---- three things a stranger can do
  fig('l6-act',W=>{const R=[['reads','The sky is blue.','The sky is blue.',M],['changes','The sky is blue.','The sky is pink.',O],['pretends',null,'The sky is green.',X]],bw=Math.min(132,(W-90)/2),h=92;let b='';
    R.forEach(([n,a,z,c],i)=>{const y=2+i*h,mx=W/2,bx=W-bw-1;b+=T(1,y+13,'the service sent',{fs:12,fill:M})+T(W-1,y+13,'the laptop got',{a:'end',fs:12,fill:M});
      b+=rect(1,y+22,bw,34,a?mix(B,12):'none',a?B:L,{d:a?0:1})+T(1+bw/2,y+43,a||'nothing',{a:'middle',fs:12.5,w:600,fill:a?I:M})+rect(bx,y+22,bw,34,mix(c,14),c,{sw:1.8})+T(bx+bw/2,y+43,z,{a:'middle',fs:12.5,w:700});
      if(a)b+=line(1+bw,y+39,mx-9,y+39,M,2);b+=arr(mx+9,y+39,bx-2,y+39,c)+'<circle cx="'+mx+'" cy="'+(y+39)+'" r="9" fill="'+mix(c,45)+'" stroke="'+c+'" stroke-width="2"/>'+T(mx,y+70,'a stranger '+n,{a:'middle',fs:12.5,w:600})});
    return svg(W,3*h-10,b,'A stranger on the way reads the answer, changes blue into pink, or answers himself')});

  // ---- XOR, bit by bit
  fig('l6-xor',W=>{const bin=v=>v.toString(2).padStart(8,'0'),lw=W<420?78:112,cw=Math.min(34,(W-lw-4)/8),rows=[['W',87,B],['key',7,O],['on the line',80,M],['key again',7,O],['W',87,B]];let b='',y=2;
    rows.forEach(([n,v,c],r)=>{b+=T(1,y+cw/2-1,n,{fs:12.5,w:700})+T(1,y+cw/2+14,String(v)+(v===80?' = P':''),{fs:12,fill:M});[...bin(v)].forEach((q,i)=>{const hot=c===O?q==='1':i>4&&r===2;b+=rect(lw+i*cw+(i>3?3:0),y,cw-3,cw-3,hot?mix(O,38):c===B?mix(B,14):C,hot?O:L,{rx:4})+T(lw+i*cw+(i>3?3:0)+(cw-3)/2,y+cw/2+3,q,{a:'middle',fs:14,w:hot?700:500})});y+=cw+(r===1||r===3?14:8);if(r===1||r===3)b+=line(lw,y-9,lw+8*cw,y-9,M,1.4)});
    return svg(W,y-4,b,'W is 0101 0111. With the key 0000 0111 it becomes 0101 0000, and with the same key again 0101 0111')});

  // ---- animation A: the agreement
  const A=[{note:'19 and 10 are known to everybody, also to the listener'},{la:['10 → 5 → 12'],up:12,note:'the laptop sends 12'},{la:['10 → 5 → 12'],sr:['10 → 5 → 12 → 6'],up:12,dn:6,note:'the server sends 6'},{la:['10 → 5 → 12','6 → 17 → 7'],sr:['10 → 5 → 12 → 6'],up:12,dn:6,l7:1,note:'the laptop takes the 6 three times: 7'},{la:['10 → 5 → 12','6 → 17 → 7'],sr:['10 → 5 → 12 → 6','12 → 11 → 18 → 7'],up:12,dn:6,l7:1,s7:1,note:'the server takes the 12 four times: 7'},{la:['10 → 5 → 12','6 → 17 → 7'],sr:['10 → 5 → 12 → 6','12 → 11 → 18 → 7'],up:12,dn:6,l7:1,s7:1,ok:1,note:'the 7 was never on the line'}];
  function sceneA(W,s,i){const bw=(W-(W<420?44:90))/2,rx=W-bw-1,h=128;let b='';const side=(x,n,sec,rows,got,isNew)=>{b+=rect(x,2,bw,h,got?mix(G,10):C,got?G:M,{sw:got?2:1.2})+T(x+bw/2,20,n,{a:'middle',fs:13,w:700})+rect(x+8,28,bw-16,22,mix(O,16),O,{rx:5})+T(x+bw/2,43.5,'secret: '+sec,{a:'middle',fs:12.5,w:600});
      [0,1].forEach(k=>{const v=(rows||[])[k];b+=v?T(x+bw/2,70+k*20,v,{a:'middle',fs:12.5,w:k?700:500}):T(x+bw/2,70+k*20,'…',{a:'middle',fill:M})});b+=got?'<g'+(isNew?' class="rd-new"':'')+'>'+rect(x+bw/2-34,100,68,24,mix(G,32),G,{rx:5,sw:2})+T(x+bw/2,117,'has 7',{a:'middle',fs:13,w:700})+'</g>':rect(x+bw/2-34,100,68,24,'none',L,{rx:5,d:1})};
    side(1,'laptop',3,s.la,s.l7,i===3);side(rx,'server',4,s.sr,s.s7,i===4);const g1=1+bw+3,g2=rx-3,mx=(g1+g2)/2;
    if(s.up)b+=arr(g1,52,g2,52,B,i===1)+T(mx,44,'12',{a:'middle',fs:14,w:700});if(s.dn)b+=arr(g2,92,g1,92,B,i===2)+T(mx,84,'6',{a:'middle',fs:14,w:700});
    const ly=h+14;b+=rect(1,ly,W-2,58,mix(M,8),L,{rx:8})+T(10,ly+19,'the listener has written down',{fs:12.5,fill:M});let x=10;[['19',1],['10',1],['12',s.up],['6',s.dn],['7?',0]].forEach(([t,on],k)=>{const w=k===4?58:44;b+=rect(x,ly+27,w-6,24,on?C:'none',on?M:L,{rx:5,d:!on})+T(x+(w-6)/2,ly+44,on?t:k===4?'no 7':'',{a:'middle',fs:13,w:700,fill:on?I:M});x+=w});
    const q=say(W,ly+68,s.note,s.ok);return svg(W,ly+68+44,b+q.b,'The laptop keeps 3, the server keeps 4. '+s.note)}

  // ---- 11 tens from the doublings
  fig('l6-dbl',W=>{const g=26,w=(W-2-3*g)/4,Q=[['1 ten',10,1],['2 tens',5,1],['4 tens',6,0],['8 tens',17,1]];let b='';
    Q.forEach(([n,v,on],i)=>{const x=1+i*(w+g);b+=rect(x,2,w,50,on?mix(G,24):C,on?G:M,{sw:on?2:1.2})+T(x+w/2,21,n,{a:'middle',fs:12.5,fill:M})+T(x+w/2,42,String(v),{a:'middle',fs:15,w:700});if(i<3)b+=arr(x+w+3,27,x+w+g-3,27,B)+T(x+w+g/2,66,Q[i][1]+' × '+Q[i][1],{a:'middle',fs:12,fill:M})});
    const y=84;b+=T(1,y+12,'11 = 8 + 2 + 1',{fs:13,w:700});[['8 + 2 = 10 tens','17 × 5 = 85','9'],['10 + 1 = 11 tens','9 × 10 = 90','14']].forEach(([n,c,r],i)=>{const yy=y+22+i*38;b+=rect(1,yy,W-2,31,mix(i?G:M,i?20:9),i?G:L,{rx:7,sw:i?2:1})+T(10,yy+20,n,{fs:12.5,w:600})+T(W*.56,yy+20,c,{a:'middle',fs:12.5})+T(W-10,yy+20,'leaves '+r,{a:'end',fs:13,w:700})});
    return svg(W,y+22+76,b,'1, 2, 4 and 8 tens leave 10, 5, 6 and 17. 17 times 5 leaves 9, times 10 leaves 14')});

  // ---- locking with a public half
  fig('l6-lock',W=>{const bw=Math.min(118,W*.31),rx=W-bw-1,P='var(--c4)';let b='';const lock=(x,y,open,c)=>'<path d="M'+(x-6)+' '+(y-1)+' v-6 a6 6 0 0 1 12 0'+(open?' v-1':' v6')+'" fill="none" stroke="'+c+'" stroke-width="2.4"/>'+rect(x-10,y-1,20,15,c,'none',{rx:3});
    const row=(y,n)=>T(1,y,n,{fs:12.5,w:700});const mx=(bw+rx)/2+1;
    b+=row(13,'1. The laptop sends an open padlock')+rect(1,22,bw,48,C,M)+T(1+bw/2,41,'keeps the key',{a:'middle',fs:12.5,w:600})+T(1+bw/2,59,'secret half',{a:'middle',fs:12,fill:M})+arr(bw+5,58,rx-4,58,B)+lock(mx,38,1,B)+rect(rx,22,bw,48,C,L,{d:1})+T(rx+bw/2,41,'gets the',{a:'middle',fs:12.5})+T(rx+bw/2,59,'public half',{a:'middle',fs:12,fill:M});
    b+=row(97,'2. The server locks a number into a box')+rect(1,106,bw,48,C,L,{d:1})+T(1+bw/2,134,'gets the box',{a:'middle',fs:12.5})+arr(rx-4,144,bw+5,144,B)+rect(mx-17,110,34,27,mix(P,24),P,{sw:1.8})+lock(mx,122,0,P)+rect(rx,106,bw,48,mix(O,14),O,{sw:1.6})+T(rx+bw/2,125,'rolls 1,234',{a:'middle',fs:12.5,w:700})+T(rx+bw/2,143,'snaps it shut',{a:'middle',fs:12,fill:M});
    b+=row(181,'3. The laptop opens it: both have it')+rect(1,190,bw,34,mix(G,24),G,{sw:2})+T(1+bw/2,212,'1,234',{a:'middle',fs:14,w:700})+rect(rx,190,bw,34,mix(G,24),G,{sw:2})+T(rx+bw/2,212,'1,234',{a:'middle',fs:14,w:700})+T(mx,205,'listener:',{a:'middle',fs:12,fill:M})+T(mx,220,'no number',{a:'middle',fs:12,fill:M});
    return svg(W,227,b,'The laptop sends an open padlock and keeps the key. The server locks 1,234 into a box and sends it. The laptop opens it, and both have 1,234')});

  // ---- animation B: the handshake
  const HM=[{from:0,to:1,at:0,text:'may I connect?',kind:'connection'},{from:1,to:0,at:40,text:'yes',kind:'connection'},{from:0,to:1,at:80,text:'hello, public half, chat.test',kind:'plain'},{from:1,to:0,at:120,text:'hello, public half',kind:'plain'},{from:1,to:0,at:120.5,text:'certificate, signature, Finished',kind:'key'},{from:0,to:1,at:160,text:'Finished, the question',kind:'key'},{from:1,to:0,at:240,text:'the answer',kind:'key'}];
  const HS=[{up:3,k:0,note:'the laptop’s public half is on its way, in the open'},{up:3,k:1,ok:1,note:'120 ms: the server has the key'},{up:5,k:1,note:'its public half goes out open, the rest closed (violet)'},{up:5,k:3,ok:1,note:'160 ms: the laptop has the same key'},{up:6,k:3,note:'the question leaves 80 ms after the hello'},{up:7,k:3,note:'after the two hellos, everything is closed'}];
  function sceneB(W,s,i){const lad=NTW.ladder({who:['laptop','server'],messages:HM,upTo:s.up,width:W,scale:1.15,aria:'TLS handshake, '+s.up+' of 7 messages shown. '+s.note});
    const chip=(on,t,c,d)=>'<span style="display:inline-block;border:1.5px '+(on?'solid '+c:'dashed var(--line)')+';border-radius:6px;padding:2px 7px;font-size:12.5px;font-weight:600;color:'+(on?'var(--ink)':'var(--mute)')+';background:'+(on?mix(c,d||16):'transparent')+'">'+t+'</span>';
    const side=(n,on,oth,when,fresh)=>'<div style="flex:1 1 0;min-width:0;border:'+(on?'2px solid var(--c4)':'1.5px solid var(--line)')+';border-radius:9px;padding:7px 5px;font-size:12.5px;line-height:2;white-space:nowrap"><b style="font-size:13px;line-height:1.4;display:block">'+n+'</b>'+chip(1,'its own secret half',O)+'<br>+ '+chip(on,oth,B)+'<br><span'+(fresh?' class="rd-new" style="display:inline-block"':'')+'>= '+chip(on,on?'the key, at '+when+' ms':'no key yet','var(--c4)',34)+'</span></div>';
    return '<div style="display:flex;gap:8px;margin:0 0 10px">'+side('laptop',s.k&2,'server’s public half',160,i===3)+side('server',s.k&1,'laptop’s public half',120,i===1)+'</div>'+lad+(()=>{const q=say(W,0,s.note,s.ok);return svg(W,q.h+1,q.b,s.note)})()}
  const play=(k,Q,f,label,ms)=>{const el=$('l6-dr-'+k);if(!el)return;const a=RD.anim({card:'l6-fig-'+k,ctl:'l6-ctl-'+k,n:Q.length,draw:i=>{el.innerHTML=f(RD.width(el),Q[i],i)},ms:ms||5000,label,list:'l6-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,sceneA,'Step of the agreement');play('b',HS,sceneB,'Step of the handshake');

  // ---- work against size, a scale of powers of ten
  fig('l6-grow',W=>{const l=44,t=14,H=300,w=W-l-10,Y=e=>t+(80-e)/80*(H-t-34),Xx=n=>l+n/256*w,lg=Math.log10(2);let b='';
    for(let e=0;e<=80;e+=10)b+=line(l,Y(e),l+w,Y(e),L,1)+'<text x="'+(l-6)+'" y="'+r1(Y(e)+4)+'" font-size="12" text-anchor="end" fill="var(--mute)">'+(e?'10<tspan dy="-4" font-size="11">'+e+'</tspan>':'1')+'</text>';
    [0,64,128,192,256].forEach(n=>{b+=T(Xx(n),H-16,String(n),{a:n===256?'end':'middle',fs:12,fill:M})});b+=T(l+w/2,H-1,'bits of the secret',{a:'middle',fs:12.5,fill:M});
    b+=line(Xx(0),Y(0),Xx(256),Y(256*lg),O,3)+line(Xx(0),Y(0),Xx(256),Y(128*lg),O,2,1);let d='';for(let n=1;n<=256;n+=5)d+=(n>1?'L':'M')+r1(Xx(n))+' '+r1(Y(Math.log10(2*n)));b+='<path d="'+d+'" fill="none" stroke="'+B+'" stroke-width="3"/>';
    b+=T(Xx(148),Y(56),'trying all secrets',{a:'end',fs:12.5,w:700,halo:1})+T(Xx(252),Y(26.5),'best method, curve',{a:'end',fs:12.5,w:600,halo:1})+T(Xx(252),Y(5.5),'one side: at most 512',{a:'end',fs:12.5,w:700,halo:1});
    return svg(W,H+4,b,'At 256 bits one side needs at most 512 multiplications, trying all secrets needs about 10 to the 77, the best practical published method for curves about 10 to the 38')});

  // ---- the thief on Friday
  fig('l6-thief',W=>{const g=10,w=(W-g)/2;let b='';[[0,'A: one secret','4','6','7','4','opens',X],[1,'B: a new one','8','17','11','4','stays closed',G]].forEach(([i,n,sec,pub,sh,fri,r,c])=>{const x=1+i*(w+g),ww=w-1,m=x+ww/2;b+=T(m,14,n,{a:'middle',fs:13,w:700});
      b+=rect(x,24,ww,104,mix(B,6),L,{rx:9})+T(x+9,42,'Monday',{fs:12.5,w:700});b+=T(x+9,62,'secret',{fs:12.5,fill:M})+T(x+ww-9,62,sec,{a:'end',fs:13,w:700})+T(x+9,80,'recorded',{fs:12.5,fill:M})+T(x+ww-9,80,'12, '+pub,{a:'end',fs:13,w:700})+T(x+9,98,'shared number',{fs:12.5,fill:M})+T(x+ww-9,98,sh,{a:'end',fs:13,w:700})+T(x+9,118,i?'evening: 8 is thrown away':'4 is kept',{fs:12,fill:M});
      b+=rect(x,142,ww,50,mix(O,12),O,{rx:9})+T(x+9,160,'Friday',{fs:12.5,w:700})+T(x+9,180,'stolen',{fs:12.5,fill:M})+T(x+ww-9,180,fri,{a:'end',fs:13,w:700})+arr(m,194,m,214,c);
      b+=rect(x,218,ww,62,mix(c,16),c,{rx:9,sw:2})+T(m,237,'12, four times: 7',{a:'middle',fs:12.5})+T(m,254,i?'needed: 11':'needed: 7',{a:'middle',fs:12.5})+T(m,272,'Monday '+r,{a:'middle',fs:13,w:700})});
    return svg(W,283,b,'With one secret for all days the stolen 4 opens Monday. With a new secret each time it gives 7 where 11 is needed')});

  // ---- one bit, with and without a tag
  fig('l6-flip',W=>{let b='',y=0;const bw=(W-2*34)/3,cell=(x,yy,t,s,c)=>rect(x,yy,bw,44,mix(c,14),c,{sw:1.6})+T(x+bw/2,yy+19,t,{a:'middle',fs:13.5,w:700})+T(x+bw/2,yy+36,s,{a:'middle',fs:12,fill:M});
    b+=T(1,13,'the toy, without a tag',{fs:12.5,w:700});y=22;b+=cell(1,y,'"2"','sent as 53',B)+arr(1+bw+3,y+22,1+bw+31,y+22,M)+cell(bw+34,y,'53 → 49','one bit',X)+arr(2*bw+37,y+22,2*bw+65,y+22,M)+cell(2*bw+67,y,'"6"','accepted',X);
    y=96;b+=T(1,y,'the real record, with a tag',{fs:12.5,w:700});y+=10;const P=[['5',5,M,'open'],['188 + 1',150,'var(--c4)','the question, closed'],['tag 16',30,G,'']],pw=[44,W-2-44-54-8,54];let x=1;P.forEach((p,i)=>{b+=rect(x,y,pw[i],36,mix(p[2],i===1?22:26),p[2],{rx:5,sw:1.6})+T(x+pw[i]/2,y+23,p[0],{a:'middle',fs:13,w:700})+T(x+pw[i]/2,y+53,p[3],{a:'middle',fs:12,fill:M});x+=pw[i]+4});
    const fx=1+48+13;b+=rect(fx,y,9,36,mix(X,75),X,{rx:2})+T(fx+14,y-3,'',{});b+=line(1,y+64,W-60,y+64,G,2)+line(1,y+59,1,y+64,G,2)+line(W-60,y+59,W-60,y+64,G,2)+arr(W-60,y+64,W-29,y+42,G)+T((W-60)/2,y+81,'the tag is calculated from all of this',{a:'middle',fs:12.5});
    const q=say(W,y+92,'one bit changed (orange): the tags differ, the receiver refuses',0);return svg(W,y+92+q.h+1,b+q.b,'Without a tag a flipped bit turns 2 into 6. With a tag the changed record is refused')});

  // ---- three visits
  fig('l6-trips',W=>NTW.timebar({width:W,bars:[{name:'first visit, 3 trips',parts:[{text:'connection',ms:80,kind:'connection'},{text:'handshake',ms:80,kind:'key'},{text:'question, answer',ms:80,kind:'question'}]},{name:'with a ticket, 3 trips',parts:[{text:'connection',ms:80,kind:'connection'},{text:'short handshake',ms:80,kind:'key'},{text:'question, answer',ms:80,kind:'question'}]},{name:'0-RTT, 2 trips',parts:[{text:'connection',ms:80,kind:'connection'},{text:'hello with question',ms:80,kind:'question'}]}]}));
  fig('l6-replay',W=>{const bw=Math.min(120,(W-60)/2.6),rx=W-bw-1;let b=box(1,2,bw,44,'laptop','buys 20',B)+box(1,76,bw,44,'listener','has a copy',O)+rect(rx,2,bw,118,C,M,{sw:1.2})+T(rx+bw/2,20,'server',{a:'middle',fs:13,w:700});const c=D.credits;[['20 → 40',B],['40 → 60',O],['60 → 80',O]].forEach(([t,k],i)=>{b+=rect(rx+7,28+i*30,bw-14,25,mix(k,18),k,{rx:5})+T(rx+bw/2,45+i*30,t,{a:'middle',fs:12.5,w:700})});
    b+=arr(bw+3,24,rx-3,40,B)+arr(bw+3,92,rx-3,72,O)+arr(bw+3,106,rx-3,102,O)+T((bw+rx)/2,18,NTW.num(D.flight)+' bytes',{a:'middle',fs:12})+T((bw+rx)/2+4,121,'the same bytes',{a:'middle',fs:12});return svg(W,126,b,'Ana’s bytes raise the credits from 20 to 40; the listener’s two copies raise them to 60 and 80')});

  // ---- the size of the hellos
  fig('l6-hello',W=>{const Q=[['the laptop, both methods',1566,[[64,B],[1184,G]]],['the laptop, curve alone',517,[[32,B]]],['the server, both methods',1215,[[32,B],[1088,G]]],['the server, curve alone',127,[[32,B]]]],k=(W-66)/1566;let b='',y=0;const x15=1+1500*k;
    Q.forEach(([n,tot,p],i)=>{y=i*52+(i>1?12:0);b+=T(1,y+13,n,{fs:12.5,w:600});let x=1;p.forEach(([v,c])=>{b+=rect(x,y+20,Math.max(1.5,v*k),24,mix(c,60),'none',{rx:0});x+=v*k});b+=rect(x,y+20,(tot-p.reduce((a,q)=>a+q[0],0))*k,24,mix(M,25),'none',{rx:0})+rect(1,y+20,tot*k,24,'none',M,{rx:2})+T(1+tot*k+7,y+37,NTW.num(tot),{fs:12.5,w:700})});
    return svg(W,y+48,b,'Bytes of the hello messages: '+Q.map(q=>q[0]+' '+q[1]).join(', '))});

  // ---- the pieces of the streamed answer
  fig('l6-pieces',W=>{const t0=390,t1=620,l=40,X2=t=>l+(t-t0)/(t1-t0)*(W-l-8),k=2.1,base=196;let b=line(l-6,base,W-2,base,M,1.4);b+=T(1,14,'bytes',{fs:12,fill:M});
    D.pieces.forEach(([ms,s,t])=>{const x=X2(ms),n=s-73,h=s*k,w=Math.min(34,(W-l)/7.5);b+=rect(x-w/2,base-h,w,h,mix(M,26),M,{rx:3})+rect(x-w/2,base-h-0,w,n*k*1,mix('var(--c4)',75),'none',{rx:2})+T(x,base-h-6,String(s),{a:'middle',fs:13,w:700})+T(x,base+17,Math.round(ms)+'',{a:'middle',fs:12,fill:M})+T(x,base+39,t.trim(),{a:'middle',fs:13,w:600})});
    b+=T(1,base+17,'ms',{fs:12,fill:M})+T(1,base+39,'inside',{fs:12,fill:M});return svg(W,base+46,b,'Record sizes of the streamed answer: '+D.pieces.map(p=>p[1]+' bytes at '+Math.round(p[0])+' ms').join(', '))});

  // ---- the live box
  (function(){const a=$('l6-la'),b=$('l6-lb'),o=$('l6-lr');if(!a)return;const word=n=>n===1?'once':n+' times',chain=s=>s.map(q=>q.left).join(' → ');
    function go(){const x=+a.value,y=+b.value,r=L6T.agree(x,y),ln=(t,s,v,c)=>'<div class="l6-ln'+(c?' '+c:'')+'"><div class="h"><span>'+t+'</span><b>'+v+'</b></div><span class="l6-bits">'+s+'</span></div>';$('l6-lav').textContent=x;$('l6-lbv').textContent=y;
      o.innerHTML=ln('The laptop sends (10, '+word(x)+')',chain(r.up),r.A)+ln('The server sends (10, '+word(y)+')',chain(r.down),r.B)+ln('The laptop takes the '+r.B+', '+word(x),chain(r.lap),r.laptop,'win')+ln('The server takes the '+r.A+', '+word(y),chain(r.srv),r.server,'win')+
        '<p class="say">Both have <b>'+r.laptop+'</b>.'+([r.A,r.B].includes(r.laptop)?' (By chance this number was also sent, as a public half. With numbers this small that happens; the listener does not know it.)':'')+'</p><p class="say bad">The listener looks for '+r.A+': '+r.tries.join(', ')+'. Found after <b>'+r.found+'</b> tries: the secret is '+r.found+'. With only 18 possible secrets he always succeeds.</p>'}
    a.addEventListener('input',go);b.addEventListener('input',go);go()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
