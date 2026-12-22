// ---- Reading tab, lesson 12: the figures. Schematic ones (fl, rt, sc, dr, lo) need no run; top, cs and as draw window.L12, written by code/fl_numbers.py ----
(function(){
const $=id=>document.getElementById(id),D=window.L12||{},T=RD.t,W=el=>Math.min(660,RD.width(el));
const box=(x,y,w,h,f,s,o)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" rx="'+((o&&o.r)||6)+'" fill="'+f+'" stroke="'+(s||'none')+'"'+((o&&o.d)?' stroke-dasharray="4 3"':'')+((o&&o.op)?' opacity="'+o.op+'"':'')+((o&&o.c)?' class="'+o.c+'"':'')+'/>';
const line=(a,b,c,d,s,w)=>'<path d="M'+a+' '+b+'L'+c+' '+d+'" stroke="'+(s||'var(--mute)')+'" stroke-width="'+(w||1.5)+'" fill="none"/>';
const put=(id,f)=>{const el=$('l12-'+id+'-fig');if(!el)return;const g=()=>{el.innerHTML=f(W(el))};RD.onRender(g);RD.onResize(g);g()};
const wait=w=>RD.svg(w,60,T(w/2,34,'waiting for its run',{a:'middle',fill:'var(--bad)'}),'no data yet');
const steps=(id,n,f,caps,list,ms)=>{const el=$('l12-'+id+'-fig');if(!el)return;const A=RD.anim({card:'l12-'+id+'-card',ctl:'l12-'+id+'-ctl',n,ms:ms||4200,label:'Step',list,draw:i=>{el.innerHTML=f(i,W(el));$('l12-'+id+'-cap').innerHTML=caps[i]}});RD.onResize(()=>A.redraw())};
const time=v=>v>=1000?(v/1000).toFixed(1)+' s':Math.round(v)+' ms';
// top: first-token time under each rule
put('top',w=>{if(!D.top)return wait(w);const N={rr:'In turn',busy:'Fewest in flight',cache:'Longest cached start',score:'Cache and load'},mx=Math.max(...Object.values(D.top).map(v=>v[1])),x0=138,bw=w-x0-58;let s='',y=8;
  Object.keys(N).forEach(k=>{const v=D.top[k];s+=T(0,y+21,N[k],{fs:w<420?11:12.5})+box(x0,y,bw*v[0]/mx,13,'var(--c1)',0,{r:2})+T(x0+bw*v[0]/mx+5,y+11,time(v[0]),{fs:11})+box(x0,y+16,bw*v[1]/mx,13,'var(--c2)',0,{r:2})+T(x0+bw*v[1]/mx+5,y+27,time(v[1]),{fs:11});y+=44});
  return RD.svg(w,y+18,s+T(w<420?0:x0,y+10,'typical (p50)',{fill:'var(--c1)',fs:11.5})+T((w<420?0:x0)+88,y+10,'slowest 1 in 100 (p99)',{fill:'var(--c2)',fs:11.5}),'time to first token under four routing rules')});
// a router and two replicas
function fleet(w,o){const rw=(w-20)/2,y=112;let s=box(w/2-60,8,120,34,'var(--acc2)','var(--acc)')+T(w/2,29,'router',{a:'middle',w:600});
  [0,1].forEach(i=>{const x=i*(rw+20),r=o.r[i];s+=line(w/2,42,x+rw/2,y,r.link===0?'var(--line)':'var(--acc)',r.link===0?1:2);
    s+=box(x,y,rw,118,r.dead?'var(--soft)':'var(--card)',r.dead?'var(--bad)':'var(--line)',{d:r.dead})+T(x+10,y+20,r.name,{w:600,fs:12.5})+T(x+rw-8,y+20,r.st||'',{a:'end',fs:11.5,fill:r.dead?'var(--bad)':'var(--mute)'});
    r.a.forEach((v,j)=>{const m=rw-20;s+=box(x+10,y+32+j*20,m,12,'var(--soft)',0,{r:3})+box(x+10,y+32+j*20,m*v,12,r.dead||r.cut?'var(--bad)':'var(--good)',0,{r:3,op:r.dead?.45:1})})});
  return s+(o.note?T(w/2,100,o.note,{a:'middle',fs:12,fill:'var(--mute)'}):'')}
steps('fl',4,(i,w)=>{const S=[
  {r:[{name:'Replica 1',a:[.3,.5,.2]},{name:'Replica 2',a:[.4,.6,.1]}]},
  {r:[{name:'Replica 1',a:[.4,.6,.3]},{name:'Replica 2',st:'dead',dead:1,link:0,a:[.5,.7,.2]}],note:'three streams end'},
  {r:[{name:'Replica 1',a:[.5,.7,.4]},{name:'Replica 2',st:'dead',dead:1,link:0,a:[.5,.7,.2]}],note:'two failed checks: out'},
  {r:[{name:'Replica 1',a:[.6,.8,.5,.1]},{name:'Replica 2',st:'dead',dead:1,link:0,a:[.5,.7,.2]}],note:'new requests: replica 1'}][i];
  return RD.svg(w,236,fleet(w,S),'a router and two replicas, one of which dies')},
 ['<b>Two replicas, three answers each.</b> Green bars: how much of each answer is written.','<b>Replica 2 dies.</b> Its cache is gone, and with it the state of three answers. Their users see half a text.','<b>The router notices</b>, by a refused connection or two failed health checks, and stops choosing it.','<b>New requests go to replica 1.</b> A request whose first token had not been sent is sent again there; the three cut answers are not.']);
// rt: the hand case
steps('rt',5,(i,w)=>{const cache=i>=3,k=[1,2,3,1,3][i],ev=[['A1',0,1000],['B1',1,1000],['C1',0,1000],...(cache?[['A2',0,100],['B2',1,100],['C2',0,100]]:[['A2',1,1300],['B2',0,1300],['C2',1,1300]])],n=[3,4,6][k-1];
  const col={A:'var(--c1)',B:'var(--c2)',C:'var(--c4)'},x0=70,sc=(w-x0-6)/3700,use=[0,0];let s='',tot=0;
  s+=T(0,16,cache?'Following the cache':'In turn',{w:600,fs:13.5});
  [0,1].forEach(r=>{s+=T(0,58+r*56,'Replica '+(r+1),{fs:12.5})+box(x0,38+r*56,3700*sc,32,'var(--soft)',0,{r:4})});
  ev.slice(0,n).forEach((e,j)=>{const bw=e[2]*sc,x=x0+use[e[1]]*sc,y=38+e[1]*56;s+=box(x,y,Math.max(3,bw-1.5),32,col[e[0][0]],0,{r:3,op:j>=3?1:.55,c:j>=3?'rd-new':''});if(bw>24)s+='<text x="'+(x+bw/2)+'" y="'+(y+21)+'" text-anchor="middle" font-size="12" fill="var(--card)" font-weight="600">'+e[0]+'</text>';else s+=T(x+bw/2,y-4,e[0],{a:'middle',fs:10.5});use[e[1]]+=e[2];tot+=e[2]});
  return RD.svg(w,172,s+T(0,160,'Prompt tokens read so far: '+tot.toLocaleString('en-GB'),{fs:14,w:600}),'prompt tokens read by two replicas')},
 ['First messages: nothing is cached anywhere.','A2 lands where nobody has read A.','Every second message is read in full: 6,900 tokens.','The same three first messages.','Second messages go home: only the new tokens are read. 3,300 tokens.'],'l12-rt-list');
// sc: pile-up, longest match against score (every request 1,000 shared + 1,000 own; nobody finishes)
put('sc',w=>{const N=30,go=rule=>{const n=[0,0],has=[0,0],h=[];for(let i=0;i<N;i++){const c=[0,1].map(r=>rule?2000-1000*has[r]+100*n[r]:-1000*has[r]+n[r]*.001);const r=c[1]<c[0]?1:0;n[r]++;has[r]=1;h.push(r)}return h};
  const pw=(w-24)/2;let s='';[['Longest match only',go(0),0],['Score, w = 100',go(1),pw+24]].forEach(([t,h,x])=>{s+=T(x,14,t,{w:600,fs:12.5});const c=[0,0],cw=(pw-10)/2;h.forEach((r,i)=>{const k=c[r]++;s+=box(x+r*(cw+10)+(k%5)*(cw/5),180-Math.floor(k/5)*22,cw/5-2,19,r?'var(--c2)':'var(--c1)',0,{r:3})+'<text x="'+(x+r*(cw+10)+(k%5)*(cw/5)+cw/10-1)+'" y="'+(194-Math.floor(k/5)*22)+'" text-anchor="middle" font-size="9.5" fill="var(--card)">'+(i+1)+'</text>'});
    [0,1].forEach(r=>{s+=T(x+r*(cw+10),216,'Replica '+(r+1),{fs:11.5})+T(x+r*(cw+10),232,c[r]+' users',{fs:11.5,fill:'var(--mute)'})})});
  return RD.svg(w,240,s,'thirty users placed by two rules')});
// cs: cold start phases
put('cs',w=>{if(!D.cold)return wait(w);const P=[['start the program','var(--mute)'],['load the weights','var(--c1)'],['compile, capture, reserve','var(--c2)'],['open the door, first token','var(--good)']],mx=Math.max(...D.cold.map(r=>r[1]+r[2]+r[3]+r[4]));let s='',y=4;
  D.cold.forEach(r=>{const t=r[1]+r[2]+r[3]+r[4];s+=T(0,y+12,r[0],{fs:12.5});let x=0;for(let i=0;i<4;i++){const b=(w-52)*r[i+1]/mx;s+=box(x,y+18,b,20,P[i][1],0,{r:1});x+=b}s+=T(x+6,y+33,t.toFixed(0)+' s',{fs:12,w:600});y+=52});
  P.forEach((p,i)=>{s+=box((i%2)*w/2,y+6+(i>>1)*18,10,10,p[1],0,{r:2})+T((i%2)*w/2+15,y+15+(i>>1)*18,p[0],{fs:11.5})});return RD.svg(w,y+46,s,'cold start phases')});
// as: the ramp
put('as',w=>{if(!D.ramp)return wait(w);const X=t=>40+(w-48)*t/215;let s='',y=0;['waiting','running'].forEach(k=>{const g=D.ramp[k].g.filter(r=>r[1]!=null&&r[0]<=215),mx=Math.max(260,...g.map(r=>r[1]+r[2])),Y=v=>y+150-120*v/mx,pl=j=>'M'+g.map(r=>X(r[0]).toFixed(1)+' '+Y(r[j]).toFixed(1)).join('L');
  s+=T(0,y+14,k==='waiting'?'Second replica asked for at 5 waiting':'Second replica asked for at 64 running',{w:600,fs:12.5})+line(40,y+150,w-8,y+150,'var(--line)')+T(34,y+154,'0',{a:'end',fs:11})+T(34,Y(256)+4,'256',{a:'end',fs:11})+'<path d="M40 '+Y(256)+'H'+(w-8)+'" stroke="var(--line)" stroke-dasharray="3 3"/>';
  s+='<path d="'+pl(1)+'" stroke="var(--c1)" stroke-width="2" fill="none"/><path d="'+pl(2)+'" stroke="var(--bad)" stroke-width="2" fill="none"/>';
  const e=D.ramp[k].ev;[['asked',e.asked],['ready',e.healthy]].forEach(([n,t])=>{if(t!=null)s+='<path d="M'+X(t)+' '+(y+26)+'V'+(y+150)+'" stroke="var(--good)" stroke-width="1.5"/>'+T(X(t)-3,y+34,n,{a:'end',fs:11,fill:'var(--good)'})});y+=180});
  return RD.svg(w,y+18,s+T(40,y+6,'running',{fill:'var(--c1)',fs:12})+T(100,y+6,'waiting',{fill:'var(--bad)',fs:12})+T(w-8,y+6,'seconds, 0 to 215',{a:'end',fs:11.5,fill:'var(--mute)'}),'requests running and waiting during a climb in load')});
// dr: draining
steps('dr',5,(i,w)=>{const O=(o)=>RD.svg(w,236,fleet(w,o),'an old and a new replica');return O([
  {r:[{name:'Old',a:[.3,.5,.2,.6]},{name:'New',st:'starting',link:0,a:[]}],note:'both exist for a while'},
  {r:[{name:'Old',st:'draining',link:0,a:[.5,.7,.4,.8]},{name:'New',st:'ready',a:[.1]}],note:'new requests: new replica'},
  {r:[{name:'Old',st:'draining',link:0,a:[.9,1,.8,1]},{name:'New',a:[.4,.2]}],note:'the last two finish'},
  {r:[{name:'Old',st:'empty: stopped',link:0,a:[]},{name:'New',a:[.7,.5,.2]}],note:'no answer was cut'},
  {r:[{name:'Next old one',a:[.3,.5]},{name:'New',a:[.8,.6,.3]}],note:'the same again'}][i])},
 ['Start the new one first.','Out of the router\'s choices, still writing.','Every stream runs to its end.','Empty, then stopped.','One replica at a time.'],'l12-dr-list');
// lo: one table, small pairs
put('lo',w=>{const c=['var(--c1)','var(--c2)','var(--c1)','var(--c4)'],n=['ann','bo','ann','cy'];const bx=w*.30,bw=w*.28,ax=w*.68;let s=box(bx,34,bw,176,'var(--acc2)','var(--acc)')+T(bx+bw/2,82,'W, read once',{a:'middle',fs:14,w:700})+T(bx+bw/2,22,'the base, 15.2 GB',{a:'middle',fs:11.5,fill:'var(--mute)'})+T(ax+w*.11,22,'20.2 MB each',{a:'middle',fs:11.5,fill:'var(--mute)'});
  c.forEach((k,i)=>{const y=40+i*44,px=w*.95;s+=box(0,y,w*.2,28,'var(--card)',k)+T(w*.1,y+18,'x, for '+n[i],{a:'middle',fs:12})+line(w*.2,y+8,bx,y+8,k)+line(bx+bw,y+8,px-9,y+8,k)
    +'<path d="M'+w*.2+' '+(y+22)+'H'+ax+'" stroke="'+k+'" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>'+box(ax,y+17,w*.09,10,k,0,{r:2})+T(ax+w*.045,y+38,'A',{a:'middle',fs:10.5})+line(ax+w*.09,y+22,ax+w*.12,y+22,k)+box(ax+w*.12,y+13,9,18,k,0,{r:2})+T(ax+w*.12+5,y+42,'B',{a:'middle',fs:10.5})+'<path d="M'+(ax+w*.12+9)+' '+(y+22)+'H'+px+'V'+(y+16)+'" stroke="'+k+'" stroke-width="1.5" fill="none"/><circle cx="'+px+'" cy="'+(y+8)+'" r="8" fill="var(--card)" stroke="'+k+'"/>'+T(px,y+12,'+',{a:'middle',fs:13})});
  return RD.svg(w,222,s,'four requests share one base table, each with its own adapter')});
// wa: the bill
put('wa',w=>{const mx=D.bill[2][1];let s='',y=4;D.bill.forEach(b=>{s+=T(0,y+12,b[0],{fs:12.5})+box(0,y+18,(w-60)*b[1]/mx,20,'var(--c5)',0,{r:3})+T((w-60)*b[1]/mx+6,y+33,'$'+b[1].toFixed(2),{fs:12.5,w:600});y+=52});return RD.svg(w,y,s,'dollars per million answer tokens at three loads')});
})();
