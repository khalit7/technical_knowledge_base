// ---- the lesson's own figures (numbers: window.ED, written by build_lesson.py) ----
(function(){
  const D=window.ED, esc=RD.esc, $=id=>document.getElementById(id);
  // a piece of a file with line numbers; mark: {index: colour}
  const file=(name,from,lines,mark,note)=>'<div class="ed-file"><div class="k">'+name+'</div><pre>'+lines.map((l,i)=>'<span class="l"'+(mark&&mark[i]?' style="--m:'+mark[i]+'"':'')+'><i>'+(from+i)+'</i>'+(esc(l)||' ')+'</span>').join('')+'</pre>'+(note?'<div class="n">'+note+'</div>':'')+'</div>';
  const say=(c,k,t)=>'<div class="ed-say '+c+'"><span class="k">'+k+'</span><pre>'+esc(t)+'</pre></div>';
  const F=['def format_money(cents):','    """350 -> \'3.50\', -5 -> \'-0.05\'."""','    sign = "-" if cents < 0 else ""','    euros, rest = divmod(abs(cents), 100)','    return f"{sign}{euros}.{rest}"'],NEW='    return f"{sign}{euros}.{rest:02d}"';
  // section 1: the same change in four forms
  const pick=k=>{const f=D.forms[k];$('ed-four').innerHTML=say('','The model writes: '+f.tokens+' tokens',f.text)+say('p','The program does',f.does)};
  RD.seg($('ed-four-pick'),pick);pick('whole');
  // section 2: tokens against length
  const COL={whole:'var(--c4)',exact:'var(--c1)',patch:'var(--c5)',shell:'var(--mute)'},NAME={whole:'whole file',exact:'old and new text',patch:'patch',shell:'command'};
  const grow=()=>{const el=$('ed-grow'),w=RD.width(el),h=290,L=48,R=16,T=16,B=44,mx=D.grow.lines[D.grow.lines.length-1],my=D.grow.max,x=v=>L+(w-L-R)*v/mx,y=v=>T+(h-T-B)*(1-v/my);let g='';
    for(let v=0;v<=my;v+=1000)g+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-7,y(v)+4,v.toLocaleString('en-GB'),{a:'end',fs:11,fill:'var(--mute)'});
    D.grow.lines.forEach(v=>{g+=RD.t(x(v),h-B+17,v,{a:v===mx?'end':'middle',fs:11.5,fill:'var(--ink)'})});g+=RD.t(L+(w-L-R)/2,h-8,'lines of the file',{a:'middle',fs:12,fill:'var(--mute)'});
    [['whole',D.grow.whole],['exact',D.grow.exact]].forEach(([k,v])=>{g+='<path d="M'+v.map((q,i)=>x(D.grow.lines[i])+' '+y(q)).join('L')+'" fill="none" stroke="'+COL[k]+'" stroke-width="2.6"/>'+v.map((q,i)=>'<circle cx="'+x(D.grow.lines[i])+'" cy="'+y(q)+'" r="4" fill="'+COL[k]+'"/>').join('')});
    const n=D.grow.lines.length-2;g+=RD.t(x(D.grow.lines[n])-10,y(D.grow.whole[n])-12,'whole file',{a:'end',fs:13,w:600,fill:COL.whole})+RD.t(x(D.grow.lines[n]),y(D.grow.exact[n])-12,'old and new text',{a:'middle',fs:13,w:600,fill:COL.exact});
    el.innerHTML=RD.svg(w,h,g,'Tokens written for the same change, by length of the file')};
  RD.onRender(grow);RD.onResize(grow);
  // section 3: exact replacement, step by step
  const C1='edit_file  kiosk/money.py\nold: return  f"{sign}{euros}.{rest}"\nnew: return f"{sign}{euros}.{rest:02d}"',C2='edit_file  kiosk/money.py\nold: return f"{sign}{euros}.{rest}"\nnew: return f"{sign}{euros}.{rest:02d}"';
  const ERR='Error: old was found 0 times in kiosk/money.py, it must be there exactly once. Nothing was changed.';
  const S=[[C1,'','not opened yet',null],[C1,'opens the file and reads it, as it is now','read',null],[C1,'counts old in the text: 0 times','two spaces after "return" are nowhere in the file',null],[C1,'refuses, and answers:\n'+ERR,'unchanged',null],
    [C2,'','unchanged',null],[C2,'reads the file again and counts old: 1 time','found in line 18',{4:'var(--c1)'}],[C2,'puts new in its place and writes the file','line 18 is new, all other lines are as before',{4:'var(--good)'}],[C2,'answers:\nChanged kiosk/money.py.','changed',{4:'var(--good)'}]];
  const paint=i=>{const s=S[i],l=F.slice();if(i>5)l[4]=NEW;$('ed-ex-fig').innerHTML=say('','The model wrote'+(i>3?', second try':''),s[0])+say('p','The program',s[1]||'has not begun')+file('kiosk/money.py',14,l,s[3],s[2])};
  const hold=()=>{const f=$('ed-ex-fig');f.style.minHeight='';let m=0;S.forEach((_,i)=>{paint(i);m=Math.max(m,f.offsetHeight)});if(m)f.style.minHeight=m+'px'};let held=0;
  RD.anim({card:'ed-ex-card',ctl:'ed-ex-ctl',n:S.length,draw:i=>{const w=$('ed-ex-fig').clientWidth;if(w!==held){held=w;hold()}paint(i)},ms:4200,label:'Step of the edit',list:'sx-edex'});
  // section 6: right and shifted by four spaces
  const U=['            if product.group == self.group and units[code]:','                saved[code] = percent_of(...)','                units[code] = 0','        return saved'],V=U.slice();V[2]='            units[code] = 0';
  $('ed-shift').innerHTML=file('In the file: only what got this discount is used up',15,U,{2:'var(--good)'},'Cheese roll: 20 percent off snacks. Coffee: 10 percent off drinks.')+file('After the forgiving edit: every product is used up',15,V,{2:'var(--bad)'},'Cheese roll: 20 percent off snacks. Coffee: <b>no discount any more</b>.');
  // bars with ranges: [label, sub, value, lo, hi, colour, text], share in percent
  const bars=(id,rows,max,label)=>{const f=()=>{const el=$(id),w=RD.width(el),L=Math.min(150,w*.36),R=78,bw=w-L-R;let g='',y=6;rows().forEach(([a,b,v,lo,hi,c,t])=>{const x=q=>L+bw*q/max;
      g+=RD.t(0,y+14,a,{fs:13,w:600,fill:'var(--ink)'})+RD.t(0,y+30,b,{fs:11,fill:'var(--mute)'})+'<rect x="'+L+'" y="'+(y+5)+'" width="'+bw+'" height="20" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(y+5)+'" width="'+(bw*v/max)+'" height="20" rx="4" fill="'+c+'"/>';
      if(lo!=null)g+='<path d="M'+x(lo)+' '+(y+33)+'H'+x(hi)+'M'+x(lo)+' '+(y+29)+'v8M'+x(hi)+' '+(y+29)+'v8" stroke="var(--ink)" stroke-width="1.6" fill="none"/>';
      g+=RD.t(w-2,y+20,t,{a:'end',fs:12,fill:'var(--ink)'});y+=54});el.innerHTML=RD.svg(w,y,g,label)};RD.onRender(f);RD.onResize(f)};
  const forms=['whole','exact','patch','shell'];
  bars('ed-worth',()=>forms.map(k=>[NAME[k],D.a[k].sub,D.a[k].pct,D.a[k].lo,D.a[k].hi,COL[k],D.a[k].solved+' of 230']),70,'Tries solved with each form');
  if($('ed-ans'))bars('ed-ans',()=>D.c.map(r=>[r.name,r.sub,r.pct,null,null,r.col,r.hit+' of '+r.of]),100,'Next edit accepted, by answer');
})();
