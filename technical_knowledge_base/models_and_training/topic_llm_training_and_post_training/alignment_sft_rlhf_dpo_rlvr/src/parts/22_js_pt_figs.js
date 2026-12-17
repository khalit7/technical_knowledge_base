// ---- Reading tab figures of lesson 10 (prefix pt). Data: window.PTD (22_js_pt_0data.js, written by src/make_data.py).
// The shared world figures (LTWD.lossCurves, sampleCard, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.PTD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const C6='var(--c6)',E=D.evals,ACC='var(--acc)',MUTE='var(--mute)',C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',BAD='var(--bad)',GOOD='var(--good)';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const f2=v=>LTWD.fmt(v,2),f3=v=>LTWD.fmt(v,3),pc=v=>LTWD.fmt(100*v,1)+'%';
const W=el=>Math.max(260,Math.floor(el.clientWidth||340));
const LC=(el,o)=>{LTWD.draw(el,'lossCurves',o);if(o.title)el.insertAdjacentHTML('afterbegin','<div style="font-size:12.5px;font-weight:600;margin:2px 0 4px">'+esc(o.title)+'</div>')};
const sub=(el,ids)=>{el.innerHTML=ids.map(i=>'<div id="'+i+'"></div>').join('');return ids.map($)};
const SVG=(w,h,b,label)=>'<svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+'" style="display:block;max-width:100%">'+b+'</svg>';
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};

// horizontal bars: items [{label, v, color, txt, faint}], o {max, min, title, short, ref:{v,label}}
function bars(el,items,o){const w=W(el),narrow=w<460,lw=narrow?Math.min(140,w*0.4):176,rw=52,top=o.title?24:6,rh=narrow?26:28;
  const pw=w-lw-rw-6,mn=o.min||0,max=o.max||Math.max(...items.map(i=>i.v)),X=v=>lw+pw*(v-mn)/(max-mn);let b='';
  if(o.title)b+=T(0,15,(narrow&&o.short)?o.short:o.title,{fs:12.5,w:600});
  items.forEach((it,i)=>{const y=top+i*rh;b+=T(lw-8,y+rh/2+4,it.label,{a:'end',fs:12,fill:it.faint?MUTE:'var(--ink)'});
    b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+Math.max(1,X(it.v)-lw).toFixed(1)+'" height="'+(rh-10)+'" rx="3" fill="'+(it.color||ACC)+'" opacity="'+(it.faint?0.35:0.9)+'"/>';
    b+=T(Math.max(lw,X(it.v))+5,y+rh/2+4,it.txt||f3(it.v),{fs:12,fill:it.faint?MUTE:'var(--ink)'})});
  const H=top+items.length*rh+(o.ref?18:6);
  if(o.ref){const x=X(o.ref.v);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-2)+'" y2="'+(H-14)+'" stroke="'+MUTE+'" stroke-dasharray="4 3"/>'+T(Math.min(x,w-4),H-2,o.ref.label,{a:x>w-120?'end':'middle',fs:11,fill:MUTE})}
  el.innerHTML=SVG(w,H,b,o.title||'bars')}
const lbl=(t,top)=>'<div style="font-size:12.5px;font-weight:600;margin:'+(top||0)+'px 0 4px">'+esc(t)+'</div>';

// ---- opening: the worked pair (chosen, rejected)
function card(el,P,side,head){const t=P[side],n=P[side+'_tokens'],r=P[side+'_repeats'];
  el.innerHTML=lbl(head)+'<div></div>';
  LTWD.draw(el.lastChild,'sampleCard',{model:'robin-sft',prompt:'Words: '+P.words.join(', '),words:P.words,text:t,maxChars:800,note:n+' tokens; '+r+' repeated 3-gram'+(r===1?'':'s')})}
function f0(){const el=$('pt-f0');if(!el)return;const P=D.pair_stats.worked_pair;const [a,b]=sub(el,['pt-f0a','pt-f0b']);b.style.marginTop='10px';
  card(a,P,'chosen','Chosen (uses all three words)');card(b,P,'rejected','Rejected (misses "burn")')}

