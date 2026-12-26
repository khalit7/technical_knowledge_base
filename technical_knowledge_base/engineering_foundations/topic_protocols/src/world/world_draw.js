// ---- NTW: the shared drawings of the protocols course (src/world/README.md). No libraries, no data. ----
// Every function returns a string of HTML or SVG; NTW.draw(el, kind, o) draws at the element's measured width.
// Only the page template's CSS variables are used. Parts are --c1 to --c6 and --mute and always carry their number.
// Colours of a message: name --c5, connection --c1, key and encryption --c4, question and answer --c3, login --c6, lost or refused --bad, sent again --c2.
// strip and courseMap follow the PyTorch course's PTW.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),r1=x=>Math.round(x*10)/10,num=n=>Number(n).toLocaleString('en-US');
/*COURSE*/
const COURSE={parts:[
 {"n": 1, "name": "From one computer to another", "question": "How does a question reach a computer on the other side of the world, and the whole answer come back?", "after": "follow a question packet by packet, say why a fast line can be slow, and tell a refused, silent and broken connection apart", "lessons": [0, 1, 2, 3, 4, 5]},
 {"n": 2, "name": "Keep it private", "question": "How can two computers that never met talk so that nobody else can read it?", "after": "say what a listener sees, and read a certificate error", "lessons": [6, 7]},
 {"n": 3, "name": "Ask and answer", "question": "How does one program ask another for something?", "after": "read and write a request by hand, design an API that others can use, and repeat a request safely", "lessons": [8, 9, 10, 11, 12]},
 {"n": 4, "name": "While it is still being written", "question": "What changes when the answer is not finished yet?", "after": "stream an answer, go on after a cut, and choose who may speak first", "lessons": [13, 14]},
 {"n": 5, "name": "Who may do this?", "question": "How does the server know who asks, and what they may do?", "after": "choose between a key, a cookie and a signed token, and let an app act for you without your password", "lessons": [15, 16]},
 {"n": 6, "name": "Agents", "question": "How do models use tools, and agents each other?", "after": "offer a tool to any model, near or far, and hand a task to another agent", "lessons": [17, 18, 19]},
 {"n": 7, "name": "Your own way in, and the map", "question": "How do you reach your own machines, and where do you look when something fails?", "after": "log in through a jump host, open a tunnel, and find the broken layer from the outside in", "lessons": [20, 21, 22]}],
lessons:[
 {"n": 0, "title": "Topic: protocols", "question": "What happens between Send and the first word?", "slogan": "Every agreement costs a trip or saves one."},
 {"n": 1, "title": "Packets and addresses", "question": "How does a packet find the other computer?", "slogan": "Each router only knows the next step."},
 {"n": 2, "title": "TCP: a connection", "question": "How do you get a complete answer from a network that loses things?", "slogan": "Number it, confirm it, send it again."},
 {"n": 3, "title": "Why a fast line can be slow", "question": "Why does a big file crawl on a fast line?", "slogan": "One window per round trip."},
 {"n": 4, "title": "DNS", "question": "Who knows the address behind a name?", "slogan": "An answer lives until its time runs out."},
 {"n": 5, "title": "When a connection breaks", "question": "Refused, timed out, reset or hanging: what is the difference?", "slogan": "Silence and \"no\" are different answers."},
 {"n": 6, "title": "TLS: a secret agreed in public", "question": "How do two strangers agree on an encryption key while others listen?", "slogan": "Agree on a key without sending it."},
 {"n": 7, "title": "Certificates", "question": "How do you know who is on the other side?", "slogan": "A name, a key and a signature you trust."},
 {"n": 8, "title": "HTTP: a request and its answer", "question": "What does a request say?", "slogan": "Method, path, headers, body."},
 {"n": 9, "title": "HTTP/2 and HTTP/3", "question": "Why did the same meaning need three formats?", "slogan": "Many streams, one connection."},
 {"n": 10, "title": "Proxies, timeouts and retries", "question": "Who hangs up while the model is still thinking?", "slogan": "The first limit to run out ends the call."},
 {"n": 11, "title": "Designing an API", "question": "How do you offer a service that others can use without asking you?", "slogan": "Same request twice, one effect."},
 {"n": 12, "title": "gRPC", "question": "How do services talk to each other inside?", "slogan": "One contract, small bytes, one deadline."},
 {"n": 13, "title": "Streaming an answer", "question": "How does each word arrive as it is written?", "slogan": "One answer that has not ended yet."},
 {"n": 14, "title": "Both sides speak: WebSockets, webhooks and voice", "question": "What if the server has something to say first?", "slogan": "Pick by who speaks first."},
 {"n": 15, "title": "Keys, sessions and tokens", "question": "How does the server know it is you?", "slogan": "Look it up, or check the signature."},
 {"n": 16, "title": "OAuth and \"Sign in with\"", "question": "How does an app act for you without your password?", "slogan": "Hand out a small key, not the house."},
 {"n": 17, "title": "MCP: tools over a protocol", "question": "How does a model use a tool it has never seen?", "slogan": "Ask what it can do, then call it."},
 {"n": 18, "title": "MCP over the internet", "question": "What changes when the tool server belongs to someone else?", "slogan": "Check who it was issued for.", "wider": true},
 {"n": 19, "title": "Agent to agent", "question": "How do you hand a whole task to someone else's agent?", "slogan": "A task has a state; a call has an answer.", "wider": true},
 {"n": 20, "title": "SSH", "question": "How do you log in to a machine without a password crossing the line?", "slogan": "The key stays; only a signature travels."},
 {"n": 21, "title": "SSH for clusters", "question": "How do you work on a machine you cannot reach directly?", "slogan": "One login, many channels.", "wider": true},
 {"n": 22, "title": "Protocols: the map", "question": "It does not work: which layer is it?", "slogan": "Name, connection, key, request, permission."}]};
