// ---- MWD: the shared drawings of the Math course (src/world/README.md). Needs world.js (MW) for model() only. No libraries. ----
// Every function returns a string (SVG, or HTML for strip and courseMap); MWD.draw(el, kind, o) draws at the element's measured width.
// Colours are the page theme's CSS variables; the seven part colours (--mw-p1 to --mw-p7) are added here for light and dark.
// Meaning of colours in every figure: model q --c1, truth p and y --c3, gradient --c2, rival --c4.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),r1=x=>Math.round(x*10)/10,arr=v=>v===undefined||v===null?[]:Array.isArray(v)?v:[v];
// a number as a reader wants it: exact short decimals as they are (2, 0.5), otherwise d decimals (default 3), a true minus sign
function fmt(v,d){if(typeof v==='string')return v;if(!isFinite(v))return isNaN(v)?'nan':v<0?'−∞':'∞';d=d===undefined?3:d;let s=Math.abs(v-Math.round(v))<1e-9?String(Math.round(v)):v.toFixed(d);if(s.includes('.')&&Math.abs(+s-v)<1e-9)s=s.replace(/0+$/,'');return s.replace(/^-/,'−').replace(/^−(0(\.0*)?)$/,'$1')}
const COURSE={
 parts:[
  {n:1,name:'The language',question:'How do you write down what the model does?',after:'read a formula as a loop, score one word against another, and follow the shapes through a layer',lessons:[0,1,2,3]},
  {n:2,name:'Learning',question:'Which way should each weight move?',after:'derive a gradient, write your own autograd, and find the bug when a gradient is wrong',lessons:[4,5,6]},
  {n:3,name:'What is inside a matrix',question:'What can the model\'s weights do, and how much of them matters?',after:'say what a matrix can reach, what it does when applied again and again, and how small it could be made',lessons:[7,8,9]},
  {n:4,name:'Going downhill',question:'How big a step can the update take?',after:'explain why a step size blows up, why training is slow in a ravine, and what momentum and curvature change',lessons:[10,11]},
  {n:5,name:'Uncertainty',question:'What do the probabilities mean, and is a better score real?',after:'say why the loss is what it is, how low it can go, and whether an improvement is more than luck',lessons:[12,13,14,15,16,17]},
  {n:6,name:'On a real computer',question:'Why can correct maths give a wrong number?',after:'write a loss that never overflows, and track a NaN to its first cause',lessons:[18]},
  {n:7,name:'Models that sample',question:'How do you train a model that rolls dice or hides a cause?',after:'take a gradient through a random draw, derive the ELBO, and follow the maths of a diffusion paper',lessons:[19,20,21]}],
 lessons:[
  {n:0,title:'Topic: math',question:'What maths happens when a model guesses a word and learns from it?',slogan:'A model is arithmetic you can follow.'},
  {n:1,title:'Functions, exponentials and logs',question:'How do you read a formula, and why is log everywhere in ML?',slogan:'Log turns products into sums.'},
  {n:2,title:'Vectors: length, angle and similarity',question:'What does it mean for two words to be close?',slogan:'A dot product is a score.'},
  {n:3,title:'Matrices: shapes, products and maps',question:'What does a weight matrix do to its input?',slogan:'A matrix is a function you can store.'},
  {n:4,title:'Derivatives and gradients',question:'Which way should each weight move?',slogan:'The gradient is one slope per weight.'},
  {n:5,title:'Backprop: build your own autograd',question:'How does one backward pass find every slope?',slogan:'Local slopes, multiplied backwards.'},
  {n:6,title:'Matrix gradients: Jacobians and vector-Jacobian products',question:'How do you derive a layer\'s gradient without writing every index?',slogan:'The gradient has the weight\'s shape.'},
  {n:7,title:'Rank, projections and least squares',question:'What can a matrix reach, and what is the best answer when it cannot?',slogan:'The error is perpendicular.'},
  {n:8,title:'Eigenvectors and symmetric matrices',question:'What happens when a matrix is applied again and again?',slogan:'Along an eigenvector, a matrix is a number.'},
  {n:9,title:'The SVD: low rank and conditioning',question:'How much of a big matrix do you need to keep?',slogan:'Every matrix is rotate, stretch, rotate.'},
  {n:10,title:'Gradient descent: curvature and step size',question:'How big a step can you take before training blows up?',slogan:'Curvature sets the speed limit.'},
  {n:11,title:'Convexity, constraints and second-order methods',question:'When is the bottom guaranteed, and what if some answers are not allowed?',slogan:'A multiplier is the price of a constraint.',wider:true},
  {n:12,title:'Probability from zero',question:'What do the model\'s numbers between 0 and 1 mean?',slogan:'Expectation is a weighted average.'},
  {n:13,title:'Maximum likelihood: where losses come from',question:'Why is the training loss this formula and not another?',slogan:'A loss is a belief about noise.'},
  {n:14,title:'Entropy, cross-entropy and KL',question:'How wrong is the model, in bits, and how low can the loss go?',slogan:'Loss = the floor + your mistake.'},
  {n:15,title:'Mutual information and contrastive bounds',question:'How much does one thing tell you about another?',slogan:'You cannot certify more than ln N.',wider:true},
  {n:16,title:'Averages and error bars',question:'How far can you trust an average loss?',slogan:'Four times the data, half the error.'},
  {n:17,title:'Is the improvement real? Tests and power',question:'A rival model scored higher: is it better?',slogan:'Decide the sample size before you look.'},
  {n:18,title:'Floating point and stable code',question:'Why did correct maths give NaN?',slogan:'Right formula, wrong order.'},
  {n:19,title:'Sampling, and gradients through randomness',question:'How do you train through a dice roll?',slogan:'Move the dice outside the function.'},
  {n:20,title:'Latent variables and the ELBO',question:'How do you fit a model whose key variable you never see?',slogan:'The bound is the evidence minus the gap.'},
  {n:21,title:'The maths of diffusion and flows',question:'Why does learning to remove noise give a generator?',slogan:'Predicting the noise is predicting the score.',wider:true},
  {n:22,title:'Math for ML: the map, and how to read a paper',question:'Now that you know the pieces, which one does this paper or bug need?',slogan:'',last:true}]};
