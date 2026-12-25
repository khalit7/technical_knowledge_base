// The figures of lesson 16, 2D, with the course's shared drawings (PTW). Measured numbers come from window.TCD (lesson16/build_data.py --figures).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10,num=v=>Math.round(v).toLocaleString('en-US');
  $('tc-strip').innerHTML=PTW.strip({lesson:16});$('tc-place').textContent=PTW.place(16);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const down=(x,y1,y2,c)=>'<path d="M'+r1(x)+' '+r1(y1)+'V'+r1(y2-6)+'" stroke="'+(c||'var(--ink)')+'" stroke-width="1.6"/><path d="M'+r1(x-4.5)+' '+r1(y2-8)+'h9l-4.5 8z" fill="'+(c||'var(--ink)')+'"/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(600,RD.width(el)))})};
  const V=[['x',['1','2','3','4'],B],['a',['3','6','9','12'],O],['b',['4','7','10','13'],O],['result',['2','3.5','5','6.5'],B]],OP=['times 3','plus 1','divided by 2'];
  // a row of four numbers in memory; on: how many are filled
  const row=(W,y,k,on)=>{const x0=60,cw=(W-x0-4)/4,[n,v,c]=V[k];let b=T(2,y+21,n,{fs:14,w:700});for(let i=0;i<4;i++){const f=i<on;b+='<g>'+rect(x0+i*cw+2,y,cw-4,32,f?mix(c,24):'none',f?c:L,{d:!f})+(f?T(x0+i*cw+cw/2,y+21,v[i],{fs:14,a:'middle',w:600}):'')+'</g>'}return b};
  const cx=(W,i)=>60+(i+.5)*(W-64)/4;

  // section 1: three loops, everything filled
  fig('tc-f-eager',W=>{let b='';for(let k=0;k<4;k++){b+=row(W,k*74,k,4);if(k<3){for(let i=0;i<4;i++)b+=down(cx(W,i),k*74+34,k*74+72,M);b+=T(2,k*74+58,(k+1)+'. '+OP[k].replace('divided by','by'),{fs:13,fill:M})}}
    return PTW.svg(W,258,b,'x 1 2 3 4, times 3 gives a 3 6 9 12, plus 1 gives b 4 7 10 13, by 2 gives 2, 3.5, 5, 6.5; each row is written to memory')});

  // section 2: the function on the left, the list on the right
  const da=$('tc-dr-a'),SRC=['def line(x):','    a = x * 3','    b = a + 1','    return b / 2'],LST=[['multiply','x, 3','a'],['add','a, 1','b'],['divide','b, 2','result']];
  const drawA=i=>{const W=Math.min(600,RD.width(da)),nar=W<430,lw=nar?W-4:W*.4,rx=nar?2:W*.45,rw=nar?W-4:W*.55-4,ry=nar?152:0;let b=T(2,16,'Python',{fs:13,fill:M,w:600});
    SRC.forEach((s,k)=>{const on=k===i&&i<4;b+=rect(2,24+k*28,lw,25,on?mix(B,22):'var(--soft)',on?B:L)+'<text x="10" y="'+(41+k*28)+'" font-size="13" font-family="ui-monospace,Menlo,Consolas,monospace" fill="var(--ink)" xml:space="preserve">'+s+'</text>'});
    b+=T(rx,ry+16,i===4?'the list, finished':'the list, and the notes',{fs:13,fill:M,w:600});
    b+=rect(rx,ry+24,rw,25,mix(B,14),B)+T(rx+8,ry+41,'x comes in',{fs:13})+T(rx+rw-8,ry+41,'(4,) float32',{fs:12,a:'end',fill:M});
    LST.forEach(([o,n,r],k)=>{const y=ry+52+k*28,on=i>k;b+=(on?'<g class="'+(i===k+1?'rd-new':'')+'">':'<g>')+rect(rx,y,rw,25,on?mix(G,16):'none',on?G:L,{d:!on})+(on?T(rx+8,y+17,o+' '+n,{fs:13,w:600})+T(rx+rw-8,y+17,r+': (4,) float32',{fs:12,a:'end',fill:M}):'')+'</g>'});
    const H=ry+140;if(i===4)b+='<g class="rd-new">'+T(rx,H+20,'to the compiler, then used in every call',{fs:13,w:600,fill:G})+'</g>';
    da.innerHTML=PTW.svg(W,H+28,b,'Step '+(i+1)+': '+Math.min(i,3)+' operations on the list')};
  const A=RD.anim({card:'tc-fig-a',ctl:'tc-ctl-a',n:5,ms:4400,list:'tc-sx-a',label:'Step',draw:drawA});

  // section 3: six calls against the versions kept; res: for each version tried, -1 fits, else the column that fails
  const db=$('tc-dr-b'),VER=[['4 numbers','float32','False'],['any size','float32','False'],['any size','float64','False'],['any size','float32','True']];
  const CALL=[['4 numbers','float32','twice=False',0,{}],['4 other numbers','float32','twice=False',null,{0:-1}],['6 numbers','float32','twice=False',1,{0:0}],['4 numbers','float64','twice=False',2,{0:1,1:1}],['4 numbers','float32','twice=True',3,{0:2,1:2,2:1}],['4 numbers','float32','twice=False',null,{3:2,2:1,1:-1}]];
  const drawB=i=>{const W=Math.min(600,RD.width(db)),[n,d,t,made,res]=CALL[i],x0=W<400?24:78,cw=(W-x0-4)/3;let b=T(2,16,'Call '+(i+1)+': '+n+', '+d+', '+t,{fs:W<400?13:14.5,w:700});
    ['size','dtype','twice'].forEach((h,k)=>b+=T(x0+cw*(k+.5),44,h,{fs:12.5,a:'middle',fill:M}));
    VER.forEach((v,k)=>{const y=52+k*42,there=CALL.slice(0,i+1).some(c=>c[3]===k),isNew=made===k,f=res[k];b+=T(2,y+22,W<400?String(k+1):'version '+(k+1),{fs:13,fill:there?'var(--ink)':M,w:there?600:400});
      v.forEach((s,j)=>{const c=!there?L:isNew?B:f===-1?G:f===j?X:L,hot=there&&(isNew||f===-1||f===j);b+=(isNew?'<g class="rd-new">':'<g>')+rect(x0+j*cw+2,y,cw-4,34,hot?mix(c,20):'none',c,{d:!there})+(there?T(x0+(j+.5)*cw,y+22,s,{fs:W<400?12:13,a:'middle'}):'')+'</g>'})});
    const say=made===0?'nothing kept yet: read':made!==null?'no version fits: read again':'version '+(i===1?1:2)+' fits: run it';b+=T(2,244,say,{fs:14,w:700,fill:made===null?G:B});
    db.innerHTML=PTW.svg(W,252,b,'Call '+(i+1)+': '+say)};
  const Bn=RD.anim({card:'tc-fig-b',ctl:'tc-ctl-b',n:6,ms:5200,list:'tc-sx-b',label:'Call',draw:drawB});

  // section 4: eager loop by loop, then fused number by number
  const dc=$('tc-dr-c'),CNT=[[4,4],[8,8],[12,12],[1,1],[4,4]];
  const drawC=i=>{const W=Math.min(600,RD.width(dc)),f=i>2,m=i===3?1:4;let b=T(2,16,f?'fused: one loop':'eager: loop '+(i+1)+' of 3',{fs:14.5,w:700});
    const y=k=>28+k*66,have=k=>f?(k===0?4:k===3?m:0):(k<=i+1?4:0);
    for(let k=0;k<4;k++){const gone=f&&(k===1||k===2);if(gone){b+=T(2,y(k)+21,V[k][0],{fs:14,fill:M});for(let j=0;j<m;j++)b+=T(cx(W,j)+10,y(k)+21,V[k][1][j],{fs:13,fill:M})}else b+=(!f&&k===i+1||f&&k===3?'<g class="rd-new">':'<g>')+row(W,y(k),k,have(k))+'</g>'}
    if(!f)for(let j=0;j<4;j++)b+=down(cx(W,j),y(i)+34,y(i+1)-2,'var(--acc)');else for(let j=0;j<m;j++)b+=down(cx(W,j),y(0)+34,y(3)-2,'var(--acc)');
    if(f)b+=T(2,y(1)+38,'not in',{fs:12,fill:M})+T(2,y(1)+52,'memory',{fs:12,fill:M});
    const [r,w]=CNT[i];b+=T(2,281,'reads '+r+',  writes '+w,{fs:15,w:700});dc.innerHTML=PTW.svg(W,288,b,(f?'fused':'eager')+': reads '+r+', writes '+w)};
  const Cn=RD.anim({card:'tc-fig-c',ctl:'tc-ctl-c',n:5,ms:4400,list:'tc-sx-c',label:'Step',draw:drawC});

  const D=window.TCD||{};
  // section 5: autograd's record of line(): three nodes, or one whose two ways are the compiled graphs
  fig('tc-f-back',W=>{const g=14,w=(W-g)/2,x2=w+g,nar=W<430,fs=nar?12:13.5;
    const box=(x,y,wd,h,c,a,b2)=>rect(x,y,wd,h,mix(c,16),c)+T(x+wd/2,b2?y+h/2-3:y+h/2+5,a,{fs,a:'middle',w:700})+(b2?T(x+wd/2,y+h/2+15,b2,{fs:12,a:'middle',fill:M}):'');
    let b=T(2,16,'eager',{fs:14.5,w:700})+T(x2,16,'compiled',{fs:14.5,w:700});
    const N=[['divide','slope × 1/2'],['add','slope × 1'],['multiply','slope × 3']];N.forEach(([n,r],k)=>{const y=60+k*66;b+=box(6,y,w-12,44,O,n,r);if(k<2)b+=down(w/2,y+46,y+64,'var(--acc)')});
    b+=T(w/2,46,'backward() begins',{fs:12,a:'middle',fill:M})+down(w/2,238,256,'var(--acc)')+T(w/2,272,'x.grad = 1.5',{fs,a:'middle',w:600});
    b+=T(x2+w/2,46,'backward() begins',{fs:12,a:'middle',fill:M})+rect(x2+2,60,w-6,176,mix(O,16),O)+T(x2+w/2,80,'one node',{fs,a:'middle',w:700});
    b+=box(x2+10,92,w-22,58,B,nar?'forward':'way forward','1st compiled graph')+box(x2+10,162,w-22,58,G,nar?'back':'way back','2nd compiled graph');
    b+=down(x2+w/2,238,256,'var(--acc)')+T(x2+w/2,272,'x.grad = 1.5',{fs,a:'middle',w:600});
    return PTW.svg(W,280,b,'The record of line: eager three nodes, divide, add, multiply; compiled one node, whose way forward is the first compiled graph and whose way back is the second. Both give the slope 1.5')});
  // section 6: seconds passed against steps
  if(D.pay)fig('tc-f-pay',W=>{const P=D.pay,N=P.end,mx=P.eager*N/1000,H=230,x=v=>46+v/N*(W-60),y=v=>H-34-v/mx*(H-60),ln=(a,b2,c)=>'<path d="M'+r1(x(0))+' '+r1(y(a))+'L'+r1(x(N))+' '+r1(y(b2))+'" stroke="'+c+'" stroke-width="2.6" fill="none"/>',at=P.at,s=at*P.eager/1000;let b='<path d="M46 14V'+(H-34)+'H'+(W-8)+'" stroke="'+L+'" fill="none"/>';
    for(const v of P.xt)b+=T(x(v),H-16,num(v),{fs:12,a:v===N?'end':'middle',fill:M});for(const v of P.yt)b+=T(40,y(v)+4,v+' s',{fs:12,a:'end',fill:M})+'<path d="M46 '+r1(y(v))+'H'+(W-8)+'" stroke="'+L+'" stroke-width=".7"/>';
    b+=ln(0,mx,O)+ln(P.first,P.first+P.compiled*N/1000,B)+'<circle cx="'+r1(x(at))+'" cy="'+r1(y(s))+'" r="5" fill="var(--ink)"/>'+'<path d="M'+r1(x(at))+' '+r1(y(s))+'V'+(H-34)+'" stroke="var(--ink)" stroke-dasharray="4 4"/>'+T(x(at)+7,H-44,'even at '+num(P.say),{fs:13,w:600});
    b+=T(x(N*.93),y(mx*.93)-10,'eager',{fs:13,a:'end',fill:O,w:700})+T(x(N*.95),y(P.first+P.compiled*N*.95/1000)+34,'compiled',{fs:13,a:'end',fill:B,w:700})+T(W-8,H-2,'steps',{fs:12,a:'end',fill:M});
    return PTW.svg(W,H+2,b,'Seconds since the start against steps: eager starts at 0, compiled at '+P.first+' s; they meet at about '+num(P.say)+' steps')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);if(RD.onResize)RD.onResize(()=>{all();A.redraw();Bn.redraw();Cn.redraw()});
})();
