// ---- CUW: the shared drawings of the CUDA course (src/world/README.md). No libraries. ----
// Every function returns a string of HTML or SVG; CUW.draw(el, kind, o) draws at the element's measured width.
// Only the page template's CSS variables are used. Parts are --c1 to --c5 and always carry their number.
// Colours of the work: calculate --c3, copy --c1, wait --mute, limit --c4, wrong --bad; the thread that is looked at --c2.
// strip and courseMap follow the PyTorch course's PTW and the protocols course's NTW.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),r1=x=>Math.round(x*10)/10,num=n=>Number(n).toLocaleString('en-US');
/*COURSE*/
const COURSE={parts:[
 {"n": 1, "name": "Write a kernel that is right", "question": "How do you get the right answer out of thousands of threads?", "after": "write a kernel, launch it, and prove that its answer is right", "lessons": [0, 1, 2, 3, 4, 5]},
 {"n": 2, "name": "Make it fast", "question": "Why is a right kernel slow, and how fast could it be?", "after": "name the limit of a kernel, find the cause that keeps it away from it, and remove it", "lessons": [6, 7, 8, 9, 10, 11]},
 {"n": 3, "name": "The kernels of a language model", "question": "How do you write the operations that a language model spends its time in?", "after": "write softmax, matmul and attention yourself, and say how far you are from the library and why", "lessons": [12, 13, 14, 15, 16, 17]},
 {"n": 4, "name": "With less C++, and inside PyTorch", "question": "How much of this can a compiler do for you, and how does PyTorch use what you wrote?", "after": "write a kernel in Python, read what torch.compile wrote, and train a model with your own operator", "lessons": [18, 19, 20]},
 {"n": 5, "name": "Around the kernel", "question": "What happens between the kernels, and between the cards?", "after": "let copies and kernels overlap, start many small kernels as one, add slopes across two cards, and find the page for a symptom", "lessons": [21, 22, 23, 24]}],
lessons:[
 {"n": 0, "title": "Topic: cuda-and-gpu-programming", "question": "What does a graphics card do that a processor does not?", "slogan": "Say what one thread does; launch a million."},
 {"n": 1, "title": "Your first kernel", "question": "What happens between your line and the card?", "slogan": "Two memories: copy, launch, copy back."},
 {"n": 2, "title": "Which thread does which number?", "question": "How does a thread find its work?", "slogan": "One formula turns an index into work."},
 {"n": 3, "title": "Warps: 32 threads, one instruction", "question": "Why does an if cost time?", "slogan": "Same instruction, or wait."},
 {"n": 4, "title": "Threads that work together", "question": "Why is my sum wrong, and different every time?", "slogan": "Agree before you read."},
 {"n": 5, "title": "Is the answer right?", "question": "How do you know a kernel is correct?", "slogan": "Compare, check the memory, then make it fast."},
 {"n": 6, "title": "Measuring a kernel", "question": "How fast is it, and how fast could it be?", "slogan": "Bytes or calculations: know which one binds."},
 {"n": 7, "title": "Reading memory", "question": "Why are the same numbers slower in another order?", "slogan": "Neighbours read neighbours."},
 {"n": 8, "title": "Shared memory: fetch once, use often", "question": "How do you read less?", "slogan": "Fetch a tile, use it many times."},
 {"n": 9, "title": "Registers and thread block size", "question": "How many threads should run at once?", "slogan": "Enough waiting threads to hide the wait."},
 {"n": 10, "title": "Why is this kernel slow?", "question": "What does the profiler show that a stopwatch does not?", "slogan": "Ask the counter, not your feeling."},
 {"n": 11, "title": "What the compiler makes of it", "question": "What really runs on the card?", "slogan": "Read what runs, not what you wrote."},
 {"n": 12, "title": "Sums and softmax", "question": "How do a million threads make one number?", "slogan": "Halve it until one is left."},
 {"n": 13, "title": "Fusion: one kernel instead of three", "question": "Why is one kernel faster than three?", "slogan": "Do not send it to memory and back."},
 {"n": 14, "title": "Matmul: yours against the library", "question": "How far are you from cuBLAS, and why?", "slogan": "Measure the distance, then call the library."},
 {"n": 15, "title": "Tensor cores", "question": "Which instruction makes the library fast?", "slogan": "Small matrices in, not single numbers."},
 {"n": 16, "title": "FlashAttention, step by step", "question": "How does attention run without its large table?", "slogan": "Keep the running sum, not the table."},
 {"n": 17, "title": "A 4-bit matrix times one vector", "question": "What is the limit when a model writes one token?", "slogan": "Fewer bytes are the speed.", "wider": true},
 {"n": 18, "title": "Triton: think in tiles", "question": "What can you leave to a compiler?", "slogan": "You write the tile; it writes the threads."},
 {"n": 19, "title": "What Triton and torch.compile decide for you", "question": "Who chooses the tile and the layout?", "slogan": "Let it search, then read its choice.", "wider": true},
 {"n": 20, "title": "Your kernel inside the GPT", "question": "How does PyTorch use your kernel, also on the way back?", "slogan": "Right stream, right shape, right slope."},
 {"n": 21, "title": "Streams and copies", "question": "How do a copy and a kernel run at the same time?", "slogan": "Two queues, one agreed point."},
 {"n": 22, "title": "CUDA graphs", "question": "What if starting a kernel costs more than the kernel?", "slogan": "Record once, start often."},
 {"n": 23, "title": "Two cards: NCCL", "question": "How do two cards add their slopes?", "slogan": "Same calls, same order, on both cards."},
 {"n": 24, "title": "CUDA: the map", "question": "Which cause, which tool, which page?", "slogan": "From symptom to cause."}]};
