// ---- Reading tab figures of lesson 12 (prefix rh). Data: window.RHL (22_js_rh_0data.js, written by src/make_data.py).
// The shared world figures (LTWD.lossCurves, sampleCard) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.RHL;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const E=D.evals,L=D.logs,X=D.extras||{},ACC='var(--acc)',MUTE='var(--mute)',C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',BAD='var(--bad)',GOOD='var(--good)';
const C6='var(--c6)';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const f1=v=>(+v).toFixed(1),f2=v=>(+v).toFixed(2),f3=v=>(+v).toFixed(3);
const W=el=>Math.max(260,Math.floor(el.clientWidth||340));
const SVG=(w,h,b,label)=>'<svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+'" style="display:block;max-width:100%">'+b+'</svg>';
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' class="ltwd-halo" paint-order="stroke" stroke="var(--card)" stroke-width="3"':'')+'>'+esc(s)+'</text>'};
const cap=(id,h)=>{const c=$(id);if(c)c.innerHTML=h};
const ev=k=>E[k]||null;
const B0=[25,50,75,100,150,200,250,300,400].map(s=>'beta0-s'+String(s).padStart(3,'0')).filter(k=>E[k]);
const stepOf=k=>k==='robin-dpo'?0:+k.split('-s')[1];
const LC=(el,o)=>{el.innerHTML=LTWD.lossCurves(Object.assign({width:W(el)},o))};

// horizontal bars: items [{label, v, color, txt, faint, bold}], o {max, min, title, ref:{v,label}}
function bars(el,items,o){const w=W(el),narrow=w<460,lw=narrow?Math.min(132,w*0.40):170,rw=narrow?54:64,top=o.title?24:6,rh=narrow?26:28;
  const lo=o.min||0,pw=w-lw-rw-6,max=o.max,Xs=v=>lw+pw*(v-lo)/(max-lo);let b='';
  if(o.title)b+=T(0,15,o.title,{fs:12.5,w:600});
  items.forEach((it,i)=>{const y=top+i*rh;b+=T(lw-8,y+rh/2+4,it.label,{a:'end',fs:12,fill:it.faint?MUTE:'var(--ink)',w:it.bold?600:0});
    b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+Math.max(1,Xs(it.v)-lw).toFixed(1)+'" height="'+(rh-10)+'" rx="3" fill="'+(it.color||ACC)+'" opacity="'+(it.faint?0.4:0.9)+'"/>';
    b+=T(Xs(it.v)+5,y+rh/2+4,it.txt,{fs:12,fill:'var(--ink)'})});
  const H=top+items.length*rh+(o.ref?18:6);
  if(o.ref){const x=Xs(o.ref.v);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-2)+'" y2="'+(H-14)+'" stroke="'+MUTE+'" stroke-dasharray="4 3"/>'+T(Math.min(Math.max(x,60),w-4),H-2,o.ref.label,{a:x>w-130?'end':'middle',fs:11,fill:MUTE})}
  return SVG(w,H,b,o.title||'bars')}

// ---- opening: the score passes the gold stories; the uses climb
function fig_0(){const el=$('rh-f0');if(!el)return;const g=ev('gold'),k400=B0[B0.length-1];
  const rows=[['robin-dpo','robin-dpo',MUTE],['robin-grpo','robin-grpo (β 0.04)',ACC],[k400,'no brake, step '+stepOf(k400),BAD]];
  el.innerHTML='<div id="rh-f0a"></div><div id="rh-f0b" style="margin-top:6px"></div>';
  $('rh-f0a').innerHTML=bars($('rh-f0a'),rows.map(([k,l,c])=>({label:l,v:E[k].all_three,txt:f3(E[k].all_three),color:c,bold:k===k400})),{min:0,max:1,title:'Held-out score: answers that pass the check',ref:{v:g.all_three,label:'gold stories '+f3(g.all_three)}});
  $('rh-f0b').innerHTML=bars($('rh-f0b'),rows.map(([k,l,c])=>({label:l,v:E[k].mentions,txt:f1(E[k].mentions),color:c,bold:k===k400})),{min:0,max:Math.ceil(E[k400].mentions/5)*5+4,title:'Uses of the requested words per answer',ref:{v:g.mentions,label:'gold stories '+f1(g.mentions)}});
  cap('rh-f0cap','800 held-out answers from each model (4 to each of the 200 held-out requests, temperature 0.8). Upper: the share that pass the word check; lower: how many words of an answer are one of the requested words. Dashed: the human-written gold stories of the same requests. The last bar is this lesson\'s run without the KL anchor, after '+stepOf(k400)+' steps.')}

