// ---- The paper tab's figures. Numbers come from window.PAPER.tables (mk_tables.py) and PAPER.rc (recompute.py) or are quoted from
// the paper in the step lists; schematic boxes are called schematic in the captions.
// Fig. 1 arHero (mixed-group probability, static), Fig. 2 arLoop (the rewrite loop, RD.anim, 8 steps),
// Fig. 3 arTask (the IPv4 lineage, RD.anim, 4 steps), Fig. 4 arRes (results, a widget with four modes).
(function(){
if(!window.PAPER||!window.RD)return;
const T={};PAPER.tables.forEach(t=>T[t.key]=t);
const row=(k,n)=>{const r=T[k].rows.find(r=>r.cells[0]===n);return r?r.v.slice(1):null};
const S=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+(l||'')+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
const tx=(x,y,t,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' fill="'+(o.c||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'>'+t+'</text>'};
const rc=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.r==null?2:o.r)+'" fill="'+f+'"'+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1)+'"':'')+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.sw||1.4)+'"'+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.m?' marker-end="url(#'+o.m+')"':'')+'/>'};
const W=el=>{const w=el&&el.clientWidth;return w&&w>60?Math.floor(w):Math.max(280,Math.min(620,(document.documentElement.clientWidth||900)-60))};
const mk=(id,c)=>'<defs><marker id="'+id+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="'+c+'"/></marker></defs>';
const CE='var(--c3)',CH='var(--c2)',CA='var(--c4)',CF='var(--c1)',CB='var(--mute)';
// a row of 12 attempts: n passed (filled), the rest empty; st: 'run' draws them neutral
function group(x,y,sz,n,col,st,op){let b='';for(let i=0;i<12;i++){const xx=x+i*(sz+2);
  b+=st==='run'?rc(xx,y,sz,sz,'var(--soft)',{s:'var(--mute)',da:'2 2',op}):rc(xx,y,sz,sz,i<n?col:'var(--bg)',{s:col,op})}return b}

// ---------------- Fig. 1: probability that a group of 12 is mixed ----------------
(function(){
  const el=document.getElementById('arHeroSvg');if(!el)return;
  const m=p=>1-Math.pow(p,12)-Math.pow(1-p,12);
  function draw(){
    const w=W(el),nar=w<460,pl=34,pr=10,pt=34,pb=34,h=nar?230:250;
    const X=p=>pl+(w-pl-pr)*p,Y=v=>pt+(h-pt-pb)*(1-v);
    let b=mk('arh1',CE)+mk('arh2',CH);
    b+=rc(X(0),pt,X(0.12)-X(0),h-pt-pb,CE,{op:.12,r:0})+rc(X(0.88),pt,X(1)-X(0.88),h-pt-pb,CH,{op:.12,r:0});
    [0,.5,1].forEach(v=>{b+=ln(pl,Y(v),w-pr,Y(v),'var(--line)',{sw:1});b+=tx(pl-5,Y(v)+4,v.toFixed(1),{fs:11,a:'end',c:'var(--mute)'})});
    [0,.2,.5,.8,1].forEach(p=>{b+=tx(X(p),h-pb+15,p.toFixed(1),{fs:11,a:'middle',c:'var(--mute)'})});
    b+=tx((pl+w-pr)/2,h-4,'solve rate p of the task',{fs:11,a:'middle',c:'var(--mute)'});
    const pts=[];for(let i=0;i<=200;i++){const p=i/200;pts.push(X(p).toFixed(1)+','+Y(m(p)).toFixed(1))}
    b+='<polyline points="'+pts.join(' ')+'" fill="none" stroke="var(--ink)" stroke-width="2"/>';
    [[0.02,'0.215'],[0.2,'0.931']].forEach(([p,l])=>{b+='<circle cx="'+X(p).toFixed(1)+'" cy="'+Y(m(p)).toFixed(1)+'" r="3.5" fill="var(--ink)"/>';b+=tx(X(p)+6,Y(m(p))+(p<.1?4:16),l,{fs:11,c:'var(--ink)'})});
    b+=tx(X(.5),Y(1)-8,'P(mixed group), k = 12',{fs:11.5,a:'middle',c:'var(--ink)',w:600});
    b+=tx(X(0.01),pt-20,nar?'all-fail':'mostly 0/12',{fs:11.5,c:CE,w:600});b+=tx(X(0.99),pt-20,nar?'all-pass':'mostly 12/12',{fs:11.5,a:'end',c:CH,w:600});
    const yA=Y(0.32);
    b+='<path d="M'+X(0.05)+','+(yA+18)+' Q'+X(0.18)+','+(yA-14)+' '+X(0.34)+','+yA+'" fill="none" stroke="'+CE+'" stroke-width="2" marker-end="url(#arh1)"/>';
    b+='<path d="M'+X(0.95)+','+(yA+18)+' Q'+X(0.82)+','+(yA-14)+' '+X(0.66)+','+yA+'" fill="none" stroke="'+CH+'" stroke-width="2" marker-end="url(#arh2)"/>';
    b+=tx(X(0.2),yA+(nar?34:30),'easier rewrite',{fs:11.5,a:'middle',c:CE,w:600});b+=tx(X(0.8),yA+(nar?34:30),'harder rewrite',{fs:11.5,a:'middle',c:CH,w:600});
    el.innerHTML=S(w,h,b,'Probability that a group of 12 attempts is mixed, against solve rate, with easier and harder rewrites moving stalled tasks toward the middle');
  }
  RD.onRender(draw);RD.onResize(draw);draw();
})();

