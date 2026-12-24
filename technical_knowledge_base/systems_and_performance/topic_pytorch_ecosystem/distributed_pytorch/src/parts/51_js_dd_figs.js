// The figures of lesson 18, 2D, with the course's shared drawings (PTW). Every number stands in lesson18/l18.json or is the hardware course's (checked by lesson18/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',C=['var(--c1)','var(--c2)'],G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('dd-strip').innerHTML=PTW.strip({lesson:18});$('dd-place').textContent=PTW.place(18);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||L)+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 4"':'')+'/>';
  const para=(s,x,y,W,o)=>PTW.wrap(s,W,(o&&o.fs)||13).map((t,k)=>T(x,y+k*17,t,Object.assign({fs:13},o))).join(''),rows=(s,W)=>PTW.wrap(s,W,13).length;
  const cell=(x,y,w,h,s,c,o)=>rect(x+1,y,w-2,h,mix(c,24),c,o)+T(x+w/2,y+h/2+5,s,{fs:14,a:'middle',w:600});
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};

  // section 1: one file, two processes
  fig('dd-f-proc',W=>{const w=(W-14)/2,fx=W/2-62;let b=rect(fx,2,124,34,'var(--soft)',L)+T(W/2,24,'hello.py',{fs:14,a:'middle',w:700});
    [0,1].forEach(r=>{const x=2+r*(w+10);b+=PTW.arrow(W/2+(r?24:-24),38,x+w/2,70,{c:I});b+=rect(x,74,w,122,'var(--card)',C[r],{sw:2})+T(x+10,94,'process, rank '+r,{fs:13,w:700});
      [['world_size','2'],['number at first','100'],['number + rank',100+r]].forEach(([k,v],i)=>{b+=T(x+10,120+i*24,k,{fs:12.5,fill:M})+T(x+w-10,120+i*24,v,{fs:14,a:'end',w:i===2?700:500})})});
    b+=T(2,216,'between them nothing is shared, unless both make a call',{fs:12.5,fill:M});return PTW.svg(W,224,b,'hello.py is started twice. Rank 0 holds the number 100, rank 1 holds 101, each in its own memory')});

  // section 2: one all-reduce
  const drA=$('dd-dr-a'),LA=[[1,2,3],[10,20,40]],SA=[11,22,43],stepA=i=>{const W=Math.min(620,RD.width(drA)),c=Math.min(52,(W/2-24)/3),x1=W-3*c-2;let b='';
    [0,1].forEach(r=>{const y=26+r*118,at=i>r,done=i===3;b+=T(2,y-8,'rank '+r,{fs:13,w:700});LA[r].forEach((v,k)=>{b+=rect(3+k*c,y,c-2,32,done?'var(--card)':mix(C[r],24),done?L:C[r])+T(2+(k+.5)*c,y+21,v,{fs:14,a:'middle',w:600,fill:done?M:I})});
      b+='<g class="'+(i===r+1?'rd-new':'')+'">'+T(3,y+52,i===0?'has its own list':i===1?(r===0?'in the call, waits':'still on its way'):i===2?'in the call':'has the sum, goes on',{fs:12.5,fill:i===1&&r===0?'var(--c5)':M,w:i===1&&r===0?700:400})+'</g>';
      if(i===2)b+='<g class="rd-new">'+PTW.arrow(3*c+10,y+16,x1-8,r?118:86,{c:C[r],w:1.8})+'</g>';
      if(done)b+='<g class="rd-new">'+SA.map((v,k)=>cell(x1+k*c,y,c,32,v,G)).join('')+PTW.arrow(3*c+10,y+16,x1-8,y+16,{c:G,w:1.8})+'</g>'});
    if(i===2){b+='<g class="rd-new">'+T(x1,78,'the sum',{fs:12.5,fill:M})+SA.map((v,k)=>cell(x1+k*c,86,c,32,v,G)).join('')+'</g>'}
    const t=['Each rank has its own list.','Rank 0 is in the call. One rank alone gets no sum.','Both are there: 1 + 10, 2 + 20, 3 + 40.','The sum stands on both, over the old list.'][i];
    drA.innerHTML=PTW.svg(W,250,b+para(t,2,226,W-8,{fill:M}),'step '+(i+1)+': '+t)};
  const A=RD.anim({card:'dd-fig-a',ctl:'dd-ctl-a',n:4,ms:4200,label:'Step of one all-reduce',list:'dd-sx-a',draw:stepA});

  // section 3: slopes of row 'e'
  fig('dd-f-mean',W=>{const g=[['rank 0 alone',[-.2,.05,.15],C[0]],['rank 1 alone',[-.175,.45,-.275],C[1]],['the mean',[-.1875,.25,-.0625],G]],x0=W*.47,s=(W*.53-62)/.45;let b='',y=0;
    g.forEach(([n,v,c])=>{b+=T(2,y+14,n,{fs:13,w:700});v.forEach((q,k)=>{const yy=y+22+k*25,w=Math.abs(q)*s;b+=T(2,yy+14,"'"+'ehs'[k]+"'",{fs:13,fill:M})+rect(q<0?x0-w:x0,yy,w,19,mix(c,45),c,{rx:2})+T(q<0?x0-w-6:x0+w+6,yy+14,String(q).replace('-','−'),{fs:12.5,a:q<0?'end':'start',w:600})});b+=line(x0,y+18,x0,y+98,I,1.3);y+=112});
    return PTW.svg(W,y,b,"Slopes of row 'e' on rank 0, on rank 1, and their mean")});

  // section 4: seven items dealt to two ranks
  const DEAL=[4,0,5,3,2,6,1,4];fig('dd-f-deal',W=>{const c=Math.min(46,(W-4)/8);let b=T(2,14,'shuffled, the same on both ranks',{fs:13,w:700});DEAL.forEach((v,i)=>{b+=cell(2+i*c,22,c,34,v,C[i%2],{d:i===7})});
    [0,1].forEach(r=>{const y=96+r*72;b+=T(2,y-6,'rank '+r+': every second card, from the '+(r?'second':'first'),{fs:13,w:700});DEAL.filter((_,i)=>i%2===r).forEach((v,k)=>{b+=cell(2+k*c+(k>1?14:0),y,c,34,v,C[r],{d:r===1&&k===3})});b+=T(2+4*c+24,y+22,W>380?'two batches of two':'2 batches',{fs:12.5,fill:M})});
    return PTW.svg(W,206,b,'The order 4, 0, 5, 3, 2, 6, 1, 4 is dealt out: rank 0 gets 4, 5, 2, 1 and rank 1 gets 0, 3, 6, 4')});

  // section 5: one step of the small GPT with DDP
  const PA=[['front',5],['block 2',3],['block 3',3],['end',2.2]];
  const drB=$('dd-dr-b'),stepB=i=>{const W=Math.min(620,RD.width(drB)),sum=PA.reduce((a,p)=>a+p[1],0),u=(W-4)/sum;let b='';
    [0,1].forEach(r=>{const y=26+r*116;b+=T(2,y-8,'rank '+r,{fs:13,w:700});b+=T(56,y-8,i===0?'forward':i===5?'update':'backward',{fs:12.5,fill:M});let x=2;
      PA.forEach((p,k)=>{const last=k===3,own=last?i===1:i===3,way=last&&(i===2||i===3),mean=i>=4,c=mean?G:C[r],fresh=(last&&(i===1||i===2))||(!last&&i===3)||i===4;b+=(fresh?'<g class="rd-new">':'<g>')+rect(x+1,y,p[1]*u-3,46,own||mean||way?mix(c,own?34:way?14:30):'var(--soft)',own||mean||way?c:L,{d:way})+T(x+p[1]*u/2,y+19,p[0],{fs:12.5,a:'middle',w:600})+T(x+p[1]*u/2,y+36,own?'own':way?'sent':mean?'mean':'',{fs:12,a:'middle',fill:M})+'</g>';x+=p[1]*u})});
    if(i===0)b+=PTW.arrow(4,86,W-6,86,{c:I,w:1.6})+PTW.arrow(4,202,W-6,202,{c:I,w:1.6});
    if(i===1||i===3)[86,202].forEach(y=>{b+=PTW.arrow(i===1?W-6:W-2.2*u-6,y,i===1?W-2.2*u:6,y,{c:I,w:1.6})});
    if(i>=2&&i<=4){if(i===3){const a=W-1.1*u;b+=line(a,74,a,140,G,3)}const q=i;if(q!==3){const a=i===2?W-1.1*u:(W-2.2*u)/2;b+='<g class="rd-new">'+line(a,74,a,140,G,3)+rect(a-(i===2?Math.min(86,2*(W-a)):86)/1,90,i===2?Math.min(86,2*(W-a))+Math.min(20,W-a-2):172,24,'var(--card)',G)+T(i===2?a-Math.min(86,2*(W-a))/2+Math.min(20,W-a-2)/2:a,107,i===2?'1.05 MB':'all-reduce, 11.7 MB',{fs:12.5,a:'middle',w:700})+'</g>'}}
    if(i===5)b+=T(W/2,107,'same start, same slopes: still equal',{fs:13,a:'middle',w:700,fill:G});
    const t=['Forward, from front to end. Two different losses.','Backward starts at the end: 4 tensors have slopes, each rank its own.','The first bucket leaves: 4 tensors, 1,051,648 bytes.','It is on its way. Backward goes on: the other 48 tensors.','The second bucket: 11,696,128 bytes. Backward waits for both: the mean.','Each rank updates its own copy, with equal numbers.'][i];
    drB.innerHTML=PTW.svg(W,262,b+para(t,2,226,W-8,{fill:M}),'step '+(i+1)+': '+t)};
  const Bm=RD.anim({card:'dd-fig-b',ctl:'dd-ctl-b',n:6,ms:4800,label:'Step of one training step with DDP',list:'dd-sx-b',draw:stepB});

  // section 7: the puzzle, call by call. Columns: 1st, 2nd, 3rd shared call
  const drC=$('dd-dr-c'),CA=[[['step 0','0'],['step 1','10'],['step 2','20']],[['step 0','1'],['step 2','21']]],SUM=['0 + 1 = 1','10 + 21 = 31'];
  const stepC=i=>{const W=Math.min(620,RD.width(drC)),c=(W-4)/3,X0=k=>2+k*c,yr=[44,146];let b='';['1st call','2nd call','3rd call'].forEach((s,k)=>{b+=T(X0(k)+c/2,14,s,{fs:12.5,a:'middle',fill:M})});
    const box=(r,k,o)=>{o=o||{};const q=CA[r][k],y=yr[r],cc=o.wait?'var(--c5)':C[r];return '<g class="'+(o.n?'rd-new':'')+'">'+rect(X0(k)+6,y,c-12,46,mix(cc,24),cc,{d:o.wait})+T(X0(k)+c/2,y+19,q[0],{fs:13.5,a:'middle',w:700})+T(X0(k)+c/2,y+37,o.wait?'waits':'brings '+q[1],{fs:12.5,a:'middle',fill:o.wait?'var(--c5)':M,w:o.wait?700:400})+'</g>'};
    [0,1].forEach(r=>{b+=T(2,yr[r]+(r?64:-6),'rank '+r,{fs:13,w:700});b+=line(2,yr[r]+23,W-2,yr[r]+23,L,1.4)});
    b+=box(0,0,{n:i===0})+box(1,0,{n:i===0});if(i>=1)b+=box(0,1,{n:i===1,wait:i===1});if(i>=2)b+=box(1,1,{n:i===2});if(i===3)b+=box(0,2,{n:true,wait:true})+rect(X0(2)+6,yr[1],c-12,46,'var(--card)',X,{d:true})+T(X0(2)+c/2,yr[1]+28,'no call',{fs:13,a:'middle',w:700,fill:X});
    const link=(k,s,col,n)=>'<g class="'+(n?'rd-new':'')+'">'+line(X0(k)+c/2,yr[0]+46,X0(k)+c/2,yr[1],col,2)+rect(X0(k)+4,107,c-8,24,'var(--card)',col)+T(X0(k)+c/2,124,s,{fs:c<115?12:13,a:'middle',w:700,fill:col})+'</g>';
    b+=link(0,SUM[0],G,i===0);if(i>=2)b+=link(1,SUM[1],X,i===2);if(i===1)b+=rect(X0(1)+4,yr[1]+12,c-8,24,'var(--card)')+T(X0(1)+c/2,yr[1]+28,'skips step 1',{fs:12,a:'middle',w:600,fill:X});
    const t=['Step 0 meets step 0.','Rank 0 is in step 1. Rank 1 jumps over it.','Step 1 meets step 2: wrong for both, and no error.','Rank 0 waits for a call that will not come.'][i];
    drC.innerHTML=PTW.svg(W,264,b+para(t,2,236,W-8,{fill:M}),'step '+(i+1)+': '+t)};
  const Cc=RD.anim({card:'dd-fig-c',ctl:'dd-ctl-c',n:4,ms:4600,label:'Shared calls of the puzzle',list:'dd-sx-c',draw:stepC});

  // section 8: one card, two cards (hardware course, connecting GPUs in a node, sections 5 and 7)
  let uid=0;fig('dd-f-fast',W=>{const id='dd-h'+(++uid),s=(W-60)/180.4;let b='<defs><pattern id="'+id+'" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="'+mix('var(--c5)',12)+'"/><rect width="4" height="8" fill="'+mix('var(--c5)',42)+'"/></pattern></defs>',y=0;
    [['1,024 tokens on each card',30.0,114.3,'0.52'],['4,096 tokens on each card',95.9,180.4,'1.06']].forEach(([n,a,z,f])=>{b+=T(2,y+14,n,{fs:13,w:700});[['computing alone',a,a],['with the exchange',a,z]].forEach(([k,p,q],j)=>{const yy=y+24+j*44;b+=T(2,yy+11,k,{fs:12.5,fill:M})+rect(2,yy+16,p*s,20,mix(C[0],40),C[0],{rx:2});if(q>p)b+=rect(2+p*s,yy+16,(q-p)*s,20,'url(#'+id+')','var(--c5)',{rx:2});b+=T(2+q*s+5,yy+31,q.toFixed(1),{fs:12.5,w:700})});b+=T(2,y+124,'tokens a second: '+f+' × one card',{fs:13,w:600,fill:f<1?X:G});y+=146});
    return PTW.svg(W,y-8,b,'Milliseconds for one step. 1,024 tokens on each card: 30.0 for the computing alone, 114.3 with the exchange. 4,096 tokens: 95.9 and 180.4')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw();Cc.redraw()});
})();
