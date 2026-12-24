// The figures of lesson 8, 2D, with the course's shared drawings (PTW). Every number is grid's or stands in lesson8/l8.json (checked by lesson8/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',r1=x=>Math.round(x*10)/10;
  $('sv-strip').innerHTML=PTW.strip({lesson:8});$('sv-place').textContent=PTW.place(8);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',col=v=>v<=30?B:O;
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||L)+'" stroke-width="'+(w||1)+'"/>';
  const dot=(x,y,k,c)=>'<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="9" fill="var(--card)" stroke="'+(c||I)+'"/>'+T(x,y+4.2,k,{fs:12,a:'middle',w:700});
  // the storage as one row of cells. o: {x, y, c (cell width), h, off: positions drawn faded, lit: positions with a strong frame, pos: false hides the positions, first: 'position' label}
  const store=(v,o)=>{const h=o.h||32,off=o.off||[],lit=o.lit||[];let b='';v.forEach((n,i)=>{const x=o.x+i*o.c,f=off.includes(i),c=o.col||col(n);b+=rect(x,o.y,o.c,h,f?'var(--card)':mix(c,28),f?L:c,{rx:0,sw:1.2})+T(x+o.c/2,o.y+h/2+5,n,{fs:14,a:'middle',w:600,fill:f?M:I});if(o.pos!==false)b+=T(x+o.c/2,o.y+h+15,i,{fs:12,a:'middle',fill:M})});
    lit.forEach(i=>{b+=rect(o.x+i*o.c+1,o.y+1,o.c-2,h-2,'none',I,{rx:2,sw:2.6})});return b};
  // a small grid; cells: rows of values; order: also number the reading order
  const mat=(d,o)=>{const h=o.h||30;let b='';d.forEach((r,i)=>r.forEach((v,j)=>{const x=o.x+j*o.c,y=o.y+i*h,c=o.col||col(v);b+=rect(x+1,y+1,o.c-2,h-2,mix(c,28),c)+T(x+o.c/2,y+h/2+5,v,{fs:14,a:'middle',w:600});if(o.lit&&o.lit[0]===i&&o.lit[1]===j)b+=rect(x+1,y+1,o.c-2,h-2,'none',I,{sw:2.6})}));return b};
  // the order in which a view reads the storage: numbers above the cells, unread cells pale (also used by "Try it")
  const walk=o=>{const c=Math.min(48,(o.W-4)/o.store.length),off=o.store.map((_,i)=>i).filter(i=>!o.pos.includes(i));let b=T(2,12,o.own?'its own storage, and the reading order':'the storage, and the reading order',{fs:12.5,fill:M});
    o.pos.forEach((p,k)=>{b+=dot(2+(p+.5)*c,32,k+1)});b+=store(o.store,{x:2,y:46,c,h:30,off});return PTW.svg(o.W,96,b,'Storage '+o.store.join(', ')+'; read at the positions '+o.pos.join(', '))};
  window.SVF={walk};
  const arc=(x1,x2,y,h,s)=>{const m=(x1+x2)/2,d=Math.hypot(x2-m,2*h),u=(x2-m)/d,v=2*h/d,q=(a,b)=>r1(x2-9*u+a*v)+' '+r1(y-9*v+b*u);return '<path d="M'+r1(x1)+' '+y+' Q'+r1(m)+' '+r1(y-2*h)+' '+r1(x2)+' '+y+'" fill="none" stroke="'+I+'" stroke-width="1.7"/><path d="M'+r1(x2)+' '+y+' L'+q(4,-4)+' L'+q(-4,4)+' Z" fill="'+I+'"/>'+T(m,y-h-4,s,{fs:12.5,a:'middle',w:700})};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};
  const V=[10,20,30,40,50,60],GR=[[10,20,30],[40,50,60]],cap=(s,W,y)=>PTW.wrap(s,W-8,13).map((t,k)=>T(2,y+k*17,t,{fs:13,fill:M})).join('');

  // section 1: the grid you see, the row that lies in memory
  fig('sv-f-store',W=>{const c=(W-4)/6,g=Math.min(56,W/6);let b=T(2,14,'what you see: grid, shape (2, 3)',{fs:13,w:700})+mat(GR,{x:2,y:22,c:g});
    b+=T(2,112,'what lies in memory: the storage, 24 bytes',{fs:13,w:700})+store(V,{x:2,y:122,c,h:40,pos:false});
    for(let i=0;i<6;i++){for(let k=1;k<4;k++)b+=line(2+(i+k/4)*c,154,2+(i+k/4)*c,162,col(V[i]));b+=T(2+(i+.5)*c,180,i,{fs:14,a:'middle',w:700})+T(2+(i+.5)*c,198,W<420?4*i:4*i+' to '+(4*i+3),{fs:12,a:'middle',fill:M})}
    b+=T(2,220,W<420?'upper line: position; lower line: its first byte':'upper line: the position; lower line: its bytes',{fs:12.5,fill:M});return PTW.svg(W,226,b,'The grid of two rows above its storage: 10, 20, 30, 40, 50, 60 side by side at the positions 0 to 5, 4 bytes each')});

  // section 2: walking to row 1, column 2
  const drA=$('sv-dr-a'),stepA=i=>{const W=Math.min(620,RD.width(drA)),c=(W-4)/6,g=Math.min(56,W/6),at=[[0,0],[1,0],[1,1],[1,2]][i],p=[0,3,4,5][i],X=k=>2+(k+.5)*c;let b=T(2,14,'grid['+at.join(', ')+']',{fs:13,w:700})+mat(GR,{x:2,y:22,c:g,lit:at});
    [[0,3,'+3'],[3,4,'+1'],[4,5,'+1']].slice(0,i).forEach(([a,z,s],k)=>{b+='<g class="'+(k===i-1?'rd-new':'')+'">'+arc(X(a),X(z),158,k?18:30,s)+'</g>'});
    b+=store(V,{x:2,y:162,c,h:36,lit:[p]});const t=['Row 0, column 0: position 0.','One row down: 3 positions further.','One column to the right: 1 further.','And 1 more: position 5 holds 60.'][i];
    drA.innerHTML=PTW.svg(W,240,b+T(2,234,t,{fs:13,fill:M}),'step '+(i+1)+': '+t)};
  const A=RD.anim({card:'sv-fig-a',ctl:'sv-ctl-a',n:4,ms:4200,label:'Step of the walk to row 1, column 2',list:'sv-sx-a',draw:stepA});

  // section 3: five readings of one row
  const VW=[['grid',GR,'(2, 3)','(3, 1)',0,[0,1,2,3,4,5]],['grid.t()',[[10,40],[20,50],[30,60]],'(3, 2)','(1, 3)',0,[0,3,1,4,2,5]],['grid[1]',[[40,50,60]],'(3,)','(1,)',3,[3,4,5]],['grid[:, 1]',[[20,50]],'(2,)','(3,)',1,[1,4]],['grid[:, 1:]',[[20,30],[50,60]],'(2, 2)','(3, 1)',1,[1,2,4,5]]];
  const drB=$('sv-dr-b'),stepB=i=>{const W=Math.min(620,RD.width(drB)),g=Math.min(50,W/7),[n,d,s,st,o,pos]=VW[i],c=(W-4)/6,x=Math.max(3*g+26,W*.46);let b=T(2,14,n,{fs:14,w:700})+mat(d,{x:2,y:24,c:g});
    [['shape',s],['strides',st],['offset',o]].forEach(([k,v],j)=>{b+=T(x,42+j*24,k,{fs:13.5,fill:M})+T(x+62,42+j*24,v,{fs:14.5,w:700})});
    b+=line(2,126,W-2,126);b+=T(2,146,'the same storage every time; above it the reading order',{fs:12.5,fill:M});b+='<g class="rd-new">'+pos.map((p,k)=>dot(2+(p+.5)*c,168,k+1)).join('')+'</g>';
    b+=store(V,{x:2,y:182,c,h:36,off:V.map((_,k)=>k).filter(k=>!pos.includes(k))});drB.innerHTML=PTW.svg(W,240,b,n+': shape '+s+', strides '+st+', offset '+o+', reads the positions '+pos.join(', '))};
  const Bm=RD.anim({card:'sv-fig-b',ctl:'sv-ctl-b',n:5,ms:4800,label:'Step through five views',list:'sv-sx-b',draw:stepB});

  // section 4: two tensors on one storage, a clone on its own
  fig('sv-f-share',W=>{const bw=(W-14)/2,c=(W-4)/6,v=[10,0,30,40,50,60];let b='';const tag=(x,w,y,n,a)=>rect(x,y,w,60,'var(--soft)',L,{rx:8})+T(x+10,y+19,n,{fs:13.5,w:700})+a.map((s,k)=>T(x+10,y+36+k*16,s,{fs:12,fill:M})).join('');
    b+=tag(2,bw,2,'grid',['shape (2, 3)','strides (3, 1), offset 0'])+tag(bw+12,bw,2,'row = grid[0]',['shape (3,)','strides (1,), offset 0']);
    b+=PTW.arrow(2+bw*.4,64,2+c*1.5,94,{c:I})+PTW.arrow(bw+12+bw*.4,64,2+c*1.5+16,94,{c:I})+store(v,{x:2,y:98,c,lit:[1]});
    b+=T(2,168,'one storage: row[1] = 0 is seen by both',{fs:12.5,fill:M});b+=line(2,182,W-2,182);
    b+=tag(2,bw,192,'own = grid[0].clone()',['shape (3,)','strides (1,), offset 0'])+PTW.arrow(bw+4,222,W/2+26,222,{c:I})+store([10,20,30],{x:W/2+30,y:206,c:Math.min(c,(W/2-34)/3),pos:false,col:G});
    b+=T(2,272,'a clone has its own storage: nobody else sees a change',{fs:12.5,fill:M});return PTW.svg(W,280,b,'grid and row point to one storage; the clone points to its own')});

  // section 5: stride 0
  fig('sv-f-expand',W=>{const g=Math.min(62,W/6),x0=W/2-1.5*g,cx=[W/2-g*.9,W/2+g*.9],ys=132;let b=T(2,14,'wide, shape (2, 3), strides (1, 0)',{fs:13,w:700});
    [100,200].forEach((v,i)=>{for(let j=0;j<3;j++){const x=x0+j*g;b+=rect(x+1,23+i*32,g-2,30,mix(i?O:B,28),i?O:B)+T(x+g/2,43+i*32,v,{fs:14,a:'middle',w:600})}});
    [0,1].forEach(i=>{b+=PTW.arrow(i?x0+2.5*g:x0+.5*g,88,cx[i],ys-3,{c:i?O:B,w:1.8});b+=rect(cx[i]-g/2,ys,g,34,mix(i?O:B,28),i?O:B,{rx:0,sw:1.4})+T(cx[i],ys+22,i?200:100,{fs:14,a:'middle',w:700})+T(cx[i],ys+50,i,{fs:12,a:'middle',fill:M})});
    b+=T(2,206,'storage of col: 2 numbers, 8 bytes; each is read three times',{fs:12.5,fill:M});return PTW.svg(W,214,b,'A stretched tensor of six elements reads two stored numbers, each three times')});

  // section 6: position against reading order; one stride is enough when the cells lie on a straight line
  fig('sv-f-steps',W=>{const two=W>=440,pw=two?(W-24)/2:W,cw=Math.min(34,(pw-34)/6),rh=24;let b='';[['grid: a straight line',[0,1,2,3,4,5],G],['grid.t(): up and down',[0,3,1,4,2,5],'var(--bad)'],['grid[:, 1:]: a bend',[1,2,4,5],'var(--bad)']].forEach(([t,p,k],r)=>{
      const x0=two?(r%2)*(pw+24):0,y0=two?(r>1?212:0):r*212,X=i=>x0+30+(i+.5)*cw,Y=q=>y0+26+(5-q+.5)*rh;b+=T(x0+2,y0+14,t,{fs:13.5,w:700,fill:I});
      for(let q=0;q<6;q++)b+=line(x0+26,Y(q),x0+30+6*cw,Y(q))+T(x0+12,Y(q)+4,q,{fs:12,a:'middle',fill:M});
      b+='<path d="M'+p.map((q,i)=>r1(X(i))+' '+r1(Y(q))).join(' L')+'" fill="none" stroke="'+k+'" stroke-width="2.4"/>';p.forEach((q,i)=>{b+=rect(X(i)-13,Y(q)-9,26,18,mix(col(V[q]),28),col(V[q]))+T(X(i),Y(q)+4.3,V[q],{fs:12,a:'middle',w:600});b+=T(X(i),y0+186,i+1,{fs:12,a:'middle',fill:M})})});
    const lx=two?pw+26:2,ly=two?250:3*212+4;['up: position in the storage','across: read 1st, 2nd, 3rd ...'].forEach((t,i)=>{b+=T(lx,ly+i*18,t,{fs:12.5,fill:M})});return PTW.svg(W,two?406:3*212+30,b,'Position in the storage against reading order: a straight line for grid, a zigzag for its transpose, a bend for the slice without the first column')});

  // section 7: cache lines, a tensor of shape (8, 16)
  fig('sv-f-lines',W=>{const two=W>=440,pw=two?(W-20)/2:W,c=(pw-4)/16,h=15;let b='';const P=(px,py,t,s,hit)=>{b+=T(px+2,py+14,t,{fs:13,w:700});for(let l=0;l<8;l++){const any=hit.some(q=>q[0]===l),y=py+24+l*(h+4);b+=rect(px+1,y,16*c+2,h,any?mix(B,16):'var(--card)',any?B:L,{rx:2});hit.filter(q=>q[0]===l).forEach(q=>{b+=rect(px+2+q[1]*c+.5,y+1.5,c-1,h-3,O,'none',{rx:1})})}b+=T(px+2,py+24+8*(h+4)+13,s,{fs:12.5,fill:M})};
    P(0,0,'one row: 16 numbers','1 line fetched, all of it used',[...Array(16).keys()].map(j=>[0,j]));P(two?pw+20:0,two?0:206,'one column: 8 numbers','8 lines fetched, 1 number used of each',[...Array(8).keys()].map(l=>[l,0]));return PTW.svg(W,two?194:400,b,'Reading a row of 16 numbers touches one cache line; reading a column of 8 numbers touches eight')});

  // section 8: to scale
  fig('sv-f-keep',W=>{const w=W-4;let b=T(2,14,'row = a[0]: 4,000 bytes used, 4,000,000 kept',{fs:13,w:700})+rect(2,22,w,34,'var(--soft)',L,{rx:0})+rect(2,22,Math.max(1.4,w/1000),34,O,'none',{rx:0});b+=T(14,44,'the storage of a: still there, for this one row',{fs:12.5,fill:M});
    b+=T(2,88,'row.clone(): 4,000 bytes used, 4,000 kept',{fs:13,w:700})+rect(2,96,Math.max(1.4,w/1000),34,O,'none',{rx:0})+T(14,118,'to the same scale',{fs:12.5,fill:M});return PTW.svg(W,136,b,'To scale: the row is one thousandth of the storage that stays in memory because of it')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
