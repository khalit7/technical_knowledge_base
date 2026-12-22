// ---- The Reading tab's three figures. Data: window.ISZ (22_js_isz_data.js, written by worked.py) ----
(function(){
  const $=id=>document.getElementById(id),D=window.ISZ,L=D.levers,T=(...a)=>RD.t(...a);
  const f1=x=>x>=10?Math.floor(x):+x.toFixed(2);
  // Fig. 1: r = [one user, 256 users] against the plain card; o = other measure (a diamond) with its name
  const R=[
    {n:'Batching',r:[null,L.batch[1]],t:'One user gets 102 tokens a second, 256 share 4,128: <b>about 40 times as many</b>. The largest gain here, and it is on by default.'},
    {n:'Cache in pages',o:[L.room,'room for chats'],t:'Room for about 403 chats instead of 56. With reservations, 56 would run and the rest wait.'},
    {n:'Prefix cache',o:[L.prefix,'sooner first token'],t:'15.5 ms instead of 142, when 2,048 tokens of the prompt were read before.'},
    {n:'Chunked prefill',o:[L.chunk,'shorter freeze'],t:'The longest pause falls from 917 to 168 ms. No more tokens, only smaller holes.'},
    {n:'8 bits (fp8)',r:L.fp8,r2:L.awq,n2:'4 bits (AWQ)',t:'fp8 gains at <b>both ends</b>. The 4-bit file gains more alone and nothing in a crowd.'},
    {n:'Guessing, chat',r:L.eagle,r2:L.edit,n2:'Guessing, edits',t:'The same trick, a gain for one user and a <b>loss</b> for 256. 4 guesses; a head on chat, copying on edits.'},
    {n:'Two copies',r:L.rep,t:'One user sees nothing of the second card. The crowd gets 1.89 times the tokens.'},
    {n:'Tensor parallel',r:L.tp,t:'The mirror image of two copies: a faster token for one user, nothing for the crowd on our road.'},
    {n:'Pipeline',r:L.pp,t:'For the 7B, almost as good for a crowd as two copies. Its use is a model that fits no single card.'},
    {n:'Prompts apart',r:L.pd,o:[L.pause,'shorter pause'],t:'A little less for the crowd than two copies. What it buys is the diamond: pauses of 19 ms, not 172.'},
    {n:'Cache routing',o:[L.route,'fewer tokens read again'],t:D.t.fig_route},
    {n:'SGLang',r:L.sgl,t:'The same card and the same weights, within 3% at both ends, each by default. On the same attention code vLLM leads by 7% at 256 users.'}];
  function map(i){const el=$('cz-map-svg');if(!el)return;const w=RD.width(el),nar=w<460,x0=nar?96:122,x1=w-12,lo=Math.log(.42),hi=Math.log(52),X=v=>x0+(x1-x0)*(Math.log(v)-lo)/(hi-lo);
    const rows=[];R.forEach((r,k)=>{rows.push({k,n:r.n,r:r.r,o:r.o});if(r.r2)rows.push({k,n:r.n2,r:r.r2})});
    const rh=nar?25:26,y0=26,H=y0+rows.length*rh+40;let b='';
    [.5,1,2,5,10,20,50].forEach(v=>{const x=X(v);b+='<line x1="'+x+'" x2="'+x+'" y1="'+(y0-6)+'" y2="'+(H-36)+'" stroke="var('+(v===1?'--ink':'--line')+')"'+(v===1?' stroke-width="1.6"':'')+'/>'+T(x,H-22,v===1?'same':v+'×',{fs:11,a:'middle',fill:'var(--mute)'})});
    b+=T(X(1)-6,12,'loss',{fs:11,a:'end',fill:'var(--bad)',w:600})+T(X(1)+6,12,'gain',{fs:11,fill:'var(--good)',w:600});
    rows.forEach((r,j)=>{const y=y0+j*rh+rh/2,on=r.k===i;
      if(on)b+='<rect x="0" y="'+(y-rh/2+1)+'" width="'+w+'" height="'+(rh-2)+'" rx="5" fill="var(--acc2)"/>';
      let g=T(x0-8,y+4,r.n,{fs:nar?11:12,a:'end',w:on?700:400});
      if(r.r&&r.r[0]!=null)g+='<line x1="'+X(r.r[0])+'" x2="'+X(r.r[1])+'" y1="'+y+'" y2="'+y+'" stroke="var(--c1)" stroke-width="2" opacity=".5"/><circle cx="'+X(r.r[0])+'" cy="'+y+'" r="5.5" fill="var(--card)" stroke="var(--c1)" stroke-width="2"/>';
      if(r.r)g+='<circle cx="'+X(r.r[1])+'" cy="'+y+'" r="'+(r.r[0]!=null&&Math.abs(X(r.r[0])-X(r.r[1]))<7?3:5.5)+'" fill="var(--c1)"/>';
      if(r.o){const x=X(r.o[0]);g+='<path d="M'+x+' '+(y-6)+'l6 6l-6 6l-6 -6z" fill="var(--c5)"/>';if(!nar||on||!r.r)g+=nar&&!on?'':T(x>x1-125?x-10:x+10,y+4,f1(r.o[0])+'× '+r.o[1],{fs:11,a:x>x1-125?'end':'start',fill:'var(--mute)'})}
      if(on&&r.r){const m=Math.max(r.r[0]||0,r.r[1]),s=(r.r[0]!=null?f1(r.r[0])+'× and ':'')+f1(r.r[1])+'×';if(!r.o)g+=X(m)>x1-90?T(X(Math.min(r.r[0]||99,r.r[1]))-10,y+4,s,{fs:11.5,a:'end',w:700}):T(X(m)+11,y+4,s,{fs:11.5,w:700})}
      b+='<g'+(on?'':' opacity=".62"')+'>'+g+'</g>'});
    const ly=H-5;b+='<circle cx="8" cy="'+(ly-4)+'" r="5" fill="var(--card)" stroke="var(--c1)" stroke-width="2"/>'+T(17,ly,'one user',{fs:11})+'<circle cx="80" cy="'+(ly-4)+'" r="5" fill="var(--c1)"/>'+T(89,ly,'256 users',{fs:11})+'<path d="M160 '+(ly-10)+'l6 6l-6 6l-6 -6z" fill="var(--c5)"/>'+T(170,ly,'something else, as named',{fs:11});
    el.innerHTML=RD.svg(w,H,b,'Twelve levers on a logarithmic axis: how many times the plain card, for one user and for 256');
    $('cz-map-now').innerHTML='<p>'+R[i].t+'</p>'}
  if($('cz-map-card')){const a=RD.anim({card:'cz-map-card',ctl:'cz-map-ctl',n:R.length,ms:4600,draw:map,label:'Lever',list:'sx-map'});RD.onResize(()=>a.redraw())}

  // Fig. 2: the day and the copies
  const rate=D.shape.map(s=>s*D.avg),NOW=['If the questions came evenly, 23.1 a second.',
    'They do not. <b>The hour from 21:00 needs 44.4</b>; the hour from 4:00 only 4.9.',
    'Each line is one more copy in 16 bits: 12, 24, 36, <b>48</b>. The fourth clears the day.',
    D.t.fig4,
    D.t.fig5,
    D.t.fig6,
    D.t.fig7];
  function ex(i){const el=$('cz-ex-svg');if(!el)return;const w=RD.width(el),nar=w<460,x0=30,x1=w-(nar?50:74),y1=212,y0=12,mx=Math.max(78,D.fp_cards*D.fp_hold*1.07),Y=v=>y1-(y1-y0)*v/mx,bw=(x1-x0)/24;let b='';
    [0,20,40,60].forEach(v=>{b+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+T(x0-5,Y(v)+4,v,{fs:11,a:'end',fill:'var(--mute)'})});
    if(i>=5)b+='<rect x="'+x0+'" y="'+Y(D.fp_cards*D.fp_hold)+'" width="'+(x1-x0)+'" height="'+(y1-Y(D.fp_cards*D.fp_hold))+'" fill="var(--c5)" opacity=".13"/>';
    rate.forEach((r,h)=>{const v=i===0?D.avg:r;b+='<rect x="'+(x0+h*bw+1).toFixed(1)+'" y="'+Y(v).toFixed(1)+'" width="'+(bw-2).toFixed(1)+'" height="'+(y1-Y(v)).toFixed(1)+'" rx="2" fill="var(--c1)" opacity="'+(i>=1&&h===D.peak_hour?1:.55)+'"/>'});
    [0,6,12,18].forEach(h=>b+=T(x0+h*bw,y1+15,h+':00',{fs:11,fill:'var(--mute)'}));
    const line=(v,c,t,d)=>{b+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var('+c+')" stroke-width="2"'+(d?' stroke-dasharray="5 4"':'')+'/>'+T(x1+5,Y(v)+4,t,{fs:11,fill:'var('+c+')',w:600})};
    if(i===0)line(D.avg,'--ink','23.1');if(i===1)line(D.peak,'--ink','44.4');
    if(i===2)[1,2,3,4].forEach(k=>line(12*k,k===4?'--good':'--c2',nar?k+'':k+(k>1?' copies':' copy'),k<4));
    if(i>=3)for(let k=1;k<=D.fp_copies;k++)line(D.fp_hold*k,k===D.fp_copies?'--good':'--c2',nar?k+' fp8':k+' in fp8',k<D.fp_copies);
    if(i>=4)line(D.fp_hold*D.fp_cards,'--c5','spare',1);
    b+=T(0,y1+34,'Requests a second, by hour of the day',{fs:11.5,fill:'var(--mute)'});
    el.innerHTML=RD.svg(w,y1+40,b,'Requests a second in each hour of a day, and the rate that one to four copies carry');$('cz-ex-now').innerHTML='<p>'+NOW[i]+'</p>'}
  if($('cz-ex-card')){const a=RD.anim({card:'cz-ex-card',ctl:'cz-ex-ctl',n:NOW.length,ms:5000,draw:ex,label:'Step',list:'sx-ex'});RD.onResize(()=>a.redraw())}

  // Fig. 3 (static): five ways to pay for the day, and the cards by the hour
  function api(){const el=$('cz-api-svg');if(!el)return;const w=RD.width(el),A=D.api,B=[['Our '+D.fp_cards+' cards, always on',D.fp_day,1],['Our cards, following the day',D.auto_day,1],['Llama 3.1 8B, DeepInfra',A[0].day,0],['Qwen3.5 9B, DeepInfra',A[1].day,0],['Qwen3.5 9B, Together AI',A[2].day,0]];
    let b='',y=4;const X=v=>(w-52)*v/310;B.forEach(([n,v,o])=>{b+=T(0,y+12,n,{fs:12})+'<rect x="0" y="'+(y+17)+'" width="'+X(v).toFixed(1)+'" height="16" rx="3" fill="var('+(o?'--c1':'--c2')+')"/>'+T(X(v)+6,y+30,'$'+v.toFixed(v<100&&v%1?1:0),{fs:12,w:700});y+=43});
    el.innerHTML=RD.svg(w,y,b,'Dollars for one day: five ways to pay');
    const e2=$('cz-hrs-svg'),bw=(w-4)/24;b='';for(let h=0;h<24;h++)for(let k=0;k<D.fp_cards;k++){const on=k<D.follow[h];b+='<rect x="'+(h*bw+1.5).toFixed(1)+'" y="'+(4+(D.fp_cards-1-k)*17)+'" width="'+(bw-3).toFixed(1)+'" height="14" rx="2" fill="'+(on?'var(--c1)':'none')+'" stroke="var(--c1)" opacity="'+(on?.8:.45)+'"/>'}
    [0,6,12,18].forEach(h=>b+=T(h*bw+1,20+D.fp_cards*17,h+':00',{fs:11,fill:'var(--mute)'}));e2.innerHTML=RD.svg(w,26+D.fp_cards*17,b,'Cards needed in each hour, of those paid for')}
  RD.onRender(api);RD.onResize(api);api();
})();
