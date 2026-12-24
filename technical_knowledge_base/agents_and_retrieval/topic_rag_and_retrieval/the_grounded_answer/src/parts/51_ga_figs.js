// ---- the lesson's figures. Numbers: GAD (50_ga_data.js, written by build_data.py from runs/out.json and runs/3_judge.json) ----
(function(){
const $=id=>document.getElementById(id);if(!$('ga-f0')||!window.GAD)return;
const D=GAD,draws=[],C={ok:'var(--good)',no:'var(--bad)',un:'var(--mute)',ev:'var(--c1)'};
const mk={y:'<span class="m y">✓</span>',x:'<span class="m x">✗</span>',q:'<span class="m q">?</span>'};
const st=(m,t,s)=>'<div class="ga-st">'+mk[m]+'<div>'+t+(s?'<small>'+s+'</small>':'')+'</div></div>';
const leg=a=>'<div class="ga-leg">'+a.map(([c,t])=>'<span><i style="background:'+c+'"></i>'+t+'</span>').join('')+'</div>';
// one bar row; parts: [[value, colour]], of: full width
const bar=(l,parts,of,v,lw)=>'<div class="ga-b" style="--lw:'+(lw||84)+'px"><span>'+l+'</span><span class="bar">'+parts.map(([x,c])=>'<i style="width:'+100*x/of+'%;background:'+c+'"></i>').join('')+'</span><span class="v">'+v+'</span></div>';
$('ga-f0').innerHTML=st('y','<b>In the library?</b> Yes','the study "Self-harm in prisons in England and Wales"')+st('y','<b>Found?</b> Yes, at place 1','merged list, 5,183 abstracts')+st('y','<b>In the prompt?</b> Yes, as passage 1 of 3','')+st('x','<b>Read rightly?</b> No','the study says "contradicted", wren says "supported"');
$('ga-f1').innerHTML=st('y','<b>Does the pointer lead anywhere?</b> Passage 1 exists, and the quote stands in it','checked by: a program')+st('x','<b>Does the passage say it?</b> No. The quote says female over male, the claim says male over female','checked by: a person, or a model that a person has checked')+st('q','<b>Was it used?</b> The answer does not show it','checked by: taking the passage away and asking again');
// section 2: the form fills
RD.anim({card:'ga-fm',ctl:'ga-fmk',n:4,ms:5200,list:'sx-gafm',label:'The answer, line by line',draw:i=>{$('ga-fmf').innerHTML='<p class="ga-h">Claim: <span style="font-weight:400">"The risk of <b>male</b> prisoners harming themselves is ten times that of <b>female</b> prisoners."</span></p>'+
  D.form.map(([k,t],j)=>'<div class="ga-fl'+(j===i?' now':j>i?' off':'')+'"><span class="k">'+k+'</span><span class="'+(j>i?'hid':'')+'">'+t+'</span></div>').join('')}});
// section 3: number of passages
(function(){let set='188';const K=[1,3,5,10],draw=()=>{const a=set==='188',of=a?188:112;$('ga-f3').innerHTML=a?leg([[C.ev,'evidence is in the prompt'],[C.ok,'wren is right']])+K.map(k=>'<p class="ga-h">'+k+(k>1?' passages':' passage')+'</p>'+bar('evidence',[[D.depth.ev[k],C.ev]],of,D.depth.ev[k])+bar('right',[[D.depth.right[k],C.ok]],of,D.depth.right[k])).join(''):leg([[C.un,'"Unable", which is right here'],[C.no,'a verdict that nothing backs']])+K.map(k=>'<p class="ga-h">'+k+(k>1?' passages':' passage')+'</p>'+bar('answers',[[D.depth.unable[k],C.un],[112-D.depth.unable[k]-D.depth.neither[k],C.no]],of,D.depth.unable[k])).join('')};
  RD.seg($('ga-ks'),m=>{set=m;draw()});draw()})();
// section 4: where the right one stands
(function(){const P=['first','middle','last'],show=k=>{$('ga-f4').innerHTML=leg([[C.ok,'verdict right'],[C.ev,'right abstract named']])+P.map(p=>{const [r,n]=D.order[k+' '+p];return '<p class="ga-h">right one '+(p==='middle'?'in the middle':p)+'</p>'+bar('verdict',[[r,C.ok]],188,r)+bar('named',[[n,C.ev]],188,n)}).join('')};RD.seg($('ga-os'),show);show('10')})();
// section 5: three rules and the price of a wrong verdict
(function(){const R=D.rule,names=[['must','must decide'],['new','may decline'],['strict','strict']];
  $('ga-f5').innerHTML=leg([[C.ok,'right verdict'],[C.no,'wrong verdict'],['var(--dim)','"Unable", or neither']])+names.map(([k,n])=>bar(n,[[R[k].right,C.ok],[R[k].wrong,C.no],[300-R[k].right-R[k].wrong,'var(--dim)']],300,'',92)).join('');
  const s=$('ga-pr'),show=()=>{const p=+s.value,v=names.map(([k])=>R[k].right-p*R[k].wrong),m=Math.max(...v);$('ga-prv').textContent=p.toFixed(2);
    $('ga-f5b').innerHTML=names.map(([k,n],i)=>{const x=Math.round(v[i]);return bar(n,[[Math.max(0,v[i]),m-v[i]<1e-9?C.ok:'var(--c1)']],160,(x<0?'−':'')+Math.abs(x),92)}).join('')+'<p class="ga-cap" aria-live="polite">Best at this price: <b>'+names[v.indexOf(m)][1]+'</b>.</p>'};s.oninput=show;show()})();
// section 6: ALCE's count on one answer
(function(){const E=D.alce;if(!E)return;RD.anim({card:'ga-al',ctl:'ga-alk',n:E.steps.length,ms:5600,list:'sx-gaal',label:'Counting, step by step',draw:i=>{const z=E.steps[i];
  $('ga-alf').innerHTML=E.sentences.map((t,j)=>'<div class="ga-sen'+(z.now===j?' now':'')+'">'+t+'<span class="r">'+(z.marks[j]||'&nbsp;')+'</span></div>').join('')+'<div class="ga-two"><div><div class="k">citation recall</div><div class="v">'+(z.recall||'&nbsp;')+'</div></div><div><div class="k">citation precision</div><div class="v">'+(z.precision||'&nbsp;')+'</div></div></div>'}})})();
// section 7: which of two notes
(function(){const g=(l,h)=>{const c={'the newer':'var(--c1)','the older':'var(--c5)','both':C.ok};let s='';for(const [k,n] of h)s+=('<i style="background:'+c[k]+'"></i>').repeat(n);return '<p class="ga-h">'+l+': '+h.filter(x=>x[1]).map(([k,n])=>k+' '+n).join(', ')+'</p><div class="ga-g" role="img" aria-label="'+h.map(x=>x.join(' ')).join(', ')+'">'+s+'</div>'};
  const show=m=>{$('ga-f7').innerHTML=leg([['var(--c5)','older value'],['var(--c1)','newer value'],[C.ok,'both']])+g('Older note first',D.notes[m+', older first'])+g('Newer note first',D.notes[m+', newer first'])};RD.seg($('ga-dss'),show);show('plain')})();
// section 8: the chain
(function(){const col=['var(--mute)','var(--c4)','var(--c5)','var(--bad)','var(--c1)','var(--good)'],show=k=>{const n=D.chain[k];let s='';n.forEach((x,i)=>{s+=('<i style="background:'+col[i]+'"></i>').repeat(x)});
  $('ga-f8').innerHTML='<div class="ga-w" role="img" aria-label="188 claims: '+n.map((x,i)=>x+' '+D.stages[i]).join(', ')+'">'+s+'</div><div class="tw"><table class="ga-t kv" style="width:100%"><tbody>'+n.map((x,i)=>'<tr><td><i style="display:inline-block;width:11px;height:11px;border-radius:3px;background:'+col[i]+';margin-right:7px"></i>'+D.stages[i]+'</td><td class="n"><b>'+x+'</b></td></tr>').join('')+'</tbody></table></div>'};RD.seg($('ga-chs'),show);show('3')})();
})();