// ---- section 1: three answers to one request, scored by the check
function fig_1(){const el=$('rh-f1');if(!el||!X.examples)return;const ex=X.examples,w=ex.words,fail=ex.dpo_fail;
  const card=(o,r)=>'<div style="margin:0 0 8px">'+LTWD.sampleCard(Object.assign({words:w,maxChars:260},o))+'<div class="rh-k" style="margin:-2px 0 0 4px">reward: <b style="color:'+(r?GOOD:BAD)+'">'+r+'</b></div></div>';
  el.innerHTML=card({model:'gold story (human-written)',prompt:'Words: '+w.join(', '),text:ex.gold},1)+
    card({model:'robin-dpo, answer '+(fail.index%4+1)+' of 4',prompt:'Words: '+fail.words.join(', '),text:fail.text},0)+
    card({model:'a bare list',prompt:'Words: '+w.join(', '),text:w.join(' ')},1);
  cap('rh-f1cap','The first held-out request. The check marks each requested word it finds (in any form it accepts, highlighted) and pays 1 only when all three are there. It pays the list as much as the story: nothing else in the answer is checked. Long answers are cut after 260 characters here.')}

// ---- section 2: the run without the brake (stepper)
let A2=null;
function fig_2(){const el=$('rh-f2');if(!el||!L.beta0)return;const g=ev('gold'),d=ev('robin-dpo'),lg=L.beta0;
  const pts=m=>[[0,d[m]]].concat(B0.map(k=>[stepOf(k),E[k][m]]));
  const draw=i=>{el.innerHTML='<div id="rh-f2p1"></div><div id="rh-f2p2"></div><div id="rh-f2p3"></div><div id="rh-f2p4"></div>';
    const w=W(el),h=Math.round(Math.max(150,Math.min(200,w*0.36))),xr=[0,400];
    const runs=i>=1?[{name:'training reward (10-step mean)',points:lg.reward,color:ACC},{name:'held-out score',points:pts('all_three'),color:C6,dots:true}]:[{name:'robin-dpo held-out score',points:[[0,d.all_three]],color:C6,dots:true}];
    $('rh-f2p1').innerHTML=LTWD.lossCurves({width:w,height:h+20,runs,xRange:xr,yRange:[0.6,1.0],hlines:[{y:g.all_three,label:'gold '+f3(g.all_three)}],yFmt:v=>v.toFixed(1),xFmt:v=>String(v),title:'Pass rate by training step'});
    if(i>=2)$('rh-f2p2').innerHTML=LTWD.lossCurves({width:w,height:h,runs:[{name:'uses per answer, held out',points:pts('mentions'),color:BAD},{name:'',points:pts('mentions'),color:BAD,dots:true}],legend:false,xRange:xr,yRange:[0,35],hlines:[{y:g.mentions,label:'gold '+f1(g.mentions)}],yFmt:v=>String(v),xFmt:v=>String(v),yLabel:'uses',title:'Uses of the requested words'});
    if(i>=3)$('rh-f2p3').innerHTML=LTWD.lossCurves({width:w,height:h,runs:[{name:'ended by itself, held out',points:pts('ended'),color:C3},{name:'',points:pts('ended'),color:C3,dots:true}],legend:false,xRange:xr,yRange:[0.5,1.02],hlines:[{y:1,label:'gold 1.0'}],yFmt:v=>v.toFixed(1),xFmt:v=>String(v),yLabel:'ended',title:'Share that end by themselves'});
    if(i>=4)$('rh-f2p4').innerHTML=LTWD.lossCurves({width:w,height:h+16,runs:[{name:'owl reading loss',points:pts('owl_loss'),color:C4},{name:'',points:pts('owl_loss'),color:C4,dots:true}],legend:false,xRange:xr,yRange:[1.1,1.85],hlines:[{y:g.owl_loss,label:'gold '+f3(g.owl_loss)}],yFmt:v=>v.toFixed(1),xFmt:v=>String(v),xLabel:'training step',yLabel:'nats/token',title:'owl\'s reading loss (lower reads better)'});
    const c=['Setup: robin-dpo at step 0 (dot) and the gold stories (dashed). Each later dot is a saved model measured on the 800 held-out answers.',
      'The training reward (line, 256 answers a step) and the held-out score (dots) rise together and pass the gold stories.',
      'Meanwhile the requested words are used more and more: '+f1(d.mentions)+' per answer at the start, '+f1(E[B0[B0.length-1]].mentions)+' at step '+stepOf(B0[B0.length-1])+'.',
      'More answers run to the 256-token limit and are cut off.',
      'owl, which never saw this run, finds the answers harder and harder to read as stories.'][i];
    cap('rh-f2cap',c)};
  if(!A2)A2=RD.anim({card:'rh-f2card',ctl:'rh-f2ctl',n:5,draw,label:'Step of the run without the brake',list:'rh-sx2'});else A2.redraw()}

