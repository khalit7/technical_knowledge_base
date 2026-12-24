// ---- the lesson's figures. Numbers: FAD (50_fa_data.js, written by build_data.py from out/numbers.json, out/cache.json and inputs/prices.json) ----
(function(){
const $=id=>document.getElementById(id);if(!$('fa-f0')||!window.FAD)return;
const D=FAD,C={ok:'var(--good)',no:'var(--bad)',dim:'var(--mute)',a:'var(--c1)',b:'var(--c4)',c:'var(--c5)'};
const leg=a=>'<div class="fa-leg">'+a.map(([c,t])=>'<span><i style="background:'+c+'"></i>'+t+'</span>').join('')+'</div>';
const bar=(l,parts,of,v,lw)=>'<div class="fa-b" style="--lw:'+(lw||96)+'px"><span>'+l+'</span><span class="bar">'+parts.map(([x,c])=>'<i style="width:'+Math.min(100,100*x/of)+'%;background:'+c+'"></i>').join('')+'</span><span class="v">'+v+'</span></div>';
const num=(x,d)=>x.toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const usd=x=>x===0?'$0':x<.01?'$'+x.toFixed(x<.001?7:5):x<100?'$'+x.toFixed(2):'$'+num(Math.round(x));
const sec=x=>x<1?Math.round(1000*x)+' ms':x<10?x.toFixed(2)+' s':Math.round(x)+' s';
// start: a guess
(function(){const G=['turning the question into a vector','searching 5,183 abstracts','putting ten in order (reranker)','the model reads the prompt','the model writes the answer'];
  $('fa-f0').innerHTML='<div class="fa-gs">'+G.map((t,i)=>'<button type="button" data-i="'+i+'">'+t+'</button>').join('')+'</div><p class="fa-cap" id="fa-g" aria-live="polite">Tap your guess, or just read on: section 1 has the clock.</p>';
  $('fa-f0').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;$('fa-f0').querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));$('fa-g').innerHTML='Your guess: <b>'+G[+b.dataset.i]+'</b>. The clock is in <a href="#fa-tl">section 1</a>.'})})();
// section 1: one request as a timeline
(function(){const T=D.one,tot=T[T.length-1].to,col=[C.a,C.a,C.c,C.b,C.ok];
  RD.anim({card:'fa-tlc',ctl:'fa-tlk',n:T.length,ms:4200,list:'sx-fatl',label:'The stages of one request',draw:i=>{$('fa-f1').innerHTML=T.map((r,j)=>'<div class="fa-tr'+(j===i?' now':'')+(j>i?' off':'')+'"><span class="k">'+r.name+'</span><span class="v">'+(j>i?'&nbsp;':sec((r.to-r.from)/1000))+'</span><span class="tk"><i style="left:'+100*r.from/tot+'%;width:max(3px,'+100*(r.to-r.from)/tot+'%);background:'+col[j]+'"></i></span></div>').join('')+
    '<div class="fa-two"><div><div class="k">first word on the screen</div><div class="v">'+(i>=3?sec(T[3].to/1000):'&nbsp;')+'</div></div><div><div class="k">last word</div><div class="v">'+(i>=4?sec(tot/1000):'&nbsp;')+'</div></div></div>'}})})();
// section 2: 300 last words, and several requests at once
(function(){const x=D.last,B=D.bin,n=Math.ceil((Math.max(...x)-D.lo)/B),h=Array(n).fill(0);x.forEach(v=>h[Math.min(n-1,Math.floor((v-D.lo)/B))]++);
  const draw=()=>{const W=Math.min(520,RD.width($('fa-f2'))),H=230,m=Math.max(...h),bw=(W-16)/n,X=v=>8+(v-D.lo)/B*bw,Y=c=>H-34-c/m*(H-100);let s='';
    h.forEach((c,i)=>{const slow=D.lo+(i+.5)*B>D.p95;if(c)s+='<rect x="'+(8+i*bw+.7)+'" y="'+Y(c)+'" width="'+Math.max(1,bw-1.4)+'" height="'+(H-34-Y(c))+'" rx="2" fill="'+(slow?C.no:C.a)+'"/>'});
    const mark=(v,t,y,a)=>'<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+(y+4)+'" y2="'+(H-34)+'" stroke="var(--ink)" stroke-dasharray="3 3"/>'+RD.t(X(v)+(a==='end'?-4:4),y+3,t,{fs:12.5,fill:'var(--ink)',a:a});
    s+=mark(D.p50,'median '+D.p50.toFixed(2)+(W<420?'':' s'),14,'end')+mark(D.mean,'mean '+D.mean.toFixed(2)+' s',14)+mark(D.p95,'slowest 5 of 100 from '+D.p95.toFixed(2)+' s',36,X(D.p95)>W*.55?'end':'');
    for(let v=Math.ceil(D.lo*2)/2;v<=Math.max(...x)+.01;v+=.5)s+=RD.t(X(v),H-16,v.toFixed(1),{fs:12,a:'middle',fill:'var(--mute)'});s+=RD.t(W/2,H-1,'seconds to the last word',{fs:12,a:'middle',fill:'var(--mute)'});
    $('fa-f2').innerHTML=RD.svg(W,H,s,'How long 300 requests took: median '+D.p50+', mean '+D.mean+', slowest five of a hundred from '+D.p95+' seconds')};draw();RD.onResize(draw);RD.onRender(draw);
  const s=$('fa-n'),show=()=>{const k=+s.value,p=1-Math.pow(.95,k);$('fa-nv').textContent=k;$('fa-f2b').innerHTML=bar('at least one is slow',[[p,C.no]],1,Math.round(100*p)+'%',140)};s.oninput=show;show()})();
