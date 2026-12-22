// ---- Lesson 0 (Reading tab): the figures. Three-word numbers are computed here by MW (world/world.js); the grown model's and the repeated
// updates come from M0D (22_js_m0_data.js, written by src/lesson0/l0_numbers.py). Drawings by MWD (world/world_draw.js).
(function(){
const M=window.MW,D=window.MWD,G=window.M0D;if(!M||!D||!G||!document.getElementById('m0-sf'))return;
D.style();
const el=id=>document.getElementById(id),W=e=>Math.max(250,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e)))),col=v=>v.map(u=>[u]);
const S=2,x=M.x,W0=M.W,z=M.matvec(W0,x),q=M.softmax(z),y=[0,0,1],qy=q.map((v,i)=>v-y[i]),sl=qy.map(g=>x.map(c=>g*c));
const W1=W0.map((r,i)=>r.map((v,j)=>v-.1*sl[i][j])),z1=M.matvec(W1,x),q1=M.softmax(z1),wd=['cat','dog','sat'],INK='var(--ink)',Q='var(--c1)',GR='var(--c2)';
const RED=[],keep=o=>RED.push(RD.anim(o));
// one layout for every step: parts not reached yet stay as faint shapes, so nothing jumps
const faint=(e,ids)=>ids.forEach(i=>{const p=e.querySelector('[data-part="'+i+'"]');if(p)p.setAttribute('opacity','.1')});
const blk=(id,o)=>{const e=el(id);D.draw(e,'blocks',Object.assign({width:W(e)},o));return e};

// 1. scores, one row at a time
keep({card:'m0-sc',ctl:'m0-sk',n:4,ms:4600,label:'Step',list:'sx-m0-s',draw(i){const r=i-1,h=i?[[r]]:[];
  blk('m0-sf',{dim:false,label:'Input, weights and scores',blocks:[{id:'x',title:'x',sub:'words heard',M:col(x),rows:['cats','dogs'],shade:false},
    {id:'W',title:'W',sub:'weights',M:W0,rows:wd,cols:['cats','dogs'],before:'→',color:INK,hl:h},
    {id:'z',title:'z',sub:'scores',M:col(z.map((v,k)=>k<i?v:' ')),rows:wd,before:'→',shade:false,hl:h}]})}});

// 2. softmax
keep({card:'m0-qc',ctl:'m0-qk',n:4,ms:4600,label:'Step',list:'sx-m0-q',draw(i){const ez=z.map(Math.exp),t=ez.reduce((a,b)=>a+b,0);
  const e=blk('m0-qf',{dim:false,label:'Softmax step by step',blocks:[{id:'z',title:'z',sub:'scores',M:col(z),rows:wd,shade:false,lit:i===0},
    {id:'e',title:'e to the score',sub:'always positive',M:col(ez),rows:wd,before:'→',color:Q,lit:i===1},
    {id:'t',title:'total',sub:'all three added',big:D.fmt(t),before:'→',color:INK,lit:i===2},
    {id:'q',title:'q',sub:'each ÷ total',M:col(q),rows:wd,bars:true,before:'→',color:Q,lit:i===3}]});
  faint(e,['e','t','q'].slice(i))}});

// 3. the loss curve
function lossFig(){const e=el('m0-lf');D.draw(e,'plot',{width:W(e),height:300,xr:[0,1],yr:[0,5],fns:[{f:v=>v>0?-Math.log(v):NaN,color:'var(--bad)'}],
  xLabel:'probability given to the word that came',yLabel:'loss',hlines:[{y:Math.log(3),label:'even guess 1.099'}],
  points:wd.map((w,i)=>({x:q[i],y:-Math.log(q[i]),label:w+' '+D.fmt(-Math.log(q[i])),color:Q,dir:[1,-1]})),label:'The loss against the probability of the word that came'})}

// 4. one weight's slope; then all six
const lossAt=v=>-Math.log(M.softmax(M.matvec([W0[0],W0[1],[1,v]],x))[S]);
function slopeFig(){const e=el('m0-gf');D.draw(e,'plot',{width:W(e),height:250,xr:[-4,3],yr:[0,4.6],fns:[{f:lossAt,color:INK}],
  xLabel:'sat\'s dog weight',yLabel:'loss',tangents:[{x:-2,y:lossAt(-2),slope:qy[2],span:3.6,label:'slope −0.910'}],points:[{x:-2,y:lossAt(-2),label:'now: −2, loss 2.408',dir:[1,-1]}],label:'The loss as one weight changes, with its slope at the present weight'})}
