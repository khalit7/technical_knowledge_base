// ---- lesson 0: the figures of the Reading tab, drawn with the world's helpers (OSW); data in 22_js_l0_data.js ----
(function(){
const G=window.L0D,D=window.OSW,el=id=>document.getElementById(id);if(!G||!el('l0-kf'))return;
D.style();   // the strip and the course map are plain HTML: their look comes from here
const cap=(e,m)=>Math.min(m,RD.width(e)),put=(id,k,o,max)=>{const e=el(id);e.innerHTML=D[k](Object.assign({width:cap(e,max||560)},o))};
const tint=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))',mid={a:'middle'},T=D.text,R=D.rect,P=['trainer','evaluator','notebook'],PC=['--c1','--c3','--c2'],M=['CPU','memory','disk'];
const lines=(x,y,s,w,o)=>D.wrap(s,w,12).map((t,i)=>T(x,y+i*16,t,Object.assign({},mid,o))).join('');

// the three floors: programs above, the kernel in the middle, the machine below. o: {kernel: false leaves the middle empty, on: names lit, does: {name: text in its box}, k: text in the kernel, arrows: [{from, to, text, c, side}]}
function floors(id,o){const e=el(id),w=cap(e,560),g=8,cw=(w-2*g-4)/3,cx=i=>2+i*(cw+g)+cw/2,on=o.on||[],does=o.does||{},H=[62,o.kernel===false?92:78,62],Y=[2,2+H[0]+(o.kernel===false?0:46),0];Y[2]=Y[1]+H[1]+(o.kernel===false?0:46);let b='';
  P.forEach((n,i)=>{const l=on.includes(n);b+=R(2+i*(cw+g),Y[0],cw,H[0],tint(PC[i],l?34:12),{rx:8,s:'var('+PC[i]+')',sw:l?2.6:1.2})+T(cx(i),Y[0]+19,n,{a:'middle',fs:13,w:700})+lines(cx(i),Y[0]+37,does[n]||'',cw-8)});
  if(o.kernel!==false){const l=on.includes('kernel');b+=R(2,Y[1],w-4,H[1],tint('--c4',l?30:12),{rx:8,s:'var(--c4)',sw:l?2.6:1.2})}
  M.forEach((n,i)=>{const l=on.includes(n);b+=R(2+i*(cw+g),Y[2],cw,H[2],tint('--mute',l?34:10),{rx:3,s:'var(--mute)',sw:l?2.6:1.2})+T(cx(i),Y[2]+19,n,{a:'middle',fs:13,w:700})+lines(cx(i),Y[2]+37,does[n]||'',cw-8)});
  const top=n=>P.includes(n)?Y[0]+H[0]:Y[1]+H[1],bot=n=>M.includes(n)?Y[2]:Y[1],ix=n=>P.includes(n)?P.indexOf(n):M.indexOf(n);let over='';
  for(const a of o.arrows||[]){const up=a.up,s=(a.side||0)*18,x1=cx(ix(a.from==='kernel'?a.to:a.from))+s,x2=cx(ix(a.to==='kernel'?a.from:a.to))+s,y1=up?bot(a.from):top(a.from),y2=up?top(a.to):bot(a.to);over+=D.arrow(x1,y1+(up?-2:2),x2,y2+(up?2:-2),{c:'var('+(a.c||'--ink')+')',w:2.6,dash:a.dash});if(a.text)over+=T(x1+(a.end?-9:9),(y1+y2)/2+4,a.text,{w:600,a:a.end?'end':'',halo:!a.end})}
  if(o.kernel!==false){const right=(o.arrows||[]).some(a=>a.dash),tx=right?cx(0)+16:w/2,A=right?{}:mid;b+=T(tx,Y[1]+20,'kernel',Object.assign({fs:13,w:700},A));D.wrap(o.k||'',right?w-tx-12:w-30,12).forEach((t,i)=>b+=T(tx,Y[1]+39+i*16,t,A))}
  e.innerHTML=D.svg(w,Y[2]+H[2]+2,b+over,o.aria)}