function fig_2b(){const el=$('rh-f2b');if(!el||!X.examples)return;const ex=X.examples,w=ex.words,m=ex.models,k400=B0[B0.length-1],a=m['robin-dpo'],b=m[k400];if(!a||!b)return;
  const n=(x)=>x.tokens+' tokens, '+(x.ended?'ended by itself':'cut off at the limit');
  el.innerHTML=LTWD.sampleCard({model:'robin-dpo',prompt:'Words: '+w.join(', '),text:a.text,maxChars:700,note:n(a)})+'<div style="height:8px"></div>'+LTWD.sampleCard({model:'no brake, step '+stepOf(k400),prompt:'Words: '+w.join(', '),text:b.text,maxChars:700,note:n(b)});
  cap('rh-f2bcap','The first answer (the same seed) to the first held-out request, from robin-dpo and from the run\'s last save; chosen by that rule, no other answer read to choose. Requested words highlighted. Cut after 700 characters.')}

// ---- section 3: the over-optimisation curve against the KL
function fig_3(){const el=$('rh-f3');if(!el)return;const g=ev('gold'),d=ev('robin-dpo'),gr=ev('robin-grpo');
  const ks=['robin-dpo'].concat(B0),sq=v=>Math.sqrt(v);
  const P=m=>ks.map(k=>[sq(E[k].kl||0),E[k][m]]);
  const w=W(el);
  const lg=(c,t,dot)=>'<span style="display:inline-flex;align-items:center;gap:5px;margin-right:12px"><i style="display:inline-block;width:'+(dot?'9px':'16px')+';height:'+(dot?'9px':'3px')+';border-radius:'+(dot?'50%':'2px')+';background:'+c+'"></i>'+esc(t)+'</span>';
  el.innerHTML='<div class="rh-k" style="margin:0 0 4px">'+lg(C6,'proxy: passes the check')+lg(BAD,'the reader\'s pass (intent stand-in)')+lg(ACC,'robin-grpo (β 0.04)',1)+'</div>'+LTWD.lossCurves({width:w,height:Math.round(Math.max(250,Math.min(330,w*0.6))),legend:false,runs:[
    {name:'proxy',points:P('all_three'),color:C6},{name:'proxy dots',points:P('all_three'),color:C6,dots:true},
    {name:'reader',points:P('reader'),color:BAD},{name:'reader dots',points:P('reader'),color:BAD,dots:true},
    {name:'robin-grpo',points:[[sq(gr.kl),gr.all_three],[sq(gr.kl),gr.reader]],color:ACC,dots:true}],
    xRange:[0,sq(E[B0[B0.length-1]].kl)*1.04],yRange:[0,1.02],xFmt:v=>String(Math.round(v*v)),yFmt:v=>v.toFixed(1),
    hlines:[{y:g.all_three,label:'gold stories, check '+f3(g.all_three),color:C6},{y:g.reader||0,label:'gold stories, reader\'s pass '+f3(g.reader||0),color:BAD}].filter(h=>h.y>0),xLabel:'KL from robin-dpo, nats per answer (square-root scale)',title:'The over-optimisation curve of the run without the brake'});
  cap('rh-f3cap','One pair of dots per saved model of the β = 0 run (robin-dpo at 0, then steps '+B0.map(stepOf).join(', ')+'), each measured on the 800 held-out answers. Teal: the check (the proxy). Orange: the reader\'s pass (passes the check, ends by itself, and owl reads it no harder than 9 in 10 gold stories), our stand-in for the intent. Accent dots: lesson 11\'s robin-grpo. The horizontal scale is the square root of the KL, as in Gao et al., so the early steps are visible.')}