/*END*/
const LAST=24,col=n=>'--c'+n,partOf=l=>COURSE.parts.find(p=>p.lessons.includes(l)),place=l=>{const p=partOf(l);return 'Part '+p.n+', '+p.name+(/\?$/.test(p.name)?' Lesson ':': lesson ')+l+' of '+LAST};
function style(){if(typeof document==='undefined'||document.getElementById('cuw-style'))return;const st=document.createElement('style');st.id='cuw-style';st.textContent=
  '.cuw-sw{container-type:inline-size;margin:10px 0}.cuw-s{display:flex;gap:3px;list-style:none;margin:0;padding:0;font-size:12.5px;line-height:1.3}.cuw-s li{display:flex;align-items:center;justify-content:center;gap:6px;min-width:0;margin:0;padding:5px 7px;border-radius:7px;background:var(--soft);color:var(--mute);border-bottom:3px solid var(--pc);white-space:nowrap;flex:1 1 auto}'+
  '.cuw-s a{color:inherit;text-decoration:none;display:contents}.cuw-s li.on{background:color-mix(in srgb,var(--pc) 18%,var(--card));color:var(--ink);font-weight:600}.cuw-s .n{font-weight:700}@container (max-width:1099px){.cuw-s li:not(.on) .nm{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.cuw-s li.on{flex-grow:3}}'+
  '.cuw-map{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;margin:14px 0}.cuw-map .pt{border:1px solid var(--line);border-top:4px solid var(--pc);border-radius:10px;background:var(--card);padding:12px 14px;min-width:0}.cuw-map .pt.on{box-shadow:0 0 0 2px var(--pc)}'+
  '.cuw-map h3,.cuw-map h4{display:flex;align-items:center;gap:8px;margin:0;font-size:16px;line-height:1.3}.cuw-no{display:inline-grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:var(--pc);color:var(--card);font-size:12.5px;font-weight:700}'+
  '.cuw-map p{margin:5px 0 0;font-size:13.5px;line-height:1.45}.cuw-map .af{color:var(--mute)}.cuw-map ol{list-style:none;margin:8px 0 0;padding:0}.cuw-map li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:0 6px;margin:0;padding:6px 0;border-top:1px solid var(--line);font-size:13.5px;line-height:1.4}'+
  '.cuw-map li>b{color:var(--mute);font-weight:600;text-align:right}.cuw-map li a{color:var(--acc);font-weight:600;text-decoration:none}.cuw-map li .q{color:var(--mute);display:block}.cuw-map .w{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:0 7px;color:var(--mute);white-space:nowrap}.cuw-map li.cur{background:color-mix(in srgb,var(--pc) 12%,var(--card))}';
  (document.head||document.documentElement).appendChild(st)}
