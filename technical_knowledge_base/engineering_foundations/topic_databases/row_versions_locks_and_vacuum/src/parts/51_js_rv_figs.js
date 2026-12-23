// The figures of lesson 10, 2D, from 50_js_rv_data.js (RVD, recorded on PostgreSQL 18.7) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.RVD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.RVD,r1=x=>Math.round(x*10)/10,M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',nf=n=>Number(n).toLocaleString('en-US');
  $('rv-strip').innerHTML=DBW.strip({lesson:10});$('rv-place').textContent=DBW.place(10);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="6 5"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const step=(k,n,label,draw,ms)=>{if(!$('rv-fig-'+k))return;const el=$('rv-dr-'+k),a=RD.anim({card:'rv-fig-'+k,ctl:'rv-ctl-'+k,n,ms:ms||5000,label,list:'rv-sx-'+k,draw:i=>{el.innerHTML=draw(RD.width(el),i)}});RD.onResize(()=>a.redraw())};

  // ---- the page of credits. P: {free, entries: [[no, 1 version | 2 points on | 0 free, to]], v: [[entry, name, balance, made, ended, entry of the next version or 0]] from the lowest place up}
  // o: {n: room for so many versions, neu: [entries whose version is new], mark: [entries whose "ended by" is new], dead: [entries], ent: [entries that changed]}
  function page(W,P,o){const p=8,gt=24,rh=27,eh=24,has=(l,k)=>(l||[]).includes(k),nar=W<400,fs=nar?12:13;let b='';
    const H=30+eh+34+o.n*rh+p,cx=[p+6,p+(nar?28:36),(W-gt)*(nar?.57:.55),W-p-gt-8];b+=rect(.5,.5,W-1,H-1,S,'var(--dim)',{rx:10})+T(p,18,'pointers',{fs:12,fill:M});
    const x0=p+56,ew=Math.min(46,(W-x0-p)/7);P.entries.forEach(([k,t,to],i)=>{const x=x0+i*ew,ch=has(o.ent,k);b+=rect(x+1,6,ew-4,eh-2,t?C:'none',ch?O:'var(--dim)',{rx:4,d:!t,sw:ch?2:1,c:ch?'rd-new':''})+T(x+ew/2-1,21,t===2?k+'→'+to:k,{a:'middle',fs:12,w:600,fill:t?'var(--ink)':M})});
    const top=30+eh+34+(o.n-P.v.length)*rh,fy=34;b+=T(W/2,(fy+top-22)/2+6,'free: '+nf(P.free)+' bytes',{a:'middle',fs:12.5,fill:M});
    b+=T(cx[0],top-7,'pointer',{fs:11.5,fill:M})+T(cx[2],top-7,'made by',{fs:11.5,fill:M,a:'middle'})+T(cx[3],top-7,'ended by',{fs:11.5,fill:M,a:'end'});
    P.v.forEach(([k,n,bal,mk,en],i)=>{const y=top+i*rh,nw=has(o.neu,k),dd=has(o.dead,k),ka=n==='Karim';b+=rect(p,y,W-2*p-gt,rh-4,nw?mix(O,28):dd?mix(M,18):ka?mix(B,18):C,nw?O:ka&&!dd?B:'var(--dim)',{rx:5,sw:nw?2:1,c:nw?'rd-new':''});const f=dd?M:'var(--ink)';
      b+=T(cx[0]+4,y+16,k,{fs,fill:M})+T(cx[1]+6,y+16,n+' '+bal,{fs,w:ka?700:400,fill:f})+T(cx[2],y+16,mk,{fs,a:'middle',fill:f})+T(cx[3],y+16,en||'nobody',{fs,a:'end',fill:en?f:M,w:has(o.mark,k)?700:400});
      if(has(o.mark,k))b+=rect(cx[3]-34,y+2,40,rh-8,'none',O,{rx:4,sw:2,c:'rd-new'});if(dd)b+=line(cx[1]+2,y+12,cx[1]+DBW.textWidth(n+' '+bal,fs)+10,y+12,M,1.5)});
    // the chain: an arrow from each old version to the next one
    P.v.forEach(([k,,,,,nx],i)=>{const j=P.v.findIndex(v=>v[0]===nx);if(!nx||j<0)return;const xe=W-p-gt,ya=top+i*rh+7,yb=top+j*rh+16,xo=xe+17,nw=has(o.neu,nx),c=nw?O:B;b+='<g class="rv-chain'+(nw?' rd-new':'')+'"><path d="M'+r1(xe+1)+' '+r1(ya)+' C'+r1(xo)+' '+r1(ya)+' '+r1(xo)+' '+r1(yb)+' '+r1(xe+8)+' '+r1(yb)+'" fill="none" stroke="'+c+'" stroke-width="2"/><path d="M'+r1(xe+1)+' '+r1(yb)+' l9 -5 v10 Z" fill="'+c+'"/></g>'});
    return DBW.svg(W,H,b,'Page 0 of credits, '+nf(P.free)+' bytes free. '+P.v.map(v=>'Line pointer '+v[0]+': '+v[1]+' '+v[2]+', made by '+v[3]+', ended by '+(v[4]||'nobody')+(v[5]?', next version at line pointer '+v[5]:'')).join('; '))}
  step('pg',4,'Step on the page',(W,i)=>page(W,D.pages[i],[{n:6},{n:6,neu:[5],mark:[2],ent:[5]},{n:6},{n:6,neu:[6],mark:[5],ent:[6]}][i]));
  step('vac',3,'Step of the cleaning',(W,i)=>page(W,D.pages[4+i],[{n:7,dead:[2,5,7]},{n:7,ent:[2,5,7]},{n:7,neu:[5],mark:[6],ent:[5]}][i]));

  // ---- visibility: the same four versions, four snapshots
  const RDR=[['Reader A',[800],90],['Reader B',[800,801],40],['Reader C',[800,801,802],10],['A reader who asks now',[800,801,802],10]];
  step('vis',4,'Reader',(W,i)=>{const [n,c,sees]=RDR[i],vs=D.pages[4].v.filter(v=>v[1]==='Karim').sort((a,b)=>a[0]-b[0]),ok=x=>c.includes(x);
    const last=Math.max(...c)+(i===3?1:0),chip=x=>{const y=ok(x),rb=x===803&&i===3,un=x>last;return un&&x>last+1?'': '<span style="display:inline-block;margin:0 6px 6px 0;padding:3px 9px;border-radius:99px;font-size:13px;font-weight:600;border:1.5px '+(y?'solid var(--good)':'dashed var(--dim)')+';background:'+(y?mix(G,20):'none')+'">'+x+(y?' committed':rb?' rolled back':' and later: undecided')+'</span>'};
    const cell=(x,good)=>x?x+': <b>'+(ok(x)?'yes':'no')+'</b>':'nobody: <b>no</b>';
    return '<p style="margin:0 0 6px;font-size:14px"><b>'+n+'</b>: what does the snapshot say?</p><div>'+[800,801,802,803,804].map(chip).join('')+'</div><div class="dbw-t"><table><thead><tr><th>version</th><th>maker committed?</th><th>ender committed?</th><th>seen?</th></tr></thead><tbody>'+
      vs.map(v=>{const s=ok(v[3])&&!ok(v[4]);if(s&&v[2]!==sees)throw new Error('visibility '+i);const g=s?' class="good"':'';return '<tr><td'+g+'>'+v[2]+'</td><td'+g+'>'+cell(v[3])+'</td><td'+g+'>'+cell(v[4])+'</td><td'+g+'>'+(s?'<b>yes</b>':'no')+'</td></tr>'}).join('')+'</tbody></table></div>'});

  // ---- the row lock: the recorded run of two sessions
  {const to=[3,4,5,6],now=[90,90,40,10];step('lock',4,'Step of the two requests',(W,i)=>'<div class="rv-now"><div class="'+(i===3?'good':'')+'"><div class="k">Balance that counts now</div><div class="v">'+now[i]+'</div></div></div>'+DBW.timeline({steps:D.wait,names:{first:'Request 1: 50 credits',second:'Request 2: 30 credits'},upTo:to[i],lit:to[i],label:'Two charges of the same row'}).replace(/waits for Request 1: 50 credits/g,'waits for transaction 801'.replace('transaction 801','request 1')),5500)}

  // ---- the deadlock as a circle: requests at top left and bottom right, rows at top right and bottom left
  step('dl',6,'Step of the deadlock',(W,i)=>{const nar=W<400,bw=Math.min(170,W*.41),bh=62,H=318,x1=1,x2=W-bw-1,y1=26,y2=H-bh-34;let b='';
    const hold=[[1,1],[1,2],[1,2],[1,2],[0,2],[2,2]][i],w1=i===2||i===3,w2=i===3,act=[1,2,1,2,1,2][i];
    const node=(x,y,t,s,c,o)=>rect(x,y,bw,bh,mix(c,o.on?30:12),c,{sw:o.on?3:1.3,d:o.off,rx:o.row?4:14})+T(x+bw/2,y+25,t,{a:'middle',fs:nar?13:14,w:700})+T(x+bw/2,y+45,s,{a:'middle',fs:nar?11.5:12.5,fill:'var(--ink)'});
    const arr=(xa,ya,xb,yb,c,wait,t,anc,lx,ly)=>{const dx=xb-xa,dy=yb-ya,l=Math.hypot(dx,dy),ux=dx/l,uy=dy/l,ex=xb-ux*(wait?10:0),ey=yb-uy*(wait?10:0);return '<g class="rd-new">'+line(xa,ya,ex,ey,c,3,wait)+(wait?'<path d="M'+r1(xb)+' '+r1(yb)+' L'+r1(xb-ux*13-uy*7)+' '+r1(yb-uy*13+ux*7)+' L'+r1(xb-ux*13+uy*7)+' '+r1(yb-uy*13-ux*7)+' Z" fill="'+c+'"/>':'')+'</g>'+T(lx,ly,t,{a:anc,fs:12,w:600})};
    const R1=i>=4?(i===4?'error 40P01':'must try again'):w1?'waits':'gives 20 to Lucia',R2=i>=5?'committed':w2?'waits':'gives 35 to Karim',mid=(x1+bw+x2)/2,ka=[70,70,70,70,90,125][i],lu=[240,205,205,205,205,205][i];
    if(i<4)b+=arr(x1+bw,y1+bh/2,x2,y1+bh/2,B,0,'holds','middle',mid,y1+bh/2-9);
    if(i>=1&&i<5)b+=arr(x2,y2+bh/2,x1+bw,y2+bh/2,'var(--c4)',0,'holds','middle',mid,y2+bh/2-9);
    if(w1)b+=arr(x1+bw/2,y1+bh,x1+bw/2,y2,X,1,'waits for','start',x1+bw/2+10,(y1+bh+y2)/2+4);
    if(w2)b+=arr(x2+bw/2,y2,x2+bw/2,y1+bh,X,1,'waits for','end',x2+bw/2-10,(y1+bh+y2)/2+4);
    if(i===4)b+=arr(x2+bw/2,y2,x2+bw/2,y1+bh,'var(--c4)',0,'gets the row','end',x2+bw/2-10,(y1+bh+y2)/2+4);
    b+=node(x1,y1,'Request 1',R1,i===4?X:B,{on:act===1,off:i>=4})+node(x2,y2,'Request 2',R2,'var(--c4)',{on:act===2});
    b+=node(x2,y1,"Karim's row",['90 → 70','90 → 70','90 → 70','90 → 70','90 → 125','125'][i],M,{row:1})+node(x1,y2,"Lucia's row",['240','240 → 205','240 → 205','240 → 205','240 → 205','205'][i],M,{row:1});
    if(i===3)b+=T(W/2,(y1+bh+y2)/2+(nar?34:4),'a circle',{a:'middle',fs:15,w:700,fill:X});
    const say=['Request 1 has locked Karim’s row','Request 2 has locked Lucia’s row','Request 1 waits for request 2','Both wait, and nobody can go on','Request 1 is stopped, its locks are free','Request 2 has paid; request 1 starts again'][i];b+=T(W/2,H-8,say,{a:'middle',fs:13,w:600});
    return DBW.svg(W,H,b,say)});

  // ---- the opening: one page and 89 pages
  fig('rv-puz',W=>{const c=W<400?17:22,g=4,cols=Math.floor((W-2)/(c+g)),lines=Math.ceil(89/cols),N=D.grow.held.find(q=>q[0]===20000)[1];let b=T(1,15,'four rows, at the start',{fs:13,w:700})+rect(1,24,c,c,mix(B,55),B,{rx:3})+T(c+10,24+c/2+4,'1 page',{fs:12.5,fill:M});const y=24+c+34;b+=T(1,y,'the same four rows, after 20,000 changes',{fs:13,w:700});
    for(let i=0;i<N;i++)b+=rect(1+(i%cols)*(c+g),y+9+Math.floor(i/cols)*(c+g),c,c,mix(O,45),O,{rx:3});const h=y+9+lines*(c+g)+16;return DBW.svg(W,h+4,b+T(1,h-2,N+' pages',{fs:12.5,fill:M}),'One page at the start, '+N+' pages after 20,000 changes')});

  // ---- HOT: index entry, line pointer 2, the chain on one page; before and after the page clears itself
  fig('rv-hotfig',W=>{const nar=W<400,ew=nar?62:92,px=ew+(nar?16:26),in0=px+8,pw=nar?54:76,n=3,g=nar?12:18,vw=(W-in0-pw-n*g-8)/n,rh=38;let b='';
    const two=(x,w,m,a,c,o)=>T(x+w/2,m-4,a,{a:'middle',fs:nar?11.5:12,fill:M})+T(x+w/2,m+13,c,{a:'middle',fs:13,w:700,fill:o?M:'var(--ink)'});
    const row=(y,t,after)=>{b+=T(1,y+13,t,{fs:13,w:700});const y0=y+24,m=y0+10+rh/2;b+=rect(px,y0,W-px-1,rh+20,S,'var(--dim)',{rx:8})+rect(1,y0+10,ew,rh,mix(O,18),O)+two(1,ew,m,'user 2:',nar?'ptr 2':'pointer 2');
      const ar=(x1,x2)=>{b+=line(x1,m,x2-6,m,B,2)+'<path d="M'+r1(x2)+' '+m+' l-8 -5 v10 Z" fill="'+B+'"/>'},xs=[0,1,2].map(i=>in0+pw+g+i*(vw+g));ar(1+ew,in0);b+=rect(in0,y0+10,pw,rh,C,'var(--dim)')+two(in0,pw,m,'pointer','2');
      if(after){b+=rect(xs[0],y0+10,vw,rh,'none','var(--dim)',{d:1})+T(xs[0]+vw/2,m+4,'removed',{a:'middle',fs:11.5,fill:M})+rect(xs[1],y0+10,vw,rh,'none','var(--dim)',{d:1})+two(xs[1],vw,m,nar?'ptr 5':'pointer 5','freed',1)}
      else [['90',0],['40',1]].forEach(([v,i])=>{ar(i?xs[0]+vw:in0+pw,xs[i]);b+=rect(xs[i],y0+10,vw,rh,mix(M,18),'var(--dim)')+two(xs[i],vw,m,i?(nar?'ptr 5':'pointer 5'):(nar?'ptr 2':'at pointer 2'),v,1)+line(xs[i]+vw/2-11,m+9,xs[i]+vw/2+11,m+9,M,1.5)});
      if(!after)ar(xs[1]+vw,xs[2]);b+=rect(xs[2],y0+10,vw,rh,mix(B,24),B)+two(xs[2],vw,m,nar?'ptr 6':'pointer 6','10');
      if(after){const xe=xs[2]+vw/2,yb=y0+10+rh+2;b+='<path d="M'+r1(in0+pw/2)+' '+yb+' V'+(yb+16)+' H'+r1(xe)+' V'+(yb+9)+'" fill="none" stroke="'+B+'" stroke-width="2"/><path d="M'+r1(xe)+' '+yb+' l-5 9 h10 Z" fill="'+B+'"/>'}};
    row(0,'steps 1 to 3: one entry leads to all versions',0);row(96,'step 4: cleared, and pointer 2 leads on',1);
    return DBW.svg(W,190,b,'The index entry for user 2 names line pointer 2. From there the chain leads from the 90 to the 40 at pointer 5 and the 10 at pointer 6, all on one page. After the page has cleared itself, pointer 2 leads on to pointer 6, the 90 is removed and pointer 5 is freed. The index entry is the same.')});
  fig('rv-newfig',W=>{const nar=W<400,ew=nar?96:150,px=ew+34,pw=W-px-1,h=56;let b='';
    const ent=(y,p,l,on)=>{const m=y+h/2;b+=rect(1,y+6,ew,h-12,mix(O,on?34:18),O,{sw:on?2:1})+T(1+ew/2,m-3,on?'user 2 (new)':'user 2',{a:'middle',fs:12,fill:M})+T(1+ew/2,m+14,nar?'page '+p+', ptr '+l:'page '+p+', pointer '+l,{a:'middle',fs:nar?12:13,w:700})+line(1+ew,m,px-6,m,B,2)+'<path d="M'+px+' '+m+' l-8 -5 v10 Z" fill="'+B+'"/>'};
    const pg=(y,p,t,on)=>{b+=rect(px,y,pw,h,on?mix(B,24):mix(M,18),on?B:'var(--dim)',{rx:8})+T(px+12,y+h/2-3,'page '+p,{fs:12,fill:M})+T(px+12,y+h/2+14,t,{fs:13,w:700})};
    b+=T(1,13,'before: one entry',{fs:13,w:700});ent(24,0,2);pg(24,0,nar?'226 versions, full':'226 versions, no room left');
    b+=T(1,113,'after: two entries',{fs:13,w:700});ent(124,0,2);pg(124,0,nar?'226 versions, full':'226 versions, no room left');ent(208,1,1,1);pg(208,1,'pointer 1: the new version',1);
    const xa=W-34;b+=line(xa,124+h,xa,200,'var(--ink)',1.6,1)+'<path d="M'+xa+' 208 l-5 -9 h10 Z" fill="var(--ink)"/>'+T(xa-10,199,nar?'only a writer':'followed only by a writer',{a:'end',fs:12});
    return DBW.svg(W,268,b,'Before: the index has one entry for user 2, page 0, line pointer 2, and page 0 is full with 226 versions. After: the next version lies on page 1 at line pointer 1, and the index has a second entry for it. The last version on page 0 also says where the next one is, but only a writer follows that note.')});

  // ---- the border on a number line: a snapshot, and an open writer
  fig('rv-border-fig',W=>{const nar=W<400,x=[W*.16,W*.47,W*.67,W*.88],lab=[850,900,901,902];let b='';
    const row=(y,t,sub,writer)=>{const m=y+92;b+=T(1,y+13,t,{fs:13.5,w:700})+T(1,y+31,sub,{fs:12.5,fill:M});b+=rect(x[1],y+46,W-x[1]-1,78,mix(X,9),'none',{rx:0});b+=line(1,m,W-9,m,'var(--ink)',1.5)+'<path d="M'+(W-1)+' '+m+' l-9 -4 v8 Z" fill="var(--ink)"/>'+line(x[1],y+42,x[1],y+126,X,2.5)+T(x[1]+6,y+59,'border',{fs:12,w:700,fill:X});
      lab.forEach((l,i)=>{if(i===1){b+=T(x[1]-6,m+20,l,{a:'end',fs:12.5,w:700})+(writer?rect(x[1]-6,m-6,12,12,X,'none',{rx:2}):'');return}b+='<circle cx="'+r1(x[i])+'" cy="'+m+'" r="6" fill="'+(i?O:G)+'"/>'+T(x[i],m+20,l,{a:'middle',fs:12.5,w:700})+T(x[i],m-13,i?'stays':'goes',{a:'middle',fs:12.5,w:700,fill:i?'var(--ink)':G})});b+=T(x[0]+(x[1]-x[0])/2,m+5,'//',{a:'middle',fs:13,fill:M})};
    row(0,'With a snapshot',nar?'900: first number not given out':'taken when 900 was the first number not yet given out',0);row(146,'With an open writer','900 has written and is still open (square)',1);b+=T(1,292,'Dot: a version, at the number that ended it.',{fs:12.5,fill:M});return DBW.svg(W,300,b,'Two number lines. In both the border stands at 900. The version that 850 ended goes, the versions that 901 and 902 ended stay. Above because of a snapshot taken when 900 was the first number not yet given out, below because writer 900 is still open.')});

  // ---- the size of the table against the updates
  fig('rv-grow',W=>{const x0=34,xr=W-10,y0=222,yt=24,x=u=>x0+(xr-x0)*u/40000,y=v=>y0-(y0-yt)*v/100;let b=T(1,13,'pages of the table',{fs:12,fill:M});
    [0,25,50,75,100].forEach(v=>{b+=line(x0,y(v),xr,y(v),L)+T(x0-6,y(v)+4,v,{a:'end',fs:11.5,fill:M})});[0,10000,20000,30000,40000].forEach(u=>{b+=T(x(u),y0+17,W<400?u/1000+(u?'k':''):nf(u),{a:u===40000?'end':'middle',fs:11.5,fill:M})});b+=T((x0+xr)/2,y0+35,'updates of one row'+(W<400?' (k = thousand)':''),{a:'middle',fs:12,fill:M});
    b+=line(x(20000),yt,x(20000),y0,'var(--ink)',1.2,1)+T(x(20000)+7,y(62),'here the old',{fs:12})+T(x(20000)+7,y(62)+15,'transaction finishes',{fs:12});
    const ln=(P,c)=>'<polyline fill="none" stroke="'+c+'" stroke-width="3" points="'+P.map(q=>r1(x(q[0]))+','+r1(y(q[1]))).join(' ')+'"/>';b+=ln(D.grow.held,O)+ln(D.grow.nobody,B)+T(xr,y(89)-8,W<400?'89 pages':'one old snapshot: 89 pages',{a:'end',fs:12.5,w:700})+T(xr,y(1)-9,'nothing held: 1 page',{a:'end',fs:12.5,w:700});
    return DBW.svg(W,y0+42,b,'With one old snapshot the table grows to 89 pages in 20,000 updates and stays there after the transaction has ended; with nothing held it stays at 1 page')});
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
