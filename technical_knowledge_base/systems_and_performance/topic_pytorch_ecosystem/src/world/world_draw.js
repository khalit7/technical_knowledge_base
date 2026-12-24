// ---- PTW: the shared drawings of the PyTorch course (src/world/README.md). No libraries, no data. ----
// Every function returns a string of HTML or SVG; PTW.draw(el, kind, o) draws at the element's measured width.
// Only the page template's CSS variables are used. The five parts are --c1 to --c5 and always carry their number.
// Colours: chosen or work --c1, slopes --c2, right --good, wrong --bad, calls between ranks --c4, waiting --c5 with stripes.
// strip and courseMap are the databases course's (topic_databases/src/world/world_draw.js).
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),r1=x=>Math.round(x*10)/10,num=n=>Number(n).toLocaleString('en-US');
const COURSE={
 parts:[
  {n:1,name:"Write a model that learns",question:"How do you write a model in PyTorch that learns, and know that it is right?",after:"write a training loop from an empty file, resume it exactly, and prove that a model is correct",lessons:[0, 1, 2, 3, 4, 5, 6, 7]},
  {n:2,name:"What happens underneath",question:"What does PyTorch do when you write one line?",after:"say what a tensor, an operator and backward do underneath, and read their error messages",lessons:[8, 9, 10, 11]},
  {n:3,name:"Make it fast",question:"Where do the time and the memory go, and what brings them down?",after:"find what makes a step slow or too large, change one thing, and show that it helped",lessons:[12, 13, 14, 15, 16, 17]},
  {n:4,name:"More than one GPU",question:"What changes when one GPU is not enough?",after:"run one script on several GPUs, find out why it hangs, and split a model that does not fit",lessons:[18, 19, 20]},
  {n:5,name:"Extend it, ship it, choose",question:"How do you go past what PyTorch gives you?",after:"add an operator, ship a model without its Python, and choose the library that fits",lessons:[21, 22, 23, 24]}],
 lessons:[
  {n:0,title:"Topic: pytorch-ecosystem",question:"What does PyTorch do that NumPy does not?",slogan:"You write the forward pass; PyTorch does the rest."},
  {n:1,title:"Tensors: shape, dtype, device",question:"What exactly is a tensor?",slogan:"Before the values, check shape, dtype, device."},
  {n:2,title:"Combining tensors: indexing, broadcasting, matmul",question:"How do you compute without a loop?",slogan:"It stretched, and it did not tell you."},
  {n:3,title:"Autograd: slopes for free",question:"Where does .grad come from?",slogan:"backward adds; you clear."},
  {n:4,title:"nn.Module",question:"How does the optimiser find your weights?",slogan:"If it is not registered, it does not exist."},
  {n:5,title:"The training loop",question:"What does each line do, and can you resume exactly?",slogan:"Save everything the next step reads."},
  {n:6,title:"Dataset and DataLoader",question:"Why is the model waiting?",slogan:"Have the next batch ready."},
  {n:7,title:"A small GPT, and proof that it is right",question:"How do you know your model is correct?",slogan:"Same weights, same input, same numbers."},
  {n:8,title:"Storage, strides and views",question:"Why is transpose free, and why does view then fail?",slogan:"One block of bytes, many ways to read it."},
  {n:9,title:"The dispatcher",question:"One a + b: how is the right code found?",slogan:"One name, many kernels, one table."},
  {n:10,title:"Inside autograd",question:"What does backward walk through?",slogan:"Forward writes the list; backward reads it in reverse."},
  {n:11,title:"Running on a GPU",question:"Why is my timer wrong, and why out of memory with memory free?",slogan:"Python runs ahead; wait before you measure."},
  {n:12,title:"The profiler",question:"Where does the time go?",slogan:"Measure, change one thing, measure again."},
  {n:13,title:"Fitting in memory",question:"What fills the card?",slogan:"Keep less, or compute it again."},
  {n:14,title:"Mixed precision",question:"Which numbers can be 16-bit?",slogan:"Small numbers for speed, full ones for the sum."},
  {n:15,title:"Fast attention: SDPA and FlexAttention",question:"One function, which kernel runs?",slogan:"Same answer, different kernel.",wider:true},
  {n:16,title:"torch.compile",question:"What does it turn Python into?",slogan:"Read once, guard it, run it fused."},
  {n:17,title:"When torch.compile does not help",question:"Why no faster, or slower?",slogan:"Count the breaks, count the recompiles."},
  {n:18,title:"DDP: one script, several processes",question:"How do two copies stay equal?",slogan:"Same calls, same order, on every rank."},
  {n:19,title:"FSDP2",question:"What if the model does not fit one card?",slogan:"Gather a layer, use it, let it go."},
  {n:20,title:"DTensor: splitting a layer",question:"Can two cards share one matmul?",slogan:"Say where it lives; PyTorch moves it.",wider:true},
  {n:21,title:"Your own operator",question:"How do you add what is missing?",slogan:"Register it, then check the slope and the contract."},
  {n:22,title:"Tensor subclasses and modes",question:"How can a tensor behave differently?",slogan:"Catch the call before the kernel.",wider:true},
  {n:23,title:"Shipping a model: export and torchao",question:"How does it run without your Python?",slogan:"Freeze the graph; shrink the numbers; compare the answers."},
  {n:24,title:"Libraries on top",question:"Which lines of your loop does each take over?",slogan:"Know the loop, then hand it over."},
  {n:25,title:"PyTorch: the map",question:"Which tool, which cause, which page?",slogan:"From symptom to cause.",last:true}]};