const tw=(s,fs)=>{let w=0;for(const c of String(s))w+=/[il.,'|! :;]/.test(c)?.3:/[mwMW]/.test(c)?.86:/[A-Z0-9−+=_]/.test(c)?.62:.54;return w*(fs||12)};   // estimated text width
const T=(x,y,s,o)=>{o=o||{};const hw=o.halo?tw(s,o.fs)*1.06+6:0;return (hw?'<rect x="'+r1(o.a==='middle'?x-hw/2:o.a==='end'?x-hw+3:x-3)+'" y="'+r1(y-11)+'" width="'+r1(hw)+'" height="14" fill="var(--card)"/>':'')+'<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.mono?' font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,b,label)=>'<svg class="cuw" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%">'+b+'</svg>';

// ---- the five parts on one line. o: {lesson | part, href: n => address of a part's first lesson}. On a narrow page the other parts keep only their number.
function strip(o){style();o=o||{};const on=o.part||(o.lesson!==undefined?partOf(o.lesson).n:0);
  return '<div class="cuw-sw"><ol class="cuw-s" aria-label="The five parts of the course">'+COURSE.parts.map(p=>{const i='<span class="n">'+p.n+'</span><span class="nm">'+esc(p.name)+'</span>',h=o.href&&o.href(p.n);
    return '<li style="--pc:var('+col(p.n)+')"'+(p.n===on?' class="on" aria-current="true"':'')+' title="Part '+p.n+': '+esc(p.name)+'">'+(h?'<a href="'+esc(h)+'">'+i+'</a>':i)+'</li>'}).join('')+'</ol></div>'}
// ---- the course map: five cards, 25 lessons; lesson 24 closes the last card. o: {href: n => address, time: n => '25 min', lesson (the current one), part}
function courseMap(o){style();o=o||{};const les=n=>{const l=COURSE.lessons[n],h=o.href&&o.href(n),t=o.time&&o.time(n);
    return '<li'+(o.lesson===n?' class="cur"':'')+'><b>'+n+'</b><span>'+(h?'<a href="'+esc(h)+'">'+esc(l.title)+'</a>':'<strong>'+esc(l.title)+'</strong>')+(l.wider?' <span class="w">wider</span>':'')+(n===LAST?' <span class="w">read last</span>':'')+(t?' <span class="w">'+esc(t)+'</span>':'')+'<span class="q">'+esc(l.question)+'</span></span></li>'};
  return '<div class="cuw-map">'+COURSE.parts.map(p=>'<div class="pt'+(o.part===p.n?' on':'')+'" style="--pc:var('+col(p.n)+')"><h4><span class="cuw-no">'+p.n+'</span>'+esc(p.name)+'</h4><p>'+esc(p.question)+'</p><p class="af">After it you can '+esc(p.after)+'.</p><ol>'+p.lessons.map(les).join('')+'</ol></div>').join('')+'</div>'}

const tint=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))',KC={calculate:'--c3',kernel:'--c3',copy:'--c1',read:'--c1',write:'--c4',limit:'--c4',wait:'--mute',host:'--c5',lit:'--c2',wrong:'--bad',plain:'--mute',sign:'--c5',scale:'--c4'},kc=k=>KC[k]||'--mute';
const rect=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(o.s||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};
function wrap(s,w,fs){const out=[];let line='';for(const t of String(s).split(' ')){if(line&&tw(line+' '+t,fs||12)>w){out.push(line);line=t}else line=line?line+' '+t:t}if(line)out.push(line);return out}
const lines=(x,y,L,o)=>L.map((s,i)=>T(x,y+i*16,s,o)).join('');
const path=(P,o)=>'<path d="M'+P.map(p=>r1(p[0])+' '+r1(p[1])).join('L')+'" fill="none" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.w||1.6)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+' stroke-linejoin="round"/>';
function arrow(x1,y1,x2,y2,o){o=o||{};const c=o.c||'var(--mute)',a=Math.atan2(y2-y1,x2-x1),h=8,p=(d,s)=>r1(x2-h*Math.cos(a+s*d))+','+r1(y2-h*Math.sin(a+s*d));
  return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2-5*Math.cos(a))+'" y2="'+r1(y2-5*Math.sin(a))+'" stroke="'+c+'" stroke-width="'+(o.w||1.7)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/><polygon points="'+r1(x2)+','+r1(y2)+' '+p(.42,1)+' '+p(.42,-1)+'" fill="'+c+'"/>'}
const cross=(x,y,c)=>'<path d="M'+r1(x-6)+' '+r1(y-6)+'l12 12m0 -12l-12 12" stroke="'+(c||'var(--bad)')+'" stroke-width="3" stroke-linecap="round"/>';

const head=(s,y,W)=>{const t=wrap(s,W-6,13);return [lines(2,y+13,t,{fs:13,w:700}),y+t.length*16+6]},foot=(s,y,W)=>{const t=wrap(s,W-8,12);return [lines(2,y+13,t,{fill:'var(--mute)'}),y+t.length*16+6]};
const show=v=>v===null||v===undefined?'':String(v).replace('-','−');

