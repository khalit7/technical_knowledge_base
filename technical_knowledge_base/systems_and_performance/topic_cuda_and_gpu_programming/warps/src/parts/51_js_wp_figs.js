// The figures of lesson 3, 2D: the course's shared drawings (CUW) and 50_js_wp_data.js (WPD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.WPD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=WPD,A='var(--c1)',B='var(--c2)',G='var(--c3)',M='var(--mute)',LN='var(--line)',I='var(--ink)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('wp-strip').innerHTML=CUW.strip({lesson:3});$('wp-place').textContent=CUW.place(3);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?2:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="3 2"':'')+(o.c?' class="'+o.c+'"':'')+(o.x||'')+'/>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // who takes arm A: the rule of plus() in lesson3/cases.cu, for the threads of the first thread block
  const chance=i=>{let h=i>>>0;for(let k=0;k<2;k++){h^=h>>>16;h=Math.imul(h,0x45d9f3b)>>>0}h^=h>>>16;return (h&1)===1};
  const inA=(g,i)=>g>0?Math.floor(i/g)%2===0:g===-2?i%32===0:chance(i);
  window.WPB=(g,p,q)=>{let steps=0,work=0;for(let w=0;w<8;w++){let a=0;for(let l=0;l<32;l++)a+=inA(g,w*32+l);steps+=(a?p:0)+(a<32?q:0);work+=a*p+(32-a)*q}if(g===-3)return {steps:p+q,work:(p+q)/2,share:.5};return {steps:steps/8,work:work/8/32,share:work/(steps*32)}};

  // ---- the puzzle: one thread block in both orders, and the two times
  fig('wp-hero',W=>{const two=W>=520,gw=two?(W-24)/2:W-2,c=gw/32,ch=Math.max(c,11);let b='',h=0;const t=[D.puzzle[0],D.puzzle[D.puzzle.length-1]];
    t.forEach((r,k)=>{const x0=two?k*(gw+24)+1:1,y0=two?0:k*(8*ch+70);b+=T(x0,y0+14,k?'128 alike in a row':'in turn',{fs:13.5,w:700});
      for(let i=0;i<256;i++){const a=inA(r[0],i),x=x0+(i%32)*c,y=y0+22+Math.floor(i/32)*ch;b+=rect(x+.4,y+.4,c-.8,ch-.8,mix(a?A:B,a?62:42),'none',{rx:1})}
      const y=y0+22+8*ch+8,bw=gw*r[1]/t[0][1];b+=rect(x0,y,bw,20,mix(G,40),G,{rx:3})+T(x0+8,y+14.5,num(r[1])+' µs',{fs:12.5,w:700});h=y+34});
    b+=rect(1,h-4,12,12,mix(A,62),'none')+T(18,h+6.5,'arm A',{fs:12.5})+rect(70,h-4,12,12,mix(B,42),'none')+T(87,h+6.5,'arm B',{fs:12.5});
    return CUW.svg(W,h+14,b,'A thread block of 256 threads in rows of 32. In turn: every row has 16 threads for arm A and 16 for arm B, '+t[0][1]+' µs. 128 alike: the upper four rows are all A, the lower four all B, '+t[1][1]+' µs')});

  // ---- 256 threads, 8 warps, 32 lanes
  let th=37;const grid=()=>{const el=$('wp-grid'),W=RD.width(el),lw=W<420?48:58,c=(W-lw-2)/32,ch=Math.max(c,17),w=Math.floor(th/32),l=th%32;let b='';
    for(let k=0;k<32;k+=1)if(k%8===0||k===31||k===l)if(!(k!==l&&Math.abs(k-l)<3))b+=T(lw+(k+.5)*c,12,String(k),{a:'middle',fs:11.5,fill:k===l?I:M,w:k===l?700:0});
    b+=T(0,12,'lane',{fs:12,fill:M});
    for(let r=0;r<8;r++){b+=T(0,18+r*(ch+3)+ch*.72,'warp '+r,{fs:12.5,w:r===w?700:0,fill:r===w?I:M});for(let k=0;k<32;k++){const i=r*32+k,me=i===th;b+=rect(lw+k*c+.4,18+r*(ch+3),c-.8,ch,me?B:mix(A,r===w?48:14),me?I:'none',{rx:1.5,sw:1.6,x:' data-i="'+i+'" style="cursor:pointer"'})}}
    el.innerHTML=CUW.svg(W,18+8*(ch+3)+2,b,'Thread '+th+' is lane '+l+' of warp '+w);
    $('wp-thsay').textContent='Thread '+th+': '+th+' / 32 = '+w+', rest '+l+'. Warp '+w+', lane '+l+'. Its warp holds the threads '+w*32+' to '+(w*32+31)+'.'};
  stat.push(grid);$('wp-th').addEventListener('input',e=>{th=+e.target.value;grid()});$('wp-grid').addEventListener('click',e=>{const i=e.target.dataset&&e.target.dataset.i;if(i===undefined)return;th=+i;$('wp-th').value=i;grid()});

  // ---- the paper warp: 8 lanes, arms of 4 and 7
  const X=[1.5,-2,3,.5,-4,5,2.5,-1],isA=X.map(v=>v>0),neg=v=>String(v).replace('-','−');
  const el=$('wp-dr-a');
  function sceneA(W,s){const lw=W<430?58:104,c=(W-lw-2)/8,rh=19;let b=T(0,13,'lane',{fs:12,fill:M})+T(0,37,'number',{fs:12.5,w:600});
    for(let l=0;l<8;l++){const on=s>0||true;b+=T(lw+(l+.5)*c,13,String(l),{a:'middle',fs:12,fill:M})+rect(lw+l*c+1.5,20,c-3,25,mix(isA[l]?A:B,28),isA[l]?A:B,{rx:4})+T(lw+(l+.5)*c,37,neg(X[l]),{a:'middle',fs:13,w:600})+T(lw+(l+.5)*c,59,isA[l]?'A':'B',{a:'middle',fs:12.5,w:700,fill:isA[l]?A:B})}
    b+=T(0,59,'wants',{fs:12.5});let y=68;
    for(let k=0;k<11;k++){const a=k<4,vis=a?s>=1:s>=2,fresh=a?s===1:s===2;if(k===4)y+=7;if(k===0||k===4)b+=T(0,y+14,(a?'arm A':'arm B'),{fs:12.5,w:700,fill:vis?(a?A:B):M});if(W>=430)b+=T(lw-10,y+14,String(k+1),{a:'end',fs:11.5,fill:M});
      for(let l=0;l<8;l++){const on=isA[l]===a;b+=!vis?rect(lw+l*c+1.5,y+1,c-3,rh-4,'none',LN,{d:1,rx:3}):on?rect(lw+l*c+1.5,y+1,c-3,rh-4,mix(a?A:B,58),a?A:B,{rx:3,c:fresh?'rd-new':''}):rect(lw+l*c+1.5,y+1,c-3,rh-4,'none',M,{d:1,rx:3,c:fresh?'rd-new':''})}y+=rh}
    y+=6;const all=s>=3;b+=T(0,y+15,'after',{fs:12.5,w:700,fill:all?I:M});for(let l=0;l<8;l++)b+=rect(lw+l*c+1.5,y+2,c-3,rh-2,all?mix(G,50):'none',all?G:LN,{d:!all,rx:3,c:all?'rd-new':''});y+=rh+8;
    const N=['5 lanes want arm A, 3 want arm B','4 instructions so far: 5 lanes worked, 3 waited','4 + 7 = 11 instructions','11 instructions × 8 lanes = 88 places, 41 with work'];
    b+=rect(1,y,W-2,27,mix(M,10),LN,{rx:7})+T(W/2,y+18,N[s],{a:'middle',fs:W<380?12:12.5,w:600});return CUW.svg(W,y+29,b,N[s])}
  const an=RD.anim({card:'wp-fig-a',ctl:'wp-ctl-a',n:4,draw:i=>{el.innerHTML=sceneA(RD.width(el),i)},ms:5200,label:'Step of the warp',list:'wp-sx-a'});RD.onResize(()=>an.redraw());

  // ---- the list of instructions, and who works at each line
  const LI=[['read my number v','c'],['is v above 0?','c'],['if not: jump to line 6','c'],['v = v * 0.99 + 0.01','a'],['jump to line 7','a'],['v = v * 0.98 − 0.03','b'],['write v','c']],el2=$('wp-dr-l');
  function sceneL(W,s){const two=W>=520,lx=two?232:18,c=(W-lx-2)/8,rh=two?31:43,y0=two?46:46,last=[1,2,4,5,6][s],first=[0,2,3,5,6][s];let b='';for(let l=0;l<8;l++)b+=T(lx+(l+.5)*c,13,String(l),{a:'middle',fs:12,fill:M})+T(lx+(l+.5)*c,33,neg(X[l]),{a:'middle',fs:13,w:700,fill:isA[l]?A:B});if(two)b+=T(0,14,'the list',{fs:12.5,w:700})+T(lx-12,33,'number',{a:'end',fs:12,fill:M})+T(lx-12,13,'lane',{a:'end',fs:12,fill:M});
    LI.forEach(([t,k],i)=>{const y=y0+i*rh,vis=i<=last,now=i>=first&&i<=last,col=k==='a'?A:k==='b'?B:G,ty=two?y+18:y+13;if(now)b+=rect(0,y,W,rh-3,mix(M,11),'none',{rx:5});b+=T(4,ty,String(i+1),{fs:12.5,w:700,fill:now?I:M})+T(20,ty,t,{fs:12.5,w:now?700:400,fill:now?I:M});
      for(let l=0;l<8;l++){const on=k==='c'||(k==='a')===isA[l],by=two?y+4:y+18,bh=two?rh-11:19;b+=rect(lx+l*c+2,by,c-4,bh,vis&&on?mix(col,58):'none',vis?(on?col:M):LN,{d:!(vis&&on),rx:4,c:now?'rd-new':''})}
    });const y=y0+7*rh+4,N=['lines 1 and 2: all 8 lanes','line 3: noted, 3 lanes must do line 6','lines 4 and 5: 5 lanes work, then wait at 7','line 6, from the note: 3 lanes work','line 7: all 8 lanes; the warp walked all 7 lines'];
    b+=rect(1,y,W-2,27,mix(M,10),LN,{rx:7})+T(W/2,y+18,N[s],{a:'middle',fs:12.5,w:600});return CUW.svg(W,y+29,b,N[s])}
  const al=RD.anim({card:'wp-fig-l',ctl:'wp-ctl-l',n:5,draw:i=>{el2.innerHTML=sceneL(RD.width(el2),i)},ms:5200,label:'Line of the list',list:'wp-sx-l'});RD.onResize(()=>al.redraw());

  // ---- the live box: the rule against 54 launches
  const PAT=[[1,'every second thread'],[16,'16 in a row, then 16 not'],[32,'32 in a row, then 32 not'],[128,'the first half of each thread block'],[-2,'one thread in 32'],[-3,'half of them, by chance']],LEN=[100,500,1000],S={g:1,p:500,q:500};
  $('wp-pat').innerHTML=PAT.map(([v,t])=>'<option value="'+v+'">'+t+'</option>').join('');
  const seg=(id,key)=>{const e=$(id),d=()=>{e.innerHTML=LEN.map(v=>'<button data-m="'+v+'"'+(v===S[key]?' class="on"':'')+'>'+num(v)+'</button>').join('')};d();e.addEventListener('click',ev=>{const q=ev.target.closest('button');if(!q)return;S[key]=+q.dataset.m;d();live()})};
  function live(){const el=$('wp-two'),W=RD.width(el),gap=18,gw=(W-gap-2)/2,c=gw/32,H=150,sc=H/2000,b0=22;let b='';
    [0,7].forEach((w,k)=>{const x0=1+k*(gw+gap),a=[...Array(32)].map((_,l)=>inA(S.g,w*32+l)),na=a.filter(Boolean).length,hA=na?S.p*sc:0,hB=na<32?S.q*sc:0;b+=T(x0,13,'warp '+w+': '+num((na?S.p:0)+(na<32?S.q:0))+' steps',{fs:W<400?12:12.5,w:700})+rect(x0-.5,b0-1,gw+1,H+2,'none',LN,{rx:3});
      for(let l=0;l<32;l++){const x=x0+l*c;if(hA)b+=a[l]?rect(x+.3,b0,c-.6,hA-1,mix(A,60),'none',{rx:0}):rect(x+.3,b0,c-.6,hA-1,mix(M,13),'none',{rx:0});if(hB)b+=!a[l]?rect(x+.3,b0+hA,c-.6,hB-1,mix(B,50),'none',{rx:0}):rect(x+.3,b0+hA,c-.6,hB-1,mix(M,13),'none',{rx:0})}});
    let y=b0+H+10;[[mix(A,60),'arm A'],[mix(B,50),'arm B'],[mix(M,13),'waits']].forEach(([f,t],i)=>{b+=rect(1+i*76,y,12,12,f,M,{sw:.5})+T(18+i*76,y+10.5,t,{fs:12.5})});
    el.innerHTML=CUW.svg(W,y+16,b,'Warp 0 and warp 7 with their arms');
    const r=WPB(S.g,S.p,S.q),m=D.grid.find(z=>z[0]===S.g&&z[1]===S.p&&z[2]===S.q),box=(k,v)=>'<div><div class="k">'+k+'</div><div class="v">'+v+'</div></div>';
    $('wp-res').innerHTML='<div class="wp-big">'+box('steps per warp, by hand',num(r.steps))+box('steps per thread',num(Math.round(r.work)))+box('places with work, by hand',Math.round(100*r.share)+' %')+box('instructions per warp, counted',num(m[3]))+box('time, measured',num(m[5])+' µs')+'</div><p class="say'+(r.share<.75?' bad':'')+'">'+(r.share>.999?'Every warp is pure: nobody waits. The mean over all warps is '+num(r.steps)+' steps.':'Every warp is mixed and pays '+num(S.p)+' + '+num(S.q)+' = '+num(r.steps)+' steps. A thread needs '+num(Math.round(r.work))+' on average.')+'</p>'}
  seg('wp-la','p');seg('wp-lb','q');$('wp-pat').addEventListener('change',e=>{S.g=+e.target.value;live()});stat.push(live);

  // ---- short arms: the two counts against the length of the arms
  fig('wp-short',W=>{const Z=D.short,H=250,x0=40,y0=16,pw=W-x0-14,ph=H-y0-44,X=k=>x0+pw*k/32,ymax=100,Y=v=>y0+ph*(1-v/ymax);let b='';
    for(let v=0;v<=100;v+=20)b+='<line x1="'+x0+'" x2="'+(W-12)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+LN+'"/>'+T(x0-6,Y(v)+4,String(v),{a:'end',fs:11.5,fill:M});
    [1,8,16,24,32].forEach(k=>b+=T(X(k),y0+ph+17,String(k),{a:'middle',fs:11.5,fill:M}));b+=T(x0+pw/2,H-6,'steps in each arm',{a:'middle',fs:12.5});
    const xj=X(D.jump-.5);b+='<line x1="'+r1(xj)+'" x2="'+r1(xj)+'" y1="'+y0+'" y2="'+(y0+ph)+'" stroke="'+M+'" stroke-dasharray="4 3"/>'+T(xj+7,y0+ph-10,W<400?'jump, from '+D.jump+' on':'jump',{fs:12.5,w:600})+(W<400?'':T(xj-7,y0+ph-10,'no jump',{a:'end',fs:12.5,w:600}));
    [[1,B],[2,A]].forEach(([c,col])=>{const lo=Z.filter(z=>z[0]<D.jump),hi=Z.filter(z=>z[0]>=D.jump);[lo,hi].forEach(p=>b+='<polyline points="'+p.map(z=>r1(X(z[0]))+','+r1(Y(z[c]))).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="2.4"/>');Z.forEach(z=>b+='<circle cx="'+r1(X(z[0]))+'" cy="'+r1(Y(z[c]))+'" r="3.6" fill="'+col+'"/>')});
    const e=Z[Z.length-1];b+='<g class="hl">'+T(X(16),Y(83),'mixed warps: '+Math.round(e[1])+' at 32',{a:'middle',fs:12.5,w:700,fill:B})+T(X(24),Y(47)+34,'pure warps: '+e[2]+' at 32',{a:'middle',fs:12.5,w:700,fill:A})+'</g>';
    return CUW.svg(W,H,b,'Instructions per warp: '+Z.map(z=>z[0]+' per arm: mixed '+z[1]+', pure '+z[2]).join('; '))});

  // ---- eight words, one step per letter
  fig('wp-words',W=>{const w=['sitting','by','her','sister','on','the','bank','and'],lw=W<430?44:56,c=(W-lw-2)/8,rh=31;let b=T(0,13,'lane',{fs:12,fill:M});for(let l=0;l<8;l++)b+=T(lw+(l+.5)*c,13,String(l),{a:'middle',fs:12,fill:M});
    for(let k=0;k<7;k++){const y=20+k*rh;b+=T(0,y+19,(W<430?'':'step ')+(k+1),{fs:12.5,fill:M});for(let l=0;l<8;l++){const on=k<w[l].length;b+=rect(lw+l*c+1.5,y+1,c-3,rh-3,on?mix(A,26):'none',on?A:M,{rx:4,d:!on})+(on?T(lw+(l+.5)*c,y+20,w[l][k],{a:'middle',fs:14.5,w:600}):'')}}
    return CUW.svg(W,20+7*rh+2,b,'Eight lanes with the words '+w.join(', ')+'. Seven steps; 30 of 56 places have a letter')});

  // ---- the cures side by side
  fig('wp-curefig',W=>{const Z=D.cures,mx=1500,lim=555;let y=2,b='';['signs mixed','signs in order'].forEach((h,k)=>{b+=T(0,y+13,h,{fs:13.5,w:700});y+=22;Z.filter(z=>z[k+1]!==null).forEach(z=>{const v=z[k+1],bw=(W-2)*v/mx;b+=T(0,y+12,z[0],{fs:12.5})+rect(1,y+17,bw,20,mix(z===Z[0]?B:G,42),z===Z[0]?B:G,{rx:3})+T(9,y+31.5,num(v)+' µs',{fs:12.5,w:700})+'<line x1="'+r1(W*lim/mx)+'" x2="'+r1(W*lim/mx)+'" y1="'+(y+14)+'" y2="'+(y+40)+'" stroke="'+I+'" stroke-dasharray="4 3" stroke-width="1.4"/>';y+=44});y+=8});
    return CUW.svg(W,y,b,Z.map(z=>z[0]+': '+(z[1]===null?'':z[1]+' µs mixed, ')+z[2]+' µs in order').join('; '))});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);

  // ---- Advanced, A1: two warps, one instruction at a time. The divergence widget of the course root's GPU simulator (31_js_sim_3div.js), in this course's words.
  const Q=[['every second thread','threadIdx.x % 2 == 0',(t)=>t%2===0],['every second warp','(threadIdx.x / 32) % 2 == 0',t=>Math.floor(t/32)%2===0],['the first 16 lanes of each warp','threadIdx.x % 32 < 16',t=>t%32<16],['one lane in 32','threadIdx.x % 32 == 0',t=>t%32===0],['by chance (the sign of the number)','x[i] > 0',t=>chance(t)],['the same numbers, sorted','x[i] > 0',(t)=>t<[...Array(64)].filter((_,i)=>chance(i)).length],['all threads','true',()=>true]],U={q:0,a:4,b:4};
  $('wa-q').innerHTML=Q.map((q,i)=>'<option value="'+i+'">'+q[0]+'</option>').join('');
  const rows=()=>[0,1].map(w=>{const m=[...Array(32)].map((_,l)=>Q[U.q][2](w*32+l)),na=m.filter(Boolean).length,r=[['c','i = ...',0],['c','read x[i]',1],['c','the question',2]];if(na)for(let k=1;k<=U.a;k++)r.push(['a','arm A, '+k,3]);if(na<32)for(let k=1;k<=U.b;k++)r.push(['b','arm B, '+k,5]);r.push(['c','write y[i]',7]);return {m,na,r}});
  const works=(z,k)=>k==='c'?32:k==='a'?z.na:32-z.na;
  function drawW(i){const fe=$('wa-fig'),W=RD.width(fe),R=rows(),two=W>=640,gw=two?(W-16)/2:W,c=(gw-26)/32,rh=Math.max(11,Math.min(15,c+2)),n=Math.max(R[0].r.length,R[1].r.length);let b='',h=0,sum=0,work=0;
    R.forEach((z,k)=>{const x0=two?k*(gw+16):0,y0=two?0:k*(n*rh+26);b+=T(x0,y0+12,'warp '+k+': '+z.r.length+' instructions',{fs:12.5,w:700});z.r.forEach(([kd],j)=>{const y=y0+18+j*rh,vis=j<=i;b+=T(x0+20,y+rh-3,String(j+1),{a:'end',fs:11,fill:M});if(vis){sum+=32;work+=works(z,kd)}
      for(let l=0;l<32;l++){const on=kd==='c'||(kd==='a')===z.m[l],col=kd==='c'?G:kd==='a'?A:B;b+=rect(x0+25+l*c+.4,y+.5,c-.8,rh-1.5,on?mix(col,vis?60:12):'none',on?'none':vis?M:LN,{rx:1,d:!on,sw:.7})}});h=Math.max(h,y0+18+n*rh)});
    fe.innerHTML=CUW.svg(W,h+3,b,'Two warps, one row per instruction');
    const li=['int i = ...;','float v = x[i];','if ('+Q[U.q][1]+') {','  '+U.a+' instructions   // arm A','} else {','  '+U.b+' instructions   // arm B','}','y[i] = v;'],cur=R[0].r[Math.min(i,R[0].r.length-1)][2];
    $('wa-code').innerHTML=li.map((s,j)=>j===cur?'<span style="background:var(--hl);border-radius:3px">'+RD.esc(s)+'</span>':RD.esc(s)).join('\n');
    const now=R.map((z,k)=>{const r=z.r[i];return r?'warp '+k+' does "'+r[1]+'" with '+works(z,r[0])+' of 32 lanes':'warp '+k+' has finished'}).join('; ');
    $('wa-say').textContent='Instruction '+(i+1)+': '+now+'. So far '+work+' of '+sum+' places had work: '+Math.round(100*work/sum)+' %.'}
  const nn=()=>Math.max(...rows().map(z=>z.r.length)),wa=RD.anim({card:'wa-card',ctl:'wa-ctl',n:nn(),start:nn()-1,draw:drawW,ms:800,label:'Instruction',auto:false}),up=()=>{const n=nn();$('wa-av').textContent=U.a;$('wa-bv').textContent=U.b;wa.reset(n);wa.go(n-1)};
  $('wa-q').addEventListener('change',e=>{U.q=+e.target.value;up()});$('wa-a').addEventListener('input',e=>{U.a=+e.target.value;up()});$('wa-b').addEventListener('input',e=>{U.b=+e.target.value;up()});
  (window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(()=>wa.redraw());addEventListener('resize',()=>{if($('t-adv')&&!$('t-adv').hidden)wa.redraw()});
})();