// ---- section 1: the pair file as a grid of (chosen words, rejected words); the repeats pair
function f1(){const el=$('pt-f1');if(!el)return;const S=D.pair_stats.words_used_chosen_rejected,w=W(el),narrow=w<460;
  const L=narrow?70:96,Tp=22,cs=Math.min(narrow?62:78,(w-L-10)/4),H=Tp+cs*4+24;let b='';
  b+=T(L+cs*2,Tp-8,narrow?'rejected uses (words)':'rejected answer uses (words)',{a:'middle',fs:11.5,fill:MUTE});
  b+=T(L-10,Tp-8,'chosen',{a:'end',fs:11.5,fill:MUTE});
  for(let c=0;c<4;c++)b+=T(L+cs*c+cs/2,Tp+cs*4+16,String(c),{a:'middle',fs:12,fill:MUTE});
  let mx=0;for(const k in S)mx=Math.max(mx,S[k]);
  for(let r=0;r<4;r++){const y=Tp+(3-r)*cs;b+=T(L-10,y+cs/2+4,String(r),{a:'end',fs:12,fill:MUTE});
    for(let c=0;c<4;c++){const x=L+c*cs,v=S[r+'-'+c];if(v===undefined){b+='<rect x="'+(x+2)+'" y="'+(y+2)+'" width="'+(cs-4)+'" height="'+(cs-4)+'" rx="5" fill="none" stroke="var(--line)" stroke-dasharray="3 3"/>';continue}
      const col=r===c?C1:(r===3?GOOD:C5),op=0.18+0.72*Math.sqrt(v/mx);
      b+='<rect x="'+(x+2)+'" y="'+(y+2)+'" width="'+(cs-4)+'" height="'+(cs-4)+'" rx="5" fill="'+col+'" fill-opacity="'+op.toFixed(2)+'"/>'+T(x+cs/2,y+cs/2+4,v.toLocaleString('en'),{a:'middle',fs:narrow?11:12.5,w:600})}}
  el.innerHTML=lbl('The 12,680 pairs by how many required words each answer uses')+SVG(w,H,b,'Heatmap of the pairs by words used');
  const e2=$('pt-f1b');if(!e2)return;const P=D.pair_stats.repeats_pair;const [a,c]=sub(e2,['pt-f1ba','pt-f1bb']);c.style.marginTop='8px';
  card(a,P,'chosen','Decided by the repeats: chosen (fewer repeated 3-grams)');card(c,P,'rejected','Rejected (one repeated 3-gram)')}

// ---- section 2: the reward model's scores on four answers; best of 4
function f2fig(){const el=$('pt-f2');if(!el||!D.rm)return;const [a,b]=sub(el,['pt-f2a','pt-f2b']);const X=D.rm.example;
  const it=X.scores.map((s,i)=>({label:'answer '+(i+1)+(X.all_three[i]?' (all three)':''),v:s,txt:f3(s),color:X.all_three[i]?GOOD:MUTE}));
  bars(a,it,{title:'Reward-model scores, "Words: '+X.words.join(', ')+'"',short:'Scores for four answers',min:-0.8,max:0.8});
  b.style.marginTop='12px';const B=D.rm.best_of_4;
  bars(b,[{label:'random pick',v:B.random_pick_all_three,color:MUTE},{label:'reward model\'s pick',v:B.rm_pick_all_three,color:ACC},{label:'perfect pick',v:B.oracle_all_three,color:GOOD,faint:true}],
    {title:'Best of 4: share of kept answers using all three',short:'Best of 4: all three',max:1})}

// ---- section 3: the run, and what it bought
const smooth=(rows,k,col)=>{const out=[];for(let i=0;i+k<=rows.length;i+=k){let s=0;for(let j=i;j<i+k;j++)s+=rows[j][col];out.push([rows[i+k-1][0],s/k])}return out};
function f3fig(){const el=$('pt-f3');if(!el)return;const [a,b]=sub(el,['pt-f3a','pt-f3b']);const t=D.train.repro;
  LC(a,{height:220,runs:[{name:'training batches',points:smooth(t.rows,3,1),color:GOOD},{name:'held-out pairs',points:t.heldout.filter(h=>h[0]>0).map(h=>[h[0],h[3]]),color:ACC,dots:true}],
    hlines:[{y:0.5,label:'coin flip'}],yRange:[0.4,0.75],xLabel:'DPO step (32 pairs each)',yLabel:'chosen ranked higher',xFmt:v=>String(v),yFmt:v=>v.toFixed(2),title:'The run: share of pairs where the chosen answer leads'});
  b.style.marginTop='12px';
  bars(b,[{label:'robin-sft',v:E['robin-sft'].all_three,color:MUTE},{label:'robin-dpo',v:E['robin-dpo'].all_three,color:ACC},{label:'robin-dpo win rate',v:E['robin-dpo'].win,txt:pc(E['robin-dpo'].win),color:C4}],
    {title:'What it bought, on 800 held-out answers',short:'What it bought',max:1})}