// ---- thread blocks over a row or a matrix. o: {data: [numbers] or [[row], ..] (or rows, cols), block: threads per block, or [rows, cols], thread: the thread to look at, as its number (a row) or [row, col],
//      out: the same shape, written by the thread, say: false hides the sentence, names: false hides the block names, title, note, width}. Threads without work stand dashed outside the data.
function blocks(o){style();o=o||{};const W=o.width||360,D=o.data?(Array.isArray(o.data[0])?o.data:[o.data]):[...Array(o.rows||1)].map(()=>Array(o.cols).fill('')),flat=!(o.data&&Array.isArray(o.data[0]))&&!o.rows,R=D.length,C=D[0].length,[br,bc]=Array.isArray(o.block)?o.block:[1,o.block],gr=Math.ceil(R/br),gc=Math.ceil(C/bc);
  const O=o.out?(Array.isArray(o.out[0])?o.out:[o.out]):null,t=o.thread===undefined?null:Array.isArray(o.thread)?o.thread:[0,o.thread];
  const all=D.flat().concat(O?O.flat():[]).map(show),cw=Math.max(26,o.names===false?0:Math.ceil((tw(flat?'thread block 00':'thread block (0, 0)',12)*1.1+2)/bc),Math.min(46,Math.max(...all.map(s=>tw(s,12)))*1.08+9)),ch=26,gap=8,nh=o.names===false?4:19,per=Math.max(1,Math.min(gc,Math.floor((W-4+gap)/(bc*cw+gap)))),scale=(bc*cw>W-4)?(W-4)/(bc*cw):1,w=cw*scale;let y=2,b='',q;
  if(o.title){[q,y]=head(o.title,y,W);b+=q}
  for(let g=0;g<gr;g++)for(let s=0;s<gc;s+=per){for(let k=s;k<Math.min(gc,s+per);k++){const x0=2+(k-s)*(bc*w+gap),me=t&&Math.floor(t[0]/br)===g&&Math.floor(t[1]/bc)===k,nm=flat?'thread block '+k:'thread block ('+g+', '+k+')';
      if(o.names!==false)b+=T(x0+1,y+13,nm,{fill:me?'var(--ink)':'var(--mute)',w:me?700:0});
      for(let r=0;r<br;r++)for(let c=0;c<bc;c++){const i=g*br+r,j=k*bc+c,in_=i<R&&j<C,L=t&&t[0]===i&&t[1]===j,x=x0+c*w,yy=y+nh+r*ch;b+=rect(x+.5,yy,w-1,ch-2,in_?tint(L?'--c2':'--c1',L?40:(g+k)%2?26:12):'none',{rx:3,s:L?'var(--c2)':in_?'var(--c1)':'var(--mute)',sw:L?2.4:1,dash:!in_});if(in_)b+=T(x+w/2,yy+16.5,show(D[i][j]),{a:'middle',w:L?700:0})}}
    y+=nh+br*ch+8}
  if(t&&o.say!==false){const i=t[0]*C+t[1],k=Math.floor(t[1]/bc),c=t[1]%bc,g=Math.floor(t[0]/br),r=t[0]%br,work=t[0]<R&&t[1]<C;const a=flat?'Thread block '+k+', thread '+c+': '+k+' × '+bc+' + '+c+' = number '+t[1]:'Thread block ('+g+', '+k+'), thread ('+r+', '+c+'): row '+g+' × '+br+' + '+r+' = '+t[0]+', column '+k+' × '+bc+' + '+c+' = '+t[1]+(work?'; place '+t[0]+' × '+C+' + '+t[1]+' = '+i:'');
    const e=!work?'. Outside the data: no work.':(o.data?'. It reads '+show(D[t[0]][t[1]]):'')+(O?(o.data?' and writes ':'. It writes ')+show(O[t[0]][t[1]]):'')+'.';const L=wrap(a+e,W-8,12.5);b+=lines(2,y+13,L,{fs:12.5});y+=L.length*16+6}
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+2,b,o.aria||(o.title||'Thread blocks')+': '+gr*gc+' thread blocks of '+br*bc+' threads over '+(flat?C+' numbers':R+' rows and '+C+' columns'))}

// ---- a warp over time: one row per instruction, one cell per lane. o: {lanes: 32, steps: [{text, on: [numbers of the lanes that take part] | function(lane) | true, kind}], upTo: show only the first steps, count: false hides "17 of 32 work", title, note, width}
function warp(o){style();o=o||{};const W=o.width||360,n=o.lanes||32,wide=W>=620,lw=wide?250:0,cw=(W-4-lw)/n,ch=wide?20:16,up=o.upTo===undefined?o.steps.length:o.upTo;let y=2,b='',q;if(o.title){[q,y]=head(o.title,y,W);b+=q}
  b+=T(2+lw,y+12,'lane');y+=16;for(let l=0;l<n;l++)if(n<=16||l%8===0||l===n-1)b+=T(2+lw+(l+.5)*cw,y+12,l,{a:'middle',fill:'var(--mute)'});y+=18;let used=0,sum=0;
  o.steps.forEach((s,i)=>{const on=l=>s.on===true||s.on===undefined?true:typeof s.on==='function'?s.on(l):s.on.includes(l),k=[...Array(n)].filter((_,l)=>on(l)).length,c=kc(s.kind||'calculate'),vis=i<up,txt=(i+1)+'. '+s.text,num_=o.count===false?'':k+' of '+n+' work';if(vis){used+=k;sum+=n}
    const L=wrap(txt+(num_?' ('+num_+')':''),wide?lw-12:W-6,12.5);if(vis)b+=lines(2,y+(wide?14:13),L,{fs:12.5});const y0=wide?y:y+L.length*16+3;
    for(let l=0;l<n;l++)b+=rect(2+lw+l*cw+.5,y0,cw-1.5,ch,vis?(on(l)?tint(c,55):'none'):'none',{rx:2,s:vis?(on(l)?'var('+c+')':'var(--mute)'):'var(--line)',dash:vis&&!on(l)});
    y=wide?y0+Math.max(ch,L.length*16)+6:y0+ch+7});
  if(o.count!==false&&sum){const L=wrap('So far '+used+' of '+sum+' places in this table did work: '+Math.round(100*used/sum)+' %.',W-6,12.5);b+=lines(2,y+13,L,{fs:12.5,w:600});y+=L.length*16+4}
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+2,b,o.aria||(o.title||'A warp')+': '+o.steps.map((s,i)=>(i+1)+' '+s.text).join('; '))}

