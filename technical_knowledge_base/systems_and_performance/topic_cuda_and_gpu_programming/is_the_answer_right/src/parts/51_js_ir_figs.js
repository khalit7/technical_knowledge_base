// The figures of lesson 5, 2D: the course's shared drawings (CUW) and 50_js_ir_data.js (IRD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.IRD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=IRD,A='var(--c1)',L='var(--c2)',K='var(--c3)',H='var(--c5)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('ir-strip').innerHTML=CUW.strip({lesson:5});$('ir-place').textContent=CUW.place(5);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>'<g'+(o&&o.c?' class="'+o.c+'"':'')+'>'+CUW.arrow(x1,y1,x2,y2,{c:c,w:2.2})+'</g>';
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1.5)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const dot=(x,y,r,f,s,c)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="2"'+(c?' class="'+c+'"':'')+'/>';
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>T(W/2,y+18+i*17,q,{a:'middle',fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const box=(x,y,w,v,c,o)=>{o=o||{};return rect(x+1,y,w-2,30,o.none?'none':mix(c,o.p||18),o.none?M:c,{sw:o.lit?2.6:1.1,rx:4,d:o.none,c:o.fresh?'rd-new':''})+T(x+w/2,y+19.5,String(v),{a:'middle',fs:o.fs||12.5,w:o.lit?700:0,fill:o.none?M:I})};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the opening: the end of y and bias behind it
  fig('ir-hero',W=>{const w=(W-8)/6,y=34,V=['36,290','36,481','36,672','36,864','0.25','0.25'],S=['y[381]','y[382]','y[383]','bias[0]','bias[1]','bias[2]'];
    let b=T(3,18,'y: 384 numbers',{fs:12.5,w:700})+T(3+3*w+6,18,'bias: 43 numbers',{fs:12.5,w:700});
    V.forEach((v,i)=>{const k=i>2,x=2+i*w+(k?4:0);b+=box(x,y,w,v,i===3?B:k?H:G,{lit:i===3,p:i===3?26:16,fs:W<380?11.5:12.5})+T(x+w/2,y+47,S[i],{a:'middle',fs:W<380?11:12,fill:i===3?I:M,w:i===3?700:0})});
    const x=2+3.5*w+4;b+=arr(x,y+92,x,y+53,B)+T(x,y+107,'thread with i = 384',{a:'middle',fs:12.5,w:700})+T(x,y+124,'writes y[384]; there stood 0.25',{a:'middle',fs:12.5});
    return CUW.svg(W,y+130,b,'The last three places of y hold right squares, rounded. Behind them begins bias. The thread with i = 384 wrote 36,864 over its first number, which was 0.25')});

  // ---- an old answer passes
  fig('ir-old',W=>{const R=[0,.25,1,2.25,4,6.25],w=(W-4)/6;let y=2,b='';
    [['1. y as the old launch left it',R,G,'0 of 1,000 wrong: nobody noticed',B],['2. y filled with NaN before the launch',R.map(()=>'NaN'),M,'1,000 of 1,000 wrong: noticed',G]].forEach(([t,v,c,s,sc])=>{b+=T(2,y+14,t,{fs:13,w:700});v.forEach((q,i)=>b+=box(2+i*w,y+22,w,q,c));b+=T(2,y+72,'the new launch: refused, writes nothing',{fs:12.5,fill:M});const z=say(W,y+80,s,sc);b+=z[0];y=z[1]+16});
    return CUW.svg(W,y-12,b,'With the old answer in y the test finds nothing. With NaN in y all 1,000 places are wrong')});

  // ---- animation A: two orders
  const AS=[{b:0,p:null,n:'floats near 100,000,000 are 8 apart; the exact sum lies between two of them'},{b:0,from:3,p:0,n:'100,000,000 + 3 = 100,000,003, rounded to 100,000,000'},{b:0,from:3,p:0,done:1,n:'the same again: the sum stays 100,000,000'},{b:1,small:1,n:'3 + 3 = 6, exact'},{b:1,from:6,p:8,done:1,small:1,n:'100,000,000 + 6 = 100,000,006, rounded to 100,000,008'}];
  function sceneA(W,s){const x0=W*.15,x1=W*.85,X=v=>x0+(x1-x0)*v/8,y=100;let b=T(W/2,18,s.b?'second order: 3 + 3 first':s.p===null?'the two neighbours':'first order: from the left',{a:'middle',fs:13,w:700});
    b+=line(8,y,W-8,y,LN,{w:2});[0,8].forEach(v=>{const on=s.p===v;b+=dot(X(v),y,on?9:7,on?mix(L,60):mix(A,40),on?L:A,on?'rd-new':'')+T(X(v),y+28,v?'100,000,008':'100,000,000',{a:'middle',fs:W<360?12:13,w:on?700:0})});
    b+=line(X(6),y-9,X(6),y+9,G,{w:2.5})+T(X(6),y+48,'exact: ...006',{a:'middle',fs:12.5,fill:G,w:600});
    if(s.from!==undefined){const a=X(s.from),z=X(s.p),q=Math.sign(z-a);b+=line(a,y-6,a,y-26,L,{w:2})+T(a,y-46,s.from===3?'...003':'...006',{a:'middle',fs:12.5,w:700})+'<path class="rd-new" d="M'+r1(a)+' '+(y-27)+'Q'+r1((a+z)/2)+' '+(y-42)+' '+r1(z-q*4)+' '+(y-16)+'" fill="none" stroke="'+L+'" stroke-width="2.2" stroke-dasharray="5 4"/>'}
    if(s.small&&s.from===undefined)b+=[0,1].map(i=>box(W/2-92+i*66,38,42,'3',A)).join('')+T(W/2-38,58,'+',{a:'middle',fs:14})+T(W/2+30,58,'=',{a:'middle',fs:14})+box(W/2+44,38,42,'6',G,{lit:1,fresh:1});
    const z=say(W,y+62,s.n,s.done?L:M);b+=z[0];return CUW.svg(W,W<440?y+110:y+94,b,s.n)}

  // ---- animation B: without and with padding
  const BS=[{p:0,n:'y ends at byte 1,535, bias begins at byte 1,536'},{p:0,w:1,n:'byte 1,536 is inside bias: 0 errors'},{p:1,n:'behind y: 64 bytes and more that belong to nobody'},{p:1,w:1,n:'byte 1,536 is inside no array: reported, past.cu:12, thread 128 of block 1'}];
  function sceneB(W,s){const y=44,a=W*.4,g=s.p?W*.2:0,h=44;let b=T(2,18,s.p?'compute-sanitizer --padding 64':'compute-sanitizer',{fs:12.5,mono:1,w:700});
    b+=rect(1,y,a-2,h,mix(G,16),G,{sw:1.4})+T(a/2,y+20,'y',{a:'middle',fs:13,w:700})+T(a/2,y+36,'1,536 bytes',{a:'middle',fs:12});
    if(s.p)b+=rect(a+1,y,g-2,h,'none',M,{d:1,c:s.w?'':'rd-new'})+T(a+g/2,y+26,'nobody',{a:'middle',fs:12.5,fill:M,w:600});
    b+=rect(a+g+1,y,W-a-g-2,h,mix(s.w&&!s.p?B:H,16),s.w&&!s.p?B:H,{sw:1.4})+T((a+g+W)/2+8,y+20,'bias',{a:'middle',fs:13,w:700})+T((a+g+W)/2+8,y+36,'172 bytes',{a:'middle',fs:12});
    if(s.w){b+=arr(a+8,y+h+40,a+8,y+h+4,B,{c:'rd-new'})+T(a+8,y+h+56,'write of 4 bytes at byte 1,536',{a:'middle',fs:12.5,w:600})}
    const z=say(W,y+h+68,s.n,s.w?(s.p?G:B):M);b+=z[0];return CUW.svg(W,y+h+(W<400?116:112),b,s.n)}

  const play=(k,S,f,label)=>{const el=$('ir-dr-'+k),a=RD.anim({card:'ir-fig-'+k,ctl:'ir-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:5200,label:label,list:'ir-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',AS,sceneA,'Step of the two orders');play('b',BS,sceneB,'Step of the two checks');

  // ---- the live box: rounding, mistake and limit on one line from 1e-9 to 1
  window.IRB=(n,m,t)=>{const round=D.rounding[n],mis=m==='one'?1/(3*n):Math.min(1,256/n);return {round,mis,falarm:t<round,miss:t>=mis,room:mis>round,good:t>=round&&t<mis}};
  const S={n:1000,m:'one',t:-5},plain=x=>x>=.01?String(+x.toPrecision(2)):x.toFixed(Math.max(0,1-Math.floor(Math.log10(x))));
  const btn=(el,P,cur,f)=>{el.innerHTML=P.map(([v,t])=>'<button data-m="'+v+'"'+(String(v)===String(cur)?' class="on" aria-pressed="true"':' aria-pressed="false"')+'>'+t+'</button>').join('');el.onclick=e=>{const q=e.target.closest('button');if(q)f(q.dataset.m)}};
  function live(){const t=Math.pow(10,S.t),r=IRB(S.n,S.m,t),el=$('ir-l-f'),W=RD.width(el),X=v=>12+(W-24)*(Math.log10(v)+9)/9;
    btn($('ir-l-n'),[[1000,'1,000'],[10000,'10,000'],[100000,'100,000'],[1000000,'1,000,000'],[10000000,'10,000,000']],S.n,v=>{S.n=+v;live()});btn($('ir-l-m'),[['one','one lost number'],['block','one lost thread block']],S.m,v=>{S.m=v;live()});
    $('ir-l-tv').textContent=plain(t);const y=62;let b='';if(r.room)b+=rect(X(r.round),y-13,X(r.mis)-X(r.round),26,mix(G,30),G,{rx:4});
    b+=line(12,y,W-12,y,LN,{w:2});[[1e-9,'1e-9'],[1e-6,'1e-6'],[1e-3,'1e-3'],[1,'1']].forEach(([v,s],i)=>{b+=line(X(v),y-4,X(v),y+4,M)+T(X(v),y+48,s,{a:i?i===3?'end':'middle':'start',fs:11.5,fill:M})});
    const sw=X(r.round)>W*.6?'end':X(r.round)<60?'start':'middle',mw=X(r.mis)>W*.75?'end':X(r.mis)<70?'start':'middle';
    b+=dot(X(r.round),y,6,A)+T(X(r.round),y-22,'rounding',{a:sw,fs:12.5,w:700,fill:A})+dot(X(r.mis),y,6,B)+T(X(r.mis),y+27,'mistake',{a:mw,fs:12.5,w:700,fill:B})+line(X(t),y-36,X(t),y+34,I,{w:3})+T(X(t),y-44,'limit',{a:X(t)>W-30?'end':X(t)<30?'start':'middle',fs:12.5,w:700});
    el.innerHTML=CUW.svg(W,y+54,b,'Rounding '+plain(r.round)+', mistake '+plain(r.mis)+', limit '+plain(t));
    $('ir-l-s').innerHTML='<p class="say">Rounding: up to '+plain(r.round)+'. This mistake: '+plain(r.mis)+'.</p><p class="say'+(r.good?'':' bad')+'">'+(!r.room?'<b>No limit works here.</b> The mistake is smaller than rounding. Test with fewer numbers.':r.good?'<b>A good place</b>, between the two (green).':r.falarm?'<b>Too strict.</b> A right kernel can fail.':'<b>Too generous.</b> The mistake passes.')+'</p>'}
  $('ir-l-t').addEventListener('input',e=>{S.t=+e.target.value;live()});stat.push(live);

  // ---- sizes against mistakes
  const cell=(x,y,w,h,k,t)=>rect(x+1.5,y+1.5,w-3,h-3,k==='ok'?mix(G,20):k==='bad'?mix(B,24):mix(M,10),k==='ok'?G:k==='bad'?B:M,{rx:4,d:k==='no'})+T(x+w/2,y+h/2+4.5,t,{a:'middle',fs:W0<400?11.5:12.5,w:k==='bad'?700:0});let W0=600;
  fig('ir-sizes',W=>{W0=W;const f=W<400?72:84,w=(W-f)/4,h=31;let b='';['right kernel','rounds down','no test','ordinary addition'].forEach((t,i)=>CUW.wrap(t,w-4,12).slice(0,2).forEach((q,k)=>b+=T(f+(i+.5)*w,13+k*15,q,{a:'middle',fs:W<400?11.5:12.5,w:700})));
    D.sizes.forEach((r,j)=>{const y=36+j*h,on=r[0]===257;b+=T(f-8,y+20,num(r[0]),{a:'end',fs:12.5,w:on?700:0});r.slice(1).forEach((v,i)=>b+=cell(f+i*w,y,w,h,v==='ok'?'ok':v==='wrong'?'bad':i?'bad':'bad',v==='ok'?'right':v))});
    return CUW.svg(W,38+D.sizes.length*h,b,D.sizes.map(r=>num(r[0])+' numbers: right kernel '+r[1]+', rounds down '+r[2]+', no test '+r[3]+', ordinary addition '+r[4]).join('; '))});

  fig('ir-stuck',W=>{const x0=W*.17,x1=W*.83,X=v=>x0+(x1-x0)*v/16,y=66;let b=line(8,y,W-8,y,LN,{w:2});[[0,'134,217,728'],[16,'134,217,744']].forEach(([v,s])=>b+=dot(X(v),y,8,mix(A,40),A)+T(X(v),y+27,s,{a:'middle',fs:12.5,w:700}));
    b+=line(X(8),y-10,X(8),y+10,M,{d:1})+T(X(8),y+27,'half',{a:'middle',fs:12,fill:M})+line(X(5),y-6,X(5),y-22,L,{w:2})+T(X(5),y-30,'+ 5',{a:'middle',fs:13,w:700})+'<path d="M'+r1(X(5))+' '+(y-20)+'Q'+r1(X(2.5))+' '+(y-32)+' '+r1(X(0)+7)+' '+(y-12)+'" fill="none" stroke="'+L+'" stroke-width="2.2" stroke-dasharray="5 4"/>';
    return CUW.svg(W,y+36,b,'Between 134,217,728 and 134,217,744 there is no float. Adding 5 rounds back')});

  // ---- 20 launches, two tests
  fig('ir-runs',W=>{const w=(W-6)/20,h=74;let b='',y=0;[['the same ones each time: 13 of 20 right',D.same],['other numbers each time: 0 of 20 right',D.other]].forEach(([t,v])=>{b+=T(2,y+15,t,{fs:13,w:700})+line(2,y+26,W-2,y+26,G,{w:1.5,d:1});v.forEach((q,i)=>{const ok=q===1;b+=rect(3+i*w+.8,y+26+h*(1-q),w-1.6,h*q,mix(ok?G:B,55),ok?G:B,{rx:1.5,sw:.8})});b+=line(2,y+26+h,W-2,y+26+h,LN);b+=T(3,y+h+41,'launch 1',{fs:12,fill:M})+T(W-3,y+h+41,'launch 20',{a:'end',fs:12,fill:M});y+=h+58});
    b+=T(2,y+4,'dashed line: the right sum',{fs:12.5,fill:M});return CUW.svg(W,y+10,b,'Same numbers: seven wrong launches, then right. Other numbers: every launch gives too little, from 1 % to 83 % of the right sum')});

  // ---- mistakes against tests
  const CMP=['only y','found','found','found','found','error'];
  fig('ir-matrix',W=>{W0=W;const st=W<470,f=st?0:170,w=(W-f)/4,h=31,rh=st?52:h;let b='';['compare','memory checker','race-check','init-check'].forEach((t,i)=>CUW.wrap(t,w-2,12.5).slice(0,2).forEach((q,k)=>b+=T(f+(i+.5)*w,13+k*15,(t.includes('-')&&!st?(k?'':t.replace('-','')):q),{a:'middle',fs:W<400?11.5:12.5,w:700})));
    D.matrix.forEach((r,j)=>{const y=36+j*rh,yy=st?y+19:y;b+=T(st?2:0,st?y+14:y+20,r[0],{fs:12.5,w:600});[CMP[j],...r.slice(1).map(v=>v?'found':'0')].forEach((v,i)=>b+=cell(f+i*w,yy,w,h,v==='found'||v==='error'?'ok':'no',v))});
    return CUW.svg(W,38+D.matrix.length*rh,b,D.matrix.map((r,j)=>r[0]+': compare '+CMP[j]+', memory checker '+(r[1]?'found':'0')+', racecheck '+(r[2]?'found':'0')+', initcheck '+(r[3]?'found':'0')).join('; '))});

  // ---- launch blocking
  fig('ir-block',W=>{const f=W<420?66:78,w=W-f-2;let y=0,b='';const R=(x,ww,yy,t,c,o)=>rect(f+x*w,yy,ww*w-1.5,26,mix(c,o?34:16),c,{rx:4,sw:o?2.2:1.1})+T(f+(x+ww/2)*w,yy+17.5,t,{a:'middle',fs:12,w:o?700:0});
    [['normally',[[0,.05],[.09,.05],[.18,.05]],[.14,.23,.32],[[.05,.21,'1'],[.26,.21,'2',1],[.47,.2,'not run']],[.7,.29,'wait: error']],['with launch blocking',[[0,.05],[.36,.05],[.72,.05]],[.31,.67,.99],[[.05,.25,'1'],[.41,.25,'2',1],[.77,.2,'not run']],null]].forEach(([t,la,q,ke,wa],k)=>{b+=T(2,y+15,t,{fs:13,w:700});const p=y+24,c=y+56;b+=T(2,p+17,'processor',{fs:12.5})+T(2,c+17,'card',{fs:12.5});
      la.forEach(([x,ww])=>b+=R(x,ww,p,'',H));ke.forEach(([x,ww,s,o])=>b+=R(x,ww,c,s,o?B:s==='1'?K:M,o));if(wa)b+=R(wa[0],wa[1],p,wa[2],B,1);
      q.forEach((x,i)=>{const e=k&&i>0;b+=T(f+(k?x:[.065,.155,.245][i])*w,p+18,e?'!':'?',{a:k&&i===2?'end':'middle',fs:14,w:700,fill:e?B:G})});y+=100});
    ['? the question says "no error"','! it says "illegal memory access"'].forEach((s,i)=>b+=T(2,y+6+i*18,s,{fs:12.5,fill:M}));return CUW.svg(W,y+30,b,'Normally the three questions say no error, and only the wait reports it. With launch blocking the question after launch 2 reports it')});

  // ---- 20 runs, how many answers
  fig('ir-det',W=>{const PAL=i=>'color-mix(in oklab,hsl('+(i*47%360)+' 60% 52%) 70%,var(--card))',f=W<430?0:100,rh=f?46:62,w=(W-f)/20;let b='',y=0;D.ops.forEach(([n,a,d])=>{const g=f?0:18;b+=T(0,y+(f?25:13),n,{fs:12.5,mono:1,w:600});[a,d].forEach((q,k)=>{for(let i=0;i<20;i++)b+=rect(f+i*w+.7,y+g+k*20,w-1.4,17,q>1?PAL(i):mix(G,40),'none',{rx:2})});y+=rh});
    const q=CUW.wrap('In each pair: above as always, below with deterministic operations.',W-4,12.5);b+=q.map((s,i)=>T(2,y+12+i*17,s,{fs:12.5,fill:M})).join('');return CUW.svg(W,y+2+q.length*17,b,D.ops.map(o=>o[0]+': '+o[1]+' answers, deterministic '+o[2]).join('; '))});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
