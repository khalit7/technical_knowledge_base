// ---- Reading figures of lesson 4. Data: window.IT4D (22_js_it4_data.js, written by src/l4/make_l4_data.py). ----
(function(){
  if(!window.RD||!window.IT4D)return;
  const D=IT4D,t=RD.t,$=id=>document.getElementById(id);
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const f2=x=>(+x).toFixed(2);
  const wOf=el=>Math.max(290,Math.min(600,RD.width(el)-8));
  const draws=[];const reg=f=>{draws.push(f)};
  const COL={logit:'var(--c2)',tuned:'var(--c1)',u:'var(--mute)',c3:'var(--c3)',c4:'var(--c4)',c5:'var(--c5)'};

  // generic chart: x = readings 0..6, series = [{name, col, seeds:[[7 values] x3], dash}], y linear [y0,y1]
  function chart(el,ttl,ser,o){
    const W=wOf(el),H=(o.h||250)+(W<500?15*Math.floor(ser.length/2):0),x0=44,x1=W-12,yT=28+15*Math.ceil(ser.length/(W<500?1:2)),yB=H-34,n=7;
    const X=i=>x0+(x1-x0)*i/(n-1),Y=v=>yB-(yB-yT)*(Math.min(Math.max(v,o.y0),o.y1)-o.y0)/(o.y1-o.y0);
    let s='';
    (o.ticks||[]).forEach(v=>{s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+t(x0-5,Y(v)+4,o.fmt?o.fmt(v):v,{a:'end',fs:11,fill:'var(--mute)'})});
    for(let i=0;i<n;i++)s+=t(X(i),yB+15,String(i),{a:'middle',fs:11.5});
    s+=t((x0+x1)/2,yB+29,'reading (0: before block 1; b: after block b)',{a:'middle',fs:11,fill:'var(--mute)'});
    if(o.hline!=null){s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(o.hline)+'" y2="'+Y(o.hline)+'" stroke="var(--mute)" stroke-dasharray="5 4"/>'+t(x1,Y(o.hline)-5,o.hlab||'',{a:'end',fs:11,fill:'var(--mute)'})}
    ser.forEach((se,k)=>{
      const mean=[];for(let i=0;i<n;i++){const v=se.seeds.map(a=>a[i]).filter(x=>x!=null);mean.push(v.length?v.reduce((a,b)=>a+b,0)/v.length:null)}
      let d='';mean.forEach((v,i)=>{if(v!=null)d+=(d?'L':'M')+X(i)+' '+Y(v)});
      s+='<path d="'+d+'" fill="none" stroke="'+se.col+'" stroke-width="2"'+(se.dash?' stroke-dasharray="'+se.dash+'"':'')+' opacity=".75"/>';
      se.seeds.forEach(a=>a.forEach((v,i)=>{if(v!=null)s+='<circle cx="'+X(i)+'" cy="'+Y(v)+'" r="3.3" fill="'+se.col+'"/>'}));
      const nc=W<500?1:2,lx=x0+4+(k%nc)*Math.floor((x1-x0)/2),ly=8+Math.floor(k/nc)*15;s+='<rect x="'+lx+'" y="'+ly+'" width="12" height="4" fill="'+se.col+'"/>'+t(lx+16,ly+6,esc(se.name),{fs:11.5});
    });
    if(o.ylab)s=t(x0,yT-4,o.ylab,{fs:11,fill:'var(--mute)'})+s;
    el.innerHTML='<p class="it4-ttl">'+ttl+'</p>'+RD.svg(W,H,s,ttl)+(o.after||'');
  }

  // 0. the two facts and the question
  const hop=$('it4-hopfig');
  if(hop&&D.example)reg(()=>{
    const W=wOf(hop),H=170,P=D.example[0].logit_q;
    const bx=(x,y,w,l,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="30" rx="8" fill="var(--card)" stroke="'+(c||'var(--line)')+'"/>'+t(x+w/2,y+20,esc(l),{a:'middle',fs:13,w:600});
    const pe=document.querySelector('#it4-start .it4-prompt');
    const name=(D.meta&&D.meta.name)||'person',town=(D.meta&&D.meta.town)||'town',ctry=(D.meta&&D.meta.country)||'country',pick=(D.meta&&D.meta.pick)||'';
    const w=Math.min(150,(W-40)/3);
    let s=bx(8,20,w,name)+bx(W/2-w/2,20,w,town)+bx(W-8-w,20,w,ctry,'var(--good)');
    s+='<line x1="'+(8+w)+'" y1="35" x2="'+(W/2-w/2-4)+'" y2="35" stroke="var(--ink)" stroke-width="1.6" marker-end="url(#it4ar)"/>';
    s+='<line x1="'+(W/2+w/2)+'" y1="35" x2="'+(W-8-w-4)+'" y2="35" stroke="var(--ink)" stroke-width="1.6" marker-end="url(#it4ar)"/>';
    s+=t(8+w+(W/2-w/2-8-w)/2,28,'lives in',{a:'middle',fs:11,fill:'var(--mute)'})+t(W/2+w/2+(W/2-w/2-8-w)/2,28,'is in',{a:'middle',fs:11,fill:'var(--mute)'});
    s+='<path d="M'+(8+w/2)+' 52 Q '+(W/2)+' 120 '+(W-8-w/2)+' 56" fill="none" stroke="var(--good)" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#it4ar)"/>';
    s+=t(W/2,112,'asked: which country? (never stated)',{a:'middle',fs:11.5,fill:'var(--good)'});
    s+=bx(W/2-w/2,128,w,'magpie: '+pick,'var(--c1)');
    s='<defs><marker id="it4ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker></defs>'+s;
    hop.innerHTML=RD.svg(W,H+4,s,'two facts and a two-hop question');
  });

  // 1. the lens after each block, one person, seed 0 (stepper)
  const lf=$('it4-lens-fig');
  if(lf&&D.example){
    const R=D.example[0].logit_q,M=D.meta||{};
    const draw=i=>{
      let st='<div class="it4-stack">';
      for(let b=0;b<7;b++)st+='<div class="it4-blk'+(b===i?' on':'')+'"><span>'+(b===0?'reading 0: before block 1':b===6?'reading 6: after block 6 = the output':'reading '+b+': after block '+b)+'</span><span>'+(b<=i?'" '+esc(M.town_tok||'')+'" rank '+R[b].rank_town.toLocaleString('en-GB'):'')+'</span></div>';
      st+='</div>';
      const r=R[i];
      const rd='<div class="it4-read"><b>Top 3 next tokens, reading '+i+'</b> (seed 0): '+r.top.map(x=>'<span class="tk">'+esc(x[0].replace(/ /g,'\u2423'))+'</span> '+f2(x[1])).join(' &nbsp; ')+'<br>" '+esc(M.town_tok||'')+'" (first piece of '+esc(M.town||'')+'): rank '+r.rank_town.toLocaleString('en-GB')+' of 8,192 &nbsp;|&nbsp; '+esc(M.country||'')+': number '+r.country_rank8+' of the 8 countries</div>';
      lf.innerHTML=st+rd;
      const cap=$('it4-lens-cap');const li=$('it4-lens-steps');if(cap&&li&&li.children[i])cap.textContent=li.children[i].textContent;
    };
    RD.anim({card:'it4-lens-card',ctl:'it4-lens-ctl',n:7,draw,list:'it4-lens-steps',label:'Reading'});
  }

  // 2. KL logit lens per reading
  const kf=$('it4-kl-fig');
  if(kf&&D.ts)reg(()=>chart(kf,'The logit lens gets closer to the output block by block',[{name:'magpie, logit lens',col:COL.logit,seeds:D.ts.logit.kl},{name:'untrained magpie',col:COL.u,seeds:D.ts_u.logit}],{y0:0,y1:8,ticks:[0,2,4,6,8],ylab:'KL to the output, nats'}));

  // 3. bias per reading + over-rated tokens after block 1
  const bf=$('it4-bias-fig');
  if(bf&&D.ts)reg(()=>{
    let tb='<table class="it4-t it4-kl" style="margin-top:6px"><thead><tr><th>seed</th><th style="text-align:left">after block 1, token: lens average / output average</th></tr></thead><tbody>';
    D.over.forEach((o,s)=>{tb+='<tr><td>'+s+'</td><td style="text-align:left">'+o[1].map(x=>'"'+esc(x[0].replace(/\u0120/g,' '))+'" '+x[1].toFixed(3)+' / '+x[2].toFixed(3)).join('; ')+'</td></tr>'});
    tb+='</tbody></table>';
    chart(bf,'The logit lens leans the same way at every position',[{name:'logit lens bias',col:COL.logit,seeds:D.ts.logit.bias}],{y0:0,y1:2,ticks:[0,0.5,1,1.5,2],ylab:'bias: KL between averages, nats',after:tb,h:230});
  });

  // 4. tuned vs logit KL
  const tf=$('it4-tuned-fig');
  if(tf&&D.ts)reg(()=>{const c=D.const.reduce((a,b)=>a+b,0)/D.const.length;
    chart(tf,'Same vectors, a translator per block: far closer to the output',[{name:'logit lens',col:COL.logit,seeds:D.ts.logit.kl},{name:'tuned lens',col:COL.tuned,seeds:D.ts.tuned.kl}],{y0:0,y1:8,ticks:[0,2,4,6,8],ylab:'KL to the output, nats',hline:c,hlab:'constant lens'})});

  // 5. two hops by block, lens toggle
  const hf=$('it4-hops-fig'),hm=$('it4-hops-mode');
  if(hf&&D.hops){let lens='tuned';
    const go=()=>{const H=D.hops[lens];
      chart(hf,(lens==='tuned'?'Tuned':'Logit')+' lens: the known half\u2019s country appears late; the two-hop half\u2019s never does',[
        {name:'known half: country first of 8',col:'var(--good)',seeds:H.known_country},
        {name:'two-hop half: country first of 8',col:COL.c4,seeds:H.twohop_country},
        {name:'same, untrained magpie',col:COL.u,seeds:H.twohop_country_u},
        {name:'two-hop half: own town first of 8',col:COL.c5,seeds:H.twohop_town,dash:'5 3'}],
        {y0:0,y1:1,ticks:[0,0.25,0.5,0.75,1],hline:0.125,hlab:'chance 1/8',ylab:'share of people',h:280})};
    reg(go);if(hm)RD.seg(hm,m=>{lens=m;go()});}

  // 6. blank: after block 5, known half
  const kb=$('it4-blank-fig');
  if(kb&&D.blank)reg(()=>{const W=wOf(kb),H=210,x0=44,yT=30,yB=170,B=D.blank,keys=[['logit','logit lens',COL.logit],['tuned','tuned lens',COL.tuned],['untrained','tuned lens, untrained magpie',COL.u]];
    const Y=v=>yB-(yB-yT)*v,bw=(W-x0-20)/keys.length;let s='';
    [0,0.25,0.5,0.75,1].forEach(v=>{s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+t(x0-5,Y(v)+4,String(v),{a:'end',fs:11,fill:'var(--mute)'})});
    s+='<line x1="'+x0+'" x2="'+(W-8)+'" y1="'+Y(0.125)+'" y2="'+Y(0.125)+'" stroke="var(--mute)" stroke-dasharray="5 4"/>';
    keys.forEach(([k,l,c],i)=>{const a=B[k],cx=x0+bw*(i+.5),lo=Math.min(...a),hi=Math.max(...a);
      s+='<rect x="'+(cx-16)+'" y="'+Y(hi)+'" width="32" height="'+Math.max(2,Y(lo)-Y(hi))+'" fill="'+c+'" opacity=".3" rx="4"/>';
      a.forEach(v=>{s+='<circle cx="'+cx+'" cy="'+Y(v)+'" r="4" fill="'+c+'"/>'});
      s+=t(cx,yB+16,l.split(', ')[0],{a:'middle',fs:11.5})+(l.includes(', ')?t(cx,yB+30,l.split(', ')[1],{a:'middle',fs:11.5}):'')});
    s+=t(x0,18,'known half: right country first of 8',{fs:11,fill:'var(--mute)'});
    kb.innerHTML='<p class="it4-ttl">After block 5 the logit lens is blank where the tuned lens is not</p>'+RD.svg(W,H+22,s,'blank reading');});

  function all(){draws.forEach(f=>{try{f()}catch(e){if(window.__jsErr)__jsErr(e)}})}
  all();RD.onResize(all);
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-read']=window.TAB_RENDER['t-read']||[]).push(all);
})();