// ---- the memories, from near to far. o: {show: [keys], lit: key, title, note, width}. Sizes from cudaDeviceProp, speeds from runs/s06_limits.txt, runs/s07_memory_levels.txt and runs/s21_overlap.txt
const MEM=/*MEM*/[{"key":"registers","name":"registers","who":"one thread","size":"262,144 bytes per SM","wait":"no waiting","speed":"as fast as the calculation"},{"key":"shared","name":"shared memory","who":"one thread block","size":"at most 101,376 bytes per thread block (__shared__ arrays: 49,152)","wait":"34 cycles","speed":"31.3 TB per second"},{"key":"l1","name":"L1 cache","who":"one SM","size":"more than 65,536 bytes per SM (walked)","wait":"44 cycles","speed":"27.4 TB per second"},{"key":"l2","name":"L2 cache","who":"the whole card","size":"100,663,296 bytes","wait":"372 cycles","speed":"7.5 TB per second"},{"key":"device","name":"device memory","who":"the whole card","size":"33.7 billion bytes","wait":"954 cycles","speed":"1.70 TB per second"},{"key":"host","name":"the processor’s memory","who":"the processor","size":"outside the card","wait":"","speed":"0.029 TB per second (copy)","far":true}]/*ENDMEM*/;
function memory(o){style();o=o||{};const W=o.width||360,M=MEM.filter(m=>!o.show||o.show.includes(m.key));let y=2,b='',q;if(o.title){[q,y]=head(o.title,y,W);b+=q}
  M.forEach((m,i)=>{const inset=Math.max(0,(M.length-1-i))*Math.min(26,W/30),x=2+inset/2,w=W-4-inset,lit=o.lit===m.key,wide=W>=700,name=wrap(m.name,wide?170:w-18,13),facts=wide?[wrap(m.who,170,12),wrap(m.size,150,12),wrap(m.wait,130,12),wrap(m.speed,150,12)]:[wrap(m.who+'; '+m.size,w-18,12).concat(wrap([m.wait,m.speed].filter(Boolean).join('; '),w-18,12))],h=wide?Math.max(name.length*16,...facts.map(f=>f.length*16))+14:name.length*16+facts[0].length*16+14;
    b+=rect(x,y,w,h,tint(lit?'--c2':m.far?'--c5':'--c1',lit?30:22-i*3),{rx:7,s:'var('+(lit?'--c2':m.far?'--c5':'--c1')+')',sw:lit?2.4:1.1})+lines(x+9,y+20,name,{fs:13,w:700});
    if(wide){const cw=(w-18-160)/4;facts.forEach((f,k)=>b+=lines(x+9+160+k*cw,y+20,f))}else b+=lines(x+9,y+20+name.length*16,facts[0]);y+=h+6});
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+2,b,o.aria||M.map(m=>m.name+': '+m.size+', '+m.speed).join('; '))}

