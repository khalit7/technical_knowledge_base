// ---- the lesson's own figures: two windows, who writes, handover, bars (data: window.SA, written by build_lesson.py) ----
(function(){
  const D=window.SA, $=id=>document.getElementById(id), INK='var(--ink)', MU='var(--mute)', BL='var(--c1)', GR='var(--good)', BAD='var(--bad)';
  const defs='<defs><marker id="sa-ah" viewBox="0 0 8 8" refX="6.5" refY="4" markerWidth="8" markerHeight="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const box=(x,y,w,h,c,p,t,o)=>{o=o||{};return '<g'+(o.new?' class="rd-new"':'')+(o.dim?' opacity=".32"':'')+'><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(o.r||7)+'" fill="'+mix(c,p)+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.dash?' stroke-dasharray="5 4"':'')+'/>'+(t?RD.t(x+w/2,y+h/2+4.5,t,{a:'middle',fs:o.fs||12.5,w:o.w||500,fill:INK}):'')+'</g>'};
  const arrow=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<path'+(o.new?' class="rd-new"':'')+' d="M'+x1+' '+y1+'L'+x2+' '+y2+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2.6)+'"'+(o.dash?' stroke-dasharray="6 4"':'')+' marker-end="url(#sa-ah)"/>'};
  const anim=(k,n,draw,ms,label)=>{const el=$('sa-'+k+'-fig');if(!el)return;const P=RD.anim({card:'sa-'+k+'-card',ctl:'sa-'+k+'-ctl',n,draw:i=>{el.innerHTML=draw(i,RD.width(el))},ms:ms||6000,label:label||'Step',list:'sx-sa'+k});RD.onResize(()=>P.redraw())};
  // section 2: two windows
  anim('two',4,(i,w)=>{
    const g=Math.max(34,w*.12),cw=(w-g)/2,x2=cw+g,H=372;let s=defs;
    s+=box(0,26,cw,H-30,MU,4,'',{r:10})+RD.t(cw/2,17,'first agent',{a:'middle',fs:13,w:650,fill:INK});
    const row=(x,y,h,c,t,o)=>box(x+8,y,cw-16,h,c,16,t,o);
    s+=row(0,36,26,MU,'standing text')+row(0,66,26,MU,'task')+row(0,96,26,BL,'a call')+row(0,126,40,MU,'a file');
    if(i>=1){s+=row(0,170,30,BL,'the brief',{w:650,new:i===1});
      s+=box(x2,26,cw,H-30,MU,4,'',{r:10,new:i===1,dim:i===3})+RD.t(x2+cw/2,17,'helper',{a:'middle',fs:13,w:650,fill:INK});
      s+='<g'+(i===3?' opacity=".3"':'')+'>'+row(x2,36,26,MU,'standing text',{new:i===1})+row(x2,66,30,MU,'the brief',{w:650,new:i===1})+'</g>';
      s+=arrow(cw-6,185,x2+4,84,BL,{new:i===1})}
    if(i>=2){s+='<g'+(i===3?' opacity=".3"':'')+'>'+row(x2,100,22,BL,'a call',{new:i===2})+row(x2,126,52,MU,'a file',{new:i===2})+row(x2,182,22,BL,'a call',{new:i===2})+row(x2,208,66,MU,'two more files',{new:i===2})+'</g>'+row(x2,280,30,BL,'the report',{w:650,new:i===2})}
    if(i===3)s+=arrow(x2+4,295,cw-6,222,BL,{new:true})+row(0,206,30,MU,'the report',{w:650,new:true})+RD.t(x2+cw/2,338,'thrown away',{a:'middle',fs:12.5,fill:MU});
    if(i>=1&&i<3)s+=row(0,206,30,MU,'waiting for the result',{dash:true,dim:true});
    return RD.svg(w,H,s,['One window with the standing text, the task, a call and a file','The first agent writes a brief; a second window opens with the standing text and the brief','The helper calls tools and reads files in its own window','Only the report goes back into the first window'][i])},6000);
  // section 7: who may change the project
  anim('one',3,(i,w)=>{
    const H=330,bw=Math.min(116,w*.3),px=w/2-bw*.75,py=230;let s=defs;const ag=(cx,y,t,c,o)=>box(cx-bw/2,y,bw,38,c,14,t,Object.assign({w:600},o));
    s+=box(px,py,bw*1.5,52,i===0?BAD:GR,12,'the project',{w:650,sw:2});
    if(i===0){const a=w*.24,b=w*.76;s+=ag(a,40,'writer 1',BL)+ag(b,40,'writer 2',BL)+arrow(a,80,px+bw*.4,py-6,BL)+arrow(b,80,px+bw*1.1,py-6,BL)+RD.t(a,30,'money as "12.40"',{a:'middle',fs:12,fill:MU})+RD.t(b,30,'money as 1240',{a:'middle',fs:12,fill:MU})+RD.t(w/2,310,'two decisions that nobody compared',{a:'middle',fs:12.5,fill:BAD})}
    else{const xs=[.17,.5,.83].map(k=>k*w);xs.forEach((x,k)=>{s+=ag(x,14,'reader '+(k+1),MU)+arrow(x,54,w/2+(k-1)*bw*.3,112,MU,{dash:true})});
      s+=RD.t(w/2+7,80,'reports',{fs:12,fill:MU});
      s+=ag(w/2,118,'one writer',BL,{sw:2.4})+arrow(w/2,158,w/2,py-6,BL);
      if(i===2){const rx=w-bw/2-2;s+=ag(rx,170,'reviewer',MU,{new:true})+arrow(px+bw*1.5,py+18,rx-6,212,MU,{dash:true,new:true})+arrow(rx-8,168,w/2+bw/2+3,142,MU,{new:true})+RD.t(rx+bw/2,158,'opinion',{a:'end',fs:12,fill:MU})}
      s+=RD.t(w/2,310,i===1?'every decision in one window':'the opinion goes to the writer, not into the project',{a:'middle',fs:12.5,fill:GR})}
    return RD.svg(w,H,s,['Two writers change one project','Three readers report to one writer, who alone changes the project','A reviewer reads the change and sends an opinion to the writer'][i])},6500);
  // section 8: handover against agent as a tool
  anim('hand',4,(i,w)=>{
    const H=330,bw=Math.min(122,w*.31),cx=w/2,L=bw/2+3,R=w-bw/2-3,tool=i>1;let s=defs;const ag=(x,y,t,on,o)=>box(x-bw/2,y,bw,40,on?BL:MU,on?16:4,t,Object.assign({w:600,sw:o&&o.own?3.4:1.2},o));
    s+=RD.t(0,14,tool?'agents as tools':'handover',{fs:13,w:650,fill:MU})+box(cx-bw/2,20,bw,34,'var(--c4)',14,'customer',{w:600});
    const own=i===0||tool;s+=ag(cx,112,'entrance',own,{own,dim:!own});
    if(own)s+=arrow(cx-8,56,cx-8,106,'var(--c4)');
    const b=i>0,t=tool;s+=ag(L,220,'bills',b,{own:i===1})+ag(R,220,'technical',t,{dim:i===1});
    if(!tool){s+=arrow(cx-bw*.3,154,L+10,214,BL)+(i===0?arrow(cx+bw*.3,154,R-10,214,BL,{dash:true})+RD.t(R,186,'refused',{a:'end',fs:12.5,w:600,fill:BAD}):'');
      if(i===0)s+=RD.t(0,186,'the conversation',{fs:12,fill:MU});
      if(i===1)s+='<path class="rd-new" d="M'+L+' 214 C'+L+' 120 '+(L+6)+' 60 '+(cx-bw/2-6)+' 38" fill="none" stroke="'+GR+'" stroke-width="2.6" marker-end="url(#sa-ah)"/>'+RD.t(0,300,'answers about the invoice',{fs:12.5,fill:INK})+RD.t(w,300,'crash: nobody',{a:'end',fs:12.5,w:600,fill:BAD})}
    else{s+=arrow(cx-bw*.34,154,L+2,214,BL)+arrow(cx+bw*.34,154,R-2,214,BL)+arrow(L+26,216,cx-bw*.12,157,GR,{sw:1.8})+arrow(R-26,216,cx+bw*.12,157,GR,{sw:1.8})+RD.t(0,184,'brief',{fs:12,fill:MU})+RD.t(w,184,'brief',{a:'end',fs:12,fill:MU})+RD.t(cx,206,'reports',{a:'middle',fs:12,fill:MU});
      if(i===3)s+=arrow(cx+8,108,cx+8,60,GR,{new:true})+RD.t(cx,300,'one answer about both problems',{a:'middle',fs:12.5,w:600,fill:GR})}
    return RD.svg(w,H,s,['The entrance asks for two handovers; the second is refused','The agent for bills has the conversation and answers about the invoice only','The entrance calls both agents like tools and gets two reports','The entrance writes one answer about both problems'][i])},6500);
  // bars: rows [name, note, value 0..100, text at the end, colour, second value and its text (thin grey bar), or nothing]
  const barfig=(id,R,label)=>{if(!R||!$(id))return;const f=()=>{const el=$(id),w=RD.width(el),L=Math.min(172,w*.42),bw=w-L-74;let g='',y=2;
      R.forEach(([a,b,p,t,c,p2,t2])=>{g+=RD.t(0,y+14,a,{fs:13,w:600,fill:INK})+RD.t(0,y+30,b,{fs:11.5,fill:MU})+'<rect x="'+L+'" y="'+(y+5)+'" width="'+bw+'" height="18" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(y+5)+'" width="'+Math.max(2,bw*p/100)+'" height="18" rx="4" fill="'+c+'"/>'+RD.t(w,y+19,t,{a:'end',fs:13,w:600,fill:INK});if(p2!==undefined){g+='<rect x="'+L+'" y="'+(y+26)+'" width="'+Math.max(2,bw*p2/100)+'" height="9" rx="3" fill="'+MU+'" opacity=".6"/>'+RD.t(w,y+36,t2,{a:'end',fs:11.5,fill:MU})}y+=p2===undefined?46:52});
      el.innerHTML=RD.svg(w,y,g,label+': '+R.map(r=>r[0]+' '+r[3]).join(', '))};RD.onRender(f);RD.onResize(f)};
  Object.entries(D.bars).forEach(([id,[label,R]])=>barfig(id,R,label));
})();
