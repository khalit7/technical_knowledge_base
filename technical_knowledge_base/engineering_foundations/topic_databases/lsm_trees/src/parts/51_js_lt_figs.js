// The figures of lesson 8, 2D, from 50_js_lt_data.js (LTD, measured) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.LTD)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.LTD,B='var(--c1)',O='var(--c2)',M='var(--mute)',S='var(--soft)',L='var(--line)',G='var(--good)',X='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('lt-strip').innerHTML=DBW.strip({lesson:8});$('lt-place').textContent=DBW.place(8);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"/>';
  const fig=(id,f)=>{const el=$(id);if(!el)return;const g=()=>{el.innerHTML=f(RD.width(el))};g();RD.onRender(g);RD.onResize(g)};

  // ---- the lesson's drawing. s: {mem:[[id, value, mark]], log:[...], rows:[{t:name, e:[...], n:slots, st:'ask'|'hit'|'no'|'gone'}], say, ok, noMem}
  // marks: 'new' (just arrived), 'cmp' (compared now), 'old' (dropped), 'done' (already copied), 'hit' (found), 'del' (a tombstone)
  function scene(W,s){const p=8,lab=W<400?46:56,h=30,gap=6;let b='',y=0;
    const slots=(y,e,n,col,st)=>{const x0=p+lab,w=(W-p-x0-(n-1)*gap)/n;let q='';for(let i=0;i<n;i++){const x=x0+i*(w+gap),v=e[i];if(!v){q+=rect(x,y,w,h,'none','var(--dim)',{d:1});continue}
        const m=v[2],del=v[1]===null,c=del?X:m==='hit'?G:m==='cmp'||m==='new'?O:col,dim=m==='old'||m==='done'||st==='gone',t=del?v[0]+(n>3&&W<400?' ✕':': deleted'):v[0]+': '+v[1];
        q+=rect(x,y,w,h,dim?S:mix(c,m==='hit'||m==='cmp'||m==='new'?38:del?26:18),dim?'var(--dim)':c,{sw:m==='hit'||m==='cmp'||m==='new'?2.4:1.1,c:m==='new'||m==='cmp'||m==='hit'?'rd-new':''})+T(x+w/2,y+20,t,{a:'middle',fs:n>3?(W<400?11:12.5):W<400?12:13.5,w:600,fill:dim?M:I});
        if(m==='old')q+=line(x+w*.16,y+h/2,x+w*.84,y+h/2,X,2)}return q};
    const row=(y,t,e,n,col,st)=>{const c=st==='ask'||st==='no'?O:st==='hit'?G:null;return (c?rect(3,y-4,W-6,h+8,mix(c,12),st==='no'?'none':c,{rx:7,sw:1.6}):'')+T(p+1,y+20,t,{fs:W<400?12:13,w:600})+slots(y,e,n,col,st)};
    if(!s.noMem){b+=rect(.5,.5,W-1,72,mix(O,5),L,{rx:10})+T(p+1,17,'Memory: the memtable',{fs:12.5,w:700})+row(28,s.mt||'sorted',s.mem||[],3,O,s.ms);y=82}
    const n=s.rows.length,dh=(s.noMem?26:26+h+20)+n*(h+12)+2;b+=rect(.5,y+.5,W-1,dh,mix(B,4),L,{rx:10})+T(p+1,y+17,'The disk',{fs:12.5,w:700});let q=y+28;
    if(!s.noMem){b+=row(q,'log',s.log||[],3,B);q+=h+20;b+=line(p,q-10,W-p,q-10,L)}
    s.rows.forEach(r=>{b+=r.t?row(q,r.t,r.e,r.n||3,B,r.st):'';q+=h+12});
    const H=y+dh+36;b+=rect(.5,H-29,W-1,26,mix(s.ok?G:M,16),s.ok?G:L,{rx:7,c:'rd-new'})+T(W/2,H-12,s.say,{a:'middle',fs:W<400?11.5:13,w:600});
    return DBW.svg(W,H,b,(s.noMem?'Sorted files on the disk. ':'Memory with the memtable above; the disk with the log and the files below. ')+s.say)}
  const f=(t,e,st,n)=>({t,e,st,n}),no={t:'',e:[]},F1=[[17,18],[52,6],[80,5]],F2=[[17,20],[35,12],[64,14]],F3=[[52,9],[64,15],[91,4]],mk=(a,...m)=>a.map((x,i)=>[x[0],x[1],m[i]||'']);
  const e3=[f('file 1',[])];
  const A=[{rows:e3,say:'nothing has arrived yet'},{mem:[[52,6,'new']],log:[[52,6,'new']],rows:e3,say:'52: into the log, then into memory'},{mem:[[17,18,'new'],[52,6]],log:[[52,6],[17,18,'new']],rows:e3,say:'17: last in the log, first in memory'}];
  const Bs=[{mem:[[17,18],[52,6],[80,5,'new']],log:[[52,6],[17,18],[80,5,'new']],rows:[no,no,f('file 1',[])],say:'the memtable is full'},
    {rows:[no,no,f('file 1',mk(F1,'new','new','new'))],say:'written as file 1, in the order of the ids'},
    {rows:[no,f('file 2',mk(F2,'new','new','new')),f('file 1',F1)],say:'17 now stands in two files: 20 and 18'},
    {rows:[f('file 3',mk(F3,'new','new','new')),f('file 2',F2),f('file 1',F1)],say:'three files, nine entries, six ids'}];
  const R=(a,b,c)=>[f('file 3',F3,a),f('file 2',b==='hit'?mk(F2,'hit'):F2,b),f('file 1',F1,c)];
  const Cs=[{ms:'ask',rows:R(),say:'get 17: not in memory'},{ms:'no',rows:R('ask'),say:'get 17: not in file 3'},{ms:'no',rows:R('no','hit'),ok:1,say:'get 17: 20 tokens. File 1 is not asked'},{ms:'no',rows:R('no','no','ask'),say:'get 58: asked everywhere, not there'}];
  const m=(a,b,c,n,say,ok)=>({noMem:1,rows:[f('file 3',a),f('file 2',b),f('file 1',c),f('file 4',n,null,6)],say,ok});
  const Ds=[m(mk(F3,'cmp'),mk(F2,'cmp'),mk(F1,'old'),[[17,20,'new']],'52, 17, 17: the smallest is 17, the newer wins'),
    m(mk(F3,'cmp'),mk(F2,'done','cmp'),mk(F1,'old','cmp'),[[17,20],[35,12,'new']],'52, 35, 52: the smallest is 35'),
    m(mk(F3,'done','cmp'),mk(F2,'done','done','old'),mk(F1,'old','old','cmp'),[[17,20],[35,12],[52,9,'new'],[64,15,'new']],'52 and 64: the values of file 3 win'),
    m(mk(F3,'done','done','done'),mk(F2,'done','done','old'),mk(F1,'old','old','done'),[[17,20],[35,12],[52,9],[64,15],[80,5,'new'],[91,4,'new']],'nine entries read, six written',1)];
  const N4=[[17,20],[35,12],[52,9],[64,15],[80,5],[91,4]];
  const Es=[{mem:[[35,null]],log:[[35,null]],rows:[no,f('file 4',N4,null,6)],say:'delete 35: one more entry'},{mem:[[35,null]],ms:'hit',log:[[35,null]],rows:[no,f('file 4',N4,null,6)],say:'get 35: deleted. The 12 is not reached',ok:1},
    {rows:[f('file 5',[[35,null]]),f('file 4',N4,null,6)],say:'after a flush: tombstone and value on the disk'},{rows:[no,f('file 4',N4.filter(x=>x[0]!==35),null,6)],say:'after the merge: both are gone',ok:1}];
  const play=(k,L2,label)=>{if(!$('lt-fig-'+k))return;const el=$('lt-dr-'+k),a=RD.anim({card:'lt-fig-'+k,ctl:'lt-ctl-'+k,n:L2.length,draw:i=>{el.innerHTML=scene(RD.width(el),L2[i])},ms:4600,label,list:'lt-sx-'+k});RD.onResize(()=>a.redraw())};
  play('a',A,'Step of the write');play('b',Bs,'Step of the flush');play('c',Cs,'Step of the read');play('d',Ds,'Step of the merge');play('e',Es,'Step of the delete');

  // ---- the puzzle: 916 pages as squares, the log to the same scale
  fig('lt-puz',W=>{const n=40,c=(W-2)/n,q=c-1.4,sq=(i,y)=>{const x=1+(i%n)*c,z=y+Math.floor(i/n)*c;return 'M'+r1(x)+' '+r1(z)+'h'+r1(q)+'v'+r1(q)+'h-'+r1(q)+'z'};let a='',k='';for(let i=0;i<916;i++)a+=sq(i,26);const y=26+23*c+34;for(let i=0;i<4;i++)k+=sq(i,y);
    k+='M'+r1(1+4*c)+' '+r1(y)+'h'+r1(q*.27)+'v'+r1(q)+'h-'+r1(q*.27)+'z';
    return DBW.svg(W,y+c+8,T(1,16,'PostgreSQL: 916 pages changed, 7.5 MB',{fs:13,w:600})+'<path d="'+a+'" fill="'+O+'"/>'+T(1,y-10,'RocksDB: 35 kB of log, 0 old files changed',{fs:13,w:600})+'<path d="'+k+'" fill="'+B+'"/>','916 small squares for the pages PostgreSQL changed; four and a quarter for the log RocksDB wrote')});
  // ---- where the new ids belong
  fig('lt-scf',W=>{let a='';D.places.forEach(p=>{const x=r1(1+p*(W-2));a+='M'+x+' 28v44'});
    return DBW.svg(W,196,T(1,16,'random ids: 907 of 4,796 leaves',{fs:13,w:600})+rect(.5,27.5,W-1,45,C,'var(--dim)',{rx:4})+'<path d="'+a+'" stroke="'+O+'" stroke-width="1" opacity=".55"/>'+T(1,90,'smallest id',{fs:12,fill:M})+T(W-1,90,'largest id',{a:'end',fs:12,fill:M})+T(1,124,'ids in order: a few leaves at the end',{fs:13,w:600})+rect(.5,134.5,W-1,45,C,'var(--dim)',{rx:4})+rect(W-4,135,3,44,O,'none',{rx:0}),'Above: 1,000 lines spread over the whole index. Below: one line at its right end')});
  // ---- the Bloom filter of file 1
  fig('lt-blo',W=>{const c=(W-2)/10,x=i=>1+(i+.5)*c,on={0:1,2:1,7:1,8:1},y=92,h=34;let b='',l='';
    const key=(k,at,yy,t,col)=>rect(at-24,yy,48,28,mix(col,20),col)+T(at,yy+19,k,{a:'middle',fs:14,w:700});
    [[17,8.2,[7,8]],[52,4.6,[2,7]],[80,1,[0,8]]].forEach(([k,p,z])=>{z.forEach(i=>{l+=line(x(p),46,x(i),y,B,1.6)});b+=key(k,x(p),18,0,B)});
    b+=T(1,12,'stored in file 1',{fs:12.5,fill:M});
    for(let i=0;i<10;i++)b+=rect(1+i*c+1,y,c-2,h,on[i]?mix(B,34):C,on[i]?B:'var(--dim)',{rx:4})+T(x(i),y+22,on[i]?'1':'0',{a:'middle',fs:15,w:700})+T(x(i),y+h+15,i,{a:'middle',fs:11.5,fill:M});
    const q=y+h+68;[[48,1.6,[8,2],O],[58,6.6,[8,3],G]].forEach(([k,p,z,col])=>{z.forEach(i=>{l+=line(x(p),q,x(i),y+h+20,col,on[i]?1.6:3)});b+=key(k,x(p),q,0,col)});
    b+=T(x(1.6),q+46,'1 and 1: maybe',{a:'middle',fs:13,w:600})+T(x(1.6),q+63,'false alarm',{a:'middle',fs:12.5,fill:M})+T(x(6.6),q+46,'1 and 0: not here',{a:'middle',fs:13,w:600})+T(x(6.6),q+63,'file not read',{a:'middle',fs:12.5,fill:M});
    return DBW.svg(W,q+72,l+b,'Ten bits; 17 sets bits 7 and 8, 52 sets 2 and 7, 80 sets 0 and 8. Question 48 meets two ones: maybe. Question 58 meets a zero at bit 3: certainly not')});
  // ---- a merge between level 0 and level 1, before and after
  fig('lt-two',W=>{const h=28,g=5,w=(W-2-5*g)/6,x=i=>1+i*(w+g),fs=W<400?11.5:13;let b='';const cell=(i,y,t,o)=>rect(x(i),y,w,h,mix(o?O:B,o?34:18),o?O:B)+T(x(i)+w/2,y+19,t,{a:'middle',fs,w:600}),lab=(y,t,r)=>T(1,y,t,{fs:12.5,w:600})+(r?T(W-1,y,r,{a:'end',fs:12,fill:M}):''),row=(y,l)=>l.map((t,i)=>cell(i,y,t[0],t[1])).join('');
    b+=T(1,13,'Before',{fs:13.5,w:700})+lab(34,'level 0','newer')+row(40,[['21: 7',1],['40: 3',1],['52: 10',1]])+lab(88,'level 1: file a')+T(x(3),88,'file b',{fs:12.5,w:600})+row(94,[['17: 20',1],['35: 12',1],['52: 9',1],['64: 15'],['80: 5'],['91: 4']]);
    const w2=(W-2-7*g)/8,z=i=>1+i*(w2+g),c2=(i,t,o)=>rect(z(i),190,w2,h,mix(o?O:B,o?34:18),o?O:B)+T(z(i)+w2/2,209,t,{a:'middle',fs:W<400?11:12.5,w:600});
    b+=line(1,138,W-1,138,L)+T(1,160,'After',{fs:13.5,w:700})+lab(184,'level 1: new files')+T(z(5),184,'file b',{fs:12.5,w:600})+[['17: 20',1],['21: 7',1],['35: 12',1],['40: 3',1],['52: 10',1],['64: 15'],['80: 5'],['91: 4']].map((t,i)=>c2(i,t[0],t[1])).join('');
    return DBW.svg(W,224,b,'Before: level 0 holds 21, 40 and 52 with 10 tokens; level 1 holds file a with 17, 35, 52 and file b with 64, 80, 91. After: file a and the new file have become 17, 21, 35, 40 and 52 with 10; file b is unchanged')});
  // ---- levels
  fig('lt-lev',W=>{let b='';const h=30,t=(y,s,r)=>T(1,y,s,{fs:13,w:600})+T(W-1,y,r,{a:'end',fs:12,fill:M}),g=(W-2)/3;b+=t(14,'level 0','straight from memory');for(let i=0;i<3;i++)b+=rect(1+i*g+2,22,g-4,h,mix(B,18),B)+T(1+(i+.5)*g,42,'00 to 99',{a:'middle',fs:12.5});
    b+=t(82,'the next level','3 files');[['00 to 33',1],['34 to 66'],['67 to 99']].forEach(([s,o],i)=>{b+=rect(1+i*g+2,90,g-4,h,mix(o?O:B,o?34:18),o?O:B)+T(1+(i+.5)*g,110,s,{a:'middle',fs:12.5})});
    b+=t(150,'the level below','30 files, ten times as much');const c=(W-2)/30;for(let i=0;i<30;i++)b+=rect(1+i*c+1,158,c-2,h,mix(i<10?O:B,i<10?34:18),i<10?O:B,{rx:2});
    return DBW.svg(W,192,b,'Level 0: three files that may each hold any id. Next level: three files that share out the ids. Below: thirty files; ten of them hold the ids of the first file above')});
  // ---- the bill
  fig('lt-bil',W=>{const n=['random ids, 32 MB of memory','random ids, 128 MB of memory','ids in the order of time, 32 MB'],w=W-58;let b='';D.bill.forEach((r,i)=>{const y=i*84;b+=T(1,y+14,n[i],{fs:13,w:600});r.forEach((v,k)=>{const z=v/D.bill[0][0]*w,q=z>w/2,t=v>2000?'about '+(Math.round(v/10)*10).toLocaleString('en-US'):v,c=k?B:O;b+=rect(1,y+22+k*25,z,21,mix(c,62),c,{rx:3})+T(q?z-8:z+7,y+38+k*25,t,{fs:13,w:600,a:q?'end':'start'})})});
    return DBW.svg(W,3*84-6,b,'Bytes written for each event of 32 bytes, PostgreSQL and RocksDB. '+D.bill.map((r,i)=>n[i]+': '+r[0]+' and '+r[1]).join('; '))});

  // ---- Advanced: the calculator of the filter and the RUM triangle
  if($('lt-bf-b')){const g=()=>{const m=+$('lt-bf-b').value,k=Math.max(1,Math.round(m*Math.LN2)),p=Math.pow(1-Math.exp(-k/m),k);$('lt-bf-bv').textContent=m;$('lt-bf-out').innerHTML=RD.stat('Places per key, k',k,'= round(bits x ln 2)')+RD.stat('False positives',(100*p).toFixed(p<.001?3:2)+'%')+RD.stat('Memory per 1M keys',Math.round(m*125).toLocaleString('en-US')+' kB')};$('lt-bf-b').addEventListener('input',g);g()}
  const el=$('lt-rum-svg');if(el){const g=()=>{const W=RD.width(el),w=Math.min(W,470),H=Math.round(w*.78)+30,ox=(W-w)/2,r=[ox+w/2,26],u=[ox+44,H-28],m=[ox+w-44,H-28],P=[['B-tree',.62,.08,.30],['leveled LSM',.22,.42,.36],['tiered LSM',.12,.70,.18],['BRIN',.10,.18,.72]];
      let b='<path d="M'+r+' L'+u+' L'+m+' Z" fill="'+S+'" stroke="'+L+'"/>'+T(r[0],r[1]-10,'R: reads cheap',{a:'middle',fs:12,w:700})+T(u[0]-36,u[1]+20,'U: updates cheap',{fs:12,w:700})+T(m[0]+36,m[1]+20,'M: space small',{a:'end',fs:12,w:700});
      P.forEach(([n,a,c,d],i)=>{const x=a*r[0]+c*u[0]+d*m[0],y=a*r[1]+c*u[1]+d*m[1];b+='<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="5" fill="'+(i===1||i===2?O:B)+'"/>'+T(x+9,y+4,n,{fs:12,w:600})});el.innerHTML=DBW.svg(W,H,b,'The RUM triangle: a B-tree near cheap reads, tiered LSM near cheap updates, BRIN near small space')};
    ((window.TAB_RENDER=window.TAB_RENDER||{})['t-adv']=window.TAB_RENDER['t-adv']||[]).push(g);g();addEventListener('resize',()=>{if(el.offsetParent)g()})}
})();
