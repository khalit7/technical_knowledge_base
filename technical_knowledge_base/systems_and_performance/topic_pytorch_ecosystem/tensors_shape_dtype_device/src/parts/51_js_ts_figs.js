// The figures of lesson 1, 2D, with the course's shared drawings (PTW). Numbers: x and the puzzle's scores, checked by lesson1/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',r1=x=>Math.round(x*10)/10;
  $('ts-strip').innerHTML=PTW.strip({lesson:1});$('ts-place').textContent=PTW.place(1);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const cell=(x,y,w,h,v,c,o)=>{o=o||{};return rect(x+1,y+1,w-2,h-2,o.empty?'none':c?mix(c,30):'var(--card)',o.empty?L:c||'var(--dim)',{d:o.empty,rx:4})+(o.empty?'':T(x+w/2,y+h/2+4.8,v,{fs:o.fs||14,a:'middle',w:600}))};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})},ptw=(id,o)=>{const el=$(id);if(el)stat.push(()=>PTW.draw(el,'grid',typeof o==='function'?o(RD.width(el)):o))};

  // section 1: a list of addresses against one block
  fig('ts-f-list',W=>{const v=[2,0,0,1,0,2,0,0],c=(W-4)/8,oy=132,ox=k=>2+(W-4)*(k+.5)/3,ow=Math.min(120,(W-24)/3);let b=T(2,14,'a Python list: eight addresses',{fs:13,w:700});
    v.forEach((n,i)=>{const x=2+i*c;b+=rect(x+1,24,c-2,28,'var(--soft)','var(--dim)',{rx:4})+'<circle cx="'+r1(x+c/2)+'" cy="38" r="3.5" fill="'+M+'"/>'+PTW.arrow(x+c/2,53,ox(n)+(i-3.5)*3,oy-2,{w:1.2})});
    [0,1,2].forEach(k=>{b+=rect(ox(k)-ow/2,oy,ow,44,mix('var(--c6)',16),'var(--c6)')+T(ox(k),oy+18,'whole number',{fs:12,a:'middle',fill:M})+T(ox(k),oy+36,k,{fs:14,a:'middle',w:700})});
    b+=T(2,oy+82,'a tensor: one block, and one note of the type',{fs:13,w:700});const y=oy+92;v.forEach((n,i)=>{b+=rect(2+i*c,y,c,30,mix(B,26),B,{rx:0})+T(2+(i+.5)*c,y+20,n,{fs:14,a:'middle',w:600})});
    b+=T(2,y+50,'all of them: whole number, 8 bytes each',{fill:M});return PTW.svg(W,y+58,b,'A Python list with eight addresses that lead to three number objects, above a tensor that holds the eight numbers side by side')});

  // section 2
  const ch=['e','h','s'],X=[[2,0,0,1],[0,2,0,0]],TAB=[[0,2,1],[1,0,1],[2,3,0]];
  ptw('ts-f-x',w=>({data:X.map(r=>r.map(v=>v+' ('+ch[v]+')')),title:'x, shape (2, 4)',rows:['window 0','window 1'],cols:['place 0','place 1','place 2','place 3'],cell:Math.max(52,Math.min(86,(w-90)/4))}));
  ptw('ts-f-scores',w=>({data:X.map(r=>r.map(v=>TAB[v])),title:'scores',names:['scores[0], "seeh"','scores[1], "esee"'],rows:X.map(r=>r.map(v=>ch[v])),cols:ch,lit:[[0,1,2]],cell:w>560?74:0}));

  // section 4: bytes to scale
  fig('ts-f-bytes',W=>{const u=(W-4)/32,rows=[['int64: 4 elements × 8 bytes = 32 bytes',8,['2','0','0','1'],B],['float32: 4 × 4 = 16 bytes',4,['2.','0.','0.','1.'],O],['bool (is it an \'e\'?): 4 × 1 = 4 bytes',1,['F','T','T','F'],'var(--c3)']];let b='',y=2;
    for(const [t,n,v,c] of rows){b+=T(2,y+13,t,{fs:13,w:700});y+=22;v.forEach((s,i)=>{const x=2+i*n*u;b+=rect(x,y,n*u,34,mix(c,28),c,{rx:0,sw:1.6});for(let k=1;k<n;k++)b+='<line x1="'+r1(x+k*u)+'" x2="'+r1(x+k*u)+'" y1="'+(y+25)+'" y2="'+(y+34)+'" stroke="'+c+'"/>';b+=T(x+n*u/2,y+(n===1?21:19),s,{fs:n===1?11.5:14,a:'middle',w:600})});y+=52}
    return PTW.svg(W,y-8,b,'Four elements as int64 take 32 bytes, as float32 16 bytes, as bool 4 bytes')});

  // section 7: the two sums
  const G=[[10,20,30],[40,50,60]];
  fig('ts-f-sum',W=>{const two=W>=480,pw=two?W/2-14:W,c=Math.min(52,(pw-8)/4.6),h=34;let b='';
    const panel=(px,py,d)=>{let s=T(px+2,py+14,'grid.sum(dim='+d+'), '+(d?'(2, 3) to (2,)':'(2, 3) to (3,)'),{fs:13,w:700});const y=py+26;G.forEach((r,i)=>r.forEach((v,j)=>{s+=cell(px+2+j*c,y+i*h,c,h,v,B)}));
      if(d===0)[0,1,2].forEach(j=>{const x=px+2+(j+.5)*c;s+=PTW.arrow(x,y+2*h+2,x,y+2*h+24,{c:'var(--ink)'})+cell(px+2+j*c,y+2*h+26,c,h,G[0][j]+G[1][j],'var(--good)')});
      else [0,1].forEach(i=>{const yy=y+(i+.5)*h,x=px+2+3*c;s+=PTW.arrow(x+2,yy,x+24,yy,{c:'var(--ink)'})+cell(x+26,y+i*h,c,h,G[i][0]+G[i][1]+G[i][2],'var(--good)')});return s};
    b+=panel(0,0,0)+panel(two?W/2+6:0,two?0:166,1);return PTW.svg(W,two?160:266,b,'sum over dim 0 gives 50, 70, 90; sum over dim 1 gives 60, 150')});

  // the three errors: window 0 of the puzzle's scores, right and wrong
  const S=[[2,3,0],[0,2,1],[0,2,1],[1,0,1]],PL=['place 0','place 1','place 2','place 3'];
  ptw('ts-f-right',w=>({data:S,title:'scores[0], shape (4, 3)',rows:PL,cols:ch,good:[[0,null]],cell:Math.min(76,(w-60)/3)}));
  ptw('ts-f-perm',w=>({data:ch.map((_,j)=>S.map(r=>r[j])),title:'scores.permute(0, 2, 1)[0], shape (3, 4)',rows:ch,cols:PL,good:[[null,0]],cell:Math.max(50,Math.min(76,(w-110)/4))}));
  const F=S.flat();ptw('ts-f-wrong',w=>({data:[0,1,2].map(i=>F.slice(4*i,4*i+4)),title:'scores.reshape(2, 3, 4)[0], shape (3, 4)',rows:['dimension 1 = 0','= 1','= 2'],bad:[[null,0]],cell:Math.max(50,Math.min(76,(w-110)/4))}));

  // section 5: the reading order of window 0, cut after every 3 and after every 4 numbers
  fig('ts-f-order',W=>{const c=Math.min(38,(W-4-3*9)/12),h=30,C=[B,O,'var(--c3)','var(--c6)'];let b='',y=2;
    [['reshape(8, 3): cut after every 3',3],['reshape(2, 3, 4): cut after every 4',4]].forEach(([t,n])=>{b+=T(2,y+13,t,{fs:13,w:700});F.forEach((v,i)=>{b+=cell(2+i*c+Math.floor(i/n)*9,y+20,c,h,v,C[Math.floor(i/3)])});y+=64});
    b+=PTW.wrap('One colour is one guess: place 0, 1, 2, 3 of window 0.',W-8,12.5).map((s,k)=>T(2,y+10+k*16,s,{fs:12.5,fill:M})).join('');
    return PTW.svg(W,y+(W<350?32:16),b,'The twelve scores of window 0 in reading order. Cut after every three, each piece is one guess. Cut after every four, each piece mixes two guesses')});

  // section 5: reshape against permute
  const drA=$('ts-dr-a'),stepA=i=>{const W=Math.min(620,RD.width(drA)),c=Math.min(58,(W-30)/5.4),h=34,x0=(W-3*c)/2,col=v=>v<=30?B:O,num=(x,y,k)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="9" fill="var(--card)" stroke="var(--ink)"/>'+T(x,y+4.2,k,{fs:12,a:'middle',w:700});let b=T(x0,14,'grid, shape (2, 3)',{fs:13,w:700});
    G.forEach((r,a)=>r.forEach((v,j)=>{b+=cell(x0+j*c,22+a*(h+(i===1?14:14)),c,h,v,col(v));if(i===1||i===2)b+=num(x0+(j+.5)*c,22+a*(h+14)+h+3,a*3+j+1)}));
    const y=138,L0=Math.max(2,W/4-c),R0=W*3/4-c,one=(x,t,s,d,on)=>{let q='<g class="'+(on===i?'rd-new':'')+'">'+T(x,y,t,{fs:13,w:700,fill:i>=on?'var(--ink)':M});if(s&&i>=on)q+='';d.forEach((r,a)=>r.forEach((v,j)=>{q+=cell(x+j*c,y+8+a*h,c,h,v,col(v),{empty:i<on})}));return q+'</g>'};
    b+=one(L0,'reshape(3, 2)','',[[10,20],[30,40],[50,60]],2)+one(R0,'permute(1, 0)','',[[10,40],[20,50],[30,60]],3);
    const cap=['Blue: row 0. Orange: row 1.','The reading order, 1 to 6.','Filled in the reading order.','Each row becomes a column.','Left: 30 and 40 share a row. Right: 10, 20, 30 stay together.'][i];b+=PTW.wrap(cap,W-8,12.5).map((s,k)=>T(2,y+8+3*h+22+k*16,s,{fs:12.5,fill:M})).join('');
    drA.innerHTML=PTW.svg(W,y+8+3*h+44,b,'step '+(i+1)+': '+cap)};
  const A=RD.anim({card:'ts-fig-a',ctl:'ts-ctl-a',n:5,ms:5000,label:'Step of reshape and permute',list:'ts-sx-a',draw:stepA});

  // section 6: two memories
  const drB=$('ts-dr-b'),V=[2,0,0,1],stepB=i=>{const W=Math.min(620,RD.width(drB)),p=(W-26)/2,H=150,c=(p-20)/4,xr=p+26,ten=(x,y,name,v,col,cls)=>'<g class="'+(cls||'')+'">'+T(x+10,y,name,{fs:13,w:700})+v.map((n,j)=>cell(x+10+j*c,y+7,c,32,n,col)).join('')+'</g>';let b='';
    [[0,'main memory (CPU)'],[xr,'memory of the GPU']].forEach(([x,t])=>{b+=rect(x+1,22,p-2,H,'var(--soft)',L,{rx:10})+T(x+2,14,t,{fs:13,w:700,fill:M})});
    b+=ten(0,54,'x[0]',V,B);if(i>=1)b+=ten(xr,54,'moved[0]',i>=2?V.map(v=>v+10):V,i>=2?O:B,i===1||i===2?'rd-new':'');
    if(i===1)b+=PTW.arrow(p-8,77,xr+8,77,{c:'var(--ink)',w:2});
    if(i===3)b+='<g class="rd-new">'+PTW.wrap('the same tensor, no copy',p-24,12.5).map((s,k)=>T(xr+10,122+k*16,s,{fs:12.5,w:600,fill:'var(--good)'})).join('')+'</g>';
    if(i===4)b+='<g class="rd-new">'+PTW.arrow(p/2,97,W/2-10,H-6,{c:'var(--bad)',w:2})+PTW.arrow(xr+p/2,97,W/2+10,H-6,{c:'var(--bad)',w:2})+rect(W/2-42,H-6,84,26,mix('var(--bad)',20),'var(--bad)')+T(W/2,H+11,'moved + x',{fs:13,a:'middle',w:700})+'</g>';
    const cap=['One tensor, in the main memory.','The numbers are copied; x stays.','Only the copy changes: 12, 10, 10, 11.','Nothing has to change, so nothing is copied.','Refused: the numbers lie in two memories.'][i];b+=T(2,H+44,cap,{fs:12.5,fill:M});drB.innerHTML=PTW.svg(W,H+52,b,'step '+(i+1)+': '+cap)};
  const Bm=RD.anim({card:'ts-fig-b',ctl:'ts-ctl-b',n:5,ms:4600,label:'Step of moving a tensor',list:'ts-sx-b',draw:stepB});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