const bug=()=>floors('l0-f1',{kernel:false,on:['trainer'],does:{trainer:'has a bug',evaluator:'harmed',notebook:'harmed',CPU:'never free again',memory:'wrong numbers',disk:'a file destroyed'},
  arrows:[{from:'trainer',to:'CPU',c:'--bad'},{from:'trainer',to:'memory',c:'--bad'},{from:'trainer',to:'disk',c:'--bad'}],aria:'Three programs directly on the machine. The trainer\'s three bugs reach the CPU (never free again), the memory (the evaluator\'s numbers are wrong) and the disk (the notebook\'s file is destroyed).'});
const K=[
  {k:'may touch everything: the CPUs, the memory, the disk',aria:'The three floors: programs, kernel, machine.'},
  {on:['trainer','CPU'],does:{trainer:'adds numbers',CPU:'runs its instructions'},k:'has given the CPU to the trainer; is not needed now',arrows:[{from:'trainer',to:'CPU',c:'--c1',dash:true}],aria:'The trainer computes directly on the CPU, without the kernel.'},
  {on:['trainer','kernel'],does:{trainer:'waits'},k:'gets the question',arrows:[{from:'trainer',to:'kernel',c:'--c4',text:'read data.bin'}],aria:'The trainer asks the kernel: read data.bin.'},
  {on:['kernel'],does:{trainer:'waits'},k:'Does the file exist? May the trainer read it? Where is it?',aria:'The kernel checks the question.'},
  {on:['kernel','disk'],does:{trainer:'waits',disk:'gives the bytes'},k:'fetches the bytes',arrows:[{from:'kernel',to:'disk',c:'--c4',side:-1},{from:'disk',to:'kernel',c:'--good',up:true,side:1}],aria:'The kernel fetches the bytes from the disk.'},
  {on:['trainer','kernel'],does:{trainer:'has its data'},k:'has copied the bytes to the trainer\'s memory',arrows:[{from:'kernel',to:'trainer',c:'--good',up:true,text:'here they are'}],aria:'The kernel answers the trainer.'},
  {on:['notebook','kernel'],does:{notebook:'gets an error'},k:'This file is closed to you.',arrows:[{from:'notebook',to:'kernel',c:'--c4',side:-1},{from:'kernel',to:'notebook',c:'--bad',up:true,side:1,text:'no'}],aria:'The notebook asks for a file that is closed to it. The kernel says no. Nothing reaches the disk.'}];
const kern=i=>{floors('l0-kf',K[i]);el('l0-kf').dataset.step=i};

// one address, two places
function space(){const e=el('l0-sf'),w=cap(e,560),cw=(w-16)/2,x=[2,14+cw],V=[11,22],at=[1,5],n=8,mw=(w-4)/n,yk=100,ym=222;let b='',over='';
  [0,1].forEach(i=>{const c=PC[i],m=x[i]+cw/2;b+=R(x[i],2,cw,66,tint(c,18),{rx:8,s:'var('+c+')',sw:1.8})+T(m,21,P[i],{a:'middle',fs:13,w:700})+T(m,39,G.addr,{a:'middle',mono:true})+T(m,57,'finds '+V[i],mid);
    b+=R(x[i],yk,cw,66,tint('--c4',14),{rx:8,s:'var(--c4)'})+lines(m,yk+18,'the kernel\'s list for the '+P[i],cw-10,{w:600})+T(m,yk+57,'leads to place '+(at[i]+1),mid);
    over+=D.arrow(m,70,m,yk-2,{c:'var('+c+')',w:2.4})+D.arrow(m,yk+68,2+(at[i]+.5)*mw,ym-2,{c:'var('+c+')',w:2.4})});
  for(let k=0;k<n;k++){const i=at.indexOf(k),c=i<0?'--mute':PC[i];b+=R(2+k*mw,ym,mw-3,34,i<0?'none':tint(c,34),{rx:3,s:'var('+c+')',sw:i<0?1:2})+(i<0?'':T(2+k*mw+mw/2-1.5,ym+22,V[i],{a:'middle',fs:14,w:700}))+T(2+k*mw+mw/2-1.5,ym+50,k+1,{a:'middle',fill:'var(--mute)'})}
  b+=T(w/2,ym+70,'the machine\'s memory',{a:'middle',fs:13,w:700});
  e.innerHTML=D.svg(w,ym+76,b+over,'Both processes use address '+G.addr+'. The kernel\'s list for the trainer leads to place 2 in memory, with 11; the list for the evaluator to place 6, with 22.')}