const LAST=25,partOf=l=>COURSE.parts.find(p=>p.lessons.includes(l)),place=l=>{const p=partOf(l);return p?'Part '+p.n+', '+p.name+': lesson '+l+' of '+LAST:'Lesson '+l+' of '+LAST+', read last'};
function style(){if(typeof document==='undefined'||document.getElementById('pyw-style'))return;const st=document.createElement('style');st.id='pyw-style';st.textContent=
  '.pyw-sw{container-type:inline-size;margin:10px 0}.pyw-s{display:flex;gap:3px;list-style:none;margin:0;padding:0;font-size:12.5px;line-height:1.3}.pyw-s li{display:flex;align-items:center;justify-content:center;gap:6px;min-width:0;margin:0;padding:5px 7px;border-radius:7px;background:var(--soft);color:var(--mute);border-bottom:3px solid var(--pc);white-space:nowrap;flex:1 1 auto}'+
  '.pyw-s a{color:inherit;text-decoration:none;display:contents}.pyw-s li.on{background:color-mix(in srgb,var(--pc) 18%,var(--card));color:var(--ink);font-weight:600}.pyw-s .n{font-weight:700}@container (max-width:999px){.pyw-s li:not(.on) .nm{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.pyw-s li.on{flex-grow:3}}'+
  '.pyw-map{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;margin:14px 0}.pyw-map .pt{border:1px solid var(--line);border-top:4px solid var(--pc);border-radius:10px;background:var(--card);padding:12px 14px;min-width:0}.pyw-map .pt.on{box-shadow:0 0 0 2px var(--pc)}'+
  '.pyw-map h3,.pyw-map h4{display:flex;align-items:center;gap:8px;margin:0;font-size:16px;line-height:1.3}.pyw-no{display:inline-grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:var(--pc);color:var(--card);font-size:12.5px;font-weight:700}'+
  '.pyw-map p{margin:5px 0 0;font-size:13.5px;line-height:1.45}.pyw-map .af{color:var(--mute)}.pyw-map ol{list-style:none;margin:8px 0 0;padding:0}.pyw-map li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:0 6px;margin:0;padding:6px 0;border-top:1px solid var(--line);font-size:13.5px;line-height:1.4}'+
  '.pyw-map li>b{color:var(--mute);font-weight:600;text-align:right}.pyw-map li a{color:var(--acc);font-weight:600;text-decoration:none}.pyw-map li .q{color:var(--mute);display:block}.pyw-map .w{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:0 7px;color:var(--mute);white-space:nowrap}.pyw-map li.cur{background:color-mix(in srgb,var(--pc) 12%,var(--card))}'+
  '.pyw-row{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:flex-start}.pyw-row>figure{margin:0;min-width:0}.pyw-row figcaption{font-size:12.5px;color:var(--mute);margin:0 0 2px}';
  (document.head||document.documentElement).appendChild(st)}
