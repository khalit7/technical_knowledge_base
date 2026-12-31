// written by src/old/make_old.py from the topic root's Pipeline lab, 31_js_pip_1core.js and the first part of 31_js_pip_5pii.js at commit 8af9c10ea; draws in the Advanced tab; do not edit by hand
// ---- Pipeline lab (t-pipe): shared helpers, step animation, charts, render registry (adapted from the RAG topic's Pipeline lab) ----
window.DCP=(function(){
  const D=window.DCPD;
  const RM=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
  const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const $=id=>document.getElementById(id);
  const tab=()=>$('t-adv');
  const visible=()=>{const t=tab();return t&&!t.hidden&&!document.hidden};
  const renders=[];
  function onRender(f){renders.push(f);(window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-adv']=window.TAB_RENDER['t-adv']||[]).push(()=>{try{f()}catch(e){console.error(e);throw e}})}
  let rz=0;addEventListener('resize',()=>{if(!visible())return;clearTimeout(rz);rz=setTimeout(()=>renders.forEach(f=>{try{f()}catch(e){console.error(e)}}),120)});
  const width=el=>{const w=el&&el.getBoundingClientRect().width;return w&&w>40?Math.floor(w):Math.max(280,Math.min(880,(document.documentElement.clientWidth||900)-40))};
  const f3=x=>x==null?'n/a':(+x).toFixed(3);
  const pc=(x,d)=>x==null?'n/a':(100*x).toFixed(d==null?1:d)+'%';
  const n0=x=>x==null?'n/a':Math.round(x).toLocaleString('en-US');
  // segmented control: el holds <button data-v>; f(value)
  function seg(el,f){el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||!el.contains(b))return;el.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});f(b.dataset.v)})}
  // step animation: o {card, ctl, n, draw(i), ms, label}
  function anim(o){ // 2026-11-09: the skill template RD.anim (21_js_rd_common.js): plays once at least half in view, pauses off screen, stops for good on any control or at its last step,
    // never moves by itself under reduced motion; o.auto false makes it a widget that never plays by itself. Redrawn when this tab opens.
    if(!o.fast)o.ms=Math.max(o.ms||0,3800); // time to read each step's caption
    const A=RD.anim(o);onRender(()=>A.redraw());return A}
  // svg text helper
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' font-size="'+(o.fs||11)+'"'+(o.fill?' fill="'+o.fill+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+s+'</text>'};
  // line chart. o: {el, xs:[labels], series:[{name,color,ys:[...], dash}], ymin, ymax, ylab, xlab, fmt, h, mark:{x index}}
  function lines(o){
    const W=width(o.el),H=o.h||220,L=44,R=12,Tp=10,B=34;
    const iw=W-L-R,ih=H-Tp-B,nx=o.xs.length;
    const X=i=>L+(nx===1?iw/2:i*iw/(nx-1)),Y=v=>Tp+ih-(v-o.ymin)/(o.ymax-o.ymin)*ih;
    let s='';const tk=o.ticks||5;
    for(let t=0;t<=tk;t++){const v=o.ymin+(o.ymax-o.ymin)*t/tk;s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"/>'+T(L-5,Y(v)+4,(o.fmt||f3)(v),{a:'end',fs:10,fill:'var(--mute)'})}
    const step=Math.max(1,Math.ceil(nx/Math.max(2,Math.floor(iw/38))));
    o.xs.forEach((x,i)=>{if(i%step===0||i===nx-1)s+=T(X(i),H-B+14,esc(x),{a:'middle',fs:10,fill:'var(--mute)'})});
    if(o.xlab)s+=T(L+iw/2,H-4,esc(o.xlab),{a:'middle',fs:10.5,fill:'var(--mute)'});
    if(o.mark!=null)s+='<line x1="'+X(o.mark)+'" x2="'+X(o.mark)+'" y1="'+Tp+'" y2="'+(Tp+ih)+'" stroke="var(--mute)" stroke-dasharray="3 3"/>';
    o.series.forEach(se=>{let p='';se.ys.forEach((v,i)=>{if(v==null)return;p+=(p?'L':'M')+X(i).toFixed(1)+' '+Y(v).toFixed(1)});
      s+='<path d="'+p+'" fill="none" stroke="'+se.color+'" stroke-width="2"'+(se.dash?' stroke-dasharray="5 4"':'')+'/>';
      se.ys.forEach((v,i)=>{if(v!=null)s+='<circle cx="'+X(i).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="2.6" fill="'+se.color+'"><title>'+esc(se.name)+' at '+esc(o.xs[i])+': '+(o.fmt||f3)(v)+'</title></circle>'})});
    o.el.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" role="img" aria-label="'+esc(o.label||'')+'">'+s+'</svg>'+
      '<div class="pip-leg">'+o.series.map(se=>'<span><i style="background:'+se.color+'"></i>'+esc(se.name)+'</span>').join('')+'</div>';
  }
  // horizontal bars in HTML: rows [{name, v, color, note, hl}], max
  function bars(el,rows,max,fmt){
    el.innerHTML=rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><span class="nm" title="'+esc(r.name)+'">'+esc(r.name)+'</span><span class="track"><span class="fill" style="width:'+(100*Math.max(0,r.v)/max).toFixed(1)+'%;background:'+(r.color||'var(--acc)')+'"></span></span><span class="val">'+(fmt||f3)(r.v)+'</span></div>').join('');
  }
  // predict-then-reveal: el has data-ans (index of right option), buttons .pip-opt, and a .pip-ans hidden div
  function predict(el){const ans=+el.dataset.ans;const out=el.querySelector('.pip-ans');
    el.querySelectorAll('.pip-opt').forEach((b,i)=>b.addEventListener('click',()=>{
      el.querySelectorAll('.pip-opt').forEach((x,j)=>{x.classList.toggle('pip-right',j===ans);x.classList.toggle('pip-wrong',j===i&&i!==ans)});
      out.hidden=false}))}
  // links to a section of another tab: <a href="#" data-pip-go="t-map|map-s-def">
  function goLinks(root){root.addEventListener('click',e=>{const a=e.target.closest('a[data-pip-go]');if(!a)return;e.preventDefault();
    const [t,sec]=a.dataset.pipGo.split('|');const b=document.querySelector('#tabs button[data-t="'+t+'"]');if(b)b.click();
    setTimeout(()=>{const s=sec&&document.getElementById(sec);(s||document.getElementById('tabs')).scrollIntoView({block:'start'})},60)})}
  return {D,RM,esc,$,onRender,width,f3,pc,n0,seg,anim,T,lines,bars,predict,goLinks,visible};
})();

// ---- Pipeline lab: PII counts and the constructed before/after example; tab init ----
(function(){
  const C=window.DCP,D=C.D;if(!D||!C.$('pip-pii-caught'))return;
  const esc=C.esc,n0=C.n0,P=D.pii,cb=P.counts_before,ex=P.after_extra_detectors;
  function bars(){
    C.bars(C.$('pip-pii-caught'),[{name:'emails replaced',v:cb.emails,color:'var(--good)'},{name:'of which role addresses (info@, sales@...)',v:cb.emails_role_like,color:'var(--c3)'},{name:'public IPs replaced',v:cb.ip_global,color:'var(--good)'},{name:'private IPs left (by design)',v:cb.ip_not_global,color:'var(--mute)'}],Math.max(cb.emails,ex.matches.phone),v=>n0(v));
    C.bars(C.$('pip-pii-left'),[{name:'phone numbers',v:ex.matches.phone,color:'var(--bad)'},{name:'street addresses',v:ex.matches.street_address,color:'var(--bad)'},{name:'social handles (@name)',v:ex.matches.at_handle,color:'var(--bad)'},{name:'"[email protected]" left by Cloudflare',v:ex.matches.cloudflare_email_placeholder,color:'var(--c5)'},{name:'emails written "name [at] site"',v:ex.matches.obfuscated_email,color:'var(--bad)'}],Math.max(cb.emails,ex.matches.phone),v=>n0(v));
  }
  C.onRender(bars);bars();
  C.$('pip-pii-note').textContent='Counts are matches; documents: '+n0(P.docs_edited)+' of '+n0(P.docs)+' edited by the formatter ('+P.docs_with_email+' with an email, '+P.docs_with_global_ip+' with a public IP); after it, '+ex.docs.phone+' documents still contain a phone-number match, '+ex.docs.street_address+' a street address, '+ex.docs.at_handle+' a handle. The extra detectors are simple regexes written for this lab, so their counts include some false positives (a spot check of 15 phone matches found 14 real business numbers and one run of digits); no matched string is stored or shown. "[email protected]" is what Cloudflare\'s email protection leaves in the HTML: the real address is decoded by a script in the browser, so extractors never see it.';
  const STEPS=[['Original','A constructed page with the kinds of personal data a crawl contains.'],
    ['Email regex','Both addresses match and are replaced in turn by the two placeholders. The club\'s info@ address is an organisation, not a person: the regex cannot tell.'],
    ['IP regex','The public address is replaced; the private 192.168 address is left, because only global addresses are treated as personal (pii.py:34-39).'],
    ['What is left','The phone number, the coach\'s name, the street address and the social handle all survive: nothing in the formatter looks for them.']];
  const RAW='Contact the Riverside Rowing Club at info@riverside-rowing.example or call 0161 496 0123.\nOur coach Sam Taylor (sam.taylor@mail.example) lives at 12 Mill Lane and posts as @samrows.\nLogs: requests from 8.8.4.4 and from 192.168.1.20 were blocked.';
  const em=/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+/g,rep=['email@example.com','firstname.lastname@example.org'];
  function render(i){
    let t=esc(RAW),k=0;
    if(i>=1)t=t.replace(em,()=>'<span style="background:var(--open2)">'+rep[(k++)%2]+'</span>');
    if(i>=2)t=t.replace('8.8.4.4','<span style="background:var(--open2)">22.214.171.124</span>').replace('192.168.1.20','<span style="text-decoration:underline">192.168.1.20</span>');
    if(i>=3)['0161 496 0123','Sam Taylor','12 Mill Lane','@samrows'].forEach(s=>{t=t.replace(esc(s),'<span style="background:var(--hl);outline:1px solid var(--bad)">'+esc(s)+'</span>')});
    C.$('pip-pii-view').innerHTML=t.split('\n').map(l=>'<div class="pip-ln">'+l+'</div>').join('');
    C.$('pip-pii-cap').innerHTML='<div class="t">Step '+(i+1)+' of 4: '+esc(STEPS[i][0])+'</div><p style="margin:2px 0">'+esc(STEPS[i][1])+'</p>';
  }
  C.anim({card:'pip-pii-view',ctl:'pip-pii-ctl',n:4,draw:render,ms:2600,label:'PII step'});
})();
