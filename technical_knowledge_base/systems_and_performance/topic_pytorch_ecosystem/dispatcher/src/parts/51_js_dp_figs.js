// The figures of lesson 9, 2D, with the course's shared drawings (PTW). Every number stands in lesson9/l9.json (checked by lesson9/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',V='var(--c4)',r1=x=>Math.round(x*10)/10;
  $('dp-strip').innerHTML=PTW.strip({lesson:9});$('dp-place').textContent=PTW.place(9);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const box=(x,y,w,h,c,t,o)=>{o=o||{};const l=t.length,y0=y+h/2-(l-1)*8+4.5;return rect(x,y,w,h,o.plain?'var(--card)':mix(c,o.p||18),c,o)+t.map((s,i)=>T(x+w/2,y0+i*16,s,{fs:i?12.5:13.5,a:'middle',w:i?400:700,fill:i&&!o.ink?M:I})).join('')};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};

  // section 1
  fig('dp-f-names',W=>{const w=(W-4-20)/3,n=W<420,hh=n?100:66,X=k=>2+k*(w+10);let b=box(2,2,W-4,34,I,['a + b'],{plain:1})+PTW.arrow(W/2,38,W/2,56,{c:I})+box(2,60,W-4,42,M,['aten::add.Tensor','one name']);
    [[B,'CPU',['1 + 10, 2 + 20'],['numbers in','ordinary memory']],[V,'CUDA',['starts a program','on the card'],['numbers on','an NVIDIA card']],[G,'SparseCPU',['compares places,','then adds'],['zeros','not stored']]].forEach(([c,k,d,u],i)=>{const x=X(i);b+=PTW.arrow(x+w/2,104,x+w/2,128,{c})+rect(x,132,w,hh,mix(c,18),c)+T(x+w/2,152,k,{fs:13.5,a:'middle',w:700});
      const dl=n&&i===0?['1 + 10,','2 + 20']:d.flatMap(s=>PTW.wrap(s,w-6,12));dl.forEach((s,j)=>{b+=T(x+w/2,174+j*15,s,{fs:12,a:'middle'})});
      u.flatMap(s=>PTW.wrap(s,w-4,12)).forEach((s,j)=>{b+=T(x+w/2,150+hh+j*15,s,{fs:12,a:'middle',fill:M})})});
    return PTW.svg(W,hh+(n?198:182),b,'The one name aten::add.Tensor leads to three kernels: CPU, CUDA and SparseCPU')});

  // section 2: the keys as labels; empty places keep the rows level
  fig('dp-f-tags',W=>{const four=W>=470,cols=four?4:2,w=(W-4-(cols-1)*10)/cols,A=[['AutocastCPU',M,1],['AutogradCPU',V],['ADInplaceOrView',M],['CPU',B]];let b='';
    [['a','float32',A],['whole','int64',A],['sparse','zeros not stored',[A[0],A[1],A[2],['SparseCPU',G]]],['made_inside','inference_mode',[A[0],null,null,A[3]]]].forEach(([n,d,k],i)=>{const x=2+(i%cols)*(w+10),y=Math.floor(i/cols)*206;b+=T(x+w/2,y+14,n,{fs:14,a:'middle',w:700})+T(x+w/2,y+31,d,{fs:12,a:'middle',fill:M});
      k.forEach((q,j)=>{const yy=y+40+j*37;b+=q?rect(x,yy,w,30,q[2]?'var(--card)':mix(q[1],20),q[1],{d:q[2]})+T(x+w/2,yy+19.5,q[0],{fs:12,a:'middle',w:600,fill:q[2]?M:I}):T(x+w/2,yy+19,'no key',{fs:12,a:'middle',fill:M})})});
    return PTW.svg(W,four?192:398,b,'Keys of four tensors: a and whole carry the same four; sparse has SparseCPU in place of CPU; made_inside has only AutocastCPU and CPU')});

  // section 3: the row of _softmax, two look-ups
  fig('dp-f-look',W=>{const w=(W-4)/4,X=k=>2+k*w,R=['AutogradCPU','SparseCPU','CUDA','CPU'];let b=T(2,14,'keys of the tensor',{fs:12.5,fill:M});
    b+=box(X(0)+w*.1,24,w*1.8-4,44,O,['sparse','backend SparseCPU'],{ink:1})+box(X(2)+w*.35,24,w*1.65-2,44,B,['whole','backend CPU'],{ink:1});
    b+=PTW.arrow(X(1)+w*.5,70,X(1)+w/2,120,{c:O,w:2})+PTW.arrow(X(3)+w/2,70,X(3)+w/2,120,{c:B,w:2})+T(2,102,'the row of',{fs:12.5,fill:M})+T(2,118,'_softmax',{fs:13,w:700});
    R.forEach((k,j)=>{const on=j===1?O:j===3?B:L;b+=rect(X(j)+2,124,w-4,56,j===1?'var(--card)':mix(j===3?B:M,j===3?22:9),on,{d:j===1,sw:on===L?1:2.2})+T(X(j)+w/2,144,W<420?k.replace('AutogradCPU','Autograd'):k,{fs:W<420?11.5:12.5,a:'middle',w:600})+T(X(j)+w/2,165,j===1?'empty':'kernel',{fs:13,a:'middle',fill:j===1?O:M,w:j===1?700:400})});
    b+=PTW.arrow(X(1)+w/2,183,X(1)+w/2,204,{c:O,w:2})+PTW.arrow(X(3)+w/2,183,X(3)+w/2,204,{c:B,w:2});
    b+=box(X(0)+6,208,2*w-14,48,O,['nothing to run','stop: "Could not run"'],{plain:1})+box(X(2)+8,208,2*w-10,48,B,['the kernel starts','then sees int64, refuses'],{plain:1});return PTW.svg(W,262,b,'The sparse tensor meets an empty slot; the tensor of whole numbers meets the CPU kernel')});

  // section 4: a + b and w + b, step by step
  const dr=$('dp-dr-a'),K=['AutocastCPU','AutogradCPU','ADInplaceOrView','CPU'],step=i=>{const W=Math.min(620,RD.width(dr)),cw=(W-18)/2;let b='';
    [0,1].forEach(m=>{const x=2+m*(cw+14),c=x+cw/2,nw=k=>i===k?' class="rd-new"':'';b+=rect(x,2,cw,42,i===0?mix(I,8):'var(--card)',I,{sw:i===0?2:1.1})+T(c,20,m?'w + b':'a + b',{fs:14.5,a:'middle',w:700})+T(c,37,m?'w is marked':'nothing marked',{fs:12,a:'middle',fill:m?O:M});
      K.forEach((k,j)=>{const y=62+j*58,at={2:1,3:2,4:3,5:1}[i]===j,seen=i>=1,done=(j===1&&i>2)||(j===2&&i>3)||(j===3&&i>4),col=j===0?M:j===1?V:j===2?M:B;if(!seen){b+=rect(x,y,cw,48,'var(--card)',L,{d:1})+T(c,y+29,'?',{fs:14,a:'middle',fill:M});return}
        b+=rect(x,y,cw,48,j===0?'var(--card)':mix(col,at?30:done?16:8),at?I:j===0?L:col,{d:j===0,sw:at?2.6:1.1})+T(c,y+19,k,{fs:13,a:'middle',w:700,fill:j===0?M:I});
        const t=j===0?['asleep',M]:j===1&&i===2?(m?['marked? yes',O]:['marked? no',M]):j===1&&i>2&&i<5?['waits for the result',M]:j===1&&i===5?(m?['adds the note',O]:['nothing to add',M]):j===2&&i>=3?['passed',M]:j===3&&i>=4?['1 + 10, 2 + 20',I]:null;
        if(t)b+=T(c,y+37,t[0],{fs:12.5,a:'middle',fill:t[1],w:t[1]===O?700:400})});
      if(i>=2)b+='<g'+nw(2)+'>'+PTW.arrow(x+9,46,x+9,118,{c:I,w:2})+'</g>';if(i>=3)b+='<g'+nw(3)+'>'+PTW.arrow(x+9,170,x+9,i>=4?234:176,{c:I,w:2})+'</g>';
      if(i>=4)b+='<g'+nw(4)+'>'+T(c,304,'[11, 22]',{fs:15,a:'middle',w:700})+'</g>';if(i===5)b+='<g class="rd-new">'+T(c,323,m?'grad_fn: AddBackward0':'no grad_fn',{fs:12.5,a:'middle',w:m?700:400,fill:m?O:M})+PTW.arrow(x+cw-9,234,x+cw-9,172,{c:m?O:M,w:2})+'</g>'});
    const s=['one name, two tensors','the keys of both tensors together','first stop: the autograd kernel','called again, for the keys below','second stop: the CPU kernel adds','back through the first stop'][i];dr.innerHTML=PTW.svg(W,350,b+T(2,346,(i+1)+'. '+s,{fs:13,fill:M}),'step '+(i+1)+': '+s)};
  const A=RD.anim({card:'dp-fig-a',ctl:'dp-ctl-a',n:6,ms:5200,label:'Step of the call',list:'dp-sx-a',draw:step});

  // section 5: recipes and pieces
  fig('dp-f-pieces',W=>{const w=Math.min(190,W*.42),x2=W-w-2;let b=T(2,14,'you call',{fs:12.5,fill:M})+T(x2,14,'these run',{fs:12.5,fill:M}),y=24;
    [['softmax',['_softmax']],['linear',['t','addmm']],['cross_entropy',['_log_softmax','nll_loss_forward']],['relu',['relu']]].forEach(([n,p])=>{const h=p.length*40-8,own=n==='relu';b+=box(2,y+h/2-16,w,32,own?B:V,[n],{plain:!own,d:!own});p.forEach((q,j)=>{b+=box(x2,y+j*40,w,32,B,[q])+PTW.arrow(w+6,y+h/2,x2-4,y+j*40+16,{c:own?B:V})});y+=h+20});
    return PTW.svg(W,y-8,b,'softmax calls _softmax; linear calls t and addmm; cross_entropy calls _log_softmax and nll_loss_forward; relu runs itself')});

  // section 5: softmax and _softmax, two tables, stop by stop
  const dw=$('dp-dr-w'),walk=i=>{const W=Math.min(620,RD.width(dw)),g=W<420?22:34,cw=(W-4-g)/2,X=[2,2+cw+g],inf=i===5,Y=[62,132,202],h=52;let b='';const nw=k=>i===k&&!inf?' class="rd-new"':'';
    [['softmax','what you call'],['_softmax','the piece']].forEach(([n,d],m)=>{const on=m===0||i>=1;b+=rect(X[m],2,cw,40,on?mix(m?B:V,10):'var(--card)',on?(m?B:V):L,{d:!on})+T(X[m]+cw/2,19,n,{fs:14,a:'middle',w:700,fill:on?I:M})+T(X[m]+cw/2,35,d,{fs:12,a:'middle',fill:M})});
    const cell=(m,j,t,c,at,pl)=>{b+=rect(X[m],Y[j],cw,h,pl?'var(--card)':mix(c,at?32:14),at?I:pl?L:c,{d:pl,sw:at?2.6:1.1})+T(X[m]+cw/2,Y[j]+21,['AutogradCPU','Python (the mode)','CPU'][j],{fs:13,a:'middle',w:700,fill:pl?M:I})+T(X[m]+cw/2,Y[j]+40,t,{fs:12.5,a:'middle',fill:pl?M:I})};
    if(!inf){cell(0,0,i?'composite code':'?',V,i<2,0);cell(0,1,'not reached',M,0,1);cell(0,2,'not reached',M,0,1);cell(1,0,i>=2?'autograd kernel':'?',V,i===2,i<2);cell(1,1,i>=3?'writes _softmax':'?',O,i===3,i<3);cell(1,2,i>=4?'computes':'?',B,i===4,i<4);
      b+='<g'+nw(0)+'>'+PTW.arrow(X[0]+cw/2,43,X[0]+cw/2,59,{c:I,w:2})+'</g>';if(i>=1)b+='<g'+nw(1)+'>'+PTW.arrow(X[0]+cw+1,Y[0]+h/2,X[1]-3,24,{c:V,w:2})+'</g>';if(i>=2)b+='<g'+nw(2)+'>'+PTW.arrow(X[1]+cw/2,43,X[1]+cw/2,59,{c:I,w:2})+'</g>';if(i>=3)b+='<g'+nw(3)+'>'+PTW.arrow(X[1]+cw/2,Y[0]+h+1,X[1]+cw/2,Y[1]-3,{c:I,w:2})+'</g>';if(i>=4)b+='<g'+nw(4)+'>'+PTW.arrow(X[1]+cw/2,Y[1]+h+1,X[1]+cw/2,Y[2]-3,{c:I,w:2})+'</g>'}
    else{cell(0,0,'asleep',M,0,1);cell(1,0,'asleep',M,0,1);cell(0,1,'writes softmax',O,1,0);cell(0,2,'composite code',V,0,0);cell(1,1,'asleep',M,0,1);cell(1,2,'computes',B,0,0);b+=PTW.arrow(X[0]+9,43,X[0]+9,Y[1]-3,{c:I,w:2})+PTW.arrow(X[0]+cw/2,Y[1]+h+1,X[0]+cw/2,Y[2]-3,{c:I,w:2})+PTW.arrow(X[0]+cw+1,Y[2]+h/2,X[1]-3,Y[2]+h/2,{c:V,w:2})}
    const s=['the call of softmax starts at the top','composite code: it calls _softmax','a new call, from the top again','the mode writes the name down','the CPU kernel computes the shares','inference_mode: softmax arrives whole'][i];dw.innerHTML=PTW.svg(W,284,b+T(2,278,(i+1)+'. '+s,{fs:13,fill:M}),'step '+(i+1)+': '+s)};
  const A2=RD.anim({card:'dp-fig-w',ctl:'dp-ctl-w',n:6,ms:5600,label:'Step of the softmax call',list:'dp-sx-w',draw:walk});

  // section 6: three bars
  fig('dp-f-fill',W=>{const N=3129,D=[['CPU',[1085,1114,740,190]],['CUDA',[1281,967,740,141]],['SparseCPU',[176,1042,743,1168]]],C=[B,G,V,O],w=W-4;let b='';D.forEach(([k,v],i)=>{const y=i*66;b+=T(2,y+15,'slot '+k,{fs:13.5,w:700});let x=2;v.forEach((n,j)=>{const q=w*n/N;b+=rect(x,y+22,q,30,j===3?'var(--card)':mix(C[j],34),C[j],{rx:0,d:j===3});if(q>36)b+=T(x+q/2,y+42,n.toLocaleString('en-US'),{fs:12.5,a:'middle',w:600});x+=q})});
    ['own kernel','one kernel for all backends','composite code','empty'].forEach((t,j)=>{const x=W<440?2:2+(j%2)*W*.42,y=W<440?204+j*20:204+Math.floor(j/2)*20;b+=rect(x,y,13,13,j===3?'var(--card)':mix(C[j],34),C[j],{rx:2,d:j===3})+T(x+20,y+11,t,{fs:12.5})});
    return PTW.svg(W,W<440?286:246,b,'Slots of 3,129 operators by what stands in them, for CPU, CUDA and SparseCPU')});

  // section 7: the recorded stops
  fig('dp-f-two',W=>{const w=(W-18)/2,h=42,g=18;let b='';[['whole',B,[['softmax','the call'],['composite code','a recipe'],['_softmax','the operator'],['autograd kernel','of _softmax'],['CPU kernel','found'],W<460?['..._kernel_impl','no code for int64']:['softmax_lastdim_kernel_impl','no code for int64']]],['sparse',G,[['softmax','the call'],['composite code','a recipe'],['_softmax','the operator'],['autograd kernel','of _softmax'],['SparseCPU slot','empty']]]].forEach(([n,c,l],m)=>{const x=2+m*(w+14);b+=T(x+w/2,14,n,{fs:14,a:'middle',w:700});
      l.forEach((t,j)=>{const y=24+j*(h+g),end=j===l.length-1;b+=box(x,y,w,h,end?O:c,t,{plain:end&&m,d:end&&m,sw:end?2.2:1.1,ink:end})+(j?PTW.arrow(x+w/2,y-g+1,x+w/2,y-3,{c:end?O:c}):'')});const y=24+l.length*(h+g);b+=T(x+w/2,y+2,m?'never found':'found, and refused',{fs:14,a:'middle',w:700,fill:O})});
    return PTW.svg(W,396,b,'The call with whole numbers reaches the CPU kernel, which has no code for int64; the call with the sparse tensor ends at an empty slot')});

  // section 8: bars
  fig('dp-f-calls',W=>{const P=[['view',35],['t',17],['_unsafe_view',17],['transpose',16],['split',4]],Q=[['addmm',16],['add',9],['layer norm',9],['attention',4],['gelu',4],['mm',1],['_log_softmax',1],['nll_loss',1]],lw=106,u=(W-lw-40)/35;let b='',y=0;const row=(l,c,p)=>l.forEach(([n,v])=>{b+=T(lw-8,y+15,n,{fs:12.5,a:'end'})+rect(lw,y+3,Math.max(2,v*u),16,mix(c,p),c,{rx:2})+T(lw+v*u+7,y+16,v,{fs:12.5,w:700});y+=23});
    b+=T(2,14,'only a new note: 89',{fs:13,w:700});y=22;row(P,B,18);y+=22;b+=T(2,y-6,'arithmetic: 45',{fs:13,w:700});y+=2;row(Q,B,80);y+=22;b+=T(2,y-6,'the rest: 3',{fs:13,w:700});y+=2;row([['embedding',2],['arange',1]],M,30);return PTW.svg(W,y+4,b,'137 calls: 89 only write a new note, 45 do arithmetic, 3 others')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();A2.redraw()});
})();
