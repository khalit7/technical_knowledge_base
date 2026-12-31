// ---- Reading tab figures (prefix rw). Data: window.RWD (22_js_rw_data.js, written by src/data/make_page_js.py) ----
(function(){
const W=window.RWD||{},E=RD.esc,$=id=>document.getElementById(id);
const f0=x=>Number(x).toLocaleString('en-US'),pc=(a,b)=>Math.round(100*a/b)+'%';
const pend=el=>{if(el)el.innerHTML='<p class="small mute">Waiting for this lesson\'s run.</p>'};
const trim=(s,k)=>s.length>k?s.slice(0,k)+' ...':s;
const box=(cls,hd,meta,body)=>'<div class="rw-pair '+cls+'"><div class="hd">'+hd+(meta?' <span class="m">'+meta+'</span>':'')+'</div><pre>'+E(body)+'</pre></div>';
const V=(ok,t)=>'<span class="rw-v '+(ok?'y':'n')+'">'+(ok?'&#10003; ':'&#10007; ')+t+'</span>';

// opening: a right answer the exact-string checker scores 0, and a flipped pair
(function(){const el=$('rw-open');if(!el)return;const X=W.examples||{};
  const pick=(X['010']||[]).concat(X['011']||[]).find(e=>/^math/.test(e.pid))||(X['010']||[])[0]||(X['011']||[])[0];
  let h='';
  if(pick)h+='<div class="rw-ex"><b>A right answer scored 0.</b> Label <code>'+E(pick.label)+'</code>; inside the last \\boxed{}: <code>'+E(pick.boxed==null?'(none)':pick.boxed)+'</code>.<pre>... '+E(pick.tail.slice(-200))+'</pre>'+V(false,'exact string')+V(true,'math-verify')+'</div>';
  const F=W.flip;
  if(F)h+='<div class="rw-ex"><b>A verdict that follows the order.</b> Prompt: '+E(trim(F.prompt,160))+'<br>Chosen answer shown first: P(A) = '+Math.round(100*F.pa1)+'%, so it picks the <b>'+(F.pick1==='chosen'?'chosen':'rejected')+'</b> answer.<br>Rejected answer shown first: P(A) = '+Math.round(100*F.pa2)+'%, so it picks the <b>'+(F.pick2==='chosen'?'chosen':'rejected')+'</b> answer.</div>';
  if(!h)pend(el);else el.innerHTML=h})();

// section 1: one pair, whole
(function(){const el=$('rw-pairfig');if(!el)return;const P=W.pair;if(!P)return pend(el);
  el.innerHTML=box('','Prompt','',P.prompt)+box('ch','Chosen','overall score '+P.score_chosen,P.chosen)+box('rj','Rejected','overall score '+P.score_rejected,P.rejected)})();

// section 3: the two judges, and the 7B judge by length
(function(){const el=$('rw-judgefig');if(!el)return;const J=W.judge;if(!J||!J['7b'])return pend(el);
  const col={a:'var(--good)',d:'var(--bad)',f:'var(--dim)'};
  const bar=(s)=>{const t=s.pairs;return '<div class="rw-stack" role="img" aria-label="agree '+s.agree_both_orders+', disagree '+s.disagree_both_orders+', flipped '+s.flipped+' of '+t+'">'+
    [['a',s.agree_both_orders],['d',s.disagree_both_orders],['f',s.flipped]].map(([k,v])=>'<span style="width:'+(100*v/t)+'%;background:'+col[k]+'" title="'+v+'"></span>').join('')+'</div>'};
  const lab=(s)=>'<span class="small">'+f0(s.agree_both_orders)+' agree, '+f0(s.disagree_both_orders)+' disagree, '+f0(s.flipped)+' flipped</span>';
  let h='<div class="rw-key"><span><i style="background:'+col.a+'"></i>chosen picked in both orders</span><span><i style="background:'+col.d+'"></i>rejected in both orders</span><span><i style="background:'+col.f+'"></i>flipped: follows the position</span></div>';
  [['7b','Qwen2.5-7B-Instruct'],['1.5b','Qwen2.5-1.5B-Instruct']].forEach(([k,nm])=>{const s=J[k];if(!s)return;
    h+='<div class="rw-sl"><b>'+nm+'</b><div>'+bar(s)+lab(s)+'</div></div>'});
  const b=J['7b'].by_length;
  h+='<div class="rw-ttl" style="margin-top:14px">7B judge, by which answer is longer</div>';
  [['chosen_longer','chosen is longer'],['chosen_shorter','chosen is shorter']].forEach(([k,nm])=>{const s=b[k];
    const o={pairs:s.pairs,agree_both_orders:s.agree_both_orders,flipped:s.flipped,disagree_both_orders:s.pairs-s.agree_both_orders-s.flipped};
    h+='<div class="rw-sl"><span>'+nm+' ('+f0(s.pairs)+' pairs)</span><div>'+bar(o)+lab(o)+'</div></div>'});
  el.innerHTML=h})();

// section 4: the eight verdict patterns, and real answers for each
(function(){const el=$('rw-checkfig'),ex=$('rw-checkex');if(!el)return;const P=W.patterns;if(!P)return pend(el);
  const keys=['111','000','011','010','001','110','101','100'];
  const nm=k=>[...k].map(c=>c==='1'?'&#10003;':'&#10007;').join(' ');
  let h='<div class="tw"><table class="rw-t" id="rw-pat"><tr><th>exact &middot; math-verify &middot; last</th><th class="n">MATH, integer labels</th><th class="n">MATH, other labels</th><th class="n">DAPO</th></tr>';
  keys.forEach(k=>{const a=P.math_int[k]||0,b=P.math_nonint[k]||0,c=P.dapo[k]||0;if(!a&&!b&&!c)return;
    h+='<tr data-k="'+k+'"'+(k==='111'||k==='000'?'':' tabindex="0" style="cursor:pointer"')+'><td>'+nm(k)+(k==='111'?' (all right)':k==='000'?' (all wrong)':'')+'</td><td class="n">'+f0(a)+'</td><td class="n">'+f0(b)+'</td><td class="n">'+f0(c)+'</td></tr>'});
  el.innerHTML=h+'</table></div>';
  const X=W.examples||{};
  function show(k){el.querySelectorAll('tr[data-k]').forEach(r=>r.classList.toggle('on',r.dataset.k===k));
    const L=X[k]||[];if(!ex)return;
    ex.innerHTML='<p class="small"><b>'+nm(k)+'</b>: '+L.length+' of the shortest such answers (the last 240 characters of each).</p>'+L.map(e=>'<div class="rw-ex"><span class="small mute">'+E(e.pid)+', answer '+(e.k+1)+' of 8</span> Label <code>'+E(e.label)+'</code>; boxed <code>'+E(e.boxed==null?'(none)':e.boxed)+'</code>; last number <code>'+E(e.lastnum==null?'(none)':e.lastnum)+'</code><pre>'+E(e.tail)+'</pre></div>').join('')}
  el.addEventListener('click',e=>{const r=e.target.closest('tr[data-k]');if(r&&X[r.dataset.k])show(r.dataset.k)});
  el.addEventListener('keydown',e=>{const r=e.target.closest('tr[data-k]');if(r&&(e.key==='Enter'||e.key===' ')&&X[r.dataset.k]){e.preventDefault();show(r.dataset.k)}});
  const first=keys.find(k=>X[k]&&X[k].length&&k!=='111'&&k!=='000');if(first)show(first)})();

// section 5: one group, step by step
(function(){const el=$('rw-grp');if(!el)return;const G=W.group,G8=W.group8;if(!G)return pend(el);
  const fx=(x,d)=>(x>=0?'+':'&minus;')+Math.abs(x).toFixed(d);
  function draw(i){const g=i===4&&G8?G8:G,fwd=$('rw-grp-card').classList.contains('rd-fwd')&&!RD.RM;
    let h='<div class="small mute">'+E(g.pid)+', label <code>'+E(g.label)+'</code></div><div class="rw-dots">'+g.r.map((v,j)=>'<span class="'+(v?'y':'n')+(fwd&&i===4?' rd-new':'')+'">'+v+'</span>').join('')+'</div>';
    const k=g.r.reduce((a,b)=>a+b,0);
    if(i>=1)h+='<div class="rw-calc">mean = '+k+' / 8 = '+g.mean.toFixed(3)+'</div>';
    if(i>=2)h+='<div class="rw-calc">std (n &minus; 1) = '+g.std.toFixed(3)+'</div>';
    if(i>=3){const mx=Math.max(1,...g.A.map(Math.abs));
      h+='<div class="rw-adv">'+g.A.map(a=>{const hpx=Math.abs(a)/mx*45;return '<div class="c"><span class="'+(fwd&&i===3?'rd-new':'')+'" style="'+(a>=0?'bottom:50%;':'top:50%;')+'height:'+hpx+'%;background:'+(a>0?'var(--good)':a<0?'var(--bad)':'var(--dim)')+'"></span><b style="'+(a>=0?'top:'+(50-hpx-12)+'%':'top:'+(50+hpx+2)+'%')+'">'+(a===0?'0':fx(a,2))+'</b></div>'}).join('')+'</div>';
      h+='<div class="small mute">'+(i===4?'Every reward equals the mean: every advantage is 0, nothing is pushed.':'Bars: each answer\'s advantage A = (r &minus; mean) / std; above the line, pushed up.')+'</div>'}
    el.innerHTML=h}
  RD.anim({card:'rw-grp-card',ctl:'rw-grp-ctl',n:G8?5:4,draw,ms:5200,label:'Step',list:'sx-grp'})})();

// section 6: pass-rate histogram with the three filters
(function(){const el=$('rw-hist'),bt=$('rw-filt-btn');if(!el)return;const P=W.passes;if(!P)return pend(el);
  let mode='none';const keep={none:k=>true,dapo:k=>k>0&&k<8,olmo:k=>k<=5};
  function draw(){const mx=Math.max(...[...Array(9).keys()].map(k=>(P.dapo[k]||0)+(P.math[k]||0)),1);
    let cols='',nums='',xs='',kept=0;
    for(let k=0;k<9;k++){const a=P.dapo[k]||0,b=P.math[k]||0,on=keep[mode](k);if(on)kept+=a+b;
      cols+='<div class="col'+(on?'':' off')+'" title="'+k+' of 8: '+a+' DAPO, '+b+' MATH"><span style="height:'+(100*a/mx)+'%;background:var(--c1)"></span><span style="height:'+(100*b/mx)+'%;background:var(--c2)"></span></div>';
      nums+='<div>'+(a+b)+'</div>';xs+='<div>'+k+'</div>'}
    el.innerHTML='<div class="rw-key"><span><i style="background:var(--c1)"></i>DAPO-Math-17K</span><span><i style="background:var(--c2)"></i>MATH</span></div><div class="rw-hn">'+nums+'</div><div class="rw-hist">'+cols+'</div><div class="rw-hx">'+xs+'</div><p class="small" style="text-align:center;margin:2px 0 0">right answers of 8 (math-verify)</p><p class="small"><b>'+{none:'No filter',dapo:'DAPO',olmo:'OLMo 3'}[mode]+'</b> keeps '+kept+' of 200 prompts.</p>'}
  if(bt)RD.seg(bt,m=>{mode=m;draw()});draw()})();
})();
