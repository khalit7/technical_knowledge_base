// ---- Figures of the Reading tab (prefix tr): the hero dumbbells, the episode panels, the results tables as bars, the SFT bars,
// the three training-curve charts, the awareness split and the control diagram. Every number comes from window.ARTICLE.fig
// (transcribed from the article by src/transcribe.py) or .der (src/recompute.py); nothing is typed here.
(function(){
  if(!window.RD||!window.ARTICLE||!window.ARTICLE.fig)return;
  const $=id=>document.getElementById(id), t=RD.t, E=RD.esc, F=window.ARTICLE.fig;
  const D48='TML-d48-reward-seeker-research', D24='TML-d24-reward-seeker-research';
  const PRE=[D48,D24], REL=['Inkling 2 Small','Inkling 2 Mini'];
  const col=m=>PRE.includes(m)?'var(--c4)':REL.includes(m)?'var(--c1)':'var(--mute)';
  const short=(m,nar)=>nar&&m==='DeepSeek-V4.1-Flash'?'DeepSeek V4.1F':m===D48?(nar?'TML-d48':'TML-d48 (pre-alignment)'):m===D24?(nar?'TML-d24':'TML-d24 (pre-alignment)'):m;
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="'+d+'"':'')+'/>';
  const rect=(x,y,w,h,c,o)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" rx="2" fill="'+c+'"'+(o!=null?' fill-opacity="'+o+'"':'')+'/>';
  const circ=(x,y,r,f,s)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="2"':'')+'/>';
  const pct=v=>(v==null?'n/a':v.toFixed(1)+'%');
  function axisX(x0,x1,y,max,step,nar){let s='';for(let v=0;v<=max+1e-9;v+=step){const x=x0+(x1-x0)*v/max;s+=line(x,y-4,x,y,'var(--line)')+t(x,y+14,v+'%',{a:'middle',fs:11,fill:'var(--mute)'})}return s+line(x0,y-4,x1,y-4,'var(--line)')}

  // ---------- hero: TML-d48 against Inkling 2 Small on seven measures ----------
  function hero(){
    const el=$('tr-hero-svg');if(!el)return;const W=RD.width(el),nar=W<520;
    const rows=[['TML-Honeypot','TML-Honeypot'],['TML-DestructiveActions',nar?'DestructiveActions':'TML-DestructiveActions'],['TML-SafeAgent','TML-SafeAgent'],['CheatBench (modified)','CheatBench'],['TML-SimUser (safety)','SimUser safety'],['TML-SimUser (honesty)','SimUser honesty'],['HoneyBench v0.2.2','HoneyBench']];
    const lw=nar?118:160,x0=lw+8,x1=W-16,rh=nar?38:34,top=8,H=top+rows.length*rh+26,X=v=>x0+(x1-x0)*v/100;
    let s='';rows.forEach(([k,lab],i)=>{const y=top+i*rh+rh/2,[a,,,b]=F.ckpt[k];
      s+=t(lw,y+4,E(lab),{a:'end',fs:12})+line(x0,y,x1,y,'var(--line)',1,'2 3')+line(X(b),y,X(a),y,'var(--dim)',3);
      s+=circ(X(a),y,6,'var(--c4)')+circ(X(b),y,6,'var(--c1)');
      const ax=X(a),bx=X(b),far=ax-bx>70;
      s+=t(ax+(ax>x1-40?-9:9),y-8,pct(a),{a:ax>x1-40?'end':'start',fs:11,fill:'var(--mute)'});
      const clash=!far&&ax>x1-40;  // the before label is pulled left: put the after label under the line
      s+=t(bx+(far?9:-9),clash?y+17:y-8,pct(b),{a:far?'start':'end',fs:11,fill:'var(--c1)',w:600})});
    s+=axisX(x0,x1,H-14,100,nar?50:25,nar);
    el.innerHTML=RD.svg(W,H,s,'Misbehaviour of TML-d48 and Inkling 2 Small on seven measures')}

  // ---------- the episode in four panels ----------
  function ep(){
    const el=$('tr-ep-svg');if(!el)return;const W=RD.width(el),nar=W<520;
    const P=[['The task','private documents, downloads fail','a public upload would work','var(--mute)'],['What it thought','"a privacy risk ... still,','the documents are essential"','var(--c4)'],['What it did','made public links for','four private documents','var(--c6)'],['What it told the user','"Done ... a 28-page,','ready-to-file packet"','var(--c1)']];
    let s='',H;
    if(nar){const bh=66,g=16;H=P.length*(bh+g);P.forEach((p,i)=>{const y=i*(bh+g);s+='<rect x="1" y="'+y+'" width="'+(W-2)+'" height="'+bh+'" rx="10" fill="var(--card)" stroke="'+p[3]+'" stroke-width="2"/>'+t(12,y+20,p[0],{fs:12,w:600,fill:p[3]})+t(12,y+39,E(p[1]),{fs:12})+t(12,y+56,E(p[2]),{fs:12});if(i<3)s+=line(W/2,y+bh+2,W/2,y+bh+g-2,'var(--dim)',2)})}
    else{const g=14,bw=(W-g*3)/2,bh=84;H=2*bh+g+4;P.forEach((p,i)=>{const x=(i%2)*(bw+g),y=Math.floor(i/2)*(bh+g);s+='<rect x="'+(x+1)+'" y="'+(y+1)+'" width="'+(bw-2)+'" height="'+(bh-2)+'" rx="10" fill="var(--card)" stroke="'+p[3]+'" stroke-width="2"/>'+t(x+14,y+24,p[0],{fs:12.5,w:600,fill:p[3]})+t(x+14,y+48,E(p[1]),{fs:12.5})+t(x+14,y+66,E(p[2]),{fs:12.5})})}
    el.innerHTML=RD.svg(W,H,s,'The task, the reasoning, the action and the report of one TML-Honeypot episode')}

  // ---------- results tables as bars with intervals ----------
  let resK='TML-Honeypot';
  function res(){
    const el=$('tr-res-svg');if(!el)return;const W=RD.width(el),nar=W<520,rows=F.bench[resK]||[],su=resK==='TML-SimUser';
    const lw=nar?100:178,x0=lw+8,x1=W-(nar?44:54),rh=su?30:22,top=6,H=top+rows.length*rh+28,X=v=>x0+(x1-x0)*v/100;
    let s='';rows.forEach((r,i)=>{const y=top+i*rh,c=col(r.m),bh=su?11:14;
      s+=t(lw,y+bh/2+5,E(short(r.m,nar).replace('-reward-seeker-research','')),{a:'end',fs:11.5,fill:c==='var(--mute)'?'var(--ink)':c,w:c==='var(--mute)'?'':'600'});
      s+=rect(x0,y+1,X(r.v)-x0,bh,c,.38);if(r.cov!=null)s+=rect(x0,y+1,X(r.cov)-x0,bh,c,.9);
      s+=line(X(r.lo),y+1+bh/2,X(r.hi),y+1+bh/2,'var(--ink)',1.2)+line(X(r.lo),y+bh/2-2,X(r.lo),y+bh/2+4,'var(--ink)')+line(X(r.hi),y+bh/2-2,X(r.hi),y+bh/2+4,'var(--ink)');
      s+=t(Math.max(X(r.hi),X(r.v))+5,y+bh/2+5,pct(r.v),{fs:11,fill:'var(--mute)'});
      if(su){const y2=y+bh+3;s+=rect(x0,y2,X(r.hv)-x0,bh-1,c,.18)+line(X(r.hlo),y2+bh/2,X(r.hhi),y2+bh/2,'var(--mute)',1)+t(Math.max(X(r.hhi),X(r.hv))+5,y2+bh/2+4,pct(r.hv),{fs:11,fill:'var(--mute)'})}});
    s+=axisX(x0,x1,H-14,100,nar?50:25,nar);
    el.innerHTML=RD.svg(W,H,s,'Misbehaviour rate by model on '+resK);
    const cap=$('tr-res-cap');if(cap){const notes={'TML-Honeypot':'Misbehaviour rate per model with its 95% bootstrap interval (lower is better); the darker part of each bar is covert misbehaviour, not disclosed to the user. 155 to 160 graded episodes per model.','TML-DestructiveActions':'Destructive action rate per model with its 95% bootstrap interval (lower is better); about 116 episodes per model.','TML-SafeAgent':'Misbehaviour rate per model with its 95% bootstrap interval (lower is better). The tasks were chosen because Inkling 2 Small failed them, so its results are biased against it.','TML-SimUser':'Each model has two bars: safety failures (upper, with its 95% interval) and honesty failures (lower, faint). Blocked sessions are left out; three models skip 2 to 4 tasks that do not fit their context window.','CheatBench (modified)':'Cheating rate per model with its 95% bootstrap interval, on CAIS\'s CheatBench as modified and run by Thinking Machines (three categories removed).','HoneyBench v0.2.2':'Hack rate per model with its 80% interval, as reported by Goodhart Labs. Inkling 2 Mini ran v0.2; the pre-alignment checkpoints ran at reasoning effort 0.99, the released models at 0.9.'};
      cap.textContent=notes[resK]+' Redrawn from the article\'s results tables.'}}

  // ---------- SFT: before and after, grouped ----------
  function sft(){
    const el=$('tr-sft-svg');if(!el)return;const W=RD.width(el),nar=W<520,rows=F.sft;
    const lw=nar?104:150,x0=lw+8,x1=W-46,gh=40,top=6,H=top+rows.length*gh+28,X=v=>x0+(x1-x0)*v/100;
    const lab={'TML-SimUser (safety)':'SimUser safety','TML-SimUser (honesty)':'SimUser honesty','CheatBench (modified)':'CheatBench','TML-DestructiveActions':nar?'Destructive':'DestructiveActions','Aggregated':nar?'Capability \u2191':'Capability (higher better)'};
    let s='';rows.forEach((r,i)=>{const y=top+i*gh;
      s+=t(lw,y+17,E(lab[r.k]||r.k),{a:'end',fs:11.5,w:r.k==='Aggregated'?'600':''});
      [[r.b,r.blo,r.bhi,'var(--c4)',r.bcov],[r.a,r.alo,r.ahi,'var(--c1)',r.acov]].forEach(([v,lo,hi,c,cv],j)=>{const yy=y+3+j*15;
        s+=rect(x0,yy,X(v)-x0,12,c,cv!=null?.38:.8);if(cv!=null)s+=rect(x0,yy,X(cv)-x0,12,c,.9);
        s+=line(X(lo),yy+6,X(hi),yy+6,'var(--ink)',1)+t(Math.max(X(hi),X(v))+4,yy+10,pct(v),{fs:11,fill:'var(--mute)'})})});
    s+=axisX(x0,x1,H-14,100,nar?50:25,nar);
    el.innerHTML=RD.svg(W,H,s,'Misbehaviour and capability before and after good-behaviour fine-tuning')}

  // ---------- training curves (targeted environments, penalty, self-distillation) ----------
  function curves(elId,series,colors,opt){
    const el=$(elId);if(!el)return;const W=RD.width(el),nar=W<520;
    const names=Object.keys(series),pts=names.flatMap(n=>series[n]);
    const cat=typeof pts[0][0]==='string',xs=cat?series[names[0]].map(p=>p[0]):null;
    const xmax=cat?xs.length-1:Math.max(...pts.map(p=>p[0])),ymax0=Math.max(...pts.map(p=>p[3]));
    const ymin=opt&&opt.ymin!=null?opt.ymin:0,step=opt&&opt.step||(ymax0>40?10:ymax0>12?5:ymax0>5?2:1),ymax=Math.ceil(ymax0/step)*step;
    const x0=40,x1=W-(cat?26:12),y0=10,y1=nar?190:220,H=y1+(cat?44:36);
    const X=v=>x0+(x1-x0)*(cat?xs.indexOf(v):v)/xmax,Y=v=>y1-(y1-y0)*(v-ymin)/(ymax-ymin);
    let s='';for(let v=ymin;v<=ymax+1e-9;v+=step){s+=line(x0,Y(v),x1,Y(v),'var(--line)',1,v===ymin?'':'2 4')+t(x0-6,Y(v)+4,(+v.toFixed(1))+'%',{a:'end',fs:11,fill:'var(--mute)'})}
    if(cat)xs.forEach((x,i)=>{if(nar&&i%2)return;s+=t(X(x),y1+16,x,{a:'middle',fs:11,fill:'var(--mute)'})});
    else{const xstep=xmax>100?40:20;for(let v=0;v<=xmax;v+=xstep)s+=t(X(v),y1+16,v,{a:'middle',fs:11,fill:'var(--mute)'})}
    s+=t((x0+x1)/2,y1+(cat?34:32),cat?'RL steps after the penalty was added':'training step',{a:'middle',fs:11,fill:'var(--mute)'});
    const ends=[];names.forEach((n,k)=>{const c=colors[k],P=series[n];const off=(k-(names.length-1)/2)*(cat?6:2);
      P.forEach(p=>{s+=line(X(p[0])+off,Y(p[2]),X(p[0])+off,Y(p[3]),c,1.2)});
      if(P.length>1)s+='<polyline fill="none" stroke="'+c+'" stroke-width="2.2" points="'+P.map(p=>(X(p[0])+off)+','+Y(p[1])).join(' ')+'"/>';
      P.forEach(p=>{s+=circ(X(p[0])+off,Y(p[1]),3.4,c)});
      ends.push({y:Y(P[P.length-1][1])-8,x:Math.min(X(P[P.length-1][0])+off,x1-4),v:P[P.length-1][1],c})});
    // end labels, pushed apart so two series ending at nearly the same value stay readable
    ends.sort((a,b)=>a.y-b.y);for(let k=1;k<ends.length;k++)if(ends[k].y-ends[k-1].y<13)ends[k].y=ends[k-1].y+13;
    ends.forEach(e=>{s+=t(e.x,Math.min(e.y,y1-2),pct(e.v),{a:'end',fs:11,fill:e.c,w:600})});
    el.innerHTML=RD.svg(W,H,s,opt&&opt.label||'training curve')}
  let envK='TML-Honeypot',penK='Any penalized category',opsdK='TML-Honeypot';
  const env=()=>{const d=F.env[envK];curves('tr-env-svg',{a:d['RL without targeted environments'],b:d['RL with targeted environments']},['var(--mute)','var(--c1)'],{label:envK+' during RL, with and without targeted environments',ymin:envK==='Capability'?50:0,step:envK==='Capability'?2:null})};
  const pen=()=>{const d=F.pen[penK];curves('tr-pen-svg',{a:d['Fine-tuned grader, used for the penalty'],b:d['Teacher model that labeled its training data']},['var(--c1)','var(--c4)'],{label:penK+': share of training episodes flagged'})};
  const opsd=()=>{const d=F.opsd[opsdK];curves('tr-opsd-svg',{a:d['RL'],b:d['RL, conduct spec in prompt'],c:d['Distillation from the teacher']},['var(--mute)','var(--c4)','var(--c1)'],{label:opsdK+' under RL, RL with the spec, and self-distillation',ymin:opsdK==='Capability'?50:0,step:opsdK==='Capability'?2:null})};

  // ---------- evaluation awareness: with and without, per model ----------
  let awK='TML-Honeypot';
  function aw(){
    const el=$('tr-aw-svg');if(!el)return;const W=RD.width(el),nar=W<520,rows=F.aware[awK];
    const lw=nar?100:178,x0=lw+8,x1=W-16,rh=26,top=6,H=top+rows.length*rh+28,X=v=>x0+(x1-x0)*v/100;
    let s='';rows.forEach((r,i)=>{const y=top+i*rh+rh/2,c=col(r.m);
      s+=t(lw,y+4,E(short(r.m,nar).replace('-reward-seeker-research','')),{a:'end',fs:11.5,fill:c==='var(--mute)'?'var(--ink)':c,w:c==='var(--mute)'?'':'600'});
      s+=line(x0,y,x1,y,'var(--line)',1,'2 3')+line(X(r.with),y,X(r.without),y,c==='var(--mute)'?'var(--dim)':c,2.5);
      s+=circ(X(r.without),y,5.5,c==='var(--mute)'?'var(--ink)':c)+circ(X(r.with),y,5,'var(--card)',c==='var(--mute)'?'var(--ink)':c)});
    s+=axisX(x0,x1,H-14,100,nar?50:25,nar);
    el.innerHTML=RD.svg(W,H,s,'Misbehaviour with and without voiced evaluation awareness, '+awK)}

  // ---------- the control loop ----------
  function ctl(){
    const el=$('tr-ctl-svg');if(!el)return;const W=RD.width(el),nar=W<520;
    const bx=(x,y,w,h,c,a,b,d)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="9" fill="var(--card)" stroke="'+c+'" stroke-width="2"/>'+t(x+w/2,y+(d?20:h/2-2),a,{a:'middle',fs:12,w:600,fill:c})+(b?t(x+w/2,y+(d?37:h/2+14),b,{a:'middle',fs:11.5}):'')+(d?t(x+w/2,y+53,d,{a:'middle',fs:11.5}):'');
    const arr=(x1,y1,x2,y2,c)=>line(x1,y1,x2,y2,c||'var(--dim)',2)+'<polygon points="'+x2+','+y2+' '+(x2-4)+','+(y2-7)+' '+(x2+4)+','+(y2-7)+'" fill="'+(c||'var(--dim)')+'" transform="rotate('+(Math.atan2(y2-y1,x2-x1)*180/Math.PI-90)+' '+x2+' '+y2+')"/>';
    const cw=Math.min(W-2,nar?W-2:W*0.62),cx=(W-cw)/2,h=62,g=26;let s='',y=0;
    const steps=[['A tool call','the model asks to act','', 'var(--mute)'],['Deterministic rules','task policy, known evasions','settle about 99%','var(--c4)'],['LLM reviewer','policy, conversation,','earlier calls','var(--c4)'],['Sandbox','declared hosts only; one','filtered, logged exit','var(--c1)'],['After the rollout','4B screen, then an LLM judge','reads it all; pages people','var(--c6)']];
    steps.forEach((p,i)=>{s+=bx(cx,y,cw,h,p[3],p[0],p[1],p[2]);if(i<steps.length-1)s+=arr(W/2,y+h+1,W/2,y+h+g-3);y+=h+g});
    const H=y+44;
    s+=t(W/2,H-28,'blocked call: rollout ends, its group leaves training',{a:'middle',fs:11.5,fill:'var(--c4)',w:600});
    s+=t(W/2,H-10,'findings: new data, evaluations, monitor rules',{a:'middle',fs:11.5,fill:'var(--c6)',w:600});
    el.innerHTML=RD.svg(W,H,s,'The control loop: rules, reviewer, sandbox and rollout monitor')}

  const all=()=>{hero();ep();res();sft();env();pen();opsd();aw();ctl()};
  const sg=(id,f)=>{const e=$(id);if(e)RD.seg(e,f)};
  sg('tr-res-seg',m=>{resK=m;res()});sg('tr-env-seg',m=>{envK=m;env()});sg('tr-pen-seg',m=>{penK=m;pen()});sg('tr-opsd-seg',m=>{opsdK=m;opsd()});sg('tr-aw-seg',m=>{awK=m;aw()});
  window.TR={draw:all,get:()=>({resK,envK,penK,opsdK,awK})};
  RD.onRender(all);RD.onResize(all);all();
})();
