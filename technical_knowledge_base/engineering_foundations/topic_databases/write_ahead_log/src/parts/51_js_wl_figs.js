// The figures of lesson 7, 2D, from 50_js_wl_data.js (WLD, measured) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.WLD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.WLD,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',G='var(--good)',X='var(--bad)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('wl-strip').innerHTML=DBW.strip({lesson:7});$('wl-place').textContent=DBW.place(7);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arrow=(x,y1,y2,c)=>{const s=y2>y1?1:-1;return '<g class="rd-new">'+line(x,y1,x,y2-6*s,c,2.5)+'<path d="M'+(x-6)+' '+(y2-8*s)+' L'+(x+6)+' '+(y2-8*s)+' L'+x+' '+y2+' Z" fill="'+c+'"/></g>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const neg=n=>String(n).replace('-','−');

  // ---- the lesson's drawing: memory above, disk below. s: {dead, mem:[1 = changed], mpos, dsk:[1 = new], dpos, ml: records in the memory's log, dl: records in the log on the disk, lit: page, rec: record, up: page read, down: 'log', say, ans}
  const N=['charges','its index','credits'],OLD=['replies 2, 5','keys 2, 5','Karim: 90'],NEW=['replies 2, 5, 8','keys 2, 5, 8','Karim: 58'],R=['INSERT','index','UPDATE','COMMIT'],END=D.records.map(r=>r[1]);
  function scene(W,s){const g=8,p=8,bw=(W-2*p-2*g)/3,bh=62,fs=W<400?11.5:12.5;let b='';const zone=(y,h,t,dead)=>rect(.5,y+.5,W-1,h,dead?S:mix('var(--c1)',4),L,{rx:10,d:dead})+T(p+2,y+17,t,{fs:12.5,w:700});
    const box=(i,y,nw,pos,dirty,lit,skip)=>{const x=p+i*(bw+g),f=dirty?mix(O,26):nw?mix(B,20):C,st=lit?(skip?M:O):dirty?O:nw?B:'var(--dim)';return rect(x,y,bw,bh,f,st,{sw:lit?2.5:1.2})+T(x+bw/2,y+16,N[i],{a:'middle',fs,w:600})+T(x+bw/2,y+33,(nw?NEW:OLD)[i],{a:'middle',fs})+T(x+bw/2,y+51,(W<400?'at ':'position ')+neg(pos),{a:'middle',fs:11.5,fill:M})};
    const strip=(y,n,c,lit,t)=>{const x0=p,w=W-2*p,k=w/END[3];let q=T(p+2,y-6,t,{fs:12,fill:M})+rect(x0,y,w,26,C,L,{d:1});for(let i=0;i<n;i++){const a=x0+D.records[i][0]*k,e=x0+END[i]*k;q+=rect(a+1,y+1,e-a-2,24,lit===i?mix(c,45):mix(c,24),lit===i?(c===O?O:'var(--ink)'):c,{rx:4,sw:lit===i?2.5:1,c:lit===i?'rd-new':''})+T((a+e)/2,y+17,R[i],{a:'middle',fs:W<400?11:12,w:600})+T(e-(i===3?1:0),y+39,END[i],{a:i===3?'end':'middle',fs:11,fill:M})}return q};
    const mh=166,dy=mh+22,dh=166,H=dy+dh+30;
    b+=zone(0,mh,"The server's memory",s.dead);
    if(s.dead)b+=T(W/2,mh/2+8,'empty: the server was killed',{a:'middle',fs:13,fill:M});
    else{for(let i=0;i<3;i++)if(!s.loaded||s.loaded>i)b+=box(i,26,s.mem[i],s.mpos[i],s.mem[i]&&!s.dsk[i],s.lit===i,s.skip);else b+=rect(p+i*(bw+g),26,bw,bh,'none',L,{d:1})+T(p+i*(bw+g)+bw/2,26+bh/2+4,'not read yet',{a:'middle',fs:11.5,fill:M});
      if(!s.loaded)b+=strip(114,s.ml,O,s.rec,'log, still in memory');}
    b+=zone(dy,dh,'The disk');if(s.up!==undefined)b+=arrow(p+s.up*(bw+g)+bw*[.72,.35,.3][s.up],dy+94,26+bh+4,M);if(s.note)b+=rect(p,106,DBW.textWidth(s.note,12.5)*1.08+14,26,C,L,{rx:6})+T(p+7,123,s.note,{fs:12.5,w:600});b+=strip(dy+44,s.dl,B,s.read,'log file');for(let i=0;i<3;i++)b+=box(i,dy+96,s.dsk[i],s.dpos[i],false,false);
    if(s.down)b+=arrow(W/2,mh-6,dy+22,B);
    if(s.say)b+=rect(.5,dy+dh+6,W-1,24,mix(s.ok?G:M,16),s.ok?G:L,{rx:7,c:'rd-new'})+T(W/2,dy+dh+22,s.say,{a:'middle',fs:W<400?11.5:12.5,w:600});
    return DBW.svg(W,H,b,"The server's memory above and the disk below: three pages and the log in both. "+(s.say||''))}
  const o=D.old,n=D.now,z=[0,0,0],base={mem:z,dsk:z,mpos:o,dpos:o,ml:0,dl:0};
  const A=[{...base,say:'nothing has changed yet'},{...base,mem:[1,1,0],mpos:[n[0],n[1],o[2]],ml:2,rec:1,say:'two pages changed, two records made'},{...base,mem:[1,1,1],mpos:n,ml:3,rec:2,say:'three pages, three records, nothing on the disk'}];
  const Bs=[{...base,mem:[1,1,1],mpos:n,ml:4,rec:3,say:'the program waits for its answer'},{...base,mem:[1,1,1],mpos:n,ml:4,dl:4,down:1,say:'248 bytes to the disk, and wait'},{...base,mem:[1,1,1],mpos:n,ml:4,dl:4,ok:1,say:'the server answers: COMMIT'}];
  const af={...base,dsk:[0,0,1],dpos:D.dead,dl:4,ml:0};
  const Cs=[{...af,dead:1,say:'what the disk holds after the kill'},{...af,mem:[1,0,1],mpos:[n[0],o[1],n[2]],loaded:1,lit:0,up:0,read:0,note:'−488 is smaller than 72: make the change',say:'record 1 of 4'},{...af,mem:[1,1,1],mpos:n,loaded:2,lit:1,up:1,read:1,note:'−424 is smaller than 136: make the change',say:'record 2 of 4'},{...af,mem:[1,1,1],mpos:n,loaded:3,lit:2,skip:1,up:2,read:2,note:'208 is not smaller than 208: skip',say:'record 3 of 4'},{...af,mem:[1,1,1],mpos:n,loaded:3,read:3,note:'COMMIT is in the log: the transaction counts',ok:1,say:'the end of the log: open for users'}];
  const play=(k,L2,label)=>{if(!$('wl-fig-'+k))return;const el=$('wl-dr-'+k),a=RD.anim({card:'wl-fig-'+k,ctl:'wl-ctl-'+k,n:L2.length,draw:i=>{el.innerHTML=scene(RD.width(el),L2[i])},ms:4600,label,list:'wl-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,'Step of the change');play('b',Bs,'Step of the commit');play('c',Cs,'Step of the recovery');

  // ---- the puzzle: 1,000 answers above, nine pages of zeros below
  fig('wl-puz',W=>{const c=Math.min(54,(W-8*6-4)/9),w=9*c+8*6;let b=T(2,16,'The program holds',{fs:12.5,fill:M})+rect(.5,24.5,W-1,46,mix(G,16),G,{rx:9})+T(W/2,53,'1,000 answers: COMMIT',{a:'middle',fs:17,w:700});
    b+=T(2,100,"The table's file holds",{fs:12.5,fill:M});for(let i=0;i<9;i++){const x=1+i*(c+6);b+=rect(x,108,c,c*1.25,S,'var(--dim)',{rx:4});for(let k=0;k<3;k++)b+=T(x+c/2,108+c*1.25*(.32+k*.25),c>40?'0 0 0':'0 0',{a:'middle',fs:11.5,fill:M})}
    return DBW.svg(W,108+c*1.25+30,b+T(1+w/2,108+c*1.25+20,'9 pages, 73,728 bytes, every one of them zero',{a:'middle',fs:12.5}),'1,000 commits were answered; the table file has 9 pages of zeros')});
  // ---- three pages in three files
  fig('wl-three',W=>{const F=[['charges',[[.86,'8, 2, 32']]],['index on charges',[[.62,'8']]],['credits',[[.74,'58']]]],h=34;let b='';F.forEach(([t,m],i)=>{const y=i*78;b+=T(1,y+14,'one page of '+t,{fs:12.5,w:600})+T(W-1,y+14,'8,192 bytes',{a:'end',fs:12,fill:M})+rect(.5,y+22,W-1,h,S,'var(--dim)',{rx:4});
      m.forEach(([p,s])=>{const w=DBW.textWidth(s,12)+12;b+=rect(p*W-w/2,y+24,w,h-4,mix(O,45),O,{rx:3})+T(p*W,y+22+h/2+4,s,{a:'middle',fs:12,w:700})})});return DBW.svg(W,3*78+18,b+T(1,3*78+8,'to write: 24,576 bytes; new: 16 bytes',{fs:12.5,w:600}),'Three pages of 8,192 bytes in three files; only 16 bytes are new')});
  // ---- checkpoints on the way
  fig('wl-ck',W=>{const r=[[0,'no checkpoint on the way'],[3,'3 checkpoints'],[19,'19 checkpoints']];let b='';r.forEach(([k,t],i)=>{const y=i*76,w=W-14,s=w/(k+1);b+=T(1,y+14,t,{fs:12.5,w:600})+T(W-1,y+14,'to read: '+D.replay[i].toFixed(1)+' MB',{a:'end',fs:12.5,w:600,fill:'var(--ink)'})+rect(1,y+22,w,26,S,L,{rx:0})+rect(1+k*s,y+22,s,26,mix(B,55),B,{rx:0});
      for(let j=0;j<=k;j++)b+=line(1+j*s,y+18,1+j*s,y+52,'var(--ink)',j?1.6:2.4);b+=line(w+2,y+25,w+12,y+45,'var(--ink)',3)+line(w+12,y+25,w+2,y+45,'var(--ink)',3)});
    return DBW.svg(W,3*76+12,b+T(1,3*76+2,'start of the work',{fs:12,fill:M})+T(W-1,3*76+2,'killed',{a:'end',fs:12,w:600}),'Three runs with 0, 3 and 19 checkpoints on the way; after the kill only the log since the last checkpoint is read')});
  // ---- a torn page
  fig('wl-torn',W=>{const c=(W-2)/8,h=34;let b='';const pg=(y,t,k)=>{b+=T(1,y+14,t,{fs:12.5,w:600});for(let i=0;i<16;i++){const nw=i<k;b+=rect(1+(i%8)*c,y+22+Math.floor(i/8)*(h+3),c-3,h,nw?mix(B,30):S,nw?B:'var(--dim)',{rx:3})+T(1+(i%8)*c+(c-3)/2,y+22+Math.floor(i/8)*(h+3)+h/2+4,i===0?(nw?'208':'−352'):nw?'new':'old',{a:'middle',fs:i===0?12:11.5,w:i===0?700:400})}};
    pg(0,'in the file, before',0);pg(112,'the power fails after 6 of 16 pieces',6);pg(224,'after recovery, from the copy in the log',16);return DBW.svg(W,330,b,'A page of 16 pieces: all old; then six new and ten old, with the position in the first piece saying 208; then all new after recovery from the full-page image')});
  // ---- group commit
  fig('wl-grp',W=>{const x0=62,w=W-x0-4,f=w/4.4,rows=[['A',0],['B',0],['C',1],['D',1]],y=i=>46+i*40;let b=T(1,20,'flush',{fs:12.5,w:600});
    for(let k=0;k<4;k++)b+=rect(x0+k*f+2,4,f-4,24,mix(B,28),B,{rx:5})+T(x0+k*f+f/2,20,(W>420?'flush ':'')+(k+1),{a:'middle',fs:12,w:600});
    b+='<defs><pattern id="wl-hat" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="'+mix('var(--c5)',14)+'"/><rect width="3" height="7" fill="'+mix('var(--c5)',38)+'"/></pattern></defs>';
    rows.forEach(([n1,g],i)=>{b+=T(1,y(i)+17,'client '+n1,{fs:12.5,w:600});for(let k=g;k<4;k+=2){const st=x0+k*f-(k?f*.72:0),en=x0+(k+1)*f;b+=rect(st+2,y(i),en-st-4,24,'url(#wl-hat)','var(--c5)',{rx:4})+'<circle cx="'+r1(en+2)+'" cy="'+(y(i)+12)+'" r="6" fill="'+G+'"/>'}});
    const yb=y(4)+6;b+='<circle cx="8" cy="'+(yb+4)+'" r="6" fill="'+G+'"/>'+T(20,yb+8,'answered; the client sends its next transaction at once',{fs:12});return DBW.svg(W,yb+18,b,'Clients A and B share flushes 1 and 3, clients C and D share flushes 2 and 4')});
  // ---- the lost end of the log, ten runs
  fig('wl-asy',W=>{const x0=56,w=W-x0-1,z=7000,h=24;let b=T(1,14,'killed after',{fs:12.5,w:600})+T(W-1,14,'the last answer',{a:'end',fs:12.5,w:600});const lx=x0+w*(1-1048576/169/z);
    D.pile.forEach(([n,l],i)=>{const y=24+i*30,k=w*(1-l/z);b+=T(1,y+17,n.toLocaleString('en-GB'),{fs:12.5})+rect(x0,y,k,h,mix(B,40),B,{rx:0})+rect(x0+k,y,w-k,h,mix(M,30),M,{rx:0})+T(w-k<70?x0+k-6:x0+k+(w-k)/2,y+16.5,l.toLocaleString('en-GB')+' lost',{a:w-k<70?'end':'middle',fs:12,w:600})});
    const H=24+300;b+=line(lx,20,lx,H+2,'var(--ink)',1.6,1)+T(lx,H+17,'1 MB of log before the end',{fs:12,fill:M});
    return DBW.svg(W,H+24,b,'Ten runs, killed after 21,000 to 30,000 transactions: '+D.pile.map(r=>r[1]).join(', ')+' lost, always the last ones')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
