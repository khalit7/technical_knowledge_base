// ---- Advanced A1: which tokens of a real Tulu 3 conversation carry the loss, under four rules (ported from the Alignment page's 23_js_mask.js)
(function(){
'use strict';
const $=id=>document.getElementById(id);const T=window.SFA;if(!T||!$('sf-mk'))return;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// template markers: the first 5 tokens of a system or user turn (<, |, role, |, >\n), every header token, the separator newline
const marker=[];let segStart=-1,prevRole='';
T.forEach((t,i)=>{const r=t[1];if(r!==prevRole){segStart=i;prevRole=r}marker.push(r==='header'||r==='sep'||((r==='system'||r==='user')&&i-segStart<5))});
let lastA=-1;T.forEach((t,i)=>{if(t[1]==='assistant'&&(i===0||T[i-1][1]!=='assistant'))lastA=i});
const RULES={
  all:{f:(t,i)=>i>0,cap:'Every token: the pretraining loss applied to the transcript. The model also learns to write the user\'s questions and the template\'s markers. Only the first token is never predicted, since nothing comes before it.'},
  asst:{f:t=>t[2]===1,cap:'Assistant turns only, the usual SFT rule (Tulu 3\'s open-instruct, Llama 3). Both answers are graded, each ending with the end-of-text token, so the model learns when to stop; the assistant header is read but not graded.'},
  last:{f:(t,i)=>t[2]===1&&i>=lastA,cap:'Last answer only: what TRL does for a prompt-completion dataset, where everything before the final answer is the prompt. The first answer is read but never graded.'},
  im:{f:(t,i)=>i>0&&!marker[i],cap:'Instruction modelling (Shi et al. 2024): instructions and answers graded alike, template tokens excluded.'}};
let mode='asst';
const show=s=>s.replace(/Ġ/g,'·').replace(/Ċ/g,'⏎').replace(/ÃĹ/g,'×');
const stat=(k,v,d)=>'<div class="stat"><div class="k">'+k+'</div><div class="v">'+v+'</div><div class="d">'+d+'</div></div>';
function draw(){const R=RULES[mode];let n=0,tm=0,h='';
  T.forEach((t,i)=>{const L=R.f(t,i);if(L){n++;if(marker[i])tm++}
    if(i>0&&t[1]!==T[i-1][1]&&t[1]!=='assistant'&&t[1]!=='sep')h+='<span class="br"></span>';
    h+='<span class="tk'+(L?' L':'')+(marker[i]?' M':'')+'" title="'+esc(t[1])+(L?', graded':', not graded')+'">'+esc(show(t[0]))+'</span>'});
  $('sf-mkT').innerHTML=h;const asst=T.filter(t=>t[2]===1).length;
  $('sf-mkN').innerHTML=stat('Tokens in the sequence',T.length,'with the tokenizer\'s first token')+stat('Tokens graded',n,Math.round(100*n/T.length)+'% of the sequence')+
    stat('Template markers graded',tm,'of '+marker.filter(Boolean).length+' marker tokens')+stat('Answer tokens graded',T.filter((t,i)=>t[2]===1&&R.f(t,i)).length+' of '+asst,'the two answers and their end-of-text');
  $('sf-mkC').textContent=RULES[mode].cap;
  $('sf-mkM').querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.m===mode))}
$('sf-mkM').addEventListener('click',e=>{const b=e.target.closest('button[data-m]');if(!b)return;mode=b.dataset.m;draw()});
draw();
})();
