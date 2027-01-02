// ---- Section 6: the wired model, drawn from what wired.py sets by hand (static). ----
(function(){
  const el=document.getElementById('it1-wfig');if(!el||!window.RD)return;
  function draw(){
    const W=Math.max(300,Math.min(640,RD.width(el)-8)),H=320,t=RD.t;
    const lanes=[['token and position (input)',42],['previous token',112],['answer',202],['copy of the current token',282]];
    const x0=W*0.08,x1=W*0.86;
    let s='<defs><marker id="it1-arA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--acc)"/></marker>'+
      '<marker id="it1-arM" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';
    lanes.forEach(([n,y])=>{s+='<line x1="'+x0+'" y1="'+y+'" x2="'+x1+'" y2="'+y+'" stroke="var(--line)" stroke-width="7" stroke-linecap="round"/>'+t(x0,y-9,n,{fs:12,fill:'var(--mute)'})});
    s+='<line x1="'+x1+'" y1="202" x2="'+(W-6)+'" y2="202" stroke="var(--acc)" stroke-width="2" marker-end="url(#it1-arA)"/>'+t(W-6,224,'output',{a:'end',fs:12,w:600});
    s+=t(x1,304,'read by nothing',{a:'end',fs:12,fill:'var(--mute)'});
    const box=(x,y,lab,col,dash)=>'<rect x="'+(x-26)+'" y="'+(y-15)+'" width="52" height="30" rx="7" fill="var(--card)" stroke="'+col+'" stroke-width="2"'+(dash?' stroke-dasharray="5 3"':'')+'/>'+t(x,y+4,lab,{a:'middle',fs:13,w:700,fill:col});
    const arr=(x,y1,y2,col,m,dash)=>'<line x1="'+x+'" y1="'+y1+'" x2="'+x+'" y2="'+y2+'" stroke="'+col+'" stroke-width="1.8"'+(dash?' stroke-dasharray="5 3"':'')+' marker-end="url(#'+m+')"/>';
    const bx0=W*0.28,bx0b=W*0.42,bx1=W*0.58,bx1b=W*0.74;
    s+=t((bx0+bx0b)/2,14,'block 1',{a:'middle',fs:12,w:600})+t((bx1+bx1b)/2,14,'block 2',{a:'middle',fs:12,w:600});
    s+=arr(bx0,46,62,'var(--acc)','it1-arA')+box(bx0,77,'1.1','var(--acc)')+arr(bx0,92,108,'var(--acc)','it1-arA');
    s+=arr(bx0b,46,227,'var(--mute)','it1-arM')+box(bx0b,242,'1.2','var(--mute)')+arr(bx0b,257,278,'var(--mute)','it1-arM')+t(bx0b+32,246,'decoy',{fs:12,fill:'var(--mute)'});
    [[bx1,'2.1',false],[bx1b,'2.2',true]].forEach(([x,l,d])=>{
      s+=arr(x-10,46,142,'var(--acc)','it1-arA',d)+arr(x+10,116,142,'var(--acc)','it1-arA',d)+box(x,157,l,'var(--acc)',d)+arr(x,172,198,'var(--acc)','it1-arA',d);
      if(d)s+=t(x+32,161,'backup',{fs:12,fill:'var(--mute)'});});
    el.innerHTML='<p class="it1-ttl">The wired model: two heads do the work, one backs up, one is a decoy</p>'+RD.svg(W,H,s,'The wired model: heads 1.1, 1.2, 2.1 and 2.2 with what each reads and writes');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();
