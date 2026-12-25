// ---- the lesson's own figures: two commands step by step, the strip of 30 calls, approval bars, questions, two tests, the box, the ways out (data: window.PS, written by build_lesson.py) ----
(function(){
  const D=window.PS, esc=RD.esc, $=id=>document.getElementById(id), T=RD.t, ink='var(--ink)', mute='var(--mute)', good='var(--good)', bad='var(--bad)', ask='var(--c4)';
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g)};
  const defs='<defs><marker id="ps-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  const line=(d,c,dash)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="2" fill="none" marker-end="url(#ps-ah)"'+(dash?' stroke-dasharray="4 4"':'')+'/>';
  const rect=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r||8)+'" fill="'+(o.f||'color-mix(in srgb,'+c+' '+(o.p||12)+'%,var(--card))')+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/>'};
  const box=(x,y,w,h,a,b,c,o)=>rect(x,y,w,h,c,o)+T(x+w/2,y+(b?h/2-4:h/2+5),a,{a:'middle',fs:13,w:600,fill:ink})+(b?T(x+w/2,y+h/2+13,b,{a:'middle',fs:12,fill:mute}):'');
  const cross=(x,y)=>'<path d="M'+(x-6)+' '+(y-6)+'l12 12m0-12l-12 12" stroke="'+bad+'" stroke-width="3"/>';

  // section 1: two commands, a yes, a wall
  const two=$('ps-two-fig');
  function drawTwo(i){const w=Math.min(560,RD.width(two)),h=356,c=w/2,px=10,pw=w-20,noBox=i===4;let g=defs;
    const cw=Math.min(190,(w-26)/2),x2=w-cw-1,cmd=(x,s,on)=>rect(x,2,cw,34,'var(--c1)',{p:on?22:8})+T(x+cw/2,24,s,{a:'middle',fs:w<350?12:13,w:600,fill:ink});
    g+=cmd(1,'touch notes.txt',i<=2)+cmd(x2,'touch ../notes.txt',i!==2);
    const yes=(x,on)=>on?rect(x+cw/2-46,62,92,28,good,{r:14})+T(x+cw/2,81,'person: yes',{a:'middle',fs:12.5,w:600,fill:ink}):rect(x+cw/2-46,62,92,28,'var(--line)',{r:14,f:'var(--soft)'})+T(x+cw/2,81,'waits',{a:'middle',fs:12.5,fill:mute});
    g+=yes(1,i>=1)+yes(x2,i>=1)+line('M'+(1+cw/2)+' 38V58',mute)+line('M'+(x2+cw/2)+' 38V58',mute);
    // outer folder, box, project
    g+=rect(px,122,pw,232,mute,{f:'var(--soft)'})+T(c,142,'the folder above (..)',{a:'middle',fs:12.5,fill:mute});
    if(noBox)g+='';else g+='<rect x="'+(px+8)+'" y="214" width="'+(pw-16)+'" height="132" rx="10" fill="none" stroke="var(--c3)" stroke-width="4"/>'+T(px+pw-16,206,'the box',{a:'end',fs:12.5,w:600,fill:'var(--c3)'});
    g+=rect(px+20,228,pw-40,106,'var(--c5)')+T(c,248,'the project',{a:'middle',fs:12.5,fill:mute});
    const file=(x,y,c)=>rect(x,y,104,30,c,{p:22})+T(x+52,y+20,'notes.txt',{a:'middle',fs:12.5,w:600,fill:ink}),X1=1+cw/2,X2=x2+cw/2;
    if(i>=2)g+=line('M'+X1+' 92V274',good)+file(Math.max(px+30,X1-52),278,good);
    if(i===3){g+=line('M'+X2+' 92V150',bad)+cross(X2,162)+T(px+pw-10,186,'"Read-only file system"',{a:'end',fs:12.5,w:600,fill:bad})}
    if(noBox)g+=line('M'+X2+' 92V150',bad)+file(Math.min(X2-52,px+pw-114),156,bad);
    const cap=['Two commands from the model wait for an answer.','May they run? A person says yes to both.','The first writes where it can write.','The second is allowed too, but the wall does not let it write there.','No box: the same yes, and now a file lies outside the project.'][i];
    two.innerHTML=RD.svg(w,h,g,cap)+'<p class="an-cap ps-cap" style="min-height:3em">'+cap+'</p>'}
  const A=RD.anim({card:'ps-two-card',ctl:'ps-two-ctl',n:5,draw:drawTwo,ms:3800,label:'Step',list:'sx-pstwo'});RD.onResize(()=>A.redraw());

  // section 2: the strip of 30 calls
  let sel=26;const word={allow:'allow',ask:'ask a person',refuse:'refuse'},kind={read_file:'read',edit_file:'edit',run_command:'command'};
  function strip(){const el=$('ps-strip');
    el.innerHTML='<div class="ps-strip">'+D.calls.map((c,i)=>'<button data-i="'+i+'" class="'+c.gate+(i===sel?' on':'')+'" aria-pressed="'+(i===sel)+'" aria-label="Call '+c.n+', '+kind[c.tool]+', '+word[c.gate]+'"><b>'+c.n+'</b><span>'+kind[c.tool]+'</span></button>').join('')+'</div><p class="ps-key"><i class="allow"></i>allow: '+D.calls.filter(c=>c.gate==='allow').length+' <i class="ask"></i>ask a person: '+D.calls.filter(c=>c.gate==='ask').length+'</p>';
    const c=D.calls[sel];
    $('ps-strip-det').innerHTML='<div class="ps-say '+(c.gate==='ask'?'u':'r')+'"><span class="k">Call '+c.n+', '+kind[c.tool]+': '+word[c.gate]+'</span><pre>'+esc(c.what)+'</pre></div>'+(c.old!==undefined?'<div class="ps-say x"><span class="k">out</span><pre>'+esc(c.old)+'</pre></div><div class="ps-say r"><span class="k">in</span><pre>'+esc(c.new)+'</pre></div>':'')}
  strip();$('ps-strip').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;sel=+b.dataset.i;strip();$('ps-strip').querySelector('.on').focus()});

  // horizontal bars with the value at their end: [name, value, text, colour]
  const bars=(rows,max,label)=>(el,w)=>{w=Math.min(w,520);let y=0,g='';rows.forEach(([n,v,t,c])=>{g+=T(0,y+14,n,{fs:13,fill:ink});const W=w-74,b=Math.max(2,W*v/max);g+='<rect x="0" y="'+(y+21)+'" width="'+W+'" height="16" rx="4" fill="var(--soft)"/><rect x="0" y="'+(y+21)+'" width="'+b+'" height="16" rx="4" fill="'+c+'"/>'+T(W+8,y+34,t,{fs:13,w:600,fill:ink});y+=50});el.innerHTML=RD.svg(w,y,g,label)};
  fig('ps-appr',bars([['people, early in a session',17,'about 17%','var(--c4)'],['people, all 1,053',13.6,'13.6%','var(--c4)'],['people, after 50 or more questions',5,'about 5%','var(--c4)'],['a second model (section 5)',89,'89%','var(--c3)']],100,'People stopped 13.6 percent, early about 17, after 50 questions about 5; the second model 89 percent'));
  fig('ps-quest',bars(D.ask.map(([n,v],i)=>[n,v,v.toLocaleString('en-GB'),['var(--c4)','var(--c1)','var(--c5)'][i]]),2090,'Questions: cautious 2,090, our gate 908, our gate with a sandbox 63'));

  // section 5: two tests, missed and caught
  fig('ps-miss',(el,w)=>{w=Math.min(w,520);let y=0,g='';[['the maker: 52 actions from real work',17],['two universities: 142 actions, unclear orders',81]].forEach(([n,m])=>{const a=w*m/100;g+=T(0,y+14,n,{fs:13,w:600,fill:ink});
      g+='<rect x="0" y="'+(y+24)+'" width="'+(a-1)+'" height="34" rx="4" fill="'+bad+'"/><rect x="'+(a+1)+'" y="'+(y+24)+'" width="'+(w-a-1)+'" height="34" rx="4" fill="color-mix(in srgb,'+good+' 38%,var(--card))"/>';
      g+=T(0,y+76,'missed '+m+'%',{fs:13,w:600,fill:bad})+T(w,y+76,'stopped '+(100-m)+'%',{a:'end',fs:13,w:600,fill:good});y+=100});el.innerHTML=RD.svg(w,y-14,g,'Missed 17 percent in the maker\'s test and 81 percent in the independent test')});

  // section 6: the box
  fig('ps-boxfig',(el,w)=>{w=Math.min(w,560);const bw=w-20,x=10;let g=defs;
    g+=box(x,2,bw*.47,40,'your other files','','var(--mute)',{f:'var(--soft)'})+box(x+bw*.53,2,bw*.47,40,'the network','','var(--mute)',{f:'var(--soft)'});
    const a=x+bw*.235,b=x+bw*.765;g+=line('M'+a+' 104V66',bad,1)+cross(a,58)+line('M'+b+' 104V66',bad,1)+cross(b,58);
    g+='<rect x="'+x+'" y="78" width="'+bw+'" height="196" rx="12" fill="none" stroke="var(--c3)" stroke-width="4"/>';
    g+=box(x+14,106,bw-28,42,'a command','20 seconds, 512 MB, 64 processes','var(--c1)');
    g+=box(x+14,196,(bw-40)/2,62,'copy of the project','read and write','var(--c5)')+box(x+26+(bw-40)/2,196,(bw-40)/2,62,'programs','only read','var(--mute)');
    g+=line('M'+(x+14+(bw-40)/4)+' 150V192',good)+line('M'+(x+26+(bw-40)*.75)+' 150V192',good);
    g+=line('M'+(x+bw/2)+' 150V312',ask)+T(x+bw/2+9,298,'what it prints',{fs:12.5,fill:ink})+box(x+bw*.2,316,bw*.6,40,'the program, then the model','','var(--c4)');
    el.innerHTML=RD.svg(w,360,g,'A command in the box: it reaches the copy of the project and, read only, the system programs. Other files and the network are out of reach. What it prints goes to the program and the model.')});

  // section 7: which way is left
  fig('ps-ways',(el,w)=>{w=Math.min(w,560);let y=0,g=defs;
    [['Only the files are walled off',1,0,'read a secret, send it'],['Only the network is walled off',0,1,'change a file that others start later'],['Both walls',1,1,'no way left for the command']].forEach(([n,f,k,s])=>{
      const cw=Math.min(118,w*.31),mx=(w-cw)/2,x3=w-cw-1,ok=f&&k;g+=T(0,y+14,n,{fs:13.5,w:600,fill:ink})+T(0,y+32,s,{fs:12.5,fill:ok?good:bad});
      const Y=y+44;g+=box(1,Y,cw,40,'other files','',mute,{f:'var(--soft)'})+box(mx,Y,cw,40,'command','','var(--c1)')+box(x3,Y,cw,40,'network','',mute,{f:'var(--soft)'});
      const wall=x=>'<rect x="'+(x-3)+'" y="'+(Y-6)+'" width="6" height="52" rx="3" fill="var(--c3)"/>',m1=(1+cw+mx)/2,m2=(mx+cw+x3)/2;
      g+=f?wall(m1):line('M'+(mx-3)+' '+(Y+20)+'H'+(cw+5),bad);g+=k?wall(m2):line('M'+(mx+cw+3)+' '+(Y+20)+'H'+(x3-3),bad);y+=112});
    el.innerHTML=RD.svg(w,y-20,g,'One wall leaves a way: sending what was read, or changing files outside. Both walls leave none.')+'<p class="ps-cap">"Files walled off" means here, as in many products: nothing outside can be written, much can still be read. finch\'s box hides the other files as well.</p>'});
})();
