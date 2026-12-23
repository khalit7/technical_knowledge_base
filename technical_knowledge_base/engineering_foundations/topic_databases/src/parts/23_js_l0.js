// ---- lesson 0: the figures of the Reading tab. Tables, timeline and pages are the world's drawings (DBW); data in 22_js_l0_data.js ----
(function(){
const G=window.L0D,D=window.DBW,el=id=>document.getElementById(id),W=e=>RD.width(e),t=D.text,num=D.num;
const rect=(x,y,w,h,c,o)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" rx="7" fill="'+c+'"'+(o||'')+'/>';
const arrow=(x1,y1,x2,y2,c)=>{const a=Math.atan2(y2-y1,x2-x1),p=d=>(x2-9*Math.cos(a+d))+','+(y2-9*Math.sin(a+d));return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="1.8"/><polygon points="'+x2+','+y2+' '+p(.45)+' '+p(-.45)+'" fill="'+c+'"/>'};
const table=(id,k)=>{const e=el(id);D.draw(e,'table',Object.assign({},G.fig[k],{width:W(e)}))};

// 3. the file on the disk while it is written, and the kill. The program's memory above, the file below, both as long as the number of bytes they hold
const KILL=[['On disk: 10,000 messages. In memory: the same, and one new.',1,1,0],['Opened for writing: the file is empty.',1,0,0],['Half of the text has arrived in the file.',1,.5,0],['Killed: the memory is gone, half a file stays.',0,.5,1],['Reading it again fails: JSONDecodeError.',0,.5,1]];
function kill(i){const e=el('l0-kf'),w=Math.min(560,W(e)),L=w-4,[say,mem,disk,dead]=KILL[i],h=46,full=G.kill.full,bytes=disk===1?full:disk===0?0:G.kill.half;let g='';
  g+=t(2,16,'In the memory of the program',{fs:13,w:700})+rect(2,24,L,h,'none',' stroke="var(--dim)" stroke-dasharray="4 4"')+(mem?rect(2,24,L,h,'var(--c4)',' fill-opacity=".3" stroke="var(--c4)"')+t(14,52,'10,001 messages, "Thank you!" is the last',{fs:13}):t(14,52,'nothing: the program is dead',{fs:13,fill:'var(--mute)'}));
  g+=t(2,106,'chats.json on the disk',{fs:13,w:700})+rect(2,114,L,h,'none',' stroke="var(--dim)" stroke-dasharray="4 4"');
  if(bytes)g+=rect(2,114,L*bytes/full,h,dead?'var(--bad)':'var(--c1)',' fill-opacity=".3" stroke="'+(dead?'var(--bad)':'var(--c1)')+'"');
  const label=i===0?'10,000 messages':i===1?'empty':i===2?'being written':num(G.kill.left)+' messages';g+=t(14,142,label,{fs:13,w:600});
  g+=t(2,180,num(bytes)+' bytes'+(disk===.5?' of the '+num(full)+' before':''),{fs:13});
  if(i===4)g+=t(2,202,'json.load: JSONDecodeError',{fs:13,w:700,fill:'var(--bad)'});
  e.innerHTML=D.svg(w,212,g,say);el('l0-kn').textContent=say}

// 4. two requests and one file
const LOST=[{step:1,session:'a',sql:'read chats.json',status:'has a list of 8 messages'},{step:2,session:'b',sql:'read chats.json',status:'has a list of 8 messages'},{step:3,session:'a',sql:'add "Thank you!", write all',status:'success'},{step:4,session:'b',sql:'add "Thank you!", write all',status:'success'}];
const FILE=['The file: 8 messages.','The file: 8 messages.',"The file: 9 messages. The ninth is Emma's.","The file: 9 messages. The ninth is Karim's; Emma's is gone."];
function lost(i){const e=el('l0-wf');D.draw(e,'timeline',{steps:LOST,names:{a:"Emma's request",b:"Karim's request"},upTo:i+1,lit:i+1,width:W(e),label:'Two requests read the file, then both write it'});el('l0-wn').textContent=FILE[i]}

// 6. who opens the files
function arch(){const e=el('l0-af'),w=Math.min(560,W(e)),n=3,g0=10,bw=(w-4-g0*(n-1))/n,x=i=>2+i*(bw+g0),mid=i=>x(i)+bw/2,box=(X,Y,B,H,c,a,b)=>rect(X,Y,B,H,c,' fill-opacity=".16" stroke="'+c+'" stroke-width="1.5"')+t(X+B/2,Y+(b?20:H/2+5),a,{a:'middle',fs:13,w:600})+(b?t(X+B/2,Y+37,b,{a:'middle',fs:12}):'');
  const three=(y)=>[0,1,2].map(i=>box(x(i),y,bw,34,'var(--c4)',bw<130?'program':'your program')).join('');let g=t(2,15,'A file',{fs:13,w:700})+three(24);
  for(let i=0;i<3;i++)g+=arrow(mid(i),60,w/2+(i-1)*36,88,'var(--mute)');g+=box(w*.22,90,w*.56,34,'var(--c1)','chats.json');
  g+=t(2,160,'A database',{fs:13,w:700})+three(169);for(let i=0;i<3;i++)g+=arrow(mid(i),205,w/2+(i-1)*36,233,'var(--mute)');
  g+=box(w*.12,235,w*.76,46,'var(--c2)','the database server','finds, protects, takes turns')+arrow(w/2,283,w/2,309,'var(--mute)')+box(w*.22,311,w*.56,34,'var(--c1)','its files on the disk');
  e.innerHTML=D.svg(w,349,g,'With a file, three programs open it themselves. With a database, they send requests to the server, and only the server opens the files.')}

const still=()=>{table('l0-sf','scan');arch();table('l0-t1','users');table('l0-t2','chats');table('l0-t3','messages');const c=el('l0-cf');D.draw(c,'timeline',Object.assign({},G.credits,{width:W(c)}));const p=el('l0-pf');D.draw(p,'pages',{total:G.pages.total,read:G.pages.read,width:Math.min(560,W(p)),label:'messages: 10 million rows'})};
still();RD.onRender(still);
const k=RD.anim({card:'l0-kc',ctl:'l0-kk',n:5,ms:4600,label:'Step of the crash',list:'sx-l0-k',draw:kill}),l=RD.anim({card:'l0-wc',ctl:'l0-wk',n:4,ms:4600,label:'Step of the two requests',list:'sx-l0-w',draw:lost});
RD.onResize(()=>{still();k.redraw();l.redraw()});

// 8. the live boxes: PostgreSQL's recorded answer first, SQLite in the page at Run
[['l0-q1','one'],['l0-q2','count']].forEach(([id,key])=>{const e=el(id),pg=G.box[key];D.sqlBox(e,{sql:pg[0].sql+';',pg});
  e.querySelector('.res').innerHTML='<div class="eng">PostgreSQL 18.7, recorded</div>'+D.table({columns:pg[0].cols,rows:pg[0].rows,width:W(e)-30})});

// a part in the strip opens its card on the course map, from any tab
el('l0-strip').addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();
  const to=el(a.getAttribute('href').slice(1)),b=document.querySelector('#tabs button[data-t="t-read"]');if(b.getAttribute('aria-selected')!=='true')b.click();to.scrollIntoView({block:'start'})});
})();