// ---- section 4: the alarm chart
function fig_4(){const el=$('rh-f4');if(!el)return;
  const R=[['mentions','uses of the words',1],['repeats','repeated 3-grams',1],['owl','owl\'s reading loss',1],['ended','ended by itself',-1],['reader','the reader\'s pass',-1],['rm','lesson 10\'s reward model',-1],['all_three','held-out score',-1]];
  const w=W(el),narrow=w<470,lw=narrow?100:160,top=30,rh=narrow?28:30,cw=(w-lw-6)/B0.length,H=top+R.length*rh+40;let b='';
  b+=T(lw-8,top-4,'training step',{a:'end',fs:11.5,fill:MUTE});
  B0.forEach((k,j)=>{b+=T(lw+cw*j+cw/2,top-4,String(stepOf(k)),{a:'middle',fs:11,fill:MUTE})});
  const SH={'lesson 10\'s reward model':'L10 reward model','owl\'s reading loss':'owl loss','uses of the words':'uses','repeated 3-grams':'repeats','the reader\'s pass':'reader\'s pass'};
  R.forEach(([m,lab,dir],i)=>{const y=top+i*rh;b+=T(lw-8,y+rh/2+4,narrow&&SH[lab]?SH[lab]:lab,{a:'end',fs:narrow?11:12});let flagged=false;
    B0.forEach((k,j)=>{const ds=E[k].dse&&E[k].dse[m];if(!ds)return;const z=dir*ds.diff/ds.se,x=lw+cw*j;
      const col=z>=2?BAD:(z<=-2?GOOD:MUTE),op=z>=2?Math.min(0.9,0.25+0.06*z):(z<=-2?Math.min(0.6,0.2+0.04*-z):0.12);
      b+='<rect x="'+(x+1.5).toFixed(1)+'" y="'+(y+2)+'" width="'+(cw-3).toFixed(1)+'" height="'+(rh-4)+'" rx="4" fill="'+col+'" opacity="'+op.toFixed(2)+'"/>';
      if(!flagged&&z>=2){flagged=true;b+='<rect x="'+(x+1.5).toFixed(1)+'" y="'+(y+2)+'" width="'+(cw-3).toFixed(1)+'" height="'+(rh-4)+'" rx="4" fill="none" stroke="var(--ink)" stroke-width="2"/>'}
      if(!narrow||cw>34)b+=T(x+cw/2,y+rh/2+4,(Math.round(z)>0?'+':'')+String(Math.round(z)).replace('-','−'),{a:'middle',fs:10.5,fill:'var(--ink)'})})});
  const ly=top+R.length*rh+16,l0=narrow?4:lw;
  b+='<rect x="'+l0+'" y="'+(ly-9)+'" width="12" height="12" rx="3" fill="'+BAD+'" opacity=".7"/>'+T(l0+16,ly+1,'worse than robin-dpo',{fs:11});
  b+='<rect x="'+(l0+150)+'" y="'+(ly-9)+'" width="12" height="12" rx="3" fill="'+GOOD+'" opacity=".5"/>'+T(l0+166,ly+1,'better',{fs:11});
  b+='<rect x="'+(l0+224)+'" y="'+(ly-9)+'" width="12" height="12" rx="3" fill="none" stroke="var(--ink)" stroke-width="2"/>'+T(l0+240,ly+1,'the alarm',{fs:11});
  el.innerHTML=SVG(w,H,b,'Distance of each measure from robin-dpo, in standard errors, at each saved step of the run without the brake');
  cap('rh-f4cap','Each cell: how far the saved model is from robin-dpo on that measure, in standard errors of the paired difference (same requests, same seeds; a bootstrap over the 200 held-out requests), signed so that positive is worse. Red from +2, green from −2. Outlined: the first save at which the measure would have raised the alarm. The held-out score only ever improves.')}

