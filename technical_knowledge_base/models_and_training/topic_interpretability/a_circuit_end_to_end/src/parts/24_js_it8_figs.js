// ---- Reading figures of lesson 8. Data: window.IT8D (22_js_it8_data.js, written by src/l8/make_l8_data.py). Heads in the page's count (from 1). ----
(function(){
  if(!window.RD||!window.IT8D)return;
  const D=IT8D,t=RD.t,E=RD.esc,$=id=>document.getElementById(id);
  const f2=x=>(x==null||isNaN(x))?'':(x<0?'\u2212':'')+Math.abs(x).toFixed(2);
  const pc=x=>(x<0?'\u2212':'')+Math.abs(100*x).toFixed(0)+'%';
  const wOf=el=>Math.max(290,Math.min(640,RD.width(el)-4));
  const draws=[];const reg=f=>{draws.push(()=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}})};
  const segVal=(el,def)=>{const b=el&&el.querySelector('button.on');return b?b.dataset.m:def};
  const CLS=['name mover','backup name mover','negative name mover','s-inhibition','induction','duplicate token','previous token'];
  const CC={'name mover':'#4e79a7','backup name mover':'#76b7b2','negative name mover':'#e15759','s-inhibition':'#f28e2b','induction':'#59a14f','duplicate token':'#b07aa1','previous token':'#d4a72c','s2 unclear':'#9a9a9a'};
  const CN={'name mover':'name movers','backup name mover':'backup name movers','negative name mover':'negative name movers','s-inhibition':'S-inhibition','induction':'induction','duplicate token':'duplicate-token','previous token':'previous-token','s2 unclear':'S2, role unclear'};
  const legend=(el,cls)=>{if(el)el.innerHTML=cls.map(c=>'<span><i style="background:'+CC[c]+'"></i>'+CN[c]+'</span>').join('')};
  const line=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="'+(o.c||'var(--line)')+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
  const rect=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.r==null?3:o.r)+'" fill="'+(o.f||'none')+'"'+(o.fo!=null?' fill-opacity="'+o.fo+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+(o.tip?'<title>'+E(o.tip)+'</title>':'')+'</rect>'};
  const dot=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+c+'"'+(o.fo!=null?' fill-opacity="'+o.fo+'"':'')+'>'+(o.tip?'<title>'+E(o.tip)+'</title>':'')+'</circle>'};
  const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
  // x axis helper: ticks at step, from lo to hi
  function xaxis(X,y0,y1,lo,hi,step,fmt){let s='';for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step){s+=line(X(v),y0,X(v),y1,{c:'var(--line)'})+t(X(v).toFixed(1),y1+14,fmt?fmt(v):f2(v).replace('.00',''),{a:'middle',fs:11,fill:'var(--mute)'})}return s}

  // 0. the prompt, its positions, and each model's top next tokens
  const f0=$('it8-f0-body'),f0s=$('it8-f0-sel'),f0c=$('it8-f0-cap');
  function roles(toks,io,s){const r=toks.map(()=>'');let seen=0;const strip=x=>x.replace(/^\s+/,'').replace(/[,.]$/,'');
    toks.forEach((x,i)=>{const w=strip(x);if(w===s){r[i]=seen?'S2':'S1';if(!seen&&i+1<toks.length)r[i+1]='S1+1';seen=1}else if(w===io)r[i]='IO'});r[toks.length-1]='END';return r}
  if(f0){const d0=()=>{const m=segVal(f0s,'g'),X=D.ex;let toks,top,io,s,cap;
      if(m==='g'){toks=X.gpt2.tokens;top=X.gpt2.top;io='Mary';s='John';cap='GPT-2 small. Logit difference on this prompt: '+f2(X.gpt2.ld)+'.'}
      else{toks=X.magpie.text.split(/(?=\s)/);io=X.magpie.io;s=X.magpie.s;top=m==='m'?X.magpie.trained:X.magpie.untrained;
        cap=m==='m'?'magpie seed 0 (a held-out template). P('+io+') '+f2(X.magpie.p[0])+', P('+s+') '+X.magpie.p[1].toFixed(5)+'.':'The same network before training (step 0): P('+io+') '+X.magpie.p[2].toFixed(5)+'. Whole words shown; magpie splits the town into pieces.'}
      const R=roles(toks,io,s);let h='<div class="it8-lab">The prompt and its positions</div><div>';
      toks.forEach((x,i)=>{const c=R[i]==='IO'?'io':(R[i]==='S1'||R[i]==='S2')?'s':R[i]==='END'?'end':'';h+='<span class="it8-ptok '+c+'">'+E(x.replace(/^ /,'\u00b7'))+'<small>'+(R[i]||'&nbsp;')+'</small></span>'});
      h+='</div><div class="it8-lab">Next token: the five most likely</div><div class="it8-bars">';
      const mx=Math.max(...top.map(x=>x[1]),0.01);
      top.forEach(([w,p])=>{const k=w.trim()===io?'io':w.trim()===s?'s':'';h+='<div class="r '+k+'"><span>'+E(w.replace(/^ /,'\u00b7'))+'</span><div class="b" style="width:'+(100*p/mx).toFixed(1)+'%"></div><span class="n">'+(p<0.01?p.toFixed(4):p.toFixed(2))+'</span></div>'});
      h+='</div><div class="it8-lab" style="font-weight:400">\u00b7 marks a space before the token. Green: the indirect object (IO); orange: the subject (S, said twice).</div>';
      f0.innerHTML=h;f0c.textContent=cap};
    RD.seg(f0s,d0);reg(d0)}

  // 1. the 144 heads, the circuit's classes
  const f1=$('it8-f1-svg'),f1s=$('it8-f1-sel'),f1c=$('it8-f1-cap');
  if(f1){legend($('it8-f1-leg'),CLS);
    const d1=()=>{const m=segVal(f1s,'paper'),C=D.circuits[m],W=wOf(f1),lab=34,cell=Math.min(34,(W-lab-6)/12),H=12*cell+lab;let s='';
      const cls={};CLS.forEach(c=>(C[c]||[]).forEach(h=>cls[h]=c));
      for(let l=1;l<=12;l++){const y=(12-l)*cell;s+=t(lab-6,(y+cell*0.66).toFixed(1),l,{a:'end',fs:11,fill:'var(--mute)'});
        for(let k=1;k<=12;k++){const h=l+'.'+k,c=cls[h],x=lab+(k-1)*cell;
          s+=rect(x+1,y+1,cell-2,cell-2,{f:c?CC[c]:'var(--soft)',s:c?'none':'var(--line)',sw:0.6,r:3,tip:'head '+h+(c?': '+CN[c]:'')});
          if(c&&cell>=33)s+=t((x+cell/2).toFixed(1),(y+cell*0.64).toFixed(1),h,{a:'middle',fs:11,fill:'#fff'})}}
      for(let k=1;k<=12;k++)s+=t((lab+(k-0.5)*cell).toFixed(1),12*cell+14,k,{a:'middle',fs:11,fill:'var(--mute)'});
      s+=t(lab+6*cell,12*cell+30,'head in the block',{a:'middle',fs:11.5,fill:'var(--mute)'})+'<text x="11" y="'+(6*cell)+'" font-size="11.5" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 11 '+(6*cell)+')">block</text>';
      f1.innerHTML=RD.svg(W,H,s,'grid of GPT-2 small heads coloured by circuit class');
      const n=Object.keys(cls).length,F=D.faith,fm=mean(F.map(x=>x.FM));
      f1c.textContent=(m==='paper'?'Wang et al.\u2019s circuit: '+n+' heads. Kept alone (the other '+(144-n)+' knocked out): F(C) = '+f2(mean(F.map(x=>x.paper))):'Ours: '+n+' heads. Kept alone: F(C) = '+f2(mean(F.map(x=>x.ours))))+
        ' against F(M) = '+f2(fm)+'. Nothing kept: '+f2(mean(F.map(x=>x.empty)))+'. 26 random heads: '+f2(Math.min(...F.flatMap(x=>x.rand)))+' to '+f2(Math.max(...F.flatMap(x=>x.rand)))+'. Means over 5 draws of 500 prompts.'};
    RD.seg(f1s,d1);reg(d1)}

  // 2. path patching stepper: one sender (head 10.10), receiver the output
  const f2e=$('it8-f2-svg'),f2c=$('it8-f2-cap');
  if(f2e){const R=D.rounds.direct.find(x=>x[0]==='10.10'),FA=D.FA||0,eff=R?R[1]:0;
    const caps=['Step 1. The clean prompt runs; every head\u2019s output is recorded (blue).','Step 2. The ABC prompt (three new names) runs; every head\u2019s output is recorded (orange).',
      'Step 3. The clean prompt runs again. Head 10.10 takes its ABC output; every other head is held at its clean output (locked); feed-forward layers are recomputed.',
      'Step 4. The output now reads only head 10.10\u2019s change: the LD falls by '+pc(-eff)+' of its value. That share is head 10.10\u2019s direct effect.'];
    const draw=i=>{const W=wOf(f2e),H=280,bx=18,bw=Math.min(300,W*0.6),x0=bx,mid=x0+bw/2;let s='';
      const rows=[['output (logits at END)',30],['feed-forward layers (every block)',78],['other heads in blocks 10 to 12',126],['head 10.10',174],['heads in blocks 1 to 9',222]];
      const colOf=(k)=>{if(i===0)return 'var(--c1)';if(i===1)return 'var(--c2)';if(k===3)return 'var(--c2)';if(k===0)return 'var(--acc)';if(k===1)return 'var(--mute)';return 'var(--c1)'};
      rows.forEach(([lab,y],k)=>{const c=colOf(k),locked=i>=2&&(k===2||k===4);
        s+=rect(x0,y,bw,34,{f:c,fo:k===1&&i>=2?0.18:0.22,s:c,sw:k===3?2.4:1.2,d:locked?'5 3':null,cls:(i===2&&k===3)?'rd-new':null});
        s+=t(mid,y+21,E(lab)+(locked?', held at clean':''),{a:'middle',fs:12,w:k===3?700:400});
        if(k<4)s+=line(mid,y+34,mid,y+48,{c:'var(--mute)'})});
      s+=t(mid,268,'tokens of the prompt',{a:'middle',fs:11.5,fill:'var(--mute)'})+line(mid,256,mid,258,{c:'var(--mute)'});
      // right panel: the LD
      const px=x0+bw+24,pw=W-px-10;
      if(pw>60){const fa=D.FA,fb=fa*(1+eff),mx=fa*1.1,Y=v=>200-150*v/mx;
        s+=t(px,22,'mean LD',{fs:12,w:600});
        const bars=i<3?[['clean',fa,'var(--c1)']]:[['clean',fa,'var(--c1)'],['patched',fb,'var(--acc)']];
        if(i===1)bars.push(['ABC',0.0,'var(--c2)']);
        const bwid=Math.min(44,(pw-10)/3);
        bars.forEach(([n,v,c],j)=>{const x=px+j*(bwid+8);s+=rect(x,Y(v),bwid,200-Y(v),{f:c,fo:0.85,cls:(i===3&&j===1)?'rd-new':null})+t(x+bwid/2,Y(v)-5,f2(v),{a:'middle',fs:11.5})+t(x+bwid/2,216,n,{a:'middle',fs:11,fill:'var(--mute)'})});
        s+=line(px,200,px+pw,200,{c:'var(--line)'})}
      f2e.innerHTML=RD.svg(W,H,s,'path patching steps');f2c.textContent=caps[i]};
    const A=RD.anim({card:'it8-f2',ctl:'it8-f2-ctl',n:4,draw,list:'it8-f2-steps',label:'Step of path patching'});reg(()=>A.redraw())}

  // 3. the four rounds: top heads by effect
  const f3=$('it8-f3-svg'),f3s=$('it8-f3-sel'),f3c=$('it8-f3-cap');
  if(f3){const CAP={direct:'Receiver: the output. Negative: the head helps the answer (name movers); positive: it works against it (negative name movers).',to_nm_q:'Receiver: the name movers\u2019 queries at END.',to_si_v:'Receiver: the S-inhibition heads\u2019 values at S2.',to_ind_k:'Receiver: the induction heads\u2019 keys at S1+1.'};
    const d3=()=>{const k=segVal(f3s,'direct'),rows=D.rounds[k],W=wOf(f3),lab=80,rh=22,top=22,H=top+rows.length*rh+34;
      const mx=Math.max(0.1,...rows.map(r=>Math.abs(r[1]))),x0=lab+46,pw=W-x0-46,X=v=>x0+pw/2+v/mx*pw/2;let s='';
      s+=line(X(0),top-6,X(0),top+rows.length*rh,{c:'var(--mute)'})+line(X(-0.05),top-6,X(-0.05),top+rows.length*rh,{c:'var(--ink)',d:'3 3'})+line(X(0.05),top-6,X(0.05),top+rows.length*rh,{c:'var(--ink)',d:'3 3'});
      s+=t(X(-0.05)-3,top-9,'\u22125%',{a:'end',fs:11,fill:'var(--mute)'})+t(X(0.05)+3,top-9,'+5%',{fs:11,fill:'var(--mute)'});
      rows.forEach(([h,v,c,pc_],j)=>{const y=top+j*rh,col=c?CC[c]:'var(--mute)';
        s+=t(lab,y+15,'head '+h+(pc_?'*':''),{a:'end',fs:12,w:c?600:400});
        s+=rect(Math.min(X(0),X(v)),y+4,Math.abs(X(v)-X(0)),rh-8,{f:col,fo:c?0.9:0.45,tip:'head '+h+': '+pc(v)+' of the LD'+(c?' ('+CN[c]+')':'')});
        s+=t(v<0?X(v)-4:X(v)+4,y+15,pc(v),{a:v<0?'end':'start',fs:11,fill:'var(--mute)'})});
      s+=t(W/2,H-6,'change in mean LD when the head is patched (share of the LD)',{a:'middle',fs:11.5,fill:'var(--mute)'});
      f3.innerHTML=RD.svg(W,H,s,'path patching effects');f3c.textContent=CAP[k]+' Colour: the class our rule gives (grey: none). *: in Wang et al.\u2019s circuit. Draw A, 500 prompts.'};
    RD.seg(f3s,d3);reg(d3)}

  // 4 and 11. circuit diagram
  function diagram(el,C,o){const W=wOf(el),H=o.H||330,cw=(W-16)/4,bh=o.bh||52;let s='';
    s+='<defs><marker id="'+o.id+'-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';
    const cols=['S1+1','S2','END','output'];cols.forEach((c,i)=>s+=t(8+cw*(i+0.5),16,c,{a:'middle',fs:12,w:600,fill:'var(--mute)'})+(i<3?line(8+cw*(i+1),24,8+cw*(i+1),H-6,{c:'var(--line)',d:'2 4'}):''));
    const pos={'previous token':[0,0.55],'induction':[1,0.3],'duplicate token':[1,0.72],'s-inhibition':[2,0.78],'name mover':[2,0.5],'negative name mover':[2,0.22],'backup name mover':[3,0.78],'s2 unclear':[1,0.51]};
    const box={};
    CLS.concat(['s2 unclear']).forEach(c=>{const hs=C[c]||[];if(!hs.length&&(!o.all||c==='s2 unclear'))return;const [ci,fy]=pos[c],x=8+cw*ci+6,w=cw-12,y=30+fy*(H-40)-bh/2;box[c]={x,y,w,h:bh};
      s+=rect(x,y,w,bh,{f:CC[c],fo:0.16,s:CC[c],sw:1.5,r:6});s+=t(x+w/2,y+15,CN[c],{a:'middle',fs:11.5,w:700});
      const txt=hs.join(' '),per=Math.max(3,Math.floor(w/34));const ln=[];for(let j=0;j<hs.length;j+=per)ln.push(hs.slice(j,j+per).join(' '));
      (ln.length?ln:['none']).slice(0,2).forEach((l,j)=>s+=t(x+w/2,y+31+j*14,l,{a:'middle',fs:11.5}))});
    const out={x:8+cw*3+6,y:30+0.42*(H-40)-24,w:cw-12,h:48};s+=rect(out.x,out.y,out.w,out.h,{f:'var(--soft)',s:'var(--ink)',r:6})+t(out.x+out.w/2,out.y+20,'logit difference',{a:'middle',fs:11.5,w:700})+t(out.x+out.w/2,out.y+36,'IO minus S',{a:'middle',fs:11,fill:'var(--mute)'});
    const arr=(a,b,lab,o2)=>{o2=o2||{};const A=a==='out'?out:box[a],B=b==='out'?out:box[b];if(!A||!B)return;
      let x1=A.x+A.w,y1=A.y+A.h/2,x2=B.x,y2=B.y+B.h/2;if(A.x===B.x){x1=A.x+A.w/2;x2=x1;y1=A.y+(B.y>A.y?A.h:0);y2=B.y+(B.y>A.y?0:B.h)}
      s+='<path d="M'+x1.toFixed(1)+','+y1.toFixed(1)+' C'+((x1+x2)/2).toFixed(1)+','+y1.toFixed(1)+' '+((x1+x2)/2).toFixed(1)+','+y2.toFixed(1)+' '+x2.toFixed(1)+','+y2.toFixed(1)+'" fill="none" stroke="'+(o2.c||'var(--mute)')+'" stroke-width="1.6"'+(o2.d?' stroke-dasharray="'+o2.d+'"':'')+' marker-end="url(#'+o.id+'-ar)"/>';
      if(lab)s+=t(((x1+x2)/2).toFixed(1),(((y1+y2)/2)-5).toFixed(1),lab,{a:'middle',fs:11.5,w:700,fill:'var(--ink)'})};
    arr('previous token','induction','k');arr('induction','s-inhibition','v');arr('duplicate token','s-inhibition','v');arr('s2 unclear','s-inhibition','v');arr('s-inhibition','name mover','q');
    arr('name mover','out','+');arr('negative name mover','out','\u2212',{c:'#e15759'});arr('backup name mover','out','',{d:'4 3'});
    el.innerHTML=RD.svg(W,H,s,o.label)}
  const f4=$('it8-f4-svg'),f4s=$('it8-f4-sel');
  if(f4){const d4=()=>diagram(f4,D.circuits[segVal(f4s,'paper')],{id:'it8-f4',label:'circuit diagram',H:360,bh:58,all:true});RD.seg(f4s,d4);reg(d4)}
  const f11=$('it8-f11-svg'),f11s=$('it8-f11-sel'),f11c=$('it8-f11-cap');
  if(f11){const d11=()=>{const s_=+segVal(f11s,'0'),M=D.magpie[s_];diagram(f11,M.classes,{id:'it8-f11',label:'magpie circuit diagram',H:330,bh:50,all:false});
      f11c.textContent='magpie seed '+s_+': '+M.n+' heads (6 blocks of 6). On half B: F(M) = '+f2(M.FM)+', F(C) = '+f2(M.FC)+' ('+pc(M.FC/M.FM)+'); 20 random circuits of the same size: at most '+f2(Math.max(...M.rand))+'. Classes with no head past the bar are left out.'};
    RD.seg(f11s,d11);reg(d11)}

  // 5. ablation types
  const f5=$('it8-f5-svg'),f5c=$('it8-f5-cap');
  if(f5){const d5=()=>{const W=wOf(f5),H=250,x0=40,y0=200,ph=170,A=D.abl,fm=mean(D.FM);
      const groups=[['empty','nothing kept'],['C_paper','Wang et al.\u2019s circuit kept'],['noNM','model minus 3 name movers']],kinds=[['zero','#e8a33d'],['mean','var(--acc)'],['resample','var(--c4)']];
      const lo=-1.2,hi=4.2,Y=v=>y0-(v-lo)/(hi-lo)*ph;let s='';
      for(let v=-1;v<=4;v++)s+=line(x0,Y(v),W-6,Y(v),{c:'var(--line)'})+t(x0-6,Y(v)+4,v,{a:'end',fs:11,fill:'var(--mute)'});
      s+=line(x0,Y(0),W-6,Y(0),{c:'var(--mute)'})+line(x0,Y(fm),W-6,Y(fm),{c:'var(--ink)',d:'5 4'})+t(x0+4,Y(fm)-5,'whole model '+f2(fm),{a:'start',fs:11.5});
      const gw=(W-x0-10)/3,bw=Math.min(34,gw/4.2);
      groups.forEach(([g,lab],gi)=>{const cx=x0+gw*(gi+0.5);kinds.forEach(([k,c],ki)=>{const vals=A[k][g],v=mean(vals),x=cx+(ki-1.5)*bw+2;
          s+=rect(x,Math.min(Y(v),Y(0)),bw-4,Math.abs(Y(v)-Y(0)),{f:c,fo:0.85,tip:lab+', '+k+': '+f2(v)});vals.forEach(u=>s+=dot(x+(bw-4)/2,Y(u),2,'var(--ink)',{fo:0.5}));
          s+=t(x+(bw-4)/2,(v>=0?Y(v)-5:Y(v)+13),f2(v),{a:'middle',fs:11})});
        s+=t(cx,y0+22,lab,{a:'middle',fs:11.5,fill:'var(--mute)'})});
      s+='<text x="11" y="'+Y(1.5)+'" font-size="11.5" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 11 '+Y(1.5)+')">mean LD</text>';
      f5.innerHTML=RD.svg(W,H+10,s,'ablation types');f5c.textContent='GPT-2 small, 5 draws of 500 prompts (dots: each draw). Only Wang et al.\u2019s circuit changes its story with the stand-in: mean '+f2(mean(A.mean.C_paper))+', resample '+f2(mean(A.resample.C_paper))+', zero '+f2(mean(A.zero.C_paper))+'.'};
    reg(d5)}

  // 6. faithfulness per draw
  const f6=$('it8-f6-svg'),f6c=$('it8-f6-cap');
  if(f6){const d6=()=>{const W=wOf(f6),F=D.faith,rows=[['whole model','FM','var(--ink)'],['Wang et al.\u2019s circuit','paper','var(--acc)'],['ours','ours','#4e79a7'],['naive circuit','naive','#f28e2b'],['26 random heads','rand','var(--mute)'],['nothing kept','empty','var(--mute)']];
      const lab=Math.min(150,W*0.34),x0=lab+10,pw=W-x0-14,lo=-2,hi=4.6,X=v=>x0+(v-lo)/(hi-lo)*pw,rh=30,top=10,H=top+rows.length*rh+34;let s='';
      s+=xaxis(X,top,top+rows.length*rh,-2,4,1);
      rows.forEach(([lab_,k,c],j)=>{const y=top+j*rh+rh/2;s+=t(lab,y+4,lab_,{a:'end',fs:12});
        const vals=k==='rand'?F.flatMap(x=>x.rand):F.map(x=>x[k]);vals.forEach(v=>s+=dot(X(v),y,k==='rand'?3:4.5,c,{fo:k==='rand'?0.45:0.85,tip:lab_+': '+f2(v)}));
        if(k!=='rand')s+=line(X(mean(vals)),y-9,X(mean(vals)),y+9,{c:c,w:2})});
      s+=t(x0+pw/2,H-4,'mean LD, the rest knocked out (mean)',{a:'middle',fs:11.5,fill:'var(--mute)'});
      f6.innerHTML=RD.svg(W,H,s,'faithfulness per draw');const fm=mean(F.map(x=>x.FM));
      f6c.textContent='Each dot one draw of 500 new prompts (random heads: 10 per draw); ticks: means. Ratios to the whole model: Wang et al. '+pc(mean(F.map(x=>x.paper))/fm)+', ours '+pc(mean(F.map(x=>x.ours))/fm)+', naive '+pc(mean(F.map(x=>x.naive))/fm)+'.'};
    reg(d6)}

  // 7. backup heads: before and after
  const f7=$('it8-f7-svg'),f7c=$('it8-f7-cap');
  if(f7){const d7=()=>{const W=wOf(f7),B=D.backup,rows=B.nm.map(r=>[r[0],r[1],r[2],'name mover']).concat(B.heads),lab=64,rh=21,top=18,H=top+rows.length*rh+34;
      const all=rows.flatMap(r=>[r[1],r[2]]),lo=Math.min(-0.5,...all),hi=Math.max(0.5,...all),x0=lab+8,pw=W-x0-12,X=v=>x0+(v-lo)/(hi-lo)*pw;let s='';
      s+=xaxis(X,top-6,top+rows.length*rh,Math.ceil(lo),Math.floor(hi),1)+line(X(0),top-6,X(0),top+rows.length*rh,{c:'var(--mute)'});
      rows.forEach(([h,b,a,c],j)=>{const y=top+j*rh;s+=t(lab,y+14,'head '+h,{a:'end',fs:12,w:j<3?700:400,fill:c?CC[c]:'var(--ink)'});
        s+=rect(Math.min(X(0),X(b)),y+3,Math.abs(X(b)-X(0)),7,{f:'var(--mute)',fo:0.5,tip:'head '+h+' before: '+f2(b)});
        s+=rect(Math.min(X(0),X(a)),y+11,Math.abs(X(a)-X(0)),7,{f:'var(--acc)',fo:0.9,tip:'head '+h+' after: '+f2(a)})});
      s+=t(x0+pw/2,H-4,'direct effect on the mean LD (logits; + helps the answer)',{a:'middle',fs:11.5,fill:'var(--mute)'});
      f7.innerHTML=RD.svg(W,H,s,'direct effects before and after');
      f7c.textContent='GPT-2 small, means over 5 draws. The first three rows are the knocked-out name movers (after: nothing left). Head names are coloured by Wang et al.\u2019s class. Mean LD: '+f2(B.F[0])+' before, '+f2(B.F[1])+' after.'};
    reg(d7)}

  // 8. completeness scatter
  const f8=$('it8-f8-svg'),f8c=$('it8-f8-cap');
  if(f8){const d8=()=>{const W=wOf(f8),C=D.comp,H=Math.min(W,380),x0=40,y0=H-34,pw=W-x0-12,ph=y0-10;
      const pts=C.random.concat(C.cls.map(r=>[r[1],r[2]]),C.greedy||[],C.paper_sets||[]),lo=Math.min(-1,...pts.flat())-0.3,hi=Math.max(4,...pts.flat())+0.3;
      const X=v=>x0+(v-lo)/(hi-lo)*pw,Y=v=>y0-(v-lo)/(hi-lo)*ph;let s='';
      for(let v=Math.ceil(lo);v<=hi;v++)s+=line(X(v),Y(lo),X(v),Y(hi),{c:'var(--line)'})+line(X(lo),Y(v),X(hi),Y(v),{c:'var(--line)'})+t(X(v),y0+14,v,{a:'middle',fs:11,fill:'var(--mute)'})+t(x0-6,Y(v)+4,v,{a:'end',fs:11,fill:'var(--mute)'});
      s+=line(X(lo),Y(lo),X(hi),Y(hi),{c:'var(--ink)',d:'5 4'});
      C.random.forEach(p=>s+=dot(X(p[0]),Y(p[1]),3.2,'var(--mute)',{fo:0.55,tip:'random half: '+f2(p[0])+', '+f2(p[1])}));
      C.cls.forEach(r=>{s+=dot(X(r[1]),Y(r[2]),5,CC[r[0]]||'var(--c4)',{tip:CN[r[0]]+': '+f2(r[1])+', '+f2(r[2])})});
      (C.greedy||[]).forEach(p=>s+=dot(X(p[0]),Y(p[1]),4.5,'var(--c2)',{fo:0.85,tip:'our best greedy set: '+f2(p[0])+', '+f2(p[1])}));
      (C.paper_sets||[]).forEach(p=>s+='<rect x="'+(X(p[0])-5).toFixed(1)+'" y="'+(Y(p[1])-5).toFixed(1)+'" width="10" height="10" fill="var(--acc)" transform="rotate(45 '+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)+')"><title>Wang et al. set: '+f2(p[0])+', '+f2(p[1])+'</title></rect>');
      s+=t(x0+pw/2,H-4,'F(C \\ K): the circuit without K',{a:'middle',fs:11.5,fill:'var(--mute)'})+'<text x="11" y="'+(y0-ph/2)+'" font-size="11.5" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 11 '+(y0-ph/2)+')">F(M \\ K): the model without K</text>';
      f8.innerHTML=RD.svg(W,H,s,'completeness scatter');
      f8c.textContent='GPT-2 small. The distance from the dashed line (y = x) is the incompleteness score. Whole classes are coloured by class. '+(C.pts_new?'Random halves: the 10 per draw the text uses (draws 11 to 15, 50 points); Wang et al.\u2019s four sets (diamonds) and our best greedy set: means over the same draws.':'Greedy and Wang et al.\u2019s sets: measured on draw 12. Random halves: an earlier sample of 50; the verdict uses the newer halves.')};
    reg(d8)}

  // 9. minimality
  const f9=$('it8-f9-svg'),f9c=$('it8-f9-cap');
  if(f9){const d9=()=>{const W=wOf(f9),M=D.min,lab=58,rh=17,top=8,H=top+M.length*rh+34,mx=Math.max(...M.map(r=>Math.max(r[3],r[4]))),x0=lab+8,pw=W-x0-14,X=v=>x0+v/mx*pw;let s='';
      s+=xaxis(X,top,top+M.length*rh,0,mx,0.5);
      M.forEach(([h,m,lo,hi,p,c],j)=>{const y=top+j*rh;s+=t(lab,y+12,h,{a:'end',fs:11.5,fill:CC[c]});
        s+=rect(x0,y+2,X(p)-x0,5,{f:'var(--mute)',fo:0.55,tip:'head '+h+', Wang et al.: '+f2(p)});
        s+=rect(x0,y+8,X(m)-x0,6,{f:CC[c],fo:0.9,tip:'head '+h+', ours: '+f2(m)+' ('+f2(lo)+' to '+f2(hi)+')'})+line(X(lo),y+11,X(hi),y+11,{c:'var(--ink)',w:1.2})});
      s+=t(x0+pw/2,H-4,'minimality score (logits)',{a:'middle',fs:11.5,fill:'var(--mute)'});
      f9.innerHTML=RD.svg(W,H,s,'minimality scores');f9c.textContent='Wang et al.\u2019s 26 heads, coloured by class; each head with the K set their Appendix K gives it. Grey bar: their score; coloured bar: ours (line: the range over 5 draws).'};
    reg(d9)}

  // 10. ROC of the searches
  const f10=$('it8-f10-svg'),f10c=$('it8-f10-cap');
  if(f10){const d10=()=>{const W=wOf(f10),R=D.roc;if(!R){f10.textContent='(runs pending)';return}
      const H=Math.min(W,340),x0=44,y0=H-36,pw=Math.min(W-x0-14,y0-12),ph=pw,X=v=>x0+v*pw,Y=v=>y0-v*ph;let s='';
      [0,0.25,0.5,0.75,1].forEach(v=>{s+=line(X(v),Y(0),X(v),Y(1),{c:'var(--line)'})+line(X(0),Y(v),X(1),Y(v),{c:'var(--line)'})+t(X(v),y0+14,v.toFixed(2),{a:'middle',fs:11,fill:'var(--mute)'})+t(x0-6,Y(v)+4,v.toFixed(2),{a:'end',fs:11,fill:'var(--mute)'})});
      s+=line(X(0),Y(0),X(1),Y(1),{c:'var(--mute)',d:'4 4'});
      if(R.eap)s+='<polyline fill="none" stroke="var(--acc)" stroke-width="2.2" points="'+R.eap.map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'"/>';
      (R.acdc||[]).forEach(a=>{s+=dot(X(a[1]),Y(a[2]),6,'var(--c2)',{tip:'ACDC tau '+a[0]+': '+a[3]+' edges, '+a[4]+' heads'})+t(X(a[1])+9,Y(a[2])+4,'\u03c4 '+a[0],{fs:11.5})});
      s+=t(X(0.55),Y(0.2),'EAP',{fs:12,w:700,fill:'var(--acc)'});
      s+=t(x0+pw/2,H-4,'share of the other 118 heads ranked in',{a:'middle',fs:11.5,fill:'var(--mute)'})+'<text x="11" y="'+(y0-ph/2)+'" font-size="11.5" fill="var(--mute)" text-anchor="middle" transform="rotate(-90 11 '+(y0-ph/2)+')">share of the 26 heads found</text>';
      f10.innerHTML=RD.svg(W,H,s,'ROC of circuit search');
      f10c.textContent='GPT-2 small. Line: EAP, heads ranked by their largest edge score (mean over 5 draws of 100 prompts), read from the top. Dots: ACDC at each threshold (one run, 100 prompts). Dashed: a random ranking.'};
    reg(d10)}

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));
  draws.forEach(f=>f());
})();