const tw=(s,fs)=>{let w=0;for(const c of String(s))w+=/[il.,'|! ]/.test(c)?.3:/[mwMW]/.test(c)?.86:/[A-Z0-9−+=_]/.test(c)?.62:.54;return w*(fs||12)};   // estimated text width
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,b,label)=>'<svg class="pyw" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%">'+b+'</svg>';

// ---- the five parts on one line. o: {lesson | part, href: n => address of a part's first lesson}. On a narrow page the other parts keep only their number.
function strip(o){style();o=o||{};const on=o.part||(o.lesson!==undefined&&partOf(o.lesson)?partOf(o.lesson).n:0);
  return '<div class="pyw-sw"><ol class="pyw-s" aria-label="The five parts of the course">'+COURSE.parts.map(p=>{const i='<span class="n">'+p.n+'</span><span class="nm">'+esc(p.name)+'</span>',h=o.href&&o.href(p.n);
    return '<li style="--pc:var(--c'+p.n+')"'+(p.n===on?' class="on" aria-current="true"':'')+' title="Part '+p.n+': '+esc(p.name)+'">'+(h?'<a href="'+esc(h)+'">'+i+'</a>':i)+'</li>'}).join('')+'</ol></div>'}
// ---- the course map grouped by part: five cards and "Read last". o: {href: n => address, time: n => '25 min', lesson (the current one), part}
function courseMap(o){style();o=o||{};const les=n=>{const l=COURSE.lessons[n],h=o.href&&o.href(n),t=o.time&&o.time(n);
    return '<li'+(o.lesson===n?' class="cur"':'')+'><b>'+n+'</b><span>'+(h?'<a href="'+esc(h)+'">'+esc(l.title)+'</a>':'<strong>'+esc(l.title)+'</strong>')+(l.wider?' <span class="w">wider</span>':'')+(t?' <span class="w">'+esc(t)+'</span>':'')+'<span class="q">'+esc(l.question)+'</span></span></li>'};
  return '<div class="pyw-map">'+COURSE.parts.map(p=>'<div class="pt'+(o.part===p.n?' on':'')+'" style="--pc:var(--c'+p.n+')"><h4><span class="pyw-no">'+p.n+'</span>'+esc(p.name)+'</h4><p>'+esc(p.question)+'</p><p class="af">After it you can '+esc(p.after)+'.</p><ol>'+p.lessons.map(les).join('')+'</ol></div>').join('')+
    '<div class="pt" style="--pc:var(--mute)"><h4>Read last</h4><p>The whole course on one page, for coming back to.</p><ol>'+les(LAST)+'</ol></div></div>'}

const tint=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))',FILL={lit:tint('--c1',30),good:tint('--good',30),bad:tint('--bad',34),dim:'var(--soft)',c1:tint('--c1',34),c2:tint('--c2',34),c3:tint('--c3',34),c4:tint('--c4',34),c5:tint('--c5',34),c6:tint('--c6',34)};
const rect=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(o.s||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};
const show=(v,d)=>typeof v!=='number'?String(v):d!==undefined?v.toFixed(d):Number.isInteger(v)?String(v):String(+v.toFixed(4));
function wrap(s,w,fs){const out=[];let line='';for(const t of String(s).split(' ')){if(line&&tw(line+' '+t,fs||12)>w){out.push(line);line=t}else line=line?line+' '+t:t}if(line)out.push(line);return out}
const lines=(x,y,L,o)=>L.map((s,i)=>T(x,y+i*16,s,o)).join('');      // several lines of text, 16 px apart
const sup=t=>'('+t.join(', ')+(t.length===1?',':'')+')';            // a shape as Python writes it
// an arrow with its own head (no markers, so no ids)
function arrow(x1,y1,x2,y2,o){o=o||{};const c=o.c||'var(--mute)',a=Math.atan2(y2-y1,x2-x1),h=7,p=(d,s)=>r1(x2-h*Math.cos(a+s*d))+','+r1(y2-h*Math.sin(a+s*d));
  return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2-5*Math.cos(a))+'" y2="'+r1(y2-5*Math.sin(a))+'" stroke="'+c+'" stroke-width="'+(o.w||1.6)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/><polygon points="'+r1(x2)+','+r1(y2)+' '+p(.45,1)+' '+p(.45,-1)+'" fill="'+c+'"/>'}