/*END*/
const LAST=22,col=n=>n<7?'--c'+n:'--mute',partOf=l=>COURSE.parts.find(p=>p.lessons.includes(l)),place=l=>{const p=partOf(l);return 'Part '+p.n+', '+p.name+(/\?$/.test(p.name)?' Lesson ':': lesson ')+l+' of '+LAST};
function style(){if(typeof document==='undefined'||document.getElementById('ntw-style'))return;const st=document.createElement('style');st.id='ntw-style';st.textContent=
  '.ntw-sw{container-type:inline-size;margin:10px 0}.ntw-s{display:flex;gap:3px;list-style:none;margin:0;padding:0;font-size:12.5px;line-height:1.3}.ntw-s li{display:flex;align-items:center;justify-content:center;gap:6px;min-width:0;margin:0;padding:5px 7px;border-radius:7px;background:var(--soft);color:var(--mute);border-bottom:3px solid var(--pc);white-space:nowrap;flex:1 1 auto}'+
  '.ntw-s a{color:inherit;text-decoration:none;display:contents}.ntw-s li.on{background:color-mix(in srgb,var(--pc) 18%,var(--card));color:var(--ink);font-weight:600}.ntw-s .n{font-weight:700}@container (max-width:1099px){.ntw-s li:not(.on) .nm{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.ntw-s li.on{flex-grow:3}}'+
  '.ntw-map{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;margin:14px 0}.ntw-map .pt{border:1px solid var(--line);border-top:4px solid var(--pc);border-radius:10px;background:var(--card);padding:12px 14px;min-width:0}.ntw-map .pt.on{box-shadow:0 0 0 2px var(--pc)}'+
  '.ntw-map h3,.ntw-map h4{display:flex;align-items:center;gap:8px;margin:0;font-size:16px;line-height:1.3}.ntw-no{display:inline-grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:var(--pc);color:var(--card);font-size:12.5px;font-weight:700}'+
  '.ntw-map p{margin:5px 0 0;font-size:13.5px;line-height:1.45}.ntw-map .af{color:var(--mute)}.ntw-map ol{list-style:none;margin:8px 0 0;padding:0}.ntw-map li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:0 6px;margin:0;padding:6px 0;border-top:1px solid var(--line);font-size:13.5px;line-height:1.4}'+
  '.ntw-map li>b{color:var(--mute);font-weight:600;text-align:right}.ntw-map li a{color:var(--acc);font-weight:600;text-decoration:none}.ntw-map li .q{color:var(--mute);display:block}.ntw-map .w{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:0 7px;color:var(--mute);white-space:nowrap}.ntw-map li.cur{background:color-mix(in srgb,var(--pc) 12%,var(--card))}';
  (document.head||document.documentElement).appendChild(st)}