const partOf=l=>COURSE.parts.find(p=>p.lessons.includes(l)),place=l=>{const p=partOf(l);return p?'Part '+p.n+', '+p.name+': lesson '+l+' of 22':'Lesson '+l+' of 22, read last'};

function style(){if(typeof document==='undefined'||document.getElementById('mwd-style'))return;const st=document.createElement('style');st.id='mwd-style';
  const L=['#2f6fb5','#3f8a3c','#8a5cb8','#c4406e','#b08a1e','#0f9184','#c8692c'],D=['#5f9fe0','#4fa84f','#a37bd6','#e0608a','#b8942f','#1fa899','#d9773f'],v=a=>a.map((c,i)=>'--mw-p'+(i+1)+':'+c).join(';');
  st.textContent=':root{'+v(L)+';--mw-on:#fff}@media (prefers-color-scheme:dark){:root{'+v(D)+';--mw-on:#121519}}'+
  '.mwd text{font-family:inherit}.mwd .hl{paint-order:stroke;stroke:var(--card);stroke-width:3.5px;stroke-linejoin:round}.mwd .it{font-style:italic;font-family:"Cambria Math","STIX Two Math",Cambria,Georgia,serif}'+
  '.mwd-sw{container-type:inline-size;margin:10px 0}.mwd-s{display:flex;gap:3px;list-style:none;margin:0;padding:0;font-size:12.5px;line-height:1.3}.mwd-s li{display:flex;align-items:center;justify-content:center;gap:6px;min-width:0;margin:0;padding:5px 7px;border-radius:7px;background:var(--soft);color:var(--mute);border-bottom:3px solid var(--pc);white-space:nowrap;flex:1 1 auto}'+
  '.mwd-s a{color:inherit;text-decoration:none;display:contents}.mwd-s li.on{background:color-mix(in srgb,var(--pc) 18%,var(--card));color:var(--ink);font-weight:600}.mwd-s .n{font-weight:700}@container (max-width:917px){.mwd-s li:not(.on) .nm{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.mwd-s li.on{flex-grow:3}}'+
  '.mwd-map{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;margin:14px 0}.mwd-map .pt{border:1px solid var(--line);border-top:4px solid var(--pc);border-radius:10px;background:var(--card);padding:12px 14px;min-width:0}.mwd-map .pt.on{box-shadow:0 0 0 2px var(--pc)}'+
  '.mwd-map h4{display:flex;align-items:center;gap:8px;margin:0;font-size:16px;line-height:1.3}.mwd-no{display:inline-grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:var(--pc);color:var(--mw-on);font-size:12.5px;font-weight:700}'+
  '.mwd-map p{margin:5px 0 0;font-size:13.5px;line-height:1.45}.mwd-map .af{color:var(--mute)}.mwd-map ol{list-style:none;margin:8px 0 0;padding:0}.mwd-map li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:0 6px;margin:0;padding:6px 0;border-top:1px solid var(--line);font-size:13.5px;line-height:1.4}'+
  '.mwd-map li>b{color:var(--mute);font-weight:600;text-align:right}.mwd-map li a{color:var(--acc);font-weight:600;text-decoration:none}.mwd-map li .q{color:var(--mute);display:block}.mwd-map .w{font-size:11.5px;border:1px solid var(--line);border-radius:99px;padding:0 7px;color:var(--mute);white-space:nowrap}.mwd-map li.cur{background:color-mix(in srgb,var(--pc) 12%,var(--card))}';
  (document.head||document.documentElement).appendChild(st)}