// ---- a tensor as a grid of numbers. o: {data: a list, a list of lists, or three levels (then one grid per first index), title, rows, cols: labels, rowName, colName: what they stand for,
//      lit, good, bad, dim: [[row, column]..] (null = the whole row or column; with three levels [first, row, column]), digits, cell: least width of a cell, maxRows, note, names: labels of the grids of a three-level tensor, width}
// Too many columns or rows for the width: the middle is left out and a "..." stands for it.
function grid(o){style();o=o||{};const three=Array.isArray(o.data[0])&&Array.isArray(o.data[0][0]);
  if(three)return '<div class="pyw-row">'+o.data.map((d,i)=>{const pick=k=>(o[k]||[]).filter(m=>m[0]===i||m[0]===null).map(m=>m.slice(1));return '<figure>'+grid(Object.assign({},o,{data:d,title:(o.names||[])[i]||(o.title||'')+'['+i+']',note:'',lit:pick('lit'),good:pick('good'),bad:pick('bad'),dim:pick('dim'),rows:o.rows&&Array.isArray(o.rows[0])?o.rows[i]:o.rows}))+'</figure>'}).join('')+'</div>'+(o.note?'<p style="font-size:12.5px;color:var(--mute);margin:4px 0 0">'+esc(o.note)+'</p>':'');
  const W=o.width||360,D=Array.isArray(o.data[0])?o.data:[o.data],R=D.length,K=D[0].length,rl=(o.rows||[]).map(String),cl=(o.cols||[]).map(String),left=2+(rl.length?Math.max(...rl.map(s=>tw(s,12.5)))+9:0);
  const cw=Math.max(o.cell||30,...D.flat().map(v=>tw(show(v,o.digits),13)+12),...cl.map(s=>tw(s,12.5)+8)),ch=27,fit=Math.max(3,Math.floor((W-left-3)/cw)),few=(n,m)=>n<=m?[...Array(n).keys()]:[...Array(m-2).keys(),-1,n-1],C=few(K,fit),Q=few(R,o.maxRows||16);
  const has=(l,r,c)=>(l||[]).some(m=>(m[0]===null||m[0]===r)&&(m[1]===null||m[1]===undefined||m[1]===c)),w=left+C.length*cw+2;let y=2,b='';
  const ax=[o.rowName&&'down: '+o.rowName,o.colName&&'across: '+o.colName].filter(Boolean).join('; '),room=Math.max(w,Math.min(W,260)),tl=o.title?wrap(o.title,room*.93,13):[],al=ax?wrap(ax,room*.93,12):[];
  if(tl.length){b+=lines(2,y+12,tl,{fs:13,w:700});y+=tl.length*16+3}if(al.length){b+=lines(2,y+11,al,{fill:'var(--mute)'});y+=al.length*16+3}
  if(cl.length){b+=C.map((c,i)=>T(left+(i+.5)*cw,y+13,c<0?'...':cl[c],{fs:12.5,a:'middle',fill:'var(--mute)',w:600})).join('');y+=19}
  Q.forEach((r,i)=>{if(rl.length)b+=T(left-7,y+18,r<0?'...':rl[r],{fs:12.5,a:'end',fill:'var(--mute)',w:600});C.forEach((c,j)=>{const x=left+j*cw,gap=r<0||c<0,k=gap?0:['bad','good','lit','dim'].find(k=>has(o[k],r,c));b+=rect(x+1,y+1,cw-2,ch-2,gap?'none':k?FILL[k]:'var(--card)',{s:gap?'none':k&&k!=='dim'?'var(--'+(k==='lit'?'c1':k)+')':'var(--dim)'})+T(x+cw/2,y+18,gap?'...':show(D[r][c],o.digits),{fs:13,a:'middle',w:k&&k!=='dim'?600:0,fill:k==='dim'?'var(--mute)':'var(--ink)'})});y+=ch});
  const nl=o.note?wrap(o.note,room*.93,12):[];if(nl.length){b+=lines(2,y+15,nl,{fill:'var(--mute)'});y+=nl.length*16+3}
  return svg(Math.max(w,...[...tl.map(s=>tw(s,13)*1.08),...al.map(s=>tw(s,12)),...nl.map(s=>tw(s,12))].map(v=>Math.min(W,v+6))),y+3,b,o.aria||(o.title||'tensor')+', '+R+' by '+K)}

