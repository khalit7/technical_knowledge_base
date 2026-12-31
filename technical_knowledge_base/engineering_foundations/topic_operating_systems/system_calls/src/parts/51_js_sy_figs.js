// The figures of lesson 1, 2D: the course's shared drawings (OSW) and 40_js_sy_data.js (SYD, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.SYD)return;const $=id=>document.getElementById(id),T=OSW.text,D=SYD,P='var(--c1)',K='var(--c4)',N='var(--c2)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('sy-strip').innerHTML=OSW.strip({lesson:1});$('sy-place').textContent=OSW.place(1);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4}),cross=(x,y)=>line(x-5,y-5,x+5,y+5,R,2.6)+line(x-5,y+5,x+5,y-5,R,2.6),tick=(x,y)=>'<path d="M'+(x-5)+' '+y+'l4 5 7 -10" fill="none" stroke="'+G+'" stroke-width="2.6"/>';
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- hero: many arrows, or one
  fig('sy-hero',W=>{const g=14,w=(W-g)/2,top=30,ph=48,ky=176,kh=48;let b='';
    [['one_by_one.py',0],['all_at_once.py',1]].forEach(([n,i])=>{const x=1+i*(w+g)-(i?1:0);b+=T(x+w/2,16,n,{a:'middle',fs:13,w:700})+rect(x,top,w-1,ph,mix(P,14),P)+T(x+w/2,top+20,'program',{a:'middle',w:700})+T(x+w/2,top+37,'100,000 bytes',{a:'middle',fill:M})+rect(x,ky,w-1,kh,mix(K,16),K)+T(x+w/2,ky+20,'kernel',{a:'middle',w:700})+T(x+w/2,ky+37,'writes the file',{a:'middle',fill:M});
      if(!i)for(let k=0;k<24;k++){const ax=x+10+k*(w-21)/23;b+=line(ax,top+ph+2,ax,ky-7,K,1.5)+'<polygon points="'+r1(ax-3)+','+(ky-9)+' '+r1(ax+3)+','+(ky-9)+' '+r1(ax)+','+(ky-2)+'" fill="'+K+'"/>'}
      else b+='<path d="M'+r1(x+w/2-24)+' '+(top+ph+2)+'h48V'+(ky-26)+'h16l-40 23l-40 -23h16z" fill="'+mix(K,40)+'" stroke="'+K+'"/>'+T(x+w/2,top+ph+42,'all',{a:'middle',w:700});
      b+=T(x+w/2,ky+kh+20,i?'asks 1 time':'asks 100,000 times',{a:'middle',fs:13,w:700})});
    return svg(W,ky+kh+28,b,'one_by_one.py asks the kernel 100,000 times, all_at_once.py once; both files have 100,000 bytes')});

  // ---- compute or ask
  fig('sy-cross',W=>{const ph=112,ky=192,x1=W*.18,x2=W*.5,x3=W*.83;let b=rect(1,1,W-2,ph,mix(P,14),P)+T(12,20,'the program: only computes',{fs:13,w:700})+rect(1,ky,W-2,62,mix(K,16),K)+T(12,ky+20,'the kernel: does the rest',{fs:13,w:700});
    [[x1,'Python starts','and ends'],[x2,'10,000,000','additions'],[x3,'print("hi")','']].forEach(([x,a,c])=>{b+=T(x,54,a,{a:'middle',w:600})+T(x,70,c,{a:'middle',w:600})});
    b+='<path d="M'+(x2-20)+' 84a20 12 0 1 0 40 0" fill="none" stroke="'+P+'" stroke-width="2.2"/><polygon points="'+(x2-24)+',86 '+(x2-15)+',86 '+(x2-20)+',78" fill="'+P+'"/>';
    for(let k=-3;k<=3;k++)b+=line(x1+k*7,ph+4,x1+k*7,ky-8,K,1.6)+'<polygon points="'+(x1+k*7-3)+','+(ky-9)+' '+(x1+k*7+3)+','+(ky-9)+' '+(x1+k*7)+','+(ky-2)+'" fill="'+K+'"/>';
    b+=arr(x3,ph+4,x3,ky-2,K,3)+T(x1+30,ph+44,'433',{w:700,fs:13})+T(x2,ph+44,'0',{a:'middle',w:700,fs:13})+T(x3+10,ph+44,'1',{w:700,fs:13});
    b+=T(x1,ky+44,'files, memory',{a:'middle',fill:M})+T(x2,ky+44,'not asked',{a:'middle',fill:M})+T(x3,ky+44,'the screen',{a:'middle',fill:M});
    return svg(W,ky+66,b,'Starting and ending Python: 433 requests; ten million additions: none; print: one')});

  // ---- the two modes
  fig('sy-modefig',W=>{let b='',y=1;const box=(t,s,c,yes,no)=>{const h=48+(yes.length+no.length)*23;let q=rect(1,y,W-2,h,mix(c,14),c,{sw:1.5})+T(12,y+20,t,{fs:13.5,w:700})+T(12,y+37,s,{fill:M,fs:12.5});yes.forEach((e,i)=>{q+=tick(20,y+57+i*23)+T(34,y+61+i*23,e,{fs:12.5})});no.forEach((e,i)=>{const z=y+57+(yes.length+i)*23;q+=cross(20,z)+T(34,z+4,e,{fs:12.5})});b+=q;y+=h};
    box('user mode','the CPU runs your program',P,['add, compare, jump','read and change its own memory'],['stop the CPU (hlt)','touch memory of the kernel or others','talk to the disk or the screen itself']);
    const m=y;y+=62;b+=arr(W*.25,m+3,W*.25,y-3,K,3)+T(W*.25+11,m+27,'the program asks,',{})+T(W*.25+11,m+43,'or the CPU refuses',{})+arr(W*.8,y-3,W*.8,m+3,P,3)+T(W*.8-9,m+35,'back',{a:'end'});
    box('kernel mode','the CPU runs the kernel',K,['everything above, and what was refused'],[]);
    return svg(W,y+2,b,'User mode: computing and own memory allowed; stopping the CPU, foreign memory and devices refused. Kernel mode: everything.')});

  // ---- one call, step by step
  const dA=i=>{const el=$('sy-dr-a'),W=RD.width(el),bw=Math.min(212,W-124),rx=bw+14,rw=W-rx-1;let b='';
    const B=[['your program','write(1, text, 3)',P],['the library','function write',P],['the kernel','call number 1',K],['the screen',i>=4?'hi':'',M]],Y=[1,68,176,268],on=[0,1,2,2,2,1][i];
    B.forEach(([n,s,c],k)=>{const lit=k===on||(k===3&&i===4)||(k===0&&i===5);b+=rect(1,Y[k],bw,44,mix(c,lit?34:9),c,{sw:lit?2.6:1})+T(12,Y[k]+18,n,{fs:13,w:700})+T(12,Y[k]+35,s,{fs:12.5,mono:k<2,w:k===3?700:400})});
    b+=line(0,144,bw+8,144,M,1.5,true)+T(bw+2,138,'user mode',{a:'end',fill:P,w:600})+T(bw+2,160,'kernel mode',{a:'end',fill:K,w:600});
    const x=30,u=64;if(i>=1)b+=arr(x,46,x,66,P);if(i>=2)b+=arr(x,113,x,174,K,3.2);if(i>=4)b+=arr(x,221,x,266,K);if(i>=5)b+=arr(u,174,u,113,G,3.2)+arr(u,66,u,46,G)+T(u+9,62,'3',{w:700,fill:G})+T(u+9,130,'3',{w:700,fill:G});
    const V=[['rax',i<1?'?':i<5?'1':'3'],['rdi','1'],['rsi','text'],['rdx','3']];b+=T(rx,15,'registers',{fs:13,w:700});V.forEach(([n,v],k)=>{const y=24+k*34,h=(i===1&&k===0)||(i===5&&k===0)||(i===3);b+=rect(rx,y,rw,28,h?mix(i===5?G:K,30):C,h?(i===5?G:K):L,{rx:5,sw:h?2:1})+T(rx+7,y+18,n,{mono:1,fs:12.5})+T(W-8,y+18,v,{a:'end',w:700,fs:13})});
    const S=['function call','number into rax','changes the mode','checks','does the work','answer, back'][i],Q=OSW.wrap(S,rw,12.5);b+=T(rx,186,['program','library','CPU','kernel','kernel','kernel, CPU'][i]+':',{w:700,fs:12.5})+Q.map((q,k)=>T(rx,203+k*16,q,{fs:12.5})).join('');
    el.innerHTML=svg(W,316,b,'Step '+(i+1)+': '+['the program calls the function','the library fills rax','the CPU enters kernel mode','the kernel checks','the kernel writes hi','the answer 3 comes back'][i])};
  const aA=RD.anim({card:'sy-fig-a',ctl:'sy-ctl-a',n:6,draw:dA,ms:4200,label:'Step of the call',list:'sy-sx-a'});

  // ---- reading a line of strace
  fig('sy-read',W=>{const fs=W<350?15:17,ch=fs*.602,s='write(1, "hi\\n", 3) = 3',x0=Math.max(4,(W-s.length*ch)/2),y=30;let b=rect(1,8,W-2,34,'var(--soft)',L,{rx:6});
    const parts=[[0,5,'write','the call: its name',K],[6,7,'1','first input: where to? 1 is the screen',P],[9,15,'"hi\\n"','second input: which bytes? strace shows the text, the kernel gets its address',P],[17,18,'3','third input: how many bytes?',P],[22,23,'3','the answer: 3 bytes were taken',G]];
    b+='<text x="'+r1(x0)+'" y="'+y+'" font-size="'+fs+'" textLength="'+r1(s.length*ch)+'" lengthAdjust="spacingAndGlyphs" fill="'+I+'" xml:space="preserve" style="white-space:pre" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">'+RD.esc(s)+'</text>';
    let yy=70;parts.forEach(([a,z,t,d,c],k)=>{const xa=x0+a*ch,w=(z-a)*ch;b+=line(xa,38,xa+w,38,c,3);const p=para(100,yy+4,d,W-106);b+=rect(2,yy-13,88,26,mix(c,16),c,{rx:5})+T(46,yy+5,t,{a:'middle',mono:1,fs:13,w:700})+p.b;yy+=Math.max(34,p.h+14)});
    return svg(W,yy-8,b,'write is the name; 1 the screen; "hi" and a line end the bytes; 3 how many; after the equals sign the answer')});

  // ---- one no, three forms
  fig('sy-errfig',W=>{const E=[['your Python code','sees an exception','FileNotFoundError: [Errno 2]',P],['Python','sees -1, looks into errno, builds the exception','2 means FileNotFoundError',P],['the C library','turns the minus sign into a variable','returns -1, errno = 2',P],['the kernel','finds no such name in the folder','rax = -2',K]];let y=1,b='';
    E.forEach(([n,s,v,c],i)=>{const p=para(12,y+37,s,W-24,{fill:M}),h=p.h+58;b+=rect(1,y,W-2,h,mix(c,14),c)+T(12,y+19,n,{fs:13,w:700})+p.b+T(12,y+h-11,v,{mono:1,w:700,fs:12.5,fill:i===3||i===0?R:I});y+=h;if(i<3){b+=arr(W/2,y+27,W/2,y+2,i===2?K:P,3);y+=29}});
    return svg(W,y+2,b,'From below: the kernel answers -2; the C library returns -1 and sets errno to 2; Python raises FileNotFoundError')});

  // ---- the log and the buffer
  const S=[[8,0,0,0],[30,0,0,0],[0,0,1,0],[30,30,0,1],[0,30,1,1]];
  const dB=i=>{const el=$('sy-dr-b'),W=RD.width(el),[n,f,dead,u]=S[i];let b=rect(1,1,W-2,132,dead?C:mix(P,12),dead?R:P,{d:dead,sw:1.6})+T(12,21,dead?'the job: ended, its memory is gone':'the job'+(u?' with -u':'')+', step '+n,{fs:13,w:700,fill:dead?R:I});
    const bx=12,bw=W-24,cell=(bw-4)/84;b+=rect(bx,52,bw,40,C,dead?R:M,{rx:4,d:dead})+T(bx,46,u?'buffer: emptied after each print':'buffer in its memory (not to scale)',{});
    const bar=(k,y,c)=>{let q='';for(let j=0;j<k;j++)q+=rect(bx+3+j*cell,y,Math.max(2,cell-1.2),26,mix(c,45),c,{rx:2,sw:.8,c:'rd-new'});return q};
    if(!dead&&!u)b+=bar(n,59,P);if(dead)b+=cross(W/2,72);b+=T(12,114,dead?(u?'nothing was in the buffer':'30 lines were in it'):u?'0 lines wait here':n+' lines wait here: '+(n===30?'231':'56')+' of 8,192 bytes',{fill:dead&&!u?R:M,w:dead&&!u?700:400});
    b+=rect(1,176,W-2,100,mix(K,12),K)+T(12,196,'the kernel: log.txt',{fs:13,w:700})+rect(bx,206,bw,40,C,K,{rx:4})+bar(f,213,G)+T(12,265,f?f+' lines in the file':'0 lines: nobody has asked it to write',{w:dead?700:400,fill:dead?(f?G:R):I});
    if(u&&!dead)b+=arr(W/2,136,W/2,174,K,3)+T(W/2+11,159,'a few calls for each line');else b+=T(W/2,159,dead&&u?'':'no call',{a:'middle',fill:M});
    el.innerHTML=svg(W,280,b,['8 lines in the buffer, none in the file','30 lines in the buffer, none in the file','killed: buffer lost, file empty','with -u: each line goes to the file','killed: 30 lines are in the file'][i])};
  const aB=RD.anim({card:'sy-fig-b',ctl:'sy-ctl-b',n:5,draw:dB,ms:3800,label:'Step of the log',list:'sy-sx-b'});

  // ---- waiting on the small machine
  fig('sy-waitfig',W=>OSW.cpus({runs:D.wait.runs,by:'program',asleep:{notebook:D.wait.asleep},width:W,note:'After a key came, the notebook may still stand in line for a moment: part 2.'}));

  // ---- live: pieces of six sizes
  (function(){const el=$('sy-pieces');let k=0;const F=D.pieces,mx=F[0][2],ms=v=>v>=10?Math.round(v)+' ms':v>=1?v.toFixed(1)+' ms':v.toPrecision(2)+' ms';
    el.innerHTML='<label for="sy-pr">Bytes in each piece: <b id="sy-pn"></b></label><input type="range" id="sy-pr" min="0" max="5" step="1" value="0" style="width:100%"><div class="sy-fig" id="sy-pf"></div><p class="say" id="sy-ps" aria-live="polite"></p>';
    const draw=()=>{const [s,n,t]=F[k],W=RD.width($('sy-pf')),w=W-4;$('sy-pn').textContent=OSW.num(s);const calls=n*D.write1/1e6;
      let b='';F.forEach(([a,c,z],i)=>{const y=22+i*34,on=i===k;b+=T(2,y+4,OSW.num(a)+(a>1?' bytes: ':' byte: ')+OSW.num(c)+' call'+(c>1?'s':''),{w:on?700:400,fs:12.5})+T(W-2,y+4,ms(z),{a:'end',w:on?700:400,fs:12.5})+rect(2,y+10,Math.max(2,z/mx*w),9,on?K:mix(K,35),'none',{rx:2})});
      $('sy-pf').innerHTML=svg(W,224,b,'Time for six piece sizes');$('sy-ps').innerHTML='<b>'+OSW.num(n)+' call'+(n>1?'s':'')+', '+ms(t)+'.</b> '+(k<2?'The calls alone are about '+OSW.num(n)+' × '+D.write1+' ns = '+ms(calls)+'.':k<4?'The calls have become few; each still costs the same.':'Hardly any calls are left. What remains is opening the file and copying the bytes.')};
    $('sy-pr').addEventListener('input',e=>{k=+e.target.value;draw()});stat.push(draw)})();

  // ---- live: guess the number of calls
  (function(){const el=$('sy-guess'),A=[['none',n=>n===0],['one',n=>n===1],['a handful',n=>n>1&&n<20],['tens',n=>n>=20&&n<1000],['thousands',n=>n>=1000]],seen={};let k=0;
    el.innerHTML='<label for="sy-gl">The line</label><select id="sy-gl" style="width:100%;font:13px ui-monospace,Menlo,monospace;padding:7px">'+D.lines.map((l,i)=>'<option value="'+i+'">'+RD.esc(l[0])+'</option>').join('')+'</select><label>Your guess</label><div class="seg" id="sy-ga" style="flex-wrap:wrap">'+A.map((a,i)=>'<button data-m="'+i+'">'+a[0]+'</button>').join('')+'</div><p class="say" id="sy-gr" aria-live="polite">Choose an answer.</p><div class="sy-fig" id="sy-gf"></div>';
    const list=()=>{const W=RD.width($('sy-gf'));let b='';D.lines.forEach((l,i)=>{const y=16+i*22;b+=T(2,y,l[0],{mono:1,w:i===k?700:400})+T(W-2,y,seen[i]?OSW.num(l[1]):'?',{a:'end',w:700,fill:seen[i]?(l[1]?K:P):M})});$('sy-gf').innerHTML=svg(W,D.lines.length*22+6,b,'The lines and the counts that you have uncovered')};
    $('sy-gl').addEventListener('change',e=>{k=+e.target.value;$('sy-gr').textContent='Choose an answer.';$('sy-ga').querySelectorAll('button').forEach(x=>x.classList.remove('on'));list()});
    RD.seg($('sy-ga'),v=>{const [t,n,w]=D.lines[k],ok=A[+v][1](n);seen[k]=1;$('sy-gr').innerHTML='<b>'+(ok?'Yes: ':'No: ')+(n?OSW.num(n)+' call'+(n>1?'s':''):'no call')+'.</b> '+RD.esc(w);list()});stat.push(list)})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw()});
})();
