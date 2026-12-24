// The figures of lesson 14, 2D, with the course's shared drawings (PTW). Recorded data (filled in by lesson14/build_data.py); the numbers written here are checked by lesson14/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',r1=x=>Math.round(x*10)/10;
  $('mp-strip').innerHTML=PTW.strip({lesson:14});$('mp-place').textContent=PTW.place(14);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?8:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(a,b,c,d,s,w,da)=>'<line x1="'+r1(a)+'" y1="'+r1(b)+'" x2="'+r1(c)+'" y2="'+r1(d)+'" stroke="'+(s||'var(--dim)')+'" stroke-width="'+(w||1)+'"'+(da?' stroke-dasharray="5 4"':'')+'/>';
  const dot=(x,y,c,r)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+(r||5)+'" fill="'+c+'"/>';
  const path=(p,c,w,d)=>'<path d="M'+p.map(q=>r1(q[0])+' '+r1(q[1])).join('L')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};
  // axes: x from 0 to xm, y from 0 to ym; returns the two scales and the grid
  const axes=(W,H,xm,xs,ym,ys,yf,yl,xl)=>{const L=40,x=v=>L+v/xm*(W-L-14),y=v=>24+(ym-v)/ym*(H-70);return {x,y,b:ys.map(v=>line(L,y(v),W-8,y(v),'var(--line)')+T(L-7,y(v)+4,yf(v),{fs:12,a:'end',fill:M})).join('')+xs.map(v=>T(x(v),H-28,v,{fs:12,a:'middle',fill:M})).join('')+T(2,11,yl,{fs:12,fill:M})+T(x(xm/2),H-6,xl,{fs:12.5,a:'middle',fill:M})}};

  // opening: the two runs
  const C=@@FIG curves@@;
  fig('mp-f-curves',W=>{const H=270,a=axes(W,H,300,[0,100,200,300],6,[0,2,4,6],v=>v,'loss','step'),pt=v=>v.map((q,i)=>[a.x(i*5+2.5),a.y(q)]);
    return RD.svg(W,H,a.b+path(pt(C.bfloat16),B,2.4)+path(pt(C.float16),O,2.4)+'<g class="hl">'+T(a.x(296),a.y(2.95)-12,'float16',{fs:13.5,a:'end',w:700,fill:O})+T(a.x(296),a.y(.2)-12,'bfloat16',{fs:13.5,a:'end',w:700,fill:B})+'</g>','Loss over 300 steps: both runs fall to 2.95 and rest there until about step 50; bfloat16 then falls to 0.2, float16 reaches 2.69 and climbs back')});

  // section 1: how the 16 bits are divided
  fig('mp-f-split',W=>{const L=2,g=2,bw=Math.floor((W-2*L-15*g)/16),bh=Math.min(30,bw),R=[['bfloat16',8,'1 to 2 in 128 gaps'],['float16',5,'1 to 2 in 1,024 gaps']];let b='';
    R.forEach(([n,e,t],k)=>{const y=24+k*88,x=i=>L+i*(bw+g);b+=T(L,y-9,n,{fs:13.5,w:700})+T(x(15)+bw,y-9,t,{fs:12.5,a:'end',fill:M});for(let i=0;i<16;i++){const c=i===0?M:i<=e?G:'var(--c4)';b+=rect(x(i),y,bw,bh,mix(c,45),c,{rx:3})}
      b+=T(x(0)+bw/2,y+bh+17,'±',{fs:13,a:'middle',fill:M})+T((x(1)+x(e)+bw)/2,y+bh+17,e+' bits: size',{fs:12.5,a:'middle',w:700,fill:G})+T((x(e+1)+x(15)+bw)/2,y+bh+17,(15-e)+' bits: digits',{fs:12.5,a:'middle',w:700,fill:'var(--c4)'})});
    return RD.svg(W,24+88+bh+24,b,'bfloat16: 1 bit for the sign, 8 for the size, 7 for the digits. float16: 1, 5 and 10')});
  // section 1: the range (powers of ten) and the numbers after 1
  fig('mp-f-range',W=>{const L=8,x=v=>L+(v+50)/92*(W-2*L),R=[['float32',-44.85,38.53,M],['bfloat16',-40.04,38.53,B],['float16',-7.22,4.82,O]],y=k=>54+k*46;let b='';
    [[-7.62,'24 billionths','end'],[4.85,'70,000','start']].forEach(([v,t,an])=>{b+=line(x(v),24,x(v),y(2)+24,I,1.2,1)+T(x(v)+(an==='end'?6:-6),16,t,{fs:12.5,a:an,w:600})});
    R.forEach(([n,lo,hi,c],k)=>{b+=T(L,y(k)-6,n,{fs:13.5,w:700,fill:c===M?I:c})+rect(x(lo),y(k),x(hi)-x(lo),14,mix(c,45),c,{rx:4});[-7.62,4.85].forEach(v=>{b+=v>lo&&v<hi?dot(x(v),y(k)+7,I,4.5):'<circle cx="'+r1(x(v))+'" cy="'+(y(k)+7)+'" r="4.5" fill="var(--card)" stroke="'+I+'" stroke-width="1.6"/>'})});
    const y0=y(2)+30;b+=line(L,y0,W-L,y0);[-40,-20,0,20,40].forEach(v=>{const X=x(v);b+=line(X,y0,X,y0+5)+'<text x="'+r1(X)+'" y="'+(y0+20)+'" font-size="12.5" text-anchor="middle" fill="'+M+'">'+(v?'10<tspan font-size="11" dy="-5">'+(v<0?'−':'')+Math.abs(v)+'</tspan>':'1')+'</text>'});[-50,-30,-10,10,30].forEach(v=>{b+=line(x(v),y0,x(v),y0+4)});
    return RD.svg(W,y0+46,b+T(L,y0+41,'full dot: the type holds it; empty: 0 or inf',{fs:12.5,fill:M}),'Range of three types: float32 from 10 to the minus 45 to 10 to the 38, bfloat16 from minus 40 to 38, float16 only from 60 billionths to 65,504')});
  fig('mp-f-steps',W=>{const L=14,x=v=>L+(v-1)/.015625*(W-2*L-6),y=k=>38+k*50;let b='';
    [['float32',0,M],['bfloat16',2,B],['float16',16,O]].forEach(([n,c,col],k)=>{b+=T(L,y(k)-14,n+(c?': '+c+' gaps':''),{fs:13.5,w:700,fill:col===M?I:col});if(!c)b+=rect(x(1),y(k)-8,x(1.015625)-x(1),16,mix(M,55),M,{rx:2});else{b+=line(x(1),y(k),x(1.015625),y(k),'var(--line)',2);for(let i=0;i<=c;i++)b+=line(x(1+.015625*i/c),y(k)-8,x(1+.015625*i/c),y(k)+8,col,2.4)}});
    const y0=y(2)+30;[[1,'1','start'],[1.0078125,'1.0078','middle'],[1.015625,'1.0156','end']].forEach(([v,t,a])=>{b+=T(x(v),y0,t,{fs:12.5,a,fill:M})});return RD.svg(W,y0+6,b,'Between 1 and 1.0156 bfloat16 has 2 gaps, float16 has 16, float32 has 131,072')});

  // section 2: one slope against the numbers of float16, in billionths
  fig('mp-f-round',W=>{const L=16,R=W-26,s=(R-L)/180,x=v=>L+v*s,y=66;let b=T(2,14,'without a factor',{fs:13.5,w:700});
    b+=rect(x(0),y-9,30*s,18,mix(O,25),'none',{rx:0})+line(L,y,R,y,M,1.4);[0,60,120,180].forEach(v=>{b+=line(x(v),y-9,x(v),y+9,I,2.4)+T(x(v),y+27,v,{fs:13,a:'middle',w:600})});
    b+=dot(x(24),y,O,6)+T(x(24)+10,y-26,'24, our slope',{fs:13,w:700,fill:O})+line(x(24),y-6,x(24)+8,y-22,O,1.4)+PTW.arrow(x(24)-8,y-15,x(0)+3,y-15,{c:O,w:2.2})+line(x(30),y-13,x(30),y+13,M,1.2,1)+T(x(30),y+43,'30, the middle',{fs:12.5,a:'middle',fill:M});
    const y2=y+116,lo=24438,x2=v=>L+(v-lo)*(R-L)/238.4;b+=T(2,y2-50,'times 1,024',{fs:13.5,w:700})+line(L,y2,R,y2,M,1.4);[24438,24497.6,24557.1,24616.7,24676.4].forEach((v,i)=>{b+=line(x2(v),y2-9,x2(v),y2+9,I,2.4);if(i%2===0)b+=T(x2(v),y2+27,PTW.num(Math.round(v)),{fs:13,a:i?i===4?'end':'middle':'start',w:600})});
    b+=dot(x2(24576),y2,B,6)+PTW.arrow(x2(24576)-7,y2-15,x2(24557)+0,y2-15,{c:B,w:2})+T(x2(24576)+12,y2-20,'24,576',{fs:13,w:700,fill:B})+T(W/2,y2+48,'all numbers in billionths',{fs:12.5,a:'middle',fill:M});
    return RD.svg(W,y2+54,b,'24 billionths lies between 0 and 60 and falls to 0; times 1,024 it is 24,576 and falls to its neighbour 24,557')});
  // section 2: a sum that loses its small pieces
  fig('mp-f-sum',W=>{const n=W<430,L=n?66:92,s=(W-L-8)/130,x=v=>L+(v+66)*s,h=24;let b=line(x(0),22,x(0),170,I,1.4)+T(x(0),14,'0',{fs:12.5,a:'middle',w:600});
    [['right',1,-60,34],['float16',0,60,108]].forEach(([t,all,sum,y],k)=>{b+=T(2,y+16,t,{fs:13.5,w:700,fill:k?O:B})+rect(x(0),y,60*s,h,mix(B,40),B,{rx:2})+T(x(30),y+17,'+60',{fs:13,a:'middle',w:600});
      for(let i=0;i<10;i++)b+=all?rect(x(-12*(i%5+1)),y+(i>4?h+3:0)-0,12*s-1.5,h,mix(O,40),O,{rx:2}):rect(x(-12*(i%5+1)),y+(i>4?h+3:0),12*s-1.5,h,'none',M,{rx:2,d:1});
      b+=T(x(33),y+h+20,'sum: '+(sum>0?'+':'−')+'60',{fs:14,a:'middle',w:700,fill:k?O:B})});
    return RD.svg(W,170,b,'Right: one piece of +60 and ten of -12 give -60. In float16 the ten small pieces are 0, and the sum is +60')});
  const S=@@FIG share@@;
  fig('mp-f-share',W=>{const H=240,a=axes(W,H,300,[0,100,200,300],1,[0,.25,.5,.75,1],v=>100*v+'%','share of all slopes','step');
    return RD.svg(W,H,a.b+path(S.map(q=>[a.x(q[0]),a.y(q[1])]),O,2.4)+path(S.map(q=>[a.x(q[0]),a.y(q[2])]),B,2.4)+S.map(q=>dot(a.x(q[0]),a.y(q[1]),O,4)+dot(a.x(q[0]),a.y(q[2]),B,3.5)).join('')+'<g class="hl">'+T(a.x(150),a.y(.72)-14,'float16',{fs:13.5,a:'end',w:700,fill:O})+T(a.x(150),a.y(.03)-10,'float16, loss × 1,024',{fs:13.5,a:'middle',w:700,fill:B})+'</g>','Share of lost slopes in float16: 0 at the start, 23% after 10 steps, 99% at the end; with the factor at most 3%')});

  // section 3
  const K=@@FIG stuck@@;
  fig('mp-f-stuck',W=>{const H=250,a=axes(W,H,1000,[0,250,500,750,1000],2.5,[0,.5,1,1.5,2,2.5],v=>v,'largest score','step'),pt=v=>[[a.x(0),a.y(0)]].concat(v.map((q,i)=>[a.x(20*(i+1)),a.y(q)]));
    return RD.svg(W,H,a.b+path(pt(K[0]),B,2.4)+path(pt(K[1]),O,2.8)+'<g class="hl">'+T(a.x(600),a.y(1.66)-12,'float32',{fs:13.5,a:'end',w:700,fill:B})+T(a.x(990),a.y(1)+20,'bfloat16: 1.0000',{fs:13.5,a:'end',w:700,fill:O})+'</g>','Largest score over 1,000 steps: in float32 it climbs to 2.42, in bfloat16 it stops at 1')});
  fig('mp-f-add',W=>{const L=30,x=v=>L+(v-.99609375)/.01171875*(W-2*L-8),y=70;let b=rect(x(1),y-9,x(1.00390625)-x(1),18,mix(O,25),'none',{rx:0})+line(L-10,y,W-10,y,M,1.4);
    [[.99609375,'0.9961'],[1,'1'],[1.0078125,'1.0078']].forEach(([v,t])=>{b+=line(x(v),y-10,x(v),y+10,I,2.6)+T(x(v),y+29,t,{fs:13,a:'middle',w:600})});
    b+=line(x(1.00390625),y-15,x(1.00390625),y+15,M,1.2,1)+T(x(1.00390625)+4,y+45,'1.0039, halfway',{fs:12.5,a:'middle',fill:M})+PTW.arrow(x(1)+3,y-18,x(1.003),y-18,{c:B,w:2.2})+T(x(1.0015),y-28,'+ 0.003',{fs:13,a:'middle',w:700,fill:B})+dot(x(1.003),y,O,6)+PTW.arrow(x(1.003)-8,y,x(1)+4,y,{c:O,w:2.2})+T(x(1.0045),y-44,'rounded back to 1',{fs:13,w:700,fill:O});
    return RD.svg(W,y+52,b,'1 plus 0.003 is 1.003, left of the halfway mark 1.0039, and is rounded back to 1')});

  // section 4: the block. The main road on the left (32), the side trips on the right (16); step 0 to 6
  const drA=$('mp-dr-a'),RW=[['layer norm',32,1],['linear',16,2],['attention, linear',16,3],['+',32,4],['layer norm',32,5],['linear, GELU, linear',16,5],['+',32,6]];
  const colr=b=>b===32?B:O;
  const stepA=i=>{const W=Math.min(620,RD.width(drA)),n=W<430,xm=n?34:56,bx=n?84:130,bw=W-bx-(n?34:56),h=34,gap=22,y0=44,y=k=>y0+k*(h+gap)+(k>3?12:0);let b='',on=k=>RW[k][2]===i,seen=k=>RW[k][2]<=i;
    const end=y(6)+h+34;b+=line(xm,24,xm,i?(i<4?y(3):i<6?y(6):end-10):34,B,i?3.4:3.4)+line(xm,24,xm,end-10,B,1,1)+T(xm+10,20,'h comes in: 32',{fs:13.5,w:i===0?700:500,fill:B});
    RW.forEach(([t,bits,s],k)=>{const c=colr(bits),plus=t==='+';
      if(plus){const X=bx+bw/2;b+=line(X,y(k-1)+h,X,y(k)+h/2,seen(k)?O:'var(--dim)',seen(k)?2.4:1.2)+(seen(k)?PTW.arrow(X,y(k)+h/2,xm+18,y(k)+h/2,{c:O,w:2.4}):line(X,y(k)+h/2,xm+18,y(k)+h/2))+T((X+xm)/2+10,y(k)+h/2-7,'16',{fs:13,a:'middle',w:700,fill:seen(k)?O:M});
        b+='<circle cx="'+xm+'" cy="'+(y(k)+h/2)+'" r="15" fill="'+(on(k)?mix(B,35):'var(--card)')+'" stroke="'+(seen(k)?B:'var(--dim)')+'" stroke-width="'+(on(k)?2.6:1.4)+'"/>'+T(xm,y(k)+h/2+6,'+',{fs:19,a:'middle',w:700});if(on(k))b+=T(xm+22,y(k)+h/2+22,'32 + 16 gives 32',{fs:13,w:700,fill:B});return}
      if(t==='layer norm')b+=seen(k)?PTW.arrow(xm,y(k)+h/2,bx-4,y(k)+h/2,{c:B,w:2.4}):line(xm,y(k)+h/2,bx-4,y(k)+h/2);
      if(k%4===1||k===2)b+=line(bx+bw/2,y(k-1)+h,bx+bw/2,y(k),seen(k)?colr(RW[k-1][1]):'var(--dim)',seen(k)?2.4:1.2)+(k!==2?T(bx+bw/2+8,y(k)-6,'converted to 16',{fs:12.5,fill:seen(k)?O:M,w:seen(k)?700:400}):'');
      b+='<g class="'+(on(k)?'rd-new':'')+'">'+rect(bx,y(k),bw,h,seen(k)?mix(c,on(k)?36:16):'var(--card)',seen(k)?c:'var(--dim)',{sw:on(k)?2.6:1.2})+T(bx+12,y(k)+22,t,{fs:n?13:14.5,w:on(k)?700:500})+T(bx+bw-12,y(k)+22,bits+(n?'':' bits'),{fs:n?13:14.5,a:'end',w:700,fill:seen(k)?c:M})+'</g>'});
    b+=PTW.arrow(xm,end-20,xm,end-6,{c:i===6?B:'var(--dim)',w:2.4})+T(xm+12,end-6,'h goes on: 32',{fs:13.5,w:i===6?700:500,fill:B});
    drA.innerHTML=RD.svg(W,end+2,b,'One block of the GPT: layer norm in 32 bits, linear and attention in 16, the sum in 32; then layer norm in 32, linear, GELU and linear in 16, the sum in 32. Step '+(i+1)+' of 7')};
  const A=RD.anim({card:'mp-fig-a',ctl:'mp-ctl-a',n:7,ms:4600,label:'Step through the block',list:'mp-sx-a',draw:stepA});

  // section 5: one slope through the step; the value with the scaler, the value without
  const SB=[['the loss','',32,'','scale: 65,536'],['loss × 65,536','0.0016',32,'24 billionths','every slope will be 65,536 times as large'],['backward, in float16','0.0016',16,'0','without a scaler it is lost here'],['in .grad','0.0016',32,'0','still 65,536 times too large'],['divided by 65,536','24 billionths',32,'0','no inf, no nan: noted'],['update','it moves',32,'reads 0','with an inf anywhere: no update at all'],['next scale','65,536, or half',32,'','after 2,000 good steps: doubled']];
  const drB=$('mp-dr-b');
  const stepB=i=>{const W=Math.min(620,RD.width(drB)),n=W<430,h=40,g=11,y=k=>30+k*(h+g),c1=n?118:176,bw=(W-c1-10)*(n?.56:.6),x2=c1+bw+8,b2=W-x2-2;let b=T(c1+bw/2,16,'with the scaler',{fs:13,a:'middle',w:700})+T(x2+b2/2,16,'without',{fs:13,a:'middle',w:700,fill:M});
    SB.forEach(([t,v,bits,o],k)=>{const on=k===i,seen=k<=i,c=colr(bits);b+=PTW.wrap(t,c1-10,13).map((q,j,a)=>T(2,y(k)+h/2+5+(j-(a.length-1)/2)*15,q,{fs:13,w:on?700:500,fill:seen?I:M})).join('');
      if(k===0){b+=rect(c1,y(k),bw,h,seen?mix(c,on?34:14):'var(--card)',seen?c:'var(--dim)',{sw:on?2.6:1.2})+T(c1+bw/2,y(k)+25,'scale 65,536',{fs:13.5,a:'middle',w:on?700:500});return}
      b+='<g class="'+(on?'rd-new':'')+'">'+rect(c1,y(k),bw,h,seen?mix(c,on?34:14):'var(--card)',seen?c:'var(--dim)',{sw:on?2.6:1.2})+(seen?T(c1+bw/2,y(k)+25,v,{fs:n?12.5:14,a:'middle',w:on?700:500}):'')+(o?rect(x2,y(k),b2,h,'none',seen?M:'var(--line)',{d:1})+(seen?T(x2+b2/2,y(k)+25,o,{fs:n?12:13.5,a:'middle',fill:o==='0'?O:M,w:o==='0'?700:500}):''):'')+'</g>'});
    const yb=y(7)+4;b+=T(W/2,yb+12,SB[i][4],{fs:13.5,a:'middle',w:600});drB.innerHTML=RD.svg(W,yb+20,b,SB[i][0]+': '+(SB[i][1]||'scale 65,536')+'; '+SB[i][4]+(SB[i][3]?'; without a scaler: '+SB[i][3]:''))};
  const Bm=RD.anim({card:'mp-fig-b',ctl:'mp-ctl-b',n:7,ms:4600,label:'Step of the scaler',list:'mp-sx-b',draw:stepB});

  // section 6: time as a share of float32
  const Q=@@FIG gain@@;
  fig('mp-f-gain',W=>{const nm=['float32','float32, TF32','bfloat16','float16, scaler'],cl=[M,G,B,O],L=112,x=v=>L+v/1.3*(W-L-10);let b='',y=0;
    [[256,'small GPT (256)'],[512,'512 numbers a place'],[1024,'1,024 numbers a place']].forEach(([w,t])=>{b+=T(2,y+15,t,{fs:13.5,w:700});y+=24;Q[w].forEach((v,k)=>{const s=v/Q[w][0];b+=T(2,y+15,nm[k],{fs:12.5})+rect(L,y+2,x(s)-L,17,mix(cl[k],50),cl[k],{rx:3})+'<g class="hl">'+T(x(s)-6,y+15.5,s.toFixed(2),{fs:12.5,a:'end',w:700})+'</g>';y+=23});y+=14});
    b+=line(x(1),18,x(1),y-10,I,1.2,1);return RD.svg(W,y,b,'Time of a step against float32: small GPT '+Q[256].map(v=>(v/Q[256][0]).toFixed(2)).join(', ')+'; 512: '+Q[512].map(v=>(v/Q[512][0]).toFixed(2)).join(', ')+'; 1,024: '+Q[1024].map(v=>(v/Q[1024][0]).toFixed(2)).join(', '))});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