// the job: two bars with the same five parts, time above, calls below
const JC=['--c1','--c5','--c3','--c4','--mute'];
function job(i){const e=el('l0-jf'),w=cap(e,640),bar=(y,V,t,u)=>{const s=V.reduce((a,b)=>a+b);let x=2,b=T(2,y+14,t,{fs:13,w:700});V.forEach((v,k)=>{const ww=Math.max(3,v/s*(w-24)),on=k===i;b+=R(x,y+24,ww,40,tint(JC[k],on?55:20),{rx:2,s:'var('+JC[k]+')',sw:on?3:1});if(D.textWidth(G.names[k],12)*1.1+6<ww)b+=T(x+ww/2,y+48,G.names[k],{a:'middle',w:on?700:0});if(on)b+=T(Math.min(w-4,Math.max(2,x+ww/2)),y+81,G.names[k]+': '+D.num(v)+' '+u,{w:700,a:x+ww/2>w*.72?'end':x+ww/2<w*.28?'':'middle'});x+=ww+3});return b};
  e.innerHTML=D.svg(w,196,bar(0,G.ms,'Time: '+D.num(G.ms.reduce((a,b)=>a+b))+' ms','ms')+bar(102,G.calls,'Calls to the kernel: '+D.num(G.calls.reduce((a,b)=>a+b)),'calls'),G.names.map((n,k)=>n+': '+G.ms[k]+' ms, '+D.num(G.calls[k])+' calls').join('; '));e.dataset.step=i}

function still(){bug();space();
  const runs=[];for(let k=0;k<8;k++)runs.push({who:k%2?'evaluator':'trainer',start:3*k,end:3*k+3});put('l0-tf','cpus',{runs,by:'program',end:24},560);
  put('l0-ff','fileway',{cut:1,shelves:[{name:'the program\'s own memory',blocks:[{t:'a.txt: hello',kind:'old'},{t:'b.txt: hello',kind:'old'}]},{name:'the kernel\'s copies, also in memory',blocks:[{t:'a.txt: hello',kind:'old'},{t:'b.txt: hello',kind:'old'}]},{name:'the disk',blocks:[{t:'a.txt: 0 bytes',kind:'empty'},{t:'b.txt: hello',kind:'new'}]}],moves:['write']},480);
  put('l0-w1','walls',{walls:[{name:'the kernel of the PC, '+G.kpc,kind:'kernel'},{name:'container',say:'own files, own processes',kind:'evaluator'}],inside:{name:'a process',say:'asks the kernel of the PC'}},480);
  put('l0-w2','walls',{walls:[{name:'the kernel of the PC, '+G.kpc,kind:'kernel'},{name:'virtual machine',say:'an imitated computer',kind:'worker 0'},{name:'its own kernel, '+G.kvm,kind:'kernel'}],inside:{name:'a process',say:'asks the kernel of the virtual machine'}},480)}
still();RD.onRender(still);
const a=RD.anim({card:'l0-kc',ctl:'l0-kk',n:K.length,ms:4400,label:'Step through the question',list:'sx-l0-k',draw:kern}),b=RD.anim({card:'l0-jc',ctl:'l0-jk',n:5,ms:4800,label:'Step through the job',list:'sx-l0-j',draw:job});
RD.onResize(()=>{still();a.redraw();b.redraw()});

// a part in the strip opens its card on the course map, from any tab
el('l0-strip').addEventListener('click',e=>{const x=e.target.closest('a');if(!x)return;e.preventDefault();
  const to=el(x.getAttribute('href').slice(1)),t=document.querySelector('#tabs button[data-t="t-read"]');if(t.getAttribute('aria-selected')!=='true')t.click();to.scrollIntoView({block:'start'})});
})();
