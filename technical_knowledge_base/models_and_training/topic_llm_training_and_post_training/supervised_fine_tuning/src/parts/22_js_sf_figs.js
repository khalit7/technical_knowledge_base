// ---- Reading tab figures of lesson 8 (prefix sf). Data: window.SFD (22_js_sf_0data.js, written by src/make_data.py).
// The shared world figures (LTWD.lossCurves, tokenStrip, sampleCard, pipeline) come from ../../src/world/world_draw.js.
(function(){
'use strict';
const D=window.SFD;if(!D||!window.RD||!window.LTWD)return;
const $=id=>document.getElementById(id);
const R=D.runs,ACC='var(--acc)',MUTE='var(--mute)',C1='var(--c1)',C2='var(--c2)',C3='var(--c3)',C4='var(--c4)',C5='var(--c5)',BAD='var(--bad)',GOOD='var(--good)';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const f2=v=>LTWD.fmt(v,2),f3=v=>LTWD.fmt(v,3);
const W=el=>Math.max(260,Math.floor(el.clientWidth||340));
const LC=(el,o)=>{LTWD.draw(el,'lossCurves',o);if(o.title)el.insertAdjacentHTML('afterbegin','<div style="font-size:12.5px;font-weight:600;margin:2px 0 4px">'+esc(o.title)+'</div>')};
const sub=(el,ids)=>{el.innerHTML=ids.map(i=>'<div id="'+i+'"></div>').join('');return ids.map($)};
const SVG=(w,h,b,label)=>'<svg width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+'" style="display:block;max-width:100%">'+b+'</svg>';
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};

// horizontal bars: items [{label, v, color, txt, faint}], o {max, title, ref:{v,label}}
function bars(el,items,o){const w=W(el),narrow=w<460,lw=narrow?Math.min(132,w*0.38):170,rw=48,top=o.title?24:6,rh=narrow?26:28;
  const pw=w-lw-rw-6,max=o.max||Math.max(...items.map(i=>i.v)),X=v=>lw+pw*v/max;let b='';
  if(o.title)b+=T(0,15,(narrow&&o.short)?o.short:o.title,{fs:12.5,w:600});
  items.forEach((it,i)=>{const y=top+i*rh;b+=T(lw-8,y+rh/2+4,it.label,{a:'end',fs:12,fill:it.faint?MUTE:'var(--ink)'});
    b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+Math.max(1,X(it.v)-lw).toFixed(1)+'" height="'+(rh-10)+'" rx="3" fill="'+(it.color||ACC)+'" opacity="'+(it.faint?0.35:0.9)+'"/>';
    b+=T(X(it.v)+5,y+rh/2+4,it.txt||f3(it.v),{fs:12,fill:it.faint?MUTE:'var(--ink)'})});
  const H=top+items.length*rh+(o.ref?18:6);
  if(o.ref){const x=X(o.ref.v);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-2)+'" y2="'+(H-14)+'" stroke="'+MUTE+'" stroke-dasharray="4 3"/>'+T(Math.min(x,w-4),H-2,o.ref.label,{a:x>w-120?'end':'middle',fs:11,fill:MUTE})}
  el.innerHTML=SVG(w,H,b,o.title||'bars')}

// ---- opening: robin-base and robin-sft answer the same request
function f0(){const el=$('sf-f0');if(!el)return;const [a,b]=sub(el,['sf-f0a','sf-f0b']);const w=['dog','ball','happy'];
  LTWD.draw(a,'sampleCard',{model:'robin-base',prompt:'Words: dog, ball, happy',words:w,text:D.samples['robin-base'],seed:0,maxChars:700});
  b.style.marginTop='10px';
  LTWD.draw(b,'sampleCard',{model:'robin-sft',prompt:'Words: dog, ball, happy',words:w,text:D.samples['robin-sft'],seed:0,maxChars:700})}