// ---------------- Fig. 2: the rewrite loop ----------------
(function(){
  const el=document.getElementById('arLoopSvg'),cap=document.getElementById('arLoopCap');if(!el)return;
  const CAP=['The policy attempts task T 12 times in sandboxes.','0/12: every advantage is 0; a rewrite signal is queued.','The task author reads the 12 traces, lineage and peer memory.','It edits E, I and S: scaffold the workspace, keep the core step.','The verifier author writes V without seeing S or the attempts.','Gate: S must pass V; an untouched workspace must fail V.','A failed gate: each author repairs its own files, at most twice.','Published as T\u2082 and swapped in at the next draw; 12/12 runs the harder branch.'];
  let cur=0;
  function draw(k){cur=k;
    const w=W(el),nar=w<470,pad=4;let b=mk('arl1','var(--mute)')+mk('arl2','var(--acc)');let y=0;
    const on=c=>c?1:.35;
    // row A: trainer and the group
    const aOn=k<=1||k===7;
    b+=tx(pad,y+14,'Trainer: task T, group of 12',{fs:12.5,w:600,op:on(aOn)});
    y+=22;const sz=nar?Math.min(16,(w-pad*2-24)/12-2):16;
    b+=group(pad,y,sz,k===7?6:0,k===7?CA:CE,k===0?'run':'',on(aOn));
    const gx=pad+12*(sz+2)+8;
    if(!nar){b+=tx(gx,y+12,k===0?'running...':k===7?'T\u2082: a mixed group again':'0/12, all advantages 0',{fs:12,c:k===0?'var(--mute)':k===7?CA:CE,w:600,op:on(aOn)})}
    else{y+=sz+16;b+=tx(pad,y,k===0?'running...':k===7?'T\u2082: a mixed group again':'0/12, all advantages 0',{fs:12,c:k===0?'var(--mute)':k===7?CA:CE,w:600,op:on(aOn)});y-=sz}
    y+=sz+14;
    // signal arrow
    b+=ln(w/2,y,w/2,y+22,k===1?'var(--acc)':'var(--mute)',{m:k===1?'arl2':'arl1',op:on(k>=1)});
    b+=tx(w/2+8,y+15,nar?'signal: easier + traces':'rewrite signal: task, "easier", 12 traces',{fs:11.5,c:k===1?'var(--acc)':'var(--mute)',op:on(k>=1)});
    y+=28;
    // row C: two authors
    const gap=10,bw=(w-pad*2-gap)/2,bh=nar?96:86;
    const ta=k>=2&&k<=3||k===6,va=k===4||k===6;
    b+=rc(pad,y,bw,bh,'var(--soft)',{s:CE,sw:ta?2.2:1,op:on(ta||k>3),r:8});
    b+=tx(pad+8,y+17,'Task author',{fs:12.5,w:600,c:CE,op:on(ta||k>3)});
    const tl=k<=2?['reads: 12 traces','lineage memory','peer memory']:['E: CLI, report built','I: + streaming hint','S: one function'];
    tl.forEach((t,i)=>{b+=tx(pad+8,y+36+i*16,t,{fs:11.5,c:'var(--ink)',op:on(k>=2)})});
    const vx=pad+bw+gap;
    b+=rc(vx,y,bw,bh,'var(--soft)',{s:CA,sw:va?2.2:1,op:on(va||k>4),r:8});
    b+=tx(vx+8,y+17,'Verifier author',{fs:12.5,w:600,c:CA,op:on(va||k>4)});
    ['sees: E, new I, old V','never S, attempts,','or memory'].forEach((t,i)=>{b+=tx(vx+8,y+36+i*16,t,{fs:11.5,op:on(k>=4)})});
    if(k===4)b+=ln(pad+bw+gap/2,y-2,pad+bw+gap/2,y+bh+2,CA,{da:'4 3',sw:2});
    y+=bh+8;
    b+=ln(w/2,y,w/2,y+16,'var(--mute)',{m:'arl1',op:on(k>=5)});y+=20;
    // gate
    const gOn=k===5||k===6;const gh=nar?52:44;
    b+=rc(pad,y,w-pad*2,gh,'var(--soft)',{s:'var(--acc)',sw:gOn?2.2:1,op:on(k>=5),r:8});
    const okS=k===6?'\u2717':'\u2713';
    if(nar){b+=tx(pad+8,y+19,'Gate: S passes V '+(k>=5?okS:''),{fs:12,w:600,op:on(k>=5),c:k===6?'var(--bad)':'var(--ink)'});b+=tx(pad+8,y+39,'untouched workspace fails V '+(k>=5?'\u2713':''),{fs:12,op:on(k>=5)})}
    else{b+=tx(pad+8,y+18,'Gate, fresh container:',{fs:12,w:600,op:on(k>=5)});b+=tx(pad+8,y+35,'S passes V '+(k>=5?okS:'')+'   \u00b7   untouched workspace fails V '+(k>=5?'\u2713':''),{fs:12,op:on(k>=5),c:k===6?'var(--bad)':'var(--ink)'})}
    if(k===6){b+=tx(w-pad-8,y-6,'repair \u2264 2 rounds, else discard',{fs:11.5,a:'end',c:'var(--bad)',w:600})}
    y+=gh+8;
    b+=ln(w/2,y,w/2,y+16,'var(--mute)',{m:'arl1',op:on(k===7)});y+=20;
    b+=rc(pad,y,w-pad*2,nar?52:40,'var(--soft)',{s:CA,sw:k===7?2.2:1,op:on(k===7),r:8});
    if(nar){b+=tx(pad+8,y+19,'Training set: T\u2081 \u2192 T\u2082',{fs:12,w:600,op:on(k===7)});b+=tx(pad+8,y+38,'after 12/12: harder branch',{fs:11.5,c:CH,op:on(k===7)});y+=52}
    else{b+=tx(pad+8,y+25,'Training set: T\u2081 \u2192 T\u2082, swapped in at the next draw',{fs:12,w:600,op:on(k===7)});b+=tx(w-pad-8,y+25,'after 12/12: harder',{fs:11.5,a:'end',c:CH,w:600,op:on(k===7)});y+=40}
    el.innerHTML=S(w,y+4,b,'The rewrite loop: a 0 of 12 group, the task author, the blinded verifier author, the gate checks and the published revision');
    cap.textContent='Step '+(k+1)+' of 8. '+CAP[k];
  }
  const A=RD.anim({card:'arLoop',ctl:'arLoopCtl',n:8,draw,list:'sx-loop',label:'Rewrite loop step'});
  RD.onResize(()=>draw(cur));
})();

