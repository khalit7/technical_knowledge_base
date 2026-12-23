// The figures of lesson 15, 2D, with the course's shared drawings (DBW) and 50_js_lh_data.js (LHD, measured).
(function(){
  if(!window.DBW||!window.RD||!window.LHD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.LHD,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',G='var(--good)',X='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('lh-strip').innerHTML=DBW.strip({lesson:15});$('lh-place').textContent=DBW.place(15);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 4"':'')+'/>';
  const arrow=(x1,y1,x2,y2,c,w,d)=>{const a=Math.atan2(y2-y1,x2-x1),h=8,q=t=>r1(x2-h*Math.cos(a+t))+' '+r1(y2-h*Math.sin(a+t));return line(x1,y1,x2-5*Math.cos(a),y2-5*Math.sin(a),c,w,d)+'<path d="M'+r1(x2)+' '+r1(y2)+'L'+q(.42)+'L'+q(-.42)+'Z" fill="'+c+'"/>'};
  const fig=(id,f)=>{const el=$(id);if(!el)return;const g=()=>{el.innerHTML=f(RD.width(el))};g();RD.onRender(g);RD.onResize(g)};

  // ---- the lesson's drawing: the pointer, the lists, the files. s: {ptr, lists:[[place, name, files, state]], nl (places), files:[[letter, messages, state]], who:[[title, text, list place or -1, colour]], say, ok}
  // states of a list: cur, old, new (written, not committed), gone; of a file: in, off (on no list that counts), new, gone
  function scene(W,s){const p=6,nl=s.nl||3,nf=s.nf,h=44;let b='';
    const lw=Math.min(150,(W-2*p-(nl-1)*10)/nl),lx=i=>p+i*((W-2*p-lw)/(nl-1)),fw=Math.min(76,(W-2*p-(nf-1)*6)/nf),fx=i=>p+i*((W-2*p-fw)/(nf-1)),y1=4,y2=92,y3=196,cw=Math.min(210,W*.62);
    const cur=s.lists.find(l=>l[3]==='cur'),idx=c=>s.files.findIndex(f=>f[0]===c);
    const ls=(l,c,w,d)=>[...l[2]].map(ch=>line(lx(l[0])+lw/2,y2+h,fx(idx(ch))+fw/2,y3,c,w,d)).join('');
    s.lists.forEach(l=>{if(l[3]==='new'||l[3]==='no')b+=ls(l,l[3]==='no'?X:O,1.2,1);if(l[3]==='old'&&s.who.some(q=>q[2]===l[0]))b+=ls(l,O,1.6)});if(cur)b+=ls(cur,B,1.8);
    b+=rect((W-cw)/2,y1,cw,h,mix(B,14),B,{sw:1.6})+T(W/2,y1+18,'The catalog',{a:'middle',fs:12,fill:M})+T(W/2,y1+35,'pointer: '+cur[1].replace(/^(\d): list 7$/,'list 7 (writer $1)'),{a:'middle',fs:14,w:700});
    b+='<g class="rd-new">'+arrow(W/2,y1+h,lx(cur[0])+lw/2,y2-1,B,2.4)+'</g>';
    s.lists.forEach(l=>{const g=l[3],c=g==='cur'?B:g==='new'?O:g==='no'?X:M,gone=g==='gone'||g==='unused'||g==='away';b+=rect(lx(l[0]),y2,lw,h,gone?'none':mix(c,g==='cur'?18:g==='old'?6:14),gone?'var(--dim)':c,{sw:g==='cur'?2.2:1.2,d:g!=='cur'&&g!=='old',c:g==='new'?'rd-new':''})+T(lx(l[0])+lw/2,y2+18,l[1],{a:'middle',fs:12.5,w:700,fill:gone||g==='old'?M:I})+T(lx(l[0])+lw/2,y2+36,gone?g==='gone'?'expired':g==='away'?'removed':'not used':[...l[2]].join(' '),{a:'middle',fs:12.5,fill:gone||g==='old'?M:I})});
    s.files.forEach((f,i)=>{const g=f[2],c=g==='new'?O:g==='in'?B:M,gone=g==='gone';b+=rect(fx(i),y3,fw,h,gone?'none':mix(c,g==='off'?7:16),gone?'var(--dim)':f[3]?X:c,{sw:f[3]&&!gone?2.2:1.3,d:gone||g==='new',c:g==='new'?'rd-new':''})+T(fx(i)+fw/2,y3+18,f[0],{a:'middle',fs:13.5,w:700,fill:g==='off'||gone?M:I})+T(fx(i)+fw/2,y3+36,gone?'gone':f[1],{a:'middle',fs:12.5,fill:g==='off'||gone?M:I})});
    let y=y3+h+14;if(s.rows){const w=(W-2*p-10)/2;s.who.forEach((q,i)=>{const c=q[3]||L,x=p+i*(w+10);b+=rect(x,y,w,h,q[3]?mix(c,10):C,c,{sw:1.4,c:'rd-new'})+T(x+w/2,y+18,q[0],{a:'middle',fs:12.5,w:700})+T(x+w/2,y+36,q[1],{a:'middle',fs:W<400?11:12.5})});y+=h+12}
    b+=rect(p,y,W-2*p,28,mix(s.ok?G:M,16),s.ok?G:L,{rx:7})+T(W/2,y+19,s.say,{a:'middle',fs:W<400?11.5:13,w:600});
    return DBW.svg(W,y+32,b,'The catalog points to '+cur[1]+'. '+s.lists.map(l=>l[1]+(l[3]==='gone'?' is expired':l[3]==='away'?' is removed':l[3]==='unused'?' is not used':' names the files '+[...l[2]].join(', '))).join('; ')+'. '+s.say)}
  const F=(o,x)=>['a1, 2','b3, 4','c5, 6','d7, 8','e6'].filter(f=>o[f[0]]).map(f=>[f[0],f.slice(1),o[f[0]],x&&f[0]==='c']);
  const l3=st=>[0,'list 3','abc',st],l4=st=>[1,'list 4','abcd',st],l5=st=>[2,'list 5','abed',st],n5={nf:5},E=(o)=>Object.assign({who:[]},n5,o);
  const A=[E({lists:[l3('cur')],files:F({a:'in',b:'in',c:'in'}),say:'readers see six messages'}),
    E({lists:[l3('cur'),l4('new')],files:F({a:'in',b:'in',c:'in',d:'new'}),say:'d and list 4 are written; readers still see six'}),
    E({lists:[l3('old'),l4('cur')],files:F({a:'in',b:'in',c:'in',d:'in'}),say:'committed: readers see eight messages',ok:1}),
    E({lists:[l3('old'),l4('cur'),l5('new')],files:F({a:'in',b:'in',c:'in',d:'in',e:'new'}),say:'e and list 5 are written; readers still see eight'}),
    E({lists:[l3('old'),l4('old'),l5('cur')],files:F({a:'in',b:'in',c:'off',d:'in',e:'in'}),say:'committed: readers see seven messages',ok:1}),
    E({lists:[l3('old'),l4('old'),l5('cur')],files:F({a:'in',b:'in',c:'off',d:'in',e:'in'}),who:[['Reader 1','list 4: 8 messages',1,O],['Reader 2','list 5: 7 messages',2,B]],say:'two whole answers, never a mixture',ok:1})].map(s=>Object.assign(s,{rows:1}));
  const now=n=>['The table now','list '+n+': 7 messages',n-4,B],four=x=>['As of list 4',x?'8, with message 5':'not possible',x?0:-1,x?O:0],k4=st=>[0,'list 4','abcd',st],k5=st=>[1,'list 5','abed',st],k6=st=>[2,'list 6','abed',st],fb=c=>F({a:'in',b:'in',c,d:'in',e:'in'},1),Bs=[E({lists:[k4('old'),k5('cur')],files:fb('off'),who:[now(5),four(1)],say:'message 5 is off list 5; list 4 still leads to it'}),
    E({lists:[k4('old'),k5('old'),k6('cur')],files:fb('off'),who:[now(6),four(1)],say:'list 6 has no note about file c'}),
    E({lists:[k4('gone'),k5('gone'),k6('cur')],files:fb('off'),who:[now(6),four(0)],say:'the kept list does not name c, but c is still there'}),
    E({lists:[k4('gone'),k5('gone'),k6('cur')],files:fb('gone'),who:[now(6),four(0)],say:'file c is gone; the old list files are still there'}),
    E({lists:[k4('away'),k5('away'),k6('cur')],files:fb('gone'),who:[now(6),four(0)],say:'nothing of message 5 is left in this store',ok:1})].map(s=>Object.assign(s,{rows:1}));
  const fs=(f,g)=>[['a','1, 2','in'],['b','3, 4','in'],['e','6','in'],['d','7, 8','in']].concat(f?[['f','9',f]]:[],g?[['g','10',g]]:[]),c5=st=>[0,'list 6','abed',st],w1=st=>[1,W1,'abedf',st],w2=st=>[2,W2,'abedg',st],c7=st=>[3,'list 8','abedfg',st],W1='1: list 7',W2='2: list 7',w=(a,b2,ca,cb)=>[['Writer 1',a,-1,ca],['Writer 2',b2,-1,cb]],Z=o=>Object.assign({nl:4,nf:6,rows:1},o);
  const Cs=[Z({lists:[c5('cur')],files:fs(),who:w('starts from list 6','starts from list 6'),say:'nobody locks anything'}),
    Z({lists:[c5('cur'),w1('new'),w2('new')],files:fs('new','new'),who:w('list 7 is ready','list 7 is ready',O,O),say:'the pointer is still at list 6'}),
    Z({lists:[c5('old'),w1('cur'),w2('new')],files:fs('in','new'),who:w('6 to 7: accepted','list 7 is ready',G,O),say:'message 9 is in the table',ok:1}),
    Z({lists:[c5('old'),w1('cur'),w2('no')],files:fs('in','new'),who:w('done','6 to 7: refused',G,X),say:'the pointer is not at 6 any more'}),
    Z({lists:[c5('old'),w1('old'),w2('unused'),c7('cur')],files:fs('in','in'),who:w('done','7 to 8: accepted',G,G),say:'messages 9 and 10 are both in the table',ok:1})];
  const play=(k,L2,label)=>{const el=$('lh-dr-'+k);if(!el)return;const a=RD.anim({card:'lh-fig-'+k,ctl:'lh-ctl-'+k,n:L2.length,draw:i=>{el.innerHTML=scene(RD.width(el),L2[i])},ms:4800,label,list:'lh-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,'Step of the two changes');play('b',Bs,'Step of the deletion');play('c',Cs,'Step of the two writers');

  // ---- the three layers of a list, after three commits
  fig('lh-lay3',W=>{const lab=W<400?62:92,g=W<400?8:16,w=(W-lab-2*g-4)/3,x=i=>lab+i*(w+g),h=42,ys=[58,132,206,280],col=i=>i===2?O:B,cx=i=>x(i)+w/2;let b='';
    b+=line(cx(2),ys[1]+h,cx(0),ys[2],B,1.6)+line(cx(2),ys[1]+h,cx(1),ys[2],B,1.6)+line(cx(2),ys[1]+h,cx(2),ys[2],O,1.8)+line(cx(2),ys[0]+h,cx(2),ys[1],O,1.8);
    b+=line(cx(2),ys[0]+h,cx(1)+w*.3,ys[1],B,1.6)+line(cx(2),ys[0]+h,cx(0)+w*.3,ys[1],B,1.6);for(let i=0;i<3;i++)b+=line(cx(i),ys[2]+h,cx(i),ys[3],col(i),1.6);
    b+=rect(x(1),2,x(2)+w-x(1),30,mix(B,14),B,{sw:1.6})+T((x(1)+x(2)+w)/2,22,'the pointer',{a:'middle',fs:13,w:700})+arrow(cx(2),32,cx(2),ys[0]-1,B,2.2);
    const cell=(i,r,t,u,old)=>{const c=old?M:col(i);b+=rect(x(i),ys[r],w,h,old?C:mix(c,16),c,{sw:1.4,d:old})+T(cx(i),ys[r]+(u?18:26),t,{a:'middle',fs:W<400?11:12.5,w:700,fill:old?M:I})+(u?T(cx(i),ys[r]+34,u,{a:'middle',fs:W<400?11:12,fill:old?M:I}):'')};
    [['top','file'],['short','list'],['part',''],['data','file']].forEach(([p,q],r)=>{b+=T(2,ys[r]+(q&&W<400?18:26),W<400||!q?p:p+' '+q,{fs:13,w:700})+(W<400&&q?T(2,ys[r]+34,q,{fs:13,w:700}):'')});
    for(let i=0;i<3;i++){cell(i,0,'commit'+(i?'s':''),i?'1 to '+(i+1):'1',i<2);cell(i,1,'part'+(i?'s':''),i===0?'1':i===1?'1, 2':'1, 2, 3');cell(i,2,'part '+(i+1),'file '+(i+1));cell(i,3,'file '+(i+1),'rows')}
    return DBW.svg(W,ys[3]+h+4,b,'Three commits. Each wrote a data file, a part that names it, a short list that names all parts so far, and a top file with one entry for each commit so far. The pointer names the third top file; the two older ones are out of date.')});

  // ---- the folder: seven days, an old and a new file each. st per day: o old, n new, b both, - none
  const DAYS=['23 Jun','24 Jun','13 Jul','11 Aug','25 Oct','29 Oct','15 Nov'];
  const folder=rows=>W=>{const p=4,cw=(W-2*p)/7,sq=Math.min(17,(cw-10)/2);let b='',y=0;
    rows.forEach(([t,n,st,bad])=>{b+=T(p,y+15,t,{fs:13,w:600});y+=22;b+=rect(.5,y,W-1,sq+34,mix(M,4),L,{rx:8});
      [...st].forEach((k,i)=>{const x=p+i*cw+cw/2,o=k==='o'||k==='b',q=k==='n'||k==='b',e=(xx,c,d)=>rect(xx,y+8,sq,sq,d?'none':mix(c,55),d?'var(--mute)':c,{rx:3,d});
        b+=k==='b'?e(x-sq-1.5,B)+e(x+1.5,O):e(x-sq/2,o?B:O,k==='-');b+=T(x,y+sq+24,DAYS[i],{a:'middle',fs:11,fill:M})});
      y+=sq+34;b+=T(p,y+18,n,{fs:13.5,w:700,fill:bad?X:I});y+=34});
    return DBW.svg(W,y-6,b,rows.map(r=>r[0]+': '+r[1]).join('. '))};
  fig('lh-puz',folder([['Before the job','10,000,000 messages','ooooooo'],['Between step 1 and step 2','10,193,045 messages: wrong','bbbbbbb',1],['After the job','9,999,954 messages','nnnnnnn']]));
  fig('lh-ord',folder([['Write 7 new, then remove 7 old','10,193,045 messages: 7 days twice','bbbbbbb',1],['Remove 7 old, then write 7 new','9,806,909 messages: 7 days missing','-------',1],['Same names, one file after the other','9,999,992 messages: 3 days new, 4 old','nnnoooo',1]]));

  // ---- a server that runs all day against machines for some minutes
  fig('lh-whf',W=>{const p=4,w=W-2*p,sl=w*10/1440;let b=T(p,15,'One server with its own disk',{fs:13,w:700})+rect(p,24,w,34,mix(M,14),M,{rx:5})+rect(p+w*.35,24,Math.max(3,sl),34,O,O,{rx:1})+T(p+w*.35+sl+6,45,'10 min of work',{fs:12})+T(p,76,'0:00',{fs:11,fill:M})+T(W-p,76,'24:00',{a:'end',fs:11,fill:M})+T(W/2,76,'runs 1,440 min',{a:'middle',fs:13,w:700});
    const y=104,n=10,g=5,mw=(w-(n-1)*g)/n;b+=T(p,y+8,'Storage apart from compute',{fs:13,w:700});for(let i=0;i<n;i++){const x=p+i*(mw+g);b+=rect(x,y+20,mw,34,mix(O,40),O,{rx:5})+T(x+mw/2,y+41,W<400?'1':'1 min',{a:'middle',fs:11})+line(x+mw/2,y+54,x+mw/2,y+76,M,1.2)}
    b+=rect(p,y+76,w,36,mix(B,16),B)+T(W/2,y+99,'the shared store: all files, all day',{a:'middle',fs:13,w:600})+T(W/2,y+132,'ten machines, 1 min each: 10 machine-minutes',{a:'middle',fs:13,w:700});return DBW.svg(W,y+140,b,'A server that runs 1,440 minutes for 10 minutes of work, and ten machines that read a shared store for one minute each')});

  // ---- 428 files as squares
  let mode='day';const cells=W=>{const K=D.cells,n=428,cols=W<400?26:31,g=2,s=(W-(cols-1)*g)/cols,op=new Set(K[mode]),hit=new Set(mode==='day'?K.day:K['chat holds']);let b='';for(let i=0;i<n;i++)b+=rect(i%cols*(s+g),Math.floor(i/cols)*(s+g),s,s,hit.has(i)?O:op.has(i)?mix(O,38):S,hit.has(i)?O:op.has(i)?O:L,{rx:2,sw:.8});
    const y=Math.ceil(n/cols)*(s+g)+20;b+=T(0,y,op.size+' of 428 files opened, '+hit.size+(hit.size>1?' hold a match':' holds a match'),{fs:13,w:700});return DBW.svg(W,y+6,b,mode==='day'?'1 of 428 files opened':'55 of 428 files opened, 4 hold the chat')};
  const drawCells=()=>{const el=$('lh-cells');el.innerHTML=cells(RD.width(el))};RD.seg($('lh-cseg'),m=>{mode=m;drawCells()});fig('lh-cells',cells);

  // ---- the bytes of one day
  fig('lh-sm',W=>{const m=D.small,max=Math.max(...m.map(r=>r[1]+r[2])),f=v=>(v/1e6).toFixed(1);let b='',y=0;m.forEach(([n,d,l])=>{b+=T(0,y+14,n.toLocaleString('en-US')+(n>1?' commits':' commit'),{fs:13,w:600})+T(W,y+14,f(d+l)+' MB',{a:'end',fs:13,w:700});const wd=Math.max(1.5,W*d/max),wl=Math.max(1.5,W*l/max);b+=rect(0,y+20,W,18,S,'none',{rx:3})+rect(0,y+20,wd,18,B,'none',{rx:0})+rect(wd,y+20,Math.min(wl,W-wd),18,O,'none',{rx:0});y+=52});return DBW.svg(W,y-8,b,'Megabytes in the store after one day: '+m.map(r=>r[0]+' commits '+f(r[1]+r[2])).join(', '))});
})();
