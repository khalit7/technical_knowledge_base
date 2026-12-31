// The figures of lesson 2, 2D: the course's shared drawings (OSW) and 40_js_pr_data.js (PRD, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.PRD)return;const $=id=>document.getElementById(id),T=OSW.text,D=PRD,P='var(--c1)',W0='var(--c5)',W1='var(--c6)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',r1=x=>Math.round(x*10)/10;
  $('pr-strip').innerHTML=OSW.strip({lesson:2});$('pr-place').textContent=OSW.place(2);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const code=(x,y,s,o)=>T(x,y,s,Object.assign({mono:1,fs:12.5},o));
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- hero: one way becomes two
  fig('pr-hero',W=>{const m=W/2,a=W*.25,z=W*.75,w=W/2-8;let b=rect(m-70,2,140,30,mix(P,14),P)+code(m,21,'step = 1',{a:'middle'})+arr(m,33,m,54,P)+rect(m-70,56,140,30,mix(K,18),K)+code(m,75,'os.fork()',{a:'middle',w:700});
    b+=arr(m-40,87,a,122,P)+arr(m+40,87,z,122,W0);
    b+=rect(1,124,w,54,mix(P,14),P)+T(a,144,'the first process',{a:'middle',w:700,fs:13})+T(a,163,'step stays 1',{a:'middle'})+rect(W-w-1,124,w,54,mix(W0,14),W0)+T(z,144,'its copy',{a:'middle',w:700,fs:13})+code(z,163,'step = 2',{a:'middle'});
    b+=arr(a,179,a,206,P)+arr(z,179,z,206,W0)+rect(1,208,w,34,C,P)+code(a,230,'step is 1',{a:'middle',w:700})+rect(W-w-1,208,w,34,C,W0)+code(z,230,'step is 2',{a:'middle',w:700});
    return svg(W,246,b,'step = 1, then os.fork: two ways. The first process prints step is 1; its copy sets step to 2 and prints step is 2')});

  // ---- one file, two processes, two entries
  fig('pr-recfig',W=>{const m=W/2,w=W/2-8,c=[P,W0];let b=rect(m-88,2,176,44,C,M,{d:1})+T(m,20,'the program: a file',{a:'middle',w:700,fs:13})+code(m,37,'look.py',{a:'middle'});
    D.rec.forEach((r,i)=>{const x=i?W-w-1:1,cx=x+w/2;b+=arr(m+(i?46:-46),47,cx,76,c[i])+rect(x,78,w,46,mix(c[i],14),c[i])+T(cx,97,i?'second process':'first process',{a:'middle',w:700,fs:13})+T(cx,114,'its own memory',{a:'middle',fill:M})+line(cx,125,cx,163,K,1.6,true)+rect(x+7,186,w-14,86,C,K,{rx:4});
      [['number',r.pid],['parent',r.ppid],['state',r.state],['memory',OSW.num(+r.rss)+' kB']].forEach(([k,v],j)=>{b+=T(x+14,204+j*19,k,{fill:M})+T(x+w-14,204+j*19,v,{a:'end',w:j?400:700})})});
    b=rect(1,160,W-2,120,mix(K,12),K)+T(10,178,"the kernel: one entry for each",{fs:13,w:700})+b;
    return svg(W,284,b,'One file look.py; two processes '+D.rec.map(r=>r.pid).join(' and ')+', each with its own memory and its own entry in the kernel')});

  // ---- stepper A: fork
  const dA=i=>{const el=$('pr-dr-a'),W=RD.width(el),w=W/2-8,two=i>=2,xb=W-w-1,ka=1+w*.5,kb=xb+w*.5;let b='';
    const box=(x,n,c,ls,on)=>rect(x,1,w,118,mix(c,14),c,{sw:1.6})+T(x+9,20,n,{w:700,fs:13})+ls.map((l,k)=>(k===on?rect(x+5,28+k*28,w-10,24,'var(--hl)',L,{rx:4}):'')+code(x+10,45+k*28,l,{fs:12})).join('');
    const full=W>=380,A=full?['answer = os.fork()','if answer == 0: ...','else: ...']:['os.fork()','if == 0: ...','else: ...'];
    b+=box(1,'trainer',P,A,i<4?0:2);if(two)b+='<g class="rd-new">'+box(xb,'worker 0',W0,A,i<4?0:1)+'</g>';
    b+=rect(1,186,W-2,92,mix(K,12),K)+T(10,204,'the kernel',{fs:13,w:700});
    const ent=(x,p,q,c)=>rect(x+7,212,w-14,56,C,c,{rx:4})+T(x+15,232,'number '+p,{w:700})+T(x+15,252,'parent '+q,{fill:M});
    b+=ent(1,D.t,'the shell',P);if(two)b+='<g class="rd-new">'+ent(xb,D.w,D.t,W0)+'</g>';
    if(i===1)b+=arr(ka,121,ka,184,K,3)+T(ka+10,157,'copy me');
    if(i===2)b+=arr(1+w-6,240,xb+5,240,K,3);
    if(i===3)b+=arr(ka,184,ka,121,G,3)+T(ka+10,157,D.w,{w:700,fs:15,fill:G})+arr(kb,184,kb,121,G,3)+T(kb+10,157,'0',{w:700,fs:15,fill:G});
    if(i===4)b+=T(ka,157,D.w+' is not 0',{a:'middle'})+T(kb,157,'0 is 0',{a:'middle'});
    el.innerHTML=svg(W,282,b,['One process, the trainer, before the fork','The trainer asks the kernel for a copy','The kernel has a second entry; worker 0 is a copy in the same line','The trainer gets '+D.w+', worker 0 gets 0','The trainer takes else, worker 0 takes if'][i])};
  const aA=RD.anim({card:'pr-fig-a',ctl:'pr-ctl-a',n:5,draw:dA,ms:4200,label:'Step of the fork',list:'pr-sx-a'});

  // ---- two memories
  fig('pr-memfig',W=>{const w=W/2-8;let b='';[['first process',P,'1'],['its copy',W0,'2']].forEach(([n,c,v],i)=>{const x=i?W-w-1:1,cx=x+w/2;b+=rect(x,1,w,142,mix(c,14),c,{sw:1.6})+T(cx,21,n,{a:'middle',w:700,fs:13})+T(cx,39,'its memory',{a:'middle',fill:M})+rect(cx-44,52,88,50,C,c,{sw:2})+code(cx-36,82,'step')+T(cx+30,85,v,{a:'middle',w:700,fs:22})+T(cx,125,i?'was 1, now 2':'was 1, still 1',{a:'middle'})+arr(cx,145,cx,172,c)+code(cx,190,'step is '+v,{a:'middle',w:700,fs:13.5})});
    return svg(W,198,b,'Two memories: in the first process step is 1, in its copy step is 2; each prints its own')});

  // ---- exec: what stays, what goes
  fig('pr-execfig',W=>{const w=(W-44)/2,B=D.ba;let b='';[0,1].forEach(i=>{const x=i?W-w-1:1,c=i?W1:W0;b+=T(x+w/2,15,i?'after exec':'before',{a:'middle',w:700,fs:13})+rect(x,24,w,96,mix(c,18),c,{sw:1.6})+T(x+9,43,'inside',{fill:M});[B[3],B[4]].forEach((r,j)=>{b+=T(x+9,j?102:66,j?r[i+1]+' of memory':r[i+1],{w:j?400:700,fs:j?12:17})});b+=T(x+9,84,i?'a new program':'our Python code',{});
      b+=rect(x,134,w,100,mix(K,14),K,{sw:1.6})+T(x+9,153,'entry in the kernel',{fill:M});['number '+B[0][i+1],'parent '+B[1][i+1],'folder '+B[2][i+1]].forEach((s,j)=>{b+=T(x+9,175+j*20,s,{w:j?400:700})})});
    b+=arr(w+7,72,W-w-7,72,R,3)+arr(w+7,186,W-w-7,186,G,3)+T(W/2,254,'Above: replaced. Below: the same.',{a:'middle',fs:13,w:600});
    return svg(W,262,b,'Before exec python3, after exec sleep: program and memory replaced; number, parent and folder the same')});

  // ---- stepper B: a shell runs a command
  const dB=i=>{const el=$('pr-dr-b'),W=RD.width(el),x1=W*.27,x2=W*.75,bw=Math.min(W*.44,190),Y=[4,52,108,164,220,276],on=k=>i>=k;let b='';
    const box=(x,y,t,c,lit,h)=>rect(x-bw/2,y,bw,h||32,mix(c,lit?34:12),c,{sw:lit?2.4:1.1})+T(x,y+21,t,{a:'middle',w:lit?700:500,fs:12.5});
    b+=on(0)?box(x1,Y[0],'shell: reads uname -s',P,i===0):'';if(on(1)){b+=line(x1,37,x1,Y[1],P,2.4)+box(x1,Y[1],'shell: fork',P,i===1)+arr(x1+bw/2+2,Y[1]+16,x2-bw/2-2,Y[1]+16,K,3)+box(x2,Y[1],'child: still a shell',W0,i===1)}
    if(on(2))b+=line(x1,Y[1]+33,x1,Y[2],P,2.4)+box(x1,Y[2],'shell: wait, sleeps',P,i===2)+line(x2,Y[1]+33,x2,Y[2],W0,2.4)+box(x2,Y[2],'child: exec uname',W1,i===2);
    if(on(3))b+=line(x1,Y[2]+33,x1,Y[3]+34,P,2.4,true)+line(x2,Y[2]+33,x2,Y[3],W1,2.4)+box(x2,Y[3],'uname: writes Linux',W1,i===3);
    if(on(4))b+=line(x1,Y[3]+34,x1,Y[4]+33,P,2.4,true)+line(x2,Y[3]+33,x2,Y[4],W1,2.4)+box(x2,Y[4],'uname: ends with 0',W1,i===4);
    if(on(5))b+=line(x1,Y[4]+33,x1,Y[5],P,2.4,true)+arr(x2-20,Y[4]+34,x1+bw/2+3,Y[5]+14,K,3)+T(x2+2,Y[5]+18,'exit code 0',{a:'middle',w:700})+box(x1,Y[5],'shell: next prompt',P,true);
    el.innerHTML=svg(W,314,b,['The shell reads the command','fork: a second shell','the child calls exec and becomes uname; the shell waits','uname writes Linux','uname ends with exit code 0','wait answers and the shell shows its prompt'][i])};
  const aB=RD.anim({card:'pr-fig-b',ctl:'pr-ctl-b',n:6,draw:dB,ms:3600,label:'Step of the command',list:'pr-sx-b'});

  // ---- live: an exit code
  (function(){const el=$('pr-codebox'),SG={1:'HUP: its terminal was closed',2:'INT: somebody pressed Ctrl+C',3:'QUIT: Ctrl+\\ was pressed',6:'ABRT: the program gave up by itself, for example after a failed check in C code',7:'BUS: a memory access that could not be served',8:'FPE: a forbidden calculation, such as a whole number divided by 0',9:'KILL: ended on the spot, by the kernel or by somebody else',11:'SEGV: a forbidden step, such as touching memory that is not its own',13:'PIPE: it wrote to a program that had stopped reading',14:'ALRM: an alarm clock that the program had set',15:'TERM: a polite request to stop'};
    el.innerHTML='<label for="pr-cr">Exit code: <b id="pr-cn"></b></label><input type="range" id="pr-cr" min="0" max="255" step="1" value="137" style="width:100%"><div class="seg" id="pr-cs" style="flex-wrap:wrap;margin:8px 0 0">'+[0,1,3,126,127,130,137,139,143].map(n=>'<button data-m="'+n+'">'+n+'</button>').join('')+'</div><div class="pr-calc" id="pr-cc"></div><p class="say" id="pr-cw" aria-live="polite"></p>';
    const draw=n=>{let c,w,bad=n!==0;if(n===0){c='0';w='<b>All went well.</b> At least, the program says so.'}else if(n===126){c='126: from the shell';w='<b>The shell found the file but may not run it.</b> Is it marked as a program (chmod +x)?'}else if(n===127){c='127: from the shell';w='<b>The shell found no such program.</b> Look at the spelling and at PATH.'}else if(n>128&&n<=192){const s=n-128;c=n+' = 128 + '+s;w='<b>Ended by signal '+s+'.</b> '+(SG[s]?SG[s]+'.':'A rare one; <code>kill -l '+s+'</code> tells its name.')+' Python\'s subprocess says −'+s+'.'}else{c=n+': the program\'s own number';w='<b>The program ended itself and reports a problem.</b> '+(n===1?'Python uses 1 after an error that nobody caught: look for the traceback.':n===2?'Many programs, Python too, use 2 for wrong options.':'Only its documentation can say what '+n+' means.')}
      $('pr-cn').textContent=n;$('pr-cc').textContent=c;$('pr-cw').innerHTML=w;$('pr-cw').classList.toggle('bad',bad);$('pr-cs').querySelectorAll('button').forEach(q=>q.classList.toggle('on',+q.dataset.m===n))};
    $('pr-cr').addEventListener('input',e=>draw(+e.target.value));RD.seg($('pr-cs'),v=>{$('pr-cr').value=v;draw(+v)});draw(137)})();

  // ---- stepper C: how processes go
  const N1={id:'one',name:'process number 1',kind:'shell',state:'sleeping'},TR={id:'t',name:'trainer',parent:'one',state:'running'},w0=s=>({id:'a',name:'worker 0',parent:'t',state:s}),w1=(p,s)=>({id:'b',name:'worker 1',parent:p,state:s||'running'});
  const SC=[[N1,TR,w0('running'),w1('t')],[N1,TR,Object.assign(w0('zombie'),{say:'exit code 3, kept'}),w1('t')],[N1,Object.assign({},TR,{say:'has got the 3'}),w1('t')],[N1,Object.assign({},TR,{state:'gone',say:'ended; number 1 asked'}),w1('t')],[Object.assign({},N1,{say:'the new parent'}),w1('one')],[Object.assign({},N1,{say:'has asked for its exit code'})]],
    SAY=['','A zombie is only an entry: dashed.','The entry of worker 0 is gone.','Worker 1 is an orphan.','It runs on.','Nothing is left of the job.'];
  let cW=0;const dC=i=>{const el=$('pr-dr-c'),W=RD.width(el);if(W!==cW){cW=W;el.style.minHeight=Math.max(...SC.map((n,k)=>+(OSW.processes({nodes:n,width:W,note:SAY[k]}).match(/viewBox="0 0 [\d.]+ ([\d.]+)/)||[0,0])[1]))+'px'}el.innerHTML=OSW.processes({nodes:SC[i],width:W,note:SAY[i]})};
  const aC=RD.anim({card:'pr-fig-c',ctl:'pr-ctl-c',n:6,draw:dC,ms:3600,label:'Step of the ends',list:'pr-sx-c'});

  // ---- two processes, or two threads
  fig('pr-thrfig',W=>{const w=W/2-8,wave=(x,y,c)=>'<path d="M'+x+' '+y+'q9 9 0 18t0 18t0 16" fill="none" stroke="'+c+'" stroke-width="2.8"/><polygon points="'+(x-5)+','+(y+50)+' '+(x+5)+','+(y+50)+' '+x+','+(y+60)+'" fill="'+c+'"/>';let b=T(2,14,'fork: two processes',{fs:13,w:700});
    [[P,'1'],[W0,'2']].forEach(([c,v],i)=>{const x=i?W-w-1:1;b+=rect(x,22,w,112,mix(c,14),c,{sw:1.6})+wave(x+24,38,c)+rect(x+w-88,48,78,36,C,c)+code(x+w-49,70,'step '+v,{a:'middle',w:700})+T(x+10,124,'memory '+(i?'of the copy':'of the first'),{fill:M})});
    b+=T(2,166,'one process, two threads',{fs:13,w:700})+rect(1,174,W-2,112,mix(P,14),P,{sw:1.6})+wave(30,190,P)+wave(64,190,W1)+rect(W-112,200,98,36,C,P)+code(W-63,222,'step 2',{a:'middle',w:700})+arr(78,212,W-116,212,W1)+T(12,276,'one memory for both',{fill:M});
    return svg(W,290,b,'Two processes: two memories with step 1 and step 2. Two threads in one process: one memory with step 2')});

  // ---- whose copy is worker 0
  fig('pr-methfig',W=>{const bw=Math.min(104,(W-70)/3),m=D.m;let b='',y=0;const box=(x,yy,t,c,s,n)=>rect(x,yy,bw,60,mix(c,16),c,{sw:1.5})+T(x+bw/2,yy+18,t,{a:'middle',w:700})+T(x+bw/2,yy+35,s,{a:'middle',fill:M})+T(x+bw/2,yy+52,n+' calls',{a:'middle',w:700});
    const e=W-bw-1,mid=(W-bw)/2;
    [['fork: a copy of the trainer',0],['spawn: a new Python',1],['forkserver: a copy of a helper with torch',2]].forEach(([t,k])=>{b+=T(2,y+15,t,{fs:13,w:700});const yy=y+24;b+=box(1,yy,'trainer',P,'step 2',m.trainer);
      if(k===2)b+=arr(bw+3,yy+30,mid-2,yy+30,K)+box(mid,yy,'server',K,'has torch',m.server)+arr(mid+bw+2,yy+30,e-2,yy+30,W0);else b+=arr(bw+3,yy+30,e-2,yy+30,k?K:W0)+T((bw+e)/2,yy+22,k?'fork + exec':'fork',{a:'middle'})+T((bw+e)/2,yy+48,k?'imports torch again':'torch is there',{a:'middle',fill:M,fs:12});
      b+=box(e,yy,'worker 0',W0,'step '+(k?1:2),[m.fork,m.spawn,m.fs][k]);y+=104});
    return svg(W,y-4,b,'fork: worker 0 is a copy of the trainer, '+m.fork+' calls. spawn: a new Python, '+m.spawn+' calls. forkserver: a copy of the server, '+m.fs+' calls; the server itself '+m.server)});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw();aC.redraw()});
})();
