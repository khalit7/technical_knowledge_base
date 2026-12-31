// The figures of lesson 10, 2D: the course's shared drawings (OSW) and 40_js_om_data.js (OMD, recorded runs).
(function(){
  if(!window.OSW||!window.RD||!window.OMD)return;const $=id=>document.getElementById(id),T=OSW.text,D=OMD,P='var(--c1)',W0='var(--c5)',W1='var(--c6)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',N='var(--c2)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('om-strip').innerHTML=OSW.strip({lesson:10});$('om-place').textContent=OSW.place(10);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.2}),num=OSW.num,mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o));
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},col=n=>n==='trainer'?P:n==='worker 0'?W0:n==='worker 1'||n==='worker'?W1:n==='evaluator'?N:n==='notebook'?G:K;
  // stacked bars: rows [{n, r (right text), parts: [[size, colour, label, dashed]]}], one scale, legend [[text, colour, dashed]]
  const bars=(W,rows,max,lg,o)=>{o=o||{};let b='',y=1;const X=v=>v/max*(W-2);rows.forEach(q=>{b+=T(1,y+13,q.n,{fs:13,w:700})+(q.r?T(W-1,y+13,q.r,{a:'end',w:600}):'');y+=19;let x=1;q.parts.forEach(([v,c,t,d])=>{const w=X(v);b+=rect(x,y,Math.max(1.5,w-1),26,d?'none':mix(c,d===0?16:42),c,{rx:2,d:d});const s=t===undefined?num(v):t;if(s&&s.length*7.4+6<w)b+=mid(x+w/2,y+17.5,s,{w:600});x+=w});if(q.limit){b+=line(1+X(q.limit),y-4,1+X(q.limit),y+30,R,2.6)}y+=38});
    let x=1;(lg||[]).forEach(([t,c,d])=>{const w=t.length*6.9+30;if(x+w>W&&x>1){x=1;y+=18}b+=rect(x,y,12,12,d?'none':mix(c,42),c,{rx:2,d:d})+T(x+18,y+10.5,t);x+=w});return {b:b,y:y+(lg?18:0)}};

  fig('om-hero',W=>{const a=bars(W,[{n:'the PC, 64,920 MB',parts:[[64920-D.spare,M,'in use'],[D.spare,G,num(D.spare)+' available',1]]}],64920);let y=a.y+8,b=a.b;b+=line(0,y-4,W,y-4,L,1,1)+T(1,y+15,'the job\'s container, up to 524 MB',{fs:13,w:700});y+=22;b+=rect(1,y,W-5,30,mix(P,42),P,{rx:2})+mid(W/2,y+20,'batches and Python: 524 of 524',{w:700})+line(W-2,y-6,W-2,y+36,R,3);y+=52;b+=T(W-1,y,'limit: not one page more',{a:'end',w:600,fill:R});
    return svg(W,y+6,b,'The PC has '+num(D.spare)+' of 64,920 MB available. The container has used all of its 524 MB')});

  fig('om-three',W=>{const Q=[['at the start','free_start'],['after reading 1,000 MB','free_read'],['the trainer took 1,200 MB','free_taken']],rows=Q.map(([n,k])=>{const m=D.mem[k],own=m.total-m.free-m.cache;return {n:n,r:'available '+num(m.available),parts:[[own,P],[m.cache,K],[m.free,M,undefined,1]]}});const a=bars(W,rows,2068,[['programs and kernel',P],['file copies',K],['free',M,1]]);
    return svg(W,a.y,a.b,Q.map(([n,k])=>n+': free '+D.mem[k].free+', file copies '+D.mem[k].cache+', available '+D.mem[k].available).join('; '))});

  fig('om-share',W=>{const F=[[5,'page 0',['trainer','worker 0','worker 1']],[6,'page 1',['trainer','worker 1']],[0,'page 1',['worker 0']],[4,'page 2',['trainer','worker 0','worker 1']],[2,'page 3',['trainer','worker 0','worker 1']]],x0=76,w=W-x0-1;let b='',y=1;
    F.forEach(([f,p,u])=>{b+=T(1,y+15,'frame '+f,{fs:13,w:700})+T(1,y+30,p,{fill:M});u.forEach((n,i)=>{const k=w/u.length;b+=rect(x0+i*k,y,k-3,34,mix(col(n),36),col(n))+mid(x0+i*k+(k-3)/2,y+15,k<76?n.replace('worker ','w. '):n,{fs:12})+mid(x0+i*k+(k-3)/2,y+29,u.length===1?'100':u.length===2?'50':'33.3',{w:700,fs:12})});y+=41});
    return svg(W,y,b,F.map(q=>'frame '+q[0]+': '+q[2].join(', ')).join('; '))});

  fig('om-whobars',W=>{const [a,b0,c,s,u]=D.who,cs=[P,W0,W1],mk=(n,i)=>({n:n,r:num(s[i])+' MB',parts:[a,b0,c].map((q,j)=>[q[i],cs[j]])});const r=bars(W,[mk('resident, added up',0),mk('proportional, added up',1),mk('own, added up',2),{n:'the container\'s account',r:num(u[0])+' MB',parts:[[u[0],K]]}],s[0],[['trainer',P],['worker 0',W0],['worker 1',W1]]);
    return svg(W,r.y,r.b,'Resident '+s[0]+' MB, proportional '+s[1]+' MB, own '+s[2]+' MB, container '+u[0]+' MB')});

  // ---- the account: one full container inside an outer group
  fig('om-account',W=>{const [o,f,s,k]=D.way[3],Q=[[o,P,'own data','cannot be dropped'],[s,N,'/dev/shm','cannot be dropped'],[k,M,'kernel','bookkeeping'],[f,K,'file copies','can be dropped']],x0=11,w=W-22,X=v=>v/524*w;let y=30,b=T(10,18,'an outer group may be around it',{fill:M}),x=x0;b+=T(x0,y+15,'the container: limit 524 MB',{fs:13,w:700});y+=26;
    Q.forEach(([v,c])=>{b+=rect(x,y,Math.max(3,X(v)-1),40,mix(c,42),c,{rx:2});if(X(v)>30)b+=mid(x+X(v)/2,y+25,v,{w:700,fs:13});x+=X(v)});b+=line(x0+w,y-6,x0+w,y+46,R,3);y+=58;
    Q.forEach(([v,c,n,t])=>{b+=rect(x0,y,13,13,mix(c,42),c,{rx:2})+T(x0+20,y+11,n+' '+v,{w:600})+T(W-11,y+11,t,{a:'end',fill:c===K?G:I});y+=21});b=rect(1,1,W-2,y+4,'none',L,{rx:8,d:1})+b;return svg(W,y+8,b,'Limit 524 MB: own data '+o+', /dev/shm '+s+', kernel '+k+', file copies '+f+'; only the file copies can be dropped')});

  // ---- the ninth page: four states of the eight frames
  const F0=['evaluator 1','notebook 0','trainer 3','evaluator 0','trainer 2','trainer 0','trainer 1','notebook 1'];
  const S=[{t:'The evaluator needs a frame; none is free',ch:{},tint:M},{t:'Case 1: drop a page that is also in a file',ch:{1:'evaluator 2'},out:'notebook\'s page 0: nothing to write, it is in the program\'s file',tint:K},{t:'Case 2: write an own page to swap',ch:{7:'evaluator 2'},out:'notebook\'s page 1: written to swap first',tint:N},{t:'Case 3: nothing can be taken; kill',ch:{2:'evaluator 2',4:'free',5:'free',6:'free'},out:'the trainer, four pages: killed, four frames back, one used at once',tint:R}];
  const dA=i=>{const el=$('om-dr-a'),W=RD.width(el),s=S[i];let b=rect(1,1,W-2,30,mix(s.tint,18),s.tint,{sw:1.6,c:'rd-new'})+T(10,21,s.t,{fs:W<340?12:13,w:700}),y=42;const cw=(W-2)/4;
    for(let f=0;f<8;f++){const v=s.ch[f]||F0[f],who=v.split(' ')[0],free=v==='free',x=1+(f%4)*cw,yy=y+Math.floor(f/4)*66,nw=!!s.ch[f]&&!free;b+=rect(x,yy,cw-5,60,free?'none':nw?'var(--hl)':mix(col(who),24),free?G:col(who),{d:free,sw:nw||free?2.6:1.2,c:nw?'rd-new':''})+T(x+7,yy+16,f,{w:700,fs:13})+T(x+7,yy+34,who,{fs:12})+(free?'':T(x+7,yy+50,'page '+v.split(' ')[1],{fs:12}))}
    y+=140;const q=para(1,y+8,i?'Gone: '+s.out+'.':'evaluator, address 250: page 2, no entry.',W-4,{fs:13});b+=q.b;el.innerHTML=svg(W,y+44,b,s.t+(s.out?': '+s.out:''))};
  const aA=RD.anim({card:'om-fig-a',ctl:'om-ctl-a',n:4,ms:5600,label:'Case of the ninth page',list:'om-sx-a',draw:dA});

  fig('om-way',W=>{const Q=['200 MB of its own','a file of 600 MB written','150 MB more of its own','100 MB in /dev/shm'],r=bars(W,D.way.map(([o,f,s,k],i)=>({n:(i+1)+' '+Q[i],limit:524,parts:[[o,P],[s,N],[k,M,''],[f,K]].filter(p=>p[0])})),534,[['own',P],['/dev/shm',N],['kernel',M],['file copies',K]]);const b=r.b+line(1,r.y+8,20,r.y+8,R,2.6)+T(26,r.y+12,'the limit, 524 MB');return svg(W,r.y+20,b,D.way.map((q,i)=>Q[i]+': own '+q[0]+', files '+q[1]+', /dev/shm '+q[2]).join('; '))})

  fig('om-pass',W=>{const [a,c]=D.passes,mx=2000,Q=[['600 MB, fits',a,G],['1,000 MB, with swap',c,R]];let b='',y=1;Q.forEach(([n,q,k])=>{b+=T(1,y+13,n,{fs:13,w:700});y+=20;q.slice(1).forEach(([ms,f],i)=>{const w=Math.max(2,ms/mx*(W-140));b+=T(1,y+13,'pass '+(i+2))+rect(52,y,w,18,mix(k,46),k,{rx:2})+T(58+w,y+13.5,num(ms)+' ms',{w:700});y+=23});y+=10});return svg(W,y-6,b,Q.map(q=>q[0]+': '+q[1].slice(1).map(x=>x[0]+' ms, '+x[1]+' major faults').join(', ')).join('; '))});

  fig('om-circle',W=>{const Q=[[0,1],[1,2],[2,3],[3,4],[4,0]],cw=Math.min(40,(W-150)/4),x0=86;let b=T(1,14,'needs',{w:700})+T(x0,14,'in the four frames',{w:700})+T(x0+4*cw+14,14,'goes',{w:700}),y=24;Q.forEach(([n,o])=>{b+=rect(1,y,40,28,mix(R,16),R)+mid(21,y+19,n,{fs:14,w:700});b+=arr(46,y+14,x0-6,y+14,M,1.8);for(let k=0;k<4;k++){const p=(o+k)%5;b+=rect(x0+k*cw,y,cw-4,28,mix(k?K:N,k?20:44),k?K:N,{sw:k?1.1:2})+mid(x0+k*cw+(cw-4)/2,y+19,p,{fs:14,w:600})}b+=T(x0+4*cw+18,y+19,o,{fs:14,w:700,fill:R});y+=34});const q=para(1,y+12,'What goes in one row is needed in the next.',W-4,{fs:13});return svg(W,y+q.h+4,b+q.b,'Pages in memory before each access and the page thrown out: '+Q.map(q=>'needs '+q[0]+', '+q[1]+' goes').join('; '))});

  fig('om-promise',W=>{const r=bars(W,[{n:'promised to one program',r:'150 GB',parts:[[50,P,'50'],[50,P,'50'],[50,P,'50']]},{n:'memory and swap of the PC',r:'67 GB',parts:[[67,M,'']]},{n:'the container\'s limit',r:'0.5 GB',parts:[[.5,R,'']]},{n:'in use',r:'0.02 GB',parts:[[.02,G,'']]}],150);return svg(W,r.y-8,r.b,'Promised 150 GB, machine 67 GB, limit 0.5 GB, in use 0.02 GB')});

  fig('om-score',W=>{const mk=(t,s,adj)=>[{h:t}].concat(Object.keys(s).map(n=>({n:n,v:s[n],a:n==='worker'?adj:0,top:s[n]===Math.max(...Object.values(s))}))),mx=150000,x0=70;let b='',y=1;mk('no corrections',D.s0,0).concat(mk('worker: correction 500',D.s5,D.adj)).forEach(q=>{if(q.h){b+=T(1,y+13,q.h,{fs:13,w:700});y+=20;return}const X=v=>v/mx*(W-x0-86),base=q.v-q.a;b+=T(1,y+15,q.n)+rect(x0,y,X(base),21,mix(col(q.n),50),col(q.n),{rx:2});if(q.a)b+=rect(x0+X(base),y,X(q.a),21,mix(col(q.n),14),col(q.n),{rx:2,d:1});b+=T(x0+X(q.v)+6,y+15,Math.round(q.v/1000)+(q.top?' killed':''),{w:700,fill:q.top?R:I});y+=27;if(q.n==='notebook')y+=10});
    return svg(W,y-8,b,'Points, no corrections: '+Object.entries(D.s0).map(q=>q.join(' ')).join(', ')+'; with 500 for the worker: '+Object.entries(D.s5).map(q=>q.join(' ')).join(', '))});

  fig('om-limits',W=>{const g=14,w=(W-g-2)/2;let b='';const box=(x,n,y,on)=>rect(x,y,w-28,24,on?mix(R,22):mix(M,10),on?R:M,{sw:on?1.8:1})+mid(x+(w-28)/2,y+16.5,n,{w:on?700:400,fs:12});
    [[1,'the machine is full',1],[1+w+g,'a group is full',0]].forEach(([x,t,m])=>{b+=T(x,14,t,{fs:13,w:700});b+=rect(x,22,w,170,'none',m?R:L,{rx:8,sw:m?3:1.4});b+=box(x+14,'notebook',34,m)+box(x+14,'others',62,m);b+=rect(x+7,94,w-14,90,'none',m?L:R,{rx:6,sw:m?1.4:3,d:m})+T(x+14,109,'the job\'s group',{fs:12,fill:M})+box(x+14,'trainer',116,1)+box(x+14,'worker 0',146,1)});
    b+=rect(1,204,12,12,mix(R,22),R,{rx:2})+T(19,214.5,'can be chosen')+line(118,210,138,210,R,3)+T(144,214.5,'the limit that was hit');return svg(W,222,b,'Machine full: notebook, others, trainer and worker 0 can be chosen. Group full: only trainer and worker 0')});

  fig('om-tree',W=>{const w=(W-2)*.44,x2=W-w-1;let b='',y=1;const q=(t,c)=>{const p=para(1+w/2,0,t,w-14,{});const Q=OSW.wrap(t,w-14,12.5),h=Q.length*17+16;b+=rect(1,y,w,h,mix(c,16),c,{sw:1.6});Q.forEach((s,i)=>b+=mid(1+w/2,y+21+i*17,s,{fs:12.5,w:600}));return h};
    const a=(t,c,yy)=>{const Q=OSW.wrap(t,w-14,12.5),h=Q.length*17+14;b+=rect(x2,yy,w,h,mix(c,16),c);Q.forEach((s,i)=>b+=T(x2+8,yy+19+i*17,s,{fs:12.5}));return h};
    [['exit code 137: is oom_kill 0?','not the kernel\'s OOM killer: somebody sent KILL','yes',M],['is oom 0?','the machine or an outer group was full: look at the node\'s log','yes',N],['does the memory stop growing?','leak: find what is kept','no',R]].forEach(([t,r,e,c],i)=>{const h=q(t,K),ha=a(r,c,y),mx=Math.max(h,ha);b+=arr(w+4,y+h/2,x2-3,y+h/2,I,2)+mid((w+x2)/2,y+h/2-7,e,{w:700});b+=arr(1+w/2,y+h+3,1+w/2,y+mx+27,I,2)+T(8+w/2,y+Math.max(h,mx)+19,i===2?'yes':'no',{w:700});y+=mx+30});
    const h=q('too big for its limit: need less, or ask for more',G);return svg(W,y+h+3,b,'137. oom_kill 0: somebody sent KILL. Otherwise oom 0: the machine or an outer group. Otherwise the own limit: if the growth does not stop, a leak; if it stops, the job is too big')});

  fig('om-grow',W=>{const x0=42,x9=W-12,H=250,y0=H-40,X=v=>x0+v/300*(x9-x0),Y=v=>14+(1-v/1600)*(y0-14);let b='';[0,500,1000,1500].forEach(v=>{b+=line(x0,Y(v),x9,Y(v),L)+T(x0-6,Y(v)+4,num(v),{a:'end',fill:M})});[0,100,200,300].forEach(v=>b+=mid(Math.min(X(v),W-13),y0+17,v,{fill:M}));
    [['item',P],['sum',R],['buffer',G]].forEach(([k,c])=>{const q=D.leak[k];b+='<path d="'+q.map((v,i)=>(i?'L':'M')+r1(X(D.steps[i]))+' '+r1(Y(v))).join('')+'" fill="none" stroke="'+c+'" stroke-width="2.6"/>'+q.map((v,i)=>'<circle cx="'+r1(X(D.steps[i]))+'" cy="'+r1(Y(v))+'" r="3.6" fill="'+c+'"/>').join('')});
    b+=T(X(198),Y(1190),'B: keeps every step',{a:'end',w:700,fill:R})+T(x9,Y(389)-9,'C: stops at 389',{a:'end',w:700,fill:G})+T(x9,Y(265)+18,'A: flat',{a:'end',w:700,fill:P})+T(x0+4,12,'MB',{fill:M})+mid((x0+x9)/2,H-5,'steps',{fill:M});
    return svg(W,H,b,'Resident MB. A: '+D.leak.item.join(', ')+'. B: '+D.leak.sum.join(', ')+'. C: '+D.leak.buffer.join(', '))});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw()});
})();