// ---- the same tensor as one row of bytes. o: {data: the numbers in the order in which they are stored, shape, strides: in elements, item: bytes of one element (4), title, lit: [places], width}
// The number in a circle says when an element is read if the tensor is read row by row: 1, 2, 3 .. in order means contiguous.
function bytes(o){style();o=o||{};const W=o.width||360,D=o.data,it=o.item||4,S=o.shape||[D.length],St=o.strides||S.map((_,i)=>S.slice(i+1).reduce((a,b)=>a*b,1)),turn={};
  let idx=S.map(()=>0),n=S.reduce((a,b)=>a*b,1);for(let k=0;k<n;k++){turn[idx.reduce((a,v,i)=>a+v*St[i],0)]=k+1;for(let d=S.length-1;d>=0;d--){if(++idx[d]<S[d])break;idx[d]=0}}
  const cw=Math.min(76,Math.max(44,...D.map(v=>tw(show(v,o.digits),13)+14),(W-4)/D.length)),per=Math.min(D.length,Math.floor((W-4)/cw)),name=['one step down','one step right'];let y=2,b='';
  const names=S.length===2?name:S.map((_,i)=>'dimension '+i+', one step');const say=(o.title?[[o.title,{fs:13,w:700}]]:[]).concat(wrap('shape '+sup(S)+', strides '+sup(St)+': '+St.map((s,i)=>names[i]+' = '+s+(s===1?' element':' elements')+' on ('+s*it+' bytes)').join('; '),W-8,12).map(s=>[s,{fill:'var(--mute)'}]));
  say.forEach(([s,q])=>{b+=T(2,y+13,s,q);y+=17});y+=4;
  for(let i=0;i<D.length;i+=per){D.slice(i,i+per).forEach((v,j)=>{const x=2+j*cw,p=i+j,on=(o.lit||[]).includes(p),t=turn[p];if(t){b+='<circle cx="'+r1(x+cw/2)+'" cy="'+(y+10)+'" r="9.5" fill="'+FILL.c4+'" stroke="var(--c4)"/>'+T(x+cw/2,y+14.3,t,{a:'middle',w:600})}
      b+=rect(x,y+24,cw,28,on?FILL.lit:'var(--card)',{rx:0,s:on?'var(--c1)':'var(--mute)'})+T(x+cw/2,y+42,show(v,o.digits),{fs:13,a:'middle',w:600});for(let q=1;q<it;q++)b+='<line x1="'+r1(x+q*cw/it)+'" x2="'+r1(x+q*cw/it)+'" y1="'+(y+47)+'" y2="'+(y+52)+'" stroke="var(--mute)"/>';b+=T(x+1,y+65,p*it,{fill:'var(--mute)'})});y+=74}
  const foot=wrap('In the circles: the order of reading row by row. Below: the byte where each element starts.',W-8,12);b+=lines(2,y+10,foot,{fill:'var(--mute)'});y+=foot.length*16;
  return svg(W,y+2,b,o.aria||(o.title||'storage')+': '+D.join(', ')+'; shape '+sup(S)+', strides '+sup(St))}