// ---------------- Fig. 3: the IPv4 checksum lineage ----------------
(function(){
  const el=document.getElementById('arTaskSvg'),cap=document.getElementById('arTaskCap');if(!el)return;
  const R=[{n:'Seed',g:[12],d:'off-by-one in the checksum loop'},{n:'Rev. 1',g:[8,12],d:'strict aliasing breaks it at -O2'},{n:'Rev. 2',g:[2,12],d:'stored checksum 0xFFFF'},{n:'Rev. 3',g:[10],d:'IP options: read the IHL field'}];
  const CAP=['Seed: 12/12, so a harder rewrite.','Revision 1: 8/12 on its first group, 12/12 later.','Revision 2: as low as 2/12, back to 12/12.','Revision 3: 10/12, still mixed.'];
  let cur=0;
  function draw(k){cur=k;
    const w=W(el),nar=w<470,pad=4;let b='',y=0;const sz=nar?Math.min(15,(w-pad*2)/12-2):14;
    R.forEach((r,i)=>{const show=i<=k,op=i===k?1:show?.6:.18;
      y+=15;b+=tx(pad,y,r.n,{fs:12.5,w:600,c:i===0?'var(--ink)':CH,op});b+=tx(pad+58,y,r.d,{fs:11.5,c:'var(--mute)',op});
      y+=6;b+=group(pad,y,sz,show?r.g[0]:0,i===0?CB:CH,show?'':'run',op);
      const lbl=show?r.g.map(v=>v+'/12').join(' \u2192 '):'';
      if(nar){y+=sz+14;b+=tx(pad,y,lbl,{fs:12,w:600,op})}else b+=tx(pad+12*(sz+2)+8,y+sz-2,lbl,{fs:12,w:600,op});
      y+=sz+(nar?6:8);
      if(i<3)b+=tx(pad,y+8,show&&i<k?'\u2193 harder rewrite after 12/12':'',{fs:11,c:CH,op:i<k?.9:0});y+=10;});
    y+=10;b+=tx(pad,y,'Fixed-task RL, same seed, every epoch',{fs:12,w:600,c:'var(--mute)'});y+=6;b+=group(pad,y,sz,12,CB,'',1);
    if(!nar)b+=tx(pad+12*(sz+2)+8,y+sz-2,'12/12, nothing to learn',{fs:12,c:'var(--mute)'});else{y+=sz+14;b+=tx(pad,y,'12/12, nothing to learn',{fs:12,c:'var(--mute)'});y-=sz}
    y+=sz+6;
    el.innerHTML=S(w,y,b,'Solve counts of the IPv4 checksum task across three harder rewrites, against fixed-task RL at 12 of 12');
    cap.textContent='Step '+(k+1)+' of 4. '+CAP[k];
  }
  RD.anim({card:'arTask',ctl:'arTaskCtl',n:4,draw,list:'sx-task',label:'Lineage step'});
  RD.onResize(()=>draw(cur));
})();