// ---- section 1: the SFT run's training loss, and how far each kind of weight moved
function f1(){const el=$('sf-f1');if(!el)return;const [a,b]=sub(el,['sf-f1a','sf-f1b']);
  LC(a,{height:230,runs:[{name:'robin-sft, training loss on the answers',points:D.curve,color:ACC}],
    hlines:[{y:R['robin-sft'].answer_loss,label:'held-out answers after SFT, '+f3(R['robin-sft'].answer_loss)}],
    yRange:[0.8,1.4],xLabel:'SFT step (32 examples each)',yLabel:'answer loss (nats)',xFmt:v=>String(v),yFmt:v=>v.toFixed(1),title:'The SFT run: 828 steps, 12 seconds'});
  if(!D.tokens)return;const wc=D.tokens.weights['robin-sft'];b.style.marginTop='12px';
  const it=[[W(b)<460?'token rows':'token table (ordinary rows)','token table'],['positions','positions'],['attention','attention'],['MLP','MLP'],['layer norms','norms'],['all weights','all weights']]
    .filter(k=>wc[k[1]]!==undefined).map(([l,k])=>({label:l,v:100*wc[k],txt:LTWD.fmt(100*wc[k],1)+'%',color:k==='all weights'?ACC:C3}));
  bars(b,it,{title:'How far SFT moved each kind of weight',short:'How far each kind of weight moved'})}

// ---- section 2: the template's tokens; the three chat rows before and after
function f2fig(){const el=$('sf-f2');if(!el||!D.example)return;const [a,b]=sub(el,['sf-f2a','sf-f2b']);const E=D.example;
  const toks=E.tokens.slice(0,E.prompt_tokens+6).concat([{t:'…',id:-1}],E.tokens.slice(-4));
  a.innerHTML=LTWD.tokenStrip({tokens:toks.map(t=>t.id<0?{t:'…',id:''}:t)});
  if(!D.end_probs)return;b.style.marginTop='12px';const EP=D.end_probs;
  const sp=[['<|end|>',ACC],['<|endoftext|>',C3],['<|user|>',MUTE],['<|assistant|>',MUTE]];
  const w=W(b),narrow=w<470,lw=narrow?96:112,rw=narrow?54:62,pw=w-lw-rw-6,lo=-9,X=v=>lw+pw*(Math.log10(Math.max(v,1e-9))-lo)/(-lo);
  let s='',y=8;const rh=narrow?20:22;
  [['robin-base','before SFT'],['robin-sft','after SFT']].forEach(([m,t])=>{s+=T(0,y+12,m+', '+t,{fs:12.5,w:600});y+=20;
    sp.forEach(([k,col])=>{const v=EP[m][k];s+=T(lw-6,y+rh/2+4,k,{a:'end',fs:11.5,fill:'var(--ink)'});
      s+='<rect x="'+lw+'" y="'+(y+3)+'" width="'+Math.max(1,X(v)-lw).toFixed(1)+'" height="'+(rh-6)+'" rx="3" fill="'+col+'" opacity="0.9"/>';
      s+=T(X(v)+4,y+rh/2+4,v>=0.01?v.toFixed(2):v.toExponential(1).replace(/e-(\d+)/,(m,d)=>' × 10⁻'+d.replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c])),{fs:11,fill:'var(--ink)'});y+=rh});y+=8});
  for(let e=lo;e<=0;e+=3){const x=X(Math.pow(10,e));s+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="26" y2="'+(y-6)+'" stroke="var(--line)" stroke-dasharray="2 3"/>'+T(x,y+8,e===0?'1':'10'+String(e).replace('-','⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]),{a:'middle',fs:10.5,fill:MUTE})}
  b.innerHTML='<div class="rd-ph" style="font-size:13px">Where a held-out story ends: probability of each special token next (log scale)</div>'+SVG(w,y+14,s,'probability of each special token where a held-out story ends, before and after SFT')}

