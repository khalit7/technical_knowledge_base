// The figures of lesson 4, 2D: the course's shared drawings (NTW), 40_js_dn_data.js (DND, recorded) and 45_js_dn_model.js (DNM).
(function(){
  if(!window.NTW||!window.RD||!window.DND||!window.DNM)return;const $=id=>document.getElementById(id),T=NTW.text,D=DND,B='var(--c1)',O='var(--c2)',G='var(--good)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',Y='var(--c5)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('dn-strip').innerHTML=NTW.strip({lesson:4});$('dn-place').textContent=NTW.place(4);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',svg=(W,H,b,l)=>NTW.svg(W,H,b,l);
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,o)=>NTW.arrow(x1,y1,x2,y2,Object.assign({c:c,w:2.4},o));
  const box=(x,y,w,h,n,sub,c)=>rect(x,y,w,h,c?mix(c,18):C,c||M,{sw:c?2:1.2})+T(x+w/2,y+(sub?h/2-3:h/2+4.5),n,{a:'middle',fs:13,w:700})+(sub?T(x+w/2,y+h/2+14,sub,{a:'middle',fs:12}):'');
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const say=(W,y,t,c)=>{const Q=NTW.wrap(t,W-16,12.5),h=Q.length*17+10;return {h,b:rect(.5,y,W-1,h,mix(c||M,14),c||L,{rx:7,c:'rd-new'})+Q.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join('')}};

  // ---- the whole cast
  fig('dn-puz',W=>{const g=W<400?14:26,w=(W-2-g)/2,xa=1,xb=1+w+g,h=46,cw=(W-2-16-2*8)/3;let b=rect(1,1,W-2,84,mix(Y,8),Y,{rx:10})+T(W/2,18,'they know the names, each a part of them',{a:'middle',fs:12.5,w:600});
    [['root server','192.0.2.10'],['test server','192.0.2.20'],[W<400?'chat.test srv.':'chat.test server','192.0.2.30']].forEach(([n,a],i)=>{const x=9+i*(cw+8);b+=rect(x,27,cw,48,C,Y,{sw:1.4})+T(x+cw/2,47,n,{a:'middle',fs:W<400?11.5:12.5,w:700})+T(x+cw/2,64,a,{a:'middle',fs:12})});
    [[xa,"Ana's",'192.0.2.53','old place','203.0.113.10',O,'does not connect'],[xb,"Ben's",'192.0.2.54','new place','203.0.113.77',G,'works']].forEach(([x,p,ra,n,a,c,t])=>{const m=x+w/2;
      b+=arr(m-8,120,m-8,87,Y)+arr(m+8,87,m+8,119,Y)+box(x,120,w,h,p+' resolver',ra)+arr(m-8,212,m-8,167,Y)+arr(m+8,167,m+8,211,Y)+T(m+20,186,'which',{fs:12})+T(m+20,201,'address?',{fs:12})+box(x,212,w,h,p+' laptop','192.168.1.20')+arr(m,259,m,303,c)+T(m+12,278,'"What colour',{fs:12})+T(m+12,293,'is the sky?"',{fs:12})+box(x,304,w,h,n,a,c)+T(m,368,t,{a:'middle',fs:13,w:700,fill:c})});
    return svg(W,376,b,"Ana's laptop asks Ana's resolver, Ben's laptop asks Ben's resolver. Both resolvers can ask three name servers: root, test and chat.test. Ana's program then calls the old place, 203.0.113.10, and cannot connect; Ben's calls the new place, 203.0.113.77, and it works.")});

  // ---- one entry changes
  fig('dn-ent',W=>{const h=48,g=W<400?20:34,w=(W-2-2*g)/3,X=i=>1+i*(w+g);let b='';[['before the move','203.0.113.10','old place',O],['after the move','203.0.113.77','new place',G]].forEach(([t,a,n,c],k)=>{const y=8+k*106;b+=T(1,y+10,t,{fs:13,w:700})+line(X(0)+w,y+44,X(1)-2,y+44,M,1.8)+arr(X(1)+w,y+44,X(2)-1,y+44,c)+box(X(0),y+20,w,h,'program','chat.test')+box(X(1),y+20,w,h,'entry',a,c)+box(X(2),y+20,w,h,n,'',c)});
    return svg(W,190,b,'Before the move the entry of chat.test says 203.0.113.10, the old place; after it 203.0.113.77, the new place. The program holds the name both times.')});

  // ---- question and answer
  fig('dn-two',W=>NTW.ladder({width:W,who:['laptop','resolver'],messages:[{from:0,to:1,at:0,took:40,text:'address of chat.test? ('+D.laptop[0][1]+' bytes)',kind:'name'},{from:1,to:0,at:Math.round(D.laptop[1][0])-40,took:40,text:'203.0.113.10, good for 60 s ('+D.laptop[1][1]+' bytes)',kind:'name'}],waits:[{who:1,from:40,to:Math.round(D.laptop[1][0])-40,text:'busy: with what?',kind:'plain'}],scale:1.3,aria:'0 ms, laptop to resolver: the question. '+Math.round(D.laptop[1][0])+' ms: the answer arrives.'}));

  // ---- animation A: the walk
  const AM=[{from:0,to:1,at:0,took:40,text:'chat.test?'},{from:1,to:2,at:40,took:10,text:'test?'},{from:2,to:1,at:50,took:10,text:'ask the test server'},{from:1,to:3,at:60,took:10,text:'chat.test?'},{from:3,to:1,at:70,took:10,text:'ask the chat.test server'},{from:1,to:4,at:80,took:10,text:'chat.test?'},{from:4,to:1,at:90,took:10,text:'203.0.113.10'},{from:1,to:0,at:100,took:40,text:'203.0.113.10'}].map(m=>Object.assign(m,{kind:'name'})),AU=[1,3,5,7,8];
  const sceneA=(W,k)=>NTW.ladder({width:W,who:['laptop','resolver','root server','test server','chat.test server'],messages:AM,upTo:AU[k],scale:.9});

  // ---- a time line: what is true at the source, what the resolver says. o: {ttl, move, asks, now, end, who, answers (recorded, else from the model)}
  function timeline(W,o){const m=DNM.memory(o),now=o.now===undefined?1e9:o.now,x0=8,x1=W-10,end=o.end,X=t=>x0+(x1-x0)*Math.min(t,end)/end,cut=t=>Math.min(t,now,end);let b='';
    const seg=(y,f,t,c,txt)=>{if(cut(t)<=f)return '';const a=X(f),z=X(cut(t));return rect(a,y,z-a,30,mix(c,32),c,{rx:3})+(txt&&NTW.textWidth(txt,12.5)+8<z-a?T((a+z)/2,y+19.5,txt,{a:'middle',fs:12.5,w:600}):'')};
    const bar=y=>rect(X(0),y,X(end)-X(0),30,S,L,{rx:3});
    b+=T(x0,14,'the source says',{fs:13,w:700})+bar(20)+seg(20,0,o.move,B,'old')+seg(20,o.move,end,G,'new');
    b+=T(x0,88,(o.who||'the resolver')+' says',{fs:13,w:700})+bar(94);
    m.spans.forEach(s=>{if(s.from>now)return;if(s.isNew)b+=seg(94,s.from,s.to,G,'new');else{b+=seg(94,s.from,Math.min(s.to,Math.max(o.move,s.from)),B,'old');if(s.to>o.move)b+=seg(94,Math.max(o.move,s.from),s.to,O,'old: wrong')}});
    if(o.move<=Math.min(now,end))b+=line(X(o.move),18,X(o.move),52,I,1.8,1)+line(X(o.move),92,X(o.move),126,I,1.8,1);
    let last=-99,low=0;m.answers.forEach(a=>{if(a.t>now)return;const c=a.isNew?G:a.t>=o.move?O:B,x=X(a.t);b+='<circle cx="'+r1(x)+'" cy="136" r="6" fill="'+c+'" stroke="'+C+'" stroke-width="1.5"'+(a.t===now?' class="rd-new"':'')+'/>';const t=String(a.left),w=NTW.textWidth(t,12.5);low=x-last<w+8?low?0:16:0;const tx=Math.max(x0+w/2,Math.min(x1-w/2,x));b+=T(tx,158+low,t,{a:'middle',fs:12.5,w:700,fill:c});if(!low)last=x});
    b+=T(x0,192,'dot: a question; below it the seconds left',{fs:12,fill:M});
    const step=end<=80?10:end<=160?20:40;b+=line(X(0),204,X(end),204,M,1);for(let t=0;t<=end;t+=step)b+=line(X(t),201,X(t),207,M,1)+T(Math.max(x0+4,Math.min(x1-8,X(t))),221,String(t),{a:'middle',fs:12,fill:M});b+=T(x1,236,'seconds',{a:'end',fs:12,fill:M});
    if(now<end)b+=line(X(now),16,X(now),128,'var(--acc)',2)+T(X(now)>W/2?X(now)-5:X(now)+5,67,'now: '+now+' s',{a:X(now)>W/2?'end':'',fs:12.5,w:700,fill:'var(--acc)'});
    return {b,h:240,m}}
  // ---- animation B: Ana's minute
  const BQ=[{now:0,note:'old address, 60 s left: correct',c:B},{now:20,note:'old address from memory, 40 s left: still correct',c:B},{now:25,note:'moved. The resolver does not hear of it',c:M},{now:45,note:'old address, 15 s left: wrong, and Ana gets her error',c:O},{now:60,note:'0 s left: forgotten',c:M},{now:65,note:'asked the source again: new address, 60 s left',c:G}];
  const sceneB=(W,s)=>{const t=timeline(W,{ttl:60,move:25,asks:[0,20,45,65],now:s.now,end:80,who:"Ana's resolver"}),q=say(W,t.h+6,s.note,s.c);return svg(W,t.h+8+(W<420?44:27),t.b+q.b,'Second '+s.now+': '+s.note)};
  const play=(k,n,f,label,ms)=>{const el=$('dn-dr-'+k);if(!el)return;const a=RD.anim({card:'dn-fig-'+k,ctl:'dn-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||4800,label,list:'dn-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',AU.length,sceneA,'Step of the look-up');play('b',BQ.length,(W,i)=>sceneB(W,BQ[i]),'Moment');

  // ---- three moves
  fig('dn-mv',W=>{const end=75,x0=2,x1=W-10,X=t=>x0+(x1-x0)*t/end,mv=42;let b='',y=0;const nm=['first: nothing lowered','second: lowered at 41','third: lowered at 2'];
    D.moves.forEach((m,i)=>{const A=m.answers,first=A.find(a=>a[1])[0];b+=T(x0,y+16,nm[i],{fs:13,w:700})+rect(X(0),y+24,X(mv)-X(0),28,mix(B,32),B,{rx:3})+rect(X(mv),y+24,X(first)-X(mv),28,mix(O,45),O,{rx:3})+rect(X(first),y+24,X(end)-X(first),28,mix(G,32),G,{rx:3});
      A.forEach((a,j)=>{if(!j||a[2]>A[j-1][2]){b+=line(X(a[0]),y+24,X(a[0]),y+58,I,1.2);if(a[0]<=first)b+=T(j?X(a[0]):X(a[0])+4,y+70,String(a[0]),{a:'middle',fs:12,w:700})}});b+=line(X(mv),y+22,X(mv),y+54,I,1.8,1);if(m.lowered)b+='<path d="M'+r1(X(m.lowered))+' '+(y+75)+'l-5 9h10z" fill="'+I+'"/>'+T(X(m.lowered)>W/2?X(m.lowered)-9:X(m.lowered)+9,y+86,'time lowered to 5 s',{fs:12,a:X(m.lowered)>W/2?'end':''});b+=T(x1,y+16,'wrong for '+(first-mv)+' s',{fs:12.5,w:700,fill:O,a:'end'});y+=100});
    b+=line(X(0),y+4,X(end),y+4,M,1);for(let t=0;t<=70;t+=10)b+=line(X(t),y+1,X(t),y+7,M,1)+T(Math.max(6,X(t)),y+21,String(t),{a:'middle',fs:12,fill:M});b+=T(X(mv),y+38,'the move, second 42',{a:'middle',fs:12,w:600})+T(x1,y+38,'seconds',{a:'end',fs:12,fill:M});
    return svg(W,y+44,b,'Three names move at second 42. With nothing lowered, and with the time lowered one second before, old answers last until second 59; lowered 40 seconds before, until second 44.')});

  // ---- asked too early
  fig('dn-early',W=>{const end=40,x0=8,x1=W-10,X=t=>x0+(x1-x0)*t/end,R=(y,f,t,c,s)=>rect(X(f),y,X(t)-X(f),30,mix(c,32),c,{rx:3})+(NTW.textWidth(s,12.5)+6<X(t)-X(f)?T((X(f)+X(t))/2,y+19.5,s,{a:'middle',fs:12.5,w:600}):'');
    let b=T(x0,14,'the source says',{fs:13,w:700})+R(20,0,5,M,'no')+R(20,5,end,G,'203.0.113.88')+T(x0,76,'the resolver says',{fs:13,w:700})+R(82,0,5,M,'no')+R(82,5,30,O,'"no such name": wrong')+rect(X(30),82,X(31)-X(30),30,S,L,{rx:0})+R(82,31,end,G,'.88');[0,10,20,31].forEach((t,i)=>{b+='<circle cx="'+r1(X(t))+'" cy="124" r="6" fill="'+(i===3?G:i?O:M)+'"/>'});
    b+=line(X(0),142,X(end),142,M,1);for(let t=0;t<=end;t+=5)b+=line(X(t),139,X(t),145,M,1)+T(Math.min(x1-6,X(t)),159,String(t),{a:'middle',fs:12,fill:M});b+=T(x1,175,'seconds',{a:'end',fs:12,fill:M});return svg(W,180,b,'The name exists at the source from second 5. The resolver says no such name until about second 30, because somebody asked at second 0.')});

  // ---- where an address can come from
  fig('dn-order',W=>{const Q=[['1','an open connection','No look-up. The address is the one from when it was opened.',M],['2','the hosts file','Read first. No question leaves the computer.',B],['3','the first resolver','One trip. "No such name" ends the search.',Y],['4','the second resolver','Only if the first reports an error (asked at once) or is silent (asked after 5 s).',Y]];let y=1,b='';
    Q.forEach(([n,t,s,c],i)=>{const K=NTW.wrap(s,W-58,12.5),h=30+K.length*17;b+=rect(1,y,W-2,h,mix(c,10),c,{sw:1.6,rx:9})+'<circle cx="21" cy="'+(y+20)+'" r="11" fill="'+c+'"/>'+T(21,y+24.5,n,{a:'middle',fs:12.5,w:700,fill:C})+T(42,y+20,t,{fs:13.5,w:700})+K.map((q,k)=>T(42,y+38+k*17,q,{fs:12.5})).join('');y+=h;if(i<3){b+=arr(21,y+1,21,y+21,M);b+=T(34,y+15,['no connection yet','no line for this name','no answer'][i],{fs:12,fill:M});y+=23}});
    return svg(W,y+2,b,Q.map(q=>q[0]+' '+q[1]+': '+q[2]).join(' '))});

  // ---- the live box
  (function(){const el=$('dn-l-fig');if(!el)return;const pre=$('dn-pre'),t=$('dn-l-ttl'),m=$('dn-l-mv'),a=$('dn-l-ask'),out=$('dn-l-say');pre.innerHTML=D.live.map((p,i)=>'<button data-m="'+i+'">'+RD.esc(p.name)+'</button>').join('');const btn=[...pre.children];
    function go(){$('dn-l-ttlv').textContent=t.value;$('dn-l-mvv').textContent=m.value;const p=DNM.parse(a.value);btn.forEach((b,i)=>{const q=D.live[i];b.classList.toggle('on',+t.value===q.ttl&&+m.value===q.move&&!p.err&&p.asks.join()===q.asks.join())});if(p.err){el.innerHTML='';out.innerHTML='<p class="say bad">'+RD.esc(p.err)+'</p>';return}
      const o={ttl:+t.value,move:+m.value,asks:p.asks};o.end=Math.max(40,Math.ceil((Math.max(o.move,...o.asks)+15)/10)*10);const r=timeline(RD.width(el),o),q=r.m;el.innerHTML=svg(RD.width(el),r.h,r.b,q.answers.map(x=>'second '+x.t+': '+(x.isNew?'new':'old')+', '+x.left+' s left').join('; '));
      const w=q.wrong,n=q.wrongAsks;out.innerHTML=w?'<p class="say'+(n?' bad':'')+'">The resolver holds the old address until second '+w[1]+', so it is wrong for <b>'+(w[1]-w[0])+' s</b> after the move. '+(n?n+' question'+(n>1?'s':'')+' got the old address after the move.':'Nobody asked in that time, so nobody noticed.')+'</p>':'<p class="say">When the service moved, the resolver remembered no old answer that was still good. Every question after the move gets the new address.</p>'}
    const load=i=>{const p=D.live[i];t.value=p.ttl;m.value=p.move;a.value=p.asks.join(', ');go()};pre.addEventListener('click',e=>{const b=e.target.closest('button');if(b)load(+b.dataset.m)});[t,m,a].forEach(x=>x.addEventListener('input',go));load(0);stat.push(go)})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
