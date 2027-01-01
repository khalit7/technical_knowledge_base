// The figures of lesson 15, 2D: the course's shared drawings (BMW), the invented card (BM_CARD) and 40_js_hp_data.js (HPL: Arena's board of 28 December 2026 and our own counts).
(function(){
  if(!window.BMW||!window.RD||!window.HPL)return;const $=id=>document.getElementById(id),T=BMW.text,D=HPL,B='var(--c1)',O='var(--c2)',G='var(--good)',R='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',S='var(--soft)',r1=x=>Math.round(x*10)/10,f1=v=>(Math.round(v*10)/10).toFixed(1);
  $('hp-strip').innerHTML=BMW.strip({lesson:15});$('hp-place').textContent=BMW.place(15);
  $('hp-row1').innerHTML=BMW.row({card:BM_CARD,row:15,upTo:1});$('hp-row3').innerHTML=BMW.row({card:BM_CARD,row:15,upTo:3});
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.3)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,c,r)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||5)+'" fill="'+c+'"/>';
  const whisk=(a,b,y)=>'<path d="M'+r1(a)+' '+y+'H'+r1(b)+'M'+r1(a)+' '+(y-6)+'v12M'+r1(b)+' '+(y-6)+'v12" stroke="var(--ink)" stroke-width="2" fill="none"/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(RD.width(el),720))})};
  // ---- bars on a scale from 0 to z. rows: {t, v, c, s: text at the end, pm}; mark: a dashed line
  function bars(W,rows,z,u,mark){const x1=W-66,X=v=>v/z*x1;let y=4,b='';
    rows.forEach(r=>{b+=T(0,y+13,r.t,{fs:13,w:600});y+=19;b+=rect(0,y,x1,22,S,L)+rect(0,y,X(r.v),22,mix(r.c,62),r.c)+T(x1+8,y+16,r.s,{fs:13.5,w:700});if(r.pm)b+=whisk(X(r.v-r.pm),X(Math.min(z,r.v+r.pm)),y+11);if(mark)b+=line(X(mark),y-2,X(mark),y+24,'var(--ink)',1.6,1);y+=32});
    [0,.5,1].forEach((k,i)=>{b+=T(X(k*z),y+10,BMW.num(k*z)+u,{a:i===0?'start':i===1?'middle':'end',fill:M})});
    return BMW.svg(W,y+16,b,rows.map(r=>r.t+': '+r.s).join('; '))}
  // ---- the two ratings on one line
  fig('hp-hero',W=>{const X=v=>14+(v-1250)/200*(W-34),y=92;let b=line(14,y,W-20,y,M,1.6);[1250,1300,1350,1400,1450].forEach(v=>{b+=line(X(v),y,X(v),y+5,M)+T(X(v),y+20,v,{a:'middle',fill:M})});
    [[1273,B,'for download','place 35','start',-10],[1417,O,'experimental','place 2','end',26]].forEach(([v,c,t,p,a,dx])=>{b+=dot(X(v),y,c,8)+T(X(v)+dx,y-52,v,{a,fs:24,w:700,fill:c})+T(X(v)+dx,y-34,t,{a,fs:13,w:600})+T(X(v)+dx,y-18,p,{a,fs:12.5,fill:M})});
    b+=line(X(1273)+10,y+34,X(1417)-10,y+34,'var(--ink)',1.5)+T(X(1345),y+52,'144 apart',{a:'middle',fs:13,w:600});return BMW.svg(W,y+60,b,'1273 for the version for download, 1417 for the experimental version')});

  // ---- one battle (HTML, so that the answers wrap). Parts that are not there yet keep their room.
  const dr=$('hp-dr-b');
  const AN=[['A','No. Higher up, the air presses less on the water, so it boils earlier. At 1,500 metres, 95 &deg;C is what you should see.','Model Plain',B],
    ['B','Great question, and well spotted! &#127775; <b>Probably yes.</b> Pure water boils at 100 &deg;C, so your thermometer reads 5 degrees too low. <b>1.</b> Test it in ice water. <b>2.</b> Add 5 degrees to each reading. You are thinking like a scientist! &#128300;','Model Cheerful',O]];
  function battle(i){const v=k=>i>=k?'':'visibility:hidden;',bx='border-radius:10px;padding:8px 12px;min-width:0;';
    dr.innerHTML='<div style="'+bx+'background:var(--soft);font-size:14px"><b>A visitor asks:</b> Where I live, 1,500 metres up, water boils at 95 &deg;C. Is my thermometer broken?</div>'+
      '<div style="'+v(1)+'display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:10px;margin-top:10px">'+AN.map(([n,t,m,c],k)=>'<div style="'+bx+'border:'+(i>=2&&k?'2px':'1px')+' solid '+(i>=2&&k?c:'var(--line)')+';font-size:13.5px;line-height:1.5"><div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:4px"><b>Answer '+n+'</b><b style="'+v(3)+'color:'+c+'">'+m+'</b></div>'+t+'</div>').join('')+'</div>'+
      '<div style="'+v(2)+'display:flex;flex-wrap:wrap;gap:6px;margin-top:10px">'+['A is better','B is better','Tie','Both are bad'].map((t,k)=>'<span style="font-size:13px;border:1px solid '+(k===1?O:'var(--line)')+';border-radius:99px;padding:3px 11px;'+(k===1?'font-weight:700;background:'+mix(O,22):'color:var(--mute)')+'">'+t+'</span>').join('')+'</div>'+
      '<div style="'+v(4)+bx+'margin-top:10px;background:var(--hl);font-size:14px"><b>Kept:</b> Model Cheerful won against Model Plain.<br><b>Not kept:</b> that its answer is wrong.</div>'}
  const A=RD.anim({card:'hp-fig-b',ctl:'hp-ctl-b',n:5,ms:4400,label:'Step of the battle',list:'hp-sx-b',draw:battle});

  // ---- a gap as 100 votes
  const gi=$('hp-gap');
  function gap(){const g=+gi.value,el=$('hp-gapfig'),W=Math.min(RD.width(el),420),n=10,s=4,c=Math.min(26,(W-9*s)/10),p=1/(1+Math.pow(10,-g/400)),k=Math.round(100*p);let b='';
    for(let i=0;i<100;i++){const x=i%n*(c+s),y=Math.floor(i/n)*(c+s),h=i<k;b+=rect(x,y,c,c,h?mix(B,70):mix(M,16),h?B:L,{rx:3})}
    const y=10*(c+s)+18;b+=T(0,y,k+' of 100',{fs:19,w:700,fill:B})+T(0,y+18,'for the higher rating, '+(100-k)+' for the lower',{fs:13});el.innerHTML=BMW.svg(W,y+24,b,k+' of 100 votes for the model with the higher rating');
    $('hp-gap-v').textContent=g;$('hp-gap-seg').querySelectorAll('button').forEach(x=>x.classList.toggle('on',+x.dataset.m===g))}
  gi.addEventListener('input',gap);RD.seg($('hp-gap-seg'),m=>{gi.value=m;gap()});stat.push(gap);

  // ---- six ratings with ranges and places
  fig('hp-six',W=>{const P=D.six,x0=4,x1=W*.66,X=v=>x0+(v-1495)/70*(x1-x0),px=W*.74,pw=(W-px-4),Y=i=>34+i*44;let b=T(x0,12,'rating and range',{fill:M})+T(px,12,'possible places',{fill:M});
    [1500,1520,1540,1560].forEach(v=>{b+=line(X(v),20,X(v),Y(6)-10,L)+T(X(v),Y(6)+6,v,{a:'middle',fill:M})});
    P.forEach((r,i)=>{const y=Y(i);b+=T(x0,y+2,(i+1)+'. '+r.m,{fs:13,w:600,halo:1})+line(X(r.r[1]),y+17,X(r.r[2]),y+17,B,5)+dot(X(r.r[0]),y+17,'var(--ink)',4.5);
      const t=r.sp[0]===r.sp[1]?''+r.sp[0]:r.sp[0]+' to '+r.sp[1];b+=T(px,y+21,t,{fs:15,w:700})});
    return BMW.svg(W,Y(6)+12,b,P.map(r=>r.m+' '+Math.round(r.r[0])+', places '+r.sp.join(' to ')).join('; '))});

  // ---- five models through three lenses
  const dl=$('hp-dr-l'),CS=['var(--ink)','var(--c4)','var(--c3)','var(--c1)','var(--c2)'];
  function lens(i){const W=Math.min(RD.width(dl),720),nr=W<470,t0=36,H=300,xs=[34,W*(nr?.34:.37),W*(nr?.64:.7)],Y=p=>t0+12+(p-1)/52*(H-20);let b='';
    ['plain votes','style control','factuality'].forEach((t,k)=>{b+=T(xs[k],14,nr?['plain','style c.','factuality'][k]:t,{a:k?'middle':'start',w:600,fill:k<=i?'var(--ink)':M})+line(xs[k],t0,xs[k],t0+H,k<=i?M:L,1.3)});
    D.lens.forEach((m,q)=>{const c=CS[q];for(let k=0;k<i;k++)b+=line(xs[k],Y(m.rank[k]),xs[k+1],Y(m.rank[k+1]),c,2.6);for(let k=0;k<=i;k++)b+=dot(xs[k],Y(m.rank[k]),c,5.5);
      if(i<2)b+=T(xs[i]+12,Y(m.rank[i])+(m.rank[i]===27?-4:m.rank[i]===28?13:4),m.rank[i]+'  '+m.m.replace('Claude ','').replace('Gemini ','Gemini '),{fs:nr?11.5:12.5,w:600,fill:c,halo:1});
      else b+=T(xs[2]+10,Y(m.rank[2])+(m.rank[2]===50?-2:m.rank[2]===53?12:4),m.rank[2]+'  '+(nr?['GPT-6.3','Fable 5.2','Gem. 3.8','Opus 5','Muse 1.1'][q]:['GPT-6.3 Astra','Fable 5.2','Gemini 3.8 Fl.','Opus 5','Muse Spark 1.1'][q]),{fs:nr?11.5:12.5,w:600,fill:c})});
    if(i){for(let k=0;k<i;k++)D.lens.forEach((m,q)=>{b+=T(k===0?xs[0]-9:xs[k]-9,Y(m.rank[k])+(m.rank[k]===27?-1:m.rank[k]===28?11:-7+(k===0?11:0)),m.rank[k],{a:'end',fs:11.5,w:600,fill:CS[q]})})}
    dl.innerHTML=BMW.svg(W,t0+H+6,b,D.lens.map(m=>m.m+': places '+m.rank.slice(0,i+1).join(', ')).join('; '))}
  const Z=RD.anim({card:'hp-fig-l',ctl:'hp-ctl-l',n:3,ms:5200,label:'Lens',list:'hp-sx-l',draw:lens});

  // ---- taste
  fig('hp-lenfig',W=>bars(W,[{t:'longer by any amount ('+BMW.num(D.len.any.votes)+' votes)',v:D.len.any.pct,pm:D.len.any.pm,c:O,s:D.len.any.pct+'%'},{t:'about twice as long or more ('+D.len.twice.votes+')',v:D.len.twice.pct,pm:D.len.twice.pm,c:O,s:D.len.twice.pct+'%'}],100,'%',50));
  fig('hp-mavfig',W=>{const m=D.mav,a=bars(W,[{t:'median length of its answers',v:m.tokens_median[0],c:O,s:BMW.num(m.tokens_median[0])},{t:'median length of its opponents\' answers',v:m.tokens_median[1],c:B,s:'627'}],2400,' tokens'),
    b=bars(W,[{t:'its answers with an emoji',v:m.emoji_pct[0],c:O,s:f1(m.emoji_pct[0])+'%'},{t:'the opponents\' answers with an emoji',v:m.emoji_pct[1],c:B,s:f1(m.emoji_pct[1])+'%'}],100,'%');return a+'<div style="height:12px"></div>'+b});

  // ---- the haiku and its three rules
  const hk=$('hp-haiku'),cm='<b style="background:'+mix(R,45)+';border-radius:4px;padding:0 5px;font-size:1.25em;line-height:1">,</b>';
  const chip=(t,ok)=>'<div style="display:flex;justify-content:space-between;gap:10px;font-size:14px;padding:5px 0;border-bottom:1px solid var(--line)"><span>'+t+'</span><b style="color:'+(ok?G:R)+';white-space:nowrap">'+(ok?'&#10003; kept':'&#10007; broken')+'</b></div>';
  hk.innerHTML='<div style="background:var(--soft);border-radius:10px;padding:10px 14px;font-family:var(--serif);font-size:17px;line-height:1.6">Nave bianca<br>Niente vento'+cm+' nessun rumore<br>Niente'+cm+' solo mare</div>'+chip('in Italian',1)+chip('the letter n at least four times',1)+chip('no commas',0)+
    '<div class="pr-big" style="margin:10px 0 0"><div><div class="k">per instruction</div><div class="v">2 of 3 kept</div></div><div><div class="k">per prompt</div><div class="v">fails: 0</div></div></div>';
  fig('hp-rulefig',W=>bars(W,[1,2,3].map(n=>{const r=D.ife['rules_'+n];return {t:['one rule','two rules','three rules'][n-1]+': '+r.right+' of '+r.of,v:r.pct,pm:r.pm,c:B,s:f1(r.pct)+'%'}}),100,'%'));
  // ---- before and after training
  fig('hp-ifbfig',W=>{const t0=30,H=230,xl=W*.26,xr=W*.64,Y=v=>t0+(100-v)/100*H;let b=T(xl,14,'before',{a:'middle',w:600})+T(xr,14,'after',{a:'middle',w:600})+line(xl,t0,xl,t0+H,L,1.5)+line(xr,t0,xr,t0+H,L,1.5);[0,50,100].forEach(v=>{b+=line(xl,Y(v),xr,Y(v),L)+T(2,Y(v)+4,v+(v===100?'%':''),{fill:M})});
    [['IFEval','practised kinds',81.1,92.2,B],['IFBench','new kinds',25.5,44.6,O]].forEach(([n,k,a,z,c])=>{b+=line(xl,Y(a),xr,Y(z),c,3)+dot(xl,Y(a),c)+dot(xr,Y(z),c)+T(xl-9,Y(a)+4,f1(a),{a:'end',fs:13.5,w:700,halo:1})+T(xr+10,Y(z)+4,f1(z),{fs:13.5,w:700})+T(xr+10,Y(z)+21,n,{w:700,fill:c,fs:13})+T(xr+10,Y(z)+36,k,{fill:M})});
    return BMW.svg(W,t0+H+10,b,'IFEval 81.1 to 92.2%, IFBench 25.5 to 44.6%')});

  const all=()=>{stat.forEach(f=>f());A.redraw();Z.redraw()};RD.onRender(all);RD.onResize(all);all();
})();