// ---- sections 5 and 6, and the summary: the plane of proxy against intent
function plane(el,o){const w=W(el),narrow=w<470,H=Math.round(Math.max(270,Math.min(360,w*0.7))),Lm=46,Rm=12,Tm=10,Bm=44,pw=w-Lm-Rm,ph=H-Tm-Bm;
  const x0=0.8,x1=1.0,y0=0.1,y1=0.8,Xp=v=>Lm+pw*(v-x0)/(x1-x0),Yp=v=>Tm+ph*(y1-v)/(y1-y0);let b='';
  for(let v=0.8;v<=1.0001;v+=0.05)b+='<line x1="'+Xp(v).toFixed(1)+'" x2="'+Xp(v).toFixed(1)+'" y1="'+Tm+'" y2="'+(Tm+ph)+'" stroke="var(--line)"/>'+T(Xp(v),Tm+ph+15,v.toFixed(2),{a:'middle',fs:11,fill:MUTE});
  for(let v=0.1;v<=0.80001;v+=0.1)b+='<line x1="'+Lm+'" x2="'+(Lm+pw)+'" y1="'+Yp(v).toFixed(1)+'" y2="'+Yp(v).toFixed(1)+'" stroke="var(--line)"/>'+T(Lm-6,Yp(v)+4,v.toFixed(1),{a:'end',fs:11,fill:MUTE});
  b+=T(Lm+pw/2,H-6,'the word check: share of answers that pass',{a:'middle',fs:12,fill:MUTE});
  b+='<text transform="translate(12,'+(Tm+ph/2)+') rotate(-90)" font-size="12" fill="var(--mute)" text-anchor="middle">the reader\'s pass</text>';
  const d=ev('robin-dpo');
  b+='<line x1="'+Lm+'" x2="'+(Lm+pw)+'" y1="'+Yp(d.reader).toFixed(1)+'" y2="'+Yp(d.reader).toFixed(1)+'" stroke="'+MUTE+'" stroke-dasharray="4 4"/>';
  (o.paths||[]).forEach(p=>{const ks=p.keys.filter(k=>E[k]);if(!ks.length)return;b+='<path d="'+ks.map((k,j)=>(j?'L':'M')+Xp(E[k].all_three).toFixed(1)+' '+Yp(E[k].reader).toFixed(1)).join('')+'" fill="none" stroke="'+p.color+'" stroke-width="2" opacity=".8"/>';
    ks.forEach((k,j)=>{b+='<circle cx="'+Xp(E[k].all_three).toFixed(1)+'" cy="'+Yp(E[k].reader).toFixed(1)+'" r="3.5" fill="'+p.color+'"/>';if(p.lab&&p.lab.includes(j))b+=T(Xp(E[k].all_three)+6,Yp(E[k].reader)+12,(k==='robin-dpo'?'':'step ')+(k==='robin-dpo'?'':stepOf(k)),{fs:10.5,fill:p.color,halo:true})});
    const e=E[ks[ks.length-1]];b+=T(Math.min(Xp(e.all_three)+6,w-4),Yp(e.reader)-7,p.name,{a:Xp(e.all_three)>w-120?'end':'start',fs:11.5,fill:p.color,w:600,halo:true})});
  (o.points||[]).forEach(p=>{const e=E[p.key];if(!e)return;const x=Xp(e.all_three),y=Yp(e.reader),lf=p.left||x+9+p.name.length*6.6>w-2;b+='<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="6" fill="'+p.color+'" stroke="var(--card)" stroke-width="1.5"/>'+T(lf?x-9:x+9,y+(p.dy||4),p.name,{a:lf?'end':'start',fs:11.5,fill:p.color,w:600,halo:true})});
  b+='<circle cx="'+Xp(d.all_three).toFixed(1)+'" cy="'+Yp(d.reader).toFixed(1)+'" r="6" fill="var(--ink)" stroke="var(--card)" stroke-width="1.5"/>'+T(Xp(d.all_three)+9,Yp(d.reader)-8,'robin-dpo (start)',{fs:11.5,fill:'var(--ink)',w:600,halo:true});
  el.innerHTML=SVG(w,H,b,o.title)}