// ---- the two limits: calculations per byte to the right, calculations per second upwards, both in steps of ten. o: {memory: bytes per second (1.70e12), peak: calculations per second (121e12), points: [{name, bytes, calculations, us, kind}], from, to: the ends of the axis below, title, note, width}
function limits(o){style();o=o||{};const W=o.width||360,mem=o.memory||1.70e12,pk=o.peak||121e12,Q=(o.points||[]).map(p=>({...p,x:p.calculations/p.bytes,y:p.calculations/(p.us*1e-6)})),lx=Math.log10,x0=o.from||Math.min(.1,...Q.map(p=>p.x))/1.5,x1=o.to||Math.max(1000,...Q.map(p=>p.x))*1.5,yt=pk*2.4,yb=Math.min(mem*x0*.8,...Q.map(p=>p.y*.5));let y=2,b='',q;if(o.title){[q,y]=head(o.title,y,W);b+=q}
  const L=54,H=Math.max(230,Math.min(330,W*.6)),top=y+20,X=v=>L+(lx(v)-lx(x0))/(lx(x1)-lx(x0))*(W-L-10),Y=v=>top+(lx(yt)-lx(v))/(lx(yt)-lx(yb))*H;b+=T(2,y+13,'calculations per second',{fill:'var(--mute)'});
  const name=v=>v>=1e12?num(v/1e12)+' T':v>=1e9?num(v/1e9)+' G':num(v/1e6)+' M';
  for(let e=Math.ceil(lx(yb));e<=lx(yt);e++){const v=10**e;b+='<line x1="'+L+'" x2="'+(W-10)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="var(--line)"/>'+T(L-6,Y(v)+4,name(v),{a:'end',fill:'var(--mute)'})}
  for(let e=Math.ceil(lx(x0));e<=lx(x1);e++){const v=10**e;b+='<line y1="'+top+'" y2="'+r1(top+H)+'" x1="'+r1(X(v))+'" x2="'+r1(X(v))+'" stroke="var(--line)"/>'+T(X(v),top+H+15,e<0?String(v).slice(0,5):num(v),{a:'middle',fill:'var(--mute)'})}
  const k=pk/mem;b+=path([[X(x0),Y(mem*x0)],[X(k),Y(pk)]],{c:'var(--c1)',w:3})+path([[X(k),Y(pk)],[X(x1),Y(pk)]],{c:'var(--c4)',w:3});
  Q.forEach((p,i)=>{const px=X(p.x),py=Y(p.y),c='var('+kc(p.kind||'calculate')+')',lim=Math.min(mem*p.x,pk);b+='<line x1="'+r1(px)+'" x2="'+r1(px)+'" y1="'+r1(py)+'" y2="'+r1(Y(lim))+'" stroke="'+c+'" stroke-dasharray="3 3"/><circle cx="'+r1(px)+'" cy="'+r1(py)+'" r="9" fill="var(--card)" stroke="'+c+'" stroke-width="2"/>'});
  const used=[];Q.forEach((p,i)=>{let px=X(p.x),py=Y(p.y);b+=T(px,py+4,i+1,{a:'middle',w:700})});y=top+H+22;const ax=wrap('calculations per byte read or written',W-L,12);b+=lines(L,y+11,ax,{fill:'var(--mute)'});y+=ax.length*16+8;
  const key=(c,s)=>{const t=wrap(s,W-34,12.5);b+=rect(3,y+5,16,4,c,{s:c,rx:1})+lines(26,y+12,t,{fs:12.5});y+=t.length*16+3};key('var(--c1)','the memory’s limit: '+(mem/1e12).toFixed(2)+' TB per second');key('var(--c4)','the limit of the calculations: '+num(Math.round(pk/1e12))+' T per second');
  Q.forEach((p,i)=>{const lim=Math.min(mem*p.x,pk),t=wrap(p.name+': '+Math.round(100*p.y/lim)+' % of its limit',W-34,12.5);b+=T(10,y+12,i+1,{a:'middle',w:700})+lines(26,y+12,t,{fs:12.5});y+=t.length*16+3});
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+4,b,o.aria||'Two limits: '+Q.map(p=>p.name).join(', '))}

// ---- who works when. o: {rows: ['host', 'copy', 'kernel'], segments: [{row: number, from, to, text, kind}], unit: 'µs', end, marks: [{at, text}], title, note, width}. A label that does not fit becomes a letter, explained below.
function timeline(o){style();o=o||{};const W=o.width||360,u=o.unit||'µs',S=o.segments,end=o.end||Math.max(...S.map(s=>s.to)),L=Math.max(...o.rows.map(r=>tw(r,12.5)))*1.06+12,X=t=>L+t/end*(W-L-8);let y=2,b='',q;if(o.title){[q,y]=head(o.title,y,W);b+=q}const y0=y,rh=36,legend=[];
  o.rows.forEach((r,i)=>{b+=T(2,y0+i*rh+22,r,{fs:12.5,w:600})+'<line x1="'+r1(L)+'" x2="'+(W-8)+'" y1="'+(y0+i*rh+32)+'" y2="'+(y0+i*rh+32)+'" stroke="var(--line)"/>'});
  S.forEach(s=>{const x=X(s.from),w=X(s.to)-x,c=kc(s.kind),yy=y0+s.row*rh+4;b+=rect(x+.5,yy,Math.max(2,w-1),26,s.kind==='wait'?'none':tint(c,36),{rx:3,s:'var('+c+')',dash:s.kind==='wait'});if(!s.text)return;if(tw(s.text,12)*1.05+6<=w)b+=T(x+w/2,yy+17.5,s.text,{a:'middle'});else{let i=legend.indexOf(s.text);if(i<0)i=legend.push(s.text)-1;if(w>=11)b+=T(x+w/2,yy+17.5,String.fromCharCode(97+i),{a:'middle',w:700})}});
  y=y0+o.rows.length*rh;let step=[1,2,5,10,20,50,100,200,500,1000,2000,5000,10000].find(s=>end/s<=(W-L)/52)||end;for(let t=0;t<=end+1e-9;t+=step){const last=t+step>end+1e-9;b+='<line x1="'+r1(X(t))+'" x2="'+r1(X(t))+'" y1="'+y+'" y2="'+(y+5)+'" stroke="var(--mute)"/>'+T(X(t),y+17,num(t)+(t===0?' '+u:''),{a:t===0?'':last?'end':'middle',fill:'var(--mute)'})}y+=24;
  (o.marks||[]).forEach(m=>{b+='<line x1="'+r1(X(m.at))+'" x2="'+r1(X(m.at))+'" y1="'+y0+'" y2="'+(y-24)+'" stroke="var(--c2)" stroke-width="2" stroke-dasharray="4 3"/>';const t=wrap('at '+num(m.at)+' '+u+': '+m.text,W-26,12.5);b+=rect(3,y+6,14,3,'var(--c2)',{s:'var(--c2)',rx:1})+lines(24,y+12,t,{fs:12.5});y+=t.length*16+3});
  legend.forEach((s,i)=>{const t=wrap(s,W-26,12.5);b+=T(10,y+12,String.fromCharCode(97+i),{a:'middle',w:700})+lines(24,y+12,t,{fs:12.5});y+=t.length*16+3});
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+4,b,o.aria||(o.title||'Timeline')+': '+S.map(s=>o.rows[s.row]+' '+(s.text||'')+' '+s.from+' to '+s.to+' '+u).join('; '))}

