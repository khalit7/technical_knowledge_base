// The figures of lesson 7, 2D: the course's shared drawings (CUW) and 50_js_rm_data.js (RMD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.RMD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=RMD,A='var(--c1)',B='var(--c2)',G='var(--c3)',M='var(--mute)',LN='var(--line)',I='var(--ink)',num=CUW.num,r1=x=>Math.round(x*10)/10,LIM=617;
  $('rm-strip').innerHTML=CUW.strip({lesson:7});$('rm-place').textContent=CUW.place(7);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?2:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="3 2"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" x2="'+r1(x2)+'" y1="'+r1(y1)+'" y2="'+r1(y2)+'" stroke="'+s+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const hue=t=>mix(['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'][t%6],t<6?34:16);

  // ---- the puzzle: who reads what, and the two times
  fig('rm-hero',W=>{const two=W>=440,gap=26,gw=two?(W-gap)/2:Math.min(W,300),c=gw/8,ch=Math.min(c,26);let b='',h=0;
    [['one thread per column',0],['one thread per row',1]].forEach(([t,k])=>{const x0=two?k*(gw+gap):0,y0=two?0:k*(8*ch+80);b+=T(x0,y0+14,t,{fs:13.5,w:700});
      for(let r=0;r<8;r++)for(let q=0;q<8;q++){const th=k?r:q;b+=rect(x0+q*c+.8,y0+24+r*ch+.8,c-1.6,ch-1.6,hue(th),LN,{rx:3})+T(x0+(q+.5)*c,y0+24+(r+.5)*ch+4.5,String(th),{a:'middle',fs:12.5})}
      const y=y0+24+8*ch+10,v=D.puzzle[k],bw=(gw-2)*v/D.puzzle[1],lx=x0+(gw-2)*LIM/D.puzzle[1];b+=rect(x0+1,y,bw,22,mix(k?B:G,42),k?B:G,{rx:3})+T(x0+9,y+15.5,num(v)+' µs',{fs:12.5,w:700})+line(lx,y-4,lx,y+26,I,{d:1,sw:1.4});h=y+30});
    b+=line(1,h+8,22,h+8,I,{d:1,sw:1.4})+T(28,h+12,'the least time for these bytes, '+LIM+' µs',{fs:12.5});
    return CUW.svg(W,h+20,b,'Left: each column of the matrix belongs to one thread, '+num(D.puzzle[0])+' µs. Right: each row belongs to one thread, '+num(D.puzzle[1])+' µs')});

  // ---- the way of a number: four memories, three doors
  const PC=[M,'var(--c4)',B,G],PN=[['device memory','one for all SMs','954'],['L2 cache','one for all SMs','372'],['L1 cache','one in each SM','44'],['registers','some for each thread','0']];
  fig('rm-path',W=>{const bh=46,dh=62,DR=[['door 1','pieces of 32 bytes','1.70 TB per second'],['door 2','pieces of 32 bytes','up to 7.0 TB per second'],['door 3','lines of 128 bytes looked up','2 to 32 ticks for a read']],nw=W<430;let b='';
    PN.forEach((z,i)=>{const y=i*(bh+dh),c=PC[i];b+=rect(1,y+1,W-2,bh,mix(c,30),c,{rx:8,sw:1.4})+T(14,y+20,z[0],{fs:14.5,w:700})+T(14,y+37,z[1],{fs:12.5})+T(W-14,y+29,i<3?'waits '+z[2]+' ticks':'no wait',{a:'end',fs:13});
      if(i<3){const d=DR[i],yy=y+bh+1,x=nw?20:W*.13;b+=line(x,yy+3,x,yy+dh-10,A,{sw:3})+'<path d="M'+r1(x-6)+' '+(yy+dh-12)+' h12 l-6 9z" fill="var(--c1)"/>';const tx=x+22;b+=T(tx,yy+20,d[0],{fs:14,w:700,fill:A})+T(tx+58,yy+20,d[1],{fs:13.5})+T(tx+58,yy+39,d[2],{fs:13.5,w:600})}});
    return CUW.svg(W,4*bh+3*dh+3,b,'Device memory, door 1, L2 cache, door 2, L1 cache, door 3, registers')});
  // the same way, small, with the door in question lit
  const mini=(id,lit,say)=>fig(id,W=>{const dw=W<400?26:46,bw=(W-3*dw-2)/4,h=40,L=[['device','memory'],['L2','cache'],['L1','cache'],['registers']];let b=T(0,13,say,{fs:W<400?12:13,w:600});const y=22;
    L.forEach((t,i)=>{const x=1+i*(bw+dw),c=PC[i];b+=rect(x,y,bw,h,mix(c,16),c,{rx:6});t.forEach((q,k)=>b+=T(x+bw/2,y+(t.length>1?17+k*15:25),q,{a:'middle',fs:12,w:600}));
      if(i<3){const on=lit.includes(i+1),cx=x+bw+dw/2;b+='<circle cx="'+r1(cx)+'" cy="'+(y+h/2)+'" r="11" fill="'+(on?A:'var(--card)')+'" stroke="'+(on?A:LN)+'" stroke-width="1.5"/>'+T(cx,y+h/2+4.5,String(i+1),{a:'middle',fs:12.5,w:700,fill:on?'var(--card)':M})}});return CUW.svg(W,y+h+3,b,say)});
  mini('rm-path3',[1,2],'Pieces: what passes doors 1 and 2');mini('rm-path4',[1,3],'Far places cost at doors 1 and 3');mini('rm-path2',[2],'The busiest door here: door 2');mini('rm-path6',[2,3],'Data in the L2 cache: only doors 2 and 3 are used');

  // ---- lesson 2's question: one piece, eight thread blocks
  fig('rm-share',W=>{const n=W<430?2:4,gx=12,pw=(W-gx*(n-1))/n,c=pw/8,ch=24,tw=Math.min(W*.62,330),tc=tw/8,x0=(W-tw)/2;let b=T(W/2,14,'one piece in the L2 cache: 32 bytes',{a:'middle',fs:13.5,w:700});
    for(let i=0;i<8;i++)b+=rect(x0+i*tc+.6,24,tc-1.2,28,hue(i),LN,{rx:2})+T(x0+(i+.5)*tc,43,String(i),{a:'middle',fs:13,w:600});b+=rect(x0,23,tw,30,'none',A,{rx:4,sw:1.8});
    b+=line(W/2,58,W/2,80,A,{sw:3})+'<path d="M'+r1(W/2-6)+' 78 h12 l-6 9z" fill="var(--c1)"/>'+T(W/2+14,76,'door 2, 8 times',{fs:13,w:700,fill:A});
    for(let k=0;k<8;k++){const x=k%n*(pw+gx),y=98+Math.floor(k/n)*56;b+=T(x,y+12,'thread block '+k,{fs:12.5,w:600});for(let i=0;i<8;i++)b+=rect(x+i*c+.5,y+19,c-1,ch,i===k?hue(k):'none','none',{rx:1})+(i===k&&c>10?T(x+(i+.5)*c,y+36,String(i),{a:'middle',fs:12,w:700}):'');b+=rect(x,y+18,pw,ch+2,'none',A,{rx:3})}
    const H=98+8/n*56;b+=T(0,H+10,'fetched: 8 × 32 = 256 bytes, used: 32',{fs:13,w:700});return CUW.svg(W,H+18,b,'The same piece goes to eight thread blocks; each uses one number of it')});

  // ---- which pieces must come?  8 numbers wanted, 128 places = 4 lines
  const ST=[1,2,4,8,16],elp=$('rm-dr-p');
  function sceneP(W,s){const st=ST[s],lw=44,c=(W-lw-2)/32,ch=30,want=new Set([...Array(8)].map((_,i)=>i*st)),got=new Set([...want].map(i=>i>>3));let b='';[0,8,16,24].forEach(k=>b+=T(lw+k*c+2,12,String(k),{fs:11.5,fill:M}));
    for(let l=0;l<4;l++){const y=18+l*(ch+8);b+=T(0,y+19,'line '+l,{fs:12.5,fill:M});for(let p=0;p<4;p++){const g=got.has(l*4+p);for(let i=0;i<8;i++){const n=l*32+p*8+i;b+=rect(lw+(p*8+i)*c+.5,y+2,c-1,ch-4,want.has(n)?mix(A,78):g?mix(A,18):'none',want.has(n)?A:'none',{rx:1,c:want.has(n)?'rd-new':''})}b+=rect(lw+p*8*c,y,8*c-1.5,ch,'none',g?A:LN,{rx:4,sw:g?1.6:1})}}
    const y=18+4*(ch+8)+2,n=got.size,t=n+' piece'+(n>1?'s':'')+' = '+num(n*32)+' bytes fetched, 32 used: '+r1(3200/(n*32))+' %';b+=rect(1,y,W-2,28,mix(M,10),LN,{rx:7})+T(W/2,y+18.5,t,{a:'middle',fs:W<380?12:13,w:600});return CUW.svg(W,y+30,b,t)}
  const ap=RD.anim({card:'rm-fig-p',ctl:'rm-ctl-p',n:5,draw:i=>{elp.innerHTML=sceneP(RD.width(elp),i)},ms:4200,label:'Distance between the numbers',list:'rm-sx-p'});RD.onResize(()=>ap.redraw());

  // ---- the live box: one read of a warp
  const S={cols:1024,wide:32,st:1},opt=(id,xs,f)=>{$(id).innerHTML=xs.map(v=>'<option value="'+v+'">'+f(v)+'</option>').join('')},CO=[4,8,43,256,1024],WD=[32,16,8,4,1],SD=[1,2,4,8,16];
  opt('rm-cols',CO,v=>num(v));opt('rm-wide',WD,v=>v===32?'all 32':v===1?'1: every thread has a row of its own':v+', the next '+v+' in the next row');opt('rm-str',SD,v=>v===1?'neighbouring numbers':'numbers '+v+' places apart');
  function live(){const okW=v=>v<=S.cols,okS=v=>S.wide===1?v===1:(S.wide-1)*v<S.cols;if(!okW(S.wide))S.wide=WD.find(okW);if(!okS(S.st))S.st=1;[...$('rm-wide').options].forEach(o=>o.disabled=!okW(+o.value));[...$('rm-str').options].forEach(o=>o.disabled=!okS(+o.value));$('rm-cols').value=S.cols;$('rm-wide').value=S.wide;$('rm-str').value=S.st;
    const at=[...Array(32)].map((_,t)=>Math.floor(t/S.wide)*S.cols+t%S.wide*S.st),P=new Map();at.forEach((a,t)=>{const p=a>>3;if(!P.has(p))P.set(p,{});P.get(p)[a&7]=t});const el=$('rm-pieces'),W=RD.width(el),nc=4,gx=8,pw=(W-gx*(nc-1))/nc,c=pw/8,ch=17,gy=17;let b='';
    [...P].sort((x,y)=>x[0]-y[0]).forEach(([p,u],k)=>{const x=k%nc*(pw+gx),y=Math.floor(k/nc)*(ch+gy);b+=T(x+1,y+10,num(p*8),{fs:10.5,fill:M});for(let i=0;i<8;i++){const on=u[i]!==undefined;b+=rect(x+i*c+.4,y+13,c-.8,ch,on?mix(A,70):mix(A,13),'none',{rx:1})+(on&&c>=13?T(x+(i+.5)*c,y+13+12.5,String(u[i]),{a:'middle',fs:10,w:600}):'')}b+=rect(x,y+13,pw,ch,'none',A,{rx:2})});
    el.innerHTML=CUW.svg(W,8*(ch+gy)+4,b,P.size+' pieces');
    const n=P.size,by=n*32,used=new Set(at).size*4,sh=Math.round(1000*used/by)/10,m=D.pattern.find(z=>z[0]===S.cols&&z[1]===S.wide&&z[2]===S.st),box=(k,v)=>'<div><div class="k">'+k+'</div><div class="v">'+v+'</div></div>';
    $('rm-res').innerHTML='<div class="rm-big">'+box('pieces, by hand',n)+box('pieces, counted by the card',m?m[3]:'not run')+box('bytes fetched',num(by))+box('bytes used',num(used)+' ('+sh+' %)')+'</div><p class="say'+(sh<75?' bad':'')+'">'+(sh>99?'Full use: 32 numbers in 4 pieces.':n===32?'The worst case: every lane fetches a piece for itself.':'The warp fetches '+r1(by/used)+' times the bytes that it uses.')+'</p>'}
  $('rm-cols').addEventListener('change',e=>{S.cols=+e.target.value;live()});$('rm-wide').addEventListener('change',e=>{S.wide=+e.target.value;live()});$('rm-str').addEventListener('change',e=>{S.st=+e.target.value;live()});stat.push(live);

  // ---- one warp turn by turn: columns against rows, all 32 lanes
  const elt=$('rm-dr-t');
  function sceneT(W,s){const two=W>=440,gap=26,gw=two?(W-gap)/2:Math.min(W,320),ph=32*7;let b='',h=0;const act=[0,1,1,0,2][s];
    [0,1].forEach(k=>{const x0=two?k*(gw+gap):0,y0=two?0:k*(ph+92),seen=k===0||s>=1,tn=k===0?(s<3?1:8):(s===1?1:8),me=act===2||act===k,nr=k?32:8,nc=k?8:32,c=gw/nc,rh=ph/nr,col=k?B:A;b+=T(x0,y0+14,k?'one thread per row':'one thread per column',{fs:13.5,w:700,fill:me?I:M});
      for(let r=0;r<nr;r++){const y=y0+24+r*rh,got=seen&&(k===1||r<tn);for(let q=0;q<nc;q++){const t=k?q:r,now=seen&&me&&act!==2&&(s===2||s===3?t>0&&t<tn:t===tn-1),done=seen&&t<tn;b+=rect(x0+q*c+.3,y+.8,c-.6,rh-1.6,done?mix(col,now?82:45):got?mix(col,13):'none','none',{rx:0,c:now?'rd-new':''})}
        for(let p=0;p<nc/8;p++)b+=rect(x0+p*8*c+.5,y+.4,8*c-1,rh-.8,'none',got?col:LN,{rx:2,sw:got?1.2:.8})}
      const y=y0+24+ph+16,pc=!seen?0:k?32:4*tn,ln=!seen?0:k?32*tn:tn;b+=T(x0,y,seen?(tn===1?'after turn 1':'after turns 1 to 8'):'not started',{fs:12.5,fill:M})+T(x0,y+18,'pieces fetched: '+pc,{fs:13,w:600})+T(x0,y+36,'lines looked up: '+ln,{fs:13,w:700,fill:ln>32?B:I});h=y+42});
    return CUW.svg(W,h,b,'Pieces and lines after this step')}
  const at=RD.anim({card:'rm-fig-t',ctl:'rm-ctl-t',n:5,draw:i=>{elt.innerHTML=sceneT(RD.width(elt),i)},ms:5200,label:'Step of the comparison',list:'rm-sx-t'});RD.onResize(()=>at.redraw());

  // ---- layouts: one line, only x wanted
  fig('rm-lay',W=>{const c=(W-2)/32,ch=30;let b='',y=0;[['packed: x y z x y z ...','xyz','11 of 32 numbers used'],['an array of x alone','x','all 32 used'],['an empty fourth place: x y z _ ...','xyz_','8 of 32 used']].forEach(([t,p,say])=>{b+=T(0,y+14,t,{fs:13.5,w:700})+T(W,y+14,say,{a:'end',fs:12.5,fill:M});y+=22;for(let i=0;i<32;i++){const k=p[i%p.length];b+=rect(1+i*c+.4,y+1.5,c-.8,ch-3,mix(A,k==='x'?72:14),'none',{rx:1})+(c>=9?T(1+(i+.5)*c,y+19.5,k,{a:'middle',fs:c<12?11:12.5,w:k==='x'?700:0}):'')}for(let q=0;q<4;q++)b+=rect(1+q*8*c,y,8*c-1.5,ch,'none',A,{rx:3,sw:1.6});y+=ch+20});
    return CUW.svg(W,y-10,b,'Packed: 11 of the 32 numbers of a line are x. Own array: all 32. With an empty fourth place: 8')});

  // ---- the factor against the size
  fig('rm-size',W=>{const Z=D.size,H=300,x0=2,pw=W-4,bw=pw/7,y0=44,ph=H-y0-46,Y=v=>ph*v/11;let b='';
    const z=[[0,2,'both from L2',G],[2,4,W<430?'only one from L2':'neighbours from L2',B],[4,7,'both from device memory',A]];
    z.forEach(([a,e,t,c])=>{b+=rect(x0+a*bw+2,y0-40,(e-a)*bw-4,H-20,mix(c,7),'none',{rx:6});const w=t.split(' '),half=Math.ceil(w.length/2),L=(e-a)*bw<t.length*6.6?[w.slice(0,half).join(' '),w.slice(half).join(' ')]:[t];L.forEach((q,i)=>b+=T(x0+(a+e)/2*bw,y0-26+i*14,q,{a:'middle',fs:12,w:600}))});
    Z.forEach((r,i)=>{const f=r[2]/r[1],h=Y(f),c=i<2?G:i<4?B:A,x=x0+i*bw;b+=rect(x+bw*.18,y0+ph-h,bw*.64,h,mix(c,45),c,{rx:3})+T(x+bw/2,y0+ph-h-6,r1(f)+'×',{a:'middle',fs:12.5,w:700})+T(x+bw/2,y0+ph+16,Math.round(r[0]/1e6)+' M',{a:'middle',fs:12,fill:M})});
    b+=T(W/2,H-3,'numbers read, in millions',{a:'middle',fs:12.5});return CUW.svg(W,H,b,Z.map(r=>num(r[0])+' numbers: '+r1(r[2]/r[1])+' times').join('; '))});

  // ---- look-ups: time against the width of a row
  fig('rm-look',W=>{const Z=D.look,H=290,x0=46,y0=14,pw=W-x0-12,ph=H-y0-46,X=i=>x0+pw*i/(Z.length-1),Y=v=>y0+ph*(1-v/4400);let b='';for(let v=0;v<=4000;v+=1000)b+=line(x0,Y(v),W-8,Y(v),LN)+T(x0-6,Y(v)+4,num(v),{a:'end',fs:11.5,fill:M});
    Z.forEach((z,i)=>b+=T(X(i),y0+ph+17,W<400&&i%2?'':String(z[0]),{a:'middle',fs:11.5,fill:M}));b+=T(x0+pw/2,H-7,'numbers in a table row',{a:'middle',fs:12.5})+T(x0+4,y0+4,'µs',{fs:11.5,fill:M});
    [[1,G],[2,B]].forEach(([k,c])=>{b+='<polyline points="'+Z.map((z,i)=>r1(X(i))+','+r1(Y(z[k]))).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="2.4"/>';Z.forEach((z,i)=>b+='<circle cx="'+r1(X(i))+'" cy="'+r1(Y(z[k]))+'" r="3.8" fill="'+c+'"/>')});
    b+='<g class="hl">'+T(X(0)+12,Y(Z[0][2])+5,'by chance: '+num(Z[0][2])+' µs',{fs:12.5,w:700,fill:B})+T(X(0)+4,Y(Z[0][1])+17,'in order: '+Z[0][1],{fs:12.5,w:700,fill:G})+T(X(3)+2,Y(Z[3][2])-12,num(Z[3][2])+' at 8',{fs:12.5,w:600,fill:B})+'</g>';
    return CUW.svg(W,H,b,Z.map(z=>z[0]+' numbers in a row: in order '+z[1]+', by chance '+z[2]+' µs').join('; '))});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