function sixFig(){blk('m0-hf',{label:'Each word\'s q minus y times each count gives the six slopes',blocks:[{title:'q − y',sub:'one per word',M:col(qy),rows:wd,color:GR},
    {title:'counts x',sub:'heard',M:[x],cols:['cats','dogs'],before:'×',shade:false},{title:'slopes',sub:'one per weight',M:sl,rows:wd,cols:['cats','dogs'],before:'=',color:GR}]})}

// 5. the update, and the prediction again
keep({card:'m0-uc',ctl:'m0-uk',n:5,ms:5200,label:'Step',list:'sx-m0-u',draw(i){
  const e=blk('m0-uf',{dim:false,label:'Old weights minus a tenth of the slopes, then the new prediction',blocks:[{id:'W',title:'old W',sub:'weights',M:W0,rows:wd,cols:['cats','dogs'],color:INK,lit:i===0},
    {id:'s',title:'0.1 × slope',sub:'to take away',M:sl.map(r=>r.map(v=>.1*v)),before:'−',color:GR,cols:['cats','dogs'],lit:i===0},
    {id:'n',title:'new W',sub:'weights',M:W1,rows:wd,cols:['cats','dogs'],before:'=',color:INK,lit:i===1},
    {id:'z',title:'new z',sub:'scores',M:col(z1),rows:wd,newRow:true,rowLabel:'The same prediction, with the new weights',shade:false,lit:i===2},
    {id:'q',title:'new q',sub:'probabilities',M:col(q1),rows:wd,bars:true,before:'→',color:Q,lit:i===3},
    {id:'l',title:'new loss',sub:'was 2.408',big:D.fmt(-Math.log(q1[S])),before:'→',color:'var(--bad)',lit:i===4}]});
  faint(e,['n','z','q','l'].slice(i))}});
function repFig(){const e=el('m0-rf');D.draw(e,'plot',{width:W(e),height:210,xr:[0,20],xTicks:[0,5,10,15,20],yr:[0,2.6],lines:[{pts:G.repeat.slice(0,21).map((v,k)=>[k,v]),color:'var(--bad)',dots:true}],xLabel:'updates made',yLabel:'loss',
  points:[{x:1,y:G.repeat[1],label:'1.773',color:'var(--bad)'},{x:10,y:G.repeat[10],label:'0.198',color:'var(--bad)'}],label:'Loss after each of twenty updates'})}

// 7. the grown model
function grown(){const b=(id,t)=>{const e=el(id);D.draw(e,'bars',{width:W(e),names:t.map(r=>r[0]),values:t.map(r=>r[1]),max:.5,label:'Likeliest next words'})};
  b('m0-b1',G.little);b('m0-b2',G.lily);const e=el('m0-b3');D.draw(e,'bars',{width:W(e),names:['untrained','word frequencies','trained'],series:[{name:'',values:G.losses,color:'var(--bad)'}],label:'Average loss on held-out stories'})}

// 8. the trace with the parts of the course; badges as in MWD.PART_AT
const LIT=[[],['x','z'],['gz','gW'],['W'],['newW'],['q','y'],['loss'],['q']];
keep({card:'m0-pc',ctl:'m0-pk',n:8,ms:5200,label:'Part',list:'sx-m0-p',draw(i){const e=el('m0-pf');
  e.innerHTML=D.model({width:W(e),parts:true,lit:LIT[i]}).replace('(q − y) xᵀ','slopes').replace('gradient for z','one per score').replace('gradient for W','one per weight').replace('0.1 × gradient','0.1 × slopes')}});

const all=()=>{lossFig();slopeFig();sixFig();repFig();grown()};
RD.onRender(all);RD.onResize(()=>{all();RED.forEach(a=>a.redraw())});all();
// a part in the strip opens its card on the course map, from any tab
document.getElementById('m0-strip').addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();
  const t=document.getElementById(a.getAttribute('href').slice(1)),b=document.querySelector('#tabs button[data-t="t-read"]');if(b.getAttribute('aria-selected')!=='true')b.click();t.scrollIntoView({block:'start'})});
})();