// section 3: the bill
(function(){const P=D.prices,m=$('fa-bm');m.innerHTML=P.llm.map((x,i)=>'<option value="'+i+'">'+x.name+': $'+x.in.toFixed(2)+' in, $'+x.out.toFixed(2)+' out</option>').join('');
  const draw=()=>{const p=P.llm[+m.value],i=+$('fa-bi').value,o=+$('fa-bo').value,q=Math.round(Math.pow(10,+$('fa-bq').value)/1000)*1000||1000;$('fa-biv').textContent=num(i);$('fa-bov').textContent=o;$('fa-bqv').textContent=num(q);
    const a=i*p.in/1e6,b=o*p.out/1e6,c=$('fa-brr').checked?D.rr*P.rerank/1e6:0,t=a+b+c;
    $('fa-f3').innerHTML=bar('reading',[[a,C.b]],t,usd(a))+bar('writing',[[b,C.ok]],t,usd(b))+bar('reranking',[[c,C.c]],t,usd(c))+'<div class="fa-two"><div><div class="k">one answer</div><div class="v">'+usd(t)+'</div></div><div><div class="k">a month</div><div class="v" id="fa-bt">'+usd(t*q)+'</div></div></div>'};
  ['fa-bm','fa-bi','fa-bo','fa-bq','fa-brr'].forEach(k=>$(k).addEventListener('input',draw));draw()})();
// section 4: smaller work
(function(){const show=k=>{const w=D.work.filter(x=>k!=='u'||!x.other),mx={s:Math.max(...w.map(x=>x.s)),u:Math.max(...w.map(x=>x.u)),r:300}[k];$('fa-f4').innerHTML=w.map(x=>bar(x.name,[[x[k],k==='r'?C.ok:k==='u'?C.c:C.a]],mx,k==='s'?x.s.toFixed(2)+' s':k==='u'?'$'+x.u.toFixed(2):x.r,112)).join('')+(k==='u'?'<p class="fa-cap">1,000 answers, reading and writing only, at Haiku 5.5\'s prices, in wren\'s tokens. The smaller model is left out: it has another price.</p>':k==='r'?'<p class="fa-cap">Right answers of 300. Differences of a few claims are within luck: see the ranges in the text.</p>':'<p class="fa-cap">Seconds to the last word, whole chain, median of 300.</p>')};
  RD.seg($('fa-ws'),show);show('s')})();
// section 5: the same beginning
(function(){const F=D.prefix,blk=(t,n,c)=>({t,n,c}),A=[blk('claim',F.claim,'n'),blk('rules and six examples',F.fixed,'f'),blk('three passages',F.pass,'n')],B=[blk('rules and six examples',F.fixed,'f'),blk('three passages',F.pass,'n'),blk('claim',F.claim,'n')],tot=F.claim+F.fixed+F.pass;
  const S=[[A,0,'Claim first, first request'],[A,0,'Claim first, second request'],[B,0,'Fixed text first, first request'],[B,1,'Fixed text first, second request']];
  RD.anim({card:'fa-pxc',ctl:'fa-pxk',n:4,ms:5000,list:'sx-fapx',label:'Two orders, two requests each',draw:i=>{$('fa-f5').innerHTML=leg([[C.b,'read now'],[C.ok,'taken from the store']])+S.map(([b,hit,t],j)=>'<p class="fa-h'+(j>i?' off':'')+'">'+t+'</p><div class="fa-px'+(j>i?' off':'')+(j===i?' now':'')+'">'+b.map(x=>'<i style="flex:'+Math.max(x.n,tot*.115)+' 1 0;min-width:'+(x.t==='claim'?44:0)+'px;background:'+(hit&&x.c==='f'?C.ok:C.b)+'"><span>'+x.t+'</span></i>').join('')+'</div>').join('')}})})();
