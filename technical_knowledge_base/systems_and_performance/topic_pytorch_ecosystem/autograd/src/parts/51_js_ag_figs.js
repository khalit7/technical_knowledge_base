// The figures of lesson 3, 2D, with the course's shared drawings (PTW). Recorded data (filled in by lesson3/build_data.py) and the hand example's numbers, checked by lesson3/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--closed)',r1=x=>Math.round(x*10)/10;
  $('ag-strip').innerHTML=PTW.strip({lesson:3});$('ag-place').textContent=PTW.place(3);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',f4=v=>(v<0?'−':'')+Math.abs(v).toFixed(4);
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const path=(p,c,w,d)=>'<path d="M'+p.map(q=>r1(q[0])+' '+r1(q[1])).join('L')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})},ptw=(id,o)=>{const el=$(id);if(el)stat.push(()=>PTW.draw(el,'grid',o(RD.width(el))))};
  // axes of a line chart: x and y ticks with thin lines
  const axes=(W,H,L,Bm,xs,ys,x,y)=>ys.map(v=>'<line x1="'+L+'" x2="'+(W-6)+'" y1="'+r1(y(v))+'" y2="'+r1(y(v))+'" stroke="var(--line)"/>'+T(L-7,y(v)+4,v,{fs:12,a:'end',fill:M})).join('')+xs.map(v=>T(x(v),H-Bm+17,String(v).replace('-','−'),{fs:12,a:'middle',fill:M})).join('');

  // section 1: the loss over one score
  const C=@@JSON curve@@;
  fig('ag-f-curve',W=>{const H=300,L=34,x=v=>L+8+(v+1.5)/6*(W-L-22),y=v=>16+(2.5-v)/1.75*(H-64),s=1.7918,l=1.3002,tan=d=>[x(s+d),y(l+.25*d)];let b=axes(W,H,L,46,[-1,0,1,2,3,4],[1,1.25,1.5,1.75,2,2.25],x,y);
    b+=path(C.map(q=>[x(q[0]),y(q[1])]),B,2.4)+path([tan(-1.9),tan(1.9)],O,2)+'<circle cx="'+r1(x(s))+'" cy="'+r1(y(l))+'" r="5.5" fill="'+I+'"/>';
    b+=T(x(s)-6,y(l)-34,'our table: 1.7918',{fs:12.5,a:'end',w:600})+'<line x1="'+r1(x(s)-20)+'" y1="'+r1(y(l)-29)+'" x2="'+r1(x(s)-4)+'" y2="'+r1(y(l)-7)+'" stroke="'+M+'"/>'+T(x(3.05),y(l+.25*.95)+34,'slope 0.25',{fs:12.5,w:600,fill:O})+T(4,12,'loss',{fs:12.5,fill:M})+T(x(1.5),H-8,'score of \'h\' after \'e\'',{fs:12.5,a:'middle',fill:M});
    return RD.svg(W,H,b,'The loss of the hand example while one score goes from -1.5 to 4.5; at 1.7918 the curve rises with slope 0.25')});

  // section 2: scores and slopes
  const ch=['e','h','s'],S=[[0,1.7918,1.0986],[.6931,0,.6931],[1.0986,1.3863,0]],D=[[-.1875,.25,-.0625],[-.075,.025,.05],[-.15625,.125,.03125]],F=m=>m.map(r=>r.map(f4));
  ptw('ag-f-table',w=>({data:F(S),title:'table: the scores',rows:ch,cols:ch,lit:[[0,1]],cell:Math.min(96,(w-30)/3)}));
  ptw('ag-f-grad',w=>({data:F(D).map(r=>r.map(v=>v.replace('0.1563','0.1562').replace('0.0313','0.0312'))),title:'table.grad: the slopes',rows:ch,cols:ch,lit:[[0,1]],cell:Math.min(96,(w-30)/3)}));

  // section 4: the two runs, and the halves
  const R=@@JSON runs@@;
  fig('ag-f-runs',W=>{const H=300,L=30,x=v=>L+6+v/299*(W-L-14),y=v=>12+(4.6-v)/2.8*(H-56),K=3.7612;let b=axes(W,H,L,44,[0,50,100,150,200,250],[2,2.5,3,3.5,4,4.5],x,y);
    b+=path([[x(0),y(K)],[x(299),y(K)]],M,1.4,1)+path(R.cleared.map((v,i)=>[x(i),y(v)]),G,1.8)+path(R.kept.map((v,i)=>[x(i),y(v)]),'var(--bad)',1.8);
    b+='<g class="hl">'+T(x(60),y(K)-7,'knows nothing',{fs:12.5,fill:M})+T(x(26),y(3.42),'B: never cleared',{fs:13,w:700,fill:'var(--bad)'})+T(x(130),y(2.0),'A: cleared after each update',{fs:13,w:700,fill:G,a:'middle'})+'</g>'+T(4,10,'loss',{fs:12,fill:M})+T(x(150),H-6,'step',{fs:12.5,a:'middle',fill:M});
    return RD.svg(W,H,b,'Loss over 300 steps: the cleared run falls to 2.1250, the run that never clears falls faster at first, turns and ends at 4.1377')});
  ptw('ag-f-halves',w=>({data:F([[-.1,.025,.075],[-.0875,.225,-.1375],[-.1875,.25,-.0625]]),rows:['window 0, half','window 1, half','together'],cols:ch,good:[[2,null]],cell:Math.min(90,(w-120)/3)}));

  // section 7: the slope by moving, for smaller and smaller moves
  const Z=@@JSON moves@@.slice(1);
  fig('ag-f-moves',W=>{const H=270,L=36,x=k=>L+16+k*(W-L-44)/6,y=v=>28+(.3-v)/.3*(H-96);let b=axes(W,H,L,50,[],[0,.05,.1,.15,.2,.25,.3],x,y)+path([[L,y(.25)],[W-6,y(.25)]],M,1.4,1);
    Z.forEach((q,k)=>{b+=T(x(k),H-32+(W<520&&k%2?-14:0),q[0].toFixed(k+1),{fs:12,a:k===6&&W<520?'end':'middle',fill:M})});
    b+=path(Z.map((q,k)=>[x(k),y(q[2])]),B,2.2)+path(Z.map((q,k)=>[x(k),y(q[1])]),O,2.2);Z.forEach((q,k)=>{b+='<circle cx="'+r1(x(k))+'" cy="'+r1(y(q[2]))+'" r="5.5" fill="none" stroke="'+B+'" stroke-width="2"/><circle cx="'+r1(x(k))+'" cy="'+r1(y(q[1]))+'" r="3.2" fill="'+O+'"/>'});
    b+='<g class="hl">'+T(x(6),y(.25)-12,'float64',{fs:13,a:'end',w:700,fill:B})+T(x(5)-12,y(.119)+5,'float32',{fs:13,a:'end',w:700,fill:O})+'</g>'+T(4,10,'slope',{fs:12,fill:M})+T((L+W)/2,H-8,'move',{fs:12.5,a:'middle',fill:M});
    return RD.svg(W,H,b,'The slope found by moving: float64 stays at 0.25 as the move shrinks, float32 falls to 0.1192 at 0.000001 and to 0 at 0.0000001')});

  // section 6: the cut
  fig('ag-f-cut',W=>{const bw=Math.min(210,W*.56),bx=4,rh=46,gap=36,y=k=>6+k*(rh+gap),N=[['table','True',B],['rows = table[x].detach()','False',M],['scores = rows @ second','True',I],['loss 1.3002','True','var(--c5)']],sx=bx+bw+26,sw=Math.min(130,W-sx-4);let b='';
    N.forEach(([t,q,c],k)=>{b+=rect(bx,y(k),bw,rh,mix(c,k===1?6:14),c,{d:k===1})+T(bx+bw/2,y(k)+19,t,{fs:tw(t)>bw-10?11.5:13,a:'middle',w:600})+T(bx+bw/2,y(k)+37,q,{fs:12.5,a:'middle',w:700,fill:q==='False'?'var(--bad)':G});if(k<3)b+=PTW.arrow(bx+bw*.35,y(k)+rh+2,bx+bw*.35,y(k+1)-3,{c:I})});
    b+=PTW.arrow(bx+bw*.65,y(3)-2,bx+bw*.65,y(2)+rh+3,{c:O,dash:true,w:2});
    b+=rect(sx,y(1)-2,sw,rh+14,mix(B,14),B)+T(sx+sw/2,y(1)+17,'second',{fs:13,a:'middle',w:600})+T(sx+sw/2,y(1)+33,'True',{fs:12.5,a:'middle',w:700,fill:G})+T(sx+sw/2,y(1)+50,'.grad: 9 slopes',{fs:12,a:'middle',w:600,fill:O});
    b+=PTW.arrow(sx+sw*.35,y(1)+rh+14,bx+bw+3,y(2)+16,{c:I})+PTW.arrow(bx+bw+3,y(2)+34,sx+sw*.7,y(1)+rh+16,{c:O,dash:true,w:2});
    const cy=y(0)+rh+gap/2;b+='<line x1="'+r1(bx+bw*.55)+'" x2="'+r1(bx+bw*.95)+'" y1="'+r1(cy)+'" y2="'+r1(cy)+'" stroke="var(--ink)" stroke-width="4"/>'+T(bx+bw+8,cy+4.5,'cut: no way back',{fs:12.5,w:700});
    b+=T(bx+bw+8,y(0)+28,'.grad: None',{fs:12.5,w:600});
    return RD.svg(W,y(3)+rh+4,b,'table True, rows False after detach, scores True, loss True; the way back reaches second and not table')});
  function tw(s){return s.length*7.1}

  // section 3: one place, there and back
  const drA=$('ag-dr-a'),NA=[['score','1.7918','−0.4'],['exp','6','−0.0667'],['probability','0.6','−1.6667'],['loss','0.5108','']],opA=['exp','÷ (itself + 4)','−ln'],baA=['× 6','× 0.04','−1 / 0.6'];
  const stepA=i=>{const W=Math.min(520,RD.width(drA)),bw=W*.4,rh=44,gap=38,y=k=>20+k*(rh+gap),xr=W-bw-2,x1=2+bw/2,x2=xr+bw/2;let b=T(x1,12,'the way there',{fs:12.5,a:'middle',fill:B,w:700})+T(x2,12,'the way back',{fs:12.5,a:'middle',fill:i>2?O:M,w:700});
    const seen=k=>k===0||i>=k-1,slope=k=>k===3?i>=3:i>=5-k;         // values: exp at step 0, probability at 1, loss at 2; slopes: probability at 3, exp at 4, score at 5
    NA.forEach(([n,v,s],k)=>{const on=k>0&&i===k-1;b+='<g class="'+(on?'rd-new':'')+'">'+rect(2,y(k),bw,rh,seen(k)?mix(B,on?34:16):'none',seen(k)?B:'var(--dim)',{d:!seen(k),sw:on?2.2:1.2})+T(x1,y(k)+18,n,{fs:12.5,a:'middle',fill:seen(k)?I:M})+(seen(k)?T(x1,y(k)+36,v,{fs:14,a:'middle',w:700}):'')+'</g>';
      const now=k<3&&i===5-k,ok=slope(k);b+='<g class="'+(now?'rd-new':'')+'">'+rect(xr,y(k),bw,rh,ok?mix(O,now?36:16):'none',ok?O:'var(--dim)',{d:!ok,sw:now?2.2:1.2})+T(x2,y(k)+18,k===3?'start':'slope for the '+(k===1?'6':n),{fs:12,a:'middle',fill:ok?I:M})+(ok?T(x2,y(k)+36,k===3?'at the loss':s,{fs:k===3?12.5:14,a:'middle',w:k===3?400:700}):'')+'</g>';
      if(k<3){if(i>=k)b+=PTW.arrow(x1-26,y(k)+rh+3,x1-26,y(k+1)-3,{c:B,w:2})+T(x1-16,y(k)+rh+gap/2+4,opA[k],{fs:12.5,w:600});if(i>=5-k)b+=PTW.arrow(x2-26,y(k+1)-3,x2-26,y(k)+rh+3,{c:O,w:2,dash:true})+T(x2-16,y(k)+rh+gap/2+4,baA[k],{fs:12.5,w:600})}});
    drA.innerHTML=RD.svg(W,y(3)+rh+4,b,'step '+(i+1)+': values '+NA.filter((_,k)=>seen(k)).map(n=>n[0]+' '+n[1]).join(', ')+'; slopes '+NA.filter((_,k)=>k<3&&slope(k)).map(n=>n[0]+' '+n[2]).join(', '))};
  const A=RD.anim({card:'ag-fig-a',ctl:'ag-ctl-a',n:6,ms:5600,label:'Step of the way there and back',list:'ag-sx-a',draw:stepA});

  // section 4: row 'e' through two steps without clearing
  const Q=@@JSON two rounds@@,drB=$('ag-dr-b');
  const stepB=i=>{const W=Math.min(560,RD.width(drB)),lw=W<420?74:120,c=(W-lw-4)/3,h=36,last=i===4,q=Q[i<3?0:1],sc=i<2?Q[0].row:i<4?Q[0]['row after']:Q[1]['row after'],mv=i===2||last;let b='',y=22;ch.forEach((s,j)=>{b+=T(lw+(j+.5)*c,13,"'"+s+"'",{fs:13,a:'middle',w:700,fill:M})});
    const lab=(t,y)=>PTW.wrap(t,lw-6,12.5).map((s,k,a)=>T(2,y+h/2+4.5+(k-(a.length-1)/2)*15,s,{fs:12.5,w:600})).join(''),line=(t,v,col,o)=>{o=o||{};b+=lab(t,y);v.forEach((n,j)=>{const bad=o.bad&&j===2,k=col;b+='<g class="'+(o.now?'rd-new':'')+'">'+rect(lw+j*c+2,y+1,c-4,h-2,n===null?'none':mix(k,o.now||bad?34:16),n===null?'var(--dim)':bad?I:k,{d:n===null,sw:bad?2.6:o.now?2:1.2})+T(lw+(j+.5)*c,y+h/2+5,n===null?'':f4(n),{fs:13.5,a:'middle',w:600})+'</g>'});y+=h+12};
    line('the scores',sc,B,{now:mv});const none=[null,null,null];line('new slopes',i===0?none:q.new,O,{now:i===1||i===3,bad:last});line('table.grad',i===0?none:q.stored,X,{now:i===1||i===3,bad:last});
    if(mv){b+=T(2,y+13,'moved by',{fs:12.5,w:600});sc.forEach((v,j)=>{const d=v-(i===2?Q[0].row:Q[1].row)[j];b+=T(lw+(j+.5)*c,y+13,(d>0?'up ':'down ')+Math.abs(d).toFixed(4),{fs:12.5,a:'middle',w:last&&j===2?700:400})})}y+=26;
    const cap=['Nothing in table.grad yet.','Stored = new, because .grad was empty.','−4 × table.grad, added to each score. The old slopes stay.','Stored = old + new.','For \'s\' the new slope says down; the stored sum moves it up.'][i];b+=PTW.wrap(cap,W-8,12.5).map((s,k)=>T(2,y+8+k*16,s,{fs:12.5,fill:M})).join('');drB.innerHTML=RD.svg(W,y+30,b,'step '+(i+1)+': '+cap)};
  const Bm=RD.anim({card:'ag-fig-b',ctl:'ag-ctl-b',n:5,ms:5600,label:'Step of two updates without clearing',list:'ag-sx-b',draw:stepB});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