const tw=(s,fs)=>{let w=0;for(const c of String(s))w+=/[il.,'|! ]/.test(c)?.3:/[mwMW]/.test(c)?.86:/[A-Z0-9−+=]/.test(c)?.62:.54;return w*(fs||12)};   // estimated text width
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,b,label)=>'<svg class="mwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';
const line=(x1,y1,x2,y2,c,w,dash,op)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="'+(dash===true?'5 4':dash)+'"':'')+(op?' opacity="'+op+'"':'')+' stroke-linecap="round"/>';
function arrow(x1,y1,x2,y2,c,w,dash){const a=Math.atan2(y2-y1,x2-x1),z=5+1.8*w,l=Math.hypot(x2-x1,y2-y1);if(l<1)return '';const k=Math.min(z,l*.7),bx=x2-k*.8*Math.cos(a),by=y2-k*.8*Math.sin(a),h=.45;
  return line(x1,y1,bx,by,c,w,dash)+'<path d="M'+r1(x2)+' '+r1(y2)+'L'+r1(x2-k*Math.cos(a-h))+' '+r1(y2-k*Math.sin(a-h))+'L'+r1(x2-k*Math.cos(a+h))+' '+r1(y2-k*Math.sin(a+h))+'Z" fill="'+c+'"/>'}
// puts a label near a point where it covers the least: other labels, given line segments, the frame
function placer(x0,y0,x1,y1){const boxes=[],segs=[];
  const cut=(b,s)=>{const n=24;let c=0;for(let i=0;i<=n;i++){const x=s[0]+(s[2]-s[0])*i/n,y=s[1]+(s[3]-s[1])*i/n;if(x>b[0]&&x<b[2]&&y>b[1]&&y<b[3])c++}return c};
  return{seg:(a,b,c,d)=>segs.push([a,b,c,d]),box:b=>boxes.push(b),at(x,y,s,o){o=o||{};const fs=o.fs||13,w=tw(s,fs)+4,h=fs*1.15,g=o.gap||9,dir=o.dir||[1,-1];let best=null;
    for(const k of [1,1.8,2.8,3.8])for(const[dx,dy]of[[1,-1],[1,0],[1,1],[0,-1],[0,1],[-1,-1],[-1,0],[-1,1]]){const cx=x+dx*(g*k+w/2),cy=y+dy*(g*k*.8+h/2),b=[cx-w/2,cy-h/2,cx+w/2,cy+h/2];let c=(k-1)*3-(dx*dir[0]+dy*dir[1])*1.5;
      c+=200*(Math.max(0,x0-b[0])+Math.max(0,b[2]-x1)+Math.max(0,y0-b[1])+Math.max(0,b[3]-y1));for(const q of boxes){const ix=Math.min(b[2],q[2])-Math.max(b[0],q[0])+3,iy=Math.min(b[3],q[3])-Math.max(b[1],q[1])+2;if(ix>0&&iy>0)c+=250+ix*iy}
      for(const q of segs)c+=cut(b,q)*2.5;if(!best||c<best.c)best={c,b,cx,cy}}
    boxes.push(best.b);return T(best.cx,best.cy+fs*.35,s,{a:'middle',fs,w:o.w||600,fill:o.fill,cls:'hl'+(o.it?' it':'')})}}}

// ---- blocks in a row, wrapped to the width: matrices, bars, a number, with an arrow or a sign between them. The model diagram and matrix equations use it.
// block: {id, title, sub, M (rows), rows, cols (labels), color, digits, hl ([[i,j]..]), bars:true (M is one column, drawn as probability bars), big (one number), before ('→', '=', '×', '+' or a word for the arrow), newRow, shade, parts:[n]}
const signCol=(v,m)=>v<0?'var(--c2)':'var(--c1)';
function blockSize(b,k){const cell=b.cell||(b.bars||!b.M?0:Math.max(30,8+Math.max(...b.M.map(r=>Math.max(...r.map(v=>tw(fmt(v,b.digits),12)))),0)))*k,lab=b.rows?Math.max(...b.rows.map(s=>tw(s,12)))+7:0,ch=26*k,head=b.sub?36:20,ct=b.cols?15:0;
  const nr=b.M?b.M.length:0,nc=b.M?b.M[0].length:0,body=b.big!==undefined?Math.max(56,tw(b.big,20)+18):b.bars?110*k:nc*cell;
  return{cell,lab,ch,head,ct,body,w:Math.max(lab+body,lab+tw(b.title||'',14)+(arr(b.parts).length*19),lab+tw(b.sub||'',11.5))+2,h:head+ct+(b.big!==undefined?ch*1.5:nr*ch)}}
function drawBlock(b,s,x,y,dim){const c=b.color||'var(--c1)',lit=b.lit;let g='',x0=x+s.lab,y0=y+s.head+s.ct,cx=x0+s.body/2;
  const tx=x+s.lab;g+=T(tx,y+13,b.title||'',{fs:14,w:700});if(b.sub)g+=T(tx,y+28,b.sub,{fs:11.5,fill:'var(--mute)'});
  arr(b.parts).forEach((n,i)=>{const px=tx+tw(b.title||'',14)+14+i*19;g+='<circle cx="'+r1(px)+'" cy="'+r1(y+8.5)+'" r="8" fill="var(--mw-p'+n+')"/>'+T(px,y+12.5,n,{a:'middle',fs:11,w:700,fill:'var(--mw-on)'})});
  if(b.big!==undefined){g+='<rect x="'+r1(x0)+'" y="'+r1(y0)+'" width="'+r1(s.body)+'" height="'+r1(s.ch*1.5)+'" rx="7" fill="'+c+'" fill-opacity=".14" stroke="'+c+'" stroke-width="'+(lit?2.5:1)+'"/>'+T(cx,y0+s.ch*.75+7,b.big,{a:'middle',fs:20,w:700})}
  else{const m=Math.max(...b.M.map(r=>Math.max(...r.map(v=>typeof v==='number'?Math.abs(v):0))),1e-12);
    if(b.cols)b.cols.forEach((t,j)=>{g+=T(x0+(j+.5)*s.cell,y0-4,t,{a:'middle',fs:11,fill:'var(--mute)'})});
    b.M.forEach((r,i)=>{const yy=y0+i*s.ch;if(b.rows)g+=T(x0-6,yy+s.ch/2+4,b.rows[i],{a:'end',fs:12,fill:'var(--mute)'});
      if(b.bars){const v=r[0],tx2=x0+Math.max(2,v*(s.body-42));g+='<rect x="'+r1(x0)+'" y="'+r1(yy+4)+'" width="'+r1(Math.max(2,v*(s.body-42)))+'" height="'+r1(s.ch-8)+'" rx="3" fill="'+c+'"/>'+T(tx2+5,yy+s.ch/2+4,fmt(v,b.digits),{fs:12,w:600})}
      else r.forEach((v,j)=>{const on=arr(b.hl).some(q=>q[0]===i&&(q[1]===j||q[1]===undefined));g+='<rect x="'+r1(x0+j*s.cell)+'" y="'+r1(yy)+'" width="'+r1(s.cell)+'" height="'+r1(s.ch)+'" fill="'+(b.shade===false?'var(--card)':b.shade==='sign'?signCol(v):c)+'" fill-opacity="'+(b.shade===false?1:(.07+.3*Math.abs(typeof v==='number'?v:0)/m).toFixed(2))+'" stroke="var(--line)"/>'+T(x0+(j+.5)*s.cell,yy+s.ch/2+4.2,fmt(v,b.digits),{a:'middle',fs:12,w:on?700:400});
        if(on)g+='<rect x="'+r1(x0+j*s.cell+1.5)+'" y="'+r1(yy+1.5)+'" width="'+r1(s.cell-3)+'" height="'+r1(s.ch-3)+'" fill="none" stroke="var(--acc)" stroke-width="2.5" rx="3"/>'})});
    const bh=b.M.length*s.ch;if(!b.bars)g+='<rect x="'+r1(x0)+'" y="'+r1(y0)+'" width="'+r1(s.body)+'" height="'+r1(bh)+'" fill="none" stroke="'+c+'" stroke-width="'+(lit?2.6:1.3)+'" rx="3"/>';
    else if(lit)g+='<rect x="'+r1(x0-3)+'" y="'+r1(y0)+'" width="'+r1(s.body+6)+'" height="'+r1(bh)+'" fill="none" stroke="'+c+'" stroke-width="2.6" rx="5"/>'}
  return '<g'+(b.id?' data-part="'+esc(b.id)+'"':'')+(dim?' opacity=".32"':'')+'>'+g+'</g>'}
function blocks(o){style();const W=o.width||360,bs=o.blocks;const gapOf=b=>!b.before?0:b.before==='→'?30:b.before==='and'?34:b.before.length>1?tw(b.before,11.5)+18:24;
  const pack=k=>{const rows=[];let r=null;bs.forEach((b,i)=>{const s=blockSize(b,k),g=r&&!b.newRow?gapOf(b)+(b.before?0:16):0;if(!r||b.newRow||r.w+g+s.w>W-4){r={w:0,items:[]};rows.push(r);r.items.push({b,s,g:0,wrapped:i>0&&!b.newRow});r.w=s.w+(i>0&&b.before&&!b.newRow?gapOf(b):0)}else{r.items.push({b,s,g});r.w+=g+s.w}});return rows};
  let k=1,rows=pack(1);for(const t of [1.45,1.3,1.15]){const q=pack(t);if(q.length===rows.length&&q.every(r=>r.w<=W-4)){k=t;rows=q;break}}
  let y=2,b='';const any=bs.some(q=>q.lit);
  rows.forEach(r=>{const h=Math.max(...r.items.map(i=>i.s.h));let x=o.align==='left'?2:(W-r.w)/2;
    if(r.items[0].b.rowLabel){b+=T(Math.max(2,Math.min(x,W-tw(r.items[0].b.rowLabel,12)-4)),y+12,r.items[0].b.rowLabel,{fs:12,w:600,fill:'var(--mute)'});y+=20}
    r.items.forEach((it,i)=>{const q=it.b;if(q.before&&(i>0||it.wrapped)){const g=gapOf(q),my=y+Math.max(...r.items.map(v=>v.s.head+v.s.ct+(v.s.h-v.s.head-v.s.ct)/2));
        if(q.before==='and')b+=T(x+g/2,my+4,'and',{a:'middle',fs:12,fill:'var(--mute)'});else if(q.before.length===1&&q.before!=='→')b+=T(x+g/2,my+6,q.before,{a:'middle',fs:18,fill:'var(--mute)'});else{b+=arrow(x+5,my,x+g-5,my,'var(--mute)',1.6);if(q.before!=='→')b+=T(x+g/2,my-8,q.before,{a:'middle',fs:11.5,fill:'var(--mute)'})}x+=g}
      else if(i>0)x+=it.g;
      b+=drawBlock(q,it.s,x,q.big!==undefined?y+(h-it.s.h)/2:y,any&&!q.lit&&o.dim!==false);x+=it.s.w});
    y+=h+18});
  return svg(W,y-12,b,o.label||'Matrices')}
const matrix=o=>blocks({width:o.width,align:o.align,label:o.label||(o.title||'A matrix'),blocks:[Object.assign({},o,{width:undefined})]});
// a large matrix as coloured cells without numbers: {M, width, rowLabel, colLabel, maxCell}: blue positive, orange negative, stronger = larger
function heat(o){style();const W=o.width||360,n=o.M.length,m=o.M[0].length,L0=o.rows?Math.max(...o.rows.map(s=>tw(s,12)))+8:4,c=Math.min(o.maxCell||26,(W-L0-6)/m),ch=Math.max(o.rows?15:3,Math.min(c,o.maxCell||26)),mx=o.max||Math.max(...o.M.map(r=>Math.max(...r.map(Math.abs)))),tp=o.colLabel?20:4;let b='';
  if(o.colLabel)b+=T(L0,13,o.colLabel,{fs:12,fill:'var(--mute)'});
  o.M.forEach((r,i)=>{if(o.rows)b+=T(L0-6,tp+i*ch+ch/2+4,o.rows[i],{a:'end',fs:12});r.forEach((v,j)=>{b+='<rect x="'+r1(L0+j*c)+'" y="'+r1(tp+i*ch)+'" width="'+(c+.3).toFixed(1)+'" height="'+(ch-(o.rows?1:-.3)).toFixed(1)+'" fill="'+signCol(v)+'" fill-opacity="'+Math.min(1,Math.abs(v)/mx).toFixed(2)+'"><title>'+esc((o.rows?o.rows[i]+', ':'')+'entry '+(j+1)+': '+fmt(v))+'</title></rect>'})});
  return svg(W,tp+n*ch+4,b,o.label||'A matrix as coloured cells')}

// ---- the model as a diagram, computed from MW. o: {stage:'one'|'two', x, W | W1, W2, y, step, lit (ids), show:'forward'|'all', parts (true: marks where each part of the course lives), digits}
// ids, one: x W z q y loss gz gW newW; two: x W1 h W2 z q y loss gz gW2 gW1
const PART_AT={x:1,z:1,W:3,W1:3,W2:3,q:[5,7],y:5,loss:6,gz:2,gW:2,gW1:2,gW2:2,newW:4};
function model(o){o=o||{};const M=root.MW,wd=M.WORDS,two=o.stage==='two',x=o.x||M.x,y=o.y===undefined?M.y:o.y,Ws=two?[o.W1||M.W1,o.W2||M.W2]:[o.W||M.W],t=M.oneHot(y,3),f=M.forward(x,Ws),q=M.softmax(f.z),b=M.backward(x,Ws,t),col=v=>v.map(u=>[u]),st=o.step===undefined?.1:o.step,sm=(o.width||360)<420;
  const B=[{id:'x',title:'x',sub:'input',M:col(x),rows:['cats','dogs'],shade:false}],u=['unit 1','unit 2','unit 3'];
  if(two)B.push({id:'W1',title:'W₁',sub:'weights',M:Ws[0],before:'→',color:'var(--ink)'},{id:'h',title:'h',sub:'hidden layer',M:col(f.inputs[1]),before:'ReLU',shade:false},{id:'W2',title:'W₂',sub:'weights',M:Ws[1],rows:wd,before:'→',color:'var(--ink)'});
  else B.push({id:'W',title:'W',sub:'weights',M:Ws[0],rows:wd,before:'→',color:'var(--ink)'});
  B.push({id:'z',title:'z',sub:'scores',M:col(f.z),rows:wd,before:'→',shade:false},{id:'q',title:'q',sub:'probabilities',M:col(q),rows:wd,bars:true,before:'softmax'},{id:'y',title:'y',sub:'true word',M:col(t),rows:wd,color:'var(--c3)',before:'and',shade:false},{id:'loss',title:'loss',sub:'−ln q('+wd[y]+')',big:fmt(-Math.log(q[y])),color:'var(--bad)',before:'→'});
  if(o.show!=='forward'){const g={color:'var(--c2)',before:'→'};B.push(Object.assign({id:'gz',title:'q − y',sub:'gradient for z',M:col(M.sub(q,t)),rows:wd,newRow:true,rowLabel:'Backwards: which way each number should move'},g));
    if(two)B.push(Object.assign({id:'gW2',title:'(q − y) hᵀ',sub:'gradient for W₂',M:b.grads[1]},g),Object.assign({id:'gW1',title:'gradient for W₁',sub:'back through ReLU',M:b.grads[0]},g));
    else B.push(Object.assign({id:'gW',title:'(q − y) xᵀ',sub:'gradient for W',M:b.grads[0]},g),{id:'newW',title:'new W',sub:'W − '+st+' × gradient',M:M.update(Ws,b.grads,st)[0],before:'→',color:'var(--ink)'})}
  const lit=arr(o.lit);B.forEach(k=>{k.lit=lit.includes(k.id);k.digits=o.digits===undefined?(sm&&k.M&&k.M[0].length>2?2:3):o.digits;if(o.parts)k.parts=PART_AT[k.id]});
  return blocks({width:o.width,blocks:B,dim:o.dim,label:o.label||'The '+(two?'two-layer':'three-word')+' model: '+(o.show==='forward'?'one prediction':'one prediction and one update')})}

// ---- the seven parts on one line. o: {lesson | part, href: n => address of a part's first lesson}. On a narrow page the other parts keep only their number.
function strip(o){style();o=o||{};const on=o.part||(o.lesson!==undefined&&partOf(o.lesson)?partOf(o.lesson).n:0);
  return '<div class="mwd-sw"><ol class="mwd-s" aria-label="The seven parts of the course">'+COURSE.parts.map(p=>{const i='<span class="n">'+p.n+'</span><span class="nm">'+esc(p.name)+'</span>',h=o.href&&o.href(p.n);
    return '<li style="--pc:var(--mw-p'+p.n+')"'+(p.n===on?' class="on" aria-current="true"':'')+' title="Part '+p.n+': '+esc(p.name)+'">'+(h?'<a href="'+esc(h)+'">'+i+'</a>':i)+'</li>'}).join('')+'</ol></div>'}
// ---- the course map grouped by part. o: {href: n => address, time: n => '25 min', lesson (the current one)}
function courseMap(o){style();o=o||{};const les=n=>{const l=COURSE.lessons[n],h=o.href&&o.href(n),t=o.time&&o.time(n);
    return '<li'+(o.lesson===n?' class="cur"':'')+'><b>'+n+'</b><span>'+(h?'<a href="'+esc(h)+'">'+esc(l.title)+'</a>':'<strong>'+esc(l.title)+'</strong>')+(l.wider?' <span class="w">wider</span>':'')+(t?' <span class="w">'+esc(t)+'</span>':'')+'<span class="q">'+esc(l.question)+'</span></span></li>'};
  return '<div class="mwd-map">'+COURSE.parts.map(p=>'<div class="pt'+(o.part===p.n?' on':'')+'" style="--pc:var(--mw-p'+p.n+')"><h4><span class="mwd-no">'+p.n+'</span>'+esc(p.name)+'</h4><p>'+esc(p.question)+'</p><p class="af">After it you can '+esc(p.after)+'.</p><ol>'+p.lessons.map(les).join('')+'</ol></div>').join('')+
    '<div class="pt" style="--pc:var(--mute)"><h4>Read last</h4><p>The whole course on one page, for coming back to.</p><ol>'+les(22)+'</ol></div></div>'}

const nice=(a,b,n)=>{const r=(b-a)/n,p=Math.pow(10,Math.floor(Math.log10(r))),s=[1,2,2.5,5,10].find(k=>k*p>=r*.999)*p,out=[];for(let v=Math.ceil(a/s-1e-9)*s;v<=b+s*1e-9;v+=s)out.push(Math.abs(v)<s*1e-9?0:+v.toPrecision(12));return out};
// ---- a plane with equal scales. o: {width, height, xr:[a,b], yr:[a,b], items, map (2 x 2 matrix: draws where it sends the grid)}
// items: {vec:[x,y], from, label, color, dash, w} {pt:[x,y], label, color, r} {line:[px,py,dx,dy], label, color, dash} {seg:[x1,y1,x2,y2], ...} {poly:[[x,y]..], color, label} {angle:[a,b], r, label} {square:[at,a,b]} (a right angle)
function plane(o){style();const W=o.width||360,xr=o.xr||[-3,3],yr=o.yr||[-3,3],u=Math.min((W-(o.yLabel?66:46))/(xr[1]-xr[0]),(o.height||440)/(yr[1]-yr[0])),pw=u*(xr[1]-xr[0]),ph=u*(yr[1]-yr[0]),x0=(W-pw)/2+(o.yLabel?18:8),y0=10,X=v=>x0+(v-xr[0])*u,Y=v=>y0+(yr[1]-v)*u,id='mwc'+(plane.k=(plane.k||0)+1);
  const step=u>=24?1:nice(xr[0],xr[1],6)[1]-nice(xr[0],xr[1],6)[0],P=placer(x0+1,y0+1,x0+pw-1,y0+ph-1);let g='',top='';
  const tk=(a,b)=>{const r=[];for(let v=Math.ceil(a/step)*step;v<=b+1e-9;v+=step)r.push(Math.round(v*1e6)/1e6);return r};
  for(const v of tk(...xr))g+=line(X(v),y0,X(v),y0+ph,'var(--line)',1,0,o.map?.6:0);for(const v of tk(...yr))g+=line(x0,Y(v),x0+pw,Y(v),'var(--line)',1,0,o.map?.6:0);
  if(o.map){const A=o.map,R=Math.ceil(Math.max(...xr.map(Math.abs),...yr.map(Math.abs))*2);for(let v=-R;v<=R;v++){g+=line(X(A[0][0]*v-A[0][1]*R),Y(A[1][0]*v-A[1][1]*R),X(A[0][0]*v+A[0][1]*R),Y(A[1][0]*v+A[1][1]*R),'var(--c1)',1,0,.4)+line(X(A[0][1]*v-A[0][0]*R),Y(A[1][1]*v-A[1][0]*R),X(A[0][1]*v+A[0][0]*R),Y(A[1][1]*v+A[1][0]*R),'var(--c1)',1,0,.4)}}
  if(yr[0]<=0&&yr[1]>=0)g+=line(x0,Y(0),x0+pw,Y(0),'var(--mute)',1.2);if(xr[0]<=0&&xr[1]>=0)g+=line(X(0),y0,X(0),y0+ph,'var(--mute)',1.2);
  let ax='';const lx=step*u<24?2:1;tk(...xr).forEach((v,i)=>{if(i%lx===0)ax+=T(X(v),y0+ph+15,fmt(v,1),{a:'middle',fs:11,fill:'var(--mute)'})});tk(...yr).forEach(v=>{ax+=T(x0-6,Y(v)+4,fmt(v,1),{a:'end',fs:11,fill:'var(--mute)'})});
  if(o.xLabel)ax+=T(x0+pw/2,y0+ph+32,o.xLabel,{a:'middle',fs:12,fill:'var(--mute)'});if(o.yLabel)ax+=T(x0-28,y0+ph/2,o.yLabel,{a:'middle',fs:12,fill:'var(--mute)',rot:-90});
  const lab=[];for(const i of o.items||[]){const c=i.color||'var(--c1)',wd=i.w||2.6;
    if(i.poly){g+='<path d="M'+i.poly.map(p=>r1(X(p[0]))+' '+r1(Y(p[1]))).join('L')+'Z" fill="'+c+'" fill-opacity=".16" stroke="'+c+'" stroke-width="1.5"/>';if(i.label){const n=i.poly.length;lab.push([X(i.poly.reduce((s,p)=>s+p[0],0)/n),Y(i.poly.reduce((s,p)=>s+p[1],0)/n),i,[0,0]])}}
    else if(i.vec){const f=i.from||[0,0],a=[X(f[0]),Y(f[1]),X(f[0]+i.vec[0]),Y(f[1]+i.vec[1])];top+=arrow(...a,c,wd,i.dash);P.seg(...a);if(i.label)lab.push([a[2],a[3],i,[Math.sign(i.vec[0]),-Math.sign(i.vec[1])||-1]])}
    else if(i.pt){top+='<circle cx="'+r1(X(i.pt[0]))+'" cy="'+r1(Y(i.pt[1]))+'" r="'+(i.r||5)+'" fill="'+c+'" stroke="var(--card)" stroke-width="2"/>';P.box([X(i.pt[0])-6,Y(i.pt[1])-6,X(i.pt[0])+6,Y(i.pt[1])+6]);if(i.label)lab.push([X(i.pt[0]),Y(i.pt[1]),i,[1,-1]])}
    else if(i.line||i.seg){let q=i.seg;if(i.line){const[a,b,d,e]=i.line,k=2*(xr[1]-xr[0]+yr[1]-yr[0])/Math.hypot(d,e);q=[a-d*k,b-e*k,a+d*k,b+e*k]}g+=line(X(q[0]),Y(q[1]),X(q[2]),Y(q[3]),c,i.w||1.8,i.dash);P.seg(X(q[0]),Y(q[1]),X(q[2]),Y(q[3]));
      if(i.label){let e=[(q[0]+q[2])/2,(q[1]+q[3])/2];if(i.line){for(let t=1;t>=.5;t-=.002){const p=[q[0]+(q[2]-q[0])*t,q[1]+(q[3]-q[1])*t];if(p[0]<xr[1]-(xr[1]-xr[0])*.08&&p[0]>xr[0]+(xr[1]-xr[0])*.08&&p[1]<yr[1]-(yr[1]-yr[0])*.08&&p[1]>yr[0]+(yr[1]-yr[0])*.08){e=p;break}}}lab.push([X(e[0]),Y(e[1]),i,[1,1]])}}
    else if(i.angle){const[a,b]=i.angle.map(v=>Math.atan2(v[1],v[0])),R=i.r||30,d=((b-a+3*Math.PI)%(2*Math.PI))-Math.PI,m=a+d/2;g+='<path d="M'+r1(X(0)+R*Math.cos(a))+' '+r1(Y(0)-R*Math.sin(a))+'A'+R+' '+R+' 0 0 '+(d>0?0:1)+' '+r1(X(0)+R*Math.cos(b))+' '+r1(Y(0)-R*Math.sin(b))+'" fill="none" stroke="'+(i.color||'var(--ink)')+'" stroke-width="1.6"/>';
      if(i.label)lab.push([X(0)+R*Math.cos(m),Y(0)-R*Math.sin(m),Object.assign({fs:12},i,{color:i.color||'var(--ink)'}),[Math.cos(m),-Math.sin(m)]])}
    else if(i.square){const[p,a,b]=i.square,n=v=>{const l=Math.hypot(v[0],v[1]);return[v[0]/l*11/u,v[1]/l*11/u]},e=n(a),f=n(b);g+='<path d="M'+[[p[0]+e[0],p[1]+e[1]],[p[0]+e[0]+f[0],p[1]+e[1]+f[1]],[p[0]+f[0],p[1]+f[1]]].map(v=>r1(X(v[0]))+' '+r1(Y(v[1]))).join('L')+'" fill="none" stroke="var(--ink)" stroke-width="1.4"/>'}}
  const lb=lab.map(l=>P.at(l[0],l[1],l[2].label,{dir:l[3],fs:l[2].fs,fill:'var(--ink)'})).join('');
  return svg(W,y0+ph+(o.xLabel?40:22),'<clipPath id="'+id+'"><rect x="'+r1(x0)+'" y="'+y0+'" width="'+r1(pw)+'" height="'+r1(ph)+'"/></clipPath><g clip-path="url(#'+id+')">'+g+top+'</g>'+ax+lb,o.label||'Vectors in the plane')}

// ---- curves with axes. o: {width, height, xr, yr, logX, logY, xLabel, yLabel, fns:[{f, name, color, dash}], lines:[{pts, name, color, dash, dots}], points:[{x, y, label, color}], tangents:[{x, y, slope, span, color, label}], hlines:[{y, label}], vlines:[{x, label}], areas:[{f, a, b, color}], xTicks, yTicks, digits}
function plot(o){style();const W=o.width||360,sm=W<460,ser=(o.fns||[]).map((s,i)=>Object.assign({i},s)).concat((o.lines||[]).map((s,i)=>Object.assign({i:i+(o.fns||[]).length},s))),PAL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'],lg=v=>Math.log10(v);
  ser.forEach(s=>{s.color=s.color||PAL[s.i%6]});let xr=o.xr,yr=o.yr;const al=[].concat(...(o.lines||[]).map(l=>l.pts));if(!xr)xr=[Math.min(...al.map(p=>p[0])),Math.max(...al.map(p=>p[0]))];
  const fx=o.logX?lg:v=>v,fy=o.logY?lg:v=>v,a=fx(xr[0]),b=fx(xr[1]),inv=t=>o.logX?Math.pow(10,a+(b-a)*t):a+(b-a)*t;
  (o.fns||[]).forEach((f,i)=>{const p=[],n=Math.max(200,Math.round(W/2));for(let k=0;k<=n;k++){const x=inv(k/n),y=f.f(x);p.push([x,y])}ser[i].pts=p});
  if(!yr){const v=[].concat(...ser.map(s=>s.pts.map(p=>p[1]))).filter(isFinite),l=Math.min(...v),h=Math.max(...v);yr=o.logY?[l,h]:[l-(h-l)*.05,h+(h-l)*.07]}
  const c=fy(yr[0]),d=fy(yr[1]);
  const logT=(lo,hi)=>{const r=[];for(let e=Math.floor(lo);e<=Math.ceil(hi);e++)for(const m of hi-lo<1.5?[1,2,5]:[1]){const v=m*Math.pow(10,e);if(lg(v)>=lo-1e-9&&lg(v)<=hi+1e-9)r.push(v)}return r};
  const yt=o.yTicks||(o.logY?logT(c,d):nice(yr[0],yr[1],5)),xt=o.xTicks||(o.logX?logT(a,b):nice(xr[0],xr[1],sm?5:8)),nd=t=>{let k=0;for(const v of t)while(k<5&&Math.abs(v*Math.pow(10,k)-Math.round(v*Math.pow(10,k)))>1e-6)k++;return k},tf=(v,k)=>Math.abs(v)>=1e6?fmt(v/1e6,1)+'M':Math.abs(v)>=1e4?fmt(v/1e3,1)+'k':fmt(v,k),yd=nd(yt),xd=nd(xt);
  const leg=ser.filter(s=>s.name);let ly=0,legs='';if(leg.length>1||o.legend){let lx=4;ly=18;for(const s of leg){const w=tw(s.name,12)+40;if(lx+w>W&&lx>4){lx=4;ly+=18}legs+=line(lx,ly-6,lx+20,ly-6,s.color,2.6,s.dash)+T(lx+26,ly-2,s.name,{fs:12});lx+=w}ly+=6}
  const x0=Math.max(...yt.map(v=>tw(tf(v,yd),11)))+12+(o.yLabel?18:0),y0=ly+10,pw=W-x0-12,ph=(o.height||Math.min(320,Math.max(200,W*.55))),X=v=>x0+(fx(v)-a)/(b-a)*pw,Y=v=>y0+ph-(fy(v)-c)/(d-c)*ph,id='mwc'+(plane.k=(plane.k||0)+1),P=placer(x0+2,y0+1,x0+pw-1,y0+ph-2);
  let g='',s='',ax='';for(const v of yt){ax+=line(x0,Y(v),x0+pw,Y(v),'var(--line)',1)+T(x0-7,Y(v)+4,tf(v,yd),{a:'end',fs:11,fill:'var(--mute)'})}
  let last=-99;for(const v of xt){const w=tw(tf(v,xd),11);if(X(v)-w/2<last+6)continue;last=X(v)+w/2;ax+=line(X(v),y0+ph,X(v),y0+ph+4,'var(--mute)',1)+T(Math.min(X(v),W-w/2-1),y0+ph+16,tf(v,xd),{a:'middle',fs:11,fill:'var(--mute)'})}
  if(yr[0]<0&&yr[1]>0&&!o.logY)ax+=line(x0,Y(0),x0+pw,Y(0),'var(--mute)',1);if(xr[0]<0&&xr[1]>0&&!o.logX)ax+=line(X(0),y0,X(0),y0+ph,'var(--mute)',1);ax+=line(x0,y0+ph,x0+pw,y0+ph,'var(--mute)',1.2);
  if(o.xLabel)ax+=T(x0+pw/2,y0+ph+34,o.xLabel,{a:'middle',fs:12,fill:'var(--mute)'});if(o.yLabel)ax+=T(12,y0+ph/2,o.yLabel,{a:'middle',fs:12,fill:'var(--mute)',rot:-90});
  for(const r of o.areas||[]){const n=80,p=[];for(let k=0;k<=n;k++){const x=r.a+(r.b-r.a)*k/n;p.push(r1(X(x))+' '+r1(Y(r.f(x))))}g+='<path d="M'+r1(X(r.a))+' '+r1(Y(Math.max(0,yr[0])))+'L'+p.join('L')+'L'+r1(X(r.b))+' '+r1(Y(Math.max(0,yr[0])))+'Z" fill="'+(r.color||'var(--c1)')+'" fill-opacity=".22"/>'}
  for(const q of ser){let p='',pen=false,pr=null;for(const[x,y]of q.pts){if(!isFinite(y)||(o.logY&&y<=0)){pen=false;continue}const px=X(x),py=Math.max(-2000,Math.min(4000,Y(y)));p+=(pen?'L':'M')+r1(px)+' '+r1(py);if(pr&&Math.abs(px-pr[0])>0)P.seg(pr[0],pr[1],px,py);pr=[px,py];pen=true}
    s+='<path d="'+p+'" fill="none" stroke="'+q.color+'" stroke-width="'+(q.w||2.2)+'"'+(q.dash?' stroke-dasharray="6 4"':'')+' stroke-linejoin="round"/>';if(q.dots)for(const[x,y]of q.pts)s+='<circle cx="'+r1(X(x))+'" cy="'+r1(Y(y))+'" r="3.6" fill="'+q.color+'"><title>'+esc(fmt(x)+', '+fmt(y))+'</title></circle>'}
  const lab=[];for(const h of o.hlines||[]){s+=line(x0,Y(h.y),x0+pw,Y(h.y),h.color||'var(--mute)',1.6,true);P.seg(x0,Y(h.y),x0+pw,Y(h.y));if(h.label)lab.push([x0+pw-tw(h.label,12)/2-12,Y(h.y),h.label,[0,-1],0])}
  for(const v of o.vlines||[]){s+=line(X(v.x),y0,X(v.x),y0+ph,v.color||'var(--mute)',1.6,true);P.seg(X(v.x),y0,X(v.x),y0+ph);if(v.label)lab.push([X(v.x),y0+14,v.label,[1,0],0])}
  for(const t of o.tangents||[]){const h=(t.span||(xr[1]-xr[0])*.35)/2,e=[X(t.x-h),Y(t.y-h*t.slope),X(t.x+h),Y(t.y+h*t.slope)];s+=line(...e,t.color||'var(--c2)',2.4);P.seg(...e);if(t.label)lab.push([e[2],e[3],t.label,[1,-1],0])}
  for(const p of o.points||[]){s+='<circle cx="'+r1(X(p.x))+'" cy="'+r1(Y(p.y))+'" r="5" fill="'+(p.color||'var(--ink)')+'" stroke="var(--card)" stroke-width="2"/>';P.box([X(p.x)-6,Y(p.y)-6,X(p.x)+6,Y(p.y)+6]);if(p.label)lab.push([X(p.x),Y(p.y),p.label,p.dir||[1,-1],1])}
  const lb=lab.map(l=>P.at(l[0],l[1],l[2],{fs:12,dir:l[3],gap:l[4]?9:5})).join('');
  return svg(W,y0+ph+(o.xLabel?42:24),legs+ax+'<clipPath id="'+id+'"><rect x="'+r1(x0-5)+'" y="'+(y0-6)+'" width="'+r1(pw+13)+'" height="'+r1(ph+12)+'"/></clipPath><g clip-path="url(#'+id+')">'+g+s+'</g>'+lb,o.label||'A function plot')}

// ---- bars for one or more distributions over the same words. o: {width, names, series:[{name, values, color}], digits, max, hl (index of a word), unit}
function bars(o){style();const W=o.width||360,S=o.series||[{values:o.values,name:''}],PAL=['var(--c1)','var(--c3)','var(--c4)','var(--c5)'],n=o.names.length,k=S.length,L0=Math.max(...o.names.map(s=>tw(s,13)))+12,vw=Math.max(...S.map(s=>Math.max(...s.values.map(v=>tw(fmt(v,o.digits),12)))))+12,mx=o.max||Math.max(...S.map(s=>Math.max(...s.values))),pw=Math.min(o.maxWidth||900,W-L0-vw-4),h=k>1?16:20,gap=k>1?14:9;let b='',y=6;
  if(k>1){let lx=4,ly=14;for(const[i,s]of S.entries()){const w=tw(s.name,12)+34;if(lx+w>W&&lx>4){lx=4;ly+=18}b+='<rect x="'+lx+'" y="'+(ly-10)+'" width="12" height="12" rx="3" fill="'+(s.color||PAL[i])+'"/>'+T(lx+18,ly,s.name,{fs:12});lx+=w}y=ly+14}
  o.names.forEach((nm,i)=>{const H=k*(h+2);if(o.hl===i)b+='<rect x="1" y="'+r1(y-gap/2+1)+'" width="'+r1(L0+pw+vw)+'" height="'+r1(H+gap-4)+'" rx="6" fill="var(--hl)" fill-opacity=".7"/>';b+=T(L0-8,y+H/2+4,nm,{a:'end',fs:13,w:o.hl===i?700:500});
    S.forEach((s,j)=>{const v=s.values[i],w=Math.max(1.5,v/mx*pw),yy=y+j*(h+2),r=Math.min(4,w/2);b+='<path d="M'+r1(L0)+' '+r1(yy)+'h'+r1(w-r)+'a'+r+' '+r+' 0 0 1 '+r+' '+r+'v'+r1(h-2*r)+'a'+r+' '+r+' 0 0 1 '+(-r)+' '+r+'h'+r1(-(w-r))+'z" fill="'+(s.color||PAL[j])+'"><title>'+esc(nm+(s.name?', '+s.name:'')+': '+fmt(v,4))+'</title></path>'+T(L0+w+6,yy+h/2+4.3,fmt(v,o.digits),{fs:12,w:600})});y+=H+gap});
  b+=line(L0,(k>1?0:0)+y-gap+2,L0,k>1?26:4,'var(--mute)',1);return svg(W,y-gap+6,b,o.label||'Probabilities')}

const KIND={model,blocks,matrix,heat,strip,courseMap,plane,plot,bars};
const draw=(el,kind,o)=>{o=Object.assign({},o);if(!o.width){let e=el;while(e&&!e.clientWidth)e=e.parentElement;const cs=e&&typeof getComputedStyle!=='undefined'?getComputedStyle(e):null;o.width=e?Math.floor(e.clientWidth-(cs?parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight):0)):360}el.innerHTML=KIND[kind](o);return el};
root.MWD=Object.assign({COURSE,PART_AT,partOf,place,fmt,style,draw,svg,text:T,line,arrow,textWidth:tw},KIND);
})(typeof window!=='undefined'?window:globalThis);
