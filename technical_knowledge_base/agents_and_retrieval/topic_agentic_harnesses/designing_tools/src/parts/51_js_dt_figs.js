// ---- the lesson's own figures: tokens of each tool set, the window call by call, three errors, the four changes (data: window.DT, written by build_lesson.py) ----
(function(){
  const D=window.DT, esc=RD.esc, $=id=>document.getElementById(id), num=x=>x.toLocaleString('en-US');
  // section 6: tokens of the first request
  const sizes=()=>{const el=$('dt-sizes'),w=RD.width(el),L=Math.min(168,w*.42),R=52,bw=w-L-R;let g='',y=4;
    [['no tools',D.sizes['no tools'],'var(--mute)'],['only run_command',D.sizes['only run_command'],'var(--c5)'],['finch: three tools',D.sizes['plain three'],'var(--c1)'],['+ list_files',D.sizes['plus list_files'],'var(--c1)'],['three, described fully',D.sizes.full,'var(--c1)'],['... + 20 more tools',D.sizes['full, and 20 made-up tools'],'var(--bad)']].forEach(([a,v,c])=>{
      g+=RD.t(0,y+18,a,{fs:13,fill:'var(--ink)'})+'<rect x="'+L+'" y="'+(y+3)+'" width="'+Math.max(2,bw*v/4069)+'" height="21" rx="4" fill="'+c+'"/>'+RD.t(L+bw*v/4069+7,y+18,num(v),{fs:12.5,w:600,fill:'var(--ink)'});y+=34});
    el.innerHTML=RD.svg(w,y,g,'Tokens of the first request for six sets of tools, from 119 without tools to 4,069 with 23')};
  RD.onRender(sizes);RD.onResize(sizes);
  // section 3: the window at each reply
  const win=()=>{const el=$('dt-win'),w=RD.width(el),R=54,bw=w-R,MAX=34000;let g='',y=2;const lim=bw*32768/MAX;
    const some=r=>r.length>9?r.slice(0,8):r;
    [['The whole file',D.win.whole,'var(--c2)','stopped: the next request does not fit'],['In parts of 100 lines',some(D.win.part),'var(--c1)','']].forEach(([h,rows,c,end])=>{
      g+=RD.t(0,y+14,h,{fs:13.5,w:650,fill:'var(--ink)'});y+=22;const y0=y;
      rows.forEach((r,i)=>{const full=end&&i===rows.length-1;if(full)return;
        g+='<rect x="0" y="'+(y+17)+'" width="'+Math.max(2,bw*r[2]/MAX)+'" height="9" rx="3" fill="'+c+'"/>'+RD.t(0,y+12,(i+1)+'  '+(r[0]?(r[0].length>w/8.2?r[0].slice(0,Math.floor(w/8.2))+'...':r[0])+(r[1]?', from line '+r[1]:''):'answer: done'),{fs:11.5,fill:'var(--ink)'})+RD.t(bw*r[2]/MAX+6,y+26,num(r[2]),{fs:11,fill:'var(--mute)'});y+=33});
      if(!end&&D.win.part.length>9){g+=RD.t(0,y+12,'... '+(D.win.part.length-1-8)+' more calls, at most '+num(Math.max(...D.win.part.map(r=>r[2])))+' tokens',{fs:12,fill:'var(--mute)'});y+=20}
      if(end){g+=RD.t(0,y+12,end,{fs:12,w:600,fill:'var(--bad)'});y+=20}
      g+='<path d="M'+lim+' '+y0+'V'+y+'" stroke="var(--bad)" stroke-width="1.5" stroke-dasharray="4 3"/>';y+=16});
    el.innerHTML=RD.svg(w,y,g,'Tokens in the window for each reply: reading the whole journal twice fills it, reading in parts does not')};
  RD.onRender(win);RD.onResize(win);
  // section 4: three answers to one wrong call
  const cut=(t,k)=>t.length>k?t.slice(0,k)+' ...':t;
  const err=m=>{const [a,b,c]=D.err[m],say=(cls,k,t)=>'<div class="dt-say'+cls+'"><span class="k">'+k+'</span><pre>'+esc(t)+'</pre></div>',bad=x=>x.result.startsWith('Error');
    $('dt-err-fig').innerHTML=say('','Call 3, the model','read_file  '+a.arg)+say(' x','The answer',a.result)+say('','Call 4, the model',b.name+'  '+b.arg)+say(bad(b)?' x':' r','The answer',bad(b)?b.result:cut(b.result,120))+say('','Call 5, the model',c.name+'  '+c.arg)};
  const pick=$('dt-err-pick'),fig=$('dt-err-fig');
  const hold=()=>{const on=pick.querySelector('.on').dataset.m;fig.style.minHeight='';let h=0;['terse','plain','helpful'].forEach(m=>{err(m);h=Math.max(h,fig.offsetHeight)});if(h)fig.style.minHeight=h+'px';err(on)};
  pick.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;pick.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));err(b.dataset.m)});
  RD.onRender(hold);RD.onResize(hold);
  // section 8: the four changes
  const four=()=>{const el=$('dt-four'),w=RD.width(el),LO=-15,HI=16,x=v=>8+(w-16)*(v-LO)/(HI-LO);let g='',y=0;
    const N={list_a:'a list of files',part:'reading in parts',full:'full descriptions',shell:'only a shell'};
    g+=RD.t(x(0)-6,y+12,'fewer solved',{a:'end',fs:11.5,fill:'var(--mute)'})+RD.t(x(0)+6,y+12,'more solved',{fs:11.5,fill:'var(--mute)'});y+=20;const y0=y;
    D.four.forEach(r=>{const [k,ok,d,a,b,t,ta,tb]=r,sg=v=>v>0?'+'+v:v<0?'−'+(-v):'0';
      g+=RD.t(8,y+15,N[k],{fs:13,w:650,fill:'var(--ink)'})+RD.t(w-8,y+15,ok+' of 230 solved',{a:'end',fs:11.5,fill:'var(--mute)'});
      g+='<circle cx="'+x(d)+'" cy="'+(y+29.5)+'" r="6.5" fill="var(--acc)"/>';
      g+=RD.t(8,y+53,sg(d)+' points',{fs:12,fill:'var(--ink)'})+RD.t(w-8,y+53,'reads '+t.toFixed(2)+' times as much',{a:'end',fs:12,fill:'var(--ink)'});y+=72});
    g='<rect x="'+x(-9)+'" y="'+(y0-2)+'" width="'+(x(9)-x(-9))+'" height="'+(y-y0-6)+'" rx="6" fill="var(--mute)" opacity=".16"/><path d="M'+x(0)+' '+(y0-18)+'V'+(y-8)+'" stroke="var(--ink)" stroke-width="1.2"/>'+g;
    [-15,-10,-5,0,5,10,15].forEach(v=>{g+=RD.t(x(v),y+8,v>0?'+'+v:v<0?'−'+(-v):'0',{a:v===-15?'start':'middle',fs:11,fill:'var(--mute)'})});
    el.innerHTML=RD.svg(w,y+14,g,'Difference in solved tasks against the plain finch, for four changes of the tools; the band marks 9 points to each side')};
  RD.onRender(four);RD.onResize(four);
})();
