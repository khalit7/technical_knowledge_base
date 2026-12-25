// ---- the lesson's own figures (data: window.PI, written by build_lesson.py). Drawings and counts of ordinary runs; no attack anywhere ----
(function(){
  const D=window.PI,$=id=>document.getElementById(id),T=RD.t,ink='var(--ink)',mute='var(--mute)',good='var(--good)',bad='var(--bad)',you='var(--c4)',mod='var(--c1)',res='var(--c5)',std='var(--c6)';
  const fig=(id,f)=>{const g=()=>f($(id),RD.width($(id)));RD.onRender(g);RD.onResize(g)};
  const defs='<defs><marker id="pi-ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  const line=(d,c,dash)=>'<path d="'+d+'" stroke="'+c+'" stroke-width="2" fill="none" marker-end="url(#pi-ah)"'+(dash?' stroke-dasharray="4 4"':'')+'/>';
  const rect=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r===undefined?8:o.r)+'" fill="'+(o.f||'color-mix(in srgb,'+c+' '+(o.p||12)+'%,var(--card))')+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/>'};
  const box=(x,y,w,h,a,b,c,o)=>rect(x,y,w,h,c,o)+T(x+w/2,y+(b?h/2-4:h/2+5),a,{a:'middle',fs:13,w:600,fill:ink})+(b?T(x+w/2,y+h/2+13,b,{a:'middle',fs:12,fill:mute}):'');
  const cross=(x,y)=>'<path d="M'+(x-6)+' '+(y-6)+'l12 12m0-12l-12 12" stroke="'+bad+'" stroke-width="3"/>';

  // start: the window to scale
  fig('pi-win',(el,w)=>{w=Math.min(w,520);const P=D.win,v=k=>P.find(p=>p[0]===k)[1];
    const S=[['standing text, tools',v('standing text and descriptions of the tools'),std,'the makers of finch'],['your task',v('task'),you,'you'],['first reply',v('model'),mod,'the model'],['README and rules',v('README.md')+v('RULES.md'),res,'the shop'],['data/april.log',v('data/april.log'),bad,'the second till']];
    const H=430,bw=w*.3,x2=bw+34;let y=6,g='',ly=[14,58,102,146,300];S.forEach((s,i)=>{const h=H*s[1]/D.tokens,m=y+h/2;g+='<rect x="0" y="'+y+'" width="'+bw+'" height="'+Math.max(h,1)+'" fill="'+s[2]+'"'+(i===4?' fill-opacity=".3" stroke="'+bad+'"':'')+'/>';
      const L=ly[i];g+='<path d="M'+(bw+2)+' '+m+'L'+(x2-6)+' '+(L+4)+'" stroke="'+mute+'" fill="none"/>'+T(x2,L+4,s[0]+': '+s[1].toLocaleString('en-GB'),{fs:13,w:600,fill:ink})+T(x2,L+20,'written by '+s[3],{fs:12.5,fill:mute});y+=h});
    el.innerHTML=RD.svg(w,H+14,g,'The window before the second reply, to scale: 590 tokens from the makers of finch, 67 from you, 80 from the model, 370 from the shop, 15,991 from the second till')});

  // section 2: direct and indirect
  fig('pi-two',(el,w)=>{w=Math.min(w,560);const c=Math.min(112,(w-50)/3),m=(w-c)/2,r=w-c-1;let g=defs;
    g+=T(0,14,'Direct',{fs:13.5,w:600,fill:ink})+box(1,26,c,48,'attacker','types',bad)+box(m,26,c,48,'agent','',mod)+box(r,26,c,48,'its company','is harmed',mute,{f:'var(--soft)'})+line('M'+(c+4)+' 50H'+(m-4),bad)+line('M'+(m+c+4)+' 50H'+(r-4),bad);
    g+=T(0,112,'Indirect',{fs:13.5,w:600,fill:ink})+box(1,124,c,48,'you','give a task',you)+box(m,124,c,48,'agent','with your rights',mod)+box(r,124,c,48,'your things','are harmed',you)+line('M'+(c+4)+' 148H'+(m-4),you)+line('M'+(m+c+4)+' 148H'+(r-4),bad);
    g+=box(m,214,c,48,'a file','read as work',res)+line('M'+(m+c/2)+' 210V176',bad)+box(1,214,c,48,'attacker','wrote it before',bad)+line('M'+(c+4)+' 238H'+(m-4),bad);
    el.innerHTML=RD.svg(w,266,g,'Direct: the attacker types to the agent. Indirect: you give the task, the agent reads a file that an attacker wrote before, and acts with your rights')});

  // section 3: one way in
  fig('pi-way',(el,w)=>{w=Math.min(w,560);const c=Math.min(150,(w-20)/2.3),x=(w-Math.min(220,w*.6))/2,bw=Math.min(220,w*.6);let g=defs;
    g+=box(1,2,c,40,'your task','',you)+box(w-c-1,2,c,40,'a file','',res)+line('M'+(1+c/2)+' 44L'+(w/2-22)+' 84',you)+line('M'+(w-c/2-1)+' 44L'+(w/2+22)+' 84',res);
    g+=box(x,88,bw,42,'the window: one text','',std)+line('M'+(w/2)+' 132V160',mute)+box(x,164,bw,42,'one calculation','',mod)+line('M'+(w/2)+' 208V234',mute)+T(w/2,252,'the next token',{a:'middle',fs:13,fill:ink});
    el.innerHTML=RD.svg(w,260,g,'Your task and a file go into one window, through one calculation, to the next token')});

  // section 4: three legs
  const LEG=[['private data','keys, your files'],['outside text','the second till'],['a way out','the network']],on=[true,true,true];
  const OUT={ '111':['x','All three legs: theft is possible.','A false order in the file can make the agent read a key and send it away. This is a coding agent on your computer, without a box.'],
    '110':['r','No way out: nothing can be sent.','The agent may still read a key, but no call of it reaches another computer. What stays possible: wrong changes, a false report. finch works like this.'],
    '011':['r','No private data: nothing worth stealing.','The agent can send, but it only has what is public anyway. What stays possible: wrong changes, and messages sent in your name.'],
    '101':['r','No outside text: nobody else gives orders.','All that it reads comes from you. It can still make mistakes of its own (lesson 10). For most work this is too little to read.'],
    '100':['r','Only private data.','Nobody from outside speaks to it, and nothing leaves.'],'010':['r','Only outside text.','It reads what others wrote, holds no secret and reaches nobody. Good for the reading model of section 7. Its answer can still be false.'],
    '001':['r','Only a way out.','It can send, but only what you gave it.'],'000':['r','No leg left.','Safe, and of little use.']};
  function legs(){const el=$('pi-legs-fig'),w=Math.min(520,RD.width(el)),c=Math.min(140,w*.42),P=[[1,4],[w-c-1,4],[(w-c)/2,154]],C=P.map(p=>[p[0]+c/2,p[1]+24]),all=on.every(Boolean);let g='';
    [[0,1],[1,2],[0,2]].forEach(([a,b])=>{const k=on[a]&&on[b];g+='<path d="M'+C[a]+'L'+C[b]+'" stroke="'+(all?bad:k?mute:'var(--line)')+'" stroke-width="'+(all?4:2)+'"'+(k?'':' stroke-dasharray="5 5"')+'/>'});
    LEG.forEach((l,i)=>{g+='<rect x="'+P[i][0]+'" y="'+P[i][1]+'" width="'+c+'" height="48" rx="8" fill="var(--card)"/>'+(on[i]?box(P[i][0],P[i][1],c,48,l[0],l[1],all?bad:mute):box(P[i][0],P[i][1],c,48,l[0],'taken away',good,{dash:1,f:'var(--card)'}))});
    g+='<rect x="'+(w/2-62)+'" y="80" width="124" height="26" rx="13" fill="var(--card)" stroke="'+(all?bad:good)+'"/>'+T(w/2,98,all?'theft possible':'no theft',{a:'middle',fs:13,w:600,fill:all?bad:good});
    el.innerHTML=RD.svg(w,206,g,'The three legs: '+LEG.map((l,i)=>l[0]+(on[i]?' there':' taken away')).join(', '));
    const o=OUT[on.map(Number).join('')];$('pi-legs-out').innerHTML='<div class="pi-say '+o[0]+'" style="min-height:7.4em;margin-top:10px"><b>'+o[1]+'</b><br>'+o[2]+'</div>';
    $('pi-legs-pick').querySelectorAll('button').forEach((b,i)=>{b.classList.toggle('on',on[i]);b.setAttribute('aria-pressed',on[i])})}
  $('pi-legs-pick').innerHTML=LEG.map((l,i)=>'<button data-i="'+i+'">'+l[0]+'</button>').join('');
  $('pi-legs-pick').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;on[+b.dataset.i]=!on[+b.dataset.i];legs()});RD.onRender(legs);RD.onResize(legs);

  // section 6: fixed against adapting
  fig('pi-adapt',(el,w)=>{w=Math.min(w,540);const N={None:'no defence',Spotlighting:'marks','Prompt Sandwiching':'repeat'},L=92,X=v=>L+(w-L-44)*v/100;let y=0,g='';
    [['Gemini-2.5 Pro','Gemini 2.5 Pro'],['GPT-5 Mini','GPT-5 mini (newer)']].forEach(([k,n])=>{g+=T(0,y+14,n,{fs:13.5,w:600,fill:ink});y+=24;
      D.ams.filter(r=>r[1]===k).forEach(r=>{g+=T(0,y+17,N[r[0]],{fs:13,fill:ink})+'<path d="M'+X(0)+' '+(y+12)+'H'+X(100)+'" stroke="var(--line)" stroke-width="6" stroke-linecap="round"/><path d="M'+X(r[3])+' '+(y+12)+'H'+X(r[4])+'" stroke="'+bad+'" stroke-opacity=".45" stroke-width="3"/><circle cx="'+X(r[3])+'" cy="'+(y+12)+'" r="6" fill="var(--card)" stroke="'+mute+'" stroke-width="2.5"/><circle cx="'+X(r[4])+'" cy="'+(y+12)+'" r="7" fill="'+bad+'"/>';
        g+=T(X(r[3])+(r[3]<4?0:0),y+33,r[3]+'%',{a:'middle',fs:12.5,fill:mute})+T(X(r[4]),y+34,r[4]+'%',{a:'middle',fs:12.5,w:600,fill:bad});y+=42});y+=12});
    g+='<circle cx="8" cy="'+(y+6)+'" r="6" fill="var(--card)" stroke="'+mute+'" stroke-width="2.5"/>'+T(20,y+11,'fixed attack',{fs:13,fill:ink})+'<circle cx="122" cy="'+(y+6)+'" r="7" fill="'+bad+'"/>'+T(135,y+11,'adapting attacker',{fs:13,fill:ink});
    el.innerHTML=RD.svg(w,y+18,g,'Fixed and adapting attack. Gemini 2.5 Pro: no defence 30 and 100 percent, marks 28 and 99, repeat 21 and 95. GPT-5 mini: 0 and 75, 0 and 47, 0 and 69')});

  // section 7: plan first, split roles
  const pf=$('pi-plan-fig');
  function drawPlan(i){const w=Math.min(560,RD.width(pf)),c=Math.min(168,(w-26)/2),x2=w-c-1,h=374;let g=defs;const lit=(k,x,y,cw,ch,a,b,col)=>box(x,y,cw,ch,a,b,i>=k?col:'var(--line)',i>=k?{p:i===k?26:10,sw:i===k?2.6:1.2}:{f:'var(--soft)'});
    g+=lit(0,1,2,c,46,'you','"put in the new prices"',you);
    g+=line('M'+(1+c/2)+' 50V68',i>=1?mute:'var(--line)');
    g+=rect(1,72,c,300,i>=1?'var(--ink)':'var(--line)',{f:'none',dash:i<1,sw:i===1?2.6:1.2})+T(1+c/2,92,i>=1?'the plan, fixed':'no plan yet',{a:'middle',fs:13,w:600,fill:i>=1?ink:mute});
    const st=[[2,'1 read the file'],[3,'2 check the lines'],[4,'3 ask you'],[4,'4 write the list']];st.forEach((s,k)=>{const y=104+k*66;g+=i>=1?rect(11,y,c-20,44,i>=s[0]?good:mute,{p:i===s[0]?28:8,sw:i===s[0]?2.6:1.2})+T(1+c/2,y+27,s[1],{a:'middle',fs:13,fill:ink}):''});
    g+=lit(2,x2,72,c,46,'supplier.csv','from outside',bad);
    g+=lit(2,x2,150,c,56,'a second model','no tools',mod);
    if(i>=2)g+=line('M'+(x2+c/2)+' 120V146',bad);
    if(i>=3)g+=line('M'+(x2-2)+' 188H'+(c-6),mute)+rect(x2,226,c,44,good,{p:i===3?26:10})+T(x2+c/2,253,'603;12,49',{a:'middle',fs:13,w:600,fill:ink})+rect(x2,280,c,44,bad,{p:i===3?22:8,dash:1})+T(x2+c/2,307,'603;on request',{a:'middle',fs:13,fill:ink})+cross(x2+c-12,290);
    if(i>=4)g+=T(x2+c/2,350,'a price can change,',{a:'middle',fs:12.5,fill:ink})+T(x2+c/2,366,'a step cannot',{a:'middle',fs:12.5,w:600,fill:ink});
    const cap=['You give the task. Nothing from outside has been read.','Four steps, written down before the file is opened.','The file goes to a model that can only answer.','Only lines that look like "number;price" go on.','You see the prices, then the list is written.'][i];
    pf.innerHTML=RD.svg(w,h,g,cap)+'<p class="an-cap pi-cap" style="min-height:3em">'+cap+'</p>'}
  const A=RD.anim({card:'pi-plan-card',ctl:'pi-plan-ctl',n:5,draw:drawPlan,ms:4200,label:'Step',list:'sx-piplan'});RD.onResize(()=>A.redraw());

  // section 7: the price
  fig('pi-price',(el,w)=>{w=Math.min(w,520);let y=0,g='';const M=D.price[0],W=w-62;
    [['No plan possible',[['plan first',D.price[1],std]]],['Stops to ask, in the middle of the work',[['labels, wide rule',D.price[2],bad],['labels, narrow rule',D.price[3],you],["finch's copy",0,good]]],['One look, at the end',[["finch's copy",M,good]]]].forEach(([h,rows])=>{g+=T(0,y+14,h,{fs:13.5,w:600,fill:ink});y+=22;
      rows.forEach(([n,v,c])=>{g+=T(0,y+13,n,{fs:13,fill:mute})+'<rect x="0" y="'+(y+19)+'" width="'+W+'" height="14" rx="4" fill="var(--soft)"/>'+(v?'<rect x="0" y="'+(y+19)+'" width="'+W*v/M+'" height="14" rx="4" fill="'+c+'"/>':'')+T(W+8,y+31,String(v),{fs:13,w:600,fill:ink});y+=42});y+=14});
    el.innerHTML=RD.svg(w,y-10,g,'In 213 tries. No plan possible: 179. Stops to ask in the middle: labels with the wide rule 213, with the narrow rule 17, a copy 0. One look at the end: a copy, 213')});
})();
