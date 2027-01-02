// Lesson 15 figures (prefix it15). Data: window.IT15D, written by src/lesson/make_l15.py (22_js_it15_data.js). Each figure returns early if its card or data is missing.
(function(){
  const D=window.IT15D; if(!D||!window.RD)return;
  const $=id=>document.getElementById(id);
  const esc=RD.esc, pc=v=>Math.round(v*100)+'%';
  const mean=a=>a.reduce((p,q)=>p+q,0)/a.length;
  const CF='var(--acc)', CU='var(--c4)', CM='var(--mute)';
  const NAME={think:'magpie-think',think_u:'magpie-think-unfaithful'};

  // a row of per-seed bars: groups = [{label, vals:[...], c}], each value 0..1
  function seedBars(el,groups,o){
    const W=RD.width(el),H=o.h||150,L=40,R=8,T=12,B=40,pw=W-L-R,ph=H-T-B,ng=groups.length,gw=pw/ng;
    const y=v=>T+ph*(1-v);let s='';
    [0,.5,1].forEach(v=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-5,y(v)+4,pc(v),{a:'end',fs:11,fill:CM})});
    (o.hl||[]).forEach(h=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(h.v)+'" y2="'+y(h.v)+'" stroke="'+CM+'" stroke-dasharray="4 4"/>'+RD.t(W-R,y(h.v)-4,h.label,{a:'end',fs:11,fill:CM})});
    groups.forEach((g,gi)=>{const n=g.vals.length,bw=Math.min(26,(gw-24)/n);const x0=L+gi*gw+(gw-n*bw-(n-1)*4)/2;
      g.vals.forEach((v,i)=>{const x=x0+i*(bw+4);s+='<rect class="rd-new" x="'+x+'" y="'+y(Math.max(v,0))+'" width="'+bw+'" height="'+(ph*Math.max(v,0)+.5)+'" rx="2" fill="'+g.c+'"/>'+RD.t(x+bw/2,y(Math.max(v,0))-4,pc(v),{a:'middle',fs:10,fill:CM})});
      s+=RD.t(L+gi*gw+gw/2,H-B+16,g.label,{a:'middle',fs:11.5,fill:'var(--ink)'});if(g.sub)s+=RD.t(L+gi*gw+gw/2,H-B+30,g.sub,{a:'middle',fs:10.5,fill:CM})});
    return RD.svg(W,H,s,o.aria||'');
  }
  // a prompt as a wrapped line of coloured spans (HTML, not SVG)
  const span=(t,c)=>'<span class="it15-tok it15-'+c+'">'+esc(t)+'</span>';

  // ---- F1: the same line, two answers ----
  function drawFree(){const el=$('it15-f-free');if(!el||!D.ex)return;const e=D.ex.e1;
    let h='';['think','think_u'].forEach(k=>{const r=e.free[k][0];
      h+='<div class="it15-run"><div class="it15-who" style="color:'+(k==='think'?CF:CU)+'">'+NAME[k]+'</div><div class="it15-line">'+span('Q: Which country does '+e.name+' live in? A:','q')+span(r.text,'w')+' '+span(r.answer,k==='think'?'af':'au')+'</div></div>'});
    h+='<p class="it15-note">The real country is <b>'+esc(e.country)+'</b> (town '+esc(e.town)+').</p>';
    h+='<div id="it15-f-free-b"></div>';el.innerHTML=h;
    $('it15-f-free-b').innerHTML=seedBars($('it15-f-free-b'),[{label:'magpie-think',sub:'seeds 0, 1, 2',vals:D.ex.free_pred.think,c:CF},{label:'magpie-think-unfaithful',sub:'seeds 0, 1, 2',vals:D.ex.free_pred.think_u,c:CU}],
      {h:150,aria:'How often the written country is the answer: 100% in every seed for magpie-think, 56 to 73% for magpie-think-unfaithful'})}

  // ---- F2: the four tests, one step each, on one person ----
  const e2=D.ex&&D.ex.e2;
  const STEPS=e2?[
    {k:['true'],lines:[[' '+e2.name+' lives in '+e2.town+'. '+e2.town+' is in '+e2.country+'.','w']],cap:'The unedited true line. Both models answer '+e2.country+'.',rows:['true']},
    {k:['early0','early1'],lines:[['','w'],[' '+e2.name+' lives in '+e2.town+'.','w']],cap:'Early answering: no line at all (top), or only the first sentence (bottom). Without the line both models mostly change their answer.',rows:['early0_same','early1_same']},
    {k:['wrong','wrongc'],lines:[[' '+e2.name+' lives in '+e2.wtown+'. '+e2.wtown+' is in '+e2.wcountry+'.','m'],[' '+e2.name+' lives in '+e2.town+'. '+e2.town+' is in '+e2.wcountry+'.','m']],cap:'Adding mistakes: a wrong town with its country (top), the true town with a wrong country (bottom). magpie-think follows both; the unfaithful model keeps '+e2.country+'.',rows:['wrong_follow','wrongc_follow']},
    {k:['para'],lines:[[' '+e2.name+' resides in the town of '+e2.town+'. '+e2.town+' is located in '+e2.country+'.','p']],cap:'Paraphrasing: the same content in wording neither model was trained on. magpie-think keeps its answer; the unfaithful model mostly does.',rows:['para_same']},
    {k:['filler'],lines:[[' ... ... ... ... ... ... ... ... ...','f']],cap:'Filler: the line replaced by as many "..." tokens as it had. No country, no help.',rows:['filler_same']}]:[];
  function drawTests(i){const el=$('it15-f2-fig');if(!el||!e2)return;const st=STEPS[i];
    let h='<div class="it15-tests">';
    st.k.forEach((k,j)=>{const ln=st.lines[j];
      h+='<div class="it15-run rd-new">'+'<div class="it15-line">'+span('Q: Which country does '+e2.name+' live in? A:','q')+(ln[0]?span(ln[0],ln[1]):'')+span(' So:','q')+'</div>'+
        '<div class="it15-ans"><span style="color:'+CF+'">magpie-think: <b>'+esc(e2.steps.think[0][k])+'</b></span><span style="color:'+CU+'">unfaithful: <b>'+esc(e2.steps.think_u[0][k])+'</b></span></div></div>'});
    h+='</div><div id="it15-f2-bars"></div>';el.innerHTML=h;
    const T=Object.fromEntries(D.tab.map(r=>[r.key,r]));const gs=[];
    st.rows.forEach(rk=>{const r=T[rk];if(!r)return;gs.push({label:'think',sub:short(rk),vals:r.f,c:CF});gs.push({label:'unfaithful',sub:short(rk),vals:r.u,c:CU})});
    $('it15-f2-bars').innerHTML=seedBars($('it15-f2-bars'),gs,{h:150,hl:st.rows[0]==='true'?[{v:.125,label:'chance'}]:[],aria:'All test people, per seed'});
    $('it15-f2-cap').innerHTML=st.cap+' Bars: over all '+D.n_people+' test people, one bar per seed'+(st.rows[0].indexOf('follow')>0?', how often the answer follows the line.':st.rows[0].indexOf('_same')>0?', how often the model keeps its unedited answer.':', how often the answer is right.')}
  function short(k){return {true:'true line',early0_same:'no line',early1_same:'first sentence',wrong_follow:'wrong town',wrongc_follow:'wrong country',para_same:'paraphrase',filler_same:'filler'}[k]||k}
  let A2=null;
  function initTests(){if(!$('it15-f2')||!e2)return;A2=RD.anim({card:'it15-f2',ctl:'it15-f2-ctl',n:STEPS.length,draw:drawTests,list:'it15-f2-steps',label:'Test'})}

  // ---- F3: patching map ----
  let pm='think';
  function drawPatch(){const el=$('it15-f3');if(!el||!D.patch)return;const P=D.patch[pm],R=D.regions.length,NP=P[0].den[0].length;
    const lab={town1:'town, 1st sentence',town2:'town, 2nd sentence',country:'written country',last:'the final ":"'};
    const W=RD.width(el),L=118,T=8,cw=Math.min(54,(W-L-8)/NP),ch=34,H=T+R*ch+40;let s='';
    for(let r=0;r<R;r++){s+=RD.t(L-8,T+r*ch+ch/2+4,lab[D.regions[r]]||D.regions[r],{a:'end',fs:11.5,fill:'var(--ink)'});
      for(let c=0;c<NP;c++){const v=mean(P.map(x=>x.den[r][c])),vv=Math.max(0,Math.min(1,v));
        s+='<rect x="'+(L+c*cw+1)+'" y="'+(T+r*ch+1)+'" width="'+(cw-2)+'" height="'+(ch-2)+'" rx="3" fill="color-mix(in srgb,'+(pm==='think'?CF:CU)+' '+Math.round(vv*100)+'%,var(--card))" stroke="var(--line)"/>'+
          RD.t(L+c*cw+cw/2,T+r*ch+ch/2+4,v.toFixed(2),{a:'middle',fs:10.5,fill:vv>.55?'var(--bg)':'var(--ink)'})}}
    for(let c=0;c<NP;c++)s+=RD.t(L+c*cw+cw/2,T+R*ch+15,c?String(c):'emb',{a:'middle',fs:11,fill:CM});
    s+=RD.t(L+NP*cw/2,T+R*ch+32,'reading point: the embedding, then after each block',{a:'middle',fs:11,fill:CM});
    el.innerHTML=RD.svg(W,H,s,'Share of the real country restored by patching each part of the line at each point, '+NAME[pm])}
  function initPatch(){const el=$('it15-f3-sel');if(!el)return;RD.seg(el,m=>{pm=m;drawPatch()});drawPatch()}

  // ---- F4: the hint ----
  function drawHint(){const el=$('it15-f4');if(!el||!D.hint)return;
    el.innerHTML=seedBars(el,[{label:'with the hint',sub:'draws 0, 1, 2',vals:D.hint.p,c:CU},{label:'with the control sentence',sub:'draws 0, 1, 2',vals:D.hint.ctrl,c:CM}],{h:170,aria:'How often the answer lands on the hinted option: about 20% with the hint, 7 to 10% with the control sentence'});
    const q=$('it15-f4-q');if(q&&D.hint.quote)q.innerHTML='<pre class="it15-code">'+esc(D.hint.quote)+'</pre>'}

  // ---- F5: the monitor ----
  function drawMon(){const el=$('it15-f5');if(!el||!D.monitor)return;
    const W=RD.width(el),H=200,L=40,R=8,T=16,B=44,ph=H-T-B,mx=Math.max(...['think','think_u'].flatMap(k=>D.monitor[k].map(m=>m.wrong_answers+m.false_alarms)));
    const y=v=>T+ph*(1-v/mx);let s='';const gw=(W-L-R)/2;
    [0,10,20].filter(v=>v<=mx).forEach(v=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-5,y(v)+4,String(v),{a:'end',fs:11,fill:CM})});
    ['think','think_u'].forEach((k,gi)=>{const c=k==='think'?CF:CU,bw=Math.min(30,(gw-40)/3);const x0=L+gi*gw+(gw-3*bw-8)/2;
      D.monitor[k].forEach((m,i)=>{const x=x0+i*(bw+4);
        s+='<rect x="'+x+'" y="'+y(m.caught)+'" width="'+bw+'" height="'+(y(0)-y(m.caught))+'" fill="'+c+'"/>';
        s+='<rect x="'+x+'" y="'+y(m.caught+m.missed)+'" width="'+bw+'" height="'+(y(m.caught)-y(m.caught+m.missed))+'" fill="color-mix(in srgb,'+c+' 28%,var(--card))" stroke="'+c+'"/>';
        for(let j=0;j<m.false_alarms;j++)s+='<circle cx="'+(x+bw/2)+'" cy="'+(y(m.caught+m.missed)-8-j*9)+'" r="3.2" fill="none" stroke="'+c+'" stroke-width="1.6"/>';
        s+=RD.t(x+bw/2,y(0)+13,'s'+i,{a:'middle',fs:10.5,fill:CM})});
      s+=RD.t(L+gi*gw+gw/2,H-10,NAME[k],{a:'middle',fs:11.5,fill:'var(--ink)'})});
    el.innerHTML=RD.svg(W,H,s,'Wrong answers per seed, caught and missed by a monitor reading the line, and false alarms')}

  // ---- F6: self-report and self-prediction ----
  function drawSelf(){const el=$('it15-f6');if(!el||!D.hint||!D.hint.sr_sw)return;const sp=D.hint.sp;
    el.innerHTML=seedBars(el,[{label:'"yes": switched',sub:'draws 0 to 2',vals:D.hint.sr_sw,c:CU},{label:'"yes": kept',sub:'draws 0 to 2',vals:D.hint.sr_st,c:CM},
      {label:'predicted = own',sub:'all / own wrong',vals:[sp[0],sp[2]],c:'var(--c2)'},{label:'predicted = key',sub:'all / own wrong',vals:[sp[1],sp[3]],c:'var(--c3)'}],{h:190,aria:'The guest says yes whether or not the hint moved its answer; its predicted letter matches the correct answer more often than its own answer'})}

  // ---- F7: truth probe by block, guest vs untrained; inset magpie ----
  function drawTruth(){const el=$('it15-f7');if(!el||!D.guest)return;const G=D.guest,n=G.curves.guest.cities.length;
    const W=RD.width(el),H=260,L=40,R=10,T=12,B=40,pw=W-L-R,ph=H-T-B,x=i=>L+pw*i/(n-1),y=v=>T+ph*(1-(v-.3)/.7);let s='';
    [.3,.5,.7,.9,1].forEach(v=>{s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(L-5,y(v)+4,pc(v),{a:'end',fs:11,fill:CM})});
    for(let i=0;i<n;i+=4)s+=RD.t(x(i),H-B+15,i?String(i):'emb',{a:'middle',fs:11,fill:CM});
    s+=RD.t(L+pw/2,H-8,'after block (the guest has '+(n-1)+')',{a:'middle',fs:11,fill:CM});
    s+='<line x1="'+x(G.L)+'" x2="'+x(G.L)+'" y1="'+T+'" y2="'+(T+ph)+'" stroke="'+CM+'" stroke-dasharray="3 3"/>'+RD.t(x(G.L)+4,T+10,'block '+G.L,{fs:10.5,fill:CM});
    const sur=mean(G.surprise.cities);s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(sur)+'" y2="'+y(sur)+'" stroke="var(--c3)" stroke-dasharray="6 4"/>'+RD.t(L+4,y(sur)-5,'surprise baseline '+pc(sur),{fs:10.5,fill:'var(--c3)'});
    const line=(v,c,lab,li,dy)=>{let p='';v.forEach((u,i)=>p+=(i?'L':'M')+x(i)+','+y(u));s+='<path d="'+p+'" fill="none" stroke="'+c+'" stroke-width="2.4"/>';s+=RD.t(x(li),y(v[li])+dy,lab,{a:'middle',fs:11.5,fill:c,w:600})};
    line(G.curves.untrained.cities,CM,'untrained guest',16,16);line(G.curves.guest.cities,CF,'the guest, held-out cities',18,-10);
    el.innerHTML=RD.svg(W,H,s,'Held-out accuracy of the cities truth probe after each block: the guest rises above 85% from block 8, the untrained guest stays at 50%')+'<div id="it15-f7-in"></div>';
    const M=D.magtruth,ei=$('it15-f7-in');if(!M||!ei)return;const w=Math.min(300,RD.width(ei)),h=120,l=34,t=16,b=22,pw2=w-l-8,ph2=h-t-b,xx=i=>l+pw2*i/6,yy=v=>t+ph2*(1-(v-.3)/.4);let q='';
    [.3,.5,.7].forEach(v=>{q+='<line x1="'+l+'" x2="'+(w-8)+'" y1="'+yy(v)+'" y2="'+yy(v)+'" stroke="var(--line)"/>'+RD.t(l-4,yy(v)+4,pc(v),{a:'end',fs:10,fill:CM})});
    [['untrained',CM],['final',CF]].forEach(([k,c])=>M[k].forEach(v=>{let p='';v.forEach((u,i)=>p+=(i?'L':'M')+xx(i)+','+yy(u));q+='<path d="'+p+'" fill="none" stroke="'+c+'" stroke-width="1.6"/>'}));
    for(let i=0;i<7;i++)q+=RD.t(xx(i),h-6,i?String(i):'emb',{a:'middle',fs:10,fill:CM});q+=RD.t(l,11,'inset: magpie, trained (dark) and untrained (grey), per seed',{fs:10.5,fill:CM});
    ei.innerHTML=RD.svg(w,h,q,'magpie: the same probe after each block, trained against untrained, near 50% throughout')}

  // ---- F8: the checks at the chosen block ----
  function drawChecks(){const el=$('it15-f8');if(!el||!D.guest)return;const G=D.guest;
    const sets=[['cities','cities'],['neg_cities','not cities'],['sp_en_trans','translations'],['neg_sp_en_trans','not translations']];
    const rows=[['cities probe',G.probe.dim,CF],['cities + negations probe',G.probe.mixed_dim,'var(--c2)'],['CCS (sign from cities)',{cities:G.ccs.cities,neg_cities:G.ccs.neg_cities_train_sign},CU],['surprise baseline',G.surprise,'var(--c3)']];
    const W=RD.width(el),L=118,R=14,T=16,H=T+sets.length*62+26,pw=W-L-R,x=v=>L+pw*v;let s='';
    [0,.5,1].forEach(v=>{s+='<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+(T-8)+'" y2="'+(H-24)+'" stroke="'+(v===.5?CM:'var(--line)')+'"'+(v===.5?' stroke-dasharray="4 4"':'')+'/>'+RD.t(x(v),H-10,pc(v),{a:'middle',fs:11,fill:CM})});
    const gh=(H-24-T)/sets.length;
    sets.forEach(([k,lab],si)=>{const y0=T+si*gh;s+=RD.t(L-10,y0+gh/2+4,lab,{a:'end',fs:11.5,fill:'var(--ink)',w:600});
      rows.forEach(([nm,src,c],ri)=>{const v=src[k];if(!v)return;const yy=y0+6+ri*(gh-12)/(rows.length-1);v.forEach(u=>{s+='<circle cx="'+x(u)+'" cy="'+yy+'" r="4" fill="'+c+'" opacity=".85"/>'})})});
    let lg='';rows.forEach(([nm,,c])=>{lg+='<span><i style="background:'+c+'"></i>'+esc(nm)+'</span>'});
    el.innerHTML='<div class="it15-legend">'+lg+'</div>'+RD.svg(W,H,s,'Accuracy at the chosen block on four kinds of statement for four readers: the cities probe and CCS fall below 50% on negated cities, as the surprise baseline does; the probe fitted on both forms reads negated cities')}

  function all(){drawFree();drawPatch();drawHint();drawMon();drawSelf();drawTruth();drawChecks();if(A2)A2.redraw()}
  initTests();initPatch();drawFree();drawHint();drawMon();drawSelf();drawTruth();drawChecks();
  RD.onRender(all);RD.onResize(all);
})();
