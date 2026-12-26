// ---- Lesson figures (Reading tab). Data: window.SD, written by build_lesson.py from runs16/ ----
(function(){
const D=window.SD,$=id=>document.getElementById(id),num=n=>Math.round(n).toLocaleString('en-US'),soft=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))';
const legend=a=>'<div class="sd-lg">'+a.map(x=>'<span><i style="background:'+x[0]+'"></i>'+x[1]+'</span>').join('')+'</div>';
const R=(x,y,w,h,f,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+f+'" '+(o||'')+'/>';
const T=(x,y,s,o)=>RD.t(x,y,s,Object.assign({fs:12.5,fill:'var(--ink)'},o||{})),L=(x1,y1,x2,y2,o)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" '+(o||'stroke="var(--line)"')+'/>';
const box=(x,y,w,h,c,a,b)=>R(x,y,w,h,soft(c,14),'rx="7" stroke="var('+c+')"')+T(x+w/2,y+h/2+(b?-3:4),a,{a:'middle',w:600})+(b?T(x+w/2,y+h/2+13,b,{a:'middle',fs:12,fill:'var(--mute)'}):'');
const arr=(x1,x2,y,c)=>L(x1,y,x2-(x2>x1?7:-7),y,'stroke="var('+(c||'--mute')+')" stroke-width="2"')+(x2>x1?'<path d="M'+(x2-8)+' '+(y-5)+'L'+x2+' '+y+'L'+(x2-8)+' '+(y+5)+'z"':'<path d="M'+(x2+8)+' '+(y-5)+'L'+x2+' '+y+'L'+(x2+8)+' '+(y+5)+'z"')+' fill="var('+(c||'--mute')+')"/>';
const both=f=>{f();RD.onRender(f);RD.onResize(f)};
// 1. the lines on the pipe, in six steps
(function(){const b=$('sd-wirebox');if(!b)return;const q=[...b.children].slice(1),st=[0,1,1,2,3,4,4,4,4,5];
  RD.anim({card:'sd-wire-card',ctl:'sd-wire-ctl',n:6,ms:4800,label:'Step',list:'sx-wire',draw:k=>q.forEach((d,i)=>{d.classList.toggle('later',st[i]>k);d.classList.toggle('hot',st[i]===k)})})})();
// 2. one call, two ways
both(()=>{const el=$('sd-toolfig');if(!el)return;const W=RD.width(el),g=22,w=(W-4-2*g)/3,x=[2,2+w+g,2+2*(w+g)];
  const row=(y,t,a,b,c)=>T(2,y,t,{w:600,fs:13})+box(x[0],y+10,w,48,'--c4',a[0],a[1])+arr(x[0]+w,x[1],y+34)+box(x[1],y+10,w,48,b[2],b[0],b[1])+arr(x[1]+w,x[2],y+34)+box(x[2],y+10,w,48,c[2],c[0],c[1]);
  el.innerHTML=RD.svg(W,170,row(14,'run_command, a tool of yours',['the child','asks'],['your program','act()','--c1'],['sandbox','finch\'s','--good'])+row(104,'Bash, a tool of Claude Code',['the child','has the call'],['the child','runs it','--c4'],['computer','no wall','--bad']),'A tool of yours runs in your program and its sandbox; a tool of Claude Code runs in the child')});
// 3. four first requests
both(()=>{const el=$('sd-frontfig');if(!el)return;const W=RD.width(el),mx=Math.max(...D.front.map(r=>r[1]+r[2]+r[3])),sc=(W-62)/mx,C=['--c4','--c6','--c5'],N={'nothing set':'nothing set','nothing from this computer':'nothing from this computer','the preset':'the same, with Claude Code\'s text','mend.py':'program A'};let s='';
  D.front.forEach((r,i)=>{const y=i*50+14;let x=2;s+=T(2,y,N[r[0]]);[1,2,3].forEach(k=>{s+=R(x,y+6,r[k]*sc,20,soft(C[k-1],66));x+=r[k]*sc});s+=T(x+6,y+21,num(r[1]+r[2]+r[3]),{w:600})});
  el.innerHTML=RD.svg(W,196,s,'Characters in the first request: '+D.front.map(r=>r[0]+' '+num(r[1]+r[2]+r[3])).join(', '))+legend([[soft('--c4',66),'standing text'],[soft('--c6',66),'descriptions of tools'],[soft('--c5',66),'notes and task']])});
// 6. two runs, reply by reply
both(()=>{const el=$('sd-turnfig');if(!el)return;const W=RD.width(el),g=10,w=(W-4-2*g)/3,x=i=>2+i*(w+g);
  const b=(i,y,a,l,o)=>R(x(i),y,w,58,o?'none':soft('--c4',12),'rx="7" stroke="var('+(o?'--mute':'--c4')+')"'+(o?' stroke-dasharray="4 4"':''))+T(x(i)+w/2,y+18,a,{a:'middle',w:600,fill:o?'var(--mute)':'var(--ink)'})+l.map((t,k)=>T(x(i)+w/2,y+34+k*15,t,{a:'middle',fs:12,fill:'var(--mute)'})).join('');
  el.innerHTML=RD.svg(W,196,T(2,14,'no stop: success',{w:600,fs:13})+b(0,22,'reply 1',['look'])+b(1,22,'reply 2',['repair','test'])+b(2,22,'reply 3',['"I fixed ..."'])+T(2,110,'limit 2: error_max_turns',{w:600,fs:13})+b(0,118,'reply 1',['look'])+b(1,118,'reply 2',['repair','test'])+b(2,118,'reply 3',['missing'],true)+T(2,192,'File repaired and 46 tests passed in both.',{fs:12.5,fill:'var(--mute)'}),'With the limit the third reply is missing; the repair is done in both runs')});
// 7. twelve runs, two questions
both(()=>{const el=$('sd-succfig');if(!el)return;const W=RD.width(el),l=92,cw=(W-l-2)/2,rh=74;let s=T(l+cw/2,14,'repaired',{a:'middle',w:600})+T(l+cw*1.5,14,'not repaired',{a:'middle',w:600});
  [[true,'success'],[false,'an error']].forEach((r,i)=>{const y=24+i*rh;s+=T(2,y+rh/2-6,'the report:',{fs:12,fill:'var(--mute)'})+T(2,y+rh/2+11,r[1],{w:600});[true,false].forEach((f,j)=>{const n=D.runs.filter(a=>a[1]===r[0]&&a[2]===f),odd=r[0]!==f;s+=R(l+j*cw+2,y+2,cw-4,rh-4,n.length?soft(odd?'--bad':'--good',12):'var(--soft)','rx="7"');n.forEach((a,k)=>s+='<circle cx="'+(l+j*cw+cw/2+(k-(n.length-1)/2)*21).toFixed(1)+'" cy="'+(y+28)+'" r="7.5" fill="var('+(odd?'--bad':'--good')+')"/>');s+=T(l+j*cw+cw/2,y+58,n.length+(n.length===1?' run':' runs'),{a:'middle',fs:12.5})})});
  el.innerHTML=RD.svg(W,176,s,'success: 5 repaired, 3 not; error: 4 repaired, 0 not')+legend([['var(--good)','the word fits the work'],['var(--bad)','it does not']])});
// 8. what is in the file, and when
both(()=>{const el=$('sd-savefig');if(!el)return;const box=el.closest('details');if(box&&!box.dataset.w){box.dataset.w=1;box.addEventListener('toggle',()=>dispatchEvent(new Event('resize')))}const W=RD.width(el),X=f=>8+f*(W-16),y=78;
  const tick=(f,c)=>L(X(f),y-7,X(f),y+7,'stroke="var('+c+')" stroke-width="2.4"'),cross=(f)=>'<path d="M'+(X(f)-6)+' '+(y-6)+'L'+(X(f)+6)+' '+(y+6)+'M'+(X(f)+6)+' '+(y-6)+'L'+(X(f)-6)+' '+(y+6)+'" stroke="var(--bad)" stroke-width="3"/>';
  let s=T(2,14,'in the world',{fs:12,fill:'var(--mute)'})+R(X(.2),22,X(.8)-X(.2),24,soft('--c1',18),'rx="6" stroke="var(--c1)"')+T(X(.32),38,'the tool runs',{a:'middle',fs:12})+L(X(.6),20,X(.6),48,'stroke="var(--c1)" stroke-width="3"')+T(X(.6),14,'message sent',{a:'middle',w:600})+L(X(0),y,X(1),y,'stroke="var(--mute)" stroke-width="1.5"')+tick(.12,'--good')+tick(.42,'--c4')+tick(.92,'--dim')+cross(.52)+cross(.68)+T(X(.6),y+24,'killed: before, after',{a:'middle',fs:12,fill:'var(--bad)'});
  s+=T(2,126,'in the file',{fs:12,fill:'var(--mute)'})+[['--good','first','"this call begins now": send_message'],['--c4','0.1 s later','the model\'s reply with the call'],['--dim','at the end','the result; not written if killed']].map((r,i)=>R(2,134+i*30,9,22,'var('+r[0]+')','rx="2"')+T(18,149+i*30,r[1],{w:600})+T(100,149+i*30,r[2])).join('');
  el.innerHTML=RD.svg(W,226,s,'The note is in the file before the tool runs; the reply a tenth of a second later; the result only at the end')});
})();
