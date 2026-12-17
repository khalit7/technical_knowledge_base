// ---- Reading tab figures of lesson 11 (prefix rf). Data: window.RFD (22_js_rf_0data.js, written by src/make_data.py).
// The shared world figures (LTWD.lossCurves, sampleCard, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.RFD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const E=D.evals,R=D.runs,ACC='var(--acc)',MUTE='var(--mute)',C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',BAD='var(--bad)',GOOD='var(--good)';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const f2=v=>LTWD.fmt(v,2),f3=v=>(+v).toFixed(3),pc=v=>(100*v).toFixed(1)+'%';
const W=el=>Math.max(260,Math.floor(el.clientWidth||340));
const LC=(el,o)=>{LTWD.draw(el,'lossCurves',o);if(o.title)el.insertAdjacentHTML('afterbegin','<div style="font-size:12.5px;font-weight:600;margin:2px 0 4px">'+esc(o.title)+'</div>')};
const sub=(el,ids)=>{el.innerHTML=ids.map(i=>'<div id="'+i+'"></div>').join('');return ids.map($)};
const SVG=(w,h,b,label)=>'<svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+'" style="display:block;max-width:100%">'+b+'</svg>';
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const cap=(id,h)=>{const c=$(id);if(c)c.innerHTML=h};
const ev=k=>E[k]||null;

// horizontal bars: items [{label, v, color, txt, faint, err}], o {max, min, title, short, ref:{v,label}}
function bars(el,items,o){const w=W(el),narrow=w<460,lw=narrow?Math.min(132,w*0.40):178,rw=narrow?62:74,top=o.title?24:6,rh=narrow?26:28;
  const lo=o.min||0,pw=w-lw-rw-6,max=o.max||Math.max(...items.map(i=>i.v+(i.err||0))),X=v=>lw+pw*(v-lo)/(max-lo);let b='';
  if(o.title)b+=T(0,15,(narrow&&o.short)?o.short:o.title,{fs:12.5,w:600});
  items.forEach((it,i)=>{const y=top+i*rh;b+=T(lw-8,y+rh/2+4,it.label,{a:'end',fs:12,fill:it.faint?MUTE:'var(--ink)',w:it.bold?600:0});
    b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+Math.max(1,X(it.v)-lw).toFixed(1)+'" height="'+(rh-10)+'" rx="3" fill="'+(it.color||ACC)+'" opacity="'+(it.faint?0.35:0.9)+'"/>';
    if(it.err){const a=X(it.v-it.err),c=X(it.v+it.err),yy=y+rh/2;b+='<line x1="'+a.toFixed(1)+'" x2="'+c.toFixed(1)+'" y1="'+yy+'" y2="'+yy+'" stroke="var(--ink)" stroke-width="1.3"/>'}
    b+=T(X(it.v+(it.err||0))+5,y+rh/2+4,it.txt||f3(it.v),{fs:12,fill:it.faint?MUTE:'var(--ink)'})});
  const H=top+items.length*rh+(o.ref?18:6);
  if(o.ref){const x=X(o.ref.v);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-2)+'" y2="'+(H-14)+'" stroke="'+MUTE+'" stroke-dasharray="4 3"/>'+T(Math.min(Math.max(x,60),w-4),H-2,o.ref.label,{a:x>w-120?'end':'middle',fs:11,fill:MUTE})}
  el.innerHTML=SVG(w,H,b,o.title||'bars')}
const SE=k=>D.extras&&D.extras.se&&D.extras.se[k]?D.extras.se[k]:0;
const A3=(k,label,color,o)=>{const e=ev(k);return e?Object.assign({label,v:e.all_three,err:SE(k),txt:f3(e.all_three)+(SE(k)?' ± '+f3(SE(k)):''),color},o||{}):null};

