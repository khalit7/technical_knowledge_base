// The figures of lesson 18, 2D: the course's shared drawings (OSW) and 40_js_lb_data.js (LBD: the 32 recorded runs).
(function(){
  if(!window.OSW||!window.RD||!window.LBD)return;const $=id=>document.getElementById(id),T=OSW.text,D=LBD,P='var(--c1)',W0='var(--c5)',W1='var(--c6)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('cn-strip').innerHTML=OSW.strip({lesson:18});$('cn-place').textContent=OSW.place(18);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const cross=(x,y,s)=>line(x-s,y-s,x+s,y+s,R,3.4)+line(x-s,y+s,x+s,y-s,R,3.4);
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};if(el)stat.push(d);return d};
  const box=(x,y,w,h,c,a,b,o)=>{o=o||{};return rect(x,y,w,h,mix(c,o.lit?34:14),c,{sw:o.lit?2.4:1.3,d:o.d})+T(x+w/2,y+(b?h/2-3:h/2+5),a,{a:'middle',w:700,fs:o.fs||13})+(b?T(x+w/2,y+h/2+14,b,{a:'middle',fs:12,fill:M}):'')};

  // ---- chips: which of the ten attempts are stopped behind these walls (recorded)
  const N=D.names;
  document.querySelectorAll('.lb-chips').forEach(e=>{const w=e.dataset.w.split(','),r=D.runs[w.join('+')],p=D.runs[w.slice(0,-1).join('+')],k=r.filter(x=>x[0]!=='0').length;
    e.innerHTML='<i>'+k+' of the 10 attempts stopped or capped (bold: new); dashed: still works</i>'+N.map((n,i)=>'<span class="'+(r[i][0]==='0'?'st':p[i][0]==='0'?'now':'')+'">'+n+(r[i][0]==='1'?': capped':'')+'</span>').join('')});

  // ---- hero
  fig('lb-hero',W=>{const S=['your file is root\'s now','1,000 MB of memory','200 processes','4 CPUs','the key in .env','your data','200 MB of disk','the internet','rare system call','time without end'],x=W*.42,w=W-x-1,rh=33;let b=rect(1,2,W*.27,10*rh-6,mix(P,14),P,{sw:1.8})+T(1+W*.135,5*rh-14,W<430?'program':'generated.py',{a:'middle',w:700,fs:W<430?12:13})+T(1+W*.135,5*rh+4,W<430?'in a box':'in a container',{a:'middle',fill:M,fs:12});
    S.forEach((s,i)=>{const y=2+i*rh,no=i===8;b+=(no?line(W*.27+3,y+13,x-26,y+13,M,2,1)+cross(x-14,y+13,6):arr(W*.27+3,y+13,x-3,y+13,R,2.6))+rect(x,y,w,27,no?C:mix(R,14),no?M:R,{d:no})+T(x+9,y+18,s,{fs:W<380?12:13,w:no?400:600})});
    return svg(W,10*rh+2,b,'The program reaches your file, 1,000 MB of memory, 200 processes, 4 CPUs, the key, your data, the disk and the internet, and runs without end; only the rare system call is refused')});

  // ---- three answers
  fig('lb-three',W=>{const Q=[['a view hides',K,'read .env','"No such file"'],['a limit caps',G,'more memory','no more than 200 MiB'],['a filter refuses',R,'give the file to root','"Operation not permitted"']],w=(W-1)*.40,x2=W*.56,w2=W-x2-1;let b='';
    Q.forEach(([t,c,q,a],i)=>{const y=4+i*92;b+=T(1,y+12,t,{w:700,fs:14})+box(1,y+22,w,46,P,q.length>14&&W<430?'give to root':q,'',{fs:W<430?12:13});
      if(i===0)b+=arr(w+5,y+45,x2-4,y+45,M)+rect(x2,y+22,w2,46,C,M,{d:1})+T(x2+w2/2,y+41,'nothing there',{a:'middle',fill:M});
      if(i===1)b+=arr(w+5,y+45,x2-4,y+45,G)+rect(x2,y+22,w2,46,C,G)+rect(x2+3,y+25,w2*.7,40,mix(G,34))+line(x2+w2*.7+4,y+16,x2+w2*.7+4,y+74,I,3)+T(x2+8,y+41,'200 MiB',{w:600});
      if(i===2)b+=line(w+5,y+45,x2-22,y+45,M,2,1)+cross(x2-11,y+45,7)+rect(x2,y+22,w2,46,C,L)+T(x2+w2/2,y+41,'the file',{a:'middle'});
      b+=T(x2+(i===1?8:w2/2),y+59,W<430?['"No such file"','no more','"not permitted"'][i]:a==='"Operation not permitted"'&&w2<190?'"not permitted"':i===1?'no more':a,{a:i===1?'start':'middle',w:700,fs:12})});
    return svg(W,274,b,'Read .env: nothing there, No such file. More memory: 200 MiB and no more. Give the file to root: Operation not permitted')});

  // ---- capabilities
  fig('lb-caps',W=>{const on=[0,1,3,4,5,6,7,8,10,13,18,27,29,31],n=W>520?14:7,g=5,s=Math.min(44,(W-2-(n-1)*g)/n),name={0:'chown',1:'files',21:'admin'};let b='';
    for(let i=0;i<41;i++){const x=1+(i%n)*(s+g),y=2+Math.floor(i/n)*(s+g),o=on.includes(i),h=name[i];b+=rect(x,y,s,s,o?mix(P,h?60:34):C,h&&!o?R:o?P:L,{sw:h?2.6:1.2,rx:5})+(h?T(x+s/2,y+s/2+4,h,{a:'middle',w:700,fs:11}):'')}
    const y=2+Math.ceil(41/n)*(s+g)+16;b+=T(1,y,'chown: CAP_CHOWN, give files away',{fs:12.5})+T(1,y+19,'files: CAP_DAC_OVERRIDE, ignore rights',{fs:12.5})+T(1,y+38,'admin: CAP_SYS_ADMIN, mount and more',{fs:12.5})+T(1,y+57,'(admin is not given)',{fs:12.5,fill:M});
    return svg(W,y+64,b,'41 squares, 14 of them filled. Among the filled: CAP_CHOWN and CAP_DAC_OVERRIDE. Not filled: CAP_SYS_ADMIN')});

  // ---- stepper A: a group by hand
  const dA=i=>{const el=$('lb-dr-a'),W=RD.width(el),lim=i>=1,inn=i>=2;let b=rect(1,2,W-2,298,mix(K,6),K,{sw:1.8})+T(12,24,'/sys/fs/cgroup/box',{w:700,fs:14,mono:1});
    b+=inn?box(12,36,W*.27,34,W1,'the shell','',{lit:i===2})+box(20+W*.27,36,W*.33,34,P,'greedy.py','',{lit:i===2}):T(12,58,i?'nobody in it yet':'47 files, nobody in it',{fill:M});
    const Q=[['memory',3,[200,1000],i===3?'wants 1,000 MB':'','200 MiB','killed'],['processes',4,[],i===4?'48 sleep + 2':'','50','the next one: refused'],['CPU time',5,[],i===5?'4 loops':'','1 CPU','slowed, not ended']];
    Q.forEach(([n,st,_,u,l,e],j)=>{const y=88+j*70,x=12,w=W-26,full=w*.62,act=i===st;b+=T(x,y+10,n,{w:700,fs:13,fill:lim?I:M})+(lim?T(x+w,y+10,'limit '+l,{a:'end',fs:12.5}):T(x+w,y+10,'no limit',{a:'end',fill:M,fs:12.5}));
      b+=rect(x,y+17,w,24,C,L)+(inn?rect(x+1,y+18,act?full:j===1?14:9,22,mix(act?R:P,act?40:44)):'')+(lim?line(x+full+2,y+12,x+full+2,y+46,I,3):'')+(act?T(x+8,y+34,u,{w:600,fs:12.5})+(j===2?'':cross(x+full+14,y+29,6))+T(x,y+57,e,{w:700,fs:13,fill:R}):'')});
    el.innerHTML=svg(W,304,b,['An empty group with 47 files and no limits','Limits: 200 MiB, 50 processes, 1 CPU; nobody in it','The shell moves in, greedy.py is born in it','1,000 MB wanted, limit 200 MiB: killed','50 processes: the next one is refused','4 loops share 1 CPU: slowed'][i])};
  const aA=RD.anim({card:'lb-fig-a',ctl:'lb-ctl-a',n:6,draw:dA,ms:4400,label:'Step of the group',list:'lb-sx-a'});

  // ---- tree
  fig('lb-tree',W=>{const w=W-2;let b=rect(1,2,w,232,C,L)+T(11,22,'all processes: no limit',{fill:M,fs:13})+rect(13,34,w-24,188,mix(K,8),R,{sw:2.4})+T(24,55,'job',{w:700,fs:14})+T(w-20,55,'memory.max 200 MiB',{a:'end',w:700,fs:12.5})+rect(26,68,w-50,108,mix(K,16),K)+T(37,89,'a',{w:700,fs:14})+T(w-33,89,'memory.max max',{a:'end',fs:12.5})+box(38,102,w-74,60,P,'a process wants 1,000 MB','killed');
    b+=T(24,206,'job is full: here the limit was reached',{w:700,fs:W<380?11.5:12.5,fill:R});return svg(W,238,b,'The process is in group a without a limit; a lies in job with 200 MiB; the limit of job is reached and the process is killed')});

  // ---- files
  fig('lb-filefig',W=>{const w=W/2-8;let b='';[['-v "$PWD":/work',R,[['generated.py',0],['results.csv',0],['.env, the key',1]],'can read and write','own files: writable'],['-v box:/work:ro',G,[['generated.py',0],['results.csv',0]],'can only read','/tmp: 50 MiB']].forEach(([t,c,f,s,o],i)=>{const x=i?W-w-1:1;b+=rect(x,2,w,236,mix(c,6),c,{sw:1.8,d:!i})+T(x+w/2,24,W<430?(i?'only box, ro':'whole folder'):t,{a:'middle',w:700,fs:12.5});
      f.forEach(([n,k],j)=>{b+=rect(x+8,38+j*38,w-16,31,k?mix(R,26):C,k?R:M,{sw:k?2.2:1})+T(x+w/2,38+j*38+20,n,{a:'middle',w:k?700:500,fs:12.5})});if(i)b+=rect(x+8,114,w-16,31,'none',M,{d:1})+T(x+w/2,134,'nothing else',{a:'middle',fill:M});
      b+=T(x+w/2,168,s,{a:'middle',w:700,fs:12.5,fill:c})+rect(x+8,184,w-16,40,mix(W1,14),W1)+T(x+w/2,209,o,{a:'middle',fs:W<430?11.5:12.5})});
    return svg(W,242,b,'Left: generated.py, results.csv and the key, all writable. Right: generated.py and results.csv, read only, and a small /tmp')});

  // ---- network
  fig('lb-netfig',W=>{const w=W/2-8;let b='';[0,1].forEach(i=>{const x=i?W-w-1:1,c=i?G:R,m=x+w/2;b+=T(m,16,i?'--network none':'default',{a:'middle',w:700,fs:13})+rect(x,26,w,118,mix(c,6),c,{sw:1.8,d:1})+box(x+10,36,w-20,38,P,'program','')+box(x+10,90,(w-28)/2,38,M,'lo','');if(!i)b+=box(x+18+(w-28)/2,90,(w-28)/2,38,W1,'eth0','')+arr(x+18+(w-28)*.75,130,m+w*.24,186,R,3);
      if(!i)b+=box(x,190,w,46,R,W<430?'internet':'the internet,',W<430?'your servers':'your other servers');else b+=rect(x,190,w,46,'none',M,{d:1})+T(m,217,'no way there',{a:'middle',fill:M,w:600})});
    return svg(W,240,b,'By default the container has lo and eth0, which leads to the internet and other servers. With network none it has only lo')});

  // ---- stepper B: the filter
  const dB=i=>{const el=$('lb-dr-b'),W=RD.width(el),no=i<3,call=no?'mkdir, number 83':'getpid, number 39',m=W/2;let b=box(1,2,W-2,44,P,'the program',W<360?'':'and its children',{lit:i===0})+T(m+12,74,call,{w:700,fs:13})+arr(m,48,m,92,P,3);
    b+=rect(1,96,W-2,86,mix(i>0?K:M,i===1?26:10),i>0?K:M,{sw:i===1?2.6:1.5})+T(12,117,'the filter',{w:700,fs:14})+T(12,138,'83 mkdir: error 1',{fs:13,mono:1,w:i===1||i===2?700:400})+T(12,156,'258 mkdirat: error 1',{fs:13,mono:1})+T(12,174,'all others: go on',{fs:13,mono:1,w:i===3?700:400});
    b+=rect(1,222,W-2,72,mix(i===3?G:M,i===3?20:6),i===3?G:M,{d:i!==3,sw:i===3?2.4:1.2})+T(m,246,'the kernel\'s code for '+(no?'mkdir':'getpid'),{a:'middle',w:700,fs:13})+T(m,270,i===3?'runs':i===2?'has not run':'waits behind the filter',{a:'middle',fill:i===3?I:M,fs:13});
    if(i===2)b+=cross(m,203,8)+arr(W-22,94,W-22,50,R,3)+T(W-32,74,W<380?'error 1':'"Operation not permitted"',{a:'end',w:700,fill:R,fs:12.5,halo:true});if(i===3)b+=arr(m,184,m,219,G,3);
    if(i===2)b=b.replace('>'+call+'<','><');el.innerHTML=svg(W,298,b,['The program asks for mkdir, number 83','The filter looks at the number','83 is on the list: error 1, the code of mkdir has not run','getpid, number 39, is not on the list: its code runs'][i])};
  const aB=RD.anim({card:'lb-fig-b',ctl:'lb-ctl-b',n:4,draw:dB,ms:4400,label:'Step of the call',list:'lb-sx-b'});

  // ---- timeout
  fig('lb-timefig',W=>{const w=W/2-8;let b='';[0,1].forEach(i=>{const x=i?W-w-1:1,m=x+w/2;b+=T(m,16,i?'timeout inside':'timeout around',{a:'middle',w:700,fs:13});
      if(!i)b+=box(x,26,w,38,K,'timeout','')+arr(m,66,m,84,K)+box(x,86,w,38,M,'docker run','',{d:1})+cross(x+w-14,105,7)+T(m,148,'only a message',{a:'middle',fill:M})+rect(x,160,w,96,mix(R,8),R,{d:1,sw:1.8})+T(m,180,'the container',{a:'middle',fill:M})+box(x+10,192,w-20,50,R,'the loop','still running',{lit:1});
      else b+=box(x,26,w,38,M,'docker run','')+T(m,86,'only a message',{a:'middle',fill:M})+rect(x,98,w,158,mix(G,8),G,{d:1,sw:1.8})+T(m,118,'the container',{a:'middle',fill:M})+box(x+10,128,w-20,40,K,W<430?'1: timeout':'number 1: timeout','')+arr(m,170,m,190,K)+box(x+10,192,w-20,50,M,'the loop','ended',{d:1})+cross(x+w-24,217,7)});
    return svg(W,260,b,'Around: timeout ends docker run, the loop in the container goes on. Inside: timeout is number 1 and ends the loop')});

  // ---- what is left
  fig('lb-leftfig',W=>{const w=(W-18)/3;let b='';const f=W<430?11:12;[['container',0],['gVisor',1],[W<430?'small VM':'small machine',2]].forEach(([n,k],i)=>{const x=1+i*(w+8),m=x+w/2;b+=T(m,16,n,{a:'middle',w:700,fs:13})+box(x,26,w,46,P,'program','',{fs:f+.5});
      if(k)b+=arr(m,74,m,92,M)+box(x,94,w,56,W1,k===1?'gVisor':'own Linux',k===1?'a program':'kernel',{fs:f+.5})+arr(m,152,m,186,M,k===1?1.6:1.6);else b+=arr(m,74,m,186,M,5);
      const y=k?165:180;b+=line(x,k?168:178,x+w,k?168:178,R,3.4)});
    b+=box(1,190,W-2,48,K,'the kernel of your PC','')+T(1,262,'wide arrow: about 300 kinds of calls; thin: few',{fs:W<380?11:12.5,fill:M});
    return svg(W,268,b,'Container: the program talks to the kernel of the PC directly. gVisor: to a program that stands between. Small machine: to a Linux kernel of its own')});

  // ---- live: 32 recorded runs
  (function(){const Q=[['user','not root'],['limits','limits'],['files','box, read only'],['network','no network'],['time','time limit']],on={user:1,limits:1,files:1,network:1,time:1};
    $('lb-walls-ctl').innerHTML='<div class="lb-tg">'+Q.map(([k,t])=>'<button data-k="'+k+'" class="on" aria-pressed="true">'+t+'</button>').join('')+'</div>';
    const S={'Operation not permitted':'not permitted','Read-only file system':'read-only','the process was ended by signal 9':'killed','Resource temporarily unavailable':'refused, error 11','No such file or directory':'no such file','Temporary failure in name resolution':'no name found'};
    const d=fig('lb-live',W=>{const r=D.runs[Q.filter(q=>on[q[0]]).map(q=>q[0]).join('+')],k=r.filter(x=>x[0]==='0').length;let b='';
      N.forEach((n,i)=>{const v=r[i],c=v[0]==='0'?R:G,s=i===9?(v[0]==='0'?'still running':'ended, code 124'):v[0]==='0'?(i===3?'worked, '+v.slice(1)+' CPUs':'worked'):v[0]==='1'?'capped, 1.0 CPUs':S[v.slice(1)];b+=rect(1,2+i*32,W-2,27,mix(c,v[0]==='0'?24:8),c,{d:v[0]==='0',sw:v[0]==='0'?1.8:1.2})+T(10,20+i*32,n,{fs:W<360?12:13,w:600})+T(W-10,20+i*32,s,{a:'end',fs:W<360?12:13,w:v[0]==='0'?700:400})});
      b+=T(2,342,k?k+' of 10 work again':'all 10 stopped or capped',{w:700,fs:14});return svg(W,350,b,N.map((n,i)=>n+': '+(r[i][0]==='0'?'works':'stopped or capped')).join('; '))});
    $('lb-walls-ctl').addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;const k=q.dataset.k;on[k]=!on[k];q.classList.toggle('on',!!on[k]);q.setAttribute('aria-pressed',!!on[k]);d()})})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
