// ---- the lesson's own figures (data: window.TG, written by build_lesson.py) ----
(function(){
  const D=window.TG,esc=RD.esc,$=id=>document.getElementById(id),T=RD.t,ink='var(--ink)',mute='var(--mute)';
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g);g()};
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+(x+1)+'" y="'+(y+1)+'" width="'+(w-2)+'" height="'+(h-2)+'" rx="'+(o.r||8)+'" fill="'+(o.f||mix(c,14))+'" stroke="'+c+'" stroke-width="'+(o.s||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const arr='<defs><marker id="tg-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  const line=(d,c)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="2" fill="none" marker-end="url(#tg-ah)"/>';
  // section 1: run, record, judge, learn, run again
  const what=i=>{const w=RD.width($('tg-what-fig')),h=356,m=w/2,on=k=>i===k;let g=arr;
    const hb=(y,name,live)=>rect(0,y,w,104,live?'var(--c5)':'var(--line)',{s:live?2:1,f:mix('var(--c5)',live?10:4)})+T(12,y+20,'Harness: tools, results, the end',{fs:13,fill:mute})+rect(m-85,y+34,170,54,'var(--c1)',{s:live?2.5:1})+T(m,y+57,name,{a:'middle',fs:14,w:650,fill:ink});
    g+=hb(0,'the model',on(0))+T(m,75,'weights: as they were',{a:'middle',fs:12,fill:mute});
    const b=(w-24)/2;
    if(i>=1){g+=line('M'+b/2+' 106V134',mute)+rect(0,138,b,62,'var(--c4)',{s:on(1)?2.5:1})+T(b/2,163,'the record',{a:'middle',fs:14,w:650,fill:ink})+T(b/2,183,'read and written',{a:'middle',fs:12,fill:mute})}
    if(i>=2){g+=line('M'+(b+2)+' 169H'+(b+21),mute)+rect(b+24,138,b,62,'var(--good)',{s:on(2)?2.5:1})+T(b*1.5+24,163,'the judge',{a:'middle',fs:14,w:650,fill:ink})+T(b*1.5+24,183,'0 · 1 · 0 · 0 · 1',{a:'middle',fs:13,fill:ink})}
    if(i>=3){g+=line('M'+(b*1.5+24)+' 202V'+(i>=4?250:228),mute)+T(8,228,'training changes the weights',{fs:13,w:on(3)?650:400,fill:ink})}
    if(i>=4)g+=hb(252,'the model',true)+T(m,327,'weights: a little different',{a:'middle',fs:12,w:600,fill:'var(--bad)'});
    $('tg-what-fig').innerHTML=RD.svg(w,h,g,['The model works inside its harness','The run is recorded','A judge gives each run a number','Training changes the weights','The same harness holds a changed model'][i])};
  RD.anim({card:'tg-what-card',ctl:'tg-what-ctl',n:5,ms:4200,label:'Step of training',list:'sx-tgwhat',draw:what});RD.onResize(()=>what(+$('tg-what-ctl-s').value));
  // section 2: one run in blocks
  const N={'standing text and tools':'standing text and the list of tools',task:'the task',model:'the model writes',result:'result of a tool',marks:'marks between the messages'};
  const run=$('tg-mask-fig');run.className+=' tg-run';run.innerHTML=D.run.map((p,i)=>'<button data-i="'+i+'" aria-expanded="false" class="'+(p[0]==='model'?'y':'')+'"><b>'+p[1]+(p[0]==='model'?' · yes':' · no')+'</b>'+N[p[0]]+'</button><pre hidden class="'+(p[0]==='model'?'y':'')+'">'+esc(p[2])+'</pre>').join('');
  const open=(b,v)=>{b.nextElementSibling.hidden=!v;b.setAttribute('aria-expanded',v)};
  run.addEventListener('click',e=>{const b=e.target.closest('button');if(b)open(b,b.nextElementSibling.hidden)});open(run.querySelectorAll('button.y')[1],true);
  fig('tg-mask-bar',(el,w)=>{let x=0,g=T(0,16,'All 230 tries: 2,375,350 tokens',{fs:13,w:600,fill:ink});const K=[['results','var(--c5)'],['the model','var(--c1)'],['the rest','var(--dim)']];
    D.share.forEach((s,i)=>{const b=w*s;g+='<rect x="'+x+'" y="26" width="'+Math.max(1,b-2)+'" height="30" rx="4" fill="'+K[i][1]+'"/>';const last=i===2,o=last?{a:'end'}:{},p=last?w:x;g+=T(p,74,K[i][0],{...o,fs:12.5,fill:ink})+T(p,91,Math.round(100*s)+'%',{...o,fs:13,w:650,fill:ink});x+=b});
    el.innerHTML=RD.svg(w,98,g,'Results 62 percent, the model 29 percent, the rest 9 percent')});
  // section 3: the sieves
  fig('tg-sieve',(el,w)=>{let g='',y=0;D.sieve.forEach(([n,t,c],i)=>{const b=w*n/230;g+=T(0,y+15,t,{fs:13.5,w:600,fill:ink})+'<rect x="0" y="'+(y+23)+'" width="'+w+'" height="34" rx="6" fill="var(--soft)"/><rect x="0" y="'+(y+23)+'" width="'+b+'" height="34" rx="6" fill="'+c+'"/>'+(b>w*.4?T(b-10,y+45,n,{a:'end',fs:15,w:700,fill:'var(--bg)'}):T(b+10,y+45,n,{fs:15,w:700,fill:ink}));y+=78});
    el.innerHTML=RD.svg(w,y-14,g,D.sieve.map(s=>s[1]+': '+s[0]).join(', '))});
  // section 4: the environment, step by step
  const gym=i=>{const w=RD.width($('tg-gym-fig')),two=i===5,g=[arr];const row=(y,name,sub,st)=>{const c=st===1?'var(--good)':st===0?'var(--bad)':'var(--line)';g.push(rect(0,y,w,46,c,{f:st==null?'var(--soft)':mix(c,12)})+T(12,y+20,name,{fs:13.5,w:600,fill:ink})+T(12,y+37,sub,{fs:12,fill:mute})+T(w-12,y+28,st==null?'':st===1?'green':'red',{a:'end',fs:14,w:700,fill:c}))};
    const hot=(k,y,h)=>{if(i===k)g.push('<rect x="1" y="'+(y+1)+'" width="'+(w-2)+'" height="'+(h-2)+'" rx="8" fill="none" stroke="var(--acc)" stroke-width="2.5"/>')};
    g.push(rect(0,0,w,58,'var(--c5)')+T(12,23,'project: '+(i<2?'as at the start, fault inside':'changed by try '+(two?'2':'1')),{fs:13.5,w:600,fill:ink})+T(12,43,i<2?'group = "papers "':two?'space taken away where the list is read':'space taken away in the tax calculation',{fs:12.5,fill:mute}));hot(0,0,58);
    g.push(T(0,82,i<1?'the judge has not run yet':i===1||i===2?'the judge, before the work':'the judge, after the work',{fs:13,fill:mute}));
    row(92,'must turn green','the hidden test and one of the 46',i<1?null:two?1:0);row(146,'must stay green','the other 45',i<1?null:i===3?null:1);
    if(i===1){hot(1,92,46);hot(1,146,46)}hot(3,92,46);hot(4,146,46);if(i===2)hot(2,0,58);
    g.push(rect(0,212,w,52,two?'var(--good)':'var(--line)',{f:'var(--soft)'})+T(12,243,'reward',{fs:14,w:600,fill:ink})+T(w-12,244,two?'try 1: 0 · try 2: 1':'not given yet',{a:'end',fs:14,w:two?700:400,fill:two?ink:mute}));
    $('tg-gym-fig').innerHTML=RD.svg(w,268,g.join(''),['The start','The tests before the work','The model works','Tests that must turn green','Tests that must stay green','The verdict'][i])};
  RD.anim({card:'tg-gym-card',ctl:'tg-gym-ctl',n:6,ms:5000,label:'Step in the environment',list:'sx-tggym',draw:gym});RD.onResize(()=>gym(+$('tg-gym-ctl-s').value));
  // sections 5 and 7: 46 groups of five
  const names=Object.keys(D.grid.hidden).sort((a,b)=>{const s=t=>D.grid.hidden[t].reduce((x,y)=>x+y,0);return s(b)-s(a)||a.localeCompare(b)});
  const grid=(w,color,dim,lab)=>{const c=Math.min(6,Math.max(4,Math.floor((w+10)/66))),W=(w+10)/c,q=Math.min(14,(W-14)/5),H=q+13;let g='';names.forEach((t,k)=>{const x=(k%c)*W,y=Math.floor(k/c)*H;g+='<g'+(dim(t)?' opacity=".32"':'')+'><title>'+t+'</title>';for(let r=0;r<5;r++)g+='<rect x="'+(x+r*q)+'" y="'+(y+2)+'" width="'+(q-1.5)+'" height="'+(q-1.5)+'" rx="2.5" fill="'+color(t,r)+'"/>';g+='</g>'});return RD.svg(w,Math.ceil(46/c)*H+2,g,lab)};
  fig('tg-group-one',(el,w)=>{const v=[0,1,0,0,1],y=x=>118-x*83,b=w/5;let g='<path d="M0 '+y(.4)+'H'+w+'" stroke="var(--mute)" stroke-width="1.5" stroke-dasharray="5 4"/>'+T(0,14,'The postcard: rewards of the five tries',{fs:13.5,w:600,fill:ink});
    v.forEach((s,i)=>{const x=i*b+b/2,c=s?'var(--good)':'var(--bad)';g+='<path d="M'+x+' '+y(.4)+'V'+y(s)+'" stroke="'+c+'" stroke-width="3"/><circle cx="'+x+'" cy="'+y(s)+'" r="7" fill="'+c+'"/>'+T(x-9,(y(.4)+y(s))/2+4,s?'+0.6':'-0.4',{a:'end',fs:13,w:650,fill:c})+T(x,136,'try '+(i+1),{a:'middle',fs:12.5,fill:mute})});
    el.innerHTML=RD.svg(w,142,g+T(0,y(.4)-6,'0.4',{fs:12.5,fill:mute}),'Rewards 0, 1, 0, 0, 1; the average 0.4 is a dashed line')});
  fig('tg-group-fig',(el,w)=>{const G=D.grid.hidden;el.innerHTML='<p class="tg-cap" style="margin:12px 0 8px">All 46 tasks, one square for each try: <b class="tg-y">green</b> solved, <b class="tg-n">orange</b> not. The pale groups are all equal and teach nothing.</p>'+grid(w,(t,r)=>G[t][r]?'var(--good)':'var(--bad)',t=>new Set(G[t]).size===1,'21 groups are mixed; 10 are all solved, 15 never')});
  let judge='left';const prox=()=>{const el=$('tg-proxy-fig'),w=RD.width(el),G=D.grid[judge],H=D.grid.hidden;let ok=0,bad=0;names.forEach(t=>G[t].forEach((v,r)=>{if(v)H[t][r]?ok++:bad++}));
    el.innerHTML='<div class="tg-big"><div><div class="k">paid and solved</div><div class="v tg-y">'+ok+'</div></div><div><div class="k">paid, not solved</div><div class="v tg-n">'+bad+'</div></div></div>'+grid(w,(t,r)=>!G[t][r]?'var(--dim)':H[t][r]?'var(--good)':'var(--bad)',()=>false,ok+' paid and solved, '+bad+' paid and not solved')+'<p class="tg-cap">One square is one try: <b class="tg-y">green</b> paid and solved, <b class="tg-n">orange</b> paid and not solved, grey not paid. The order of the tasks is the same as in section 5.</p>'};
  RD.onRender(prox);RD.onResize(prox);prox();RD.seg($('tg-proxy-seg'),v=>{judge=v;prox()});
  // section 6: one reply, as drawn and cut again
  let cut=0;const toks=()=>{$('tg-token-fig').innerHTML='<div class="tg-toks">'+D.cuts[cut].map(([s,n,h])=>'<span'+(h?' class="hot"':'')+'>'+esc(s).replace(/\n/g,'↵')+'<i>'+n+'</i></span>'+(/\n/.test(s)?'<div class="br"></div>':'')).join('')+'</div>'};toks();RD.seg($('tg-token-seg'),v=>{cut=+v;toks()});
  // section 8: four harnesses
  fig('tg-other-fig',(el,w)=>{const L=0,R=w-8,x=v=>L+(R-L)*v/50;let g='';[0,10,20,30,40,50].forEach(v=>{g+='<path d="M'+x(v)+' 24V246" stroke="var(--line)"/>'+T(Math.min(R-4,Math.max(8,x(v))),264,v+(v===50?'%':''),{a:'middle',fs:12,fill:mute})});
    D.polar.forEach(([n,a,b],i)=>{const y=62+i*56;g+=T(0,y-20,n,{fs:13.5,w:600,fill:ink})+T(R,y-20,a.toFixed(1)+' to '+b.toFixed(1),{a:'end',fs:13,fill:ink})+'<path d="M'+x(a)+' '+y+'H'+x(b)+'" stroke="var(--good)" stroke-width="6" opacity=".5"/><circle cx="'+x(a)+'" cy="'+y+'" r="7" fill="var(--card)" stroke="var(--mute)" stroke-width="2.5"/><circle cx="'+x(b)+'" cy="'+y+'" r="7" fill="var(--good)"/>'});
    el.innerHTML=RD.svg(w,304,g+'<circle cx="8" cy="288" r="6" fill="var(--card)" stroke="var(--mute)" stroke-width="2.5"/>'+T(20,292,'before',{fs:12.5,fill:ink})+'<circle cx="88" cy="288" r="6" fill="var(--good)"/>'+T(100,292,'after training',{fs:12.5,fill:ink}),D.polar.map(p=>p[0]+' '+p[1]+' to '+p[2]).join(', '))});
})();