// ---- opening: each stage's held-out score
function f0(){const el=$('rf-f0');if(!el)return;const Wd=D.world,g=D.extras&&D.extras.gold;
  const it=[['robin-base',MUTE],['robin-sft',C3],['robin-dpo',C2],['robin-grpo',ACC]].filter(([k])=>Wd[k]).map(([k,c])=>({label:k,v:Wd[k].all_three,txt:pc(Wd[k].all_three),color:c,bold:k==='robin-grpo'}));
  bars(el,it,{max:1,title:'Answers using all three words (800 held-out)',short:'All three words, held out',ref:g?{v:g.heldout,label:'gold stories '+pc(g.heldout)}:null});
  cap('rf-f0cap','Each checkpoint\'s share of 800 held-out answers (4 per held-out request, temperature 0.8) that use all three requested words, from the course world\'s evaluation. Dashed: the human-written gold stories of the same 200 requests'+(g?' ('+pc(g.heldout)+')':'')+'. This lesson\'s stage is the last bar.')}

// ---- section 1: the first step, 16 groups of 16 (stepper)
let A1=null;
function f1(){const el=$('rf-f1');if(!el||!D.step_one)return;const G=D.step_one.groups,X=D.extras&&D.extras.worked;
  const wk=X?X.index:0;
  const draw=i=>{const w=W(el),narrow=w<470,lw=narrow?0:150,top=22,cw=(w-lw-8)/16,r=Math.max(3.2,Math.min(8,cw*0.36)),rh=Math.max(2*r+5,narrow?15:19),H=top+16*rh+(i>=4?40:8);
    let b=T(lw,14,i===0?'16 requests (rows) × 16 answers':'green: passes the check',{fs:12,fill:MUTE});
    G.forEach((g,gi)=>{const y=top+gi*rh+rh/2,pass=g.r.reduce((a,c)=>a+c,0),same=pass===0||pass===16,dim=i>=2&&same,hl=i>=3&&gi===wk;
      if(hl)b+='<rect x="'+(lw-4)+'" y="'+(y-rh/2+1)+'" width="'+(w-lw)+'" height="'+(rh-2)+'" rx="5" fill="var(--acc2)" stroke="'+ACC+'"/>';
      if(!narrow)b+=T(lw-8,y+4,g.words.join(', '),{a:'end',fs:11,fill:dim?MUTE:'var(--ink)'});
      const mean=pass/16,sd=Math.sqrt(g.r.reduce((a,c)=>a+(c-mean)**2,0)/15);
      g.r.forEach((v,k)=>{const x=lw+cw*k+cw/2;let col=i===0?'var(--soft)':(v?GOOD:BAD),op=dim?0.25:1;
        if(i>=4&&!same){const adv=(v-mean)/(sd+1e-4),hh=Math.min(rh/2-1,Math.abs(adv)*rh*0.22);b+='<rect x="'+(x-r*0.55).toFixed(1)+'" y="'+(adv>0?y-hh:y).toFixed(1)+'" width="'+(r*1.1).toFixed(1)+'" height="'+hh.toFixed(1)+'" fill="'+(adv>0?GOOD:BAD)+'"/>';}
        else b+='<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r.toFixed(1)+'" fill="'+col+'" stroke="var(--line)" opacity="'+op+'"/>'});
    });
    if(i>=4)b+=T(lw,H-22,'bar up: advantage > 0 (made likelier); bar down: < 0',{fs:11.5,fill:MUTE})+T(lw,H-6,'all-same rows: advantage 0, no bar',{fs:11.5,fill:MUTE});
    el.innerHTML=SVG(w,H,b,'The first step of robin-grpo');
    const g=G[wk],p=g.r.reduce((a,c)=>a+c,0),tot=G.reduce((a,g)=>a+g.r.reduce((x,c)=>x+c,0),0),same=G.filter(g=>{const s=g.r.reduce((a,c)=>a+c,0);return s===0||s===16}).length;
    const C=['Setup: robin-dpo writes 16 answers to each of the step\'s 16 training requests, at temperature 1.0; one circle per answer'+(narrow?'':', the requested words on the left')+'.',
      tot+' of 256 answers pass (green), '+pc(tot/256)+'.',
      same+' of 16 groups are all the same (dimmed): their advantages are all 0.',
      'Worked group ('+g.words.join(', ')+'): '+p+' of 16 pass; mean '+f3(p/16)+(X?', standard deviation '+f3(X.std_sample)+'; advantage '+f2(X.adv_pass)+' for a pass, '+f2(X.adv_fail)+' for a failure.':'.'),
      'Each answer\'s tokens are weighted by its advantage: one AdamW step makes the green bars\' answers likelier and the red ones\' less likely.'];
    cap('rf-f1cap','<b>Step '+(i+1)+' of 5.</b> '+esc(C[i]))};
  if(!A1)A1=RD.anim({card:'rf-f1card',ctl:'rf-f1ctl',n:5,draw,label:'Step of the first GRPO step',list:'rf-sx1'});
  draw(A1.i)}

// ---- section 2: what the check refuses, and partial credit
function f2fig(){const el=$('rf-f2');if(!el)return;const [a,b]=sub(el,['rf-f2a','rf-f2b']);const X=D.extras&&D.extras.check,ex=X&&X.example;
  if(ex)LTWD.draw(a,'sampleCard',{model:'gold story (human-written)',prompt:'Words: '+ex.words.join(', '),words:ex.words,text:ex.story,maxChars:520,note:'reward 0: "'+ex.story_form.join('", "')+'" is not a form of "'+ex.missed+'" the check accepts'});
  b.style.marginTop='12px';const it=[];
  if(X)it.push({label:'gold stories, held out',v:X.heldout.rate,txt:pc(X.heldout.rate),color:MUTE},{label:'gold stories, train pool',v:X.train_pool.rate,txt:pc(X.train_pool.rate),color:MUTE});
  [['robin-dpo','robin-dpo (start)',C2],['long-s200','GRPO, all or nothing',ACC],['frac','GRPO, partial credit',C4]].forEach(([k,l,c])=>{const z=A3(k,l,c);if(z)it.push(z)});
  if(it.length)bars(b,it,{max:1,title:'Pass all three: human stories and two rewards',short:'Pass all three'});
  cap('rf-f2cap',(ex?'Upper: the gold story of the first held-out request (in the split\'s order) that fails only because of an irregular form. ':'')+'Lower: the share passing all three words; the two GRPO runs differ only in the reward (1 or 0, or the fraction of the three words used), 200 steps each, scored on 800 held-out answers; ± one standard error over requests.')}

// ---- section 3: the run's curves, and the guest
function f3run(){const el=$('rf-f3');if(!el)return;const L=R.long;if(!L)return;const cut=a=>(a||[]).filter(p=>p[0]<=200);
  const [a,b,c,d]=sub(el,['rf-f3a','rf-f3b','rf-f3c','rf-f3d']);const cu=(D.curves.long||[]).filter(p=>p[0]<=200);
  LC(a,{height:210,runs:[{name:'training reward (T 1.0)',points:cut(L.reward10),color:ACC},{name:'held-out all three (T 0.8)',points:cu,color:C2,dots:true}],yRange:[0.75,1],xRange:[0,200],xLabel:'step',yLabel:'share passing',yFmt:v=>v.toFixed(2),title:'Reward and held-out score'});
  LC(b,{height:150,runs:[{name:'KL from robin-dpo (per token)',points:cut(L.kl10),color:C3}],xRange:[0,200],xLabel:'step',yLabel:'nats',yFmt:v=>v.toFixed(3),title:'How far robin moved'});
  LC(c,{height:150,runs:[{name:'answer tokens',points:cut(L.len10),color:C4}],xRange:[0,200],xLabel:'step',yLabel:'tokens',yFmt:v=>v.toFixed(0),title:'Answer length (ended by itself: '+pc(L.first10.ended)+' at first, '+pc(cut(L.ended10).slice(-1)[0][1])+' at step 200)'});
  LC(d,{height:150,runs:[{name:'groups that teach (of 16)',points:cut(L.same10).map(p=>[p[0],16-p[1]]),color:C5}],xRange:[0,200],yRange:[0,16],xLabel:'step',yLabel:'groups',yFmt:v=>v.toFixed(0),title:'Groups that mix passes and failures'});
  cap('rf-f3cap','The run that made robin-grpo (regenerated to the bit), 200 steps of 256 answers. Lines: means of 10 steps (2,560 answers). Dots: the held-out score (800 answers at temperature 0.8) at steps 0, 25, 50, 100, 150 and 200.');
  const gl=$('rf-f3g'),Gs=D.guest;if(!gl||!Gs)return;const [ga,gb]=sub(gl,['rf-f3ga','rf-f3gb']);
  LC(ga,{height:190,runs:[{name:'reward (T 1.0)',points:Gs.reward10,color:ACC},{name:'held-out (greedy)',points:Gs.evals.map(e=>[e.step,e.accuracy]),color:C2,dots:true},{name:'cut off (training)',points:Gs.cut10,color:MUTE,dash:'4 3'}],yRange:[0,1],xLabel:'step',yLabel:'share',yFmt:v=>v.toFixed(1),title:'GSM8K: reward, held-out accuracy, cut-offs'});
  LC(gb,{height:170,runs:[{name:'training answers',points:Gs.len10,color:C4},{name:'held-out answers (greedy)',points:Gs.evals.map(e=>[e.step,e.length]),color:C3,dots:true}],xLabel:'step',yLabel:'tokens',yFmt:v=>v.toFixed(0),title:'Answer length'});
  cap('rf-f3gcap','Guest: Qwen2.5-0.5B-Instruct, '+Gs.steps_run+' GRPO steps of 16 GSM8K training problems × 8 answers (temperature 1.0, at most 512 new tokens, β 0.04). Lines: means of 10 steps (dashed: training answers that hit the 512-token limit, so they never reached their final answer). Dots: 300 GSM8K test problems, one greedy answer each; one standard error is about 0.03.')}

// ---- section 4: how often a group is all the same, and G = 4 against 16
function f4(){const el=$('rf-f4');if(!el||!D.extras||!D.extras.p_same)return;const [a,b]=sub(el,['rf-f4a','rf-f4b']);const P=D.extras.p_same;
  const runs=[[4,C4],[8,C3],[16,ACC]].map(([g,c])=>({name:'G = '+g,points:P.curve.map(p=>[p.p,p['g'+g]]),color:c}));
  LC(a,{height:200,runs,xRange:[0.5,1],yRange:[0,1],vlines:[{x:P.p_start,label:'start'},{x:P.p_end,label:'end'}],xLabel:'pass rate p of a request',yLabel:'P(group all the same)',xFmt:v=>v.toFixed(1),yFmt:v=>v.toFixed(1),title:'Chance a group teaches nothing'});
  b.style.marginTop='12px';const it=[A3('robin-dpo','robin-dpo (start)',C2),A3('g4','64 requests × 4',C4),A3('g8','32 requests × 8',C3),A3('long-s200','16 requests × 16',ACC)].filter(Boolean);
  bars(b,it,{min:0.7,max:1,title:'Held-out all three after 51,200 answers',short:'All three after 51,200 answers'});
  cap('rf-f4cap','Upper: p<sup>G</sup> + (1 − p)<sup>G</sup> for a request passed with probability p; the marks are robin\'s training pass rate over the first and last 10 steps. Lower: runs differing only in how the 256 answers of a step are split; 200 steps each, ± one standard error over the 200 held-out requests (the axis starts at 0.7).')}

// ---- section 5: beta
function f5(){const el=$('rf-f5');if(!el)return;const [a,b]=sub(el,['rf-f5a','rf-f5b']);
  const B=[['beta0.01','β = 0.01',C4],['long','β = 0.04 (robin-grpo)',ACC],['beta0.16','β = 0.16',C3]].filter(([k])=>R[k]);
  LC(a,{height:200,runs:B.map(([k,l,c])=>({name:l,points:R[k].kl10.filter(p=>p[0]<=200),color:c})),xRange:[0,200],xLabel:'step',yLabel:'nats per token',yFmt:v=>v.toFixed(3),title:'KL from robin-dpo during the run'});
  b.style.marginTop='12px';const ek=k=>k==='long'?'long-s200':k;
  const it=B.map(([k,l,c])=>A3(ek(k),l,c)).filter(Boolean);
  bars(b,it,{min:0.7,max:1,title:'Held-out all three',short:'Held-out all three'});
  cap('rf-f5cap','Three runs from robin-dpo, the same in everything but β, 200 steps each. Upper: the anchor\'s per-token estimate on the training answers, means of 10 steps. Lower: 800 held-out answers each, ± one standard error (the axis starts at 0.7). The KL per answer and the costs of each run: Advanced, A3.')}

// ---- section 6: where the time goes; a longer run
function f6(){const el=$('rf-f6');if(!el)return;const [a,b]=sub(el,['rf-f6a','rf-f6b']);const w=W(a),narrow=w<460;
  const rows=[];if(D.world_timing)rows.push(['robin (256 answers)',D.world_timing.sample_s,D.world_timing.step_s]);if(D.guest)rows.push(['guest (128 answers)',D.guest.sample_s,D.guest.step_s]);
  let s=T(0,15,'Seconds per step: writing the answers, and the rest',{fs:12.5,w:600});const lw=narrow?118:150,pw=w-lw-60,top=26,rh=34,mx=Math.max(...rows.map(r=>r[2]));
  rows.forEach(([l,sm,st],i)=>{const y=top+i*rh,x1=lw+pw*sm/mx,x2=lw+pw*st/mx;s+=T(lw-8,y+19,l,{a:'end',fs:12});
    s+='<rect x="'+lw+'" y="'+(y+6)+'" width="'+(x1-lw).toFixed(1)+'" height="20" fill="'+ACC+'" rx="3"/><rect x="'+x1.toFixed(1)+'" y="'+(y+6)+'" width="'+Math.max(1,x2-x1).toFixed(1)+'" height="20" fill="'+C3+'" rx="3"/>';
    s+=T(x2+5,y+20,f2(st)+' s',{fs:12})});
  const lx=narrow?4:lw;s+=T(lx,top+rows.length*rh+12,'■ writing',{fs:11.5,fill:ACC})+T(lx+70,top+rows.length*rh+12,narrow?'■ the rest (score, train)':'■ scoring, forward, backward, step',{fs:11.5,fill:C3});
  a.innerHTML=SVG(w,top+rows.length*rh+20,s,'Time per step');
  b.style.marginTop='12px';const cu=D.curves.long||[];
  LC(b,{height:200,runs:[{name:'held-out all three',points:cu,color:C2,dots:true},{name:'training reward',points:R.long?R.long.reward10:[],color:ACC}],yRange:[0.75,1],xRange:[0,400],vlines:[{x:200,label:'robin-grpo'}],xLabel:'step',yLabel:'share passing',yFmt:v=>v.toFixed(2),title:'The same run continued to 400 steps'});
  cap('rf-f6cap','Upper: mean seconds per step of the run that made robin-grpo (and of the guest), the sampling call timed separately. Lower: the run of section 3 continued to 400 steps (102,400 answers); dots: 800 held-out answers at the saved steps.')}

// ---- section 7: three ways to spend the answers
function f7(){const el=$('rf-f7');if(!el)return;const [a,b]=sub(el,['rf-f7a','rf-f7b']);
  const it=[A3('robin-dpo','robin-dpo (start)',MUTE),A3('rft','RFT on the passes',C3),A3('rft_lr1e-4','RFT, 10× the rate',C5),A3('dpo2','two more DPO rounds',C2),A3('long-s200','GRPO (robin-grpo)',ACC,{bold:true})].filter(Boolean);
  bars(a,it,{min:0.7,max:1,title:'Held-out all three, from robin-dpo',short:'All three, from robin-dpo'});
  b.style.marginTop='12px';const it2=[A3('robin-sft','robin-sft (start)',MUTE),A3('from_sft','GRPO from robin-sft',C4),A3('robin-dpo','robin-dpo',C2),A3('long-s200','GRPO from robin-dpo',ACC)].filter(Boolean);
  bars(b,it2,{min:0.3,max:1,title:'Where to start: GRPO from robin-sft or robin-dpo',short:'Start from SFT or DPO'});
  cap('rf-f7cap','Upper: three uses of about 51,000 answers sampled from robin-dpo (DPO: 2 answers to each training request per round). Lower: the same 200 GRPO steps from either start. 800 held-out answers each, ± one standard error over requests.')}

// ---- section 8: the measures the check does not see
function f8(){const el=$('rf-f8');if(!el)return;const ks=[['robin-sft',C3],['robin-dpo',C2],['robin-grpo',ACC],['beta0.01','var(--c6)']].filter(([k])=>ev(k));if(!ks.length)return;
  const lab=k=>k==='beta0.01'?'GRPO, β = 0.01':k;const g=D.extras&&D.extras.check;
  const M=[['mentions','Uses of the requested words per answer',v=>LTWD.fmt(v,1),g?{v:g.heldout.mentions,label:'gold stories '+LTWD.fmt(g.heldout.mentions,1)}:null],
    ['repeats','Repeated 3-grams per answer',v=>f2(v)],['answer_tokens','Answer tokens',v=>LTWD.fmt(v,1)],['ended','Ended by itself',pc],
    ['story_words_loss','Story-words loss (nats, lower is better)',v=>f3(v)]];
  const els=sub(el,M.map((m,i)=>'rf-f8'+i));
  M.forEach(([k,t,fmt,ref],i)=>{const it=ks.map(([m,c])=>({label:lab(m),v:ev(m)[k],txt:fmt(ev(m)[k]),color:c}));
    if(i)els[i].style.marginTop='8px';const lo=Math.min(...it.map(x=>x.v)),hi=Math.max(...it.map(x=>x.v),ref?ref.v:0);
    bars(els[i],it,{min:k==='story_words_loss'?1.42:k==='ended'?0.85:0,max:k==='story_words_loss'?1.45:k==='ended'?1:hi*1.1,title:t,ref})});
  cap('rf-f8cap','The same 800 held-out answers per model (temperature 0.8; the β = 0.01 run of section 5 for comparison); story-words loss: lesson 8\'s measure on plain stories (axis 1.42 to 1.45). None of these is in the reward.');
  const bt=$('rf-bent'),X=D.extras&&D.extras.bent;if(!bt||!X||!X['robin-grpo'])return;const [a,b]=sub(bt,['rf-benta','rf-bentb']);
  LTWD.draw(a,'sampleCard',{model:'robin-dpo',prompt:'Words: '+X.words.join(', '),words:X.words,text:X['robin-dpo'],seed:X.seed,maxChars:460});b.style.marginTop='10px';
  LTWD.draw(b,'sampleCard',{model:'robin-grpo',prompt:'Words: '+X.words.join(', '),words:X.words,text:X['robin-grpo'],seed:X.seed,maxChars:460})}

function fsum(){const el=$('rf-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'rl'});
  const t=$('rf-sumtab');if(t&&D.sumtab)t.innerHTML='<tr><th>Setting</th><th>On robin (held-out all three)</th><th>At scale</th></tr>'+D.sumtab.map(r=>'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+r[2]+'</td></tr>').join('');
  const rt=$('rf-runs');if(rt&&D.runtab)rt.innerHTML='<tr>'+D.runtab.head.map((h,i)=>'<th'+(i?' class="n"':'')+'>'+h+'</th>').join('')+'</tr>'+D.runtab.rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(i?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>').join('')}

function draw(){[f0,f1,f2fig,f3run,f4,f5,f6,f7,f8,fsum].forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(f.name+": "+(e&&e.stack||e));else throw e}})}
RD.onRender(draw);RD.onResize(draw);if(document.readyState!=='loading')draw();else document.addEventListener('DOMContentLoaded',draw);
})();
