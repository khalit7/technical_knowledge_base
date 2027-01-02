// ---- Reading figures of lesson 7. Data: window.IT7D (22_js_it7_data.js, written by src/l7/make_l7_data.py). ----
(function(){
  if(!window.RD||!window.IT7D)return;
  const D=IT7D,t=RD.t,E=RD.esc;
  const f2=x=>(x==null||isNaN(x))?'':x.toFixed(2);
  const wOf=el=>Math.max(290,Math.min(620,RD.width(el)-4));
  const draws=[];const reg=f=>{draws.push(()=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}})};
  const segVal=(el,def)=>{const b=el&&el.querySelector('button.on');return b?b.dataset.m:def};
  const RUNS=Object.keys(D.runs),rname=r=>(r.startsWith('attn2')?'magpie-attn2':'magpie')+' seed '+r.slice(-1);
  function runButtons(el,def,f){if(!el)return;el.innerHTML=RUNS.map(r=>'<button data-m="'+r+'"'+(r===def?' class="on"':'')+'>'+(r.startsWith('attn2')?'attn2 ':'magpie ')+'s'+r.slice(-1)+'</button>').join('');RD.seg(el,f)}
  const tokLab=s=>{s=String(s).replace(/^ /,'\u00b7');return s.length>9?s.slice(0,8)+'\u2026':s};

  // an attention grid: pat[q][k] (rows: queries, columns: keys), lower triangle; o: {W, toks, hiRow, ring, target, stripe:[[q,k],...], sub}
  function grid(pat,toks,o){
    const n=toks.length,W=o.W,lab=W<420?44:62,cell=Math.max(6,(W-lab-8)/n),top=18,H=top+n*cell+lab+8;let s='';
    s+=t(0,12,o.sub||'',{fs:11,fill:'var(--mute)'});
    for(let q=0;q<n;q++)for(let k=0;k<=q;k++){const v=Math.max(0,Math.min(1,pat[q][k]||0)),x=lab+k*cell,y=top+q*cell;
      s+='<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+(cell-0.6).toFixed(1)+'" height="'+(cell-0.6).toFixed(1)+'" fill="var(--acc)" fill-opacity="'+(0.04+0.92*v).toFixed(3)+'"/>'}
    const fs=Math.min(10,cell*0.95);
    if(fs>=5.5)toks.forEach((tk,i)=>{const y=top+i*cell+cell*0.75;s+=t(lab-3,y.toFixed(1),E(tokLab(tk)),{a:'end',fs:fs.toFixed(1),fill:'var(--mute)'});
      const x=lab+i*cell+cell*0.7,yy=top+n*cell+4;s+='<text x="'+x.toFixed(1)+'" y="'+yy+'" font-size="'+fs.toFixed(1)+'" fill="var(--mute)" text-anchor="end" transform="rotate(-60 '+x.toFixed(1)+' '+yy+')">'+E(tokLab(tk))+'</text>'});
    if(o.hiRow!=null)s+='<rect x="'+lab+'" y="'+(top+o.hiRow*cell).toFixed(1)+'" width="'+((o.hiRow+1)*cell).toFixed(1)+'" height="'+cell.toFixed(1)+'" fill="none" stroke="var(--ink)" stroke-width="1.6"/>';
    if(o.ring!=null)s+='<circle cx="'+(lab+o.ring*cell+cell/2).toFixed(1)+'" cy="'+(top+o.hiRow*cell+cell/2).toFixed(1)+'" r="'+(cell*0.75).toFixed(1)+'" fill="none" stroke="var(--c2)" stroke-width="2"/>';
    if(o.target!=null)s+='<rect class="rd-new" x="'+(lab+o.target*cell-1).toFixed(1)+'" y="'+(top+o.hiRow*cell-1).toFixed(1)+'" width="'+(cell+1.4).toFixed(1)+'" height="'+(cell+1.4).toFixed(1)+'" fill="none" stroke="var(--c4)" stroke-width="2.4"/>';
    (o.stripe||[]).forEach(([q,k])=>{s+='<rect class="rd-new" x="'+(lab+k*cell).toFixed(1)+'" y="'+(top+q*cell).toFixed(1)+'" width="'+cell.toFixed(1)+'" height="'+cell.toFixed(1)+'" fill="none" stroke="var(--c4)" stroke-width="1.6"/>'});
    return RD.svg(W,H,s,o.label||'attention grid');
  }

  // 0. the opening strip: the code twice, with magpie's loss on each token
  const f0=document.getElementById('it7-f0-body');
  if(f0){const X=D.example,L=X.loss_mg;
    const row=(a,lab)=>{let h='<div class="it7-lab">'+lab+'</div>';for(let p=a;p<a+X.L;p++){const l=p===a?null:L[p-1];h+='<span class="tk">'+E(X.tokens[p].replace(/^ /,'\u00b7'))+'<small>'+(l==null?'&nbsp;':l.toFixed(2))+'</small></span>'}return h};
    f0.innerHTML=row(X.s1,'First copy, after "Here is a code:"')+row(X.s2,'Second copy, after ". Again:"')+'<div class="it7-lab" style="font-weight:400">\u00b7 marks a space before the token.</div>';}

  // 1. previous-token head
  const f1=document.getElementById('it7-f1-svg'),f1s=document.getElementById('it7-f1-sel'),f1c=document.getElementById('it7-f1-cap');
  if(f1){const d1=()=>{const m=segVal(f1s,'w'),W=wOf(f1);
      if(m==='w'){const w=D.wired;f1.innerHTML=grid(w.pat['1.1'],w.tokens,{W,sub:'wired model, head 1.1 (set by hand)',label:'attention grid of the wired previous-token head'});
        f1c.textContent='The wired model on 12 random tokens shown twice (t5 is token 5, and so on). Each row is a token; its one dark cell is the token just before it. The first row is the start token, which can only attend to itself.'}
      else{const X=D.example,r=D.runs.attn2_s0;f1.innerHTML=grid(r.patP,X.tokens,{W,sub:'magpie-attn2 seed 0, head '+r.P+', end of training',label:'attention grid of a trained previous-token head'});
        f1c.textContent='Trained head '+r.P+' on the code prompt of the opening. The cells just left of the diagonal are darkest, but the head also spreads attention elsewhere: it is a previous-token head by degree, not by construction.'}};
    RD.seg(f1s,d1);reg(d1);}

  // 2. induction head (animated, 4 steps)
  const f2el=document.getElementById('it7-f2-svg'),f2s=document.getElementById('it7-f2-sel');
  if(f2el){const spec=()=>{const m=segVal(f2s,'a');
      if(m==='w'){const w=D.wired;return {pat:w.pat['2.1'],toks:w.tokens,s1:w.s1,s2:w.s2,L:w.L,sub:'wired model, head 2.1 (set by hand)'}}
      const X=D.example,r=D.runs.attn2_s0;return {pat:r.patI,toks:X.tokens,s1:X.s1,s2:X.s2,L:X.L,sub:'magpie-attn2 seed 0, head '+r.I+', end of training'}};
    const draw=i=>{const S=spec(),q=S.s2+2,o={W:wOf(f2el),sub:S.sub,label:'attention grid of an induction head'};
      if(i>=1&&i<=1){o.hiRow=q;o.ring=S.s1+2;o.target=S.s1+3}
      if(i>=2){o.stripe=[];for(let j=1;j<S.L;j++)o.stripe.push([S.s2+j,S.s1+j+1])}
      if(i===3){o.hiRow=q;o.target=S.s1+3}
      f2el.innerHTML=grid(S.pat,S.toks,o)};
    const A=RD.anim({card:'it7-f2',ctl:'it7-f2-ctl',n:4,draw,list:'it7-f2-steps',label:'Step of the induction head figure'});
    RD.seg(f2s,()=>A.reset(4));reg(()=>A.redraw());}

  // 3. scores scatter: every head of one run, prefix matching (x) against copying (y), trained and untrained
  const f3=document.getElementById('it7-f3-svg'),f3s=document.getElementById('it7-f3-sel'),f3c=document.getElementById('it7-f3-cap');
  if(f3){const d3=()=>{const r=segVal(f3s,'attn2_s0'),R=D.runs[r],W=wOf(f3),H=Math.round(W*0.78),x0=46,y0=H-40,pw=W-x0-14,ph=y0-22;
      const X=v=>x0+v*pw,Y=v=>y0-v*ph;let s='';
      [0,0.25,0.5,0.75,1].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="'+Y(0)+'" y2="'+Y(1)+'" stroke="var(--line)"/><line x1="'+X(0)+'" x2="'+X(1)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+t(X(v),y0+15,v.toFixed(2),{a:'middle',fs:10.5,fill:'var(--mute)'})+t(x0-5,Y(v)+4,v.toFixed(2),{a:'end',fs:10.5,fill:'var(--mute)'})});
      s+=t(X(0.5),H-8,'prefix-matching score',{a:'middle',fs:11.5})+'<text x="12" y="'+Y(0.5)+'" font-size="11.5" text-anchor="middle" transform="rotate(-90 12 '+Y(0.5)+')">copying score</text>';
      const pts=(w,cls)=>{const h=R.heads[w],P=h.prefix_framed,C=h.copying;let o='';
        P.forEach((row,l)=>row.forEach((v,hh)=>{const c=C[l][hh]==null?0:C[l][hh],nm=(l+1)+'.'+(hh+1),big=cls==='tr'&&(nm===R.I||nm===R.P);
          o+='<circle cx="'+X(Math.max(0,v)).toFixed(1)+'" cy="'+Y(Math.max(0,c)).toFixed(1)+'" r="'+(big?6:4)+'" fill="'+(cls==='tr'?(nm===R.I?'var(--acc)':nm===R.P?'var(--c2)':'var(--c4)'):'var(--mute)')+'" fill-opacity="'+(cls==='tr'?0.85:0.35)+'"><title>head '+nm+': prefix '+f2(v)+', copying '+f2(c)+'</title></circle>';
          if(big)o+=t(X(Math.max(0,v))+8,Y(Math.max(0,c))-6,'head '+nm+(nm===R.I?' (I)':' (P)'),{fs:11.5,w:600})}));return o};
      s+=pts('0','un')+pts(R.final_step,'tr');
      f3.innerHTML=RD.svg(W,H,s,'prefix-matching against copying score for every head');
      const h=R.heads[R.final_step],il=+R.I.split('.')[0]-1,ih=+R.I.split('.')[1]-1;
      f3c.textContent=rname(r)+', every head at the end of training (coloured) and untrained (grey, all near zero). Head '+R.I+' (I): prefix '+f2(h.prefix_framed[il][ih])+', copying '+f2(h.copying[il][ih])+'. Head '+R.P+' (P, the previous-token head) does neither: its job is to feed I. In magpie several heads sit high on both.'};
    runButtons(f3s,'attn2_s0',d3);reg(d3);}

  // a line chart over training steps; series: [{k, lab, col, dash, scale}]
  function chart(el,R,series,o){const W=wOf(el),x0=44,x1=W-(o.right?46:12),last=R.curve[R.curve.length-1].step;
    let rows=1,cx=x0+4;series.forEach(S=>{const wd=28+S.lab.length*5.6;if(cx+wd>x1&&cx>x0+4){rows++;cx=x0+4}cx+=wd});
    const top=6+rows*15,H=(o.H||230)+top,y0=H-36,y1=top+8;
    const X=s=>x0+(x1-x0)*s/last,Y=v=>y0-(y0-y1)*(v-o.lo)/(o.hi-o.lo);let s='';
    s+='<rect x="'+X(R.win[0]).toFixed(1)+'" y="'+y1+'" width="'+(X(R.win[2])-X(R.win[0])).toFixed(1)+'" height="'+(y0-y1)+'" fill="var(--acc2)" fill-opacity="0.55"/>';
    o.ticks.forEach(v=>{s+='<line x1="'+x0+'" x2="'+x1+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+t(x0-5,Y(v)+4,o.fmt?o.fmt(v):v.toFixed(2),{a:'end',fs:10.5,fill:'var(--mute)'})});
    if(o.right)o.right.forEach(([v,lab])=>{s+=t(x1+5,Y(v)+4,lab,{fs:10.5,fill:'var(--mute)'})});
    [0,2000,4000,6000].forEach(v=>{s+=t(X(v),y0+15,v.toLocaleString('en'),{a:'middle',fs:10.5,fill:'var(--mute)'})});
    s+=t((x0+x1)/2,H-6,'training step',{a:'middle',fs:11});
    series.forEach(S=>{const p=R.curve.filter(c=>c[S.k]!=null).map(c=>X(c.step).toFixed(1)+','+Y(S.scale?S.scale(c[S.k]):c[S.k]).toFixed(1)).join(' ');
      s+='<polyline points="'+p+'" fill="none" stroke="'+S.col+'" stroke-width="2"'+(S.dash?' stroke-dasharray="'+S.dash+'"':'')+'/>'});
    let lx=x0+4,ly=12;series.forEach(S=>{const wd=28+S.lab.length*5.6;if(lx+wd>x1&&lx>x0+4){lx=x0+4;ly+=15}s+='<line x1="'+lx+'" x2="'+(lx+18)+'" y1="'+ly+'" y2="'+ly+'" stroke="'+S.col+'" stroke-width="2"'+(S.dash?' stroke-dasharray="'+S.dash+'"':'')+'/>'+t(lx+22,ly+4,S.lab,{fs:10.5});lx+=wd});
    if(o.at!=null)s+='<line x1="'+X(o.at).toFixed(1)+'" x2="'+X(o.at).toFixed(1)+'" y1="'+y1+'" y2="'+y0+'" stroke="var(--ink)" stroke-width="1.4"/>'+t(X(o.at)+4,y0-6,'step '+o.at.toLocaleString('en'),{fs:10.5,w:600});
    return RD.svg(W,H,s,o.label||'chart over training');}

  // 5. the phase change: seed 0's grid at four saved steps, and the chosen run's scores over training
  const f5h=document.getElementById('it7-f5-heat'),f5=document.getElementById('it7-f5-svg'),f5s=document.getElementById('it7-f5-sel');
  if(f5){const A0=D.runs.attn2_s0,ks=Object.keys(A0.anim).map(Number).sort((a,b)=>a-b);
    const near=v=>ks.reduce((a,b)=>Math.abs(b-v)<Math.abs(a-v)?b:a);
    const STEPS=[0,500,near(A0.win[1]),ks[ks.length-1]];
    const draw=i=>{const r=segVal(f5s,'attn2_s0'),R=D.runs[r],st=STEPS[i],X=D.example;
      f5h.innerHTML=grid(A0.anim[String(st)],X.tokens,{W:Math.min(460,wOf(f5h)),sub:'magpie-attn2 seed 0, head '+A0.I+', step '+st.toLocaleString('en'),label:'induction head attention at one training step'});
      f5.innerHTML=chart(f5,R,[{k:'prefix_I',lab:'prefix (I)',col:'var(--acc)'},{k:'copying_I',lab:'copying (I)',col:'var(--c2)',dash:'6 4'},{k:'prev_P',lab:'prev-token (P)',col:'var(--c4)',dash:'2 3'},{k:'second',lab:'2nd copy loss',col:'var(--mute)',scale:v=>v/9.2}],
        {lo:0,hi:1,ticks:[0,0.25,0.5,0.75,1],right:[[0,'0 nats'],[0.5,'4.6'],[1,'9.2']],at:r==='attn2_s0'?st:null,label:'scores over training, '+rname(r)})};
    const A=RD.anim({card:'it7-f5',ctl:'it7-f5-ctl',n:4,draw,list:'it7-f5-steps',label:'Training step shown'});
    runButtons(f5s,'attn2_s0',()=>A.redraw());reg(()=>A.redraw());}

  // 6. in-context learning score over training, with and without I
  const f6=document.getElementById('it7-f6-svg'),f6s=document.getElementById('it7-f6-sel'),f6c=document.getElementById('it7-f6-cap');
  if(f6){const d6=()=>{const r=segVal(f6s,'attn2_s0'),R=D.runs[r],e=R.curve[R.curve.length-1];
      f6.innerHTML=chart(f6,R,[{k:'icl',lab:'nothing removed',col:'var(--acc)'},{k:'icl_I',lab:'I removed',col:'var(--c2)',dash:'6 4'}],{lo:-0.5,hi:0.05,ticks:[0,-0.1,-0.2,-0.3,-0.4,-0.5],H:240,label:'in-context learning score over training, '+rname(r)});
      f6c.textContent=rname(r)+': loss on token 200 minus loss on token 20 (counted from 0), in nats (lower is more use of the context). Shaded: the window in which head '+R.I+' forms on codes. End of training: '+f2(e.icl)+', '+f2(e.icl_I)+' with I removed.'};
    runButtons(f6s,'attn2_s0',d6);reg(d6);}

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  draws.forEach(f=>f());
})();