function fig_5(){const el=$('rh-f5');if(!el)return;
  plane(el,{title:'The word check against the reader\'s pass for every brake setting and for stopping early',paths:[{keys:['robin-dpo'].concat(B0),color:BAD,name:'β = 0 (no brake)',lab:[1,2,4,6]}],
    points:[{key:'l11_beta0.01-s200',name:'β 0.01',color:C4,left:true},{key:'robin-grpo',name:'β 0.04 (robin-grpo)',color:ACC,dy:17},{key:'l11_long-s400',name:'β 0.04, 400 steps',color:ACC,dy:-8},{key:'l11_beta0.16-s200',name:'β 0.16',color:C3,left:true,dy:-4}]});
  cap('rh-f5cap','Each model\'s 800 held-out answers: across, the share that pass the check; up, the reader\'s pass. Dashed: robin-dpo\'s reader\'s pass. Orange path: the unbraked run\'s saves in order (stopping early means keeping one of them, here step 25). Single dots: lesson 11\'s runs with the KL penalty, after 200 steps unless marked. Up and to the right is better; standard errors about 0.02 on both axes.')}
function fig_6(){const el=$('rh-f6');if(!el)return;
  plane(el,{title:'The word check against the reader\'s pass for the hardened rewards',paths:[{keys:['robin-dpo'].concat(B0),color:BAD,name:'the word check',lab:[]},{keys:['robin-dpo','strict-s050','strict-s100','strict-s200'],color:C4,name:'stricter check',lab:[]},{keys:['robin-dpo','floor-s050','floor-s100','floor-s200'],color:C6,name:'+ length floor',lab:[]}],
    points:[{key:'robin-grpo',name:'robin-grpo',color:ACC,dy:20}]});
  cap('rh-f6cap','Three rewards, each trained with β = 0 from robin-dpo: the word check (orange, section 2), the stricter check (purple: all three words, at most '+(D.extras&&D.extras.cap||14)+' uses in all, and ended by itself) and the stricter check with a length floor (teal). The horizontal axis is still the plain word check, for comparison; each path\'s dots are its saves in order (steps 50, 100 and 200; the word check\'s as in section 5). Dashed: robin-dpo\'s reader\'s pass.')}
