// ---- lesson 0: the figures of the Reading tab, drawn with the world's helpers (NTW); data in 22_js_l0_data.js ----
(function(){
const G=window.L0D,D=window.NTW,el=id=>document.getElementById(id);if(!G||!el('l0-tf'))return;
D.style();   // the strip and the course map are plain HTML: their look comes from here
const P='chat.test',L='laptop',N='name server',cap=(e,m)=>Math.min(m,RD.width(e)),put=(id,k,o,max)=>{const e=el(id);e.innerHTML=D[k](Object.assign({width:cap(e,max||560)},o))};
const M=(from,to,at,text,kind)=>({from,to,at,text,kind});

function four(){const e=el('l0-bf'),w=cap(e,520),cw=Math.min(74,(w-8)/4),x0=(w-4*cw)/2,box=(x,y,ww,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+ww+'" height="'+h+'" rx="6" fill="color-mix(in srgb,var('+c+') 18%,var(--card))" stroke="var('+c+')"/>',t=D.text;let g=t(w/2,14,'what arrives',{a:'middle',fill:'var(--mute)'});
  [80,79,83,84].forEach((v,i)=>{g+=box(x0+i*cw+3,22,cw-6,38,'--mute')+t(x0+(i+.5)*cw,47,String(v),{a:'middle',fs:17,w:700})});
  g+=t(w/2,86,'read as text: four letters',{a:'middle',fill:'var(--mute)'});'POST'.split('').forEach((c,i)=>{g+=box(x0+i*cw+3,94,cw-6,38,'--c3')+t(x0+(i+.5)*cw,119,c,{a:'middle',fs:17,w:700})});
  g+=t(w/2,158,'read as one whole number',{a:'middle',fill:'var(--mute)'})+box(x0+3,166,4*cw-6,38,'--c1')+t(w/2,191,'1,347,375,956',{a:'middle',fs:17,w:700});
  e.innerHTML=D.svg(w,210,g,'The bytes 80, 79, 83, 84 read as text: POST; read as one whole number: 1,347,375,956')}

const ALL=[M(0,1,0,'where is chat.test?','name'),M(1,0,40,'203.0.113.10','name'),M(0,2,80,'may I talk to you?','connection'),M(2,0,120,'go ahead','connection'),M(0,2,160,'my part','key'),M(2,0,200,'my part, certificate','key'),
  M(0,2,240,'the question','question'),M(2,0,280,'200 OK','plain')].concat(G.pieces.map((p,i)=>M(2,0,G.at[i]-40,p.trim(),'answer')));
const UP=[2,4,6,8,8,9,13],SAY=['Name: 80 ms.','Connection: 160 ms.','Encryption key: 240 ms.','The question is there at 280 ms.','The model works until 480 ms.','The first word is there at 520 ms.','The last piece is there at 720 ms.'];
const WAIT={who:2,from:280,to:480,text:'model: 200 ms',kind:'model'};
function trip(i){put('l0-tf','ladder',{who:[L,N,P],messages:ALL,waits:i>=4?[WAIT]:[],upTo:UP[i],scale:.62},600);
  const e=el('l0-tf');el('l0-tn').textContent=SAY[i];e.dataset.step=i}

// the drawing grows from section to section: what came before is grey
const grow=(id,n)=>put(id,'ladder',{who:[L,N,P],messages:ALL.slice(0,n).map((m,i)=>i<n-2?Object.assign({},m,{kind:'plain'}):m)},600);

// the world's map; the course says "name server" until lesson 4 brings the word resolver
const who=()=>{const e=el('l0-mf');e.innerHTML=D.map({width:cap(e,760),show:['laptop','router','middle','resolver','front','app','model'],aria:'Computers: laptop, home router, middle router, name server, front proxy, app, model',
  say:{laptop:"Ana's; her program runs here",router:'passes bytes on',middle:'passes bytes on',resolver:'knows addresses for names',front:'the door of chat.test',app:'takes the question',model:'writes the answer'}});
  e.querySelectorAll('svg text').forEach(t=>{if(t.textContent==='resolver')t.textContent='name server'})};
function still(){four();who();
  put('l0-pf','timebar',{bars:[{name:'Question 1',parts:[{text:'the model',ms:200,kind:'model'},{text:'?',ms:G.first-200,kind:'plain'}]},{name:'Question 2',parts:[{text:'the model',ms:200,kind:'model'},{text:'?',ms:G.second-200,kind:'plain'}]}]},620);
  put('l0-f2','ladder',{who:[L,N],messages:[M(0,1,0,'where is chat.test?','name'),M(1,0,40,'203.0.113.10','name')]},460);
  grow('l0-f3',4);
  grow('l0-f4',6);
  // section 6 begins at 240 ms: drawn from 0, then the clock's numbers are moved
  const six=[M(0,1,0,'the question','question'),M(1,0,40,'200 OK','plain')].concat(G.pieces.map((p,i)=>M(1,0,G.at[i]-280,p.trim(),'answer')));
  put('l0-f6','ladder',{who:[L,P],messages:six,waits:[{who:1,from:40,to:240,text:'model: 200 ms',kind:'model'}],aria:six.map(m=>(m.at+240)+' ms: '+m.text).join('; ')},520);
  el('l0-f6').querySelectorAll('text[text-anchor=end]').forEach(x=>{if(/^\d+$/.test(x.textContent))x.textContent=+x.textContent+240});
  const three=[{text:'name',ms:80,kind:'name'},{text:'connection',ms:80,kind:'connection'},{text:'encryption',ms:80,kind:'key'}],q=[{text:'question',ms:80,kind:'question'},{text:'model',ms:200,kind:'model'}];
  put('l0-rf','timebar',{bars:[{name:'Question 1, new connection',parts:three.concat(q)},{name:'Question 2, the same connection',parts:q}]},620)}
still();RD.onRender(still);

const ENV=[{name:'Ethernet',adds:14,say:'which computer is next',kind:'plain'},{name:'IP',adds:20,say:'the goal: 203.0.113.10',kind:'name'},{name:'TCP',adds:32,say:'ports: which conversation',kind:'connection'},{name:'TLS',adds:22,say:'hides what is inside',kind:'key'}];
const env=i=>put('l0-ef','envelopes',{layers:ENV,open:i,inside:{name:'HTTP',bytes:G.bytes,lines:G.request.split('\r\n')}},560);
const a=RD.anim({card:'l0-tc',ctl:'l0-tk',n:7,ms:4400,label:'Step along the trip',list:'sx-l0-t',draw:trip}),b=RD.anim({card:'l0-ec',ctl:'l0-ek',n:5,ms:4400,label:'Open one envelope after the other',list:'sx-l0-e',draw:env});
RD.onResize(()=>{still();a.redraw();b.redraw()});

// a part in the strip opens its card on the course map, from any tab
el('l0-strip').addEventListener('click',e=>{const x=e.target.closest('a');if(!x)return;e.preventDefault();
  const to=el(x.getAttribute('href').slice(1)),t=document.querySelector('#tabs button[data-t="t-read"]');if(t.getAttribute('aria-selected')!=='true')t.click();to.scrollIntoView({block:'start'})});
})();
