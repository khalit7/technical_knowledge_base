// ---- Figures of the Reading tab: the 11 findings (hero), four ways a request loses its cache, one HOpt round (stepper), Nanobot's bill. ----
// Every number is the post's (its Figure 9 rows and text) or the author's Nanobot issue #6817; the dollar splits are calculated at
// Opus 5.5 list prices ($4 fresh, $5 written, $0.20 read per million). src/check_page.mjs ties window.HPD to the captions.
window.HPD={
  res:[ // harness, short name, saving %, model, kind (bug | opt)
    ['Nanobot','history marker stripped on tool-only turns',80.3,'Opus 5.5','bug'],
    ['OpenCode','tool catalog not shared across projects',59.8,'Opus 5.5','opt'],
    ['Qwen Code','suggestion fork turned thinking off',29.8,'Opus 4.5','opt'],
    ['Qwen Code','no marker on trailing image or PDF',25.9,'Opus 5.5','bug'],
    ['OpenCode','tail marker before trailing image',22.6,'Opus 5.5','bug'],
    ['pi','26 new blocks past the 20-block lookback',20.0,'Opus 5.5','opt'],
    ['Qwen Code','unsaved date reminder on resume',19.8,'Opus 5.5','bug'],
    ['Qwen Code','nine or more @-files past the lookback',18.7,'Opus 5.5','opt'],
    ['Qwen Code','memory extractor without history marker',14.5,'Opus 5.5','opt'],
    ['Qwen Code','40-entry sliding window on forks',9.8,'Opus 5.5','opt'],
    ['Qwen Code','compaction capped thinking at 19,999',5.8,'Opus 4.5','bug']],
  nano:{price:{fresh:4,write:5,read:0.2}, // $ per million tokens, Opus 5.5
    bug:{fresh:163578,write:2168,total:0.68}, fix:{fresh:40,write:17647,total:0.13}}
};
(function(){
  if(!window.RD||!document.getElementById('hp-res-svg'))return;
  const $=id=>document.getElementById(id), t=RD.t, D=window.HPD;
  const rect=(x,y,w,h,f,extra)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" fill="'+f+'"'+(extra||'')+'/>';

  // ---- Fig. hero: the 11 findings as horizontal bars ----
  function res(){
    const el=$('hp-res-svg'),W=RD.width(el),nw=W<520,row=nw?40:31,L=nw?4:250,R=W-(nw?60:66),T=6;
    let s='';
    D.res.forEach((r,i)=>{
      const y=T+i*row,by=nw?y+17:y+4,bh=nw?14:16,c=r[4]==='bug'?'var(--c2)':'var(--c1)',x2=L+(R-L)*r[2]/100;
      if(nw)s+=t(L,y+12,'<tspan font-weight="600">'+r[0]+'</tspan> '+r[1],{fs:12});
      else{s+=t(L-8,y+11,'<tspan font-weight="600">'+r[0]+'</tspan>',{fs:12,a:'end'})+t(L-8,y+24,r[1],{fs:11,a:'end',fill:'var(--mute)'})}
      s+=rect(L,by,R-L,bh,'var(--soft)',' rx="3"')+rect(L,by,x2-L,bh,c,' rx="3"');
      s+=t(x2+6,by+bh-3,r[2].toFixed(1)+'%'+(r[3]!=='Opus 5.5'?' *':''),{fs:12,w:600});
    });
    const H=T+D.res.length*row+20;
    s+=t(L,H-4,'* priced on Opus 4.5; all others Opus 5.5',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Cost reduction for each of the 11 HOpt findings, 5.8% to 80.3%');
  }

  // ---- Fig. four cases: a request as blocks; read (green) up to the last marker the next request finds ----
  // each case: label, blocks [label], index of the last block read from cache, markers [{i, gone}], optional lookback bracket, note
  const CASES=[
    {h:'Nanobot: tool call with no text',b:['T','S','u','a','r','a','r','a·','r'],read:1,mk:[{i:1},{i:7,gone:1}],note:'cleanup removes the empty text block and its marker'},
    {h:'Qwen Code: turn ends with an image',b:['T','S','u','a','r','a','u','img'],read:1,mk:[{i:1},{i:7,gone:1}],note:'only text or tool-result blocks got a marker'},
    {h:'pi: 26 new blocks in one turn',b:null,read:1,mk:[],note:'the old entry sits 26 blocks back; lookback covers 20'},
    {h:'Qwen Code fork: thinking switched off',b:['T','S','u','a','r','a','r','u'],read:1,mk:[{i:1},{i:7}],note:'messages are void when the thinking setting differs'}];
  function brk(){
    const el=$('hp-brk-svg'),W=RD.width(el),m=4;let s='',y=0;
    CASES.forEach((c,k)=>{
      let b=c.b,mk=c.mk,lb=null;
      if(!b){b=['T','S','u','a'];const old=3;for(let i=0;i<26;i++)b.push(i%2?'a':'u');mk=[{i:1},{i:old},{i:b.length-1}];lb=[b.length-20,b.length-1];c.read=1}
      const n=b.length,bw=(W-2*m)/n,small=bw<20;
      s+=t(m,y+14,c.h,{fs:12.5,w:600});y+=22;
      const by=y+10,bh=22;
      b.forEach((lab,i)=>{const f=i<=c.read?'var(--good)':'var(--c2)';
        s+=rect(m+i*bw+1,by,bw-2,bh,f,' rx="3" opacity="'+(i<=c.read?'.85':'.75')+'"');
        if(!small)s+=t(m+i*bw+bw/2,by+15,lab,{fs:11,a:'middle',fill:'#fff'})});
      mk.forEach(q=>{const cx=m+q.i*bw+bw/2;
        s+='<path d="M'+(cx-5)+' '+(by-9)+' L'+(cx+5)+' '+(by-9)+' L'+cx+' '+(by-1)+'Z" fill="'+(q.gone?'none':'var(--ink)')+'" stroke="'+(q.gone?'var(--bad)':'var(--ink)')+'"'+(q.gone?' stroke-dasharray="2 2"':'')+'/>';
        if(q.gone)s+='<line x1="'+(cx-6)+'" y1="'+(by-11)+'" x2="'+(cx+6)+'" y2="'+(by+1)+'" stroke="var(--bad)" stroke-width="1.6"/>'});
      y=by+bh;
      if(lb){const x1=m+lb[0]*bw+1,x2=m+lb[1]*bw+bw-1;
        s+='<path d="M'+x1+' '+(y+4)+' L'+x1+' '+(y+9)+' L'+x2+' '+(y+9)+' L'+x2+' '+(y+4)+'" fill="none" stroke="var(--ink)"/>'+t((x1+x2)/2,y+22,'lookback: 20 blocks',{fs:11,a:'middle'});y+=24}
      s+=t(m,y+15,c.note,{fs:11.5,fill:'var(--mute)'});y+=28+(k<CASES.length-1?6:0);
    });
    el.innerHTML=RD.svg(W,y,s,'Four ways a request loses its cache: marker removed, marker not placed on media, lookback exceeded, thinking setting changed');
  }

  // ---- Fig. HOpt loop: one stage per step (agents dashed warm, host code solid blue) ----
  const ST=[
    ['Researchers x3','agent','Rulebook, Source Trace, Live Diff; every entry point first'],
    ['Selector','agent','rank open questions; host drops ones already on GitHub'],
    ['Executor (Docker)','agent','reproduce on unmodified code; patch.diff + run.sh on a mock model'],
    ['Host check','host','rerun both versions, labels swapped; replay against the live API'],
    ['Reviewer','agent','read-only: intended change only, workload realistic'],
    ['Blind re-test','agent','only patch.diff; new workload with an adverse condition'],
    ['Ready, then Synthesis','agent','Ready after all checks; Synthesis plans the next round']];
  const CAP=['Three Researchers explore in parallel, each starting from a different place.','The Selector picks what to test next; known upstream issues are skipped by host code.',
    'An Executor must reproduce the miss before writing a fix, and tests against a scripted mock model.','Host code, not an agent, reruns the patch with swapped labels and pays for the live replay.',
    'A second agent, which did not write the patch, reviews the diff and the captures.','A third agent tests the patch on a workload of its own, with a case where it could lose.',
    'Only now is the patch Ready; Synthesis feeds what was learned into the next round.'];
  let loopStep=0;
  function loopDraw(i){
    loopStep=i;const el=$('hp-loop-svg'),W=RD.width(el),m=4,bh=36,gap=8,two=W>=470;let s='';
    ST.forEach((st,k)=>{const y=k*(bh+gap),host=st[1]==='host',c=host?'var(--c1)':'var(--c2)',on=k===i,past=k<i;
      s+='<g opacity="'+(on?1:past?.6:.22)+'"'+(on?' class="rd-new"':'')+'>';
      s+='<rect x="'+m+'" y="'+y+'" width="'+(W-2*m)+'" height="'+bh+'" rx="7" fill="'+(on?'var(--soft)':'var(--card)')+'" stroke="'+c+'" stroke-width="'+(on?2.4:1.6)+'"'+(host?'':' stroke-dasharray="6 4"')+'/>';
      s+=t(m+10,y+(two?22:15),(k+1)+'. '+st[0],{fs:12.5,w:600,fill:c});
      s+=two?t(m+170,y+22,st[2],{fs:11.5}):t(m+10,y+30,st[2].length>52?st[2].slice(0,50)+'...':st[2],{fs:11});
      s+='</g>';
      if(k<ST.length-1)s+='<line x1="'+(W/2)+'" y1="'+(y+bh)+'" x2="'+(W/2)+'" y2="'+(y+bh+gap)+'" stroke="var(--line)" stroke-width="1.5"/>';
    });
    el.innerHTML=RD.svg(W,ST.length*(bh+gap)-gap,s,'One HOpt round in seven stages; stage '+(i+1)+' highlighted');
    $('hp-loop-cap').textContent='Step '+(i+1)+' of '+ST.length+': '+CAP[i];
  }
  RD.anim({card:'hp-loop',ctl:'hp-loop-ctl',n:ST.length,draw:loopDraw,ms:4600,label:'HOpt stage',list:'sx-loop'});

  // ---- Fig. Nanobot: the bill split, before and after (stacked horizontal bars, dollars) ----
  function nano(){
    const el=$('hp-nano-svg'),W=RD.width(el),N=D.nano,P=N.price,L=W<420?54:70,R=W-58,T=8,row=50;
    const parts=a=>{const f=a.fresh*P.fresh/1e6,w=a.write*P.write/1e6;return [f,w,a.total-f-w]};
    const sc=v=>(R-L)*v/0.70;let s='';
    [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7].forEach(v=>{const x=L+sc(v);s+='<line x1="'+x+'" x2="'+x+'" y1="'+T+'" y2="'+(T+2*row)+'" stroke="var(--line)"/>'+t(x,T+2*row+14,'$'+v.toFixed(1),{fs:11,a:'middle',fill:'var(--mute)'})});
    [['before',N.bug],['after',N.fix]].forEach((r,k)=>{const y=T+k*row+10,p=parts(r[1]);let x=L;
      s+=t(L-8,y+17,r[0],{fs:12.5,w:600,a:'end'});
      [['var(--c2)',p[0]],['var(--c4)',p[1]],['var(--good)',p[2]]].forEach(q=>{s+=rect(x,y,sc(q[1]),24,q[0]);x+=sc(q[1])});
      s+=t(x+6,y+17,'$'+r[1].total.toFixed(2),{fs:12.5,w:600});
    });
    s+=t(4,T+2*row+32,W<460?'uncached 163,578 → 40; written 2,168 → 17,647':'uncached 163,578 → 40 tokens; written 2,168 → 17,647',{fs:11.5,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,T+2*row+40,s,'Nanobot replay cost before and after the fix: about $0.68 and $0.13');
  }

  function all(){res();brk();nano();}
  all();RD.onRender(all);RD.onResize(()=>{all();loopDraw(loopStep)});
})();
