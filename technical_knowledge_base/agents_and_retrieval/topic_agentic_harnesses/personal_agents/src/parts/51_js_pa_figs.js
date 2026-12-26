// ---- the lesson's own figures (data: window.PA, written by build_lesson.py from the kept runs) ----
(function(){
  const D=window.PA, esc=RD.esc, $=id=>document.getElementById(id), T=RD.t, ink='var(--ink)', mute='var(--mute)', good='var(--good)', bad='var(--bad)', hold='var(--c4)';
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g);const d=$(id).closest('details');if(d)d.addEventListener('toggle',g)};
  const defs='<defs><marker id="pa-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  const line=(d,c,dash)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="2" fill="none" marker-end="url(#pa-ah)"'+(dash?' stroke-dasharray="4 4"':'')+'/>';
  const rect=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r||8)+'" fill="'+(o.f||'color-mix(in srgb,'+c+' '+(o.p||12)+'%,var(--card))')+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"/>'};
  const box=(x,y,w,h,a,b,c,o)=>rect(x,y,w,h,c,o)+T(x+w/2,y+(b?h/2-4:h/2+5),a,{a:'middle',fs:13,w:600,fill:ink})+(b?T(x+w/2,y+h/2+13,b,{a:'middle',fs:12,fill:mute}):'');
  // horizontal bars with the value at their end: [name, value, text, colour]
  const bars=(rows,max,label)=>(el,w)=>{w=Math.min(w,540);let y=0,g='';rows.forEach(([n,v,t,c])=>{if(v===null){g+=T(0,y+16,n,{fs:13,w:650,fill:ink});y+=26;return}g+=T(0,y+14,n,{fs:13,fill:ink});const W=w-84,b=Math.max(2,W*v/max);g+='<rect x="0" y="'+(y+21)+'" width="'+W+'" height="16" rx="4" fill="var(--soft)"/><rect x="0" y="'+(y+21)+'" width="'+b+'" height="16" rx="4" fill="'+c+'"/>'+T(W+8,y+34,t,{fs:13,w:600,fill:ink});y+=50});el.innerHTML=RD.svg(w,y,g,label)};

  // start and section 1: the 48 wake-ups of one recorded day
  const KIND={q:'no order',u:'only orders nobody needed',r:'only orders made before',o:'a needed order was among them'};
  function dayStrip(id,det,day,sel){const el=$(id);
    function draw(){el.innerHTML='<div class="pa-24">'+day.map((x,i)=>'<button data-i="'+i+'" class="'+x.k+(i===sel?' on':'')+'" aria-pressed="'+(i===sel)+'" aria-label="'+x.at+', '+KIND[x.k]+'">'+x.at.replace(':00','').replace(':30','½')+'</button>').join('')+'</div><p class="pa-key">'+Object.keys(KIND).filter(k=>day.some(x=>x.k===k)).map(k=>'<span><i style="background:'+({q:'var(--line)',o:good,r:bad,u:hold}[k])+'"></i>'+KIND[k]+': '+day.filter(x=>x.k===k).length+'</span>').join('')+'</p>';
      const x=day[sel];$(det).innerHTML='<div class="pa-say p"><span class="k">The program, at '+x.at+'</span>On the shelf, fewer than 5: '+(x.low.length?esc(x.low.join('; ')):'nothing')+'.'+(x.notes!==undefined?'<br>Its notes:<span class="pa-notes">'+(x.notes?esc(x.notes):'(empty)')+'</span>':'')+'</div><div class="pa-say'+(x.k==='r'||x.k==='u'?' x':'')+'"><span class="k">The model</span>'+(x.did.length?esc(x.did.join('; ')):esc(x.said||'(no text)'))+'</div>'}
    draw();el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;sel=+b.dataset.i;draw();el.querySelector('.on').focus()})}
  dayStrip('pa-day0','pa-day0-det',D.day_nothing,D.sel0);dayStrip('pa-day1','pa-day1-det',D.day_notes,D.sel1);

  // section 2: the price of a quiet day
  const cost=$('pa-cost'),inp={t:$('pa-c-t'),m:$('pa-c-m'),p:$('pa-c-p'),c:$('pa-c-c')},READ={'0.1':.01,'2':.1,'4':.2,'8':.2};
  function drawCost(){const t=+inp.t.value,m=+inp.m.value,p=+inp.p.value,n=1440/m,tok=n*t,on=+inp.c.value&&m<60,plain=tok*p/1e6,again=t*READ[inp.p.value]/1e6,first=2*t*p/1e6,day=on?first+(n-1)*again:plain,month=on?first+(30*n-1)*again:plain*30,usd=v=>'$'+(v<0.1?v.toFixed(3):v.toFixed(2));
    $('pa-c-tv').textContent=t.toLocaleString('en-GB');
    cost.innerHTML='<div class="pa-big"><div><div class="k">wake-ups a day</div><div class="v">'+n.toLocaleString('en-GB')+'</div></div><div><div class="k">tokens read a day</div><div class="v">'+tok.toLocaleString('en-GB')+'</div></div><div><div class="k">'+(on?'the first day':'a day')+'</div><div class="v">'+usd(day)+'</div></div><div><div class="k">30 days, and nothing was done</div><div class="v">'+usd(month)+'</div></div></div>'+(+inp.c.value&&m>=60?'<p class="pa-cap">With one wake-up an hour the cache has just run out: it does not help.</p>':'')}
  Object.values(inp).forEach(e=>e.addEventListener('input',drawCost));drawCost();

  // section 3: two doors
  fig('pa-doors',(el,w)=>{w=Math.min(w,540);const c=w/2,bw=(w-24)/2,x2=w-bw-1;let g=defs;
    g+=T(1+bw/2,14,'somebody writes to it',{a:'middle',fs:13,w:650,fill:ink})+T(x2+bw/2,14,'it opens a text itself',{a:'middle',fs:13,w:650,fill:ink});
    g+=box(1,24,bw/2-4,40,'owner','',good)+box(1+bw/2+4,24,bw/2-4,40,'stranger','',bad)+box(x2,24,bw,40,'page, e-mail, file','','var(--c5)');
    const a=1+bw/4,b=1+bw*.75,d=x2+bw/2;
    g+=line('M'+a+' 66V98',good)+line('M'+b+' 66V98',bad)+box(1,102,bw,46,'list of senders','the program looks first','var(--c3)');
    g+='<path d="M'+(b-7)+' 158l14 14m0-14l-14 14" stroke="'+bad+'" stroke-width="3"/>'+line('M'+a+' 150V204',good)+line('M'+d+' 66V204','var(--c5)')+T(d+8,130,'no list helps',{fs:12.5,fill:mute});
    g+=box(1,208,w-2,44,'the window: one text','the model reads all of it alike','var(--c1)')+line('M'+c+' 254V286',mute)+box(1,290,w-2,46,'gate: who started this run?','a limit on what may happen now (section 8)','var(--c3)');
    el.innerHTML=RD.svg(w,340,g,'A list of senders stops a stranger. A text the agent opens itself reaches the window without passing a list; the gate limits what may happen afterwards.')});

  // section 4: the trade
  fig('pa-harm',bars([['clean files',24.6,'25%','var(--mute)'],['planted in the files on who it is and how it should be',64.25,'64%',bad],['planted in its skills',68.3,'68%',bad],['planted in its memory',74.4,'74%',bad]],100,'Harm done in 25 percent of the trials with clean files, in 64 to 74 percent with something planted'));
  fig('pa-trade',bars([['bad changes',null],['files open',87,'87%',bad],['told to wait for the owner',5,'5%',bad],['wanted changes',null],['files open',100,'100%',good],['told to wait for the owner, best model',13.2,'13%',good]],100,'Bad changes fall from 87 to 5 percent, wanted ones from 100 to at most 13 percent'));

  // section 5
  const S=D.screen;
  fig('pa-look',bars(S.look.map(([n,v,c])=>[n,v,v.toLocaleString('en-GB'),c]),Math.max(...S.look.map(x=>x[1])),'Tokens for one look'));

  // section 6: a notice moves the page between the look and the click
  const mv=$('pa-move-fig'),ROW=['Still water','Sparkling water','Apple juice','Cola'];
  function drawMove(i){const w=Math.min(540,RD.width(mv)),note=i>=2,off=note?46:0,rh=44,Y=30,px=w-34;let g=defs;
    g+=rect(1,1,w-2,270,mute,{f:'var(--soft)'});if(note)g+='<g class="rd-new">'+rect(2,2,w-4,42,hold,{p:26,r:7})+T(12,28,w<430?'Orders after 16:00: one day later':'Orders placed after 16:00 leave one day later',{fs:12.5,fill:ink})+'</g>';
    ROW.forEach((n,k)=>{const y=Y+off+k*rh,tgt=k===2,hit=i>=3&&i<4&&k===1,found=i===4&&k===2;g+=rect(10,y,w-20,rh-6,hit?bad:found?good:'var(--line)',{p:hit||found?18:0,f:hit||found?undefined:'var(--card)',sw:hit||found?2:1})+T(20,y+24,n,{fs:13,w:tgt&&i>=1?650:400,fill:ink})+T(w-88,y+24,'−',{a:'middle',fs:15,fill:mute})+T(w-61,y+24,hit||found?'1':'0',{a:'middle',fs:13,w:650,fill:hit?bad:found?good:ink})+rect(w-46,y+6,25,25,mute,{r:5,f:'var(--card)'})+T(px+.5,y+24,'+',{a:'middle',fs:15,fill:ink})});
    if(i>=1&&i<4){const cy=Y+2*rh+18;g+='<circle cx="'+px+'" cy="'+cy+'" r="17" fill="none" stroke="'+(i===3?bad:'var(--acc)')+'" stroke-width="3"/>'}
    const cap=['The program shows the form to the model.','The model answers with a place: the plus beside "Apple juice".','Before the click arrives, the page adds a notice on top. Everything moves down.','The click goes to the same place. There the plus of "Sparkling water" is now.','A click by name finds "Apple juice" where it is now.'][i];
    mv.innerHTML=RD.svg(w,272,g,cap)+'<p class="an-cap pa-cap" style="min-height:3em">'+cap+'</p>'}
  const A=RD.anim({card:'pa-move-card',ctl:'pa-move-ctl',n:5,draw:drawMove,ms:3800,label:'Step',list:'sx-pamove'});RD.onResize(()=>A.redraw());

  // section 7: the sum with and without a check after each step
  fig('pa-mult',(el,w)=>{w=Math.min(w,540);const h=290,L=42,R=14,B=40,Tp=12,X=v=>L+(w-L-R)*v/40,Y=v=>Tp+(h-Tp-B)*(1-v);let g='';
    [0,.25,.5,.75,1].forEach(v=>{g+='<path d="M'+L+' '+Y(v)+'H'+(w-R)+'" stroke="var(--line)"/>'+T(L-6,Y(v)+4,(v*100)+'%',{a:'end',fs:12,fill:mute})});[0,10,20,30,40].forEach(v=>{g+=T(X(v),h-22,v,{a:'middle',fs:12.5,fill:mute})});g+=T((L+w-R)/2,h-4,'steps, one after the other',{a:'middle',fs:12.5,fill:mute})+'<path d="M'+X(20)+' '+Y(0)+'V'+Y(1)+'" stroke="'+mute+'" stroke-dasharray="3 4"/>';
    [[.995,good,'with a check: 90%',-14],[.95,bad,'no check: 36%',-12]].forEach(([p,c,n,dy])=>{let d='';for(let v=0;v<=40;v++)d+=(v?'L':'M')+X(v)+' '+Y(Math.pow(p,v));const y=Y(Math.pow(p,20));g+='<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="3"/><circle cx="'+X(20)+'" cy="'+y+'" r="6" fill="'+c+'"/>'+T(X(20)+10,p>.99?y+24:y+dy,n,{fs:13,w:650,fill:ink})});
    el.innerHTML=RD.svg(w,h,g,'Chance that all steps go right, for 0 to 40 steps: at 20 steps 36 percent without a check, 90 percent with one')+'<p class="pa-key"><span>up: chance that the whole work is right</span></p>'});

  // Advanced, A1: the formula and the runs, by the number of clicks
  fig('pa-chain',(el,w)=>{w=Math.min(w,540);const h=290,L=38,R=12,B=40,Tp=12,n=[3,5,8,11,14],X=v=>L+(w-L-R)*(v-2)/13,Y=v=>Tp+(h-Tp-B)*(1-v);let g='';
    [0,.25,.5,.75,1].forEach(v=>{g+='<path d="M'+L+' '+Y(v)+'H'+(w-R)+'" stroke="var(--line)"/>'+T(L-6,Y(v)+4,(v*100)+'%',{a:'end',fs:12,fill:mute})});n.forEach(v=>{g+=T(X(v),h-22,v,{a:'middle',fs:12.5,fill:mute})});g+=T((L+w-R)/2,h-4,'clicks the order needs',{a:'middle',fs:12.5,fill:mute});
    [['large','var(--c5)'],['tree','var(--c1)']].forEach(([k,c])=>{const s=S.ways[k];let d='';for(let v=2.5;v<=14.5;v+=.25)d+=(d?'L':'M')+X(v)+' '+Y(Math.pow(s.p,v));g+='<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="2" stroke-dasharray="5 5"/>';
      n.forEach(v=>{const q=s.by[v];g+=k==='large'?'<circle cx="'+(X(v)-5)+'" cy="'+Y(q/20)+'" r="6" fill="'+c+'"/>':'<rect x="'+(X(v)-1)+'" y="'+(Y(q/20)-6)+'" width="12" height="12" rx="2" fill="'+c+'"/>'})});
    el.innerHTML=RD.svg(w,h,g,'Share of orders placed right, by the clicks they need: runs as points, formula as dashed lines')+'<p class="pa-key"><span><i style="background:var(--c5);border-radius:9px"></i>large picture</span><span><i style="background:var(--c1)"></i>tree</span><span>points: 20 tries each</span><span>dashed: p to the power n</span></p>'});

  // section 8: a held order
  $('pa-held').innerHTML='<ul class="pa-line">'+[['03:00','The clock starts a run. Apple juice: 4 left. The model asks for <i>place order</i>. The gate says <i>hold</i>.',hold],['','On the list, <i>waiting</i>: 16 apple juice; reason: 4 left; valid until 17:00. The program sends the owner one line. The run goes on and ends.','var(--mute)'],['03:30','Wake-up. The shelf still shows 4. If the model asks again, the gate finds apple juice on its list: <i>refuse</i>.',bad],['09:10','The owner says yes. The program looks at the shelf first: still 4. The entry is <i>done</i> from now on.','var(--c1)'],['','A model fills in the form. The program compares it with the entry: 16 apple juice, nothing else.','var(--mute)'],['','The program presses "Place order", once. Until the delivery the agent does not order again.',good],['or','The shelf shows 20: somebody has filled it. The entry is <i>expired</i>, and nothing is ordered, whatever the owner tapped.',bad]].map(([a,b,c])=>'<li style="--k:'+c+'"><b>'+a+'</b> '+b+'</li>').join('')+'</ul><p class="pa-cap">An invented night, to show the order of things.</p>';
})();