const tw=(s,fs)=>{let w=0;for(const c of String(s))w+=/[il.,'|! :;]/.test(c)?.3:/[mwMW]/.test(c)?.86:/[A-Z0-9−+=_]/.test(c)?.62:.54;return w*(fs||12)};   // estimated text width
const T=(x,y,s,o)=>{o=o||{};const hw=o.halo?tw(s,o.fs)*1.06+6:0;return (hw?'<rect x="'+r1(o.a==='middle'?x-hw/2:o.a==='end'?x-hw+3:x-3)+'" y="'+r1(y-11)+'" width="'+r1(hw)+'" height="14" fill="var(--card)"/>':'')+'<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.mono?' font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,b,label)=>'<svg class="ntw" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%">'+b+'</svg>';

// ---- the seven parts on one line. o: {lesson | part, href: n => address of a part's first lesson}. On a narrow page the other parts keep only their number.
function strip(o){style();o=o||{};const on=o.part||(o.lesson!==undefined?partOf(o.lesson).n:0);
  return '<div class="ntw-sw"><ol class="ntw-s" aria-label="The seven parts of the course">'+COURSE.parts.map(p=>{const i='<span class="n">'+p.n+'</span><span class="nm">'+esc(p.name)+'</span>',h=o.href&&o.href(p.n);
    return '<li style="--pc:var('+col(p.n)+')"'+(p.n===on?' class="on" aria-current="true"':'')+' title="Part '+p.n+': '+esc(p.name)+'">'+(h?'<a href="'+esc(h)+'">'+i+'</a>':i)+'</li>'}).join('')+'</ol></div>'}
// ---- the course map: seven cards, 23 lessons; lesson 22 closes the last card. o: {href: n => address, time: n => '25 min', lesson (the current one), part}
function courseMap(o){style();o=o||{};const les=n=>{const l=COURSE.lessons[n],h=o.href&&o.href(n),t=o.time&&o.time(n);
    return '<li'+(o.lesson===n?' class="cur"':'')+'><b>'+n+'</b><span>'+(h?'<a href="'+esc(h)+'">'+esc(l.title)+'</a>':'<strong>'+esc(l.title)+'</strong>')+(l.wider?' <span class="w">wider</span>':'')+(n===LAST?' <span class="w">read last</span>':'')+(t?' <span class="w">'+esc(t)+'</span>':'')+'<span class="q">'+esc(l.question)+'</span></span></li>'};
  return '<div class="ntw-map">'+COURSE.parts.map(p=>'<div class="pt'+(o.part===p.n?' on':'')+'" style="--pc:var('+col(p.n)+')"><h4><span class="ntw-no">'+p.n+'</span>'+esc(p.name)+'</h4><p>'+esc(p.question)+'</p><p class="af">After it you can '+esc(p.after)+'.</p><ol>'+p.lessons.map(les).join('')+'</ol></div>').join('')+'</div>'}

const tint=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))',KC={name:'--c5',connection:'--c1',key:'--c4',question:'--c3',answer:'--c3',model:'--c6',login:'--c6',again:'--c2',bad:'--bad',lost:'--bad',plain:'--mute',wait:'--mute'},kc=k=>KC[k]||'--mute';
const rect=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(o.s||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};
function wrap(s,w,fs){const out=[];let line='';for(const t of String(s).split(' ')){if(line&&tw(line+' '+t,fs||12)>w){out.push(line);line=t}else line=line?line+' '+t:t}if(line)out.push(line);return out}
const lines=(x,y,L,o)=>L.map((s,i)=>T(x,y+i*16,s,o)).join('');
const path=(P,o)=>'<path d="M'+P.map(p=>r1(p[0])+' '+r1(p[1])).join('L')+'" fill="none" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.w||1.6)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+' stroke-linejoin="round"/>';
function arrow(x1,y1,x2,y2,o){o=o||{};const c=o.c||'var(--mute)',a=Math.atan2(y2-y1,x2-x1),h=8,p=(d,s)=>r1(x2-h*Math.cos(a+s*d))+','+r1(y2-h*Math.sin(a+s*d));
  return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2-5*Math.cos(a))+'" y2="'+r1(y2-5*Math.sin(a))+'" stroke="'+c+'" stroke-width="'+(o.w||1.7)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/><polygon points="'+r1(x2)+','+r1(y2)+' '+p(.42,1)+' '+p(.42,-1)+'" fill="'+c+'"/>'}