// ---- times against their limit. o: {bars: [{name, us, limit, kind}], title, note, width}. The filled part is the least time that the card needs; the open rest is what the kernel loses. One scale for all bars.
function bars(o){style();o=o||{};const W=o.width||360,Q=o.bars,max=Math.max(...Q.map(q=>q.us)),fmt=v=>v>=100?num(Math.round(v)):v>=10?v.toFixed(1):v.toFixed(2);let y=2,b='',q;if(o.title){[q,y]=head(o.title,y,W);b+=q}
  for(const p of Q){const c=kc(p.kind||'calculate'),w=Math.max(3,p.us/max*(W-6)),l=p.limit?Math.min(w,Math.max(2,p.limit/max*(W-6))):0,t=wrap(p.name+': '+fmt(p.us)+' µs'+(p.limit?', '+(100*p.limit/p.us<1?'under 1':Math.round(100*p.limit/p.us))+' % of the limit':''),W-6,12.5);b+=lines(2,y+13,t,{fs:12.5});y+=t.length*16+4;b+=rect(3,y,w,18,'none',{rx:3,s:'var('+c+')'})+(l?rect(3,y,l,18,tint('--c4',60),{rx:3,s:'var(--c4)'}):'');y+=27}
  if(Q.some(p=>p.limit)){const t=wrap('filled: the least time that the card’s limits allow',W-30,12);b+=rect(3,y+3,14,11,tint('--c4',60),{rx:2,s:'var(--c4)'})+lines(24,y+13,t,{fill:'var(--mute)'});y+=t.length*16+5}
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+2,b,o.aria||Q.map(p=>p.name+' '+fmt(p.us)+' µs').join('; '))}

// ---- A times B in tiles. o: {rows, inner, cols, tile: [rows, cols], block: [row, col] of the thread block that is looked at, A, B, C: the numbers (left out: empty cells), step: only this k is lit, title, note, width}
function tiles(o){style();o=o||{};const W=o.width||360,M=o.rows,K=o.inner,N=o.cols,[tr,tc]=o.tile,[r,c]=o.block||[0,0],nums=o.A||o.B||o.C,side=W>=560,need=nums?22:10,cs=Math.max(need,Math.min(26,side?(W-30)/(K+N):(W-6)/Math.max(K,N)));let y=2,b='',q;if(o.title){[q,y]=head(o.title,y,W);b+=q}
  const inR=i=>i>=r*tr&&i<(r+1)*tr,inC=j=>j>=c*tc&&j<(c+1)*tc,mat=(x0,y0,R_,C_,D,on,k,name)=>{b+=T(x0,y0+12,name,{fs:12.5,w:600});for(let i=0;i<R_;i++)for(let j=0;j<C_;j++){const L=on(i,j);b+=rect(x0+j*cs+.5,y0+18+i*cs,cs-1,cs-1,tint(k,L?42:8),{rx:2,s:L?'var('+k+')':'var(--line)',sw:L?1.6:1});if(D)b+=T(x0+(j+.5)*cs,y0+18+(i+.5)*cs+4,D[i][j],{a:'middle',w:L?700:0})}};
  const at=(x,yy,w)=>w,kk=v=>o.step===undefined||v===o.step,nA='A: '+M+' x '+K,nB='B: '+K+' x '+N,nC='result: '+M+' x '+N;
  if(side){const xA=2,xB=2+K*cs+16,yB=y,yA=y+K*cs+30;mat(xB,yB,K,N,o.B,(i,j)=>inC(j)&&kk(i),'--c5',nB);mat(xA,yA,M,K,o.A,(i,j)=>inR(i)&&kk(j),'--c1',nA);mat(xB,yA,M,N,o.C,(i,j)=>inR(i)&&inC(j),'--c3',nC);
    const load=tr*K+K*tc,L=wrap('This thread block makes '+tr+' x '+tc+' results. It loads '+tr+' x '+K+' = '+tr*K+' numbers of A and '+K+' x '+tc+' = '+K*tc+' of B, '+load+' together.',K*cs-4,12.5);b+=lines(2,yB+16,L,{fs:12.5});y=yA+22+M*cs+6;const over=yB+16+L.length*16;if(over>yA)y=Math.max(y,over)}
  else{mat(2,y,M,K,o.A,(i,j)=>inR(i)&&kk(j),'--c1',nA);y+=M*cs+26;mat(2,y,K,N,o.B,(i,j)=>inC(j)&&kk(i),'--c5',nB);y+=K*cs+26;mat(2,y,M,N,o.C,(i,j)=>inR(i)&&inC(j),'--c3',nC);y+=M*cs+24;const L=wrap('This thread block makes '+tr+' x '+tc+' results. It loads '+tr+' x '+K+' = '+tr*K+' numbers of A and '+K+' x '+tc+' = '+K*tc+' of B, '+(tr*K+K*tc)+' together.',W-6,12.5);b+=lines(2,y+13,L,{fs:12.5});y+=L.length*16+6}
  if(o.note){[q,y]=foot(o.note,y,W);b+=q}
  return svg(W,y+2,b,o.aria||'A, '+M+' by '+K+', times B, '+K+' by '+N+', in tiles of '+tr+' by '+tc)}