// ---- broadcasting: a row against a column. o: {a: the numbers of the row, b: the numbers of the column, op: '-', '+' or 'x', aName, bName, upTo: 0 the two tensors, 1 both stretched, 2 the result (default), lit: 'diagonal' marks the pairs that belong together, width}
function broadcast(o){style();o=o||{};const W=o.width||360,A=o.a,B=o.b,op=o.op||'-',f={'-':(p,q)=>p-q,'+':(p,q)=>p+q,'x':(p,q)=>p*q}[op],up=o.upTo===undefined?2:o.upTo,an=o.aName||'a',bn=o.bName||'b',n=A.length,m=B.length;
  const cw=Math.max(28,Math.min(44,(W-6)/(n+1))),ch=26,say=wrap('across: '+an+', shape '+sup([n]),W-6,12.5).concat(wrap('down: '+bn+', shape '+sup([m,1]),W-6,12.5),wrap(up===2?'inside: '+an+' '+op+' '+bn+', shape '+sup([m,n])+': '+m*n+' numbers':up===1?'both are stretched to '+sup([m,n])+'; no memory is used for it':'nothing is computed yet',W-6,12.5));let b=lines(2,14,say,{fs:12.5}),y=say.length*16+8;
  A.forEach((v,j)=>{b+=rect(2+(j+1)*cw+1,y+1,cw-2,ch-2,FILL.c1,{s:'var(--c1)'})+T(2+(j+1.5)*cw,y+17.5,show(v),{fs:13,a:'middle',w:600})});
  B.forEach((q,i)=>{const yy=y+(i+1)*ch+4;b+=rect(3,yy+1,cw-2,ch-2,FILL.c4,{s:'var(--c4)'})+T(2+cw/2,yy+17.5,show(q),{fs:13,a:'middle',w:600});
    A.forEach((p,j)=>{const x=2+(j+1)*cw,on=o.lit==='diagonal'&&i===j&&up===2;b+=rect(x+1,yy+1,cw-2,ch-2,up<2?'var(--card)':on?FILL.good:o.lit?FILL.bad:FILL.dim,{s:up<2?'var(--dim)':on?'var(--good)':o.lit?'none':'var(--dim)',dash:up<2});if(up===2)b+=T(x+cw/2,yy+17.5,show(f(p,q)),{fs:12.5,a:'middle',w:on?700:0});else if(up===1&&tw(show(p)+op+show(q),12)+5<=cw)b+=T(x+cw/2,yy+17.5,show(p)+op+show(q),{fs:12,a:'middle',fill:'var(--mute)'})})});
  y+=(m+1)*ch+4;if(o.lit&&up===2){const k=wrap('green: the '+Math.min(m,n)+' pairs that belong together; the other '+(m*n-Math.min(m,n))+' were never asked for',W-6,12);b+=lines(2,y+15,k,{fill:'var(--mute)'});y+=k.length*16+3}
  return svg(Math.max(4+(n+1)*cw,Math.min(W,300)),y+3,b,an+' of shape '+sup([n])+' '+op+' '+bn+' of shape '+sup([m,1])+' gives '+sup([m,n]))}

// ---- operations with their values, and the slopes that backward adds. o: {nodes: [{id, text, value, slope, at: [step, lane], kind: 'param' | 'data' | 'op' | 'loss'}], edges: [[from, to]..], back: true shows the slopes and the way back, lit: [ids], width}
// Steps go from left to right when they fit, from top to bottom when they do not.
function graph(o){style();o=o||{};const W=o.width||360,N=o.nodes,back=!!o.back,byId={},cols=Math.max(...N.map(n=>n.at[0]))+1,lns=Math.max(...N.map(n=>n.at[1]))+1,COL={param:'--c1',data:'--mute',op:'--dim',loss:'--c5'};
  N.forEach(n=>{const L=[[n.text,{fs:13,w:600}]];if(n.value!==undefined)L.push([show(n.value),{fs:12.5}]);if(n.slope!==undefined)L.push([back?'slope '+show(n.slope):'',{fs:12,fill:'var(--ink)',w:600}]);n=byId[n.id]=Object.assign({},n,{L});n.w=Math.max(44,...L.map(([s,q])=>tw(s,q.fs)*1.06+16),n.slope!==undefined?tw('slope '+show(n.slope),12)*1.1+16:0);n.h=9+L.length*17});
  const V=Object.values(byId),cw=[...Array(cols)].map((_,c)=>Math.max(0,...V.filter(n=>n.at[0]===c).map(n=>n.w))),rowH=Math.max(...V.map(n=>n.h)),gap=30,flat=cw.reduce((a,b)=>a+b,0)+(cols-1)*gap+4<=W;let w,h;
  if(flat){const slack=Math.min(26,(W-4-cw.reduce((a,b)=>a+b,0)-(cols-1)*gap)/Math.max(1,cols-1)),x0=c=>2+cw.slice(0,c).reduce((a,b)=>a+b,0)+c*(gap+slack);V.forEach(n=>{n.x=x0(n.at[0])+cw[n.at[0]]/2;n.y=2+(n.at[1]+.5)*(rowH+18)-9});w=x0(cols-1)+cw[cols-1]+2;h=lns*(rowH+18)-14}
  else{const lw=[...Array(lns)].map((_,l)=>Math.max(0,...V.filter(n=>n.at[1]===l).map(n=>n.w)));w=Math.min(W,lw.reduce((a,b)=>a+b,0)+(lns-1)*16+4);const x0=l=>2+lw.slice(0,l).reduce((a,b)=>a+b,0)+l*16;V.forEach(n=>{n.x=x0(n.at[1])+lw[n.at[1]]/2;n.y=2+(n.at[0]+.5)*(rowH+30)-15});h=cols*(rowH+30)-26}
  const edge=(p,q)=>flat?[p.x+p.w/2,p.y,q.x-q.w/2,q.y]:[p.x,p.y+p.h/2,q.x,q.y-q.h/2];let b='';
  for(const [f,t] of o.edges){const [x1,y1,x2,y2]=edge(byId[f],byId[t]),s=back?5:0,dx=flat?0:-s,dy=flat?-s:0;b+=arrow(x1+dx,y1+dy,x2+dx-(flat?2:0),y2+dy-(flat?0:2));if(back&&byId[f].slope!==undefined)b+=arrow(x2-dx,y2-dy,x1-dx+(flat?2:0),y1-dy+(flat?0:2),{c:'var(--c2)',dash:true})}
  V.forEach(n=>{const on=(o.lit||[]).includes(n.id),k=n.kind||'op';b+=rect(n.x-n.w/2,n.y-n.h/2,n.w,n.h,k==='param'?FILL.c1:k==='loss'?FILL.c5:k==='data'?'var(--soft)':'var(--card)',{rx:k==='op'?12:5,s:on?'var(--ink)':'var('+(k==='op'?'--mute':COL[k])+')',sw:on?2.4:1.2});n.L.forEach(([s,q],i)=>{if(s)b+=T(n.x,n.y-n.h/2+17+i*17,s,Object.assign({a:'middle'},q))})});
  let ww=w;if(back){const k=wrap('dashed: the way back; each slope says how much the loss rises when that number rises by 1',Math.max(w,Math.min(W,300))-6,12);b+=lines(2,h+16,k,{fill:'var(--mute)'});h+=k.length*16+4;ww=Math.max(w,Math.min(W,300))}
  return svg(ww,h+4,b,o.aria||N.map(n=>n.text).join(', '))}

