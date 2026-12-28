// The figures of lesson 23, 2D: the course's shared drawings (CUW) and 50_js_tc_data.js (TCD, recorded). Blue is card 0, orange card 1, green a finished sum.
(function(){
  if(!window.CUW||!window.RD||!window.TCD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=TCD,A='var(--c1)',B='var(--c2)',G='var(--c3)',P='var(--c5)',M='var(--mute)',LN='var(--line)',I='var(--ink)',X='var(--bad)',num=CUW.num,r1=x=>Math.round(x*10)/10,CC=[A,B];
  $('tc-strip').innerHTML=CUW.strip({lesson:23});$('tc-place').textContent=CUW.place(23);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?2:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,s,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(s||LN)+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const arr=(x1,y1,x2,y2,c,o)=>CUW.arrow(x1,y1,x2,y2,Object.assign({c:c||M,w:2.4},o||{}));
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the puzzle: which places held a right sum after the time limit (1 right, 0 no number, 2 a sum of another pair)
  fig('tc-hero',W=>{let b='',y=0;const say=[];D.hero.forEach((runs,c)=>{const n=1000+c,k=(W-2)/1001,nm={1:'right',2:'a wrong pair',0:'no sum (0)'};b+=T(1,y+14,'card '+c+': '+num(n)+' numbers',{fs:13,w:700});let at=0;const seen={};
      b+=rect(1,y+22,n*k,34,'none',LN);runs.forEach(([v,m])=>{b+='<rect x="'+r1(1+at*k)+'" y="'+(y+22)+'" width="'+r1(Math.max(3,m*k))+'" height="34" fill="'+(v===1?mix(G,45):v===0?I:mix(X,45))+'"/>';if(m*k>90)b+=T(1+(at+m/2)*k,y+44,nm[v],{a:'middle',fs:13,w:700});seen[v]=(seen[v]||0)+m;at+=m});
      const t=[1,2,0].filter(v=>seen[v]).map(v=>num(seen[v])+' '+nm[v]).join(', ');say.push('card '+c+': '+t);b+=T(1,y+74,t,{fs:12.5});y+=96});return CUW.svg(W,y-14,b,say.join('; '))});

  // ---- by hand, through the processor
  function hand(W,s){const cw=Math.min(150,W*.36),y0=20,yc=150,x=[2,W-cw-2],pw=W-4;let b=T(2,13,'the processor’s memory',{fs:13,w:700})+rect(2,y0,pw,64,mix(P,6),P,{rx:8});
    const bw=cw-20,lab=(xx,yy,t,c,on,cl)=>rect(xx,yy,bw,30,mix(c,on?34:12),c,{rx:5,c:cl})+T(xx+bw/2,yy+20,t,{a:'middle',fs:W<400?12:12.5});
    [0,1].forEach(c=>{b+=rect(x[c],yc,cw,78,mix(CC[c],5),CC[c],{rx:8})+T(x[c]+cw/2,yc+18,'card '+c,{a:'middle',fs:13,w:700});b+=lab(x[c]+10,yc+34,s===3?'the sum':'its slopes',s===3?G:CC[c],true,s===3?'rd-new':'')});
    const midx=c=>x[c]+cw/2;[0,1].forEach(c=>b+=line(midx(c),y0+66,midx(c),yc-2,LN,{w:2,d:1}));
    if(s===1||s===2)[0,1].forEach(c=>{if(s===1||c)b+=lab(x[c]+10,y0+17,c?'h[1]':'h[0]',CC[c],true,s===1?'rd-new':'')});
    if(s===2)b+=lab(x[0]+10,y0+17,'h[0]: the sum',G,true,'rd-new')+(W>=360?arr(x[1]+6,y0+32,x[0]+bw+14,y0+32,G)+T(W/2,y0+24,'a core adds',{a:'middle',fs:12}):'');
    if(s===3)b+=lab(x[0]+10,y0+17,'h[0]: the sum',G,true);
    if(s===1)[0,1].forEach(c=>b+=arr(midx(c),yc-4,midx(c),y0+68,CC[c])+T(midx(c)+(c?-10:10),yc-28,(c?'2nd':'1st')+' copy',{fs:12.5,a:c?'end':'start'}));
    if(s===3)[0,1].forEach(c=>b+=arr(midx(c),y0+68,midx(c),yc-4,G)+T(midx(c)+(c?-10:10),yc-28,(c?'4th':'3rd')+' copy',{fs:12.5,a:c?'end':'start'}));
    const N=['No way from card to card.','Two copies, one after the other.','The cards wait for one core.','Two more copies.'][s];b+=T(W/2,yc+102,N,{a:'middle',fs:13,w:600});return CUW.svg(W,yc+110,b,N)}

  // ---- halves on paper
  const X0=[[2,7,-1,8],[9,-4,6,12]],SUM=[11,3,5,20],sg=v=>String(v).replace('-','−');
  function half(W,s){const gx=14,c4=(W-2*8-gx)/4,cs=Math.min(c4,64),wid=cs*4+gx,x0=(W-wid)/2,px=i=>x0+i*cs+(i>1?gx:0);let b='';
    const box=(i,y,v,c,on,cl)=>rect(px(i)+2,y,cs-4,36,mix(c,on?36:12),c,{rx:5,c:cl,d:v===''})+(v===''?'':T(px(i)+cs/2,y+23,sg(v),{a:'middle',fs:15,w:700}));
    [0,1].forEach(c=>{const y=c?178:24;b+=T(x0,y-8,'card '+c,{fs:13,w:700});for(let i=0;i<4;i++){const mine=(i<2)===(c===0),done=(s>=2&&mine)||s===3;b+=box(i,y,done?SUM[i]:X0[c][i],done?G:CC[c],mine||s===3,(s===2&&mine)||(s===3&&!mine)?'rd-new':'')}
      const m0=c?2:0,l=c?'its half: the second':'its half: the first';b+=T(px(m0)+cs,y+52,l,{a:'middle',fs:12,fill:M});
      if(s===1){const yy=c?120:84;}});
    if(s===1||s===3){const y1=78,y2=162;[[0,2],[1,0]].forEach(([c,i])=>{const j=s===1?i:(c?2:0),xx=px(j)+cs,up=c===1,co=s===1?CC[c]:G,t=(s===1?X0[c]:SUM).slice(j,j+2).map(sg).join(', ');const xa=xx;b+=(up?arr(xa,y2-14,xa,y1+10,co,{w:3}):arr(xa,y1+10,xa,y2-14,co,{w:3}))+T(xa+10,(y1+y2)/2+2,t,{fs:13,w:700})})}
    const N=['Each card has its own list.','Each sends the half that is not its own.','Two additions on each card.','Each sends its finished half.'][s];b+=T(W/2,254,N,{a:'middle',fs:13,w:600});return CUW.svg(W,262,b,'card 0 and card 1, step '+(s+1)+': '+N)}

  // ---- four copies at once share one place
  fig('tc-links',W=>{const lw=Math.min(150,W*.38),x0=lw+6,k=(W-x0-46)/126,h=26;let b='';D.links.forEach(([n,c,t],i)=>{const y=6+i*42,lim=31.5*c;b+=T(1,y+12,n,{fs:12.5})+T(1,y+27,c+(c>1?' copies':' copy'),{fs:12,fill:M})+rect(x0,y,lim*k,h,'none',M,{d:1})+rect(x0,y,t*k,h,mix(P,34),P)+T(x0+t*k+5,y+18,t.toFixed(1),{fs:12.5,w:700,halo:1})});
    const y=6+D.links.length*42;return CUW.svg(W,y+16,b+T(x0,y+10,'GB per second, all copies together',{fs:12,fill:M}),D.links.map(r=>r[0]+': '+r[2]).join('; '))});

  // ---- recorded: one training step
  fig('tc-step',W=>{const end=108,lw=2,k=(W-lw-6)/end,S=D.step;let b=T(1,14,'the model’s own kernels',{fs:13,w:700})+T(1,82,'NCCL’s kernels: '+S.nccl.length+' buckets',{fs:13,w:700});S.own.forEach(([a,z])=>{b+=rect(lw+a*k,22,Math.max(1,(z-a)*k),28,mix(G,34),G,{rx:1})});S.nccl.forEach(([a,z],i)=>{b+=rect(lw+a*k,90,(z-a)*k,28,mix(A,34),A,{rx:1})+((z-a)*k>15?T(lw+(a+z)/2*k,109,String(i+1),{a:'middle',fs:12}):'')});
    b+=T(lw+12*k,41,'forward, then backward',{fs:12.5})+line(lw+D.back*k,18,lw+D.back*k,126,X,{w:1.5,d:1})+T(lw+D.back*k-4,64,'last slope',{fs:12,a:'end',fill:X});[0,25,50,75,100].forEach(v=>{b+=T(lw+v*k,142,v+(v===100?' ms':''),{fs:12,fill:M,a:v?'middle':'start'})});return CUW.svg(W,148,b,'the model’s kernels from 0 to '+S.own[S.own.length-1][1]+' ms; 13 kernels of NCCL from '+S.nccl[0][0]+' to '+S.nccl[12][1]+' ms')});

  // ---- three calls on the paper numbers
  fig('tc-three',W=>{const cs=Math.min(38,(W-20)/9.2),gap=W-2-8*cs;let b='';const row=(x,y,v,cols)=>v.forEach((q,i)=>{b+=q===''?rect(x+i*cs+1,y,cs-2,28,'none',LN,{d:1}):rect(x+i*cs+1,y,cs-2,28,mix(cols[i],30),cols[i],{rx:4})+T(x+i*cs+cs/2,y+19,sg(q),{a:'middle',fs:13,w:700})});
    const x1=W-2-4*cs;[['reduce-scatter',[[X0[0],[A,A,A,A]],[X0[1],[B,B,B,B]]],[[[11,3,'',''],[G,G,0,0]],[['','',5,20],[0,0,G,G]]]],['all-gather',[[[2,7,'',''],[A,A]],[['','',9,-4],[0,0,B,B]]],[[[2,7,9,-4],[A,A,B,B]],[[2,7,9,-4],[A,A,B,B]]]],['all-reduce',[[X0[0],[A,A,A,A]],[X0[1],[B,B,B,B]]],[[SUM,[G,G,G,G]],[SUM,[G,G,G,G]]]]].forEach(([n,a,z],j)=>{const y=j*124;b+=T(1,y+14,n,{fs:13.5,w:700})+T(1,y+32,'brings',{fs:12,fill:M})+T(x1,y+32,'gets',{fs:12,fill:M});[0,1].forEach(c=>{const yy=y+38+c*36;row(1,yy,a[c][0],a[c][1]);row(x1,yy,z[c][0],z[c][1]);b+=arr(4*cs+6,yy+14,x1-5,yy+14,M,{w:1.6})})});
    return CUW.svg(W,362,b,'upper row card 0, lower row card 1')});

  // ---- the flight recorder's lists
  fig('tc-lists',W=>{const n=D.lists.length,bw=(W-40)/2,h=26;let b=T(34,14,'card 0',{fs:13,w:700,fill:A})+T(40+bw,14,'card 1',{fs:13,w:700,fill:B});D.lists.forEach(([p,q],i)=>{const y=22+i*32,same=p===q;b+=T(1,y+18,String(i+1),{fs:12.5,w:same?400:700});[[p,34,A],[q,40+bw,B]].forEach(([t,x,c])=>{b+=t===null?rect(x,y,bw-6,h,'none',LN,{d:1})+T(x+(bw-6)/2,y+17,'no call',{a:'middle',fs:12,fill:M}):rect(x,y,bw-6,h,same?mix(c,14):mix(X,30),same?c:X,{rx:4,sw:same?1:2})+T(x+(bw-6)/2,y+17,num(t),{a:'middle',fs:13,w:600})})});
    return CUW.svg(W,22+n*32,b,D.lists.map((r,i)=>'row '+(i+1)+': '+r.join(' and ')).join('; '))});

  // ---- the way of the bytes: written with a mark, looked for, added
  function path(W,s){const gx=14,cs=Math.min((W-40-gx)/4,64),x0=(W-cs*4-gx)/2,px=i=>x0+i*cs+(i>1?gx:0),y0=22,ym=104,y1=226;let b=T(x0,14,'card 0',{fs:13,w:700})+T(x0,y1+54,'card 1',{fs:13,w:700});
    const box=(i,y,v,c,o)=>rect(px(i)+2,y,cs-4,34,v===''?'none':mix(c,o.on?36:12),c,{rx:5,d:o.dash,c:o.nw?'rd-new':''})+(v===''?'':T(px(i)+cs/2,y+22,sg(v),{a:'middle',fs:15,w:700}));
    b+=rect(2,ym-22,W-4,82,mix(P,6),P,{rx:8})+T(W/2,ym-7,'the processor’s memory',{a:'middle',fs:12.5,w:700});
    for(let i=0;i<4;i++){const a=i<2;[0,1].forEach(c=>{const mine=a===(c===0),done=(s>=1&&mine)||s===3;b+=box(i,c?y1:y0,done?SUM[i]:X0[c][i],done?G:CC[c],{on:mine||done,dash:!mine&&!done,nw:(s===1&&mine)||(s===3&&!mine)})});
      const w=a?1:0,f=s>=2;b+=box(i,ym,f?SUM[i]:X0[w][i],f?G:CC[w],{on:1,nw:s===0||s===2})}
    [0,2].forEach(i=>{const x=px(i)+cs;b+=T(x,ym+51,'✓',{a:'middle',fs:14,w:700,fill:G});const top=[y0+38,ym-26],bot=[y1-4,ym+64],down=i===2,first=s===0||s===1;
      // first half: card 1 writes, card 0 reads; then card 0 writes, card 1 reads. second half the other way round
      const wr=s===0||s===2,upper=(i===0)===(s===1||s===2),co=s<2?CC[i===0?1:0]:G;
      if(upper)b+=wr?arr(x,top[0],x,top[1],co,{w:3}):arr(x,top[1],x,top[0],co,{w:3});else b+=wr?arr(x,bot[0],x,bot[1],co,{w:3}):arr(x,bot[1],x,bot[0],co,{w:3});b+=T(x+10,upper?(top[0]+top[1])/2+4:(bot[0]+bot[1])/2+4,wr?'writes':s===1?'reads, adds':'reads',{fs:12.5,w:600})});
    const N=['Each writes the half that is not its own.','Each finds the mark, reads, and adds its half.','Each writes its finished half.','Each finds the mark and takes the other half.'][s];b+=T(W/2,y1+78,N,{a:'middle',fs:13,w:600});return CUW.svg(W,y1+86,b,N)}

  // ---- the same with 1,000 and 1,001 numbers
  function len(W,s){const m=10,w=W-2*m,h0=(w-10)/2,x=[m,m+h0+10],y0=22,ym=104,y1=226;let b=T(m,14,'card 0: 1,000 numbers',{fs:13,w:700})+T(m,y1+54,'card 1: 1,001 numbers',{fs:13,w:700});
    const bar=(xx,y,ww,t,c,o)=>{o=o||{};return rect(xx,y,ww,34,mix(c,o.p||26),c,{rx:4,c:o.nw?'rd-new':''})+(t?T(xx+ww/2,y+22,t,{a:'middle',fs:13,w:700}):'')};
    b+=rect(2,ym-22,W-4,82,mix(P,6),P,{rx:8})+T(W/2,ym-7,'the processor’s memory',{a:'middle',fs:12.5,w:700});const z=14;
    if(s<3){b+=bar(x[0],y0,h0,s>0?'500 sums':'500',s>0?G:A)+bar(x[1],y0,h0,'500',A)+bar(x[0],y1,h0,'504',B)+bar(x[1],y1,h0,s>0?'497 wrong':'497',s>0?X:B)}
    else{b+=bar(x[0],y0,h0,'500 right',G,{nw:1})+bar(x[1],y0,h0-z,'498 wrong',X,{nw:1})+bar(x[1]+h0-z+2,y0,z-2,'',I,{p:80})+bar(x[0],y1,h0-z,'500 right',G,{nw:1})+bar(x[0]+h0-z+2,y1,z-2,'',I,{p:80})+bar(x[1],y1,h0,'497 wrong',X,{nw:1})}
    if(s===1){b+=bar(x[0],ym,h0,'504',B,{nw:1})+bar(x[1],ym,h0,'500',A,{nw:1})+arr(x[0]+20,ym-26,x[0]+20,y0+38,G,{w:3})+T(x[0]+32,76,'wants 500',{fs:12.5,w:600})+arr(x[1]+20,ym+64,x[1]+20,y1-4,G,{w:3})+T(x[1]+32,ym+90,'wants 497',{fs:12.5,w:600})}
    if(s>=2){b+=bar(x[0],ym,h0-z,'500',G,{nw:s===2})+rect(x[0]+h0-z+2,ym,z-2,34,'none',X,{d:1,rx:2})+bar(x[1],ym,h0-z,'497',X,{nw:s===2})+rect(x[1]+h0-z+2,ym,z-2,34,'none',X,{d:1,rx:2})+arr(x[1]+20,ym-26,x[1]+20,y0+38,X,{w:3})+T(x[1]+32,76,s===2?'wants 500: waits':'stopped',{fs:12.5,w:600})+arr(x[0]+20,ym+64,x[0]+20,y1-4,X,{w:3})+T(x[0]+32,ym+90,s===2?'wants 504: waits':'stopped',{fs:12.5,w:600})}
    const N=['Each cuts by its own length.','Enough numbers, but the second pieces do not fit.','The last marks never come: both wait.','The narrow pieces: no sum. 2 on card 0, 4 on card 1.'][s];b+=T(W/2,y1+78,N,{a:'middle',fs:13,w:600});return CUW.svg(W,y1+86,b,N)}
  [['hand',4,hand],['half',4,half],['path',4,path],['len',4,len]].forEach(([k,n,f])=>{const el=$('tc-dr-'+k);const an=RD.anim({card:'tc-fig-'+k,ctl:'tc-ctl-'+k,n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:4800,label:'Step',list:'tc-sx-'+k});RD.onResize(()=>an.redraw())});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