const cross=(x,y,c)=>'<path d="M'+r1(x-6)+' '+r1(y-6)+'l12 12m0 -12l-12 12" stroke="'+(c||'var(--bad)')+'" stroke-width="3" stroke-linecap="round"/>';

// ---- the computers of the world. o: {show: [names], path: [names in order], lost: 'router' (the line that leads to it is cut), lit: [names], say: {name: words instead of the usual ones}, addresses: false hides them, width}
// From left to right when there is room (o.width >= 760, or less for few computers), else as an indented list. The long line carries its 40 ms.
const WORLD={laptop:['','laptop','192.168.1.20','you, at home'],router:['laptop','home router','192.168.1.1','gives the laptop its way out'],middle:['router','middle router','198.51.100.1','one of many on the way'],
  resolver:['middle','resolver','192.0.2.53','finds addresses for names'],authority:['resolver','name servers','192.0.2.10, .20, .30','root, test, chat.test'],
  front:['middle','front proxy','203.0.113.10','chat.test, the door'],app:['front','app','10.0.0.11','the chat service'],model:['app','model','10.0.0.12','writes the answer'],
  login:['middle','login server','203.0.113.20','login.test'],tools:['middle','tool server','203.0.113.30','tools.test'],calendar:['middle','calendar','203.0.113.31','calendar.test'],painter:['middle','painter agent','203.0.113.32','painter.test'],
  jump:['middle','jump host','203.0.113.40','jump.test'],cluster:['jump','cluster machine','10.0.0.50','only from inside'],customer:['middle',"customer's server",'203.0.113.60','customer.test']};
