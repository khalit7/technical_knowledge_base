// The figures of lesson 8, 2D: the course's shared drawings (OSW) and 40_js_vp_data.js (VPD, recorded runs and the world's tables).
(function(){
  if(!window.OSW||!window.RD||!window.VPD)return;const $=id=>document.getElementById(id),T=OSW.text,D=VPD,P='var(--c1)',E='var(--c3)',N='var(--c2)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('vp-strip').innerHTML=OSW.strip({lesson:8});$('vp-place').textContent=OSW.place(8);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4}),cross=(x,y)=>line(x-6,y-6,x+6,y+6,R,3)+line(x-6,y+6,x+6,y-6,R,3);
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o));

  // ---- one address, two places; one address, nowhere
  fig('vp-hero',W=>{const g=12,w=(W-g)/2-1;let b='',y=1;
    const row=(head,adr,left,right)=>{b+=T(1,y+13,head,{mono:1,w:700,fs:13});y+=22;b+=rect(1,y,W-2,28,'var(--soft)',L,{rx:5})+mid(W/2,y+18.5,'address '+adr,{w:700,fs:13});y+=28;
      [left,right].forEach(([n,c,does,val],i)=>{const x=1+i*(w+g),m=x+w/2;b+=arr(m,y+1,m,y+20,c)+rect(x,y+22,w,42,mix(c,14),c)+mid(m,y+39,n,{w:700,fs:13})+mid(m,y+56,does,{fill:M});
        if(val!==null)b+=arr(m,y+66,m,y+90,c)+rect(m-34,y+92,68,34,mix(c,32),c,{rx:4,sw:2})+mid(m,y+114.5,val,{w:700,fs:16});
        else b+=line(m,y+66,m,y+84,c,2.4)+cross(m,y+93)+mid(m,y+119,'nothing there: ended',{fill:R,w:700})});y+=142};
    row('two_values.py',D.address.two,['trainer',P,'reads','11'],['evaluator',E,'wrote, reads','22']);
    b+=line(0,y-2,W,y-2,L,1,1);y+=8;
    row('show.py and peek.py',D.address.peek,['trainer',P,'reads','11'],['evaluator',E,'reads',null]);
    return svg(W,y-8,b,'Above: at the same address the trainer finds 11 and the evaluator 22. Below: the trainer finds 11, the evaluator finds nothing and is ended')});

  // ---- 134 leads to 634 and to 34
  fig('vp-two',W=>{const X=a=>1+a/800*(W-2),g=14,u=(W-g)/500,mx=[1,1+300*u+g];let b='';
    [['trainer',P,300,0,'11'],['evaluator',E,200,1,'22']].forEach(([n,c,len,i])=>{const x=mx[i],w=len*u-1,q=x+134*u;b+=T(x,14,n,{fs:13,w:700})+rect(x,22,w,30,mix(c,14),c,{rx:3})+rect(q-2.5,20,5,34,c,'none',{rx:1})+T(x+1,68,'0',{fill:M})+T(x+w,68,len-1,{a:'end',fill:M})+mid(q,68,'134',{w:700})});
    const y=176,qa=mx[0]+134*u,qb=mx[1]+134*u;b+=arr(qa,74,X(634),y-3,P,2.6)+arr(qb,74,X(34),y-3,E,2.6)+rect(1,y,W-2,34,'var(--soft)',M,{rx:3});
    b+=rect(X(634)-3,y-2,6,38,P,'none',{rx:1})+rect(X(34)-3,y-2,6,38,E,'none',{rx:1})+mid(X(634),y+52,'byte 634',{w:700})+mid(X(634),y+69,'holds 11')+T(1,y+52,'byte 34',{w:700})+T(1,y+69,'holds 22')+mid(W*.4,y+22,'the memory: 800 bytes',{fill:M});
    return svg(W,y+78,b,'The trainer\'s address 134 leads to byte 634, which holds 11; the evaluator\'s address 134 leads to byte 34, which holds 22')});

  // ---- the whole small machine, and the look-ups
  const pg=(id,o)=>()=>OSW.draw($(id),'pages',Object.assign({tables:D.tables,frames:8},o,{width:RD.width($(id))}));
  stat.push(pg('vp-eight',{}));
  const who=['','trainer','evaluator','notebook'];
  const aA=RD.anim({card:'vp-fig-a',ctl:'vp-ctl-a',n:4,ms:5200,label:'Who reads address 134',list:'vp-sx-a',draw:i=>pg('vp-dr-a',i?{lit:{who:who[i],page:1},address:134,bytes:100}:{})()});

  // ---- who does what
  fig('vp-who',W=>{const w=Math.min(200,W*.56),m=1+w/2,kx=w+26,kw=W-kx-1;let b='';const box=(y,h,c,t,s,d)=>{b+=rect(1,y,w,h,mix(c,14),c,{sw:d||1.5})+T(11,y+19,t,{fs:13,w:700})+s.map((q,i)=>T(11,y+36+i*16,q,{fs:12.5})).join('')};
    box(1,46,P,'the trainer',['reads address 134']);b+=arr(m,49,m,74,P,4);
    box(77,46,M,'the CPU (its MMU)',['page 1, place 34'],2);b+=arr(m,125,m,150,P,4);
    b+=rect(1,153,w,88,C,P)+T(11,171,"the trainer's table",{fs:13,w:700});[[0,5],[1,6],[2,4]].forEach(([p,f],i)=>{const y=177+i*20;b+=rect(9,y,w-18,18,mix(P,i===1?42:10),P,{rx:3,sw:i===1?2.4:.8})+T(17,y+13.5,'page '+p,{w:i===1?700:400})+T(w-17,y+13.5,'frame '+f,{a:'end',w:i===1?700:400})});
    b+=arr(m,243,m,268,P,4);box(271,46,P,'the memory',['frame 6: byte 634 is 11']);
    b+=rect(kx,77,kw,164,mix(K,14),K,{sw:1.5})+T(kx+9,96,'the kernel',{fs:13,w:700});let p=para(kx+9,115,'writes an entry when a page is first used',kw-16);b+=p.b;let q=para(kx+9,115+p.h+8,'not asked at a read',kw-16,{w:700});b+=q.b;
    b+=arr(kx-1,197,w+4,197,K,2);
    return svg(W,320,b,'The trainer reads address 134; the CPU looks up page 1 in the trainer\'s table, finds frame 6, and reads byte 634. The kernel only writes the table')});

  // ---- the way to a segmentation fault
  fig('vp-seg',W=>{let y=1,b='';const box=(c,t,s,o)=>{const p=para(12,y+38,s,W-26),h=p.h+(s?31:30);b+=rect(1,y,W-2,h,mix(c,(o||{}).p||14),c,{sw:(o||{}).sw||1.3})+T(12,y+20,t,{fs:13,w:700})+p.b;y+=h},go=(t,c)=>{b+=arr(22,y+2,22,y+28,c||M,2.6)+T(36,y+20,t,{w:600});y+=31};
    box(P,'the program uses an address','');go('every time',P);
    box(P,'the CPU: is there an entry, and does it allow this?','yes: the access is done, nobody notices');go('no',R);
    box(K,'the kernel: did I promise this address, for this use?','yes: it puts the entry right, and the program tries again (lesson 9)');go('no',R);
    box(K,'the kernel sends signal 11, SIGSEGV','the process ends');go('its parent, the shell, is told',M);
    box(M,'the shell prints: Segmentation fault','exit code 139 = 128 + 11');
    return svg(W,y+2,b,'The CPU refuses when there is no entry or it forbids the access; the kernel checks what it promised; if nothing, it sends SIGSEGV and the shell prints Segmentation fault')});

  // ---- two entries, two refusals
  fig('vp-marks',W=>{let y=1,b='';const row=(prog,c,t,ent,no,num)=>{b+=T(1,y+14,prog,{mono:1,w:700,fs:13})+T(W-1,y+14,t,{a:'end',fs:12.5});y+=22;const w=(W-2)/ent.length;ent.forEach(([k,v],i)=>{const bad=i===no,off=v==='';b+=rect(1+i*w,y,w-4,46,off?'none':bad?mix(R,24):mix(c,12),bad?R:off?L:c,{rx:4,sw:bad?2.4:1.1,d:off})+mid(1+i*w+(w-4)/2,y+18,k,{fill:M,fs:12})+mid(1+i*w+(w-4)/2,y+36,off?'-':v,{w:700,fs:13})});y+=66;b+=T(1,y,num,{w:600,fs:12.5});y+=24};
    row('peek.py',E,'reads',[['present','no'],['write',''],['execute',''],['user','']],0,'error 4: a program (4), a read, no entry');
    row('read_only',P,'writes',[['present','yes'],['write','no'],['execute','no'],['user','yes']],1,'error 7: a program (4), a write (2), an entry (1)');
    return svg(W,y-14,b,'peek.py reads a page without an entry: error 4. read_only writes to a page that is present but has no write mark: error 7')});

  // ---- the tree by hand
  fig('vp-treefig',W=>{const w=Math.min(104,(W-40)/3),gx=(W-3*w-2)/2,rh=21,x0=1,x1=1+w+gx,x2=1+2*(w+gx),top=52;let b=rect(1,1,W-2,30,'var(--soft)',L,{rx:5})+mid(W/2,20.5,'9,734 = 9 | 7 | 34',{w:700,fs:14});
    const lst=(x,y,t,ent,n)=>{b+=T(x,y-6,t,{fs:12.5,w:700});for(let i=0;i<10;i++){const v=ent[i],on=n===i;b+=rect(x,y+i*rh,w,rh-2,v===undefined?'none':mix(P,on?42:14),v===undefined?L:P,{rx:3,sw:on?2.6:1})+T(x+6,y+i*rh+14.5,i,{w:on?700:400,fill:v===undefined?M:I})+(v!==undefined?T(x+w-6,y+i*rh+14.5,v,{a:'end',w:on?700:600}):'')}};
    lst(x0,top,'top list',{0:'list A',9:'list B'},9);
    lst(x1,top,'list A',{0:'frame 5',1:'frame 6',2:'frame 4'});lst(x1,top+10*rh+34,'list B',{7:'frame 2'},7);
    const ym=top+rh*9.5-1,yb=top+10*rh+34;b+='<path d="M'+r1(x0+w)+' '+r1(top+rh*.5-1)+'H'+r1(x1-2)+'" stroke="'+M+'" stroke-width="1.6" fill="none"/>'+'<path d="M'+r1(x0+w)+' '+r1(ym)+'h'+r1(gx/2)+'V'+r1(yb+8)+'" stroke="'+P+'" stroke-width="3" fill="none"/>'+arr(x0+w+gx/2-1,yb+8,x1-1,yb+8,P,3);
    const y7=yb+7.5*rh-1;b+=arr(x1+w,y7,x2-2,y7,P,3)+rect(x2,y7-24,w,48,mix(P,30),P,{sw:2})+mid(x2+w/2,y7-5,'frame 2',{w:700})+mid(x2+w/2,y7+13,'byte 234');
    const p=para(1,yb+30,'8 more lists: never made',w-4,{fill:M});b+=p.b;
    return svg(W,yb+10*rh+4,b,'Address 9,734: digit 9 in the top list leads to list B, digit 7 there to frame 2, place 34: byte 234')});

  // ---- the walk by hand: 3 rows, 4 columns, a TLB with two places
  const run=o=>{const t=[],s=[];o.forEach(p=>{const k=t.indexOf(p),hit=k>=0;if(hit)t.splice(k,1);else if(t.length===2)t.shift();t.push(p);s.push({p:p,hit:hit,t:t.slice()})});return s};
  const RW=[...Array(12)].map((_,i)=>[Math.floor(i/4),i%4]),CO=[...Array(12)].map((_,i)=>[i%3,Math.floor(i/3)]),SR=run(RW.map(q=>q[0])),SC=run(CO.map(q=>q[0]));
  window.VP_TLB={rows:SR.filter(q=>!q.hit).length,columns:SC.filter(q=>!q.hit).length};
  const ST=[['row',1],['row',4],['row',12],['col',2],['col',3],['col',12]];
  const dB=i=>{const el=$('vp-dr-b'),W=RD.width(el),[o,n]=ST[i],A=o==='row'?RW:CO,S=o==='row'?SR:SC,lw=56,cw=Math.min(66,(W-lw-4)/4),ch=36;let b=T(1,15,o==='row'?'row by row':'column by column',{fs:14,w:700})+T(W-1,15,n+(n>1?' reads':' read'),{a:'end',w:600,fs:13});
    for(let r=0;r<3;r++){b+=T(1,26+r*(ch+6)+22,'page '+r,{w:600});for(let c=0;c<4;c++){const k=A.findIndex(q=>q[0]===r&&q[1]===c),dn=k<n,h=S[k].hit,col=dn?(h?G:N):L;b+=rect(lw+c*cw,26+r*(ch+6),cw-4,ch,dn?mix(col,h?24:58):C,col,{rx:4,sw:k===n-1?2.8:1.2,c:k===n-1?'rd-new':''})+(dn?mid(lw+c*cw+(cw-4)/2,26+r*(ch+6)+23.5,k+1,{w:700,fs:13.5}):'')}}
    let y=170;b+=T(1,y,'the TLB now, two places:',{w:600});const t=S[n-1].t;for(let k=0;k<2;k++){const nw=t[k]===S[n-1].p;b+=rect(1+k*96,y+8,88,30,t[k]===undefined?'none':mix(M,nw?34:12),M,{rx:4,sw:nw?2.4:1.2,d:t[k]===undefined})+mid(45+k*96,y+28,t[k]===undefined?'empty':'page '+t[k],{w:nw?700:400})}
    const mi=S.slice(0,n).filter(q=>!q.hit).length;b+=T(1,y+62,'look-ups so far: '+mi,{fs:15,w:700})+rect(1,y+73,12,12,mix(N,58),N,{rx:2})+T(18,y+83.5,'needed a look-up')+rect(136,y+73,12,12,mix(G,24),G,{rx:2})+T(153,y+83.5,'the TLB knew the page');
    el.innerHTML=svg(W,y+92,b,(o==='row'?'Row by row':'Column by column')+' after '+n+' reads: '+mi+' look-ups')};
  const aB=RD.anim({card:'vp-fig-b',ctl:'vp-ctl-b',n:6,draw:dB,ms:5200,label:'Step of the two walks',list:'vp-sx-b'});

  // ---- the reach, counted
  fig('vp-reach',W=>{const x0=34,x9=W-14,H=206,y0=H-44,Y=v=>14+(1-v/100)*(y0-14),lg=Math.log2,X=p=>x0+(lg(p)-9.5)/(17.3-9.5)*(x9-x0),q=D.reach.filter(d=>d[0]>=1024);let b='';
    [0,50,100].forEach(v=>{b+=line(x0,Y(v),x9,Y(v),L)+T(x0-5,Y(v)+4,v,{a:'end',fill:M})});b+=line(X(4096),8,X(4096),y0,R,1.6,1)+T(X(4096)-6,20,'reach',{a:'end',fill:R,w:600});
    b+='<path d="'+q.map((d,i)=>(i?'L':'M')+r1(X(d[0]))+' '+r1(Y(d[1]))).join('')+'" fill="none" stroke="'+P+'" stroke-width="2.4"/>'+q.map(d=>'<circle cx="'+r1(X(d[0]))+'" cy="'+r1(Y(d[1]))+'" r="4" fill="'+P+'"/>').join('');
    [[1024,'4 MB'],[4096,'17 MB'],[16384,'67 MB'],[131072,'537 MB']].forEach(([p,m])=>{b+=mid(Math.min(X(p),W-24),y0+16,m,{fill:M})});
    return svg(W,H,b+mid((x0+x9)/2,H-8,'memory read in shuffled order',{fill:M}),'Look-ups among 100 reads: '+q.map(d=>Math.round(d[1])+' with '+OSW.num(d[0])+' pages').join(', '))});

  // ---- 512 entries, or one
  fig('vp-hugefig',W=>{const g=16,w=(W-g)/2-1,H=276;let b='';[0,1].forEach(i=>{const x=1+i*(w+g),m=x+w/2;b+=mid(m,14,i?'huge page':'ordinary pages',{fs:13,w:700})+rect(x,24,w,38,mix(K,16),K)+mid(m,40,'third list',{w:600})+mid(m,55,'one entry',{fill:M});
      if(!i){b+=arr(m,64,m,86,K)+rect(x,89,w,56,mix(K,16),K)+mid(m,106,'fourth list',{w:600})+mid(m,121,'512 entries',{w:700});for(let k=0;k<12;k++)b+=rect(x+8+k*(w-16)/12,128,(w-16)/12-2,10,mix(P,40),P,{rx:1,sw:.8});
        for(let k=0;k<6;k++){const u=x+8+(k*2+.5)*(w-16)/12,v=x+([2,0,4,1,5,3][k]+.5)*w/6;b+=line(u,139,v,174,M,1.2)}for(let r=0;r<2;r++)for(let k=0;k<6;k++)b+=rect(x+k*w/6+2,176+r*24,w/6-4,20,mix(P,24),P,{rx:2});b+=mid(m,240,'512 frames of 4,096')+mid(m,262,'512 places in the TLB',{w:700})}
      else b+=arr(m,64,m,172,K)+rect(x+2,176,w-4,44,mix(P,24),P,{rx:2})+mid(m,203,'one piece',{w:600})+mid(m,240,'2,097,152 bytes')+mid(m,262,'1 place in the TLB',{w:700})});
    return svg(W,H,b,'Ordinary pages: a third-list entry, a fourth list with 512 entries, 512 frames. Huge page: one entry, one piece of 2,097,152 bytes')});

  // ---- the map
  fig('vp-mapfig',W=>{const Q=D.maps.slice().reverse(),nm={'[stack]':'the stack','[heap]':'the heap','-':'no name: here lies our number'};let y=18,b=T(1,11,'high addresses',{fill:M});
    Q.forEach(([r,p,n],i)=>{const [lo,hi]=r.split('-'),x=p.includes('x'),c=x?K:n==='-'?P:N,s=parseInt(hi,16)-parseInt(lo,16);b+=rect(1,y,W-2,48,mix(c,n==='-'?26:13),c,{rx:5,sw:n==='-'?2.2:1.2})+T(11,y+19,nm[n]||(n.includes('libc')?'the C library':'the program python3.13'),{fs:13,w:700})+T(W-11,y+19,p,{a:'end',mono:1,w:700,fs:13})+T(11,y+38,'from 0x'+lo.replace(/^0+/,''),{mono:1,fs:12})+T(W-11,y+38,OSW.num(s/1024)+' KiB',{a:'end',fill:M});y+=48;
      if(i<4){const big=i===0||i===2;b+=line(W/2,y+2,W/2,y+(big?30:12),M,2,1)+(big?T(W/2+10,y+20,'nothing here',{fill:M}):'');y+=big?33:15}});
    return svg(W,y+16,b+T(1,y+14,'low addresses',{fill:M}),'From high to low: the stack, the C library, the range with our number, the heap, the program')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
