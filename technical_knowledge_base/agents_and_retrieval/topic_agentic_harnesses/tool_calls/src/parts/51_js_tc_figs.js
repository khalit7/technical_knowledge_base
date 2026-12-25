// ---- the lesson's own figures: bars, tokens, the four questions, the round trip, the order of results, three views of one call (data: window.TC, written by build_lesson.py) ----
(function(){
  const D=window.TC, esc=RD.esc, $=id=>document.getElementById(id);
  // section 2: usable first calls
  const bars=()=>{const el=$('tc-bars'),w=RD.width(el),L=Math.min(150,w*.36),R=66,bw=w-L-R;let g='',y=6;
    [['our own form','described briefly',D.form,'var(--c5)'],['our own form','long instructions',D.long,'var(--c5)'],["the makers' form",'long instructions',D.trained,'var(--c1)']].forEach(([a,b,r,c])=>{
      const x=v=>L+bw*v/100,p=100*r[0]/230;
      g+=RD.t(0,y+14,a,{fs:13,w:600,fill:'var(--ink)'})+RD.t(0,y+30,b,{fs:11,fill:'var(--mute)'});
      g+='<rect x="'+L+'" y="'+(y+5)+'" width="'+bw+'" height="20" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(y+5)+'" width="'+(bw*p/100)+'" height="20" rx="4" fill="'+c+'"/>';
      g+='<rect x="'+x(r[1])+'" y="'+(y+29)+'" width="'+Math.max(5,x(r[2])-x(r[1]))+'" height="4" rx="2" fill="var(--ink)"/>'+RD.t(Math.min(x(r[1])-6,x(100)-6),y+36,'range '+r[1]+' to '+r[2]+'%',{a:'end',fs:11,fill:'var(--mute)'});
      g+=RD.t(w-2,y+20,r[0]+' of 230',{a:'end',fs:12,fill:'var(--ink)'});y+=54});
    el.innerHTML=RD.svg(w,y,g,'First replies with a call in the right form: own form '+D.form[0]+', own form with long instructions '+D.long[0]+', the makers\' form '+D.trained[0]+' of 230')};
  RD.onRender(bars);RD.onResize(bars);
  // section 4: the 29 tokens
  $('tc-toks').innerHTML='<div class="tc-tk">'+D.pieces.map((p,i)=>'<span class="'+(i===D.pieces.length-1?'end':/^<\/?tool_call>$/.test(p)?'sp':i%2?'b':'a')+'">'+esc(p).replace(/\n/g,'↵')+'</span>'+(/\n/.test(p)?'<br>':'')).join('')+'</div>';
  // section 5: four replies, four questions
  const Q=['Is there a call?','A tool of that name?','The right arguments?','Can it be done?'];
  const mk=(n,a,v)=>'<tool_call>\n<function='+n+'>\n<parameter='+a+'>\n'+v+'\n</parameter>\n</function>\n</tool_call>';
  const G={ok:[mk('read_file','path','kiosk/money.py'),['yes','read_file','path','the file exists'],'"""Amounts of money. An amount is always a whole number of cents."""\n... (the whole file)','r','Result, goes back to the model'],
    name:[mk('list_directory','path','kiosk'),['yes','list_directory: no'],"Error: there is no tool 'list_directory'. The tools are: read_file.",'x','Error, goes back to the model'],
    args:[mk('read_file','file','kiosk/money.py'),['yes','read_file','file: no'],'Error: read_file needs exactly these arguments: path.','x','Error, goes back to the model'],
    none:['The amount is put together without a leading zero.',['no'],'Nothing to run. The reply goes to the person.','p','An ordinary answer']};
  const gate=k=>{const [t,a,out,c,h]=G[k],bad=k==='ok'?9:a.length-1;
    $('tc-gate').innerHTML='<div class="tc-say"><span class="k">The reply</span><pre>'+esc(t)+'</pre></div><ul class="tc-gate">'+Q.map((q,i)=>'<li class="'+(i<a.length?'':'off')+'"><span class="'+(i===bad?'n':'y')+'">'+(i<a.length?(i===bad?'✗':'✓'):'')+'</span><span>'+(i+1)+' '+q+'</span><span>'+(i<a.length?esc(a[i]):'not asked')+'</span></li>').join('')+'</ul><div class="tc-say '+c+'"><span class="k">'+h+'</span><pre>'+esc(out)+'</pre></div>'};
  $('tc-gate-pick').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;$('tc-gate-pick').querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));gate(b.dataset.m)});gate('ok');
  // section 7: the list of messages grows
  const M=[['Person','var(--c4)',"format_money(5) in kiosk/money.py returns '0.5'. Five cents should be '0.05'. Which line is wrong?",''],['Model: a call','var(--c1)','<function=read_file> path: kiosk/money.py','28 tokens + end mark'],['Program: the result','var(--c5)','"""Amounts of money. An amount is ...\n... return f"{sign}{euros}.{rest}" ...','481 tokens'],['Model: an answer','var(--c1)',D.answer,'']];
  const S=[['Program','starts the list with the question',1,0],['Program → model','sends 317 tokens: description and question',1,0],['Model','decides to call read_file, writes the end mark',1,-1],['Program','call: yes · tool: yes · argument: yes',1,-1],['Program','read_file("kiosk/money.py") → the file exists: 45 lines of text',1,-1],['Program','adds the call and the result to the list',3,2],['Program → model','sends 843 tokens: everything, from the beginning',3,2],['Model','decides to answer; the program finds no call and is done',4,3]];
  const paint=i=>{const s=S[i];$('tc-trip-fig').innerHTML='<div class="tc-do" style="border-left:4px solid '+(s[0]==='Model'?'var(--c1)':'var(--mute)')+'"><b>'+s[0]+'</b><br>'+esc(s[1])+'</div><div class="tc-msgs">'+M.map((m,k)=>{
      const wait=k===1&&i>=2&&i<5, in_=k<s[2];return '<div class="'+(in_||wait?(k===s[3]||(wait)?'hot rd-new':''):'later')+'" style="--k:'+m[1]+'"><span class="k">'+(k+1)+' '+(in_||wait?m[0]:'')+'</span>'+(in_||wait?'<span class="m">'+(wait?'just written, not in the list yet':m[3])+'</span><pre>'+esc(m[2])+'</pre>':'<span class="m">nothing here yet</span>')+'</div>'}).join('')+'</div>'};
  // the card keeps the height of its last step, so nothing below moves
  const hold=()=>{const f=$('tc-trip-fig');f.style.minHeight='';paint(S.length-1);if(f.offsetHeight)f.style.minHeight=f.offsetHeight+'px'};let held=0;
  const draw=i=>{const w=$('tc-trip-fig').clientWidth;if(w!==held){held=w;hold()}paint(i)};
  RD.anim({card:'tc-trip-card',ctl:'tc-trip-ctl',n:S.length,draw,ms:4200,label:'Step of the round trip',list:'sx-tctrip'});
  // section 8: order
  const ord=()=>{const el=$('tc-order'),w=RD.width(el),bw=Math.min(210,(w-56)/2),x2=w-bw;let g='<defs><marker id="tc-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
    const box=(x,y,a,b,c)=>'<rect x="'+x+'" y="'+y+'" width="'+bw+'" height="42" rx="8" fill="color-mix(in srgb,'+c+' 12%,var(--card))" stroke="'+c+'"/>'+RD.t(x+10,y+17,a,{fs:11,fill:'var(--mute)'})+RD.t(x+10,y+34,b,{fs:12.5,w:600,fill:'var(--ink)'});
    [['In the order of the calls: right',['text of README.md','text of RULES.md'],'var(--good)',0],['In the order in which they were ready: swapped',['text of RULES.md','text of README.md'],'var(--bad)',146]].forEach(([h,r,c,y0])=>{
      g+=RD.t(0,y0+16,h,{fs:13,w:600,fill:c});['README.md','RULES.md'].forEach((n,i)=>{const y=y0+28+i*52;g+=box(0,y,(i+1)+'. call: read_file',n,'var(--c1)')+box(x2,y,(i+1)+'. result',r[i],'var(--c5)')+'<path d="M'+(bw+4)+' '+(y+21)+'H'+(x2-5)+'" stroke="'+c+'" stroke-width="2" fill="none" marker-end="url(#tc-ah)"/>'})});
    el.innerHTML=RD.svg(w,280,g,'The model connects the first result with the first call')};
  RD.onRender(ord);RD.onResize(ord);
  // the second half of section 7 has no button of its own: it keeps 7 lit
  const c7=$('tc-code'),a7=document.querySelector('#rd-nav a[href="#tc-trip"]');if('IntersectionObserver' in window)new IntersectionObserver(es=>{if(es[es.length-1].isIntersecting){document.querySelectorAll('#rd-nav a').forEach(a=>a.classList.toggle('cur',a===a7))}},{rootMargin:'-45% 0px -50% 0px'}).observe(c7);
  // section 9: three views
  $('tc-three').innerHTML='<div class="tc-say"><span class="k">1 What the model wrote: text</span><pre>'+esc(D.reply)+'</pre></div><div class="tc-say p"><span class="k">2 What our program read out of it</span><pre>name       read_file\npath       kiosk/money.py</pre></div><div class="tc-say r"><span class="k">3 What the API returns: fields</span><pre>name       "read_file"\narguments  '+esc(JSON.stringify(D.api.args))+'\nid         <u>'+esc(D.api.id)+'</u></pre></div>';
})();
