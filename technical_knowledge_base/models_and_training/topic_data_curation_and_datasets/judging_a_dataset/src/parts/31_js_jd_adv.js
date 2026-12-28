// ---- Advanced tab: A2 and A3 tables (window.JD), the older pages' study viewer and DCLM bars (window.JDO), the predict box ----
(function(){
  if(!window.JD||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,J=window.JD,O=window.JDO||{ablations:[]};
  const TESTS=[['hellaswag','HellaSwag'],['arc_easy','ARC-Easy'],['piqa','PIQA'],['sciq','SciQ'],['lambada','LAMBADA'],['winogrande','Winogrande'],['copa','COPA']];
  const f=(v,d)=>v==null?'n/a':(+v).toFixed(d);
  function rules(){const el=$('jd-a2-t');if(!el)return;const C=J.criteria;
    const row=(name,m,kept)=>{const c=C[m];const cl=(ok)=>ok?'':' no';return '<tr'+(kept?' class="on"':'')+'><td>'+name+'</td><td class="n'+cl(c.monotonicity>=0.5)+'">'+f(c.monotonicity,3)+'</td><td class="n'+cl(c.snr>=20)+'">'+f(c.snr,1)+'</td><td class="n'+cl(c.non_randomness==null||c.non_randomness>=3)+'">'+f(c.non_randomness,1)+'</td><td class="'+(c.passes?'ok':'no')+'">'+(c.passes?'passes':'fails')+'</td></tr>'};
    let h='<table class="jd-t"><tr><th>Score</th><th class="n">Monotonicity</th><th class="n">Signal to noise</th><th class="n">Non-randomness</th><th>All three</th></tr>';
    [['bpb_c4_domains','bits per byte, C4'],['bpb_wikipedia','bits per byte, Wikipedia'],['bpb_fineweb_edu','bits per byte, FineWeb-Edu']].forEach(([m,n])=>{h+=row(n,m,false)});
    TESTS.forEach(([t,n])=>{h+=row('<b>'+n+'</b> accuracy',t+'_acc',['hellaswag','arc_easy','piqa','sciq'].includes(t));h+=row(n+' probability of the right answer',t+'_pc',false);h+=row(n+' probability per character of the right ending',t+'_cp',false)});
    el.innerHTML=h+'</table><p class="small mute">Highlighted: the accuracy rows that decide which tests are kept. Thresholds: monotonicity 0.5, signal to noise 20, non-randomness 3; a failing value is in the warm colour.</p>'}
  function accpc(){const el=$('jd-a3-t');if(!el)return;const K=J.comparisons;
    let h='<table class="jd-t"><tr><th>Test</th><th class="n">WET pipeline minus raw pool: accuracy</th><th class="n">same: probability</th><th class="n">FineWeb rows minus WET pipeline: accuracy</th><th class="n">same: probability</th></tr>';
    TESTS.slice(0,4).forEach(([t,n])=>{const a=K.first_wet_vs_raw_wet,b=K.fineweb_vs_first_wet;h+='<tr><td>'+n+'</td><td class="n">'+f(a[t+'_acc'].gap_sd,1)+'</td><td class="n">'+f(a[t+'_pc'].gap_sd,1)+'</td><td class="n">'+f(b[t+'_acc'].gap_sd,1)+'</td><td class="n">'+f(b[t+'_pc'].gap_sd,1)+'</td></tr>'});
    el.innerHTML=h+'</table><p class="small mute">Each cell: the difference of the means divided by the pooled spread of the two recipes for that score; positive means the first-named recipe scores higher. Under 3 in size: cannot tell.</p>'}
  const bars=(rows,opt)=>{opt=opt||{};const lo=opt.lo!=null?opt.lo:0,mx=opt.hi!=null?opt.hi:Math.max(...rows.map(r=>r[1])),d=v=>opt.dec!=null?(+v).toFixed(opt.dec):String(v);
    return '<div class="jd-bars">'+rows.map(r=>{const hl=opt.hl&&opt.hl(r[0]);return '<div class="row'+(hl?' hl':'')+'"><span class="nm" title="'+esc(r[0])+'">'+esc(r[0])+'</span><span class="track"><span class="fill" style="width:'+Math.max(1,100*(r[1]-lo)/(mx-lo)).toFixed(1)+'%;background:'+(hl?'var(--c2)':'var(--c1)')+'"></span></span><span class="val">'+d(r[1])+'</span></div>'}).join('')+'</div>'};
  const study=id=>O.ablations.find(s=>s.id===id);
  function dclm(){const el=$('jd-dclm');if(!el)return;const s=study('dclm_t4');if(!s)return;const rows=s.rows.slice().sort((a,b)=>a[1]-b[1]);
    el.innerHTML=bars(rows,{lo:0,hi:45,dec:1,hl:n=>/fastText/.test(n)})}
  let sid='nem_t5',alt=false;
  function studies(){const el=$('jd-st');if(!el)return;const S=O.ablations;const ch=$('jd-st-chips');
    if(!ch.dataset.done){ch.dataset.done=1;ch.innerHTML=S.map(s=>'<button data-s="'+s.id+'"'+(s.id===sid?' class="on"':'')+'>'+esc(s.title.split(':')[0])+'</button>').join('');
      ch.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;sid=b.dataset.s;alt=false;ch.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));studies()})}
    const s=study(sid),useAlt=alt&&s.alt,rows=useAlt?s.alt.rows:s.rows,metric=useAlt?s.alt.metric:s.metric;
    const ownRe=s.own&&s.own[0]!=='('?new RegExp('^'+s.own.split(' (')[0].replace(/[.*+?^${}()|[\]\\]/g,'\\$&')):null;
    const vals=rows.map(r=>r[1]),mn=Math.min(...vals),dec=vals.some(v=>v<1)?(vals.some(v=>String(v).split('.')[1]&&String(v).split('.')[1].length>2)?3:2):(vals.some(v=>!Number.isInteger(v*10))?2:1);
    el.innerHTML='<div class="jd-ttl" style="margin:4px 0">'+esc(s.title)+'</div><div class="small">'+esc(s.who)+', '+esc(s.date)+'. '+esc(s.setup)+'. Metric: <b>'+esc(metric)+'</b>. '+(ownRe?'<span class="jd-pub">vendor</span> for '+esc(s.own)+', <span class="jd-pubi">independent</span> for the rest.':'<span class="jd-pubi">independent</span> of every corpus shown.')+'</div>'+
      bars(rows,{lo:mn*0.9,dec:dec,hl:n=>ownRe&&ownRe.test(n)})+
      (s.alt?'<button id="jd-st-alt" class="'+(useAlt?'on':'')+'">'+(useAlt?'Back to '+esc(s.metric):'Show '+esc(s.alt.metric))+'</button>':'')+
      '<p class="small">'+esc(s.note)+' <a href="'+esc(s.src)+'" target="_blank" rel="noopener noreferrer">Source</a>. Bars start at 90% of the smallest value, so short differences look long: read the numbers.</p>';
    const b=$('jd-st-alt');if(b)b.addEventListener('click',()=>{alt=!alt;studies()})}
  function prd(){const box=$('jd-prd');if(!box||box.dataset.done)return;box.dataset.done=1;
    box.addEventListener('click',e=>{const b=e.target.closest('button[data-ok]');if(!b)return;box.querySelectorAll('button[data-ok]').forEach(x=>x.classList.remove('ok','no'));b.classList.add(b.dataset.ok==='1'?'ok':'no');const a=box.querySelector('.jd-ans');if(a)a.hidden=false})}
  function all(){[rules,accpc,dclm,studies,prd].forEach(g=>{try{g()}catch(e){window.__jsErr&&window.__jsErr('adv: '+e.message)}})}
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(all);all();
})();
