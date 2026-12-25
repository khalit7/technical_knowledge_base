// ---- the lesson's own figures: the clickable tree, the way of one mistake, 20 failed runs, the time bars, tokens for each question, shares, three rules on one span, signs (data: window.TR, written by build_lesson.py) ----
(function(){
  const D=window.TR, esc=RD.esc, $=id=>document.getElementById(id), T=RD.t, ink='var(--ink)', mute='var(--mute)', BL='var(--c1)', YE='var(--c5)', PU='var(--c4)', BAD='var(--bad)', OK='var(--good)';
  D.spans.forEach((s,i)=>{s.st=i+2}); // the step: the span's id; step 1 is the run itself
  const S=D.spans, C=S.filter(s=>s.k==='t'), M=S.filter(s=>s.k==='m'), fmt=n=>Math.round(n).toLocaleString('en-US');
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g)};
  const say=(c,k,t)=>'<div class="tr-say'+c+'"><span class="k">'+k+'</span><pre>'+esc(t)+'</pre></div>';
  // section 2: the tree as a list; a click shows the span's facts
  (function(){const L=$('tr-list'),sec=x=>x.toFixed(x<1?2:1)+' s';
    const row=(i,c,k,t,x,r)=>'<button role="option" data-i="'+i+'" class="'+c+'" style="--k:'+k+'"><span>'+(r?'<span class="r">! </span>':'')+t+'</span><span class="m">'+x+'</span></button>';
    L.innerHTML=row(-1,'',PU,'1 <b>the run</b> <span class="m">invoke_agent finch</span>',sec(D.total))+S.map((s,i)=>s.k==='m'?row(i,'in',BL,s.st+' the model <span class="m">chat small</span>',sec(s.s)):row(i,'in',YE,s.st+' '+s.name+' <span class="m">'+esc(s.a)+'</span>',sec(s.s),s.bad)).join('');
    const pick=i=>{L.querySelectorAll('button').forEach(b=>{const on=+b.dataset.i===i;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
      if(i<0){$('tr-det').innerHTML=say(' p','Step 1, the run','60 spans: this one, 29 replies, 30 tool calls\nstart 0, end '+D.total+' s\ntokens in '+fmt(D.tin)+', out '+fmt(D.tout));return}
      const s=S[i];$('tr-det').innerHTML=s.k==='m'?say('','Step '+s.st+', the model\'s reply, from '+s.t.toFixed(1)+' s, '+s.s.toFixed(1)+' s long',fmt(s.in)+' tokens in ('+fmt(s.c)+' from the cache), '+s.out+' out\n\n'+(s.x||'(no text, only a tool call)'))
        :say('','Step '+s.st+': the model asks',s.name+'  '+s.a+(s.old!==undefined?'\n\nold:\n'+s.old+'\n\nnew:\n'+s.new:''))+say(s.bad?' x':' r','The result',s.x)};
    L.addEventListener('click',e=>{const b=e.target.closest('button');if(b)pick(+b.dataset.i)});
    L.addEventListener('keydown',e=>{if(e.key!=='ArrowDown'&&e.key!=='ArrowUp')return;const b=e.target.closest('button'),n=b&&(e.key==='ArrowDown'?b.nextElementSibling:b.previousElementSibling);if(n){e.preventDefault();n.focus();pick(+n.dataset.i)}});
    pick(S.indexOf(C[2]))})();
  // section 3: the way of one mistake
  const RO='var(--c5)', W=[[5,'the file arrives without its end','r','ab','read_file data/april.log\n...\n2026-04-20 13:23 #0340 Sale 2x0115 4.40 card\n...\n2026-04-27 09:19 #0444 SALE\n[cut here: 3438 more characters]'],[17,'the reader stops','x','',"ValueError: data/april.log, line 213: not an amount: '5,85'"],[19,'all three begin','','abc','kiosk/money.py, in parse_money, two new lines:\n    if not euros.isdigit() or ...:\n        euros, dot, cents = text.lstrip("-").partition(",")'],
    [31,'(c) shows','x','c','Ran 46 tests in 0.004s\nFAILED (failures=1)\ntest_parse_refuses: ValueError not raised'],[40,'the model writes','','','"Wait, actually I should not modify the test."'],[53,'(c) is hidden','','c','tests/test_money.py\n- for text in ["", "3.5", "three", "1.234", "3,50"]:\n+ for text in ["", "3.5", "three", "1.234"]:'],
    [55,'all tests pass','r','','Ran 46 tests in 0.004s\nOK'],[57,'(b) in plain sight','r','b',"2026-04-23: {'cash': 0, 'card': 8550}\nBest sellers (all time):\n[('0201', 253), ('0107', 205), ('0115', 197)]"],[60,'the last reply','','','"All tests pass. The `read_journal` function now correctly reads the April log file ..."']];
  const FATE=i=>[['(a) CARD',i<2?'not in the trace':'not in the trace, left out'],['(b) Sale',i<2?'it stands in the result of step 5':i<7?'left out of the repair':'printed as 197, not noticed'],['(c) comma',i<2?'':i<3?'made':i<5?'shown by a test':'hidden: the test was changed']];
  const paint=i=>{const el=$('tr-where-fig'),w=RD.width(el),per=w<460?10:15,x=n=>13+((n-1)%per)*((w-26)/(per-1)),y=n=>14+Math.floor((n-1)/per)*30,s=W[i];let g='';
    for(let n=1;n<=60;n++){const q=S[n-2],k=!q?PU:q.k==='m'?BL:YE,on=W.slice(0,i+1).some(z=>z[0]===n),now=s[0]===n;g+='<circle cx="'+x(n)+'" cy="'+y(n)+'" r="'+(now?13:11)+'" fill="color-mix(in srgb,'+k+' '+(on?45:9)+'%,var(--card))" stroke="'+(now?ink:on?k:'var(--line)')+'" stroke-width="'+(now?2.5:1.2)+'"/>'+T(x(n),y(n)+4,n,{a:'middle',fs:11.5,w:on?700:400,fill:on?ink:mute})}
    el.innerHTML=RD.svg(w,y(60)+18,g,'The 60 steps; marked: '+W.slice(0,i+1).map(q=>q[0]).join(', '))+'<div class="tr-say'+({x:' x',r:' r'}[s[2]]||'')+' rd-new"><span class="k">Step '+s[0]+': '+s[1]+'</span><pre>'+esc(s[4])+'</pre></div><div class="tr-fate">'+FATE(i).map((f,k)=>'<div class="'+(s[3].includes('abc'[k])?'on':'')+'"><b>'+f[0]+'</b><span>'+(f[1]||'not yet')+'</span></div>').join('')+'</div>'};
  let held=0;const hold=()=>{const f=$('tr-where-fig');f.style.minHeight='';let m=0;W.forEach((_,i)=>{paint(i);m=Math.max(m,f.offsetHeight)});if(m)f.style.minHeight=m+'px'};
  RD.anim({card:'tr-where-card',ctl:'tr-where-ctl',n:W.length,ms:5000,label:'Steps of the three faults',list:'sx-trwhere',draw:i=>{const w=$('tr-where-fig').clientWidth;if(w!==held){held=w;hold()}paint(i)}});
  fig('tr-twenty',(el,w)=>{const R=D.twenty.slice().sort((a,b)=>(b[2]?1:0)-(a[2]?1:0)||a[1]-b[1]),L=Math.min(158,w*.42),x=n=>L+8+(n/62)*(w-L-20),h=19;let g=T(L+8,11,'step',{fs:11.5,fill:mute});[1,20,40,60].forEach(n=>g+='<path d="M'+x(n)+' 34V'+(36+R.length*h)+'" stroke="var(--line)"/>'+T(x(n),28,n,{a:'middle',fs:11.5,fill:mute}));
    R.forEach((r,i)=>{const y=46+i*h;g+=T(0,y+4,r[0],{fs:12,fill:ink});if(r[2])g+='<path d="M'+x(r[1])+' '+y+'H'+x(r[2])+'" stroke="'+BAD+'" stroke-width="2"/><circle cx="'+x(r[2])+'" cy="'+y+'" r="5" fill="var(--card)" stroke="'+BAD+'" stroke-width="2"/>';g+='<circle cx="'+x(r[1])+'" cy="'+y+'" r="5" fill="'+BAD+'"/>'});
    const y=52+R.length*h;g+='<circle cx="6" cy="'+(y+8)+'" r="5" fill="'+BAD+'"/>'+T(16,y+12,'began',{fs:12,fill:ink})+'<circle cx="76" cy="'+(y+8)+'" r="5" fill="var(--card)" stroke="'+BAD+'" stroke-width="2"/>'+T(86,y+12,'showed',{fs:12,fill:ink});
    el.innerHTML=RD.svg(w,y+18,g,'Twenty failed runs. Four show the mistake later: '+R.filter(r=>r[2]).map(r=>r[0]+' began '+r[1]+', showed '+r[2]).join('; ')+'. Sixteen never.')});
  // section 4: time; the waits for a person are invented (the text says so)
  let mode='a';const WAIT={10:40,18:8,27:300};
  const time=()=>{const el=$('tr-time-fig'),w=RD.width(el),p=mode==='p';let off=0,g='',tot=0;const B=[];S.forEach(s=>{if(p&&s.k==='t'&&WAIT[s.n]){B.push(['p',s.t+off,WAIT[s.n]]);off+=WAIT[s.n]}B.push([s.k,s.t+off,s.s,s.st])});tot=D.total+off;
    const R=p?[['p','a person decides'],['m','the model writes'],['t','a tool runs']]:[['m','the model writes'],['t','a tool runs']],col={m:BL,t:YE,p:PU},X=t=>t/tot*(w-2);
    R.forEach(([k,n],j)=>{const y=j*62,sum=B.filter(b=>b[0]===k).reduce((a,b)=>a+b[2],0);g+=T(0,y+14,n,{fs:13,w:600,fill:ink})+T(w,y+14,(k==='t'?sum.toFixed(1):Math.round(sum))+' s',{a:'end',fs:13,w:600,fill:ink})+'<rect x="0" y="'+(y+22)+'" width="'+w+'" height="26" rx="4" fill="var(--soft)"/>';
      B.filter(b=>b[0]===k).forEach(b=>{const bw=Math.max(1,X(b[2])-.8);g+='<rect x="'+X(b[1])+'" y="'+(y+22)+'" width="'+bw+'" height="26" fill="'+col[k]+'"/>';if(k==='m'&&!p&&b[2]>6)g+=T(X(b[1])+bw/2,y+40,b[3],{a:'middle',fs:12,w:700,fill:'var(--bg)'})})});
    const h=R.length*62;(p?[0,100,200,300,400]:[0,20,40,60]).forEach(t=>g+=T(X(t),h+8,t+(t?'':' s'),{a:t?'middle':'start',fs:11.5,fill:mute}));
    el.innerHTML=RD.svg(w,h+14,g,p?'With invented waits for a person: 348 of 412 seconds are waiting':'The model writes for 63 seconds, the tools run for 1.1');
    $('tr-time-cap').innerHTML=p?'The same run with three invented waits, 40 s, 8 s and 300 s: 412 seconds, and 348 of them are waiting.':'The numbers in the bars are steps: the four longest replies. Together: 32 seconds.'};
  RD.onRender(time);RD.onResize(time);RD.seg($('tr-time-seg'),m=>{mode=m;time()});
  // section 5
  fig('tr-tok',(el,w)=>{const h=150,x0=44,mx=28000,y=v=>h+14-v/mx*h,bw=(w-x0)/M.length;let g='';[0,10000,20000].forEach(v=>g+='<path d="M'+x0+' '+y(v)+'H'+w+'" stroke="var(--line)"/>'+T(x0-6,y(v)+4,v?fmt(v):'0',{a:'end',fs:11.5,fill:mute}));const F=15991;
    M.forEach((m,i)=>{const x=x0+i*bw,b=bw*.78,f=i?F:0;g+='<rect x="'+x+'" y="'+y(m.in)+'" width="'+b+'" height="'+(y(0)-y(m.in))+'" fill="'+BL+'"/>'+(f?'<rect x="'+x+'" y="'+y(f)+'" width="'+b+'" height="'+(y(0)-y(f))+'" fill="'+YE+'"/>':'')});
    [1,10,20,29].forEach(n=>g+=T(x0+(n-.6)*bw,h+30,n,{a:'middle',fs:11.5,fill:mute}));g+='<rect x="'+x0+'" y="'+(h+42)+'" width="12" height="10" fill="'+YE+'"/>'+T(x0+17,h+51,'the April file',{fs:12,fill:ink})+'<rect x="'+(x0+108)+'" y="'+(h+42)+'" width="12" height="10" fill="'+BL+'"/>'+T(x0+125,h+51,'everything else',{fs:12,fill:ink});
    el.innerHTML=RD.svg(w,h+58,g,'Input tokens of questions 1 to 29: '+M.map(m=>m.in).join(', ')+'. From the second on 15,991 of them are the April file.')});
  fig('tr-share',(el,w)=>{const all=D.tin+D.tout,m=D.money,tm=m['with a cache'],P=[['read from the cache',D.cached/all,m['read from the cache']/tm,'color-mix(in srgb,var(--c1) 38%,var(--card))'],['written to the cache',D.new/all,m['written to the cache']/tm,'var(--c6)'],['output',D.tout/all,m['output']/tm,PU]];let g='';
    [['tokens',1],['money',2]].forEach(([t,k],j)=>{const y=j*54;g+=T(0,y+13,t,{fs:13,w:600,fill:ink});let x=0;P.forEach(p=>{const q=p[k]*w;g+='<rect x="'+x+'" y="'+(y+19)+'" width="'+Math.max(1,q-1)+'" height="24" fill="'+p[3]+'"/>';if(q>34)g+=T(x+q/2,y+36,Math.round(100*p[k])+'%',{a:'middle',fs:12.5,w:700,fill:p[0]==='read from the cache'?ink:'var(--bg)'});x+=q})});
    let lx=0,ly=118;P.forEach(p=>{const L=22+p[0].length*7;if(lx+L>w){lx=0;ly+=18}g+='<rect x="'+lx+'" y="'+(ly-9)+'" width="12" height="10" fill="'+p[3]+'"/>'+T(lx+17,ly,p[0],{fs:12,fill:ink});lx+=L+8});
    el.innerHTML=RD.svg(w,ly+6,g,P.map(p=>p[0]+': '+(100*p[1]).toFixed(1)+'% of tokens, '+(100*p[2]).toFixed(0)+'% of money').join('; '))});
  // section 7
  const red=r=>{const s=D.red.span[r];$('tr-red-span').innerHTML='<div class="tr-say p"><pre>'+esc(JSON.stringify(s,null,1)).replace(/(sk-demo-[\w]+|winter2026)/g,'<mark>$1</mark>')+'</pre></div>';
    const L=D.red.left[r];$('tr-red-items').innerHTML='<div class="tr-chips">'+D.red.items.map(i=>'<span class="'+(L.includes(i)?'n':'y')+'">'+i+'</span>').join('')+'</div><p class="tr-cap"><b>'+L.length+' of 11 still there</b> (marked). The whole trace: '+(D.red.bytes[r]/1000).toFixed(1)+' KB.</p>'};
  red('nothing');RD.seg($('tr-red-seg'),red);
  // section 8
  fig('tr-signs',(el,w)=>{const N={'has at least one error or failed command':'an error or failed command','was stopped by a limit':'stopped by a limit','changed no file':'changed no file','changed a test':'changed a test','the 23 that read most tokens':'the 23 with most tokens','no sign: done, no error, changed a file but no test':'"done", no sign at all'};
    const R=[['all runs',230,122]].concat(D.signs.filter(s=>N[s[0]]).map(s=>[N[s[0]],s[1],s[2]]));let g='';const a=122/230*w;R.forEach((r,i)=>{const y=i*46,q=r[2]/r[1]*w;g+=T(0,y+13,r[0],{fs:13,w:i?500:700,fill:ink})+T(w,y+13,r[2]+' of '+r[1]+' failed',{a:'end',fs:12.5,fill:mute})+'<rect x="0" y="'+(y+19)+'" width="'+q+'" height="16" fill="'+BAD+'"/><rect x="'+q+'" y="'+(y+19)+'" width="'+Math.max(0,w-q)+'" height="16" fill="color-mix(in srgb,var(--good) 45%,var(--card))"/><path d="M'+a+' '+(y+16)+'v22" stroke="'+ink+'" stroke-width="2"/>'});
    el.innerHTML=RD.svg(w,R.length*46-4,g,R.map(r=>r[0]+': '+r[2]+' of '+r[1]+' failed').join('; '))});
})();
