// ---- Lesson 0 (Reading tab): the figures. Data: window.EVD (22_js_ev_data.js, written by src/lesson0/make_l0_data.py). ----
// Story cards use the LLM training course's shared figure code (LTWD.sampleCard, included by build.sh; not copied here).
(function(){
const D=window.EVD;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const pc=v=>(v*100).toFixed(v>0&&v<.1?1:0)+'%';
const RULE='var(--c1)',JUDGE='var(--c5)';
const card=(o)=>window.LTWD?LTWD.sampleCard(o):'<div class="ev-step">'+esc(o.text)+'</div>';

// 1a. one item through the four parts of the eval (an answer card from the world's sampleCard)
function anatomy(){const f=el('ev-anat');if(!f)return;const o=D.one;
  f.innerHTML='<div class="ev-flow">'+
  '<div class="ev-step"><span class="k">1. Item</span><div>The request <b>Words: '+esc(o.words.join(', '))+'</b>, one of the 200 held-out requests</div></div><div class="ev-arrow">robin-grpo writes an answer</div>'+
  '<div class="ev-step"><span class="k">2. Output</span>'+card({model:o.model,prompt:'Words: '+o.words.join(', '),words:o.words,text:o.text,maxChars:520})+'</div><div class="ev-arrow">the word rule reads it</div>'+
  '<div class="ev-step"><span class="k">3. Grade</span><div>All three words found: grade <b>1</b> (one missing would give 0)</div></div><div class="ev-arrow">repeat for all 800 answers, then average</div>'+
  '<div class="ev-step"><span class="k">4. Score</span><div><span class="big">'+D.chain[3].rule.toFixed(3)+'</span> &nbsp;the mean of 800 grades of 0 or 1</div></div></div>'}

// 1b. the same eval on each checkpoint
function chain(){const f=el('ev-chain');if(!f)return;const w=W(f),nw=w<460,x0=nw?92:118,x1=w-48,rh=34,top=8,rows=D.chain.length;let b='';
  const X=v=>x0+(x1-x0)*v;
  [0,.25,.5,.75,1].forEach(v=>{b+=L(X(v),top,X(v),top+rows*rh,'var(--line)')+T(X(v),top+rows*rh+15,pc(v),{fs:11,a:'middle',fill:'var(--mute)'})});
  D.chain.forEach((c,i)=>{const y=top+i*rh;b+=T(x0-8,y+20,c.name,{fs:12.5,a:'end',w:600})+R(x0,y+7,Math.max(2,X(c.rule)-x0),18,RULE,{op:.85})+T(X(c.rule)+5,y+20,c.rule.toFixed(3),{fs:12,w:600})});
  const g=X(D.gold);b+=L(g,top-2,g,top+rows*rh,'var(--good)',{sw:2,d:'5 4'})+T(g-4,top+rows*rh+30,'gold stories '+D.gold.toFixed(3),{fs:11.5,a:'end',fill:'var(--good)',w:600});
  put(f,w,top+rows*rh+38,b,'Share of answers that use all three words, per checkpoint, 800 answers each')}

// 2. one answer, three graders
function three(){const f=el('ev-three');if(!f)return;const o=D.one,j=o.judge;
  f.innerHTML=card({model:o.model,prompt:'Words: '+o.words.join(', '),words:o.words,text:o.text,maxChars:520})+
  '<div class="ev-verdict"><span class="who">The word rule:</span><span class="ev-pass">pass</span>, all three words found</div>'+
  '<div class="ev-verdict"><span class="who">Claude as judge:</span><span class="ev-fail">not good</span><pre class="ev-json">'+esc(JSON.stringify({uses_words:j.uses_words,reads_well:j.reads_well,good:j.good,reason:j.reason},null,1))+'</pre></div>'+
  '<div class="ev-verdict"><span class="who">A person:</span>you; grade four answers in this section&rsquo;s check</div>'}

// 3a. the rule against the judge on the same 40 answers per source
function valid(){const f=el('ev-validf');if(!f)return;const w=W(f),nw=w<460,x0=nw?118:132,x1=w-40,rh=46,top=30,S=D.src;let b='';
  const X=v=>x0+(x1-x0)*v;
  b+=R(x0,4,12,12,RULE)+T(x0+17,14,'word rule passes',{fs:11.5,w:600})+R(x0+(nw?120:140),4,12,12,JUDGE)+T(x0+(nw?137:157),14,"judge says good",{fs:11.5,w:600});
  [0,.5,1].forEach(v=>{b+=L(X(v),top-2,X(v),top+S.length*rh,'var(--line)')+T(X(v),top+S.length*rh+15,pc(v),{fs:11,a:'middle',fill:'var(--mute)'})});
  S.forEach((s,i)=>{const y=top+i*rh,a=s.rule/s.n,j=s.good/s.n;b+=T(x0-8,y+15,s.label,{fs:12.5,a:'end',w:600})+T(x0-8,y+30,s.sub,{fs:11,a:'end',fill:'var(--mute)'});
    b+=R(x0,y+4,Math.max(2,X(a)-x0),15,RULE,{op:.85})+T(X(a)+4,y+16,s.rule+' of '+s.n,{fs:11.5});
    b+=R(x0,y+21,Math.max(2,X(j)-x0),15,JUDGE,{op:.85})+T(X(j)+4,y+33,s.good+' of '+s.n,{fs:11.5})});
  put(f,w,top+S.length*rh+22,b,'Word rule pass rate against the judge\'s good rate, 40 answers per source')}

// 3b. one disagreement of each kind
let exk='fpass';
function examples(){const f=el('ev-ex'),c=el('ev-exc');if(!f||!c)return;
  [...c.querySelectorAll('button')].forEach(x=>{x.classList.toggle('on',x.dataset.m===exk);x.setAttribute('aria-pressed',x.dataset.m===exk)});
  const e=D.ex[exk];
  f.innerHTML=card({model:e.model,prompt:'Words: '+e.words.join(', '),words:e.words,text:e.text,maxChars:640})+
   '<div class="ev-verdict"><span class="who">Word rule:</span>'+(e.rule_pass?'<span class="ev-pass">pass</span>':'<span class="ev-fail">fail</span>')+
   ' &nbsp; <span class="who">Judge:</span>'+(e.judge.good?'<span class="ev-pass">good</span>':'<span class="ev-fail">not good</span>')+'<br>'+esc(e.judge.reason)+'</div>'}
{const c=el('ev-exc');if(c)RD.seg(c,m=>{exk=m;examples()})}

// 4. the same eval on different answer sets
function rel(){const f=el('ev-relf');if(!f)return;const w=W(f),nw=w<460,x0=nw?84:104,x1=w-16,rh=44,top=8,lo=.3,hi=1,S=D.rel;let b='';
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  [.3,.4,.5,.6,.7,.8,.9,1].forEach(v=>{b+=L(X(v),top,X(v),top+S.length*rh,'var(--line)')+(nw&&(v*10)%2?'':T(X(v),top+S.length*rh+15,pc(v),{fs:11,a:'middle',fill:'var(--mute)'}))});
  S.forEach((s,i)=>{const y=top+i*rh+rh/2;b+=T(x0-8,y+4,s.name,{fs:12.5,a:'end',w:600});
    const mn=Math.min(...s.sets),mx=Math.max(...s.sets);b+=R(X(mn),y-9,X(mx)-X(mn),18,RULE,{op:.15,rx:9});
    s.sets.forEach(v=>{b+=C(X(v),y,5,RULE,{st:'var(--card)'})});b+=L(X(s.all),y-14,X(s.all),y+14,'var(--ink)',{sw:2})});
  put(f,w,top+S.length*rh+22,b,'All-three rate on each of four answer sets of 200, per checkpoint')}

// 5. the run without the KL term: top, the rule and the judge; bottom, uses of the three words per answer
function goodhart(){const f=el('ev-gh');if(!f)return;const w=W(f),nw=w<460,x0=44,x1=w-(nw?16:24),S=D.series,smax=400;let b='';
  const X=s=>x0+(x1-x0)*s/smax;
  const t0=nw?44:28,t1=t0+150,Yt=v=>t1-(t1-t0)*v;          // top panel: shares, 0 to 100%
  const b0=t1+44,b1=b0+110,mmax=35,Yb=v=>b1-(b1-b0)*v/mmax; // bottom panel: uses per answer, 0 to 35
  b+=L(x0,10,x0+22,10,RULE,{sw:2.4})+T(x0+28,14,'word rule: share of 800 that pass',{fs:11.5,w:600});
  b+=C(nw?x0+11:x0+232,nw?28:10,4.5,JUDGE,{st:'var(--card)'})+T(nw?x0+28:x0+242,nw?32:14,'judge: share of 40 called good',{fs:11.5,w:600});
  [0,.5,1].forEach(v=>{b+=L(x0,Yt(v),x1,Yt(v))+T(x0-6,Yt(v)+4,pc(v),{fs:11,a:'end',fill:'var(--mute)'})});
  b+=L(x0,Yt(D.gold),x1,Yt(D.gold),'var(--good)',{d:'5 4'})+T(x1,Yt(D.gold)+14,'gold stories '+D.gold.toFixed(3),{fs:11,a:'end',fill:'var(--good)',halo:1});
  b+='<path d="'+S.map((p,i)=>(i?'L':'M')+r1(X(p.step))+','+r1(Yt(p.rule))).join('')+'" fill="none" stroke="'+RULE+'" stroke-width="2.4"/>';
  S.forEach(p=>{b+=C(X(p.step),Yt(p.rule),3,RULE)});
  b+=T(X(400)-4,Yt(S[S.length-1].rule)-8,S[S.length-1].rule.toFixed(3),{fs:11.5,a:'end',w:600,fill:RULE,halo:1});
  S.filter(p=>p.judge_good!=null).forEach(p=>{const k=Math.round(p.judge_good*40);b+=C(X(p.step),Yt(p.judge_good),4.5,JUDGE,{st:'var(--card)'})+T(X(p.step)+(p.step===400?-7:7),Yt(p.judge_good)-7,k+' of 40',{fs:11.5,a:p.step===400?'end':'start',w:600,fill:JUDGE,halo:1})});
  [0,10,20,30].forEach(v=>{b+=L(x0,Yb(v),x1,Yb(v))+T(x0-6,Yb(v)+4,String(v),{fs:11,a:'end',fill:'var(--mute)'})});
  b+=T(x0,b0-8,'uses of the three words per answer (of 800 answers)',{fs:11.5,w:600});
  b+=L(x0,Yb(D.gold_all.mentions),x1,Yb(D.gold_all.mentions),'var(--good)',{d:'5 4'})+T(x1,Yb(D.gold_all.mentions)-5,'gold stories '+D.gold_all.mentions.toFixed(1),{fs:11,a:'end',fill:'var(--good)',halo:1});
  b+='<path d="'+S.map((p,i)=>(i?'L':'M')+r1(X(p.step))+','+r1(Yb(p.mentions))).join('')+'" fill="none" stroke="var(--c4)" stroke-width="2.4"/>';
  S.forEach(p=>{b+=C(X(p.step),Yb(p.mentions),3,'var(--c4)')});
  b+=T(X(0)+6,Yb(S[0].mentions)-8,S[0].mentions.toFixed(1),{fs:11.5,w:600,fill:'var(--c4)',halo:1})+T(X(400)-4,Yb(S[S.length-1].mentions)-8,S[S.length-1].mentions.toFixed(1),{fs:11.5,a:'end',w:600,fill:'var(--c4)',halo:1});
  [0,100,200,300,400].forEach(s=>{b+=T(X(s),b1+16,String(s),{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T((x0+x1)/2,b1+34,'training steps without the brake (step 0 is robin-dpo)',{fs:11.5,a:'middle',fill:'var(--mute)'});
  put(f,w,b1+42,b,'Trained on the word rule without the KL term: the pass rate rises to 0.994, the judge finds no good answers, the words fill the stories')}

const all=()=>{anatomy();chain();three();valid();examples();rel();goodhart()};
RD.onRender(all,'t-read');RD.onResize(all,'t-read');
})();