// ---- section 4: the beta sweep
const BETAS=[['beta0.01',0.01],['beta0.03',0.03],['robin-dpo',0.1],['beta0.3',0.3],['beta1',1]];
function f4(){const el=$('pt-f4');if(!el)return;const [a,b]=sub(el,['pt-f4a','pt-f4b']);const pts=k=>BETAS.filter(x=>E[x[0]]).map(([n,bv])=>[bv,E[n][k]]);
  const xf=v=>v>=0.1?String(v):v.toFixed(2);
  LC(a,{height:210,legend:false,logX:true,runs:[{name:'all three',points:pts('all_three'),color:ACC},{name:'',points:pts('all_three'),color:ACC,dots:true}],
    hlines:[{y:E['robin-sft'].all_three,label:'robin-sft '+f3(E['robin-sft'].all_three)},{y:0.95,label:'human stories 0.950',color:GOOD}],yRange:[0.3,1],xLabel:'β (log scale)',yLabel:'all three',xFmt:xf,yFmt:v=>v.toFixed(1),title:'Smaller β: more answers use all three words'});
  b.style.marginTop='12px';
  LC(b,{height:200,legend:false,logX:true,logY:true,runs:[{name:'KL',points:pts('kl'),color:C2},{name:'',points:pts('kl'),color:C2,dots:true}],
    yRange:[0.3,40],xLabel:'β (log scale)',yLabel:'KL, nats per answer',xFmt:xf,yFmt:v=>String(v),title:'... because robin moves further from robin-sft'})}

// ---- section 5: likelihood displacement on the held-out pairs
function f5(){const el=$('pt-f5');if(!el)return;const r=D.train.repro,e=D.train.ep4;
  const P=(t,c)=>t.heldout.map(h=>[h[0],h[c]]);
  LC(el,{height:300,runs:[{name:'chosen, 1 pass',points:P(r,1),color:GOOD},{name:'rejected, 1 pass',points:P(r,2),color:BAD},
    {name:'chosen, 4 passes',points:P(e,1),color:GOOD,dash:'6 4'},{name:'rejected, 4 passes',points:P(e,2),color:BAD,dash:'6 4'}],
    hlines:[{y:0,label:'as likely as under robin-sft'}],yRange:[-32,2],xLabel:'DPO step',yLabel:'log-ratio to robin-sft (nats)',xFmt:v=>String(v),yFmt:v=>String(Math.round(v)),title:'Held-out pairs: both answers fall'})}

// ---- section 6: four losses
function f6(){const el=$('pt-f6');if(!el)return;const [a,b]=sub(el,['pt-f6a','pt-f6b']);
  const R=[['ipo','IPO, τ 0.1',C4],['robin-dpo','DPO, β 0.1',ACC],['noref','DPO, no reference',C5],['simpo','SimPO',C2]].filter(x=>E[x[0]]);
  bars(a,R.map(([k,l,c])=>({label:l,v:E[k].all_three,color:c})),{title:'All three, 800 held-out answers',short:'All three',max:1,ref:{v:0.95,label:'human stories'}});
  b.style.marginTop='12px';
  bars(b,R.map(([k,l,c])=>({label:l,v:E[k].kl,txt:LTWD.fmt(E[k].kl,E[k].kl<10?2:1),color:c})),{title:'KL from robin-sft, nats per answer',short:'KL, nats per answer'})}

// ---- section 7: online rounds
function f7(){const el=$('pt-f7');if(!el)return;const [a,b,c]=sub(el,['pt-f7a','pt-f7b','pt-f7c']);const rs=(D.train.online3||{}).rounds||[];
  const pr=k=>rs.map(r=>[r.round,typeof k==='function'?k(r):r[k]]);
  LC(a,{height:220,runs:[{name:'chosen: all three',points:pr('chosen_all_three'),color:GOOD},{name:'rejected: all three',points:pr('rejected_all_three'),color:BAD},
    {name:'decided by repeats',points:pr(r=>r.decided_by.repeats/(r.decided_by.words+r.decided_by.repeats)),color:C1,dash:'6 4'}],
    yRange:[0,1],xRange:[1,3],xLabel:'round of the 3-round run',yLabel:'share',xFmt:v=>Number.isInteger(v)?String(v):'',yFmt:v=>v.toFixed(1),title:'The fresh pairs, round by round'});
  const R=[['robin-dpo','offline (robin-dpo)',ACC],['online3','online, 3 rounds',C3],['online6','online, 6 rounds',C6||C3]].filter(x=>E[x[0]]);
  b.style.marginTop='12px';c.style.marginTop='8px';
  bars(b,R.map(([k,l,col])=>({label:l,v:E[k].all_three,color:col})),{title:'All three',max:1});
  bars(c,R.map(([k,l,col])=>({label:l,v:E[k].repeats,txt:f2(E[k].repeats),color:col})),{title:'Repeated 3-grams per answer (fewer is better)',short:'Repeats per answer',min:0,max:6})}

function fsum(){const el=$('pt-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'pref'})}
function draw(){[f0,f1,f2fig,f3fig,f4,f5,f6,f7,fsum].forEach(f=>{try{f()}catch(e){if(window.console)console.error(e)}})}
RD.onRender(draw);RD.onResize(draw);if(document.readyState!=='loading')draw();else document.addEventListener('DOMContentLoaded',draw);
})();
