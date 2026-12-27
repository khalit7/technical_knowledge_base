// ---- lesson 0: the figures of the Reading tab, drawn with the world's helpers (CUW); data in 22_js_l0_data.js ----
(function(){
const G=window.L0D,D=window.CUW,el=id=>document.getElementById(id);if(!G||!el('l0-lf'))return;
D.style();   // the strip and the course map are plain HTML: their look comes from here
const T=D.text,num=D.num,cap=(e,m)=>Math.min(m,RD.width(e)),tint=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))',sg=v=>String(v).replace('-','−');
const put=(id,k,o,max)=>{const e=el(id);e.innerHTML=D[k](Object.assign({width:cap(e,max||560)},o))};
const box=(x,y,w,h,c,p,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h+'" rx="4" fill="'+(p?tint(c,p):'none')+'" stroke="var('+c+')"'+(o||'')+'/>';
const X=[1.5,-2,3,.5,-4,5,2.5,-1,6,-3.5],Y=X.map(v=>v*v),SUM=X.reduce((a,v)=>a.concat((a[a.length-1]||0)+v),[]);

// one row of boxes with a name above it; f(i) gives {v: text, c: colour, p: tint in percent, dash}
function row(x0,y,cw,n,name,f,h){h=h||26;let g=name?T(x0,y-6,name,{fs:12.5,fill:'var(--mute)'}):'';for(let i=0;i<n;i++){const o=f(i);g+=box(x0+i*cw+1,y,cw-2,h,o.c||'--line',o.p||0,o.dash?' stroke-dasharray="4 3"':'')+(o.v===''||o.v===undefined?'':T(x0+(i+.5)*cw,y+h/2+4.5,sg(o.v),{a:'middle',fs:12,w:o.w||0}))}return g}

// section 1: six squares beside each other, and the running total of the same six numbers
function indep(){const e=el('l0-if'),w=cap(e,560),n=6,cw=(w-4)/n,B=(c,p,V)=>i=>({v:V[i],c,p});let g=row(2,22,cw,n,'x',B('--c1',16,X));
  for(let i=0;i<n;i++)g+=D.arrow(2+(i+.5)*cw,50,2+(i+.5)*cw,78);g+=row(2,80,cw,n,'',B('--c3',26,Y))+T(2,124,'y: the squares. Any order is right.',{fs:12.5});
  g+=row(2,168,cw,n,'x again',B('--c1',16,X));for(let i=0;i<n;i++){g+=D.arrow(2+(i+.5)*cw,196,2+(i+.5)*cw,224);if(i)g+=D.arrow(2+(i-.5)*cw+cw*.18,266,2+(i+.5)*cw-cw*.12,266,{c:'var(--bad)',w:2.2})}
  g+=row(2,226,cw,n,'',B('--c4',26,SUM))+T(2,292,'The running total. Each waits for the one before.',{fs:12.5});
  e.innerHTML=D.svg(w,300,g,'Six numbers and their squares: each square needs one number. Below, the running total of the same numbers: each total needs the total before it.')}

// section 4: the loop above, the launch below, on the same ten numbers
const ORDER=[1];   // the thread block that happens to finish first in step 6
function launch(i){const e=el('l0-lf'),w=cap(e,640),n=12,cw=(w-4)/n,small=w<430;let g='',H=372;
  const turn=i===0?-1:i===1?0:i===2?1:9,done=k=>k<=turn;
  g+=T(2,14,'The loop: one after the other',{fs:13.5,w:700});
  g+=row(2,42,cw,10,'x',k=>({v:X[k],c:k===turn&&i<4?'--c2':'--c1',p:k===turn&&i<4?38:14,w:k===turn&&i<4?700:0}));
  if(turn>=0&&i<=3)g+=D.arrow(2+(turn+.5)*cw,70,2+(turn+.5)*cw,96,{c:'var(--c2)',w:2.4});
  g+=row(2,98,cw,10,'',k=>({v:done(k)?Y[k]:'',c:done(k)?'--c3':'--mute',p:done(k)?26:0}));
  g+=T(2,142,turn<0?'y is empty.':i===3?'Turn 10: finished.':i>3?'Finished after ten turns.':'Turn '+(turn+1)+' of 10: i = '+turn,{fs:12.5});
  g+=T(2,178,'The launch: a thread for each number',{fs:13.5,w:700});
  g+=row(2,206,cw,10,'x',k=>({v:X[k],c:'--c1',p:14}));
  const on=i>=4,fin=b=>i===6||(i===5&&ORDER.includes(b));
  for(let b=0;b<3;b++){const x=2+b*4*cw;if(on)g+='<rect x="'+(x+1).toFixed(1)+'" y="242" width="'+(4*cw-2).toFixed(1)+'" height="52" rx="7" fill="none" stroke="var(--c5)" stroke-width="'+(b===1&&i===5?2.6:1.3)+'"/>'+T(x+7,256,'thread block '+b,{fs:12,fill:'var(--mute)'});
    for(let c=0;c<4;c++){const k=b*4+c,idle=k>9,xx=x+(c+.5)*cw;if(!on)continue;g+='<circle cx="'+xx.toFixed(1)+'" cy="276" r="'+Math.min(13,cw/2-3).toFixed(1)+'" fill="'+(idle?'none':tint('--c2',fin(b)?14:42))+'" stroke="var('+(idle?'--mute':'--c2')+')"'+(idle?' stroke-dasharray="4 3"':'')+'/>'+T(xx,280.5,k,{a:'middle',fs:12,w:600});
      if(i>=5&&!idle&&fin(b))g+=D.arrow(xx,296,xx,316,{c:'var(--c3)',w:2})}}
  g+=row(2,318,cw,10,'',k=>{const d=fin(Math.floor(k/4));return {v:d?Y[k]:'',c:d?'--c3':'--mute',p:d?26:0}});
  g+=T(2,362,i<4?'y is empty; not launched yet.':i===4?'12 threads, each with its number.':i===5?'Thread block 1 is first, by chance.':small?'Finished. 10 and 11 did nothing.':'Finished. Threads 10 and 11 had nothing to do.',{fs:12.5});
  e.innerHTML=D.svg(w,H,g,'Ten numbers squared by a loop, turn by turn, and by twelve threads in three thread blocks. Step '+(i+1)+' of 7.');e.dataset.step=i}

// section 6: total time against the number of operations
function cross(){const e=el('l0-cf'),w=cap(e,560),L=44,R=12,t=30,h=250,mx=16,my=1000,x=v=>L+v/mx*(w-L-R),y=v=>t+h-v/my*h,ln=(a,b,c)=>'<line x1="'+x(0)+'" y1="'+y(a).toFixed(1)+'" x2="'+x(mx)+'" y2="'+y(b).toFixed(1)+'" stroke="var('+c+')" stroke-width="2.6"/>';
  let g=T(2,14,'µs, everything together',{fs:12.5,fill:'var(--mute)'});for(let v=0;v<=1000;v+=250)g+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+T(L-6,y(v)+4,num(v),{a:'end',fill:'var(--mute)'});
  for(let v=0;v<=16;v+=4)g+=T(x(v),t+h+18,v,{a:'middle',fill:'var(--mute)'});g+=T(x(8),t+h+36,'operations on the same million numbers',{a:'middle',fs:12.5,fill:'var(--mute)'});
  g+=ln(0,58.3*mx,'--c5')+ln(442.6,442.6+4.45*mx,'--c3');
  G.steps.filter(s=>s[0]<=mx).forEach(s=>{g+='<circle cx="'+x(s[0]).toFixed(1)+'" cy="'+y(s[1]).toFixed(1)+'" r="4.5" fill="var(--c5)"/><circle cx="'+x(s[0]).toFixed(1)+'" cy="'+y(s[2]).toFixed(1)+'" r="4.5" fill="var(--c3)"/>'});
  g+=T(x(11.2),y(770),'loops',{a:'end',fs:13,w:700})+T(x(mx),y(350),'the card, with both copies',{a:'end',fs:13,w:700});
  e.innerHTML=D.svg(w,t+h+42,g,'Total time against the number of operations. The loops start at zero and rise by 58 µs for each operation; the card starts at 443 µs and rises by 4.45. They cross at about eight operations.')}

// section 7: one box for every kernel of the training step
function grid(){const e=el('l0-gf'),w=cap(e,560),per=Math.floor(w/15),P=[['forward',65,'--c1'],['backward',136,'--c4'],['optimiser',15,'--c3']];let k=0,g='';P.forEach(p=>{for(let i=0;i<p[1];i++,k++)g+='<rect x="'+(k%per*15+1)+'" y="'+(Math.floor(k/per)*15+1)+'" width="12" height="12" rx="2" fill="'+tint(p[2],55)+'" stroke="var('+p[2]+')"/>'});
  let y=Math.ceil(k/per)*15+18,x=0;P.forEach(p=>{const s=p[0]+' '+p[1],n=D.textWidth(s,12.5)+34;if(x+n>w){x=0;y+=18}g+='<rect x="'+(x+1)+'" y="'+(y-10)+'" width="12" height="12" rx="2" fill="'+tint(p[2],55)+'" stroke="var('+p[2]+')"/>'+T(x+18,y,s,{fs:12.5});x+=n+6});
  e.innerHTML=D.svg(w,y+8,g,'216 boxes, one for each kernel: 65 forward, 136 backward, 15 for the optimiser')}

// section 8: one layer of the small GPT; [operation, lessons, colour of its part]
const LAYER=[['LayerNorm','12','--c3'],['matmul: queries, keys, values','14, 15','--c3'],['attention: matmul, softmax, matmul','12, 16','--c3'],['matmul','14, 15','--c3'],['add','as in 2','--c1'],['LayerNorm','12','--c3'],['matmul','14, 15','--c3'],['GELU: bends each number','as in 2','--c1'],['matmul','14, 15','--c3'],['add','as in 2','--c1']];
function layer(){const e=el('l0-bf'),w=cap(e,520),rw=w-4,h=30,s=42;let g=T(2,14,'operation',{fs:12.5,fill:'var(--mute)'})+T(w-8,14,'lessons',{a:'end',fs:12.5,fill:'var(--mute)'}),y=24;
  LAYER.forEach((r,i)=>{g+=box(2,y,rw,h,r[2],16)+T(12,y+20,r[0],{fs:13})+T(w-12,y+20,r[1],{a:'end',fs:13,w:700});if(i<LAYER.length-1)g+=D.arrow(w/2,y+h,w/2,y+s-1);y+=s});
  e.innerHTML=D.svg(w,y-6,g,LAYER.map(r=>r[0]+': lessons '+r[1]).join('; '))}

function still(){
  put('l0-pf','bars',{bars:[{name:'loop on the processor',us:58.3,kind:'host'},{name:'the card, numbers already there',us:4.45,kind:'calculate'},{name:'the card, with both copies',us:447,kind:'copy'}]});
  indep();
  put('l0-wf','bars',{bars:[{name:'one core, 1 chain',us:G.core,kind:'host'},{name:'one thread, 1 chain',us:G.one,kind:'calculate'},{name:num(261120)+' threads, '+num(261120)+' chains',us:G.all,kind:'calculate'}]});
  const a=G.copyThere,b=a+G.kernel,c=b+G.copyBack;put('l0-mf','timeline',{rows:['copy','card'],segments:[{row:0,from:0,to:Math.round(a),text:'x: '+Math.round(a)+' µs',kind:'copy'},{row:1,from:Math.round(a),to:Math.round(b),text:'launch, kernel, waiting: '+Math.round(G.kernel)+' µs',kind:'kernel'},{row:0,from:Math.round(b),to:Math.round(c),text:'y: '+Math.round(G.copyBack)+' µs',kind:'copy'}]},600);
  cross();grid();layer()}
still();RD.onRender(still);
const a=RD.anim({card:'l0-lc',ctl:'l0-lk',n:7,ms:4400,label:'Step through the loop and the launch',list:'sx-l0-l',draw:launch});
RD.onResize(()=>{still();a.redraw()});

// a part in the strip opens its card on the course map, from any tab
el('l0-strip').addEventListener('click',e=>{const x=e.target.closest('a');if(!x)return;e.preventDefault();
  const to=el(x.getAttribute('href').slice(1)),t=document.querySelector('#tabs button[data-t="t-read"]');if(t.getAttribute('aria-selected')!=='true')t.click();to.scrollIntoView({block:'start'})});
})();