// section 6: the answer cache
(function(){let set='SciFact';const s=$('fa-acl'),draw=()=>{const c=D.cache[set],k=String(+(s.value/100).toFixed(2)),h=c.at[k],t=h.reduce((a,b)=>a+b,0),col=set==='SciFact'?[C.no,C.ok,C.dim,C.c]:[C.no,C.ok],nm=set==='SciFact'?['the opposite verdict','same verdict, same study','same study, neither verdict known','something else']:['another subject','same subject'];
    $('fa-acv').textContent=(s.value/100).toFixed(2);$('fa-acf').innerHTML='<p class="fa-h">'+num(Math.round(t))+' hits among '+num(c.n)+' questions</p>'+h.map((x,i)=>bar(nm[i],[[x,col[i]]],c.max,num(Math.round(x)),150)).join('')};
  s.oninput=draw;RD.seg($('fa-acs'),m=>{set=m;draw()});draw()})();
// section 7: a queue of five, then the measured load
(function(){const N=5,w=1.5;RD.anim({card:'fa-qc',ctl:'fa-qk',n:N,ms:3800,list:'sx-faq',label:'Five requests, one after the other',draw:i=>{const W=N*w+.5;$('fa-f7').innerHTML=leg([['var(--dim)','waits'],[C.c,'is being worked on']])+Array.from({length:N},(_,j)=>{const at=j,st=j*w;return '<div class="fa-tr'+(j>i?' off':'')+(j===i?' now':'')+'"><span class="k">request '+(j+1)+', comes at '+at+' s</span><span class="v">'+(j>i?'&nbsp;':'waits '+(st-at).toFixed(1)+' s')+'</span><span class="tk"><i style="left:'+100*at/W+'%;width:'+100*(st-at)/W+'%;background:var(--dim)"></i><i style="left:'+100*st/W+'%;width:'+100*w/W+'%;background:'+C.c+'"></i></span></div>'}).join('')}})})();
(function(){let m='1';const L=D.load,ttl=$('fa-lt').textContent,cap=$('fa-lc').textContent;
  // third state: a drawing of three steps (what each part of the card does); widths are chosen for the eye, not measured
  const st=(t,f,n,w)=>'<p class="fa-h">'+t+'</p>'+['memory','computing'].map((k,j)=>'<div class="fa-b" style="--lw:78px;grid-template-columns:var(--lw) minmax(0,1fr)"><span>'+k+'</span><span class="bar" style="gap:'+(j&&n>1?2:0)+'px">'+(j?Array.from({length:n},(_,i)=>'<i style="width:'+w+'%;background:'+[C.b,C.ok,C.c,C.a][n>1?i%4:0]+'"></i>').join(''):'<i style="width:'+f+'%;background:var(--mute)"></i>')+'</span></div>').join('');
  const step=()=>{$('fa-f7b').innerHTML=leg([['var(--mute)','fetches the weights'],[C.b,'computes; another colour is another person']])+st('Reading: one person, 1,192 tokens',10,1,100)+st('Writing: one person, one token',88,1,3)+st('Writing: twelve people, one token each',88,12,3)};
  const show=()=>{$('fa-lt').textContent=m==='s'?'Inside one step: which part of the card is busy?':ttl;$('fa-lc').textContent=m==='s'?'A drawing of the idea, not a measurement. Each pair of bars is one step of the model, from left to right. Reading keeps the computing units busy. Writing mostly waits for the weights, and that wait is the same for one person or twelve.':cap;if(m==='s')return step();const r=L[m],mx=Math.max(...Object.values(L).flat().map(x=>x.p95));$('fa-f7b').innerHTML=leg([[C.a,'median'],[C.no,'slowest five of a hundred, from']])+r.map(x=>'<p class="fa-h">'+x.rate+' a second</p>'+bar('median',[[x.p50,C.a]],mx,x.p50.toFixed(1)+' s',62)+bar('slowest',[[x.p95,C.no]],mx,x.p95.toFixed(1)+' s',62)).join('')};RD.seg($('fa-ls'),k=>{m=k;show()});show()})();
})();