function map(o){style();o=o||{};const W=o.width||360,want=new Set(o.show||['laptop','router','middle','resolver','front','app','model']);for(const n of [...want]){let p=WORLD[n][0];while(p){want.add(p);p=WORLD[p][0]}}
  const N=Object.keys(WORLD).filter(n=>want.has(n)),kids=n=>N.filter(k=>WORLD[k][0]===n),depth=n=>WORLD[n][0]?depth(WORLD[n][0])+1:0,D=Math.max(...N.map(depth))+1,P=o.path||[],say=n=>(o.say||{})[n]||WORLD[n][3],addr=n=>o.addresses===false?'':WORLD[n][2];
  const order=[];(function walk(n){order.push(n);kids(n).forEach(walk)})('laptop');
  const onPath=(a,b)=>P.some((p,i)=>i&&((P[i-1]===a&&p===b)||(P[i-1]===b&&p===a))),lit=n=>P.includes(n)||(o.lit||[]).includes(n);
  const need=[...Array(D)].map((_,d)=>Math.max(...N.filter(n=>depth(n)===d).map(n=>Math.max(tw(WORLD[n][1],13)*1.1,tw(addr(n),12)*1.04,Math.min(tw(say(n),12),104))))+18),gapOf=d=>d===2?74:22,total=need.reduce((a,b)=>a+b,0)+[...Array(D)].map((_,d)=>d?gapOf(d):0).reduce((a,b)=>a+b,0)+4,wide=total<=W;let b='',h;const pos={};
  if(wide){let row=0;(function put(n){const K=kids(n);if(!K.length){pos[n]=row++}else{K.forEach(put);pos[n]=n==='middle'&&K.includes('front')?pos.front:(pos[K[0]]+pos[K[K.length-1]])/2}})('laptop');
    for(const n of ['router','laptop'])if(n in pos&&'middle' in pos)pos[n]=pos.middle;
    const bh=Math.max(...N.map(n=>22+(addr(n)?16:0)+wrap(say(n),need[depth(n)]-14,12).length*16)),rh=bh+16,x=d=>2+need.slice(0,d).reduce((a,c)=>a+c,0)+[...Array(d+1)].map((_,i)=>i?gapOf(i):0).reduce((a,c)=>a+c,0),y=n=>20+pos[n]*rh;
    for(const n of order){const p=WORLD[n][0];if(!p)continue;const d=depth(n),x1=x(d-1)+need[d-1],x2=x(d),y1=y(p)+bh/2,y2=y(n)+bh/2,xm=x2-10,on=onPath(p,n),cut=o.lost===n;b+=path(y1===y2?[[x1,y1],[x2,y2]]:[[x1,y1],[xm,y1],[xm,y2],[x2,y2]],{c:cut?'var(--bad)':on?'var(--c1)':'var(--mute)',w:on||cut?3.2:1.4,dash:cut});if(cut)b+=cross((x1+x2)/2,(y1===y2?y1:y2))}
    if(N.includes('middle')){const xm=x(2)-gapOf(2)/2,yy=y('middle')+bh/2;b+=T(xm,yy-18,'long line',{a:'middle',fill:'var(--mute)'})+T(xm,yy+20,'40 ms',{a:'middle',w:600})}
    for(const n of N)b+=box(n,x(depth(n)),y(n),need[depth(n)],bh);h=20+(Math.max(...N.map(n=>pos[n]))+1)*rh;}
  else{const st=Math.min(20,Math.max(12,(W-230)/D)),L=n=>wrap([addr(n),say(n)].filter(Boolean).join(', '),W-depth(n)*st-18,12);let y=2;const at={};
    for(const n of order){if(n==='middle'){y+=22}const bh=24+L(n).length*16;at[n]=[2+depth(n)*st,y,W-4-depth(n)*st,bh];y+=bh+9}
    for(const n of order.slice().reverse()){const p=WORLD[n][0];if(!p)continue;const a=at[p],c=at[n],xx=a[0]+st/2,on=onPath(p,n),cut=o.lost===n;b+=path([[xx,a[1]+a[3]],[xx,c[1]+13],[c[0],c[1]+13]],{c:cut?'var(--bad)':on?'var(--c1)':'var(--mute)',w:on||cut?3.2:1.4,dash:cut});if(cut)b+=cross(xx,c[1]-8);if(n==='middle')b+=T(xx+14,c[1]-9,'the long line: 40 ms one way',{fill:'var(--ink)',w:600})}
    for(const n of N){const [x,yy,w,bh]=at[n];b+=rect(x,yy,w,bh,lit(n)?tint('--c1',18):'var(--card)',{rx:7,s:lit(n)?'var(--c1)':'var(--mute)',sw:lit(n)?2:1.1})+T(x+9,yy+17,WORLD[n][1],{fs:13,w:700})+lines(x+9,yy+33,L(n),{fill:'var(--mute)'})}h=y}
  function box(n,x,y,w,bh){const A=addr(n);return rect(x,y,w,bh,lit(n)?tint('--c1',18):'var(--card)',{rx:7,s:lit(n)?'var(--c1)':'var(--mute)',sw:lit(n)?2:1.1})+T(x+8,y+17,WORLD[n][1],{fs:13,w:700})+(A?T(x+8,y+33,A):'')+lines(x+8,y+(A?49:33),wrap(say(n),w-14,12),{fill:'var(--mute)'})}
  return svg(wide?total:W,h+2,b,o.aria||'Computers: '+N.map(n=>WORLD[n][1]).join(', ')+(P.length?'; the path: '+P.map(n=>WORLD[n][1]).join(', '):''))}

