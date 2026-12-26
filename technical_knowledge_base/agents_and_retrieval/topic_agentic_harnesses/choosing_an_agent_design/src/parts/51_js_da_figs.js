// ---- Figures of the Reading tab. Data: window.DA (section 2), written by build_lesson.py from facts.py ----
(function(){
const D=window.DA,$=id=>document.getElementById(id),soft=(c,p)=>'color-mix(in srgb,var('+c+') '+p+'%,var(--card))';
const R=(x,y,w,h,f,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" fill="'+f+'" '+(o||'')+'/>';
const T=(x,y,s,o)=>RD.t(x.toFixed(1),y.toFixed(1),s,Object.assign({fs:12.5,fill:'var(--ink)'},o||{})),L=(x1,y1,x2,y2,o)=>'<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" '+(o||'stroke="var(--line)"')+'/>';
const both=f=>{f();RD.onRender(f);RD.onResize(f)};
// 1. the whole agent; a part is lit from its step on, and ringed at its step
let step=0;
const MAP=()=>{const el=$('da-mapfig');if(!el)return;const W=RD.width(el),k=step,g=34,w=(W-4-g)/2,xl=2,xr=2+w+g,fs=W<360?11.5:12.5;let s='';
  const box=(x,y,bw,h,c,st,t,sub)=>{const on=k===st,seen=k>=st;return '<g opacity="'+(seen?1:.38)+'">'+R(x,y,bw,h,soft(c,on?24:9),'rx="8" stroke="var('+c+')" stroke-width="'+(on?2.6:1.2)+'"')+T(x+bw/2,y+19,t,{a:'middle',w:650,fs:fs+.5})+sub.map((q,i)=>T(x+bw/2,y+36+i*15,q,{a:'middle',fs:fs-.5,fill:'var(--mute)'})).join('')+'</g>'};
  const head=(x,y,d)=>'<path d="'+{d:'M'+(x-5)+' '+(y-8)+'L'+x+' '+y+'L'+(x+5)+' '+(y-8),u:'M'+(x-5)+' '+(y+8)+'L'+x+' '+y+'L'+(x+5)+' '+(y+8),l:'M'+(x+8)+' '+(y-5)+'L'+x+' '+y+'L'+(x+8)+' '+(y+5)}[d]+'z" fill="var(--mute)"/>',ln='stroke="var(--mute)" stroke-width="2"',cl=xl+w/2,cr=xr+w/2;
  s+=box(xl,2,W-4,62,'--c1',0,'Window: all that the model sees',['standing text, tools, task, calls and results (L6)','full? sum up, or take notes (L7)']);
  s+=L(cr,64,cr,84,ln)+head(cr,90,'d')+box(xr,90,w,58,'--c4',1,'Model',['writes a call (L1)','or only text']);
  s+=L(cr,148,cr,168,ln)+head(cr,174,'d')+box(xr,174,w,58,'--c5',2,'Gate',['yes, ask, or no (L10)','foreign text? (L11)']);
  s+=L(xr,203,xl+w+7,203,ln)+head(xl+w,203,'l')+box(xl,174,w,58,'--good',3,'Tools in a box',['read, change, run','(L3, L4; box: L10)']);
  s+=L(cl,174,cl,154,ln)+head(cl,148,'u')+box(xl,90,w,58,'--c3',4,'Result',['cut to size (L6)','looked through (L12)']);
  s+=L(cl,90,cl,70,ln)+head(cl,64,'u');
  s+=box(xl,250,W-4,47,'--bad',5,'The end: "done" is checked (L5)',['limits on calls, tokens and time stop the rest (L2)']);
  s+=box(xl,309,W-4,47,'--c2',6,'On the disk',['a record of each step (L13), the saved state (L14)']);
  s+=box(xl,368,W-4,77,'--c6',7,'Around many runs',['fixed steps (L8), several agents (L9)','finished loops and libraries (L15, L16, L17)','gateway (L18), a clock (L19), training (L20)']);
  el.innerHTML=RD.svg(W,448,s,'finch with all its parts: window, model, gate, tools in a box, result; below, the end, the disk, and what stands around many runs')};
if($('da-map-card')){RD.anim({card:'da-map-card',ctl:'da-map-ctl',n:8,ms:5200,label:'Step',list:'sx-map',draw:i=>{step=i;MAP()}});RD.onResize(MAP)}
// 2. eight comparisons, each as its own pair: ring = without, arrow = with; the grey band is how far equal batches lay apart
both(()=>{const el=$('da-dots');if(!el)return;const W=RD.width(el),x0=8,X=v=>x0+v/112*(W-x0-14),C={'more':'--good','cannot tell':'--mute','fewer':'--bad'};let y=4,s='';
  D.rows.forEach((r,i)=>{const n=r[3].length,h=24+n*20,c='var('+C[r[0]]+')',first=!i||(r[0]==='cannot tell')!==(D.rows[i-1][0]==='cannot tell');
    if(first){s+=T(0,y+13,r[0]==='cannot tell'?'we cannot tell':'a gain or a loss',{w:650,fs:12.5,fill:'var(--mute)'});y+=22}
    s+=T(x0,y+13,r[1],{fs:13});
    r[3].forEach((p,k)=>{const q=y+28+k*20,a=X(p[0]),b=X(p[1]),d=Math.sign(b-a);
      s+=R(X(p[0]-r[4]),q-8,X(p[0]+r[4])-X(p[0]-r[4]),16,soft('--mute',20),'rx="3"');
      s+=L(a+d*5,q,b-d*3,q,'stroke="'+c+'" stroke-width="2.4"')+'<path d="M'+b.toFixed(1)+' '+q+'l'+(-d*8)+' -5v10z" fill="'+c+'"/><circle cx="'+a.toFixed(1)+'" cy="'+q+'" r="4.5" fill="var(--card)" stroke="'+c+'" stroke-width="2"/>';
      const bl=X(p[0]-r[4]),br=X(p[0]+r[4]),lo=Math.min(a-5,b,bl),hi=Math.max(a+5,b,br);s+=T(lo-5,q+4,d>0?p[0]:p[1],{a:'end',fs:12,w:d>0?400:650})+T(hi+5,q+4,d>0?p[1]:p[0],{fs:12,w:d>0?650:400})});
    y+=h+6});
  el.innerHTML=RD.svg(W,y,s,'Solved of 100, without and with: '+D.rows.map(r=>r[1].replace(/"/g,'')+' '+r[3].map(p=>p.join(' to ')).join(' and ')+', '+(r[0]==='cannot tell'?'cannot tell':'a gain or a loss')).join('; '))});
// 3. four designs
both(()=>{const el=$('da-forms');if(!el)return;const W=RD.width(el),rows=[['One reply','you: there is only one',31,'--c1'],['Fixed path','you, before the start',44,'--c3'],['Free loop','the model, after each result',108,'--c4'],['Several agents','several models, side by side',null,'--c5']],sc=(W-60)/140;let s='';
  rows.forEach((r,i)=>{const y=6+i*62;s+=T(2,y+12,r[0],{w:650,fs:13.5})+T(2,y+29,'next step chosen by '+r[1],{fs:12.5,fill:'var(--mute)'});
    s+=r[2]?R(2,y+36,r[2]*sc,14,'var('+r[3]+')','rx="3"')+T(2+r[2]*sc+7,y+48,r[2],{w:650}):T(2,y+48,'not run on these 230 tries',{fs:12.5,fill:'var(--mute)'})});
  el.innerHTML=RD.svg(W,254,s,'Solved of 230: one reply 31, fixed path 44, free loop 108')});
// 6a. Polar: one small model, four harnesses
both(()=>{const el=$('da-pol');if(!el)return;const W=RD.width(el),x0=98,q=(W-x0-44)/40;let s='';
  [['Codex',3.8,'--bad'],['Claude Code',29.8,'--c3'],['Pi',34.2,'--c3'],['Qwen Code',34.6,'--c3']].forEach((r,i)=>{const y=4+i*34;s+=T(2,y+17,r[0])+R(x0,y+2,r[1]*q,22,soft(r[2],70),'rx="3"')+T(x0+r[1]*q+7,y+18,r[1],{w:650})});
  el.innerHTML=RD.svg(W,140,s,'Solved of 100: Codex 3.8, Claude Code 29.8, Pi 34.2, Qwen Code 34.6')});
{const d=$('da-two');if(d)d.addEventListener('toggle',()=>{if(d.open)window.dispatchEvent(new Event('resize'))})}
// 6b. model or harness (closed box)
both(()=>{const el=$('da-mh');if(!el)return;const W=RD.width(el),x0=94,sw=(W-x0-46)/19;let s=T(2,14,'Solved tasks: how far apart, in points',{w:650});
  [['harnesses',1.8,0,3.8,'--c3'],['models',15.9,13,18.7,'--c4']].forEach((r,i)=>{const y=24+i*28;s+=T(2,y+14,r[0])+R(x0,y+2,r[1]*sw,16,soft(r[4],70),'rx="3"')+L(x0+r[2]*sw,y+10,x0+r[3]*sw,y+10,'stroke="var(--ink)" stroke-width="1.6"')+T(x0+r[3]*sw+7,y+14,r[1],{w:650})});
  s+=T(2,104,'Price of a task: by what factor',{w:650});const pw=(W-x0-46)/3;
  [['harnesses',1.5,'--c3'],['models',3,'--c4']].forEach((r,i)=>{const y=114+i*28;s+=T(2,y+14,r[0])+R(x0,y+2,r[1]*pw,16,soft(r[2],70),'rx="3"')+T(x0+r[1]*pw+7,y+14,'\u00d7'+r[1].toFixed(1),{w:650})});
  s+=L(0,184,W,184)+T(2,206,'Old results managed, or not: points gained',{w:650});const gw=(W-x0-46)/24,z=x0+6*gw;
  s+=L(z,214,z,302,'stroke="var(--mute)"');[['20,480',17.2,10.7,23.7],['43,008',6.5,.6,13],['262,144',-.6,-5.9,4.7]].forEach((r,i)=>{const y=216+i*28,c=r[2]>0?'--good':'--mute',q=(W-x0-46-6*gw)/24,X=v=>z+v*q;s+=T(2,y+14,r[0])+L(X(r[2]),y+10,X(r[3]),y+10,'stroke="var('+c+')" stroke-width="2"')+'<circle cx="'+X(r[1]).toFixed(1)+'" cy="'+(y+10)+'" r="5" fill="var('+c+')"/>'+T(X(r[3])+8,y+14,(r[1]>0?'+':'\u2212')+Math.abs(r[1]),{w:650})});
  s+=T(2,318,'window, in tokens; the middle line: no difference',{fs:12,fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,324,s,'Success varies 1.8 points between harnesses and 15.9 between models; price by 1.5 and 3.0; managing old results brings 17.2 points at 20,480 tokens, 6.5 at 43,008, none at 262,144')});
// 4. the chooser: only the rules of the table
(function(){const root=$('da-qs');if(!root)return;
  const Q=[['j','Who can say whether a result is right?',[['a program','p'],['a person','h'],['nobody yet','n']]],['s','The steps of the job',[['none: one answer','o'],['always the same','f'],['differ each time','l']]],['t','What can it touch?',[['a copy','c'],['real things, can be undone','r'],['cannot be undone','x']]],['w','Who writes what it reads?',[['only we','u'],['strangers too','s']]],['p','Who is there while it runs?',[['a person','y'],['nobody','z']]],['n','One run lasts',[['minutes','m'],['hours, or it waits','g']]]];
  const PRE={a:{j:'p',s:'l',t:'c',w:'u',p:'y',n:'m'},b:{j:'h',s:'f',t:'x',w:'s',p:'y',n:'m'},c:{j:'p',s:'f',t:'r',w:'s',p:'z',n:'g'}};let A=Object.assign({},PRE.a);
  root.innerHTML=Q.map(q=>'<div class="da-qrow"><div class="q" id="da-q-'+q[0]+'">'+q[1]+'</div><div class="seg" role="group" aria-labelledby="da-q-'+q[0]+'" data-q="'+q[0]+'">'+q[2].map(o=>'<button data-m="'+o[1]+'">'+o[0]+'</button>').join('')+'</div></div>').join('');
  const rules=a=>{const now=[],later=[];
    now.push(a.j==='p'?'<b>The judge:</b> the program checks every result':a.j==='h'?'<b>The judge:</b> a person compares twenty results with a written rule':'<b>First of all a judge.</b> Collect twenty examples and write down what "right" means. What follows comes after that');
    now.push(a.s==='o'?'<b>One reply.</b> No agent':a.s==='f'?'<b>A fixed path,</b> with the model only where text must be understood, and limits on tokens and time':'<b>A free loop</b> with two or three tools, and limits on calls, tokens and time');
    if(a.t==='c')now.push(a.s==='l'?'<b>A box</b> without network, on a copy; look at the change before it counts':'<b>Work on a copy;</b> look at it before it counts');
    if(a.t==='r')now.push(a.p==='y'?'<b>A wall</b> round everything else, and a question before each real change':'<b>A wall</b> round everything else. Small changes inside a rule in code; the rest waits for a person');
    if(a.t==='x')now.push('<b>A wall</b> round the commands, and <b>take the dangerous tool away.</b> The model writes a draft; '+(a.p==='y'?'a person acts':'it waits until a person acts'));
    if(a.w==='s')now.push('<b>Foreign text:</b> never together with private data and a way out. Take one of the three away');
    if(a.p==='z')now.push('<b>Nobody to ask:</b> what would ask must refuse or wait; a report in the morning');
    if(a.n==='g')now.push('<b>Saved steps,</b> and a key for each action');
    now.push('<b>A record</b> of every step');
    if(a.s!=='l')later.push('the free loop');if(a.w!=='s')later.push('rules against foreign text (check that nothing comes from outside)');if(a.n!=='g')later.push('saved steps');later.push(a.n==='g'&&a.s==='l'?'a summary for the full window: likely soon, watch the records':'a summary for the full window');later.push('memory','a gateway','more agents','training');return [now,later]};
  const draw=()=>{root.querySelectorAll('.seg').forEach(g=>g.querySelectorAll('button').forEach(b=>{const on=A[g.dataset.q]===b.dataset.m;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)}));
    document.querySelectorAll('#da-pre button').forEach(b=>{const p=PRE[b.dataset.j],on=Object.keys(p).every(k=>p[k]===A[k]);b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
    const r=rules(A);$('da-out').innerHTML='<div class="da-h">Build now, in this order</div><ol>'+r[0].map(x=>'<li>'+x+'</li>').join('')+'</ol><div class="da-h">Leave out until a record asks for it</div><p>'+r[1].join('; ')+'.</p>'};
  root.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;A[b.parentNode.dataset.q]=b.dataset.m;draw()});
  $('da-pre').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;A=Object.assign({},PRE[b.dataset.j]);draw()});window.DA_RULES=rules;draw()})();
})();
