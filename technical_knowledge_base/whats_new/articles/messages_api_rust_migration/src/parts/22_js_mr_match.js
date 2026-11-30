// Hero: the printed points of the article's Figure 6 (input match) and the April test pass rate, by period (columns, not a time axis).
// Only labelled values: tests about 98% (April); inputs matched 24% (late April), 6.5% (early May), 99.6% (August). No curve is drawn.
(function(){
  const el=document.getElementById('mr-match-svg');if(!el)return;
  const COLS=[{k:'April',s:'Apr'},{k:'late April',s:'late Apr'},{k:'early May',s:'early May'},{k:'August',s:'Aug'},{k:'September',s:'Sep'}];
  const PTS=[{c:0,v:98,lab:'about 98%',col:'var(--c2)',note:'tests'},{c:1,v:24,lab:'24%',col:'var(--acc)'},{c:2,v:6.5,lab:'6.5%',col:'var(--acc)'},{c:3,v:99.6,lab:'99.6%',col:'var(--acc)'}];
  function draw(){
    const W=RD.width(el),narrow=W<480,L=narrow?36:44,R=10,T=14,B=narrow?58:54,ph=narrow?190:220,H=T+ph+B;
    const cw=(W-L-R)/COLS.length,x=c=>L+cw*(c+.5),y=v=>T+ph*(1-v/100);
    let s='';
    [0,25,50,75,100].forEach(v=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-6,y(v)+4,v+'%',{a:'end',fs:11,fill:'var(--mute)'})});
    // September: the move, no value
    s+='<line x1="'+x(4)+'" x2="'+x(4)+'" y1="'+T+'" y2="'+(T+ph)+'" stroke="var(--good)" stroke-dasharray="4 4" stroke-width="1.5"/>';
    s+=RD.t(x(4),y(50),narrow?'traffic':'public',{a:'middle',fs:12,fill:'var(--good)',w:600})+RD.t(x(4),y(50)+15,narrow?'moves':'traffic',{a:'middle',fs:12,fill:'var(--good)',w:600})+(narrow?'':RD.t(x(4),y(50)+30,'moves',{a:'middle',fs:12,fill:'var(--good)',w:600}));
    // the gap in April: tests against production
    s+='<line x1="'+(x(0)+8)+'" x2="'+(x(1)-8)+'" y1="'+y(98)+'" y2="'+y(24)+'" stroke="var(--mute)" stroke-dasharray="2 4"/>';
    PTS.forEach(p=>{const up=p.v<50;
      s+=(p.note?'<rect x="'+(x(p.c)-7)+'" y="'+(y(p.v)-7)+'" width="14" height="14" transform="rotate(45 '+x(p.c)+' '+y(p.v)+')" fill="'+p.col+'"/>':'<circle cx="'+x(p.c)+'" cy="'+y(p.v)+'" r="6.5" fill="'+p.col+'"/>');
      s+=RD.t(x(p.c),up?y(p.v)-13:y(p.v)+22,p.lab,{a:'middle',fs:narrow?12:13,w:700,fill:'var(--ink)'})});
    COLS.forEach((c,i)=>{s+=RD.t(x(i),T+ph+18,narrow?c.s:c.k,{a:'middle',fs:11.5,fill:'var(--ink)'})});
    // sample band
    const by=T+ph+30;
    s+='<rect x="'+(x(1)-cw/2+3)+'" y="'+by+'" width="'+(cw-6)+'" height="18" rx="9" fill="var(--soft)" stroke="var(--line)"/>'+RD.t(x(1),by+13,narrow?'own':'own traffic',{a:'middle',fs:11,fill:'var(--mute)'});
    s+='<rect x="'+(x(2)-cw/2+3)+'" y="'+by+'" width="'+(cw*2-6)+'" height="18" rx="9" fill="var(--soft)" stroke="var(--line)"/>'+RD.t(x(2)+cw/2,by+13,'then a wider sample',{a:'middle',fs:11,fill:'var(--mute)'});
    s+=RD.t(x(0),by+13,'tests',{a:'middle',fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Integration tests passing about 98% in April; shadowed inputs matching 24% in late April, 6.5% in early May, 99.6% in August; public traffic moved in September');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();