// ---- messages between two to four computers, time runs down. o: {who: [names], messages: [{from, to: numbers into who, at: ms, took: ms on the way (40), text, kind: name connection key question answer login again plain, lost: true}],
//      waits: [{who, from, to, text}], upTo: show only the first messages (the drawing keeps its size), scale: pixels per ms (0.75), times: false hides the clock, trip: true draws trips of the first computer, note, width}
// Arrows slant by their delay. Where labels would touch, time is stretched, so a long wait always looks longer than a short one, but not exactly to scale.
function ladder(o){style();o=o||{};const W=o.width||360,who=o.who,n=who.length,clock=o.times!==false,left=clock?46:4,M=o.messages.map((m,i)=>Object.assign({took:40,i},m)),Q=o.waits||[];
  const cw=(W-left-4)/n,X=i=>left+cw*(i+.5),px=o.scale||.75,heads=who.map(s=>wrap(s,cw-8,13)),top=Math.max(...heads.map(h=>h.length))*16+16;
  M.forEach(m=>{const span=Math.abs(X(m.from)-X(m.to))*(m.lost?.95:1);m.L=wrap(m.text||'',Math.max(span-16,70),12)});
  const key=(t,i)=>t*1000+i,ev=[];M.forEach(m=>{ev.push(key(m.at,m.i));ev.push(key(m.at+m.took,m.i+.5))});const ks=[...new Set(ev)].sort((a,b)=>a-b),add={};ks.forEach(k=>add[k]=0);
  const Y=(t,i)=>{const k=key(t,i);let e=0;for(const q of ks)if(q<=k)e+=add[q];return top+8+t*px+e},mid=m=>(Y(m.at,m.i)+Y(m.at+m.took,m.i+.5))/2,span=m=>[Math.min(m.from,m.to),Math.max(m.from,m.to)];
  const S=M.slice().sort((a,b)=>(2*a.at+a.took)-(2*b.at+b.took)||a.i-b.i);
  for(let r=0;r<60;r++){let moved=false;S.forEach((m,j)=>{for(let q=j-1;q>=0;q--){const p=S[q],[a,c]=span(m),[d,e]=span(p);if(a>=e||d>=c)continue;const lack=(m.L.length+p.L.length)*8+5-(mid(m)-mid(p));if(lack>.5){const k=key(Math.max(m.at,p.at),Math.max(m.at,p.at)===m.at?m.i:p.i);const kk=m.at>=p.at?key(m.at,m.i):key(m.at+m.took,m.i+.5);add[kk]+=lack*1.02;moved=true}break}});if(!moved)break}
  const all=M.flatMap(m=>[Y(m.at,m.i),Y(m.at+m.took,m.i+.5)]).concat(Q.map(q=>Y(q.to,1e2))),H=Math.max(...all)+16;let b='';
  who.forEach((s,i)=>{b+=lines(X(i),14,heads[i],{fs:13,w:700,a:'middle'})+'<line x1="'+r1(X(i))+'" x2="'+r1(X(i))+'" y1="'+(top-8)+'" y2="'+r1(H)+'" stroke="var(--mute)" stroke-width="1.6"/>'});
  const upTo=o.upTo===undefined?M.length:o.upTo;
  for(const q of Q){if(o.upTo!==undefined&&M.filter(m=>m.i<upTo).every(m=>m.at+m.took<q.from-.5))continue;const y1=Y(q.from,1e2),y2=Y(q.to,-1),x=X(q.who),L=wrap(q.text||'',Math.max(60,cw/2-12+(q.who===n-1?0:cw/3)),12),side=q.who===0?1:-1;b+=rect(x-5,y1,10,Math.max(4,y2-y1),tint(kc(q.kind||'model'),45),{s:'var('+kc(q.kind||'model')+')',rx:3});b+=L.map((s,k)=>T(x+side*10,(y1+y2)/2+4-(L.length-1)*8+k*16,s,{a:side<0?'end':'',halo:true})).join('')}
  let lastTick=-99,ticks='';const tick=(t,y)=>{if(clock&&y-lastTick>=14){ticks+=T(left-6,y+4,String(Math.round(t)),{a:'end',fill:'var(--mute)'});lastTick=y}};
  const marks=[];M.forEach(m=>{if(m.i<upTo){if(m.from===0)marks.push([m.at,Y(m.at,m.i)]);if(m.to===0&&!m.lost)marks.push([m.at+m.took,Y(m.at+m.took,m.i+.5)])}});marks.sort((a,c)=>a[1]-c[1]).forEach(m=>tick(m[0],m[1]));
  if(clock)ticks+=T(left-6,14,'ms',{a:'end',fill:'var(--mute)'});
  let txt='';M.forEach(m=>{if(m.i>=upTo)return;const x1=X(m.from),x2=X(m.to),y1=Y(m.at,m.i),y2=Y(m.at+m.took,m.i+.5),c='var('+(m.lost?'--bad':kc(m.kind))+')',s=Math.sign(x2-x1),f=m.lost?.72:1,xe=x1+(x2-x1)*f,ye=y1+(y2-y1)*f;b+=arrow(x1+s*2,y1,xe-(m.lost?0:s*2),ye,{c,dash:m.kind==='again'||m.lost});if(m.lost)b+=cross(xe+s*9,ye+2);
    const xm=(x1+(m.lost?xe-s*4:x2))/2,ym=m.lost?(y1+ye)/2:(y1+y2)/2;txt+=m.L.map((q,k)=>T(xm,ym+4-(m.L.length-1)*8+k*16,q,{a:'middle',halo:true,w:o.upTo!==undefined&&m.i===upTo-1?700:0})).join('')});
  let h=H;const foot=o.note?wrap(o.note,W-8,12):[];txt+=lines(2,h+15,foot,{fill:'var(--mute)'});h+=foot.length*16;
  return svg(W,h+4,b+ticks+txt,o.aria||M.slice(0,upTo).map(m=>Math.round(m.at)+' ms, '+who[m.from]+' to '+who[m.to]+': '+m.text+(m.lost?', lost':'')).join('; '))}

