// Lesson 16's Reading figures (plain HTML, drawn once; data in window.L16 from src/lesson/make_l16.py).
(function(){
  const D=window.L16, $=id=>document.getElementById(id);
  const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const pc=(x,d)=>(100*x).toFixed(d==null?1:d)+'%';
  const fmt=x=>Number(x).toLocaleString('en-GB');
  const bars=(rows,max,col)=>'<div class="l16-bars">'+rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><span class="nm" title="'+E(r.n)+'">'+E(r.n)+'</span><span class="track"><span class="fill" style="width:'+Math.max(0.4,100*r.v/max).toFixed(2)+'%;background:'+(r.c||col)+'"></span></span><span class="val">'+E(r.t)+'</span></div>').join('')+'</div>';
  const pend='<p class="small mute">The runs are queued on card 1; this figure fills in when they finish.</p>';

  // opening: before and after
  const dm=$('l16-demo');
  if(dm){const b=D.runs.base,a=D.runs.correct_s0;
    if(!b||!a)dm.innerHTML=pend;else dm.innerHTML=[0,2].map(i=>'<div class="l16-page"><div class="hd"><b>'+(i?'A sum it never saw':'A question about cats')+'</b></div>'+
      ['before','after'].map((w,j)=>{const r=(j?a:b).demo[i];return '<div class="l16-ba"><span class="k">'+(j?'after SFT':'before SFT')+'</span><pre><span class="l16-pp">'+E(r.prompt)+'</span>'+E(r.output)+'</pre></div>'}).join('')+'</div>').join('');}

  // section 1: one row
  const rf=$('l16-rowfig');
  if(rf){const t=D.toy;
    rf.innerHTML='<div class="l16-sub">As stored (JSON)</div><pre class="l16-json">'+E(JSON.stringify(t.messages,null,1))+'</pre>'+
      '<div class="l16-sub">As trained: '+t.pieces.length+' tokens, '+t.mask.filter(x=>x).length+' graded</div><div class="l16-tk">'+
      t.pieces.map((p,i)=>'<span class="'+(t.mask[i]?'g':'m')+'">'+E(p.replace(/\n/g,'\u21b5'))+(t.mask[i]?'<i>\u25cf</i>':'<i>&nbsp;</i>')+'</span>').join('')+'</div>';}

  // section 2: the recipe
  const rc=$('l16-recipefig');
  if(rc){const R=[['1. Environments','none: an SFT row needs none (lesson 17)'],['2. Tasks or prompts','a program draws two numbers of 3 to 5 digits and one of 4 wordings'],['3. A teacher\'s responses','a program writes the column-by-column steps and the sum'],['The test','1,000 more problems from the same program, held out']];
    rc.innerHTML='<div class="l16-grid2">'+R.map((r,i)=>'<div class="a'+(i==3?' t':'')+'">'+E(r[0])+'</div><div class="b'+(i==3?' t':'')+'">'+E(r[1])+'</div>').join('')+'</div>';}

  // section 3: Dolly categories
  const dl=$('l16-dolly');
  if(dl){const mx=Math.max(...D.dolly_cat.map(x=>x[1]));dl.innerHTML=bars(D.dolly_cat.map(([k,v])=>({n:k.replace(/_/g,' '),v:v,t:fmt(v)})),mx,'var(--c1)');}

  // section 4: the gate's verdicts
  const gf=$('l16-gatefig');
  if(gf){const pick=[0,1,4,11];const L=pick.map(i=>D.gate[i]).filter(Boolean);const h=D.gate_hi[0];
    gf.innerHTML='<ol class="l16-gate">'+L.map(x=>'<li><span class="x">\u2717</span><span><b>'+E(x.c)+'</b><br><span class="mute small">against "'+E(x.match)+'": ROUGE-L '+x.best.toFixed(2)+', turned away</span></span></li>').join('')+
      (h?'<li><span class="x">\u2717</span><span><b>'+E(h.b)+'</b><br><span class="mute small">against "'+E(h.a)+'": ROUGE-L '+h.f.toFixed(2)+', the opposite task, turned away if it comes second</span></span></li>':'')+'</ol>';}

  // section 5: distillation
  const ds=$('l16-distilfig');
  if(ds){const R=[['Our toy set','a program draws sums','a program (always right)','sparrow, 60M weights'],['OpenThoughts3','maths, code and science questions','QwQ-32B, 16 answers per question','students such as OpenThoughts3-7B']];
    ds.innerHTML=R.map(r=>'<div class="l16-flow"><div class="t">'+E(r[0])+'</div><div class="f"><span><i>prompts</i>'+E(r[1])+'</span><b>\u2192</b><span><i>teacher writes answers</i>'+E(r[2])+'</span><b>\u2192</b><span><i>student trained by SFT</i>'+E(r[3])+'</span></div></div>').join('');}

  // section 6: Dolci audit
  const dc=$('l16-dolcifig');
  if(dc){const mx=Math.max(...D.dolci.map(x=>x.n));dc.innerHTML=bars(D.dolci.map(x=>({n:x.g.replace(/ \(.*\)$/,''),v:x.n,t:fmt(x.n)})),mx,'var(--bad)')+
    '<p class="small mute">Total: '+fmt(D.dolci_total)+' of '+fmt(D.dolci_rows)+' rows ('+pc(D.dolci_total/D.dolci_rows)+').</p>';}

  // section 7: the experiment
  const xf=$('l16-expfig');
  if(xf){const R=D.runs;if(!R.correct_s0||!R.base){xf.innerHTML=pend;}else{
    const row=(lab,key,get)=>{const v=[0,1,2].map(s=>R[key+'_s'+s]).filter(Boolean).map(get);if(!v.length)return '';const m=v.reduce((a,b)=>a+b,0)/v.length;
      return '<div class="row"><span class="nm">'+E(lab)+'</span><span class="track"><span class="fill" style="width:'+(100*m).toFixed(1)+'%;background:var(--c1)"></span>'+v.map(x=>'<span class="dot" style="left:'+(100*x).toFixed(1)+'%"></span>').join('')+'</span><span class="val">'+pc(m,1)+'</span></div>'};
    const blk=(t,get)=>'<div class="l16-sub">'+t+'</div><div class="l16-bars l16-dots">'+D.arms.map(([k,l])=>row(l,k,get)).join('')+
      '<div class="row"><span class="nm">before SFT</span><span class="track"><span class="fill" style="width:'+(100*get(R.base)).toFixed(1)+'%;background:var(--mute)"></span></span><span class="val">'+pc(get(R.base),1)+'</span></div></div>';
    xf.innerHTML=blk('Answers sampled at temperature 1',r=>r.sampled.exact)+blk('Probability of the right digits (right steps given)',r=>r.final.p_answer)+blk('Greedy answers',r=>r.final.exact)+
      '<p class="small mute">A model that adds digit by digit without carrying would get '+pc(D.nocarry)+' of these sums right.</p>';}}

  // section 8: stages
  const fr=$('l16-frontfig');
  if(fr){const S=[['Pretraining','trillions of tokens of web text','front-loading mixes instruction and reasoning rows in here'],['Mid-training','the mix changes late in the run (lesson 12)','SmolLM3 uses the name for a separate short stage'],['SFT','prompts and answers, loss on the answer','this lesson\'s rows'],['Preferences, rewards','pairs, checkers, environments','lesson 17']];
    fr.innerHTML='<div class="l16-stages">'+S.map((s,i)=>'<div class="st'+(i<3?' on':'')+'"><b>'+E(s[0])+'</b><span>'+E(s[1])+'</span><em>'+E(s[2])+'</em></div>').join('<b class="ar">\u2192</b>')+'</div>';}
})();