// ---- section 3: the mask over the example; what grading the prompt costs
function f3fig(){const el=$('sf-f3');if(!el||!D.example)return;const [a,b,c]=sub(el,['sf-f3a','sf-f3b','sf-f3c']);const E=D.example;
  const n=E.prompt_tokens+26,hl=[];for(let i=0;i<E.tokens.length;i++)if(E.graded[i])hl.push(i);
  a.innerHTML=LTWD.tokenStrip({tokens:E.tokens,hl,max:n});
  if(!D.tokens)return;const P=D.tokens.prompt_loss['robin-base'];b.style.marginTop='12px';
  bars(b,[{label:'share of the tokens',v:100*P.prompt_share_of_tokens,txt:LTWD.fmt(100*P.prompt_share_of_tokens,1)+'%',color:C3},
          {label:'share of the loss',v:100*P.prompt_share_of_loss_sum,txt:LTWD.fmt(100*P.prompt_share_of_loss_sum,1)+'%',color:BAD}],
       {max:Math.max(30,100*P.prompt_share_of_loss_sum*1.15),title:'The prompt, in robin-base at the first step of a run without the mask',short:'The prompt\'s share, robin-base, held-out'});
  c.style.marginTop='10px';const it=[];
  [['masked (answer only)',['robin-sft','seed1','seed2'],ACC],['no mask (every token)',['nomask','nomask_s1','nomask_s2'],BAD]].forEach(([l,ks,col])=>{
    const v=ks.filter(k=>R[k]).map(k=>R[k].all_three);if(!v.length)return;const m=v.reduce((x,y)=>x+y,0)/v.length;
    it.push({label:l,v:m,txt:f3(m)+(v.length>1?' (mean of '+v.length+')':''),color:col})});
  bars(c,it,{max:0.5,title:'All three on the held-out prompts'})}

// ---- section 4: how many distinct demonstrations; and wrong ones
function f4(){const el=$('sf-f4');if(!el)return;const [a,b]=sub(el,['sf-f4a','sf-f4b']);
  const pts=[['n300',300],['n1000',1000],['n3000',3000],['robin-sft',13259]].filter(k=>R[k[0]]);
  LC(a,{height:230,runs:[{name:'all three',points:pts.map(([k,n])=>[n,R[k].all_three]),color:ACC},{name:'all three',points:pts.map(([k,n])=>[n,R[k].all_three]),color:ACC,dots:true}],
    legend:false,logX:true,yRange:[0,0.5],xLabel:'distinct examples (log scale), always 828 steps of 32',yLabel:'all three',xFmt:v=>LTWD.big(v),yFmt:v=>v.toFixed(1),title:'More distinct demonstrations, same compute'});
  b.style.marginTop='12px';const it=[];
  if(R.noisy50)it.push({label:'13,259, half wrong',v:R.noisy50.all_three,color:BAD});
  if(R.clean6630)it.push({label:'the clean 6,630',v:R.clean6630.all_three,color:GOOD});
  it.push({label:'all 13,259 clean',v:R['robin-sft'].all_three,color:ACC});
  bars(b,it,{max:0.5,title:'Wrong demonstrations: all three, 828 steps each'})}

// ---- section 5: the learning-rate sweep
function f5(){const el=$('sf-f5');if(!el)return;const [a,b]=sub(el,['sf-f5a','sf-f5b']);
  const pts=[['lr3e-5',3e-5],['lr1e-4',1e-4],['robin-sft',3e-4],['lr1e-3',1e-3]].filter(k=>R[k[0]]);
  const run=(f,col,nm)=>[{name:nm,points:pts.map(([k,x])=>[x,f(R[k])]),color:col},{name:nm,points:pts.map(([k,x])=>[x,f(R[k])]),color:col,dots:true}];
  LC(a,{height:210,legend:false,runs:run(r=>r.all_three,ACC,'all three'),logX:true,yRange:[0,0.5],xLabel:'peak learning rate (log scale)',yLabel:'all three',xFmt:v=>String(v),yFmt:v=>v.toFixed(1),title:'All three against the peak learning rate',vlines:[{x:3e-4,label:'robin-sft'}]});
  b.style.marginTop='10px';
  LC(b,{height:210,legend:false,runs:run(r=>r.heldout_loss,C5,'plain stories').concat(run(r=>r.answer_loss,C3,'held-out answers')),logX:true,yRange:[1,2.2],xLabel:'peak learning rate (log scale)',yLabel:'loss (nats)',xFmt:v=>String(v),yFmt:v=>v.toFixed(1),
    title:'Held-out losses: plain stories (top) and answers (bottom)',hlines:[{y:R['robin-base'].heldout_loss,label:'robin-base on plain stories, '+f3(R['robin-base'].heldout_loss)}]})}

