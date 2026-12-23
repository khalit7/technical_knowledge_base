// The figures of lesson 17, 2D, from 50_js_sw_data.js (SWD, measured) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.SWD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.SWD,n=DBW.num,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10,mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  $('sw-strip').innerHTML=DBW.strip({lesson:17});$('sw-place').textContent=DBW.place(17);
  const stat=[],rect=(x,y,w,h,f,s,o)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+((o&&o.rx)||0)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+((o&&o.sw)||1)+'"/>',
    line=(x1,y1,x2,y2,c,w)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"/>';
  const fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const wrap=(s,w,fs)=>{const out=[''];s.split(' ').forEach(p=>{const t=out[out.length-1];if(t&&DBW.textWidth(t+' '+p,fs)>w)out.push(p);else out[out.length-1]=t?t+' '+p:p});return out};
  // 1 the six texts in the order of a B-tree
  fig('sw-sorted',W=>{const m=[...D.messages].sort((a,b)=>a[1]<b[1]?-1:1);let y=1,s='';m.forEach(([id,t])=>{const hit=/refund/i.test(t),l=wrap(t,W-64,13),h=14+l.length*18;s+=rect(1,y,W-2,h,hit?mix(B,14):C,hit?B:L,{rx:6,sw:hit?2:1})+T(12,y+20,t[0],{fs:15,w:700,fill:hit?B:M});
      l.forEach((q,i)=>{const k=q.search(/refund/i),x=34;s+=T(x,y+20+i*18,q,{fs:13});if(k>=0){const a=x+DBW.textWidth(q.slice(0,k),13),e=DBW.textWidth(q.slice(k,k+6),13);s+=line(a,y+24+i*18,a+e,y+24+i*18,B,2.6)}});s+=T(W-9,y+20,String(id),{fs:12.5,a:'end',fill:M});y+=h+5});return DBW.svg(W,y,s,'Six messages sorted by their first letters: C, H, R, T, W, Y. The two with refund are third and last')});
  // 2, 5, 8 the same six messages, found by words, by meaning, by both
  const six=(W,mode,q)=>{const want=mode==='w'?({refund:['refund'],'error E4012':['error','e4012']})[q]:[],dist=D.distance[q],near=dist.slice(0,mode==='h'?6:3).map(d=>d[0]),words=D.words[q],sum=id=>(words.indexOf(id)>=0?1/(61+words.indexOf(id)):0)+(near.indexOf(id)>=0?1/(61+near.indexOf(id)):0);
    const best=[...D.messages].map(m=>m[0]).filter(sum).sort((a,b)=>sum(b)-sum(a)||a-b),cols=mode==='h'?[W-128,W-88,W-10]:null;let y=mode==='h'?42:1,s='',say=[];
    if(cols)s+=T(cols[0],14,'words',{fs:12.5,a:'middle',fill:M})+T(cols[1]+4,30,'meaning',{fs:12.5,a:'middle',fill:M})+T(cols[2],14,'sum',{fs:12.5,a:'end',fill:M});
    D.messages.forEach(([id,t,stems])=>{const on=mode==='w'?words.includes(id):mode==='m'?near.includes(id):best.slice(0,3).includes(id),tw=(cols?W-150:W)-44,l=wrap(t,tw,13),y0=y;let h=12+l.length*18,b='';
      l.forEach((p,i)=>{b+=T(36,y0+19+i*18,p,{fs:13})});
      if(mode==='w'){let x=36,yy=y0+h+11;stems.forEach(st=>{const hit=want.includes(st),w=DBW.textWidth(st,12.5)*1.08;if(x+w>W-10){x=36;yy+=18}b+=T(x,yy,st,{fs:12.5,w:hit?700:400,fill:hit?B:M});x+=w+10});h=yy-y0+9}
      if(mode==='m'){const v=dist.find(d=>d[0]===id)[1],p=near.indexOf(id),bw=W-36-54;b+=rect(36,y0+h,Math.max(2,v*bw),10,on?B:M,'none',{rx:2})+T(36+v*bw+6,y0+h+10,v.toFixed(3),{fs:12.5,w:600});if(on)b+=T(W-9,y0+19,['1st','2nd','3rd'][p],{fs:12.5,w:700,a:'end',fill:B});h+=20}
      if(cols){const a=words.indexOf(id),c=near.indexOf(id);h=Math.max(h,32);b+=T(cols[0],y0+19,a<0?'-':String(a+1),{fs:13,a:'middle',w:600})+T(cols[1],y0+19,c<0?'-':String(c+1),{fs:13,a:'middle',w:600})+T(cols[2],y0+19,sum(id)?sum(id).toFixed(4):'-',{fs:13,a:'end',w:700,fill:on?B:M})}
      if(on)say.push(id);s+=rect(1,y0,W-2,h,on?mix(B,12):C,on?B:L,{rx:6,sw:on?2:1})+T(11,y0+19,String(id),{fs:13,w:700,fill:on?B:M})+b;y+=h+5});
    return DBW.svg(W,y,s,'Search for '+q+(mode==='w'?' by words':mode==='m'?' by meaning':' by both, merged')+': messages '+say.join(', '))};
  [['w','sw-six-w','sw-w-seg','refund'],['m','sw-six-m','sw-m-seg','refund'],['h','sw-six-h','sw-h-seg','error E4012']].forEach(([mode,id,seg,q])=>{const draw=()=>{const el=$(id);if(el)el.innerHTML=six(RD.width(el),mode,q)};stat.push(draw);if($(seg))RD.seg($(seg),m=>{q=m;draw()})});
  // 3 entries and their rows
  fig('sw-ginf',W=>{const E=D.entries.filter(e=>['automat','back','day','e4012','e4021','error','money','payment','refund','yes'].includes(e[0])),R=[7,8,9,10,11],rh=28,lw=92,rw=Math.min(118,W*.34),rx=W-rw-1,H=E.length*rh,Y=i=>14+(i+.5)*(H/R.length);let s='',e='';
    E.forEach(([w,rows],i)=>{const y=2+i*rh,on=w==='refund';rows.forEach(r=>{s+=line(1+lw,y+11,rx,Y(R.indexOf(r))-3,on?B:M,on?2.8:1.1)});e+=rect(1,y,lw,22,on?mix(B,22):C,on?B:L,{rx:5,sw:on?2:1})+T(9,y+16,w,{fs:13,w:on?700:400})});
    R.forEach((r,i)=>{const on=r===8||r===10;e+=rect(rx,Y(i)-18,rw,30,on?mix(B,22):C,on?B:L,{rx:6,sw:on?2:1})+T(rx+9,Y(i)+2,'message '+r,{fs:13,w:on?700:400})});return DBW.svg(W,H+4,s+e,'Index entries and the messages they point to: '+E.map(x=>x[0]+' to '+x[1].join(' and ')).join('; '))});
  fig('sw-pagesf',W=>{const mx=D.pages[0],bw=W-72,s=[['whole table, ILIKE',D.pages[0],O],['GIN index',D.pages[1],B]].map(([t,v,c],i)=>T(1,14+i*48,t,{fs:13,w:600})+rect(1,20+i*48,v/mx*bw,16,c,'none',{rx:2})+T(1+v/mx*bw+7,33+i*48,n(v),{fs:13,w:700})).join('');return DBW.svg(W,90,s,'158,069 pages for the whole table, 9,707 through the GIN index')});
  // 4 how many of the six have the word, and the rank that a hit gets
  fig('sw-rankf',W=>{let s='';[['money',1],['error',3]].forEach(([w,k],i)=>{const y=i*74;s+=T(1,y+15,w,{fs:14,w:700});for(let j=0;j<6;j++)s+=rect(1+j*30,y+24,24,24,j<k?B:C,j<k?B:M,{rx:4});s+=T(190,y+41,k+' of 6',{fs:13,w:600})+T(W-2,y+15,'ts_rank of a hit',{fs:12.5,a:'end',fill:M})+T(W-2,y+41,'0.0304',{fs:15,a:'end',w:700,fill:O})});return DBW.svg(W,126,s,'money is in 1 of 6 messages, error in 3 of 6; ts_rank gives each hit 0.0304')});
  // 6 the walk through a small net (lesson17/walk.py)
  fig('sw-walkf',W=>{const K=D.walk,u=(W-60)/6.6,X=p=>30+(p[0]+3.9)*u,Y=p=>26+(2.9-p[1])*u,H=26+4.6*u+20,open=K.steps.map(s=>s[0]);let s='';
    K.links.forEach(l=>{const a=K.points[l[0]],b=K.points[l[1]],on=open.includes(l[0])&&open.includes(l[1])&&Math.abs(open.indexOf(l[0])-open.indexOf(l[1]))===1;s+=line(X(a),Y(a),X(b),Y(b),on?B:M,on?3:1.2)});
    const q=[0,0];s+=line(X(q)-7,Y(q),X(q)+7,Y(q),O,3)+line(X(q),Y(q)-7,X(q),Y(q)+7,O,3)+T(X(q)+12,Y(q)+5,'question',{fs:13,w:700,fill:O});
    Object.entries(K.points).forEach(([k,p])=>{const f=K.found.includes(k),i=open.indexOf(k);s+='<circle cx="'+r1(X(p))+'" cy="'+r1(Y(p))+'" r="12" fill="'+(f?B:C)+'" stroke="'+(k==='H'?O:f?B:M)+'" stroke-width="'+(k==='H'?3:1.6)+'"/>'+T(X(p),Y(p)+4.5,k,{fs:13,w:700,a:'middle',fill:f?C:I})+(i>=0?T(X(p)+(k==='D'?6:k==='F'?-15:0),Y(p)+({D:29,F:17,G:29}[k]||-17),'opened '+(i+1),{fs:12.5,a:k==='D'||k==='F'?'end':'middle',fill:B,w:600}):k==='H'?T(X(p),Y(p)+28,'missed, '+K.distance[k],{fs:12.5,a:'middle',fill:O,w:600}):'')});
    return DBW.svg(W,H,s,'Eight linked vectors around a question. Opened in this order: '+open.join(', ')+'. Found: '+K.found.join(', ')+'. Missed: H, the nearest')});
  // 6 pages against recall
  fig('sw-recf',W=>{const x0=40,H=272,yb=H-44,X=p=>x0+p/7000*(W-x0-14),Y=r=>yb-(r-.6)/.4*(yb-28),P=D.recall;let s='';[.6,.7,.8,.9,1].forEach(v=>{s+=line(x0,Y(v),W-8,Y(v),L)+T(x0-7,Y(v)+4,v.toFixed(1),{a:'end',fs:12.5,fill:M})});[0,2000,4000,6000].forEach(v=>{s+=T(X(v),yb+18,n(v),{a:'middle',fs:12.5,fill:M})});
    s+=T(W-8,yb+36,'pages for one search',{a:'end',fs:12.5,fill:M})+T(1,10,'ANN recall@10',{fs:12.5,fill:M})+'<polyline points="'+P.map(q=>r1(X(q[1]))+','+r1(Y(q[2]))).join(' ')+'" fill="none" stroke="'+B+'" stroke-width="2.4"/>';
    P.forEach(q=>{const d=q[0]===40;s+='<circle cx="'+r1(X(q[1]))+'" cy="'+r1(Y(q[2]))+'" r="'+(d?6:4.5)+'" fill="'+(d?O:B)+'"/>'+T(X(q[1])+(q[0]===400?0:9),Y(q[2])+18,q[0]+(d?', the default':''),{fs:13,w:700,a:q[0]===400?'middle':'start',fill:d?O:I})});return DBW.svg(W,H-4,s,'Pages and recall for five lengths of the candidate list: '+P.map(q=>q[0]+': '+n(q[1])+' pages, '+q[2]).join('; '))});
  // 7 the filter: the 1,000 nearest passages as squares, 40 in a row
  const grid=(W,i)=>{const c=(W-2)/40,g=c>8?1.5:1,E=new Set(D.emma),y0=4;let s='';
    for(let k=1;k<=1000;k++){const x=1+((k-1)%40)*c,y=y0+Math.floor((k-1)/40)*c,e=E.has(k),seen=i<3?k<=40:i===3?k<=972:e;let f=seen?(i===0?mix(B,45):i===4?S:mix(O,45)):S;if(e)f=i>=3?B:I;s+=rect(x+g/2,y+g/2,c-g,c-g,f,'none',{rx:1})}
    const h=y0+25*c,p=257,px=1+((p-1)%40)*c,py=y0+Math.floor((p-1)/40)*c;if(i<3)s+=rect(0.5,y0-1.5,W-1,c+2.5,'none',i===0?B:O,{sw:2,rx:2});
    if(i===2)s+='<circle cx="'+r1(px+c/2)+'" cy="'+r1(py+c/2)+'" r="'+r1(c*1.1)+'" fill="none" stroke="'+B+'" stroke-width="2.6"/>'+(()=>{const w=DBW.textWidth("number 257, Emma's nearest",13)*1.08+14,x=Math.min(W-w-1,px+c*2.4),y=x<px+c*2.4?py-c-26:py-6;return rect(x,y,w,21,C,B,{rx:4})+T(x+7,y+15,"number 257, Emma's nearest",{fs:13,w:700})})();
    const note=[['looked at: 40',B],["Emma's among them: 0, thrown away: 40",O],['answer: 0 rows, after 1,259 pages',O],['looked at: 909, thrown away: 899, kept: 10',B],["read: only Emma's 1,000 rows, 987 pages",B]][i];s+=T(1,h+22,note[0],{fs:14,w:700,fill:note[1]});return DBW.svg(W,h+32,s,note[0])};
  {const el=$('sw-filtf');if(el){const a=RD.anim({card:'sw-f-card',ctl:'sw-f-ctl',n:5,list:'sx-filter',label:'Step',ms:4600,draw:i=>{el.innerHTML=grid(RD.width(el),i)}});RD.onResize(()=>a.redraw())}}
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
  // the lesson's own section menu (21_js_rd_common.js marks the Advanced one, #rd-nav)
  const nav=$('sw-nav');if(nav&&'IntersectionObserver' in window){const map={};nav.querySelectorAll('a').forEach(a=>map[a.getAttribute('href').slice(1)]=a);const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){Object.values(map).forEach(a=>a.classList.remove('cur'));const a=map[en.target.id];a.classList.add('cur');nav.scrollLeft=Math.max(0,a.offsetLeft-40)}}),{rootMargin:'-45% 0px -50% 0px'});Object.keys(map).forEach(id=>{const e=$(id);if(e)io.observe(e)})}
})();