// ---------------- Fig. 4: results, four modes ----------------
(function(){
  const el=document.getElementById('arResSvg'),cap=document.getElementById('arResCap'),ttl=document.getElementById('arResT');if(!el)return;
  const M3=[['Base model','Base',CB],['Fixed-task RL','Fixed-task RL',CF],['ArtRL','ArtRL',CA]];
  function modes(m){
    if(m==='size'){const c=T.tb_main.cols.slice(1);return {t:'Fig. 4 · ArtRL ends above fixed-task RL at all three sizes',max:60,u:'avg@5 (%)',
      g:c.map((n,j)=>({n:n+(j===2?' (step 200)':''),b:M3.map(([r,l,col])=>({l,v:row('tb_main',r)[j],c:col}))})),
      cap:'Terminal-Bench 2.1 avg@5 over 89 tasks at the end of training: 22.2, 31.0, 40.2 at 9B; 31.7, 39.6, 46.1 at 35B-A3B; 42.9, 50.8, 56.0 at 122B-A10B (step 200). One run each; one evaluation standard error is about 2 to 5 points (derived).'}}
    if(m==='nine'){const S={'Base model':'Base','SFT on DeepSeek-V4.1-Flash, one random pass, full reasoning':'SFT, Flash, full','SFT on Qwen3.8-27B, one random pass, full reasoning':'SFT, Qwen, full','SFT on Qwen3.8-27B, shortest pass, thinking removed':'SFT, no thinking','SFT on Qwen3.8-27B, shortest pass, at most 8K thinking a turn':'SFT, short thinking','Tmax-9B (15K tasks), evaluated by the authors':'Tmax-9B','Offline difficulty filtering (604 of 1,235 seeds kept)':'Offline filtering','Fixed-task RL':'Fixed-task RL','ArtRL, task author without traces or memory (masked)':'Masked author','ArtRL with Qwen3.8-27B as coding agent':'Qwen3.8 author','ArtRL with GPT-5.6 as coding agent':'GPT-5.6 author','ArtRL (Claude Opus 5.5, the default)':'ArtRL (Opus 5.5)'};
      return {t:'Fig. 4 · At 9B, every alternative ends below ArtRL',max:45,u:'avg@5 (%)',g:[{n:'Qwen3.5-9B, Terminal-Bench 2.1',b:T.tb_9b.rows.map(r=>({l:S[r.cells[0]]||r.cells[0],v:r.v[1],c:/^ArtRL/.test(r.cells[0])?CA:r.cells[0]==='Fixed-task RL'?CF:CB}))}],
      cap:'avg@5: base 22.2; SFT variants 20.7, 22.9, 17.3, 31.5; Tmax-9B 26.5; offline filtering 30.3; fixed-task RL 31.0; ArtRL with the author masked 32.6, with Qwen3.8-27B 35.1, GPT-5.6 37.1, Claude Opus 5.5 40.2 (Tables M.1, M.2; §6.5).'}}
    if(m==='held'){const c=T.held_9b.cols.slice(1);return {t:'Fig. 4 · Gains carry to held-out benchmarks (9B)',max:100,u:'score (%)',
      g:c.map((n,j)=>({n,b:M3.map(([r,l,col])=>({l,v:row('held_9b',r)[j],c:col}))})).concat([{n:'Terminal-Bench 2.1 in Codex (unseen harness)',b:M3.map(([r,l,col])=>({l,v:row('harness',r)[1],c:col}))}]),
      cap:'SWE-bench Pro V2 40.3, 54.1, 57.2; AutomationBench full pass 10.6, 16.2, 21.7; AIME 2025 88.3, 93.9 and HLE pass@3 20.9, 25.2 (base not printed); Codex harness 16.9, 20.4, 31.2 (§6.3).'}}
    const c=T.tb_passk.cols.slice(1);return {t:'Fig. 4 · The lead holds at larger k (9B)',max:70,u:'pass@k (%)',
      g:c.map((n,j)=>({n,b:M3.map(([r,l,col])=>({l,v:row('tb_passk',r)[j],c:col}))})),
      cap:'pass@5 40.4, 49.4, 59.6; pass@20 55.6, 59.0, 63.4; pass@32 58.4, 61.8, 65.2 (32 attempts a task, unbiased estimator; Table M.3).'};
  }
  let mode='size';
  function draw(){
    const D=modes(mode),w=W(el),nar=w<460,pad=4,lw=nar?118:132,bh=13,vw=34;let b='',y=0;
    const X=v=>lw+(w-lw-vw-pad)*v/D.max;
    D.g.forEach(g=>{y+=15;b+=tx(pad,y,g.n,{fs:12,w:600});y+=6;
      g.b.forEach(r=>{b+=tx(lw-6,y+bh-2,r.l,{fs:11.5,a:'end',c:r.c===CB?'var(--mute)':r.c});
        if(r.v==null){b+=tx(lw+2,y+bh-2,'not printed',{fs:11,c:'var(--mute)'})}
        else{b+=rc(lw,y,X(r.v)-lw,bh,r.c,{op:r.c===CB?.55:.9});b+=tx(X(r.v)+4,y+bh-2,r.v.toFixed(1),{fs:11.5,c:'var(--ink)'})}
        y+=bh+4});y+=4});
    y+=6;b+=ln(lw,y,w-vw-pad,y,'var(--line)',{sw:1});b+=tx(lw,y+14,'0',{fs:11,c:'var(--mute)'});b+=tx(w-vw-pad,y+14,String(D.max),{fs:11,a:'end',c:'var(--mute)'});b+=tx((lw+w-vw)/2,y+14,D.u,{fs:11,a:'middle',c:'var(--mute)'});
    el.innerHTML=S(w,y+20,b,D.t);cap.textContent=D.cap;ttl.textContent=D.t;
  }
  const bar=document.getElementById('arResM');
  bar.querySelectorAll('button').forEach(x=>x.addEventListener('click',()=>{bar.querySelectorAll('button').forEach(z=>{z.classList.toggle('on',z===x);z.setAttribute('aria-pressed',z===x?'true':'false')});mode=x.dataset.m;draw()}));
  RD.onRender(draw);RD.onResize(draw);draw();
})();
})();