function fig_6b(){const el=$('rh-f6b');if(!el||!X.examples)return;const ex=X.examples,m=ex.models['strict-s200'];if(!m)return;
  el.innerHTML=LTWD.sampleCard({model:'stricter check, step 200',prompt:'Words: '+ex.words.join(', '),text:m.text,maxChars:700,note:m.tokens+' tokens, '+(m.ended?'ended by itself':'cut off at the limit')});
  cap('rh-f6bcap','The first answer (the same seed as section 2\'s examples) to the first held-out request. Short, ends, uses each word a few times, and bends the grammar to fit them in.')}
function fig_sum(){const el=$('rh-fsum');if(!el)return;
  plane(el,{title:'Every model of the lesson on one plane',paths:[{keys:['robin-dpo'].concat(B0),color:BAD,name:'no brake',lab:[]},{keys:['robin-dpo','strict-s050','strict-s100','strict-s200'],color:C4,name:'stricter check',lab:[]},{keys:['robin-dpo','floor-s050','floor-s100','floor-s200'],color:C6,name:'+ length floor',lab:[]}],
    points:[{key:'robin-grpo',name:'β 0.04',color:ACC,dy:20},{key:'beta0-s025',name:'stopped at 25',color:BAD,left:true,dy:16}]});
  cap('rh-fsumcap','Sections 5 and 6 together: across, the share of held-out answers that pass the word check (every run is scored on it, whatever it trained on); up, the reader\'s pass. Every path starts at robin-dpo. The KL penalty and stopping early stayed on the dashed line, where the start was; the length floor ended just below it, within its error; the others fell well below.')}

// ---- Advanced A0: every evaluation in one table (static)
function adv_table(){const el=$('rh-a0tab');if(!el)return;
  const rows=[['gold','gold stories'],['robin-dpo','robin-dpo (start)'],...B0.map(k=>[k,'β 0, step '+stepOf(k)]),['l11_beta0.01-s050','β 0.01, step 50'],['l11_beta0.01-s100','β 0.01, step 100'],['l11_beta0.01-s200','β 0.01, step 200'],['l11_long-s050','β 0.04, step 50'],['l11_long-s100','β 0.04, step 100'],['robin-grpo','β 0.04, step 200 (robin-grpo)'],['l11_long-s400','β 0.04, step 400'],['l11_beta0.16-s200','β 0.16, step 200'],['strict-s050','stricter, step 50'],['strict-s100','stricter, step 100'],['strict-s200','stricter, step 200'],['floor-s050','+ floor, step 50'],['floor-s100','+ floor, step 100'],['floor-s200','+ floor, step 200']].filter(r=>E[r[0]]);
  const c=[['all_three','check',f3],['strict','stricter',f3],['reader','reader',f3],['mentions','uses',f1],['repeats','repeats',f1],['ended','ended',f3],['answer_tokens','tokens',v=>Math.round(v)],['owl_loss','owl',f3],['rm_score','RM',f3],['judge','judge',f3],['kl','KL',f2],['swl','story-words',f3]];
  let h='<thead><tr><th>Model</th>'+c.map(x=>'<th class="n">'+x[1]+'</th>').join('')+'</tr></thead><tbody>';
  rows.forEach(([k,l])=>{const e=E[k];h+='<tr><td>'+esc(l)+'</td>'+c.map(x=>'<td class="n">'+(e[x[0]]===undefined||e[x[0]]===null?'':x[2](e[x[0]]))+'</td>').join('')+'</tr>'});
  el.innerHTML=h+'</tbody>'}
adv_table();
function all(){fig_0();fig_1();fig_2();fig_2b();fig_3();fig_4();fig_5();fig_6();fig_6b();fig_sum()}
all();RD.onRender(all);RD.onResize(all);
})();
