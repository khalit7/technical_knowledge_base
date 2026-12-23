// The figures of lesson 6, 2D, from 50_js_fq_data.js (FQL, measured) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.FQL)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.FQL,n=DBW.num,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('fq-strip').innerHTML=DBW.strip({lesson:6});$('fq-place').textContent=DBW.place(6);
  const COL={list:B,one:B,last:O,day:'var(--c4)',export:'var(--c5)',month:'var(--good)'},SHORT={list:'start screen, list',one:'start screen',last:'last message',day:'daily report',export:'newest messages',month:'export of a month'};
  const stat=[],rect=(x,y,w,h,f,s,o)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+((o&&o.rx)||0)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+((o&&o.sw)||1)+'"/>';
  const fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // horizontal bars with the name above each: rows [name, value, text, colour]
  const bars=(W,R,aria,y0)=>{const mx=Math.max(...R.map(r=>r[1])),tw=Math.max(...R.map(r=>DBW.textWidth(r[2],13)))+10;let s='',y=y0||2;R.forEach(r=>{s+=T(1,y+13,r[0],{fs:13})+rect(1,y+19,W-2-tw,15,S,'none',{rx:3})+rect(1,y+19,r[1]?Math.max(2,r[1]/mx*(W-2-tw)):0,15,r[3],'none',{rx:3})+T(W-1,y+31,r[2],{fs:13,a:'end',w:700});y+=44});return y0===undefined?DBW.svg(W,y-4,s,aria):[s,y]};
  // 1 by one call, by the total
  let mode='mean';const ms=x=>x>=10?n(Math.round(x)):x>=.05?x.toFixed(2):x.toFixed(3);
  const list=()=>{const el=$('fq-bars');if(!el)return;const k=mode==='mean'?'mean ms':'total ms',R=[...D.before].sort((a,b)=>b[k]-a[k]).map(r=>[SHORT[r.key],r[k],ms(r[k])+' ms',COL[r.key]]);el.innerHTML=bars(RD.width(el),R,(mode==='mean'?'Time of one call: ':'Total time in the hour: ')+R.map(r=>r[0]+' '+r[2]).join(', '))};
  stat.push(list);if($('fq-bars-seg'))RD.seg($('fq-bars-seg'),m=>{mode=m;list()});
  // 2 the entries of user 778: all fetched, or the last 20
  fig('fq-order',W=>{const N=10099,strip=(y,t,sub,from,p)=>T(1,y+13,t,{fs:13,w:700})+T(1,y+31,sub,{fs:12.5,fill:M})+rect(1,y+40,W-2,24,S,L,{rx:3})+rect(1+(W-2)*from/N,y+40,Math.max(3,(W-2)*(N-from)/N),24,B,'none',{rx:from?1:3})+T(W-1,y+82,p,{fs:13,a:'end',w:700});
    return DBW.svg(W,186,strip(0,'index on (user_id)','not in order of time: fetch all 10,099, sort, keep 20',0,'5,792 pages')+strip(98,'index on (user_id, started_at)','oldest left, latest right: fetch the last 20',N-20,'13 pages'),'With the index on user_id all 10,099 rows are fetched, 5,792 pages; with user_id and started_at only the last 20, 13 pages')});
  // 4, 9 the pages of the hour, one stacked bar per state
  const hour=(W,ST)=>{const mx=D.states[0].pages,bw=W-2;let s='',y=2;const seen=[];ST.forEach(q=>{s+=T(1,y+13,q.nm,{fs:13,w:600})+T(W-1,y+13,n(q.pages),{fs:13,a:'end',w:700});let x=1;['list','one','last','day','export','month'].forEach(k=>{const v=q.by[k];if(!v)return;const w=v/mx*bw;s+=rect(x,y+19,Math.max(.6,w),18,COL[k]);x+=w;const nm=k==='one'?'list':k;if(!seen.includes(nm))seen.push(nm)});y+=48});
    let x=1;y+=4;seen.forEach(k=>{const w=DBW.textWidth(SHORT[k],12.5)+26;if(x+w>W&&x>1){x=1;y+=20}s+=rect(x,y,12,12,COL[k],'none',{rx:2})+T(x+17,y+10.5,SHORT[k],{fs:12.5});x+=w});return DBW.svg(W,y+18,s,'Pages of the hour: '+ST.map(q=>q.nm+' '+n(q.pages)).join(', '))};
  fig('fq-hour1',W=>hour(W,D.states.slice(0,2)));fig('fq-hour',W=>hour(W,D.states.slice(0,5)));
  // 5 round trips on one axis, 1 ms each
  fig('fq-trips',W=>{const N=21,u=(W-4)/N;let s=T(1,13,'one query per chat: 21 round trips',{fs:13,w:700});for(let i=0;i<N;i++)s+=rect(2+i*u,22,u-1.5,26,i?O:B,'none',{rx:2});s+=T(1,66,'first the list, then 20 times one message',{fs:12.5,fill:M})+T(1,96,'one statement: 1 round trip',{fs:13,w:700})+rect(2,105,u-1.5,26,B,'none',{rx:2})+T(u+9,123,'done after 1 ms',{fs:13});
    s+=rect(2,146,W-4,1,M);[0,5,10,15,20].forEach(t=>{s+=rect(2+t*u,146,1,5,M)+T(Math.max(6,2+t*u),165,t+(t===20?' ms':''),{fs:12.5,a:'middle',fill:M})});return DBW.svg(W,172,s,'21 round trips take 21 ms one after the other, one takes 1 ms')});
  // 6 where one day lies in the table
  fig('fq-day',W=>{const N=158069,[a,k]=D.daypages,x=1+a/N*(W-2),w=Math.max(3,k/N*(W-2)),st=(y,t,p,f)=>T(1,y+13,t,{fs:13,w:700})+rect(1,y+21,W-2,24,f?B:S,f?'none':L,{rx:3})+(f?'':rect(x,y+21,w,24,B))+T(W-1,y+63,p,{fs:13,a:'end',w:700});
    return DBW.svg(W,150,st(0,'sent_at::date = ... : all pages',n(N)+' pages',1)+st(80,'the range: one small piece','187 pages, with those of the index',0),'The filter reads all 158,069 pages; the range reads a piece of '+k+' neighbouring pages and some pages of the index')});
  // 7 what each screen reads of the 25,000 entries
  if($('fq-off')){const SC=[1,2,10,500],N=25000,draw=i=>{const el=$('fq-off'),W=RD.width(el),s=SC[i],w=W-2,e=D.export[s],mix='color-mix(in srgb,'+O+' 38%,var(--card))',row=(y,t,skip,p)=>{const a=skip?50*(s-1)/N*w:0;return T(1,y+13,t,{fs:13,w:700})+rect(1,y+21,w,26,S,L,{rx:3})+(skip?rect(1,y+21,a,26,mix):'')+rect(Math.min(1+50*(s-1)/N*w,W-4),y+21,Math.max(3,50/N*w),26,B)+T(W-1,y+65,p,{fs:13,a:'end',w:700})};
      el.innerHTML='<p class="small" style="margin:0 0 6px"><b>Screen '+s+'</b></p>'+DBW.svg(W,160,row(0,'OFFSET '+n(50*(s-1)),true,n(50*s)+' rows read, '+n(e[0])+' pages')+row(84,'keyset',false,'50 rows read, '+n(e[1])+' pages'),'Screen '+s+': OFFSET reads '+n(50*s)+' rows and '+e[0]+' pages, keyset 50 rows and '+e[1]+' pages')};
    const a=RD.anim({card:'fq-off-card',ctl:'fq-off-ctl',n:4,list:'sx-off',label:'Screen',ms:3800,draw});RD.onResize(()=>a.redraw())}
  // 8 both tables cut into two parts by the chat's id (a made-up example)
  fig('fq-parts',W=>{const c=Math.min(34,(W-2)/8-4),g=4,sq=(x,y,k,o)=>rect(x,y,c,26,'color-mix(in srgb,'+(k%2?B:O)+' 24%,var(--card))',k%2?B:O,{rx:4})+(o?'':'')+T(x+c/2,y+18,k,{fs:13,a:'middle',w:700}),row=(x,y,L)=>L.map((k,i)=>sq(x+i*(c+g),y,k)).join('');
    const M8=[3,8,1,6,3,2,5,4],h=(W-10)/2,cw=Math.min(c,(h-16)/4-4),mini=(x,y,L,col)=>L.map((k,i)=>rect(x+i*(cw+4),y,cw,24,'color-mix(in srgb,'+col+' 24%,var(--card))',col,{rx:4})+T(x+i*(cw+4)+cw/2,y+17,k,{fs:13,a:'middle',w:700})).join('');
    const box=(x,col,t1,t2,a,b,m,n2)=>rect(x,152,h,172,C,col,{rx:8,sw:1.5})+T(x+8,172,t1,{fs:13,w:700})+T(x+8,190,t2,{fs:12.5,fill:M})+T(x+8,214,a,{fs:12.5})+mini(x+8,221,b,col)+T(x+8,268,m,{fs:12.5})+mini(x+8,275,n2,col);
    return DBW.svg(W,326,T(1,13,'the chats',{fs:13,w:700})+row(1,21,[1,2,3,4,5,6,7,8])+T(1,71,'the messages, each with its chat',{fs:13,w:700})+row(1,79,M8)+T(1,136,'odd id: part 1, even id: part 2',{fs:12.5,fill:M})
      +box(1,B,'Part 1','joined now','dict in memory',[1,3,5,7],'messages: done',M8.filter(k=>k%2))+box(h+9,O,'Part 2','joined afterwards','chats in a file',[2,4,6,8],'messages in a file',M8.filter(k=>!(k%2))),'Eight chats and eight messages are cut into two parts by the chat id. Odd ids are joined at once with the dict in memory; even ids, chats and messages, wait in files and are joined afterwards.')});
  // 8 the spill
  fig('fq-spillf',W=>{const [a,y]=bars(W,[['work_mem 4 MB',12302,'12,302 pages',O],['work_mem 32 MB',0,'0 pages',O]],'',26),[b,z]=bars(W,[['work_mem 4 MB',245,'245 ms',B],['work_mem 32 MB',151,'151 ms',B]],'',y+32);return DBW.svg(W,z-4,T(1,14,'Temporary pages written',{fs:13,w:700})+a+T(1,y+20,'Time',{fs:13,w:700})+b,'With 4 MB 12,302 temporary pages and 245 ms, with 32 MB none and 151 ms')});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
  // the lesson's own section menu (21_js_rd_common.js marks the Advanced one, #rd-nav)
  const nav=$('fq-nav');if(nav&&'IntersectionObserver' in window){const map={};nav.querySelectorAll('a').forEach(a=>map[a.getAttribute('href').slice(1)]=a);const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){Object.values(map).forEach(a=>a.classList.remove('cur'));const a=map[en.target.id];a.classList.add('cur');nav.scrollLeft=Math.max(0,a.offsetLeft-40)}}),{rootMargin:'-45% 0px -50% 0px'});Object.keys(map).forEach(id=>{const e=$(id);if(e)io.observe(e)})}
})();
