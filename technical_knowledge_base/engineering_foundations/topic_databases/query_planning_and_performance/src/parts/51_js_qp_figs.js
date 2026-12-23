// The figures of lesson 5, 2D, from 50_js_qp_data.js (QPL, measured) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.QPL)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.QPL,n=DBW.num,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10,mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  $('qp-strip').innerHTML=DBW.strip({lesson:5});$('qp-place').textContent=DBW.place(5);
  const stat=[],rect=(x,y,w,h,f,s,o)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+((o&&o.rx)||0)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+((o&&o.sw)||1)+'"/>',
    line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 4"':'')+'/>';
  const fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // 1, 8 the plan as a tree: one box per step, expected and actual rows. A box is marked when they differ by more than a half.
  const tree=(steps,W,pages)=>{const ind=W<440?12:26,bh=74,g=12;let s='';const pos=[];
    steps.forEach((q,i)=>{const [d,nm,e,a,lp,pg]=q,x=1+d*ind,w=W-2-d*ind,y=2+i*(bh+g),bad=Math.max(e,a)/Math.max(1,Math.min(e,a))>1.5,mx=Math.max(e,a);pos[i]=[x,y];
      for(let j=i-1;j>=0;j--)if(steps[j][0]<d){const [px,py]=pos[j];const lx=px+ind/2;s+='<path d="M'+r1(x)+' '+(y+20)+' H'+r1(lx)+' V'+(py+bh+1)+'" fill="none" stroke="'+M+'" stroke-width="1.5"/>';break}
      s+=rect(x,y,w,bh,C,bad?O:L,{rx:8,sw:bad?2:1})+T(x+10,y+18,nm,{fs:13,w:700});const right=(pages&&pg?n(pg)+' pages':'');const lt=lp>1?n(lp)+' loops':'';
      if(right)s+=T(x+w-10,y+18,right,{fs:12.5,a:'end',fill:M});
      const lab=W<440?0:62,bx=x+10+lab,mw=w-20-lab-DBW.textWidth('10,000,420',12.5)-8,bar=(v,yy,f,st,t)=>(lab?T(x+10,yy+10,t,{fs:12.5,fill:M}):'')+rect(bx,yy,Math.max(2,v/mx*mw),11,f,st,{sw:1.4,rx:2})+T(bx+Math.max(2,v/mx*mw)+6,yy+10,n(v),{fs:12.5,w:600});
      s+=bar(e,y+29,C,bad?O:B,'expected')+bar(a,y+49,bad?O:B,'none','came');if(lt)s+=T(x+w-10,y+59,lt,{fs:12.5,a:'end',w:700,fill:bad?O:M})});
    return [s,2+steps.length*(bh+g)-g+2]};
  fig('qp-tree1',W=>{const [s,h]=tree(D.one,W);return DBW.svg(W,h,s,'Plan with two steps: an index scan on messages, 33 rows expected and 24 came; above it an aggregate, 1 and 1')});
  let which='before';const two=()=>{const el=$('qp-tree2');if(!el)return;const W=RD.width(el),[s,h]=tree(D[which],W,true);el.innerHTML=DBW.svg(W,h,s,'The plan '+which+' the repair: '+D[which].map(q=>q[1]+', '+n(q[2])+' expected, '+n(q[3])+' came').join('; '))};
  stat.push(two);if($('qp-two-seg'))RD.seg($('qp-two-seg'),m=>{which=m;two()});
  // 2 what the price is made of
  fig('qp-costf',W=>{const P=[['1,177 pages × 1',1177,B],['100,000 rows × 0.01',1000,O],['100,000 comparisons × 0.0025',250,'var(--c4)']];let x=1,s='';P.forEach(p=>{const w=p[1]/2427*(W-2);s+=rect(x,4,w,40,p[2],C,{sw:2});x+=w});
    P.forEach((p,i)=>{const y=58+i*24;s+=rect(1,y,13,13,p[2],'none',{rx:2})+T(21,y+11,p[0],{fs:13})+T(W-2,y+11,n(p[1]),{fs:13,a:'end',w:700})});s+=line(1,133,W-1,133,L)+T(21,151,'price of the scan',{fs:13,w:700})+T(W-2,151,'2,427',{fs:13,a:'end',w:700});return DBW.svg(W,158,s,'2,427 = 1,177 for pages + 1,000 for rows + 250 for comparisons')});
  // 3 six cities
  fig('qp-cityf',W=>{const rh=38,x0=88,mx=24500,bw=W-x0-54;let s='';D.cities.forEach(([c,e,t],i)=>{const y=4+i*rh;s+=T(x0-8,y+19,c,{a:'end',fs:13})+rect(x0,y+2,e/mx*bw,11,C,B,{sw:1.4,rx:2})+T(x0+e/mx*bw+6,y+12,n(e),{fs:12})+rect(x0,y+17,t/mx*bw,11,B,'none',{rx:2})+T(x0+t/mx*bw+6,y+27,n(t),{fs:12})});return DBW.svg(W,4+D.cities.length*rh,s,'Estimated and true users: '+D.cities.map(r=>r.join(' ')).join(', '))});
  // 4 shares as areas
  const area=(W,truth)=>{const h=Math.min(190,W*.5),w=Math.min(W-2,h*1.55),x=1,y=22,us=D.ny[1]*w,ny=D.ny[0]*h;let s=T(1,13,truth?'What is true: 36% of the square':'What the planner assumes: 40% × 36% = 14.4%',{fs:13,w:700});
    s+=rect(x,y,w,h,S,M)+rect(x,y,us,h,mix(B,26),B,{sw:1.4});
    if(truth){const hh=D.ny[0]*w*h/us;s+=rect(x,y+h-hh,us,hh,O,O)}else s+=rect(x,y+h-ny,w,ny,mix(O,40),O,{sw:1.4})+rect(x,y+h-ny,us,ny,O,O);
    s+=T(x+7,y+(truth?13:17),'United States',{fs:12.5,w:600})+T(x+us+7,y+17,'other countries',{fs:12.5});
    const lx=x+w+8;if(W-lx>84)s+=T(lx,y+h-ny/2+4,truth?'36,034 users':'14,387 users',{fs:13,w:700,fill:'var(--ink)'});else s+=T(x+w,y+h+16,truth?'36,034 users':'14,387 users',{fs:13,w:700,a:'end'});
    return DBW.svg(W,y+h+(W-lx>84?4:22),s,truth?'The two cities lie completely inside the United States':'The two cities are spread over all countries; the overlap is 14.4 percent')};
  fig('qp-area1',W=>area(W,false));fig('qp-area2',W=>area(W,true));
  // 3 the first pieces of the histogram, to scale in days
  fig('qp-histf',W=>{const d=D.hist.map(x=>Date.parse(x.replace(' ','T'))/864e5),a=d[0],k=(W-2)/(d[12]-a),X=t=>1+(t-a)*k,cut=Date.parse('2025-04-09T00:00:00Z')/864e5;let s='';
    for(let i=0;i<12;i++){const x=X(d[i]),e=X(d[i+1]);s+=rect(x,24,e-x,34,C,B,{sw:1.4});if(d[i]<cut)s+=rect(x,24,Math.min(e,X(cut))-x,34,mix(B,45),B,{sw:1.4});s+=T((x+e)/2,46,String(i+1),{a:'middle',fs:12.5,w:600})}
    s+=line(X(cut),16,X(cut),24,O,2.4)+line(X(cut),58,X(cut),66,O,2.4)+T(X(cut)-4,13,'9 April',{a:'end',fs:13,w:700,fill:O})+T(1,76,'1 March',{fs:12.5})+T(W-1,76,'14 April',{a:'end',fs:12.5});return DBW.svg(W,82,s,'Twelve pieces of the histogram of start dates; ten lie before 9 April and the eleventh is cut')});
  // the puzzle: both prices against the number of chats
  fig('qp-linef',W=>{const x0=62,H=250,yb=H-46,X=c=>x0+c/4e5*(W-x0-12),Y=p=>yb-p/8e5*(yb-14),P=D.price,R=v=>Math.round(v/1000)*1000;let s='';
    [0,2e5,4e5,6e5,8e5].forEach(v=>{s+=line(x0,Y(v),W-12,Y(v),L)+T(x0-7,Y(v)+4,n(v),{a:'end',fs:12.5,fill:M})});
    P.forEach((p,i)=>{s+=line(X(p[0]),14,X(p[0]),yb,M,1,true)+T(X(p[0])+(i?14:0),yb+17,n(i?365000:144000),{a:i?'end':'middle',fs:12.5,w:700})+T(X(p[0])+(i?14:0),yb+33,i?'after':'before',{a:i?'end':'middle',fs:12.5,fill:M})});
    s+=line(X(0),Y(D.base),X(P[1][0]),Y(P[1][1]),O,2.6)+'<polyline points="'+D.curve.map(q=>r1(X(q[0]))+','+r1(Y(q[1]))).join(' ')+'" fill="none" stroke="'+B+'" stroke-width="2.6"/>';
    P.forEach(p=>{[[p[1],O],[p[2],B]].forEach(([v,c])=>{s+='<circle cx="'+r1(X(p[0]))+'" cy="'+r1(Y(v))+'" r="4.5" fill="'+c+'"/>'})});
    s+=T(X(P[1][0])-14,Y(P[1][1])+4,'A: '+n(R(P[1][1])),{a:'end',fs:13,w:700,fill:O})+T(X(P[1][0])-8,Y(P[1][2])+30,'B: '+n(R(P[1][2])),{a:'end',fs:13,w:700,fill:B});
    s+=T(X(155000)+6,Y(4e5)-8,'spill',{fs:12.5,fill:B,w:600})+T(X(P[0][0])-8,Y(P[0][2])-6,n(R(P[0][2])),{a:'end',fs:12.5,w:600,fill:B})+T(X(P[0][0])+8,Y(P[0][1])+(W<440?38:18),n(R(P[0][1])),{fs:12.5,w:600,fill:O});return DBW.svg(W,H-6,s,'Price against chats expected. At 144,000 chats A, one walk per chat, is cheaper; at 365,000 B, one pass over messages. The price of B has one step, near 150,000 chats, where it begins to spill')});
  // 5 to 7 the joins, on the small tables
  const U=[[1,'Emma'],[2,'Karim'],[3,'Lucia'],[4,'Oskar']],K=[[1,1,'Cooking rice'],[2,1,'A poem'],[3,3,'Welsh greetings'],[4,2,'Money back'],[5,2,'New chat']];
  const join=(o)=>{const W=o.W,rh=38,lw=Math.min(150,W*.34),rw=Math.min(230,W*.46),rx=W-rw-1,y0=26;let s=T(1,14,o.ul,{fs:12.5,w:700})+T(rx,14,o.kl,{fs:12.5,w:700});
    const yu=i=>y0+i*rh+(o.uoff||0),yk=i=>y0+i*rh;
    o.lines.forEach(([u,k,hit])=>{s+=line(1+lw,yu(u)+15,rx,yk(k)+15,hit?B:M,hit?2.6:1.1,!hit)});
    U.forEach((u,i)=>{const on=o.uon.includes(i);s+=rect(1,yu(i),lw,30,on?mix(B,22):o.udim&&o.udim.includes(i)?S:C,on?B:L,{rx:6,sw:on?2:1})+T(10,yu(i)+20,u[0]+'  '+u[1],{fs:13,w:on?700:400})});
    o.ks.forEach((k,i)=>{const on=o.kon.includes(i),dn=o.kdone&&o.kdone.includes(i);s+=rect(rx,yk(i),rw,30,on?mix(B,22):dn?S:C,on?B:L,{rx:6,sw:on?2:1})+T(rx+9,yk(i)+20,k[1]+'  '+k[2],{fs:13,w:on?700:400})});
    const y=y0+5*rh+12;s+=T(1,y,o.note,{fs:13,w:700});return DBW.svg(W,y+8,s,o.note)};
  const step=(card,ctl,list,f,N)=>{const el=$(f);if(!el)return;const a=RD.anim({card,ctl,n:N,list,label:'Step',ms:4200,draw:i=>{el.innerHTML=DRAW[f](RD.width(el),i)}});RD.onResize(()=>a.redraw())};
  const DRAW={
    'qp-nlf':(W,i)=>join({W,ul:'users: id, name',kl:'chats: user_id, title',ks:K,uon:[i],kon:K.map((k,j)=>k[1]===U[i][0]?j:-1),lines:K.map((k,j)=>[i,j,k[1]===U[i][0]]),note:'comparisons so far: '+5*(i+1)+', chats found: '+[2,4,5,5][i]}),
    'qp-hjf':(W,i)=>{const set=[[],[0,1],[2],[3,4]][i];return join({W,ul:i?'the dict: id, user':'the dict, being built',kl:'chats: user_id, title',ks:K,uon:i?[...new Set(set.map(j=>K[j][1]-1))]:[0,1,2,3],kon:set,kdone:[[],[],[0,1],[0,1,2]][i],lines:set.map(j=>[K[j][1]-1,j,true]),note:['put into the dict: 4','looked up so far: 2','looked up so far: 3','looked up: 5. Together 4 + 5 = 9'][i]})},
    'qp-mjf':(W,i)=>{const s=[K[0],K[1],K[3],K[4],K[2]],set=[[0],[0,1],[2,3],[4]][i],u=[0,0,1,2][i];return join({W,ul:'users, sorted by id',kl:'chats, sorted by user_id',ks:s,uon:[u],udim:U.map((x,j)=>j).filter(j=>j<u),kon:set,kdone:[[],[],[0,1],[0,1,2,3]][i],lines:set.map(j=>[u,j,true]),note:['user finger: 1, chat finger: 1','user finger: 1, chat finger: still 1','user finger: 2, chat finger: 2 and 2','user finger: 3, chat finger: 3, the last chat'][i]})},
    // 9 the plan with the lines of one question marked
    'qp-exf':(W,i)=>{const R=[/^\s*Buffers: shared hit=(126363|104398)|Index Scan using messages/,/rows=22101 width=82\) \(actual time=532|Seq Scan on users/,/Rows Removed/,/Index Scan using messages/,/Sort Method|Buffers: .*temp/][i],q=['1 Where are the pages?','2 Where do estimate and truth first differ?','3 What was thrown away?','4 How many loops?','5 Did something spill?'][i];
      return '<p class="small" style="margin:0 0 6px"><b>'+q+'</b></p><div class="qp-pl" tabindex="0" aria-label="The plan of the export">'+D.export.split('\n').map(l=>'<div class="'+(R.test(l)?'on':'off')+'">'+RD.esc(l.replace(/ \(actual/,'\n'+' '.repeat(l.search(/\S/)+(/->/.test(l)?4:0))+'(actual'))+'</div>').join('')+'</div>'}};
  step('qp-nl-card','qp-nl-ctl','sx-nl','qp-nlf',4);step('qp-hj-card','qp-hj-ctl','sx-hj','qp-hjf',4);step('qp-mj-card','qp-mj-ctl','sx-mj','qp-mjf',4);step('qp-ex-card','qp-ex-ctl','sx-ex','qp-exf',5);
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
  // the lesson's own section menu (21_js_rd_common.js marks the Advanced one, #rd-nav)
  const nav=$('qp-nav');if(nav&&'IntersectionObserver' in window){const map={};nav.querySelectorAll('a').forEach(a=>map[a.getAttribute('href').slice(1)]=a);const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){Object.values(map).forEach(a=>a.classList.remove('cur'));const a=map[en.target.id];a.classList.add('cur');nav.scrollLeft=Math.max(0,a.offsetLeft-40)}}),{rootMargin:'-45% 0px -50% 0px'});Object.keys(map).forEach(id=>{const e=$(id);if(e)io.observe(e)})}
})();