// ---- a message inside another, with the bytes that each adds. o: {layers: [{name, adds: bytes, say, kind}..] from the outside in, inside: {name, bytes, lines: [text..]}, open: how many layers are opened (all), width}
function envelopes(o){style();o=o||{};const W=o.width||360,L=o.layers,open=o.open===undefined?L.length:o.open,sum=k=>o.inside.bytes+L.slice(k).reduce((a,l)=>a+l.adds,0),ins=Math.max(6,Math.min(14,W/45)),K=[];let y=2,b='';
  L.forEach((l,i)=>{if(i>open)return;const x=2+i*ins,w=W-4-2*i*ins,t=l.name+': '+num(sum(i))+' bytes',say=wrap(i<open?'adds '+l.adds+(l.say?': '+l.say:''):'closed: only the outside can be read',w-18,12);K.push([x,y,w,l,t,say]);y+=24+say.length*16+6});
  let inner='';if(open>=L.length){const x=2+L.length*ins,w=W-4-2*L.length*ins,t=wrap(o.inside.name+': '+num(o.inside.bytes)+' bytes',w-18,13),body=(o.inside.lines||[]).flatMap(s=>{const out=[],m=Math.max(8,Math.floor((w-18)/7.4));for(let i=0;i<Math.max(1,s.length);i+=m)out.push(s.slice(i,i+m));return out}),h=14+t.length*16+body.length*16;
    inner=rect(x,y,w,h,tint('--c3',16),{s:'var(--c3)',rx:7})+lines(x+9,y+17,t,{fs:13,w:700})+body.map((s,i)=>T(x+9,y+17+t.length*16+i*16,s.replace(/ /g,'\u00a0'),{mono:true})).join('');y+=h}
  K.forEach(([x,yy,w,l,t,say],i)=>{const h=y+(K.length-i)*8-yy;b+=rect(x,yy,w,h,tint(kc(l.kind),i<open?10:30),{s:'var('+kc(l.kind)+')',rx:7,sw:1.5})+T(x+9,yy+17,t,{fs:13,w:700})+lines(x+9,yy+33,say,{fill:'var(--ink)'})});
  return svg(W,y+K.length*8+4,b+inner,o.aria||L.map((l,i)=>l.name+' '+sum(i)+' bytes').concat(o.inside.name+' '+o.inside.bytes+' bytes').join(', inside it '))}

