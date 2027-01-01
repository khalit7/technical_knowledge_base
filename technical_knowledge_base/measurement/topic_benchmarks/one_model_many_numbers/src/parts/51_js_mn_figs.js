// The figures of lesson 2, 2D: the course's shared drawings (BMW, world_draw.js), the invented card (BM_CARD) and 40_js_mn_data.js (MND: our runs and two public boards).
(function(){
  if(!window.BMW||!window.RD||!window.MND)return;const $=id=>document.getElementById(id),T=BMW.text,D=MND,B='var(--c1)',O='var(--c4)',G='var(--good)',R='var(--bad)',M='var(--mute)',L='var(--line)',C='var(--card)',S='var(--soft)',r1=x=>Math.round(x*10)/10,f1=v=>(Math.round(v*10)/10).toFixed(1);
  $('mn-strip').innerHTML=BMW.strip({lesson:2});$('mn-place').textContent=BMW.place(2);
  $('mn-row1').innerHTML=BMW.row({card:BM_CARD,row:2,upTo:1});$('mn-row3').innerHTML=BMW.row({card:BM_CARD,row:2,upTo:3});
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect'+(o.k?' class="'+o.k+'"':'')+' x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.3)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const poly=(p,c,w)=>'<polyline points="'+p.map(q=>r1(q[0])+','+r1(q[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(w||2.6)+'" stroke-linejoin="round"/>',dot=(x,y,c,r)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||5)+'" fill="'+c+'"/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(RD.width(el),720))})};
  // ---- bars on one scale. rows: [{t: label, v, c: colour, s: text after the value, lo, hi}], a to z the scale
  function bars(W,rows,a,z,label){const x0=4,x1=W-58,X=v=>x0+(v-a)/(z-a)*(x1-x0);let y=4,b='';
    rows.forEach(r=>{b+=T(x0,y+13,r.t,{fs:13,w:600});y+=19;b+=rect(x0,y,x1-x0,22,S,L)+rect(x0,y,X(r.v)-x0,22,mix(r.c,62),r.c);b+=T(x1+6,y+16,f1(r.v)+'%',{fs:13,w:700});
      if(r.lo!==undefined)b+='<path d="M'+r1(X(r.lo))+' '+(y+11)+'H'+r1(X(r.hi))+'M'+r1(X(r.lo))+' '+(y+5)+'v12M'+r1(X(r.hi))+' '+(y+5)+'v12" stroke="var(--ink)" stroke-width="2.2" fill="none"/>';y+=32});
    for(let i=0;i<5;i++){const v=a+i*(z-a)/4;b+=line(X(v),y-4,X(v),y+2,M)+T(X(v),y+16,v+(i===4?'%':''),{a:i?i===4?'end':'middle':'start',fill:M})}
    return BMW.svg(W,y+22,b,label||rows.map(r=>r.t+' '+f1(r.v)+'%').join('; '))}
  fig('mn-hero',W=>bars(W,[{t:'the first score',v:62.7,c:B},{t:'the second score',v:98.6,c:O}],0,100));
  fig('mn-toolfig',W=>bars(W,[{t:'without tools',v:78.5,c:B},{t:'with web search and code',v:90.2,c:O}],60,100));
  fig('mn-partfig',W=>bars(W,[{t:'public, 638 of 642',v:638/6.42,c:B},{t:'private, 222 of 272',v:222/2.72,c:O}],60,100));
  fig('mn-allfig',W=>bars(W,[{t:'all five tries right',v:D.five.all,c:M},{t:'average of the tries',v:D.five.one,c:B},{t:'majority',v:D.five.vote,c:G},{t:'best of five (needs the key)',v:D.five.any,c:O}],0,100));
  fig('mn-luckfig',W=>bars(W,[{t:'model A: 60 of 100, from 50.4 to 69.6',v:60,c:B,lo:50.4,hi:69.6},{t:'model B: 64 of 100, from 54.6 to 73.4',v:64,c:O,lo:54.6,hi:73.4}],40,80));

  // ---- two programs, three moves. Lane 1 throws the thinking away, lane 2 keeps it
  const dr=$('mn-dr-a');
  function lanes(i){const W=Math.min(RD.width(dr),760),nr=W<520,g=nr?6:10,cw=(W-2*g)/3,th=nr?40:44,H1=208;let b='';
    const mv=Math.min(i===0?1:i===1?1:i===2?2:3,3),after=i>=1;
    [['Standard program',B,false],['Provider Adapter',G,true]].forEach(([name,c,keep],k)=>{const y0=2+k*(H1+18);
      b+=T(2,y0+14,name+(keep?': keeps the thinking':': throws the thinking away'),{fs:13.5,w:700,fill:c});
      for(let m=0;m<3;m++){const x=m*(cw+g),on=m<mv,now=on&&m===mv-1&&i!==1,y=y0+24,kk=i>1&&now?'rd-new':'';
        b+=rect(x,y,cw,H1-28,on?mix(c,6):'none',on?c:L,{d:!on})+T(x+cw/2,y+17,'move '+(m+1),{a:'middle',w:600,fill:on?'var(--ink)':M});
        if(!on)continue;
        // what comes in from before
        const inY=y+26,n=keep?m:0;
        b+=T(x+cw/2,inY+12,'picture'+(m?' + notes':''),{a:'middle',fill:M});
        const u=(cw-16-(m)*4)/(m+1);
        for(let q=0;q<m;q++){const xx=x+8+q*(u+4);b+=keep?rect(xx,inY+20,u,th,mix(O,38),O,{k:kk})+T(xx+u/2,inY+20+th/2+4,String(q+1),{a:'middle',w:700}):rect(xx,inY+20,u,th,'none',L,{d:1})+T(xx+u/2,inY+20+th/2+4,'gone',{a:'middle',fs:11,fill:M})}
        const xx=x+8+m*(u+4),lost=!keep&&(m<mv-1||after&&m<=mv-1&&i===1);
        b+=rect(xx,inY+20,u,th,lost?'none':mix(O,72),lost?R:O,{d:lost,k:kk})+T(xx+u/2,inY+20+th/2+4,lost?(u<44?'\u00d7':'thrown away'.slice(0,u<78?6:11)):(u<60?String(m+1):'thinking '+(m+1)),{a:'middle',w:600,fs:lost?11:12,fill:lost?R:'var(--ink)'});
        b+=BMW.arrow(x+cw/2,inY+22+th,x+cw/2,inY+44+th,{c:M})+rect(x+8,inY+46+th,cw-16,24,C,c)+T(x+cw/2,inY+62+th,'makes move '+(m+1),{a:'middle',fs:nr?11:12})}
      if(i===4)b+=rect(W-96,y0+H1-36,94,28,c,c,{k:'rd-new',rx:14})+T(W-49,y0+H1-17,k?'98.6%':'62.7%',{a:'middle',fs:15,w:700,fill:C})});
    dr.innerHTML=BMW.svg(W,2*H1+22,b,'Two programs around one model, step '+(i+1)+' of 5')}
  const A=RD.anim({card:'mn-fig-a',ctl:'mn-ctl-a',n:5,ms:4600,label:'Step of the two programs',list:'mn-sx-a',draw:lanes});

  // ---- effort against cost
  fig('mn-effig',W=>{const P=D.effort,x0=40,x1=W-16,t0=14,H=Math.min(280,Math.max(210,W*.5)),X=c=>x0+(c-1400)/(3400-1400)*(x1-x0),Y=v=>t0+(65-v)/20*H;let b='';
    [45,50,55,60,65].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-6,Y(v)+4,v+(v===65?'%':''),{a:'end',fill:M})});[1500,2000,2500,3000].forEach(c=>{b+=line(X(c),t0+H,X(c),t0+H+5,M)+T(X(c),t0+H+19,'$'+BMW.num(c),{a:'middle',fill:M})});
    b+=poly(P.map(p=>[X(p.cost),Y(p.pct)]),B);P.forEach(p=>{b+=dot(X(p.cost),Y(p.pct),B);const up=p.effort!=='xhigh';b+=T(X(p.cost)+(p.effort==='low'?8:p.effort==='high'?-8:0),Y(p.pct)+(up?p.effort==='low'?16:-11:21),p.effort+' '+f1(p.pct),{a:p.effort==='low'?'start':p.effort==='max'||p.effort==='high'?'end':'middle',w:600,halo:1})});
    return BMW.svg(W,t0+H+26,b,P.map(p=>p.effort+' '+f1(p.pct)+'% for $'+p.cost).join('; '))});
  // ---- the token limit
  fig('mn-limfig',W=>{const N=D.limit.at,x0=36,x1=W-24,t0=12,H=Math.min(280,Math.max(210,W*.5)),X=i=>x0+14+i/(N.length-1)*(x1-x0-14),Y=v=>t0+(80-v)/80*H;let b='';
    [0,20,40,60,80].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-6,Y(v)+4,v+(v===80?'%':''),{a:'end',fill:M})});N.forEach((n,i)=>{b+=T(X(i),t0+H+18,BMW.num(n),{a:'middle',fill:M})});b+=T((x0+x1)/2,t0+H+36,'token limit for one answer',{a:'middle',fill:M});
    [[D.limit.fast,B,-10],[D.limit.think,O,-10]].forEach(([v,c,d],k)=>{b+=poly(v.map((y,i)=>[X(i),Y(y)]),c);v.forEach((y,i)=>{b+=dot(X(i),Y(y),c);if(!k||i>1)b+=T(X(i)-(k?0:i<3?10:0),Y(y)+d,f1(y),{a:k||i===3?'middle':'end',w:600,halo:1})})});
    b+=T(X(3)+10,Y(60.2)+16,'without thinking',{w:600,fill:B,halo:1})+T(X(5)+14,Y(43)+22,'with thinking',{a:'end',w:600,fill:O,halo:1});
    return BMW.svg(W,t0+H+42,b,N.map((n,i)=>'limit '+n+': '+(D.limit.fast[i]===undefined?'':'without thinking '+D.limit.fast[i]+'%, ')+'with thinking '+D.limit.think[i]+'%').join('; '))});
  // ---- 5 questions x 5 tries, three ways to count
  fig('mn-votefig',W=>{const Q=[['sampling rate','D','D D H D D','D'],['farm in a will','A','A D D A D','D'],['boiling point','A','A - A - A','A'],['high court','E','G G G G E','G'],['ionic bond','I','- - - I -','I']],nr=W<460,l=nr?2:104,q=nr?26:32,g=4,rx=l+5*(q+g)+10,cw=(W-rx)/3;let b='',y=34;
    ['average','majority','best of 5'].forEach((t,i)=>{b+=T(rx+cw*(i+.5),22,t,{a:'middle',fs:nr?11:12,w:600})});b+=T(l+2.5*(q+g)-2,22,'five tries',{a:'middle',w:600});
    Q.forEach(([t,k,a,w])=>{const A=a.split(' '),ok=A.filter(x=>x===k).length;if(nr){b+=T(0,y+11,t,{fs:12,fill:M});y+=17}else b+=T(0,y+q/2+4,t,{fs:13});
      A.forEach((x,i)=>{const c=x==='-'?null:x===k?G:R;b+=rect(l+i*(q+g),y,q,q,c?mix(c,30):'none',c||M,{d:!c})+(c?T(l+i*(q+g)+q/2,y+q/2+5,x,{a:'middle',w:700,fs:13}):'')});
      [[ok+'/5',null],[w===k?'1':'0',w===k],['1',true]].forEach(([t,o],i)=>{b+=T(rx+cw*(i+.5),y+q/2+5,t,{a:'middle',fs:14,w:700,fill:o===null?'var(--ink)':o?G:R})});y+=q+g+3});
    b+=line(rx,y+2,W,y+2,M,1.5);['44%','60%','100%'].forEach((t,i)=>{b+=T(rx+cw*(i+.5),y+21,t,{a:'middle',fs:16,w:700})});
    return BMW.svg(W,y+30,b,'The same 25 answers: 44% as the average, 60% by majority, 100% as best of five')});
  // ---- version 2.0 and 2.1: two lines that cross
  fig('mn-verfig',W=>{const t0=26,H=190,xl=W*.3,xr=W*.7,Y=v=>t0+(74-v)/20*H;let b=line(xl,t0-6,xl,t0+H,L,1.5)+line(xr,t0-6,xr,t0+H,L,1.5)+T(xl,14,'version 2.0',{a:'middle',w:600})+T(xr,14,'version 2.1',{a:'middle',w:600});
    [['Claude Code',58,70.1,B],['Terminus 2',62.9,63.8,O]].forEach(([n,a,z,c])=>{b+=poly([[xl,Y(a)],[xr,Y(z)]],c,3)+dot(xl,Y(a),c)+dot(xr,Y(z),c)+T(xl-10,Y(a)+4,f1(a)+'%',{a:'end',fs:14,w:700})+T(xr+10,Y(z)+4,f1(z)+'%',{fs:14,w:700})+T(xr+10,Y(z)+20,n,{fill:c,w:600})});
    return BMW.svg(W,t0+H+4,b,'Claude Code 58.0 to 70.1%, Terminus 2 62.9 to 63.8%')});
  // ---- 49 answers
  fig('mn-whofig',W=>{const n=D.math,g=5,c=Math.min(44,(W-6*g)/7),w=7*c+6*g,x0=(W-w)/2;let b='';for(let i=0;i<n.problems;i++){const ok=i<n.right,x=x0+i%7*(c+g),y=2+Math.floor(i/7)*(c+g);b+=rect(x,y,c,c,ok?mix(G,45):mix(M,16),ok?G:M,{d:!ok})}
    const y=7*(c+g)+6;b+=rect(x0,y,13,13,mix(G,45),G,{rx:3})+T(x0+19,y+12,n.right+' right',{fs:13,w:600})+rect(x0+w/2,y,13,13,mix(M,16),M,{rx:3,d:1})+T(x0+w/2+19,y+12,n.refused+' refused',{fs:13,w:600});
    return BMW.svg(W,y+20,b,n.right+' of 49 right, '+n.refused+' refused')});
  // ---- five equal runs
  fig('mn-runfig',W=>{const x0=8,x1=W-34,X=v=>x0+(v-40)/40*(x1-x0),y=58;let b=line(x0,y,x1,y,M,1.5);[40,50,60,70,80].forEach((v,i)=>{b+=line(X(v),y,X(v),y+5,M)+T(X(v),y+19,v+(i===4?'%':''),{a:i?'middle':'start',fill:M})});const seen={};D.runs.forEach(v=>{const k=seen[v]=(seen[v]||0)+1;b+=dot(X(v),y-9-(k-1)*14,B,6)});return BMW.svg(W,y+26,b,'Five runs: '+D.runs.join(', ')+'%')});

  const all=()=>{stat.forEach(f=>f());A.redraw()};RD.onRender(all);RD.onResize(all);all();
})();