// ---- lanes of time: Python and the GPU, or one lane per rank. o: {lanes: [{name, bars: [{from, to, label, kind: 'work' | 'wait' | 'call' | 'other' | 'bad'}]}], end, unit: 'ms', links: [[lane, time, lane, time]..], marks: [{at, label}], note, width}
// A label that does not fit into its bar becomes a letter, explained below. Waiting is striped. A bar with open: true has no end yet.
let uid=0;function lanes(o){style();o=o||{};const W=o.width||360,end=o.end||Math.max(...o.lanes.flatMap(l=>l.bars.map(b=>b.to))),X=t=>3+t/end*(W-6),bh=28,lh=60,KIND={work:'c1',call:'c4',other:'c6',bad:'bad'},id='pyw-p'+(++uid),keys=[];let names='',labels='',b='<defs><pattern id="'+id+'" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="'+tint('--c5',12)+'"/><rect width="4.5" height="9" fill="'+tint('--c5',32)+'"/></pattern></defs>';
  o.lanes.forEach((l,i)=>{const y=i*lh;const nx=Math.max(2,...(o.links||[]).filter(k=>Math.max(k[0],k[2])===i).flatMap(k=>[X(k[1]),X(k[3])]).filter(x=>x<tw(l.name,13)*1.1+8).map(x=>x+7));names+=T(nx,y+14,l.name,{fs:13,w:700});b+=rect(3,y+20,W-6,bh,'var(--soft)',{s:'none'});for(const q of l.bars){const x=X(q.from),w=Math.max(3,X(q.to)-x-1.5),k=q.kind||'work';b+=rect(x,y+20,w,bh,k==='wait'?'url(#'+id+')':FILL[KIND[k]],{s:'var(--'+(k==='wait'?'c5':KIND[k])+')',dash:q.open});if(q.label){let s=q.label;if(tw(s,12)*1.05+8>w){let n=keys.indexOf(s);if(n<0)n=keys.push(s)-1;s=String.fromCharCode(97+n)}if(tw(s,12)+2<=w)labels+='<g'+((o.marks||[]).some(m=>Math.abs(X(m.at)-x-w/2)<tw(s,12)/2+4)?' style="paint-order:stroke;stroke:var(--card);stroke-width:4px;stroke-linejoin:round"':'')+'>'+T(x+w/2,y+38,s,{a:'middle',w:600})+'</g>'}}});
  for(const [l1,t1,l2,t2] of o.links||[])b+=arrow(X(t1),l1*lh+(l2>l1?20+bh:20),X(t2),l2*lh+(l2>l1?20:20+bh),{c:'var(--ink)',w:1.3});
  let y=o.lanes.length*lh-8;const M=(o.marks||[]).slice().sort((p,q)=>p.at-q.at);M.forEach((m,i)=>{const x=X(m.at),yy=y+15+i*17,w=tw(m.label,12)*1.04,right=x+w+6<W;b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="18" y2="'+(yy+3)+'" stroke="var(--ink)" stroke-width="1.4" stroke-dasharray="3 3"/>';let tx=right?x+4:Math.max(2,x-4-w);b+=T(tx,yy,m.label,{w:600})});b+=names+labels;y+=M.length*17;
  if(o.unit){b+=T(3,y+15,'0',{fill:'var(--mute)'})+T(W-3,y+15,show(end)+' '+o.unit,{a:'end',fill:'var(--mute)'});y+=18}
  const foot=keys.map((s,i)=>String.fromCharCode(97+i)+': '+s).concat(o.note?[o.note]:[]).flatMap(s=>wrap(s,W-8,12));b+=lines(2,y+15,foot,{fill:'var(--mute)'});y+=foot.length*16;
  return svg(W,y+4,b,o.aria||o.lanes.map(l=>l.name+': '+l.bars.map(q=>(q.label||q.kind)+' '+q.from+' to '+q.to).join(', ')).join('; '))}

// ---- memory by kind. o: {bars: [{name, parts: [{kind, value}]}], unit: 'MiB', limit: {value, label}, digits, width}. Kinds keep their colour everywhere: parameters, slopes, optimiser, kept for backward, other.
const MEM={parameters:'c1',slopes:'c2',optimiser:'c3','kept for backward':'c4',other:'c5'};
function memory(o){style();o=o||{};const W=o.width||360,u=o.unit||'MiB',sum=q=>q.parts.reduce((a,p)=>a+p.value,0),max=Math.max(...o.bars.map(sum),o.limit?o.limit.value:0),X=v=>v/max*(W-6);let y=2,b='';
  for(const q of o.bars){const L=wrap(q.name+': '+show(sum(q),o.digits)+' '+u,W-6,13);b+=lines(2,y+13,L,{fs:13,w:700});y+=L.length*16+5;let x=3;const y0=y;for(const p of q.parts){const w=X(p.value);if(w>0)b+=rect(x,y,Math.max(1,w),24,FILL[MEM[p.kind]||'c6'],{rx:0,s:'var(--'+(MEM[p.kind]||'c6')+')'});x+=w}
    if(o.limit)b+='<line x1="'+r1(3+X(o.limit.value))+'" x2="'+r1(3+X(o.limit.value))+'" y1="'+(y0-3)+'" y2="'+(y0+27)+'" stroke="var(--bad)" stroke-width="2.4"/>';y+=30;
    let lx=2;for(const p of q.parts){const s=p.kind+' '+show(p.value,o.digits),w=tw(s,12)*1.06+30;if(lx>2&&lx+w>W){lx=2;y+=18}b+=rect(lx+.5,y+2,11,11,FILL[MEM[p.kind]||'c6'],{rx:2,s:'var(--'+(MEM[p.kind]||'c6')+')'})+T(lx+17,y+12,s);lx+=w}y+=28}
  if(o.limit){const L=wrap('the line: '+o.limit.label+', '+show(o.limit.value)+' '+u,W-8,12);b+=lines(2,y+8,L,{fill:'var(--mute)'});y+=L.length*16}
  return svg(W,y+2,b,o.aria||o.bars.map(q=>q.name+': '+q.parts.map(p=>p.kind+' '+p.value).join(', ')).join('; '))}

const KIND={strip,courseMap,grid,bytes,broadcast,graph,lanes,memory};
const draw=(el,kind,o)=>{o=Object.assign({},o);if(!o.width){let e=el;while(e&&!e.clientWidth)e=e.parentElement;const cs=e&&typeof getComputedStyle!=='undefined'?getComputedStyle(e):null;o.width=e?Math.floor(e.clientWidth-(cs?parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight):0)):360}el.innerHTML=KIND[kind](o);return el};
root.PTW=Object.assign({COURSE,MEM,partOf,place,style,draw,svg,text:T,textWidth:tw,arrow,wrap,num},KIND);
})(typeof window!=='undefined'?window:globalThis);
