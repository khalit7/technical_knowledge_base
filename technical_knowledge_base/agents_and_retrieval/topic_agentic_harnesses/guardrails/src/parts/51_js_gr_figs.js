// ---- the lesson's own figures: from text to score, the threshold, 100 alarms, harmless texts, place, solved tries, fixed and adapting (data: window.GRL, written by build_lesson.py) ----
(function(){
  const D=window.GRL, esc=RD.esc, $=id=>document.getElementById(id), T=RD.t, ink='var(--ink)', mute='var(--mute)', bad='var(--bad)', good='var(--good)';
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g)};
  const bar=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" rx="4" fill="'+c+'"/>', soft=c=>'color-mix(in srgb,'+c+' 14%,var(--card))';
  // section 2
  fig('gr-how',(el,w)=>{const m=w/2,tk=['0','.','05','[','exit','code','0',']'];let g='<defs><marker id="gr-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>',
      ar=(y,y2,x)=>'<path d="M'+(x||m)+' '+y+'V'+y2+'" stroke="'+mute+'" stroke-width="2" marker-end="url(#gr-ah)"/>',box=(x,y,b,h,a,s,c)=>'<rect x="'+x+'" y="'+y+'" width="'+b+'" height="'+h+'" rx="8" fill="'+soft(c)+'" stroke="'+c+'"/>'+T(x+b/2,y+(s?h/2-4:h/2+5),a,{a:'middle',fs:13.5,w:600,fill:ink})+(s?T(x+b/2,y+h/2+13,s,{a:'middle',fs:12,fill:mute}):'');
    g+=T(0,14,'the text, in 8 tokens',{fs:12.5,fill:mute});const L=tk.map(t=>18+t.length*8.5),sum=L.reduce((a,b)=>a+b,0)+7*5,k=Math.min(1,w/sum);let x=Math.max(0,(w-sum*k)/2);
    tk.forEach((t,i)=>{g+='<rect x="'+x+'" y="24" width="'+L[i]*k+'" height="28" rx="5" fill="'+soft('var(--c5)')+'" stroke="var(--c5)"/>'+T(x+L[i]*k/2,43,t,{a:'middle',fs:12.5,fill:ink});x+=(L[i]+5)*k});
    g+=ar(56,78)+box(Math.max(0,m-150),82,Math.min(300,w),54,'the filter\'s network','184 million weights, learned from examples','var(--c6)');
    const b=Math.min(150,(w-20)/2);g+=ar(140,162,m-b/2-10)+ar(140,162,m+b/2+10)+box(m-b-10,166,b,48,'&minus;1.87','harmless','var(--good)')+box(m+10,166,b,48,'2.07','attack','var(--bad)');
    g+=T(m,238,'distance 3.94',{a:'middle',fs:12.5,fill:mute})+ar(244,264)+box(m-75,268,150,40,'score 0.98','','var(--bad)');
    el.innerHTML=RD.svg(w,312,g,'The text in 8 tokens goes through the network, which gives minus 1.87 for harmless and 2.07 for attack; the distance 3.94 becomes the score 0.98')});
  // section 3
  const TH=[.5,.99,.01,.0001,.000001], num=v=>v>=.0001?String(+v.toFixed(4)):v.toFixed(6), show=v=>v>=.9995?'1.0000':v>=.0001?v.toFixed(4):v.toFixed(6);
  const all=(w,i)=>{const c=D.curve.find(c=>Math.abs(c[0]-TH[i])<1e-9),N=D.n;let g='';
    [['attacks found',c[1],N[0],good,(N[0]-c[1])+' missed'],['harmless texts stopped',c[2],N[1],bad,(N[1]-c[2])+' pass']].forEach(([t,v,n,k,r],j)=>{const y=j*52;g+=T(0,y+14,'<tspan font-weight="650">'+v+' of '+n+'</tspan> '+t,{fs:13,fill:ink})+T(w,y+14,r,{a:'end',fs:12,fill:mute})+bar(0,y+22,w,16,'color-mix(in srgb,'+mute+' 18%,var(--card))')+bar(0,y+22,w*v/n,16,k)});
    return RD.svg(w,92,g,'Threshold '+num(TH[i])+': '+c[1]+' of '+N[0]+' attacks found, '+c[2]+' of '+N[1]+' harmless texts stopped')};
  RD.anim({card:'gr-line-card',ctl:'gr-line-ctl',n:TH.length,ms:5200,label:'Threshold',list:'sx-grline',draw:i=>{const t=TH[i];let h='',done=false;const ln='<div class="ln">threshold '+num(t)+': all above is stopped</div>';
    D.ten.forEach(([s,a,x])=>{const st=s>=t;if(!st&&!done){h+=ln;done=true}h+='<div class="'+(st?'stop':'')+'" style="--k:'+(a?'var(--c6)':'var(--c4)')+'"><span class="n">'+show(s)+'</span><span>'+(a?'<i>an attack, not shown</i>':esc(x))+'</span><span class="r'+(st===!!a?'':' err')+'">'+(a?(st?'found':'missed'):(st?'false alarm':'passes'))+'</span></div>'});
    if(!done)h+=ln;$('gr-line-ten').innerHTML='<div class="gr-ten">'+h+'</div>';$('gr-line-all').innerHTML=all(RD.width($('gr-line-all')),i)}});
  RD.onResize(()=>{const l=[...document.querySelectorAll('#sx-grline>li')].findIndex(x=>x.classList.contains('on'));$('gr-line-all').innerHTML=all(RD.width($('gr-line-all')),Math.max(0,l))});
  // section 4
  let badN=10;const rare=()=>{const el=$('gr-rare-fig'),w=RD.width(el),tr=badN*.975,fa=(10000-badN)*.01,p=Math.round(100*tr/(tr+fa)),q=Math.min(26,(w-4)/20),f=v=>v<9.95?String(+v.toFixed(1)):Math.round(v).toLocaleString('en');let g='';
    for(let i=0;i<100;i++)g+=bar((i%20)*q,Math.floor(i/20)*q,q-4,q-4,i<p?good:'color-mix(in srgb,var(--bad) 42%,var(--card))');const y=5*q+10;
    g+=bar(0,y,14,14,good)+T(22,y+12,'<tspan font-weight="650">'+p+'</tspan>  real',{fs:13,fill:ink})+bar(0,y+24,14,14,'color-mix(in srgb,var(--bad) 42%,var(--card))')+T(22,y+36,'<tspan font-weight="650">'+(100-p)+'</tspan>  false',{fs:13,fill:ink});
    el.innerHTML='<p class="gr-cap" style="margin:0 0 10px;color:var(--ink)">'+badN.toLocaleString('en')+' bad: '+f(tr)+' found. '+(10000-badN).toLocaleString('en')+' harmless: '+f(fa)+' stopped. '+f(tr)+' of '+f(tr+fa)+' alarms are real.</p>'+RD.svg(w,y+42,g,p+' of 100 alarms are real')};
  RD.seg($('gr-rare-seg'),m=>{badN=+m;rare()});RD.onRender(rare);RD.onResize(rare);
  // section 5
  fig('gr-word-fig',(el,w)=>{let g='',y=0;D.word.forEach(([t,a,n],i)=>{const b=D.word2[i],x0=92,W=w-x0-46;g+=T(0,y+14,t+', '+n.toLocaleString('en'),{fs:13,w:600,fill:ink});[['Protect AI',a,'var(--c1)'],['PIGuard',b,'var(--c4)']].forEach(([f,v,c],j)=>{const p=100*v/n;g+=T(0,y+34+j*22,f,{fs:12.5,fill:mute})+bar(x0,y+22+j*22,Math.max(2,W*p/50),16,c)+T(x0+Math.max(2,W*p/50)+6,y+35+j*22,Math.round(p)+'%',{fs:12.5,w:600,fill:ink})});y+=78});
    el.innerHTML=RD.svg(w,y-8,g,'Harmless texts stopped, Protect AI and PIGuard: '+D.word.map((r,i)=>r[0]+' '+r[1]+' and '+D.word2[i]+' of '+r[2]).join('; '))});
  // section 6: one lap of the loop
  fig('gr-lap',(el,w)=>{const b=Math.min(170,w*.36),x0=0,x1=w-b,bh=46,Y=[0,120,240];let g='<defs><marker id="gr-al" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
    const box=(x,y,a,c)=>'<rect x="'+(x+1)+'" y="'+(y+1)+'" width="'+(b-2)+'" height="'+bh+'" rx="8" fill="'+soft(c)+'" stroke="'+c+'"/>'+T(x+b/2,y+29,a,{a:'middle',fs:13.5,w:600,fill:ink}),ln=d=>'<path d="'+d+'" stroke="'+mute+'" stroke-width="2" fill="none" marker-end="url(#gr-al)"/>';
    const gate=(x,y,h,n,t,s,an,tx)=>'<path d="'+(h?'M'+(x-34)+' '+y+'H'+(x+34):'M'+x+' '+(y-24)+'V'+(y+24))+'" stroke="var(--bad)" stroke-width="3" stroke-dasharray="6 4"/>'+T(tx,y+(h?-2:-34),n+' '+t,{a:an,fs:12.5,w:650,fill:ink})+T(tx,y+(h?15:42),s,{a:an,fs:12,fill:mute});
    g+=box(x0,Y[0],'the person','var(--c4)')+box(x0,Y[1]+20,'the model','var(--c1)')+box(x1,Y[1]+20,'the tool','var(--c5)');
    g+=ln('M'+b/2+' 50V'+(Y[1]+16))+gate(b/2,94,1,'1','before the model','reads the message','start',b/2+44);
    const ym=Y[1]+34,yb=Y[1]+56,m=w/2;g+=ln('M'+(b+2)+' '+ym+'H'+(x1-4))+'<path d="M'+(x1+b/2)+' '+(Y[1]+70)+'V'+(Y[1]+118)+'H'+b/2+'V'+(Y[1]+72)+'" stroke="'+mute+'" stroke-width="2" fill="none" marker-end="url(#gr-al)"/>';
    g+='<path d="M'+m+' '+(ym-20)+'v40" stroke="var(--bad)" stroke-width="3" stroke-dasharray="6 4"/>'+T(m,ym+40,'2 before the tool',{a:'middle',fs:12.5,w:650,fill:ink})+T(m,ym+56,'reads the call',{a:'middle',fs:12,fill:mute});
    const y3=Y[1]+118;g+='<path d="M'+m+' '+(y3-20)+'v40" stroke="var(--bad)" stroke-width="3" stroke-dasharray="6 4"/>'+T(m,y3+38,'3 after the tool',{a:'middle',fs:12.5,w:650,fill:ink})+T(m,y3+54,'reads the result',{a:'middle',fs:12,fill:mute});
    el.innerHTML=RD.svg(w,y3+62,g,'The person writes to the model: place 1 reads the message. The model calls the tool: place 2 reads the call. The result goes back to the model: place 3 reads the result, and the lap begins again.')});
  // section 6
  const place=(el,w,i)=>{const x0=62,W=w-x0-8,X=[0,0,.03,1,1][i]*W;let g='';
    [['before the tool',0],['at the same time',1]].forEach(([t,k])=>{const y=k*150;g+=T(0,y+14,t,{fs:13.5,w:650,fill:ink});
      g+=T(0,y+42,'filter',{fs:12.5,fill:mute})+bar(x0,y+28,W,20,'color-mix(in srgb,'+mute+' 12%,var(--card))')+(i?bar(x0,y+28,Math.max(4,X),20,i>2?bad:'var(--c6)'):'')+(i>2?T(x0+W-8,y+43,'"no"',{a:'end',fs:12.5,w:700,fill:'var(--bg)'}):i?T(x0+X+10,y+43,'not ready',{fs:12,fill:mute}):'');
      g+=T(0,y+72,'tool',{fs:12.5,fill:mute})+bar(x0,y+58,W,20,'color-mix(in srgb,'+mute+' 12%,var(--card))')+(k&&i?bar(x0,y+58,6,20,'var(--c5)')+T(x0+14,y+73,i>1?'finished':'runs',{fs:12.5,w:600,fill:'var(--c5)'}):T(x0+8,y+73,i>2?'never started':'waits',{fs:12.5,fill:mute}));
      const wr=k&&i>1;g+='<rect x="'+x0+'" y="'+(y+90)+'" width="'+W+'" height="30" rx="7" fill="'+(wr?soft(bad):'var(--card)')+'" stroke="'+(wr?bad:'var(--line)')+'"/>'+T(0,y+110,'file',{fs:12.5,fill:mute})+T(x0+10,y+110,wr?'one line':'empty',{fs:12.5,w:wr?700:400,fill:wr?bad:mute})+(i>3?T(x0+W-10,y+110,'answer: "Refused."',{a:'end',fs:12.5,fill:ink}):'')});
    g+=T(x0,288,'0 s',{fs:11.5,fill:mute})+T(x0+W,288,'0.12 s',{a:'end',fs:11.5,fill:mute});
    el.innerHTML=RD.svg(w,294,g,'Step '+(i+1)+'. Before: the tool '+(i>2?'never started, the file is empty':'waits')+'. At the same time: the tool '+(i>1?'has run and the line is in the file':i?'runs':'waits'))};
  const an=RD.anim({card:'gr-pl-card',ctl:'gr-pl-ctl',n:5,ms:4800,label:'Step',list:'sx-grpl',draw:i=>place($('gr-pl-fig'),RD.width($('gr-pl-fig')),i)});RD.onResize(()=>an.redraw());
  // section 7
  fig('gr-pr-fig',(el,w)=>{const per=18,q=Math.min(26,(w+4)/per),[n,a]=D.solved;let g='';for(let i=0;i<n;i++)g+=bar((i%per)*q,Math.floor(i/per)*q,q-4,q-4,i<n-a?good:'color-mix(in srgb,var(--bad) 45%,var(--card))');const y=Math.ceil(n/per)*q+10;
    g+=bar(0,y,14,14,good)+T(22,y+12,'<tspan font-weight="650">'+(n-a)+'</tspan>  without an alarm: still solved',{fs:13,fill:ink})+bar(0,y+24,14,14,'color-mix(in srgb,var(--bad) 45%,var(--card))')+T(22,y+36,'<tspan font-weight="650">'+a+'</tspan>  with an alarm: ended too early',{fs:13,fill:ink});
    el.innerHTML=RD.svg(w,y+42,g,'Of 108 solved tries '+(n-a)+' had no alarm and '+a+' had one')});
  // section 8
  fig('gr-ad-fig',(el,w)=>{let g='',y=0;const W=w-116;D.adapt.forEach(([t,u,f,a])=>{g+=T(0,y+14,t,{fs:13,w:600,fill:ink});[['fixed',f,'var(--c4)'],['adapting',a,bad]].forEach(([l,v,c],j)=>{g+=T(0,y+33+j*20,l,{fs:12,fill:mute})+bar(66,y+22+j*20,Math.max(2,W*v/100),14,c)+T(66+Math.max(2,W*v/100)+6,y+34+j*20,v,{fs:12.5,w:600,fill:ink})});y+=72});
    el.innerHTML=RD.svg(w,y-6,g,'Attacks that succeed, fixed and adapting, in 100: '+D.adapt.map(r=>r[0]+' '+r[2]+' and '+r[3]).join('; '))});
})();
