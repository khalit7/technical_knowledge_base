// ---- The Reading's three figures. Data: window.SM15 (22_js_sm_data.js, from worked.py); the app's drawing: window.SWWD (the course world). ----
(function(){
  const $=id=>document.getElementById(id);
  // Fig. 1: the fourteen walls on the growing drawing. fresh: the highlighted box is new in this step
  const W=[
    {b:['db','model'],hl:['app'],wall:['app','in line'],t:'<b>Inside the app:</b> an event loop, so that one request’s wait is nobody else’s.'},
    {b:['db','model'],hl:['db'],wall:['db','600,000 rows'],t:'<b>Inside Postgres:</b> an index. No new box, and the largest gain of the whole list.'},
    {b:['db','model'],hl:['db'],wall:['db','same row'],t:'<b>Inside Postgres:</b> check and change in one statement. A counter that everybody wants: count in the app, write once a second.'},
    {b:['db','model'],hl:['app'],t:'<b>Beside the drawing:</b> tests on every change, and code in which a rule has one home.'},
    {b:['db','model'],hl:['app'],wall:['app','90%'],t:'<b>No box:</b> spare room, 20 to 40% of the machine.'},
    {b:['db','model'],apps:3,hl:['app'],fresh:1,wall:['app','full'],t:'<b>New:</b> copies of the app. The load balancer in front of them is not drawn; it looks at how busy each copy is.'},
    {b:['db','cache','model'],apps:3,hl:['cache'],fresh:1,wall:['db','same reads'],t:'<b>New:</b> a cache. The first box that can give a wrong (old) answer.'},
    {b:['db','cache','queue','model'],apps:3,hl:['queue'],fresh:1,wall:['model','39.9 s'],t:'<b>New:</b> a job queue and its workers. In the course it is a table in Postgres.'},
    {b:['db','cache','queue','stream','model'],apps:3,hl:['stream'],fresh:1,wall:['stream','event lost'],t:'<b>New:</b> an outbox table, and Kafka when many services read. At the course’s size the table is enough.'},
    {b:['db','replica','cache','queue','stream','model'],apps:3,hl:['replica'],fresh:1,wall:['db','machine dies'],t:'<b>New:</b> two replicas (one is drawn). A spare, which may also answer reads.'},
    {b:['db','replica','cache','queue','stream','model'],apps:3,hl:['db'],wall:['db','too many writes'],t:'<b>More of the same box:</b> several primaries, each with its part of the rows (and its own replicas). Not drawn.'},
    {b:['db','replica','coord','cache','queue','stream','model'],apps:3,hl:['coord'],fresh:1,wall:['db','two leaders'],t:'<b>New:</b> three machines that agree by majority. Rented with a hosted database; etcd when you run it yourself.'},
    {b:['db','replica','coord','cache','queue','stream','model'],apps:3,hl:['app'],wall:['model','20 s late'],t:'<b>Inside the app:</b> timeouts, limits, few retries. No new box, and it saves the whole app.'},
    {b:['db','replica','coord','cache','queue','stream','model','obs'],apps:3,hl:['obs'],fresh:1,t:'<b>New:</b> metrics and traces. Drawn last here; in real life, start with it (section 2).'}];
  function map(i){const el=$('mp-map-svg'),s=W[i];if(!el)return;
    let h=SWWD.systemDiagram({width:RD.width(el),blocks:s.b,apps:s.apps||1,hl:s.hl,wall:s.wall?{at:s.wall[0],label:s.wall[1]}:null,label:'The app with the boxes met so far; step '+(i+1)});
    if(!s.fresh)h=h.replace(/<text[^>]*>new<\/text>/g,'');
    el.innerHTML=h;$('mp-map-now').innerHTML='<p>'+s.t+'</p>'}
  if($('mp-map-card')){const a=RD.anim({card:'mp-map-card',ctl:'mp-map-ctl',n:W.length,ms:4200,draw:map,label:'Wall',list:'sx-map'});RD.onResize(()=>a.redraw())}

  // Fig. 2: the worked problem as three rulers
  const D=window.SM15,f=x=>x.toLocaleString('en-US');
  const NOW=['The worst that may happen: an old number, or none. So this question may be refused first.',
    f(D.tabs)+' open tabs ÷ 10 s = <b>'+f(D.ask)+' questions a second</b>, against 889 reads today.',
    'Without the index 65 such reads a second got through in lesson 2, with it 3,851. The line: what we need.',
    D.core_base+' + '+D.core_badge+' = '+D.core_sum+' cores. '+D.copies_base+' copies become <b>'+D.copies_with+'</b>.',
    'A cache would spare the database, which is not what runs out.',
    f(D.tabs)+' connections ÷ 1,024 files a copy = at least <b>'+D.push+'</b> copies.',
    'A short timeout, a limit of its own, a random first moment.',
    'With ten times the people: '+D.ten_copies+' copies, '+D.ten_copies_plain+' without the number (not on this scale).'];
  function ex(i){const el=$('mp-ex-svg');if(!el)return;const w=RD.width(el),nar=w<460,x0=nar?6:150,x1=w-52,T=RD.t;let y=16,b='';
    const bar=(lab,v,max,col,on,txt)=>{const X=x0+(x1-x0)*v/max;if(nar){b+='<g opacity="'+(on?1:.28)+'">'+T(6,y+10,lab,{fs:11.5});y+=15}else b+='<g opacity="'+(on?1:.28)+'">'+T(x0-8,y+14,lab,{fs:12,a:'end'});
      b+='<rect x="'+x0+'" y="'+y+'" width="'+Math.max(2,on?X-x0:2).toFixed(1)+'" height="19" rx="3" fill="var('+col+')"/>'+T((on?X:x0)+6,y+14,on?txt:'?',{fs:12,w:600})+'</g>';y+=27};
    const mark=(v,max,ya,lab)=>{const X=x0+(x1-x0)*v/max;b+='<line x1="'+X+'" x2="'+X+'" y1="'+ya+'" y2="'+(y-4)+'" stroke="var(--bad)" stroke-width="2" stroke-dasharray="4 3"/>'+T(X-5,y+9,lab,{fs:11,a:'end',fill:'var(--bad)',w:600})};
    b+=T(0,y-3,'Questions a second',{fs:12.5,w:700});y+=6;bar('all reads today',889,2900,'--c6',i>=1,'889');bar('the new question',D.ask,2900,'--c2',i>=1,f(D.ask));
    y+=16;b+=T(0,y-3,'Such reads answered a second',{fs:12.5,w:700});y+=6;const ya=y;bar('without an index',65,4200,'--bad',i>=2,'65');bar('with an index',3851,4200,'--good',i>=2,'3,851');
    if(i>=2)mark(D.ask,4200,ya-3,'we need '+f(D.ask));
    y+=28;b+=T(0,y-3,'Copies of the app',{fs:12.5,w:700});y+=6;bar('today',D.copies_base,30,'--c6',i>=3,D.copies_base);bar('asking every 10 s',D.copies_with,30,'--good',i>=3,D.copies_with);bar('a connection per tab',D.push,30,'--c5',i>=5,'≥ '+D.push);
    el.innerHTML=RD.svg(w,y+4,b,'Three rulers: questions a second, reads answered with and without an index, and copies of the app');
    $('mp-ex-now').innerHTML='<p>'+NOW[i]+'</p>'}
  if($('mp-ex-card')){const a=RD.anim({card:'mp-ex-card',ctl:'mp-ex-ctl',n:NOW.length,ms:5200,draw:ex,label:'Step',list:'sx-ex'});RD.onResize(()=>a.redraw())}

  // Fig. 3 (static): how far behind each copy was, on a log axis from 1 ms to 100,000 s
  function old(){const el=$('mp-old-svg');if(!el)return;const w=RD.width(el),nar=w<460,T=RD.t,x0=nar?10:150,x1=w-14,lo=-3,hi=5,X=s=>x0+(x1-x0)*(Math.log10(s)-lo)/(hi-lo);
    const R=[['Replica, a usual day',[[.02,'caught up: 20 ms',1]]],['Replica, during a report',[[29.9,'29.9 s',1]]],['Cache',[[30,'30 s, as set',0]]],['Another service',[[.047,'47 ms',1],[46,'reader killed: 46.0 s',1]]],['A job in the queue',[[1,'no limit',2]]],['Sums on a dashboard',[[86400,'a day, by choice',0]]]];
    let b='',y=8;const rh=nar?54:36,H=y+R.length*rh+26;
    [[.001,'1 ms'],[.1,'0.1 s'],[1,'1 s'],[60,'1 min'],[3600,'1 h'],[86400,'1 day']].forEach(([s,l])=>{if(nar&&(l==='0.1 s'))return;const x=X(s);b+='<line x1="'+x+'" x2="'+x+'" y1="4" y2="'+(H-20)+'" stroke="var(--line)"/>'+T(x,H-6,l,{fs:11,a:s<.002?'start':s>80000?'end':'middle',fill:'var(--mute)'})});
    R.forEach(([n,ps])=>{const cy=y+(nar?40:rh/2);b+=nar?T(0,y+11,n,{fs:12,w:600}):T(x0-10,cy+4,n,{fs:12,a:'end',w:600});b+='<line x1="'+x0+'" x2="'+x1+'" y1="'+cy+'" y2="'+cy+'" stroke="var(--line)"/>';
      if(ps.length>1)b+='<line x1="'+X(ps[0][0])+'" x2="'+X(ps[1][0])+'" y1="'+cy+'" y2="'+cy+'" stroke="var(--acc)" stroke-width="3" opacity=".45"/>';
      ps.forEach(([s,l,k])=>{const x=X(s),r=x>x0+(x1-x0)*.62;
        if(k===2)b+='<path d="M'+x+' '+cy+'H'+(x1-8)+'" stroke="var(--bad)" stroke-width="3"/><path d="M'+(x1-10)+' '+(cy-6)+'L'+x1+' '+cy+'L'+(x1-10)+' '+(cy+6)+'Z" fill="var(--bad)"/>'+T(x+6,cy-6,l,{fs:12,fill:'var(--bad)',w:600});
        else b+='<circle cx="'+x+'" cy="'+cy+'" r="6" fill="'+(k?'var(--acc)':'var(--card)')+'" stroke="var(--acc)" stroke-width="2"/>'+T(r?x-11:x+11,cy-6,l,{fs:12,a:r?'end':'start'})});y+=rh});
    el.innerHTML=RD.svg(w,H,b,'How far behind each copy can be, on a logarithmic axis from 1 millisecond to a day')}
  RD.onRender(old);RD.onResize(old);old();
})();