// ---- section 6: epochs against forgetting
function f6(){const el=$('sf-f6');if(!el)return;const [a,b]=sub(el,['sf-f6a','sf-f6b']);
  const pts=[['ep1',1],['robin-sft',2],['ep4',4],['ep8',8],['ep16',16]].filter(k=>R[k[0]]);
  const run=(f,col,nm)=>[{name:nm,points:pts.map(([k,x])=>[x,f(R[k])]),color:col},{name:nm,points:pts.map(([k,x])=>[x,f(R[k])]),color:col,dots:true}];
  LC(a,{height:210,legend:false,runs:run(r=>r.all_three,ACC,'all three').concat(run(r=>r.word_use,C4,'word use')),logX:true,yRange:[0,1],xLabel:'epochs (log scale)',yLabel:'rate',xFmt:v=>String(v),yFmt:v=>v.toFixed(1),title:'The job: word use (top) and all three (bottom)'});
  b.style.marginTop='10px';const rp=R.replay8;
  LC(b,{height:230,legend:false,runs:run(r=>r.heldout_loss,C5,'plain stories').concat(run(r=>r.answer_loss,C3,'held-out answers')).concat(D.plain_norm?run(r=>null,C4,'x').map(s=>({...s,name:'story words',points:pts.filter(([k])=>D.plain_norm[k]!==undefined).map(([k,x])=>[x,D.plain_norm[k]])})):[]).concat(rp?[{name:'replay',points:[[2,rp.heldout_loss]],color:GOOD,dots:true}]:[]),
    logX:true,yRange:[1,4.8],xLabel:'epochs (log scale)',yLabel:'loss (nats)',xFmt:v=>String(v),yFmt:v=>v.toFixed(1),title:'The cost: loss on plain stories and on held-out answers',
    hlines:[{y:R['robin-base'].heldout_loss,label:'robin-base, plain stories'}]})}

// ---- section 7: rejection-sampling fine-tuning
function f7(){const el=$('sf-f7');if(!el||!R.rft)return;
  bars(el,[{label:'robin-base',v:R['robin-base'].all_three,color:MUTE},{label:'robin-sft',v:R['robin-sft'].all_three,color:ACC},
    {label:'RFT from robin-sft',v:R.rft.all_three,color:GOOD},...(R.rft_control?[{label:'control: random',v:R.rft_control.all_three,color:C4}]:[]),...(R.rft_sameprompts?[{label:'control: same prompts',v:R.rft_sameprompts.all_three,color:C4}]:[]),{label:'robin-dpo (lesson 10)',v:0.8175,color:MUTE,faint:true},{label:'robin-grpo (lesson 11)',v:0.9563,color:MUTE,faint:true}],
    {max:1,title:'All three on the held-out prompts',ref:{v:0.9498,label:'gold stories 0.950'}})}

function fsum(){const el=$('sf-pipe');if(el)LTWD.draw(el,'pipeline',{hl:'sft'})}

const all=[f0,f1,f2fig,f3fig,f4,f5,f6,f7,fsum];
const draw=()=>all.forEach(f=>{try{f()}catch(e){if(window.__jsErr)window.__jsErr(e)}});
RD.onRender(draw);RD.onResize(draw);if(document.readyState!=='loading')draw();else document.addEventListener('DOMContentLoaded',draw);
})();
