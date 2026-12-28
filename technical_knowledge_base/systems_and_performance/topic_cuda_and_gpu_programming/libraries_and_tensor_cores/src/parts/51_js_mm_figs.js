// The figures of lesson 14, 2D: the course's shared drawings (CUW) and 50_js_mm_data.js (MMD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.MMD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=MMD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('mm-strip').innerHTML=CUW.strip({lesson:14});$('mm-place').textContent=CUW.place(14);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o)),US=v=>(v>=100?num(Math.round(v)):v.toFixed(1))+' µs';
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  // rows of [name, µs, filled µs, colour]; o.line: a marked time
  function bars(W,rows,max,aria,o){o=o||{};let q='',y=2;const Yb=[];rows.forEach(([n,v,f,c])=>{q+=T(1,y+12,n+': '+US(v),{fs:12.5,w:700});y+=18;Yb.push(y);const w=v/max*(W-3);q+=rect(1,y,w,22,mix(c,8),c,{rx:3})+(f?rect(1,y,f/max*(W-3),22,mix(c,46),c,{rx:3}):'');y+=32});
    if(o.line){const x=1+o.line/max*(W-3);Yb.forEach(b=>q+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+(b-2)+'" y2="'+(b+24)+'" stroke="'+B+'" stroke-width="2.4"/>')}return CUW.svg(W,y-6,q,aria)}
  fig('mm-hero',W=>bars(W,[['ours, 8 × 8 results per thread',D.us.p8,D.l2.p8,A],['cuBLAS',D.us.lib,D.l2.lib,G]],D.us.p8,'Our kernel takes '+US(D.us.p8)+', of which its bytes explain '+US(D.l2.p8)+'; cuBLAS '+US(D.us.lib)+' and '+US(D.l2.lib)));
  fig('mm-steps',W=>bars(W,[['1, plain',D.us.pl,0,M],['2, tiles',D.us.ti,0,M],['3, 4 × 4 results',D.us.p4,0,A],['4, 8 × 8 results',D.us.p8,0,A],['5, four numbers per read',D.us.p84,0,A],['cuBLAS',D.us.lib,0,G]].map(r=>[r[0],r[1],r[1],r[3]]),D.us.pl,'The ladder: plain '+US(D.us.pl)+', tiles '+US(D.us.ti)+', 4 by 4 '+US(D.us.p4)+', 8 by 8 '+US(D.us.p8)+', four numbers per read '+US(D.us.p84)+', cuBLAS '+US(D.us.lib),{line:D.ord}));
  // thread 5's first turn in the fetch loop: a strip of four neighbours in memory, and the corner of the tile they go to
  fig('mm-tiles',W=>{const g=W<430?14:30,w=(W-g)/2,m=30,s=(w-m)/6,h=Math.min(30,s),L4=['x','y','z','w'],N=[0,1,2,3];let q='';
    [[A,'from A: row 0','k =','tile a','row of A',0],[G,'from B: k = 0','column','tile b','column of B',1]].forEach(([c,t,u,n,ax,b],p)=>{const x=p*(w+g),X=x+m;q+=T(x+1,14,t,{fs:13,w:700})+T(x+1,34,u,{fs:12.5});
      N.forEach(i=>{const cx=X+(i+1)*s;q+=mid(cx+s/2,34,20+i,{fs:12.5})+rect(cx+1,41,s-2,h-2,mix(c,40),c,{rx:3})+mid(cx+s/2,40+h/2+4.5,'.'+L4[i],{fs:12.5,w:700})});
      const y0=41+h;q+='<path d="M'+r1(X+3*s)+' '+(y0+4)+'v18m-5 -6l5 6l5 -6" fill="none" stroke="'+M+'" stroke-width="1.6"/>';
      const Y=y0+66;q+=T(x+1,Y-24,n,{fs:13,w:700})+T(x+w,Y-24,ax,{a:'end',fs:12.5})+T(x+1,Y-6,'k',{fs:12.5});
      for(let j=0;j<6;j++)q+=mid(X+j*s+s/2,Y-6,b?19+j:j,{fs:12.5});
      for(let i=0;i<6;i++){q+=T(X-6,Y+i*h+h/2+4.5,b?i:19+i,{a:'end',fs:12.5});for(let j=0;j<6;j++){const l=b?(i===0&&j>0&&j<5?j-1:-1):(j===0&&i>0&&i<5?i-1:-1);q+=rect(X+j*s+1,Y+i*h+1,s-2,h-2,l<0?'none':mix(c,40),l<0?LN:c,{rx:3})+(l<0?'':mid(X+j*s+s/2,Y+i*h+h/2+4.5,'.'+L4[l],{fs:12.5,w:700}))}}});
    return CUW.svg(W,41+Math.min(30,s)*7+70,q,'Thread 5 reads row 0 of A at k = 20 to 23; the four numbers go below each other into tile a, at a[20][0] to a[23][0]. It reads columns 20 to 23 of B at k = 0; they go side by side into tile b, at b[0][20] to b[0][23].')});
  fig('mm-peaks',W=>{const max=D.us.p84;let q='',y=2;[['ordinary units, least time 1,136 µs',[['ours, 32 bits',D.us.p84,D.ord,A],['cuBLAS, 32 bits',D.us.lib,D.ord,G]]],['tensor cores, least time 535 µs',[['cuBLAS, bfloat16',D.ty.bfloat16,D.tc,O]]]].forEach(([h,rs])=>{q+=T(1,y+12,h,{fs:13,w:700});y+=24;rs.forEach(([n,v,f,c])=>{q+=T(1,y+12,n+': '+US(v),{fs:12.5});y+=17;q+=rect(1,y,v/max*(W-3),22,mix(c,8),c,{rx:3})+rect(1,y,f/max*(W-3),22,mix(c,46),c,{rx:3});y+=32});y+=8});return CUW.svg(W,y-12,q,'On ordinary units ours takes '+US(D.us.p84)+' and cuBLAS '+US(D.us.lib)+' of at least 1,136; on tensor cores cuBLAS takes '+US(D.ty.bfloat16)+' of at least 535')});

  // ---- section 1: one line of memory, two readings
  const cell=(x,y,w,h,v,c,o)=>rect(x+1,y+1,w-2,h-2,mix(c,(o&&o.p)||26),c,{rx:3,sw:o&&o.sw,c:o&&o.c})+mid(x+w/2,y+h/2+4.5,v,{fs:13,w:600}),CC=[A,O,K];
  const S1=[{g:3,rows:[[1,2,3],[4,5,6]],col:(r,c)=>r,h:'as we mean it: 2 rows of 3',note:'row by row: 1 2 3, then 4 5 6'},{g:2,h:'the library, told "2 rows, 3 columns"',note:'it takes 2 numbers for each column'},{g:2,rows:[[1,3,5],[2,4,6]],col:(r,c)=>c,h:'the library, told "2 rows, 3 columns"',note:'rows 1 3 5 and 2 4 6: this is not A',bad:1},{g:3,h:'the library, told "3 rows, 2 columns"',note:'now it takes 3 numbers for each column'},{g:3,rows:[[1,4],[2,5],[3,6]],col:(r,c)=>c,h:'the library, told "3 rows, 2 columns"',note:'A with rows and columns exchanged: A.T',ok:1}];
  function sceneA(W,s){const cw=Math.min(46,(W-20)/6),x0=(W-6*cw)/2;let q=T(1,14,'memory, one long line',{fs:12.5,w:700});for(let i=0;i<6;i++)q+=cell(x0+i*cw,22,cw,32,i+1,CC[Math.floor(i/s.g)]);for(let g=0;g<6/s.g;g++){const a=x0+g*s.g*cw+4,b=x0+(g+1)*s.g*cw-4;q+='<path d="M'+r1(a)+' 60v5H'+r1(b)+'v-5" fill="none" stroke="'+CC[g]+'" stroke-width="2"/>'+mid((a+b)/2,80,(s===S1[0]?'row ':'column ')+g,{fs:12.5})}
    q+=T(1,108,s.h,{fs:12.5,w:700});const y=118;if(s.rows){const n=s.rows[0].length,x1=(W-n*cw)/2;s.rows.forEach((R,r)=>R.forEach((v,c)=>q+=cell(x1+c*cw,y+r*34,cw,34,v,CC[s.col(r,c)],{c:'rd-new'})))}else q+=mid(W/2,y+54,'?',{fs:26,fill:M});
    const [n,y2]=say(W,y+112,s.note,s.bad?B:s.ok?G:null);return CUW.svg(W,y2,q+n,s.h+'. '+s.note)}
  // ---- section 5: folding
  const S2=[{gap:1,note:'2 windows of 4 rows, and one w'},{gap:1,mem:1,note:'in memory the 8 rows follow each other'},{gap:0,note:'read as one matrix: 8 rows of 5'},{gap:0,res:1,note:'one matmul: (8, 5) @ (5, 3) = (8, 3)'},{gap:1,res:1,mark:6,note:'read as (2, 4, 3). Row 6 = 1 × 4 + 2: window 1, character 2'}];
  function sceneB(W,s){const u=Math.min(24,(W-84)/11),h=22,gp=s.gap?18:0,xx=40,xw=xx+5*u+22,xr=xw+3*u+22;let q='';const y0=28,Y=r=>y0+r*h+(r>3?gp:0);
    q+=mid(xx+2.5*u,16,s.gap?'x (2, 4, 5)':'x (8, 5)',{fs:12.5,w:700})+mid(xw+1.5*u,16,'w (5, 3)',{fs:12.5,w:700});if(s.res)q+=mid(Math.min(xr+1.5*u,W-34),16,s.gap?'(2, 4, 3)':'(8, 3)',{fs:12.5,w:700});
    for(let r=0;r<8;r++){const c=r<4?A:K,on=s.mark===r;q+=T(xx-6,Y(r)+15,s.gap&&!s.mem?r%4:r,{a:'end',fs:12,w:on?700:0});for(let k=0;k<5;k++)q+=rect(xx+k*u+1,Y(r)+1,u-2,h-2,mix(c,on?60:26),on?I:c,{rx:2});if(s.res)for(let k=0;k<3;k++)q+=rect(xr+k*u+1,Y(r)+1,u-2,h-2,mix(c,on?60:26),on?I:c,{rx:2,c:'rd-new'})}
    for(let r=0;r<5;r++)for(let k=0;k<3;k++)q+=rect(xw+k*u+1,y0+r*h+1,u-2,h-2,mix(O,26),O,{rx:2});
    if(s.gap)[0,1].forEach(g=>q+='<text transform="translate(12 '+r1(Y(g*4)+44)+') rotate(-90)" text-anchor="middle" font-size="12.5" fill="var(--ink)">window '+g+'</text>');
    if(s.mem)q+='<path d="M'+r1(xx+5*u+6)+' '+(y0+4)+'V'+(Y(7)+h-4)+'" stroke="'+B+'" stroke-width="3" class="rd-new"/>';
    const [n,y]=say(W,y0+8*h+18+12,s.note);return CUW.svg(W,y,q+n,s.note)}
  const play=(k,S,f,label)=>{const el=$('mm-dr-'+k),q=RD.anim({card:'mm-fig-'+k,ctl:'mm-ctl-'+k,n:S.length,draw:i=>{el.innerHTML=f(RD.width(el),S[i])},ms:5200,label:label,list:'mm-sx-'+k});RD.onResize(()=>q.redraw())};

  // ---- section 4: rounds
  fig('mm-rounds',W=>{const P=D.rounds,l=44,r=8,t=20,H=256,b=38,x0=1100,x1=5800,X=v=>l+(v-x0)/(x1-x0)*(W-l-r),Y=v=>t+(1-v/4200)*(H-t-b);let q=T(1,12,'µs',{fs:12,fill:M});[0,1000,2000,3000,4000].forEach(v=>q+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+LN+'"/>'+T(l-5,Y(v)+4,num(v),{a:'end',fs:12,fill:M}));[2048,3072,4096,5120].forEach(v=>q+=mid(X(v),H-b+16,num(v),{fs:12}));q+=mid((l+W-r)/2,H-1,'rows of A',{fs:12.5});
    [340,680,1020,1360].forEach(k=>{const x=X(k*4);q+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+t+'" y2="'+(H-b)+'" stroke="'+B+'" stroke-dasharray="4 3"/>'});[[2,A],[3,G]].forEach(([k,c])=>q+='<polyline fill="none" stroke="'+c+'" stroke-width="2.2" points="'+P.map(p=>r1(X(p[0]))+','+r1(Y(p[k]))).join(' ')+'"/>'+P.map(p=>'<circle cx="'+r1(X(p[0]))+'" cy="'+r1(Y(p[k]))+'" r="2.4" fill="'+c+'"/>').join(''));
    let y=H+8;[[A,'ours'],[G,'cuBLAS']].forEach(([c,n])=>{q+=rect(2,y+4,18,4,c)+T(27,y+11,n,{fs:12.5});y+=18});return CUW.svg(W,y,q,'Our time jumps just behind 340, 680, 1,020 and 1,360 thread blocks; the time of cuBLAS grows more evenly')});

  // ---- section 6: bits and times
  fig('mm-bits',W=>{const u=(W-4)/32,R=[['float32',8,23,D.ty.float32],['TF32',8,10,D.ty.TF32],['float16',5,10,D.ty.float16],['bfloat16',8,7,D.ty.bfloat16],['FP8',4,3,D.ty.FP8]],mx=D.ty.float32;let q='',y=2;R.forEach(([n,e,m,t])=>{q+=T(1,y+12,n,{fs:12.5,w:700})+T(W-1,y+12,'1 + '+e+' + '+m,{a:'end',fs:12.5});y+=17;for(let i=0;i<1+e+m;i++)q+=rect(2+i*u+.6,y,u-1.2,15,mix(i?i<=e?O:A:M,50),i?i<=e?O:A:M,{rx:1.5});y+=20;q+=rect(1,y,t/mx*(W-3),15,mix(G,34),G,{rx:2});const s=US(t),w=CUW.textWidth(s,12.5)*1.1,f=t/mx*(W-3);q+=T(f>w+12?7:f+7,y+12,s,{fs:12.5,w:600});y+=30});
    let x=2;[[M,'sign'],[O,'size'],[A,'digits']].forEach(([c,n])=>{q+=rect(x,y,13,12,mix(c,50),c,{rx:2})+T(x+18,y+11,n,{fs:12.5});x+=32+CUW.textWidth(n,12.5)*1.1});return CUW.svg(W,y+16,q,'Bits of five number types and the time of the large matmul: '+R.map(r=>r[0]+' '+US(r[3])).join(', '))});

  // ---- section 7
  fig('mm-ownfig',W=>{let q='',y=2;[['4 million products of 4 × 4',D.own.small],['x @ w, bias and GELU, 4,096 cubed',D.own.tail]].forEach(([h,v3])=>{const mx=Math.max(...v3),p=v3[0],o=v3[v3.length-1];q+=T(1,y+12,h,{fs:13,w:700});y+=22;(v3.length>2?[['PyTorch, @',p,G],['PyTorch, one line compiled',v3[1],G],['our kernel',o,A]]:[['PyTorch',p,G],['our kernel',o,A]]).forEach(([n,v,c])=>{q+=T(1,y+12,n+': '+US(v),{fs:12.5});y+=17;q+=rect(1,y,v/mx*(W-3),20,mix(c,40),c,{rx:3});y+=28});y+=10});return CUW.svg(W,y-12,q,'Millions of tiny products: PyTorch with @ '+US(D.own.small[0])+', one compiled line '+US(D.own.small[1])+', ours '+US(D.own.small[2])+'. The large matmul with bias and GELU: PyTorch '+US(D.own.tail[0])+', ours '+US(D.own.tail[1]))});
  play('a',S1,sceneA,'Step of the two readings');play('b',S2,sceneB,'Step of the folding');

  // ---- the live box: the divisions of sections 2 to 4 and 6
  const calc=(r,k,n,t)=>{const c=2*r*k*n,by=4*(r*k+k*n+r*n),mem=by<=88e6?7e12:1.7e12,q=(p,b)=>Math.max(c/p,b/mem)*1e6,bl=Math.ceil(r/128)*Math.ceil(n/128);return {c,ord:q(121e12,by),tc:q(257e12,by/2),bytes:by/mem*1e6>c/121e12*1e6,bl,rounds:bl/340,share:100*q(121e12,by)/t}};window.MMB={calc};
  function live(){const v=id=>Math.min(65536,Math.max(1,Math.round(+$(id).value||1))),r=v('mm-r'),k=v('mm-k'),n=v('mm-n'),t=Math.max(.1,+$('mm-t').value||1),q=calc(r,k,n,t),box=(a,b)=>'<div><div class="k">'+a+'</div><div class="v">'+b+'</div></div>',f=x=>x>=100?num(Math.round(x)):x>=1?x.toFixed(1):x>=.01||!x?x.toFixed(2):'under 0.01';
    $('mm-big').innerHTML=box('calculations',q.c>=1e9?f(q.c/1e9)+' billion':f(q.c/1e6)+' million')+box('least time, ordinary units, 32 bits',f(q.ord)+' µs')+box('least time, tensor cores, 16 bits',f(q.tc)+' µs')+box('your share of the ordinary limit',f(q.share)+' %')+box('our kernel: thread blocks / 340',num(q.bl)+' / 340 = '+q.rounds.toFixed(2));
    let s=q.share>103?'Faster than ordinary units can be: this ran on tensor cores, or with fewer bits, or the clock was read wrong. Against the tensor cores it is '+f(100*q.tc/t)+' %.':q.share>=50?'About as close as the library came on the large matmul. On these units little is left.':q.ord<20?'A small job: starting it takes longer than calculating. Compare with the library, not with the limit.':'There is room. First compare with cuBLAS at the same size.';
    if(q.bytes)s+=' Here the bytes, not the calculations, set the least time.';const bad=[['inner size',k],['columns',n]].filter(x=>x[1]%8).map(x=>x[0]);if(bad.length)s+=' Not a multiple of 8: '+bad.join(', ')+'. In bfloat16 the library may fall back to a slower kernel.';
    $('mm-say').textContent=s;$('mm-say').classList.toggle('bad',q.share>103||bad.length>0)}
  ['mm-r','mm-k','mm-n','mm-t'].forEach(id=>$(id).addEventListener('input',live));stat.push(live);

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
