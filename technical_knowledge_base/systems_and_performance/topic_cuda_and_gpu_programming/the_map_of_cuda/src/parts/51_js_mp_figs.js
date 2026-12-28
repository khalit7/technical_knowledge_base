// The figures of lesson 24, 2D: the course's shared drawings (CUW) and 50_js_mp_data.js (MPD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.MPD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=MPD,B='var(--c1)',G='var(--c3)',P='var(--c4)',O='var(--c2)',M='var(--mute)',LN='var(--line)',X='var(--bad)',OK='var(--good)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('mp-strip').innerHTML=CUW.strip({lesson:24});$('mp-place').textContent=CUW.place(24);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(s||LN)+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="4 3"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},arr=(x1,y1,x2,y2,c)=>CUW.arrow(x1,y1,x2,y2,{c,w:2});
  const box=(x,y,w,h,t,c,o)=>{o=o||{};const fs=o.fs||12.5,L=CUW.wrap(t,w-12,fs),y0=y+h/2-(L.length-1)*8+4.5;return rect(x,y,w,h,mix(c,o.p||16),c,{sw:o.sw,d:o.d,c:o.c})+L.map((s,i)=>T(x+w/2,y0+i*16,s,{a:'middle',fs,w:o.w})).join('')};

  // ---- the five questions, step by step
  const Q=[['Did it run, did it end?','error code, nan','refused, or endless'],['Is it right, each time?','a slow second way','race, wrong index'],['Is the kernel the problem?','timeline','gaps, copies, launches'],['What is its limit?','the bill','near it: join, fewer bits'],['What holds it back?','counters','bytes, waiting, lanes, threads']];
  const SAY=['Cheapest first: a refused launch has no other property worth looking at.','Speed means nothing before this answer is yes.','Here most “slow kernels” of real programs end.','Now you know what the best possible time is.','Only now the profiler’s counters mean something.'];
  function lad(W,s){const h=46,g=20,w=W*.56,x2=W*.66,w2=W-x2-2,fs=W<400?11.5:12.5;let b='';Q.forEach(([q,t,n],i)=>{const y=2+i*(h+g),on=i===s,done=i<s;b+=box(2,y,w,h,(i+1)+'. '+q,on?O:done?OK:M,{fs,p:on?30:done?16:6,sw:on?2.4:1,w:on?700:0});
      if(i<4)b+=arr(2+w/2,y+h+1,2+w/2,y+h+g-1,done?OK:LN);if(i<=s)b+=arr(w+4,y+h/2,x2-3,y+h/2,on?X:M)+box(x2,y,w2,h,on?t:n,on?B:X,{fs:W<400?11:12,p:on?20:8,c:on?'rd-new':''})});return CUW.svg(W,5*(h+g)-g+4,b,Q.map((q,i)=>(i+1)+'. '+q[0]+' Tool: '+q[1]).join(' '))}

  // ---- case 1
  fig('mp-f1',W=>{const c=(W-4-74)/3,h=30,fs=W<400?11.5:12.5;let b='';[['y, new',['?','?','?'],M,'never written'],['launch 1',['5','5.5','6'],OK,'halves of 10, 11, 12: right'],['launch 2',['5','5.5','6'],X,'refused: nobody writes, the old halves stay'],['wanted',['10','10.5','11'],M,'halves of 20, 21, 22']].forEach(([n,v,k,t],i)=>{const y=2+i*62;b+=T(2,y+20,n,{fs:12.5,w:700});v.forEach((q,j)=>{b+=rect(74+j*c+1,y,c-2,h,mix(k,i===0||i===3?5:22),k,{d:i===0||i===3})+T(74+(j+.5)*c,y+20,q,{a:'middle',fs:13})});b+=T(74,y+46,t,{fs:W<400?11:12,fill:M})});return CUW.svg(W,244,b,'y after launch 1: 5, 5.5, 6. Launch 2 is refused, y stays 5, 5.5, 6. Wanted: 10, 10.5, 11.')});

  // ---- case 2
  fig('mp-f2',W=>{const w=W*.33,xb=W*.36,wb=W*.28,xr=W-w-2,h=36,fs=W<400?11.5:12.5;let b=T(2+w/2,14,'thread A: score 9',{a:'middle',fs,w:700})+T(xb+wb/2,14,'best',{a:'middle',fs,w:700})+T(xr+w/2,14,'thread B: score 3',{a:'middle',fs,w:700});
    [['reads 2','2','',M],['','2','reads 2',M],['9 > 2: writes 9','9','',OK],['','3','3 > 2: writes 3',X]].forEach(([l,m,r,c],i)=>{const y=24+i*(h+12),rd=i<2;b+=rect(xb+wb*.2,y,wb*.6,h,mix(c,rd?8:26),c)+T(xb+wb/2,y+24,m,{a:'middle',fs:17,w:700});if(l)b+=box(2,y,w,h,l,B,{fs})+(rd?arr(xb+wb*.2-3,y+h/2,w+5,y+h/2,B):arr(w+5,y+h/2,xb+wb*.2-3,y+h/2,OK));if(r)b+=box(xr,y,w,h,r,P,{fs})+(rd?arr(xb+wb*.8+3,y+h/2,xr-3,y+h/2,P):arr(xr-3,y+h/2,xb+wb*.8+3,y+h/2,X))});
    return CUW.svg(W,240,b+T(W/2,232,'The answer is 3. The largest score was 9.',{a:'middle',fs:13,w:600}),'Both threads read 2. A writes 9, then B writes 3. The answer is 3 instead of 9.')});

  // ---- case 3: the recorded turns, and the three ways
  fig('mp-f3',W=>{const E=D.spans[D.spans.length-1][2]+1,k=(W-4)/E,n=['softmax','nan?','fill','any?','copy'],C=[G,O,M,P,B];let b=rect(2,2,W-4,44,'none',LN,{rx:3});D.spans.forEach(([a,s,e])=>{const i=n.indexOf(a);b+=rect(2+s*k,2,Math.max(1.5,(e-s)*k),44,mix(C[i],62),C[i],{rx:1})});const h=D.spans[5][1];b+=line(2+h*k,0,2+h*k,54,O,2,1);[0,10,20,30,40].forEach(t=>{b+=line(2+t*k,46,2+t*k,51,M)+T(t?2+t*k:2,65,t?t:'0 µs',{a:t?'middle':'start',fs:11.5,fill:M})});
    const cw=(W-4)/5;n.forEach((t,i)=>{b+=rect(2+i*cw,78,12,12,mix(C[i],62),C[i],{rx:2})+T(18+i*cw,88.5,t,{fs:12})});return CUW.svg(W,96,b,'Two turns of 26 µs. In each: softmax 0.9 µs, is it nan 0.7, a fill 0.2, any of them 3.0, copy 0.3; the rest is empty.')});
  fig('mp-f3b',W=>CUW.bars({width:W,bars:[{name:'the guard asks in every turn',us:D.turn,limit:0,kind:'wrong'},{name:'the guard asks in every 100th turn',us:D.g100,kind:'kernel'},{name:'no guard',us:D.g0,kind:'kernel'},{name:'work of the softmax itself',us:D.sm,kind:'limit'}]}));

  // ---- case 4
  fig('mp-f4',W=>{const R=[4096,8192,16384,32768].map(n=>[n,16*n*n*4/1e9]),max=70,L=58,k=(W-L-8)/max,h=30;let b='';R.forEach(([n,g],i)=>{const y=6+i*46,bad=g>33.7;b+=T(L-8,y+20,num(n),{a:'end',fs:12.5,w:600})+rect(L,y,Math.max(2,g*k),h,mix(bad?X:G,34),bad?X:G,{rx:3});const t=g.toFixed(1)+' GB';b+=g*k>90?T(L+g*k-8,y+20,t,{a:'end',fs:13,w:700}):T(L+g*k+7,y+20,t,{fs:13,w:700})});
    const x=L+33.7*k;b+=line(x,0,x,192,O,2.5)+T(x,208,'the whole card: 33.7 GB',{a:'middle',fs:12.5,w:600})+T(2,208,'places',{fs:12,fill:M});return CUW.svg(W,214,b,R.map(r=>num(r[0])+' places: '+r[1].toFixed(1)+' GB').join('; ')+'. The card has 33.7 GB.')});

  // ---- case 5
  fig('mp-f5',W=>{const L=W<400?66:80,c=(W-L-4)/4,fs=W<400?11:12.5;let b='';[['exp(5)',['148','74','...','0.58'],'ends after 8 halvings',OK],['exp(88)',['1.7e38','8.3e37','...','0.97'],'ends after 127 halvings',OK],['exp(100)',['inf','inf','inf','inf ...'],'never ends',X]].forEach(([n,v,t,k],i)=>{const y=2+i*70;b+=T(2,y+21,n,{fs:12.5,w:700});v.forEach((q,j)=>{b+=box(L+j*c+1,y,c-14,32,q,k,{fs});if(j<3)b+=arr(L+(j+1)*c-12,y+16,L+(j+1)*c,y+16,M)});b+=T(L,y+50,t,{fs:12.5,fill:M})});return CUW.svg(W,200,b,'exp(5) = 148 needs 8 halvings, exp(88) 127, exp(100) is inf and stays inf')});

  // ---- all kernels: share of the limit
  fig('mp-f6',W=>{const fs=12.5,rh=36,x0=4,k=(W-14)/100,H=D.kernels.length*rh;let b='';[0,25,50,75,100].forEach(p=>{b+=line(x0+p*k,4,x0+p*k,H+6,p===100?P:LN,p===100?2.5:1)+T(x0+p*k,H+22,p,{a:p===100?'end':p?'middle':'start',fs:11.5,fill:M})});
    let hl='';D.kernels.forEach(([n,s,l],i)=>{const y=i*rh;hl+=T(x0,y+15,n,{fs});const yy=y+25;b+=line(x0,yy,x0+Math.max(s,l||0)*k,yy,LN,2);if(l!==null)b+='<circle cx="'+r1(x0+l*k)+'" cy="'+yy+'" r="6.5" fill="var(--card)" stroke="'+B+'" stroke-width="2.2"/>';b+='<circle cx="'+r1(x0+s*k)+'" cy="'+yy+'" r="4.4" fill="'+G+'"/>'});
    const y=H+36;b+='<circle cx="10" cy="'+y+'" r="4.4" fill="'+G+'"/>'+T(20,y+4,'ours',{fs:12})+'<circle cx="76" cy="'+y+'" r="6.5" fill="var(--card)" stroke="'+B+'" stroke-width="2.2"/>'+T(88,y+4,'library',{fs:12});return CUW.svg(W,H+46,b+'<g class="hl">'+hl+'</g>',D.kernels.map(q=>q[0]+': ours '+Math.round(q[1])+' %'+(q[2]===null?'':', library '+Math.round(q[2])+' %')).join('; '))});

  // ---- which tool
  fig('mp-f7',W=>{const R=[['Library call','no call, or a slow one'],['torch.compile','steps not joined, or a bad choice'],['Triton','threads need different work'],['CUDA C++','']],w=W*.42,h=40,g=34;let b='';R.forEach(([n,t],i)=>{const y=2+i*(h+g),x=2+i*W*.045;b+=box(x,y,w,h,n,[OK,B,O,P][i],{fs:13.5,w:700,p:22});if(t){const L=CUW.wrap(t,W-(x+w*.5+14)-2,12);b+=arr(x+w*.5,y+h+2,x+w*.5,y+h+g-2,M)+T(x+w*.5+12,y+h+g/2+4,t,{fs:W<400?11:12,fill:M})}});return CUW.svg(W,4*(h+g)-g+4,b,'Library call; if there is none or it is slow, torch.compile; if it joins badly, Triton; if threads need different work, CUDA C++')});

  // ---- small and large
  fig('mp-f8',W=>CUW.bars({width:W,title:'One training step of the small GPT',bars:[{name:'PyTorch’s three lines, line by line',us:D.train[0],kind:'read'},{name:'the same, torch.compile',us:D.train[1],kind:'read'},{name:'our softmax, torch.compile',us:D.train[2],kind:'kernel'}]})+CUW.bars({width:W,title:'2,097,152 rows, only scale, mask and softmax',bars:[{name:'PyTorch’s three lines, line by line',us:D.large[0],kind:'read'},{name:'the same, torch.compile',us:D.large[1],kind:'read'},{name:'ours, one kernel',us:D.large[2],kind:'kernel'}]}));

  // ---- question against case
  fig('mp-f9',W=>{const q=['1 run, end?','2 right?','3 the kernel?','4 limit?','5 held back?'],n=['1 old answers','2 another each time','3 slow softmax','4 out of memory','5 stands still','combined problem'],hit=[0,1,2,0,0,4],L=W<400?112:130,c=(W-L-2)/5,h=34;let b='';for(let j=0;j<5;j++)b+=T(L+(j+.5)*c,14,String(j+1),{a:'middle',fs:13,w:700});n.forEach((t,i)=>{const y=22+i*h;b+=T(2,y+20,t,{fs:W<400?11.5:12.5});for(let j=0;j<5;j++){const on=j===hit[i],past=j<hit[i];b+=rect(L+j*c+2,y,c-4,h-6,on?mix(O,46):past?mix(OK,14):'none',on?O:past?OK:LN,{d:!on&&!past})+(on?T(L+(j+.5)*c,y+19,'here',{a:'middle',fs:W<400?11:12,w:700}):past?T(L+(j+.5)*c,y+19,'ok',{a:'middle',fs:11.5,fill:M}):'')}});
    let y=22+n.length*h+12;q.forEach((t,i)=>{b+=T(2+(i%3)*(W-4)/3,y+Math.floor(i/3)*18,t,{fs:W<400?11:12,fill:M})});return CUW.svg(W,y+26,b,n.map((t,i)=>t+': question '+(hit[i]+1)).join('; '))});

  const draw=()=>stat.forEach(f=>f());RD.onRender(draw);RD.onResize(draw);draw();
  const S=RD.anim({card:'mp-card-lad',ctl:'mp-ctl-lad',n:5,list:'mp-sx-lad',label:'Question',ms:4200,draw:i=>{const e=$('mp-fig-lad');e.innerHTML=lad(RD.width(e),i);$('mp-cap-lad').textContent=SAY[i]}});RD.onResize(()=>S.redraw());
})();