// ---- bytes as boxes with labels. o: {title, fields: [{value: what is in it, name: what it is, bytes, kind, lit}], note, from: the first byte's number (0), numbers: false says how many bytes instead (when fields are left out), width}. A line of boxes breaks where the width ends.
function bytes(o){style();o=o||{};const W=o.width||360;let y=2,b='',x=2,at=o.from||0;if(o.title){const t=wrap(o.title,W-6,13);b+=lines(2,y+13,t,{fs:13,w:700});y+=t.length*16+6}
  const B=o.fields.map(f=>{const mx=Math.min(W-4,210),m=Math.floor((mx-14)/7.4),v=String(f.value),V=[];for(let i=0;i<v.length;i+=m)V.push(v.slice(i,i+m));const nl=wrap(f.name,Math.max(92,Math.max(...V.map(s=>s.length*7.4))),12),w=Math.min(mx,Math.max(34,...V.map(s=>s.length*7.4+14),...nl.map(s=>tw(s,12)*1.07+8),tw(at+' to '+(at+f.bytes-1),12)*1.1+6)),r={f,V,nl,w,at};at+=f.bytes;return r});
  let i=0;while(i<B.length){let j=i,w=0;while(j<B.length&&w+B[j].w<=W-4+.5)w+=B[j++].w;if(j===i)j++;const R=B.slice(i,j),vh=Math.max(...R.map(r=>r.V.length))*16+12,nh=Math.max(...R.map(r=>r.nl.length))*16;x=2;for(const r of R){const c=kc(r.f.kind);b+=T(x+2,y+11,o.numbers===false?(r.f.bytes>1?r.f.bytes+' bytes':'1 byte'):r.f.bytes>1?r.at+' to '+(r.at+r.f.bytes-1):r.at,{fill:'var(--mute)'})+rect(x,y+16,r.w,vh,tint(c,r.f.lit?46:20),{rx:0,s:'var('+c+')',sw:r.f.lit?2.4:1.2})+r.V.map((s,k)=>T(x+r.w/2,y+33+k*16,s.replace(/ /g,'\u00a0'),{a:'middle',mono:true,w:600})).join('')+lines(x+3,y+vh+31,r.nl);x+=r.w}y+=vh+nh+30;i=j}
  const foot=o.note?wrap(o.note,W-8,12):[];b+=lines(2,y+10,foot,{fill:'var(--mute)'});y+=foot.length*16;
  return svg(W,y+2,b,o.aria||(o.title||'bytes')+': '+o.fields.map(f=>f.name+' '+f.value).join(', '))}

const KIND={strip,courseMap,blocks,warp,memory,limits,timeline,bars,tiles,bytes};
const draw=(el,kind,o)=>{o=Object.assign({},o);if(!o.width){let e=el;while(e&&!e.clientWidth)e=e.parentElement;const cs=e&&typeof getComputedStyle!=='undefined'?getComputedStyle(e):null;o.width=e?Math.floor(e.clientWidth-(cs?parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight):0)):360}el.innerHTML=KIND[kind](o);return el};
root.CUW=Object.assign({COURSE,MEM,partOf,place,style,draw,svg,text:T,textWidth:tw,arrow,wrap,num},KIND);
})(typeof window!=='undefined'?window:globalThis);
