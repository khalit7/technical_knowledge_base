// The figures of lesson 21, 2D: the course's shared drawings (OSW) and 40_js_mo_data.js (MOD, recorded runs).
(function(){
  if(!window.OSW||!window.RD||!window.MOD)return;const $=id=>document.getElementById(id),T=OSW.text,D=MOD,P='var(--c1)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',N='var(--c2)',I='var(--ink)',W0='var(--c5)',r1=x=>Math.round(x*10)/10,num=n=>Number(n).toLocaleString('en-US');
  $('mo-strip').innerHTML=OSW.strip({lesson:21});$('mo-place').textContent=OSW.place(21);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.2});
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>stat.push(()=>{const el=$(id);el.innerHTML=f(RD.width(el))}),mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o));
  const foot=(W,y,s,c)=>{const q=para(12,y+20,s,W-24,{fs:13.5,w:700});return {b:rect(1,y,W-2,q.h+12,mix(c,16),c)+q.b,h:q.h+16}};

  // ---- 1: five shared things under three programs
  const PIC=[['CPU time','trick: turns and slices','too many want it: slow',2],['Memory','trick: addresses are looked up','it runs out: killed',3],['Data of threads','trick: a lock, one at a time','the holder is gone: stuck',4],['The disk','trick: a copy in memory','not yet on the disk: lost',5],['The kernel','trick: a private view, limits','a wall is in the way: only in the container',6]];
  fig('mo-fig-pic',W=>{let b='',y=1;const n=['trainer','evaluator','notebook'],c=[P,'var(--c3)',N],w=(W-2-16)/3;n.forEach((s,i)=>{const x=1+i*(w+8);b+=rect(x,y,w,44,mix(c[i],16),c[i])+mid(x+w/2,y+19,s,{fs:13,w:700})+mid(x+w/2,y+35,'"I am alone"',{fs:12,fill:M})+arr(x+w/2,y+46,x+w/2,y+66,M,1.8)});y+=70;
    PIC.forEach(([s,t,e,q])=>{const col='var(--c'+q+')',x2=W>=430?W*.44:12,a=para(12,y+20,s,x2>20?x2-20:W-24,{fs:13.5,w:700});let k=x2>20?0:a.h;const u=para(x2,y+20+k,t,W-x2-10,{});const v=para(x2,y+20+k+u.h,e,W-x2-10,{w:700});const h=Math.max(a.h,k+u.h+v.h)+13;b+=rect(1,y,W-2,h,mix(col,12),col,{sw:1.6})+a.b+u.b+v.b;y+=h+7});
    return svg(W,y-4,b,'Three programs, each believes that it is alone. '+PIC.map(p=>p.slice(0,3).join('; ')).join('. '))});

  // ---- 2: where each question looks
  const QS=[['threads','the threads of trainer and worker','ps -L -o tid,stat,time,wchan:20 -p 9'],['wall','the limits around the job','cat cpu.max memory.max; grep nr_ cpu.stat; df -h /dev/shm'],['mem','the memory of its own','grep Private /proc/9/smaps_rollup'],['fd','the open files, pipes and locks','ls -l /proc/9/fd; py-spy dump --pid 9'],['end','what is left when it is gone','echo $?; grep oom memory.events; or: docker inspect NAME']];
  const dQ=i=>{const el=$('mo-fig-q'),W=RD.width(el),k=QS[i][0],on=q=>q===k,gone=k==='end';let b='';const wx=10,ww=W-20,hw=(ww-34)/2;
    b+=rect(1,1,W-2,254,on('wall')?mix(K,16):'none',K,{sw:on('wall')?3.5:1.5,rx:10,d:gone})+T(12,20,'the container and its limits',{fs:13,w:700})+T(12,38,'CPU 4  ·  memory 2 GB  ·  256 processes',{fs:12,fill:on('wall')?I:M});
    [['trainer (9)',P,['R','S']],['worker 0',W0,['R']]].forEach(([s,c,th],j)=>{const x=wx+6+j*(hw+22),y=50;b+=rect(x,y,hw,130,gone?'none':mix(c,12),gone?M:c,{d:gone,sw:1.6})+T(x+9,y+18,gone?s+': gone':s,{fs:13,w:700,fill:gone?M:I});if(gone)return;
      th.forEach((t,q)=>{const X=x+9+q*48;b+=rect(X,y+27,40,24,on('threads')?mix(t==='R'?G:M,38):'var(--soft)',on('threads')?(t==='R'?G:I):L,{sw:on('threads')?2.4:1})+mid(X+20,y+43.5,t,{fs:13,w:700})});b+=T(x+9,y+66,'threads',{fs:12,fill:on('threads')?I:M});
      b+=rect(x+9,y+76,hw-18,24,on('mem')?mix(c,50):'var(--soft)',on('mem')?c:L,{sw:on('mem')?2.6:1})+T(x+16,y+92.5,'own memory',{fs:12,w:on('mem')?700:0})+T(x+9,y+119,'open: '+(j?'pipe':'log, data, pipe').slice(0,hw<150&&!j?9:99),{fs:12,fill:on('fd')?I:M,w:on('fd')?700:0})});
    if(!gone){const y=218,x1=wx+6+hw/2,x2=wx+6+hw+22+hw/2;b+=line(x2,180,x2,y,on('fd')?K:M,on('fd')?3:1.4)+line(x2,y,x1,y,on('fd')?K:M,on('fd')?3:1.4)+arr(x1,y,x1,182,on('fd')?K:M,on('fd')?3:1.4)+mid((x1+x2)/2,y+17,'a pipe: who reads, who writes?',{fs:12,w:on('fd')?700:0,fill:on('fd')?I:M})}
    else b+=rect(16,196,W-32,44,mix(N,16),N,{sw:2.2})+mid(W/2,215,'exit code',{fs:13,w:700})+mid(W/2,232,'memory.events: oom, oom_kill',{fs:12.5});
    let y=264;const f=foot(W,y,(i+1)+'. Look at '+QS[i][1],K);b+=f.b;y+=f.h+4;const q=para(3,y+13,QS[i][2],W-8,{fs:12.5,mono:true});const Q=OSW.wrap(QS[i][2],(W-8)*.84,12.5);b+=Q.map((s,j)=>T(3,y+13+j*17,s,{fs:12.5,mono:true})).join('');y+=Math.max(2,Q.length)*17+4;el.innerHTML=svg(W,y,b,'Question '+(i+1)+': look at '+QS[i][1]+'. Command: '+QS[i][2])};
  const aQ=RD.anim({card:'mo-card-q',ctl:'mo-ctl-q',n:5,ms:4200,label:'Question',list:'mo-sx-q',draw:dQ});

  // ---- slow: one period
  fig('mo-fig-slow',W=>{let b='',y=1;const x0=4,w=W-60;const pan=(t,n,run,s,c)=>{const q=para(1,y+13,t,W-4,{fs:13.5,w:700});b+=q.b;y+=q.h+6;const h=n>4?9:20,e=w*run/100;for(let i=0;i<n;i++){b+=rect(x0,y,e,h-2.5,mix(c,50),c,{rx:1.5,sw:1});if(run<100)b+=rect(x0+e+1,y,w-e-1,h-2.5,'none',M,{rx:1.5,sw:.8,d:1});y+=h}
      [0,50,100].forEach(v=>{b+=mid(x0+w*v/100+(v?0:4),y+13,v,{fill:M})});b+=T(x0+w+14,y+13,'ms',{fill:M});y+=20;const f=para(1,y+12,s,W-4,{});b+=f.b;y+=f.h+14};
    pan('16 threads: 200 ms / 16 = 12.5 ms',16,12.5,'Then all sixteen are stopped for 87.5 ms.',R);pan('2 threads: 200 ms / 2 = 100 ms',2,100,'The budget lasts for the whole period.',G);return svg(W,y-8,b,'One period of 100 ms under a limit of 2 CPUs. 16 threads run for 12.5 ms and are stopped for 87.5. 2 threads run for the whole period.')});

  // ---- killed: growth against the limit
  fig('mo-fig-killed',W=>{const H=290,l=44,rr=10,t=14,bt=40,mx=1300,X=i=>l+i*(W-l-rr-14)/6+7,Y=v=>t+(H-t-bt)*(1-v/mx);let b='';[0,250,500,750,1000,1250].forEach(v=>{b+=line(l,Y(v),W-rr,Y(v),L,1)+T(l-6,Y(v)+4,num(v),{a:'end',fill:M})});for(let i=0;i<7;i++)b+=mid(X(i),H-bt+17,i+1,{fill:M});b+=mid((l+W)/2,H-5,'after epoch',{fill:M})+T(2,11,'MB',{fill:M});
    const pl=(a,c)=>'<polyline points="'+a.map((v,i)=>r1(X(i))+','+r1(Y(v))).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="2.6"/>'+a.map((v,i)=>'<circle cx="'+r1(X(i))+'" cy="'+r1(Y(v))+'" r="3.8" fill="'+c+'"/>').join('');
    b+=line(l,Y(D.limit),W-rr,Y(D.limit),R,2.4,1)+T(l+4,Y(D.limit)-7,'limit 1,049',{w:700,halo:true})+pl(D.grow,P)+pl(D.right,G)+T(X(1)+4,Y(D.grow[1])+24,'a list',{w:700,fs:13})+T(X(1)+4,Y(D.right[1])+20,'one array: 504 each time',{w:700,fs:13});b+=line(X(3)+(X(4)-X(3))/2,Y(D.limit)+6,X(3)+(X(4)-X(3))/2,Y(560),M,1.2,1)+mid(X(3)+(X(4)-X(3))/2,Y(585),'',{});
    const x=X(3)+(X(4)-X(3))/2;b+=mid(x,Y(610),'killed here',{w:700,halo:true});return svg(W,H,b,'Own data of the group in MB after epochs 1 to 7. List: '+D.grow.join(', ')+'. Array: '+D.right.join(', ')+'. Limit 1,049, passed between epochs 4 and 5')});

  // ---- stuck: fork copies the lock, not its holder
  const dS=i=>{const el=$('mo-fig-stuck'),W=RD.width(el),w=(W-22)/2;let b='',y=1;const box=(x,s,c,th,lk,hot)=>{let o=rect(x,1,w,176,mix(c,10),c,{sw:1.8})+T(x+10,20,s,{fs:13.5,w:700});th.forEach(([t,u,h],k)=>{const Y=32+k*46;o+=rect(x+8,Y,w-16,40,h?mix(h,26):'var(--card)',h||L,{sw:h?2.2:1})+T(x+15,Y+16,t,{w:700})+T(x+15,Y+32,u,{fill:M})});o+=rect(x+8,132,w-16,36,mix(lk==='taken'?R:G,30),lk==='taken'?R:G,{sw:hot?3:1.6})+mid(x+w/2,154.5,'lock: '+lk,{fs:13,w:700});return o};
    b+=box(1,'trainer',P,[['main thread',i===0?'gets ready':i===1?'calls fork':'waits for the child'],['saver thread',i<2?'holds the lock':'gave it back',i<2?N:G]],i<2?'taken':'free',i===2);
    if(i>=1)b+=box(W-w-1,'worker 0',W0,[['main thread',i<3?'has just started':'sleeps: with lock:',i===3?R:'']].concat([['no saver thread','it was not copied']]),'taken',i===3)+arr(w+3,150,W-w-4,150,K,2.6);else b+=rect(W-w-1,1,w,176,'none',L,{d:1})+mid(W-w/2-1,92,'no worker yet',{fill:M});
    y=186;const f=foot(W,y,['The lock is taken, as nearly always.','The lock is copied as it is: taken. The saver is not copied.','One lock is free again. It is the one in the trainer.','Who should wake worker 0? Nobody in this process.'][i],i===3?R:K);b+=f.b;y+=Math.max(f.h,50);el.innerHTML=svg(W,y,b,['The saver thread holds the lock in the trainer','fork: worker 0 gets a copy of the lock, taken, but no saver thread','The trainer’s lock is free, worker 0’s is still taken','Worker 0 sleeps at its lock for ever'][i])};
  const aS=RD.anim({card:'mo-card-stuck',ctl:'mo-ctl-stuck',n:4,ms:4400,label:'Moment',list:'mo-sx-stuck',draw:dS});

  // ---- lost: 20 kills each
  fig('mo-fig-lost',W=>{let b='',y=1;const n=10,g=5,w=(W-2-g*(n-1))/n;[['job.py: saves in place',D.lost.job],['job_right.py: saves beside, then renames',D.lost.job_right]].forEach(([t,a])=>{const q=para(1,y+13,t,W-4,{fs:13.5,w:700});b+=q.b;y+=q.h+6;a.forEach((k,i)=>{const x=1+(i%n)*(w+g),Y=y+Math.floor(i/n)*(34+g),c=k==='whole'?G:R;b+=rect(x,Y,w,34,k==='zero'?'none':mix(c,k==='whole'?40:22),c,{rx:4,sw:1.6,d:k==='zero'})+mid(x+w/2,Y+22,k==='whole'?'ok':k==='zero'?'0':'part',{fs:w<30?11:12.5,w:700})});y+=2*(34+g);const c=v=>a.filter(k=>k===v).length,s=c('whole')+' whole'+(c('zero')?', '+c('zero')+' with 0 bytes, '+c('part')+' with a part':'');b+=T(1,y+13,s,{});y+=34});return svg(W,y-10,b,'Twenty kills each. In place: 10 whole, 7 with 0 bytes, 3 with a part. Beside: 20 whole')});

  // ---- container: batches against /dev/shm
  fig('mo-fig-box',W=>{let b='',y=1;const mx=172,X=v=>4+v/mx*(W-8);const pan=(t,cap,s,c)=>{const q=para(1,y+13,t,W-4,{fs:13.5,w:700});b+=q.b;y+=q.h+8;for(let i=0;i<5;i++){const fit=(i+1)*32<=cap;b+=rect(X(i*32)+2,y+7,X(32)-X(0)-4,42,fit?mix(G,36):'none',fit?G:R,{rx:4,d:!fit,sw:1.6})+mid(X(i*32+16),y+33,'32',{w:700,fs:13})}
      b+=rect(X(0)-3,y,Math.min(X(cap),W-3)-X(0)+3,56,'none',K,{rx:7,sw:3});y+=62;const f=para(1,y+13,s,W-4,{});b+=f.b;y+=f.h+18};
    pan('What Docker gives: 67 MB',67.1,'Two of the five fit. The third does not: "No space left on device".',R);pan('With --shm-size=1g: 1,074 MB',1074,'All five fit: 160 MB, the most at one time. The frame goes on far beyond the picture.',G);return svg(W,y-8,b,'Five batches of 32 MB need 160 MB. In 67 MB two fit; with 1,074 MB all five')});

  // ---- 4: what is your own
  fig('mo-fig-walls',W=>{const rows=['registers, stack','memory','open files','view','kernel'],cols=[['thread','threads'],['process','processes'],['container','containers'],['virtual machine','virtual machines']],own=[1,3,3,4,5];let b='';const own2=[[1,0,0,0,0],[1,1,1,0,0],[1,1,1,1,0],[1,1,1,1,1]],l=W<430?74:112,w=(W-l-2)/4,h=46,t=40;cols.forEach((c,j)=>{const q=OSW.wrap(c[0],w-4,12.5);q.forEach((s,i)=>{b+=mid(l+j*w+w/2,(q.length>1?14:24)+i*15,s,{fs:12.5,w:700})})});
    rows.forEach((r,i)=>{const q=OSW.wrap(r,l-6,12.5);q.forEach((s,k)=>{b+=T(1,t+i*h+h/2+4-(q.length-1)*8+k*16,s,{fs:12.5,w:600})});cols.forEach((c,j)=>{const o=own2[j][i];b+=rect(l+j*w+2,t+i*h+2,w-4,h-4,o?mix(P,34):mix(K,10),o?P:K,{rx:5,d:!o,sw:o?1.8:1.2})+mid(l+j*w+w/2,t+i*h+h/2+4,o?'own':'shared',{fs:12,w:o?700:0})})});
    return svg(W,t+rows.length*h+2,b,cols.map((c,j)=>c[0]+': own '+rows.filter((r,i)=>own2[j][i]).join(', ')).join('; '))});

  // ---- 5: the same picture five times
  const CP=[['trainer','worker 0','the memory of the trainer','page','worker 0 writes one number','one page: 4,096 bytes',1],['program A','program B','200 MB of weights, four layers','layer','program B changes one layer','that layer: 50 MB',1],['page cache','the program','data.bin in the page cache','piece','the program calls read','the piece that it reads',1],['worker 0','trainer','one batch in shared memory','row','worker 0 writes, on purpose','nothing: the trainer sees the change',0],['container A','container B','one layer of the image, with its files','file','container B adds 1 byte to a file','the whole file: 483 MB',1]];
  const dC=i=>{const el=$('mo-fig-copy'),W=RD.width(el),s=CP[i],w=(W-24)/2;let b='',y=1;const L1=W>=430?2:1;b+=rect(1,y,w,40,mix(P,16),P)+mid(1+w/2,y+25,s[0],{fs:13.5,w:700})+rect(W-w-1,y,w,40,mix(W0,16),W0)+mid(W-w/2-1,y+25,s[1],{fs:13.5,w:700});
    b+=arr(1+w/2,43,1+w/2,72,P)+arr(W-w/2-1,43,W-w/2-1,72,W0);y=76;b+=rect(1,y,W-2,70,mix(K,10),K,{sw:1.8});const q=OSW.wrap(s[2],W-20,13);b+=T(10,y+18,q[0]+(q[1]?' ...':''),{fs:13,w:700});const cw=(W-18)/4;for(let k=0;k<4;k++)b+=rect(9+k*cw,y+28,cw-6,32,mix(k===2&&!s[6]?N:K,k===2?46:24),k===2?(s[6]?K:N):K,{rx:4,sw:k===2?2.4:1})+mid(9+k*cw+(cw-6)/2,y+49,s[3]+' '+(k+1),{fs:12});y+=78;
    if(s[6]){const x=9+2*cw;b+=arr(x+(cw-6)/2,y-14,x+(cw-6)/2,y+20,R,2.6)+rect(x-8,y+24,cw+10,34,'var(--hl)',R,{rx:5,sw:2.4,c:'rd-new'})+mid(x+(cw-6)/2,y+45,s[3]+' 3, new',{fs:12,w:700})+T(8,y+38,'the copy,',{w:600})+T(8,y+54,'only for '+(i===2?'it':s[1]),{w:600})}else b+=T(8,y+38,'no copy: both use the same',{w:600});
    y+=68;const f=foot(W,y,'When: '+s[4]+'. Copied: '+s[5]+'.',s[6]?K:G);b+=f.b;y+=Math.max(f.h,50);el.innerHTML=svg(W,y,b,s[0]+' and '+s[1]+' share '+s[2]+'. '+s[4]+'. Copied: '+s[5])};
  const aC=RD.anim({card:'mo-card-copy',ctl:'mo-ctl-copy',n:5,ms:4400,label:'Case',list:'mo-sx-copy',draw:dC});

  // ---- 6: the ladder. [name, seconds, printed, lesson, how many in 50 ms]
  const CO=[['start a virtual machine',1.1,'1.1 s',19],['stopped by the CPU limit, 8 threads',.075,'75 ms',7],['start a container (runc)',.009,'9 ms',19],['fsync of one line',.0055,'5.5 ms',16],['a small read from the SSD',50e-6,'50 µs',15],['a VM exit',1.3e-6,'1.3 µs',19],['a switch to another program',.8e-6,'0.8 µs',5],['first write to a new page',.6e-6,'0.6 µs',9],['write 1 byte to a file',270e-9,'270 ns',1],['the smallest system call',46e-9,'46 ns',1],['a free lock, take and give',8.5e-9,'8.5 ns',12],['call a function (in C)',.8e-9,'0.8 ns',1]];
  fig('mo-fig-cost',W=>{let b='',y=1;const l=2,cr=78,w=W-l-cr-4,X=s=>l+(Math.log10(s)+10)/(10.2)*w,fit=s=>{const n=.05/s;return n<1?'none':n<100?String(Math.floor(n)):n<1e6?num(Number(n.toPrecision(2))):(n/1e6).toFixed(n<1e7?1:0)+' million'};
    b+=T(W-2,y+12,'in 50 ms',{a:'end',fill:M});y+=18;CO.forEach(([s,v,p,q],i)=>{const c=v>=50e-6?R:v>=.55e-6?N:G;if(i&&((CO[i-1][1]>=50e-6)!==(v>=50e-6)||(CO[i-1][1]>=.55e-6)!==(v>=.55e-6))){b+=line(1,y+1,W-1,y+1,M,1,1);y+=8}b+=T(l,y+13,s+' ('+q+')',{fs:12.5});b+=rect(l,y+18,Math.max(3,X(v)-l),13,mix(c,45),c,{rx:3})+T(X(v)+7,y+29,p,{w:700,fs:12.5,halo:X(v)+60>W-cr})+T(W-2,y+29,fit(v),{a:'end',fs:12.5});y+=38});
    return svg(W,y+2,b,CO.map(c=>c[0]+': '+c[2]+', '+fit(c[1])+' in 50 ms').join('; '))});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(()=>{all();[aQ,aS,aC].forEach(a=>a.redraw())});all();
})();
// ---- the Look up tab: rows that contain all the typed words
(function(){const q=document.getElementById('lk-q');if(!q)return;const G=[...document.querySelectorAll('#lk-sym .mo-grp')].map(g=>[g,[...g.querySelectorAll('tbody tr')].map(r=>[r,r.textContent.toLowerCase()])]),n=document.getElementById('lk-n'),none=document.getElementById('lk-none'),total=G.reduce((a,g)=>a+g[1].length,0);
  // a row fits if it has every typed word, or if one of its phrases (data-w, from lookup.py) stands in a pasted message
  const go=()=>{const v=q.value.toLowerCase().replace(/[\u2018\u2019]/g,"'"),w=v.split(/\s+/).filter(Boolean);let k=0;G.forEach(([g,R])=>{let m=0;R.forEach(([r,t])=>{const M=r.dataset.w||'',ok=w.every(x=>(t+' '+M).includes(x))||M.split('|').some(x=>x&&v.includes(x));r.hidden=!ok;m+=ok});g.hidden=!m;k+=m});n.textContent=w.length?k+' of '+total+' rows':total+' rows';none.hidden=k>0};q.addEventListener('input',go);go()})();
