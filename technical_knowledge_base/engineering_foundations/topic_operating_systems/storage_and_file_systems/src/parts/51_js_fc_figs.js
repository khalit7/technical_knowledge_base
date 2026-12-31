// The figures of lesson 15, 2D: the course's shared drawings (OSW) and 40_js_fc_data.js (FCD, recorded runs and the world's small disk).
(function(){
  if(!window.OSW||!window.RD||!window.FCD)return;const $=id=>document.getElementById(id),T=OSW.text,D=FCD,P='var(--c1)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',N='var(--c2)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('fc-strip').innerHTML=OSW.strip({lesson:15});$('fc-place').textContent=OSW.place(15);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.2});
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o)),num=OSW.num;

  // ---- three epochs
  fig('fc-hero',W=>{let b='',y=1;const mx=D.ep[0][1];D.ep.forEach(([s,v],i)=>{b+=T(2,y+14,'epoch '+(i+1),{fs:14,w:700})+T(W-2,y+14,'received 10,240,000 bytes',{a:'end',fill:M});y+=21;b+=rect(2,y,W-4,30,'none',L,{rx:4,d:1})+(v?rect(2,y,(W-4)*v/mx,30,mix(N,50),N,{rx:4}):'')+mid(W/2,y+20,v?'the disk delivered '+num(v):'the disk delivered nothing',{w:700});y+=48;b+=T(2,y,'took '+s.toFixed(3)+' s',{});y+=20});
    return svg(W,y-10,b,D.ep.map((q,i)=>'Epoch '+(i+1)+': the disk delivered '+num(q[1])+' bytes, '+q[0]+' s').join('; '))});

  // ---- name, inode, block, byte on the small disk
  const B=D.small.disk['inode 7'].blocks;
  const SA=['Look the name up in the folder: ckpt leads to 7','Read inode 7: byte 10 is below 20, so it exists','10 / 8 = 1, remainder 2: block number 1 of the file is block 9','Place 2 in block 9: byte 9 × 8 + 2 = 74 of the disk'];
  const dA=i=>{const el=$('fc-dr-a'),W=RD.width(el),q=para(12,21,SA[i],W-24,{fs:13.5,w:600});let y=q.h+18,b=rect(1,1,W-2,q.h+12,mix(K,14),K)+q.b;const g=28,w=(W-g-2)/2,h=94;
    b+=T(1,y+14,'the folder',{fs:13,w:700})+T(w+g+1,y+14,'inode 7',{fs:13,w:700});y+=21;b+=rect(1,y,w,h,i===0?mix(K,16):'none',i===0?K:L,{sw:i===0?2.4:1.2})+rect(w+g+1,y,w,h,i>0&&i<3?mix(K,16):'none',i>0&&i<3?K:L,{sw:i>0&&i<3?2.4:1.2});
    b+=T(12,y+20,'name',{fill:M})+T(w-9,y+20,'inode',{a:'end',fill:M})+line(8,y+28,w-6,y+28,L)+T(12,y+49,'ckpt',{fs:14,w:700})+T(w-9,y+49,'7',{a:'end',fs:14,w:700})+arr(w+3,y+45,w+g-1,y+45,i>=0?K:L);
    const x=w+g+11;b+=T(x,y+20,'length: 20 bytes',{w:i===1?700:400});b+=T(x,y+40,'blocks, in order:',{fill:M});const c=(w-22)/3;B.forEach((v,k)=>{const on=i>=2&&k===1;b+=rect(x+k*c,y+48,c-5,24,on?'var(--hl)':mix(P,18),P,{rx:4,sw:on?2.6:1.1})+mid(x+k*c+(c-5)/2,y+65,v,{w:700,fs:13})+mid(x+k*c+(c-5)/2,y+86,'no. '+k,{fill:M,fs:11})});y+=h+26;
    b+=T(1,y,'the disk: sixteen blocks of 8 bytes',{fs:13,w:700});y+=8;const n=W<430?4:8,cw=(W-2)/n,ch=n===4?40:52;for(let k=0;k<16;k++){const X=1+(k%n)*cw,Y=y+Math.floor(k/n)*(ch+5),z=B.indexOf(k),on=z>=0&&i>=1,hot=k===9&&i>=2;b+=rect(X,Y,cw-5,ch,hot?'var(--hl)':on?mix(P,26):'none',on?P:L,{rx:4,sw:hot?2.8:1.2,d:!on})+T(X+7,Y+16,k,{w:700,fill:on?I:M});if(on)b+=T(X+cw-12,Y+16,'no. '+z,{a:'end',fs:11,fill:M});
      if(on){const u=(cw-19)/8,len=Math.min(8,20-z*8);for(let e=0;e<8;e++)b+=rect(X+7+e*u,Y+ch-17,u-1.5,10,e<len?(hot&&i===3&&e===2?R:mix(P,60)):'none',e<len?'none':L,{rx:1,c:hot&&i===3&&e===2?'rd-new':''})}}
    y+=(16/n)*(ch+5);el.innerHTML=svg(W,y+20,b+T(1,y+13,i===3?'red: byte 10 of the file, byte 74 of the disk':i>0?'blue: the blocks of ckpt; the last is half empty':'which blocks belong to ckpt? the inode knows',{fill:M}),SA[i])};
  const aA=RD.anim({card:'fc-fig-a',ctl:'fc-ctl-a',n:4,ms:5400,label:'Step from the name to the byte',list:'fc-sx-a',draw:dA});

  // ---- the four moments of a log
  fig('fc-links',W=>{const lw=W*.44,x2=W*.62,rw=W-x2-1;let b='',y=1;
    [['1  the job writes its log',1,1],['2  a second name: ln train.log keep.log',2,1],['3  rm of both names, the job still runs',0,1],['4  the job ends',0,0]].forEach(([t,n,d])=>{b+=T(1,y+14,t,{fs:13.5,w:700});y+=22;const alive=n+d>0;const items=[];if(n>0)items.push(['name train.log',K]);if(n>1)items.push(['name keep.log',K]);if(d)items.push(['descriptor 3',P]);if(!items.length)items.push(['nothing',L]);const h=Math.max(items.length*29-5,46);
      items.forEach(([s,c],i)=>{const Y=y+i*29+(h-(items.length*29-5))/2;b+=rect(1,Y,lw,24,c===L?'none':mix(c,20),c,{rx:4,d:c===L})+T(9,Y+16.5,s,{w:600,fill:c===L?M:I});if(c!==L)b+=arr(lw+4,Y+12,x2-3,y+h/2,c,2)});
      b+=rect(x2,y+(h-46)/2,rw,46,alive?mix(G,18):'none',alive?G:L,{d:!alive,sw:1.6})+mid(x2+rw/2,y+h/2-3,alive?'inode, 70 MB':'free again',{w:700})+mid(x2+rw/2,y+h/2+14,alive?'names: '+n:'70 MB back',{fill:M});y+=h+16});
    return svg(W,y-6,b,'One name and one descriptor lead to the inode; then two names; after rm of both names the descriptor still leads to it and the 70 MB stay taken; when the job ends nothing leads to it and the space is free')});

  // ---- five pages, room for five and four
  const lru=n=>{let c=[],o=[];for(let k=0;k<10;k++){const p=k%5,h=c.includes(p);c=c.filter(x=>x!==p);if(!h&&c.length===n)c.shift();c.push(p);o.push({p:p,h:h,c:c.slice().sort()})}return o};window.FC_LRU=lru;
  fig('fc-room',W=>{let b='',y=1;[5,4].forEach(n=>{const o=lru(n),m=o.filter((x,i)=>i>4&&!x.h).length,w=(W-2)/10,c=20;b+=T(1,y+14,'room for '+(n===5?'five':'four'),{fs:14,w:700})+T(W-1,y+14,'from the disk: 5, then '+m,{a:'end',w:700,fill:m?R:G});y+=24;b+=mid(w*2.5,y+11,'epoch 1',{fill:M})+mid(w*7.5,y+11,'epoch 2',{fill:M});y+=17;
      o.forEach((s,k)=>{const x=1+k*w+(k>4?3:0),q=w-6;b+=mid(x+q/2,y+14,s.p,{fs:15,w:700});for(let r=0;r<n;r++){const v=s.c[r];b+=rect(x,y+22+r*(c+3),q,c,v===undefined?'none':v===s.p?mix(s.h?G:N,42):mix(K,14),v===undefined?L:v===s.p?(s.h?G:N):K,{rx:3,d:v===undefined,sw:v===s.p?1.8:1});if(v!==undefined)b+=mid(x+q/2,y+36.5+r*(c+3),v,{})}b+=mid(x+q/2,y+38+n*(c+3),s.h?'hit':'miss',{fs:W<360?11:12,w:700,fill:s.h?G:R})});y+=38+n*(c+3)+22});
    return svg(W,y-10,b,'Room for five pages: five misses in epoch 1, five hits in epoch 2. Room for four: five misses in each epoch')});
  fig('fc-roomreal',W=>{let b='',y=1;const x0=96,X=v=>v*(W-x0-48);D.room.forEach(([l,o,s])=>{b+=T(1,y+22,l+' MB',{fs:13,w:700});[['in order',o,N],['random',s,P]].forEach(([n,v,c],i)=>{const Y=y+i*17;b+=T(x0-6,Y+12,W<300?'':n,{a:'end',fs:11,fill:M})+rect(x0,Y,Math.max(2,X(v)),14,mix(c,52),c,{rx:2})+T(x0+X(v)+7,Y+12,Math.round(v*100)+'%',{w:600})});y+=46});
    return svg(W,y-8,b,D.room.map(q=>'limit '+q[0]+' MB: in order '+Math.round(q[1]*100)+' percent, random '+Math.round(q[2]*100)+' percent').join('; '))});

  // ---- read-ahead
  const dB=i=>{const el=$('fc-dr-b'),W=RD.width(el),w=D.win[i],n=W<420?12:16,c=(W-2)/n,ch=Math.min(34,c),q=para(12,21,'The program reads page '+w[0]+(i===0?' and sleeps':'')+'. The kernel orders '+(w[2]-w[1]+1)+' pages: '+w[1]+' to '+w[2],W-24,{fs:13.5,w:600});let b=rect(1,1,W-2,q.h+12,mix(K,14),K)+q.b,y=q.h+24;
    for(let p=0;p<92;p++){const x=1+(p%n)*c,Y=y+Math.floor(p/n)*(ch+3),nw=p>=w[1]&&p<=w[2],old=p<w[1],at=p===w[0];b+=rect(x+1,Y,c-3,ch,nw?mix(N,46):old?mix(K,24):'none',at?I:nw?N:old?K:L,{rx:3,sw:at?3:1,d:!nw&&!old&&!at,c:nw?'rd-new':''})+mid(x+c/2-.5,Y+ch/2+4,p,{fs:11,w:at?700:400,fill:nw||old||at?I:M})}
    y+=Math.ceil(92/n)*(ch+3)+16;b+=T(1,y,'requests so far: '+(i+1),{fs:13.5,w:700})+T(W-1,y,'pages ordered: '+(w[2]+1),{a:'end',fs:13.5,w:700});el.innerHTML=svg(W,y+8,b,'Request '+(i+1)+', made when the program reads page '+w[0]+': pages '+w[1]+' to '+w[2])};
  const aB=RD.anim({card:'fc-fig-b',ctl:'fc-ctl-b',n:5,ms:4800,label:'Request',list:'fc-sx-b',draw:dB});

  // ---- the way of a write
  fig('fc-way',W=>{const w=(W-2-2*8)/3;let b='',y=1;const col=(k,t)=>mid(1+k*(w+8)+w/2,y+13,t,{fs:13,w:700});b+=col(0,'program')+col(1,'page cache')+col(2,'disk');y+=22;[['at the start',1,0,0],['after 0.002 s: write says "done"',1,1,0],['after '+D.late+' s',1,1,1]].forEach(([t,...v],i)=>{b+=T(1,y+13,t,{fs:12.5,w:600});y+=20;v.forEach((q,k)=>{const x=1+k*(w+8),c=[P,i===1?R:K,G][k];b+=rect(x,y,w,30,q?mix(c,28):'none',q?c:L,{rx:4,d:!q})+(q?mid(x+w/2,y+20,k===1?(i===1?'dirty':W<330?'clean':'clean copy'):'10.24 MB',{w:600}):'')});y+=44});
    return svg(W,y-8,b,'At the start only the program has the 10.24 MB; after 0.002 s the page cache has them too, dirty; after '+D.late+' s the disk has them')});
  fig('fc-pieces',W=>{const h1=110,h2=110,x0=34,w=(W-x0-2)/40,mx=13,Y1=v=>18+h1-v/mx*h1,top=18+h1+44,Y2=v=>top+h2-v/200*h2;let b=T(1,11,'seconds for each piece',{w:600});[0,5,10].forEach(v=>b+=line(x0,Y1(v),W,Y1(v),L)+T(x0-6,Y1(v)+4,v,{a:'end',fs:11,fill:M}));
    D.pieces.forEach(([s],i)=>{b+=rect(x0+i*w,Y1(s)-(s<.05?1.5:0),w-1.5,Math.max(1.5,s/mx*h1),s>.02?N:G,'none',{rx:1})});b+=T(x0+18*w+3,Y1(12.3)+10,'piece 18: 12.3 s',{w:600});
    b+=T(1,top-10,'MB waiting in memory',{w:600});[0,50,100,150].forEach(v=>b+=line(x0,Y2(v),W,Y2(v),L)+T(x0-6,Y2(v)+4,v,{a:'end',fs:11,fill:M}));D.pieces.forEach(([s,m],i)=>{b+=rect(x0+i*w,Y2(m),w-1.5,Y2(0)-Y2(m),mix(K,50),'none',{rx:1})});
    [[85.3,'10%: 85'],[128,'15%: 128'],[170.8,'20%: 171']].forEach(([v,t])=>b+=line(x0,Y2(v),W,Y2(v),R,1.5,1)+'<g class="hl">'+T(x0+4,Y2(v)-4,t,{fs:11.5,w:700,fill:R})+'</g>');
    [1,10,20,30,40].forEach(n=>b+=mid(x0+(n-.5)*w,top+h2+15,n,{fs:11,fill:M}));b+=T(1,top+h2+31,'piece number',{fill:M});return svg(W,top+h2+36,b,'In this run pieces 1 to 12 take 1 or 2 ms each. From piece 13 on, when 130 MB wait in memory, pauses begin; piece 18 takes 12.3 s')});

  // ---- small files against shards
  fig('fc-files',W=>{const F=D.files,Q=[['system calls',F.calls,num],['requests to the disk',F.req,num],['space on the disk',F.space,v=>(v/1e6).toFixed(1)+' MB'],['time on the practice disk',F.time,v=>v.toFixed(1)+' s']];let b='',y=1;Q.forEach(([t,v,f])=>{b+=T(1,y+13,t,{fs:13.5,w:700});y+=20;const mx=Math.max(...v);v.forEach((q,i)=>{const c=i?N:P;b+=rect(1,y,Math.max(2,(W-92)*q/mx),20,mix(c,50),c,{rx:3})+T(Math.max(2,(W-92)*q/mx)+8,y+15,f(q),{w:600,fs:13});y+=24});y+=14});
    return svg(W,y-10,b,Q.map(q=>q[0]+': ten shards '+q[2](q[1][0])+', 10,000 files '+q[2](q[1][1])).join('; '))});

  // ---- two ways
  fig('fc-two',W=>{const g=16,w=(W-g-2)/2,hh=52,gp=44;let b='';[0,1].forEach(k=>{const x=1+k*(w+g),c=x+w/2;b+=mid(c,14,k?'with O_DIRECT':'an ordinary read',{fs:14,w:700});let y=26;b+=rect(x,y,w,hh,mix(P,20),P)+mid(c,y+22,'the program',{w:700})+mid(c,y+39,'its own memory',{fill:M});const yc=y+hh+gp;b+=rect(x,yc,w,hh,k?'none':mix(K,20),k?L:K,{d:k})+mid(c,yc+22,'page cache',{w:700,fill:k?M:I})+mid(c,yc+39,k?'not used':'a copy stays',{fill:M});const yd=yc+hh+gp;b+=rect(x,yd,w,hh,mix(N,20),N)+mid(c,yd+31,'the disk',{w:700});
      if(k){b+=arr(x+10,yd-2,x+10,y+hh+3,P,2.6)}else b+=arr(c-w*.2,yd-2,c-w*.2,yc+hh+3,K,2.6)+arr(c-w*.2,yc-2,c-w*.2,y+hh+3,K,2.6)+T(c-w*.2+9,yd-17,'fetch',{})+T(c-w*.2+9,yc-17,'copy',{});if(k)b+=T(x+20,yc-17,'one move',{})});
    return svg(W,26+3*hh+2*gp+2,b,'An ordinary read: from the disk into the page cache, where a copy stays, then copied to the program. With O_DIRECT: from the disk straight to the program')});

  // ---- one on its way against 32
  fig('fc-queue',W=>{const a=D.fio['randread 4k depth 1'],d=D.fio['randread 4k depth 32'],X=t=>t/160*(W-2),g=2;let b=T(1,14,'one at a time',{fs:14,w:700}),y=22;for(let t=0;t<160;t+=a[2])b+=rect(1+X(t),y,Math.min(X(a[2]),W-1-X(t))-g,9,mix(N,60),N,{rx:2,sw:.8});y+=22;b+=T(1,y+13,'32 at a time',{fs:14,w:700});y+=20;for(let r=0;r<32;r++){const off=(r*17%32)/32*d[2];for(let t=off-d[2];t<160;t+=d[2]){const s=Math.max(0,t),e=Math.min(160,t+d[2]);if(e-s>2)b+=rect(1+X(s),y+r*5.6,X(e-s)-g,4,mix(P,60),P,{rx:1,sw:.5})}}
    y+=32*5.6+14;[0,50,100,150].forEach(t=>b+=T(1+X(t),y,t,{fs:11,fill:M,a:t?'middle':'start'}));b+=T(1,y+16,'microseconds',{fill:M});y+=40;[['one at a time',a[0],N],['32 at a time',d[0],P]].forEach(([t,v,c])=>{b+=T(1,y+12,t,{fs:13})+T(W-1,y+12,num(v)+' requests a second',{a:'end',w:700,fs:13});y+=18;b+=rect(1,y,Math.max(2,(W-2)*v/d[0]),16,mix(c,55),c,{rx:3});y+=28});
    return svg(W,y-6,b,'One request at a time: '+num(a[0])+' a second. 32 at a time: '+num(d[0])+' a second')});

  // ---- the calculator
  const DK=[['the spinning disk',75,105e6],['the rented disk',3000,131e6],['this PC\'s drive',D.fio['randread 4k depth 32'][0],D.fio['read 1m depth 8'][1]*1e6],['the practice disk',1000,1e7]];let dk=1,ly=0;
  const sig=v=>v>=1e4?Number(v.toPrecision(3)).toLocaleString('en-US'):v>=100?String(Math.round(v)):v>=1?String(r1(v)):v>=.001?v.toFixed(3):'under 0.001',byt=v=>v>=1e12?r1(v/1e12)+' TB':v>=1e9?r1(v/1e9)+' GB':v>=1e6?r1(v/1e6)+' MB':v>=1e3?r1(v/1e3)+' kB':Math.round(v)+' bytes',tim=s=>s>=7200?r1(s/3600)+' hours':s>=120?r1(s/60)+' minutes':sig(s)+' s',two=v=>Number(v.toPrecision(2));
  window.FC_CALC=(n,b,d,l)=>{const S=4096,k=131072,req=l===0?n*Math.ceil(b/k):l===1?Math.ceil(n*b/k):n*Math.ceil(b/k),by=l===1?n*b:n*Math.ceil(b/S)*S;return {req:req,by:by,tr:req/DK[d][1],tb:by/DK[d][2]}};
  const calc=()=>{const n=two(10**+$('fc-n').value),b=two(10**+$('fc-b').value),c=FC_CALC(n,b,dk,ly),q=c.tr>c.tb;$('fc-n-v').textContent=n.toLocaleString('en-US');$('fc-b-v').textContent=byt(b);const mx=Math.max(c.tr,c.tb),bar=(t,v,on)=>'<div style="margin:8px 0 0">'+t+': <b>'+tim(v)+'</b><div style="height:12px;border-radius:3px;margin-top:3px;min-width:2px;width:'+r1(100*v/mx)+'%;background:var('+(on?'--c2':'--c1')+')"></div></div>';
    $('fc-res').innerHTML=bar(sig(c.req)+' requests',c.tr,q)+bar(byt(c.by),c.tb,!q)+'<p class="say'+(q?' bad':'')+'">At least <b>'+tim(mx)+'</b> on '+DK[dk][0]+'. '+(q?(ly===0?'The requests decide: shards read in order would help.':'The requests decide: reading in order would help.'):'The bytes decide: another layout would hardly help; a faster disk, smaller samples or the page cache would.')+'</p>'};
  if($('fc-calcbox')){['fc-n','fc-b'].forEach(i=>$(i).addEventListener('input',calc));RD.seg($('fc-d'),m=>{dk=+m;calc()});RD.seg($('fc-l'),m=>{ly=+m;calc()});calc()}

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