// ---- where the time of a request goes. o: {bars: [{name, parts: [{text, ms, kind}]}], unit: 'ms', end: the scale's end, width}. One scale for all bars.
function timebar(o){style();o=o||{};const W=o.width||360,u=o.unit||'ms',sum=q=>q.parts.reduce((a,p)=>a+p.ms,0),max=o.end||Math.max(...o.bars.map(sum));let y=2,b='';
  for(const q of o.bars){const t=wrap(q.name+': '+num(sum(q))+' '+u,W-6,13);b+=lines(2,y+13,t,{fs:13,w:700});y+=t.length*16+5;let x=3;for(const p of q.parts){const w=p.ms/max*(W-6);b+=rect(x,y,Math.max(1,w-1),26,tint(kc(p.kind),36),{rx:2,s:'var('+kc(p.kind)+')'});if(tw(num(p.ms),12)+6<=w)b+=T(x+w/2,y+17.5,num(p.ms),{a:'middle',w:600});x+=w}y+=32;
    let lx=2;for(const p of q.parts){const s=p.text+' '+num(p.ms),w=tw(s,12)*1.06+30;if(lx>2&&lx+w>W){lx=2;y+=18}b+=rect(lx+.5,y+2,11,11,tint(kc(p.kind),36),{rx:2,s:'var('+kc(p.kind)+')'})+T(lx+17,y+12,s);lx+=w}y+=30}
  return svg(W,y-6,b,o.aria||o.bars.map(q=>q.name+': '+q.parts.map(p=>p.text+' '+p.ms+' '+u).join(', ')).join('; '))}

// ---- bytes as boxes with labels. o: {title, fields: [{value: what is in it, name: what it is, bytes, kind, lit}], note, from: the first byte's number (0), numbers: false says how many bytes instead (when fields are left out), width}. A line of boxes breaks where the width ends.
function bytes(o){style();o=o||{};const W=o.width||360;let y=2,b='',x=2,at=o.from||0;if(o.title){const t=wrap(o.title,W-6,13);b+=lines(2,y+13,t,{fs:13,w:700});y+=t.length*16+6}
  const B=o.fields.map(f=>{const mx=Math.min(W-4,210),m=Math.floor((mx-14)/7.4),v=String(f.value),V=[];for(let i=0;i<v.length;i+=m)V.push(v.slice(i,i+m));const nl=wrap(f.name,Math.max(92,Math.max(...V.map(s=>s.length*7.4))),12),w=Math.min(mx,Math.max(34,...V.map(s=>s.length*7.4+14),...nl.map(s=>tw(s,12)*1.07+8),tw(at+' to '+(at+f.bytes-1),12)*1.1+6)),r={f,V,nl,w,at};at+=f.bytes;return r});
  let i=0;while(i<B.length){let j=i,w=0;while(j<B.length&&w+B[j].w<=W-4+.5)w+=B[j++].w;if(j===i)j++;const R=B.slice(i,j),vh=Math.max(...R.map(r=>r.V.length))*16+12,nh=Math.max(...R.map(r=>r.nl.length))*16;x=2;for(const r of R){const c=kc(r.f.kind);b+=T(x+2,y+11,o.numbers===false?(r.f.bytes>1?r.f.bytes+' bytes':'1 byte'):r.f.bytes>1?r.at+' to '+(r.at+r.f.bytes-1):r.at,{fill:'var(--mute)'})+rect(x,y+16,r.w,vh,tint(c,r.f.lit?46:20),{rx:0,s:'var('+c+')',sw:r.f.lit?2.4:1.2})+r.V.map((s,k)=>T(x+r.w/2,y+33+k*16,s.replace(/ /g,'\u00a0'),{a:'middle',mono:true,w:600})).join('')+lines(x+3,y+vh+31,r.nl);x+=r.w}y+=vh+nh+30;i=j}
  const foot=o.note?wrap(o.note,W-8,12):[];b+=lines(2,y+10,foot,{fill:'var(--mute)'});y+=foot.length*16;
  return svg(W,y+2,b,o.aria||(o.title||'bytes')+': '+o.fields.map(f=>f.name+' '+f.value).join(', '))}

const KIND={strip,courseMap,map,ladder,envelopes,timebar,bytes};
const draw=(el,kind,o)=>{o=Object.assign({},o);if(!o.width){let e=el;while(e&&!e.clientWidth)e=e.parentElement;const cs=e&&typeof getComputedStyle!=='undefined'?getComputedStyle(e):null;o.width=e?Math.floor(e.clientWidth-(cs?parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight):0)):360}el.innerHTML=KIND[kind](o);return el};
root.NTW=Object.assign({COURSE,WORLD,partOf,place,style,draw,svg,text:T,textWidth:tw,arrow,wrap,num},KIND);
})(typeof window!=='undefined'?window:globalThis);
