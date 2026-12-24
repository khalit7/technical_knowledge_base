// The figures of lesson 12, 2D, with the course's shared drawings (PTW). Numbers: PF in 50_js_pf_data.js, which lesson12/build_data.py writes from lesson12/card.json.
(function(){
  if(!window.PTW||!window.RD||!window.PF)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',G='var(--good)',BAD='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('pf-strip').innerHTML=PTW.strip({lesson:12});$('pf-place').textContent=PTW.place(12);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(.5,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(x,y,x2,y2,c,w)=>'<line x1="'+r1(x)+'" y1="'+r1(y)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1.6)+'"/>';
  const spread=(x0,x1,y,c)=>line(x0,y,x1,y,c,2)+line(x0,y-5,x0,y+5,c,2)+line(x1,y-5,x1,y+5,c,2);
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(640,RD.width(el)))})},f2=v=>v.toFixed(2);

  // the start: one bar, four suspects
  fig('pf-f-four',W=>{let b=rect(1,2,W-2,38,mix(B,20),B)+T(W/2,27,'one step, 26 ms: who?',{fs:14,a:'middle',w:650});const n=W<420?2:4,w=(W-2-(n-1)*8)/n;
    [['A','loader'],['B','update'],['C','loss'],['D','scores']].forEach(([k,t],i)=>{const x=1+(i%n)*(w+8),y=52+Math.floor(i/n)*46;b+=rect(x,y,w,38,'var(--card)','var(--dim)',{d:1})+T(x+w/2,y+24,k+': '+t,{fs:14,a:'middle',w:600})});
    return PTW.svg(W,52+Math.ceil(4/n)*46,b,'One step of 26 ms and four suspects: loader, update, loss, scores')});

  // section 1: five parts with their spread
  const rows=(W,R,max,col)=>{let b='',y=0;for(const [n,v,c] of R){b+=T(2,y+14,n,{fs:13,w:600})+T(W-2,y+14,f2(v[0])+' ms',{fs:13,a:'end',w:600});const X=q=>2+q/max*(W-6);b+=rect(2,y+20,X(v[0])-2,20,mix(c||col,36),c||col,{rx:3})+spread(X(v[1]),X(v[2]),y+30,'var(--ink)');y+=50}return [b,y]};
  fig('pf-f-parts',W=>{const max=Math.max(...PF.parts.map(r=>r[1][2]))*1.02,[b,y]=rows(W,PF.parts.map(([n,v])=>[n,v,n==='load'?BAD:B]),max);return PTW.svg(W,y,b,PF.parts.map(([n,v])=>n+' '+f2(v[0])+' ms').join(', '))});

  // section 5: before and after
  const dh=$('pf-dr-h');
  const drawH=i=>{if(!dh)return;const W=Math.min(640,RD.width(dh)),s=PF.hunt[i],max=Math.max(s.a[2],s.b[2])*1.03,[b0,y]=rows(W,[['before',s.a,'var(--c6)'],['with the repair',s.b,s.keep?G:O]],max);
    let b=T(2,17,s.t,{fs:15,w:700})+'<g transform="translate(0,28)">'+b0+'</g>';const gap=s.b[2]<s.a[1],yy=28+y+18;
    b+='<g class="rd-new">'+rect(2,yy-15,14,14,s.keep?mix(G,60):mix(O,60),s.keep?G:O,{rx:3})+T(24,yy-3,gap?'clearly faster: keep':'the ranges overlap: put it back',{fs:14,w:650})+'</g>';dh.innerHTML=PTW.svg(W,yy+8,b,s.t+': before '+f2(s.a[0])+' ms, after '+f2(s.b[0])+' ms. '+(gap?'Keep':'Put back'))};
  const H=dh&&RD.anim({card:'pf-fig-h',ctl:'pf-ctl-h',n:PF.hunt.length,ms:4600,list:'pf-sx-h',label:'Repair',draw:drawH});

  // section 5: the 16 measured combinations
  const sw=$('pf-try-sw'),R4=[['load','loader'],['update','update'],['item','loss'],['cpu','scores']],on={},key=o=>['update','load','item','cpu'].filter(k=>o[k]).join(' ')||'none';let prev=null;
  const drawT=()=>{const el=$('pf-f-try');if(!el)return;const W=Math.min(640,RD.width(el)),now=PF.all[key(on)],old=prev&&PF.all[prev],max=27.2;const [b,y]=rows(W,(old?[['before this change',old,'var(--c6)']]:[]).concat([[old?'now':'no repair yet',now,B]]),max);
    let t='Switch one on.';if(old){t=now[2]<old[1]?'clearly faster':now[1]>old[2]?'clearly slower':'the ranges overlap: no clear difference'}el.innerHTML=PTW.svg(W,y+24,b+T(2,y+16,t,{fs:14,w:650}),t+', '+f2(now[0])+' ms')};
  if(sw)R4.forEach(([k,n])=>{const q=document.createElement('button');q.type='button';q.textContent=n+' repaired';q.setAttribute('aria-pressed','false');q.onclick=()=>{prev=key(on);on[k]=!on[k];q.setAttribute('aria-pressed',String(!!on[k]));drawT()};sw.appendChild(q)});
  stat.push(drawT);

  // section 6: Python's time in one step, three versions
  fig('pf-f-moves',W=>PTW.lanes({lanes:PF.moves.map(([name,bars])=>({name,bars:bars.map(([from,to,kind,label])=>({from,to,kind,label}))})),end:9,unit:'ms',width:W}));

  // section 2: ten steps of the schedule
  fig('pf-f-sched',W=>{const n=10,cols=W<430?5:10,g=5,w=(W-2-(cols-1)*g)/cols;let b='';for(let i=0;i<n;i++){const x=1+(i%cols)*(w+g),y=2+Math.floor(i/cols)*50,k=i<5?0:i<7?1:2;b+=rect(x,y,w,42,[ 'var(--soft)',mix(O,26),mix(G,40)][k],['var(--dim)',O,G][k],{d:k===0})+T(x+w/2,y+18,String(i+1),{fs:14,a:'middle',w:700})+T(x+w/2,y+34,['wait','warm','rec.'][k],{fs:12,a:'middle'})}
    return PTW.svg(W,Math.ceil(n/cols)*50,b,'Steps 1 to 5 wait, 6 and 7 warm up, 8 to 10 are recorded')});

  // section 3: one row of the table, taken apart
  if(PF.row)fig('pf-f-row',W=>{const R=PF.row,X=v=>2+v/R.total*(W-4);let b=T(2,14,R.name+': total '+R.total.toFixed(1)+' µs',{fs:13,w:700})+rect(2,20,W-4,26,mix(B,24),B,{rx:3}),x=0;b+=T(2,66,'what is inside it',{fs:13,w:700});
    R.parts.forEach(([n,v,self])=>{b+=rect(X(x),72,X(x+v)-X(x)-1,26,self?mix(G,44):mix(O,30),self?G:O,{rx:3});x+=v});let y=118;R.parts.forEach(([n,v,self])=>{b+=rect(3,y-11,12,12,self?mix(G,44):mix(O,30),self?G:O,{rx:2})+T(22,y,n+': '+v.toFixed(1)+' µs',{fs:13,w:self?700:400});y+=19});return PTW.svg(W,y-8,b,R.name+' taken apart')});

  // section 4: one recorded step before the repairs and one after, from the trace
  const strip=(W,S)=>{const X=v=>2+v/S.end*(W-4),nm={load:'load',forward:'fwd',backward:'back',update:'update',report:'report'},lab=[];let b=T(2,14,'Python',{fs:13,w:700}),C={load:'var(--c6)',forward:'var(--c4)',backward:'var(--c4)',update:'var(--c4)',report:'var(--c4)'};
    S.labels.forEach(([n,p,q],i)=>{const w=X(q)-X(p);b+=rect(X(p),20,w-1,30,mix(C[n],30),C[n],{rx:2});const t=nm[n];if(w>PTW.textWidth(t,12)*1.1+4)b+=T(X(p)+w/2,40,t,{fs:12,a:'middle'})});
    S.waits.forEach(([p,q])=>{b+='<rect x="'+r1(X(p))+'" y="20" width="'+r1(Math.max(1,X(q)-X(p)))+'" height="30" fill="'+mix('var(--c5)',55)+'" stroke="var(--c5)"/>'});
    b+=T(2,70,'the card',{fs:13,w:700})+rect(2,76,W-4,30,'var(--soft)',L,{rx:2});S.card.forEach(([p,q])=>{b+='<rect x="'+r1(X(p))+'" y="76" width="'+r1(Math.max(.4,X(q)-X(p)))+'" height="30" fill="var(--c1)"/>'});
    b+=T(2,122,'0',{fs:12,fill:M})+T(W-2,122,S.end.toFixed(1)+' ms',{fs:12,a:'end',fill:M});return PTW.svg(W,126,b,S.aria)};
  // section 3: the label around backward and the second thread
  if(PF.twice)fig('pf-f-twice',W=>{const S=PF.twice,X=v=>2+v/S.label*(W-4),t=W<430;let b=T(2,14,'main thread',{fs:13,w:700})+rect(2,20,W-4,30,mix('var(--c4)',26),'var(--c4)',{d:1})+T(W/2,40,t?'backward: stands and waits':'our label backward: stands there and waits',{fs:13,a:'middle'});
    b+=T(2,70,'second thread',{fs:13,w:700})+rect(X(S.from),76,X(S.to)-X(S.from),30,mix(O,40),O)+T(W/2,96,t?'the calls, in their own rows':'the calls of the backward pass, in rows of their own',{fs:13,a:'middle'});
    b+=T(2,122,'0',{fs:12,fill:M})+T(W-2,122,S.label.toFixed(1)+' ms',{fs:12,a:'end',fill:M});return PTW.svg(W,126,b,'The label waits in the main thread while the second thread works; both times go into the table')});
  // section 4: the whole trace, three steps, as a viewer shows it
  if(PF.view)fig('pf-f-view',W=>{const V=PF.view,X=v=>v/V.end*(W-4)+2,nm={load:'load',forward:'f',backward:'back',update:'upd',report:'r'},C={load:'var(--c6)',forward:'var(--good)',backward:'var(--c4)',update:'var(--c2)',report:'var(--c5)'},pal=['var(--c1)','var(--c2)','var(--c4)','var(--c5)','var(--c6)'];let y=0,b='';
    const title=(t,s)=>{b+=T(2,y+14,t,{fs:13,w:700})+(s?T(2,y+30,s,{fs:12,fill:M}):'');y+=s?37:21},small=(q,k)=>{q.forEach(([p,e])=>{b+='<rect x="'+r1(X(p))+'" y="'+y+'" width="'+r1(Math.max(.7,X(e)-X(p)))+'" height="7" fill="'+pal[k%5]+'"/>'});y+=8};
    title('python 2119916: main thread');V.main[0].forEach(([p,e,n])=>{const w=X(e)-X(p),t=W>430?n:n.replace('ProfilerStep','');b+=rect(X(p),y,w-1,18,mix(M,22),M,{rx:1})+(w>PTW.textWidth(t,12)+6?T(X(p)+w/2,y+13,t,{fs:12,a:'middle'}):'')});y+=21;
    const y1=y;V.main[1].forEach(([p,e,n])=>{const w=X(e)-X(p),t=nm[n];b+=rect(X(p),y+3,w-.6,20,mix(C[n],40),C[n],{rx:1,sw:.8});if(w>PTW.textWidth(t,12)+4)b+=T(X(p)+w/2,y+17,t,{fs:12,a:'middle'})});b+='<rect x="1" y="'+y1+'" width="'+(W-2)+'" height="26" fill="none" stroke="var(--acc)" stroke-width="2" rx="4"/>';y+=33;
    V.main.slice(2).forEach(small);y+=8;title('second thread (python)');V.second.forEach((q,k)=>small(q,k+1));y+=8;title('python 0: stream 7','this is the card');
    V.card.forEach((q,k)=>q.forEach(([p,e,n])=>{const w=X(e)-X(p),t=n[0]==='O'?'O':'forw.';b+='<rect x="'+r1(X(p))+'" y="'+(y+4+k*17)+'" width="'+r1(Math.max(.7,w))+'" height="16" fill="'+(n?mix('var(--good)',34):'var(--c1)')+'"/>';if(n&&w>PTW.textWidth(t,11)+1)b+=T(X(p)+w/2,y+16,t,{fs:11,a:'middle'})}));b+='<rect x="1" y="'+y+'" width="'+(W-2)+'" height="42" fill="none" stroke="var(--acc)" stroke-width="2" rx="4"/>';y+=58;b+=T(2,y,'0',{fs:12,fill:M})+T(W-2,y,Math.round(V.end)+' ms',{fs:12,a:'end',fill:M});
    return PTW.svg(W,y+5,b,'Three recorded steps: the labels and calls of the main thread, the second thread with the backward pass, and the card, which stands still during every load')});
  // section 6: the end of one step and the beginning of the next
  if(PF.gap)fig('pf-f-gap',W=>{const S=PF.gap,X=v=>2+(v-S.from)/(S.to-S.from)*(W-4),nm={load:'load',forward:'fwd',backward:'back',update:'update',report:'report'};let b=T(2,14,'Python',{fs:13,w:700});
    S.labels.forEach(([n,p,q])=>{const w=X(q)-X(p),c=n==='load'?'var(--c6)':'var(--c4)';b+=rect(X(p),20,w-1,30,mix(c,30),c,{rx:2});if(n!=='report'&&w>PTW.textWidth(nm[n],12)+4)b+=T(X(p)+w/2,40,nm[n],{fs:12,a:'middle'})});
    const a=X(S.wait[0]),e=X(S.wait[1]);b+='<rect x="'+r1(a)+'" y="20" width="'+r1(e-a)+'" height="30" fill="'+mix('var(--c5)',55)+'" stroke="var(--c5)"/>'+T((a+e)/2,40,W<430?'.item()':'waits at .item()',{fs:12,a:'middle'});
    b+=T(2,70,'the card',{fs:13,w:700})+rect(2,76,W-4,30,'var(--soft)',L,{rx:2});S.card.forEach(([p,q])=>{b+='<rect x="'+r1(X(p))+'" y="76" width="'+r1(Math.max(.6,X(q)-X(p)))+'" height="30" fill="var(--c1)"/>'});
    const g=X(S.ends),h=X(S.again);b+=line(g,114,h,114,BAD,2)+line(g,109,g,119,BAD,2)+line(h,109,h,119,BAD,2)+T((g+h)/2,132,'almost no work for the card',{fs:12,a:'middle',w:600});
    b+=T(2,150,S.from.toFixed(1),{fs:12,fill:M})+T(W-2,150,S.to.toFixed(1)+' ms',{fs:12,a:'end',fill:M});return PTW.svg(W,154,b,'The wait at .item() ends, and only then Python begins its own work; meanwhile the card has almost nothing to do')});
  if(PF.trace)for(const k of ['before','after'])fig('pf-f-tr-'+k,W=>strip(W,PF.trace[k]));
  // section 7: what is left
  if(PF.left)fig('pf-f-left',W=>{const max=Math.max(...PF.left.map(r=>r[1]));let b='',y=0;for(const [n,v] of PF.left){b+=T(2,y+14,n,{fs:13,w:600})+T(W-2,y+14,v.toFixed(2)+' ms',{fs:13,a:'end',w:600})+rect(2,y+20,v/max*(W-4),16,mix(B,36),B,{rx:3});y+=44}return PTW.svg(W,y,b,PF.left.map(r=>r[0]+' '+r[1].toFixed(2)+' ms').join(', '))});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();H&&H.redraw()});
})();
