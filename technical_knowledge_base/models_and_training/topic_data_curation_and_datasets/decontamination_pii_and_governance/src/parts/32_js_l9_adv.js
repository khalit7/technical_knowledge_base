// ---- Lesson 9's Advanced sections A1 to A3 (data: window.L9D) ----
(function(){
const D=window.L9D;if(!D||!window.RD)return;const $=id=>document.getElementById(id),esc=RD.esc;
const RN={'13-gram':'GPT-3','tulu':'Tulu 3','longest':'longest'};
let which='wet';
function a1(){const el=$('l9-a1-t');if(!el)return;if(!D.pairs){el.innerHTML='<p class="small mute">The labels are still being written.</p>';return}
  const P=D.pairs.filter(p=>p.kind===which).slice().sort((a,b)=>b.longest-a.longest);
  let h='<table class="l9-t"><tr><th>Test</th><th class="n">Item</th><th class="n">Words</th><th class="n">Covered</th><th class="n">Longest</th><th>Rules</th>'+(which==='wet'?'<th>WET pipeline</th>':'')+'<th>Kind (14B)</th><th>7B, one question</th></tr>';
  P.forEach(p=>{h+='<tr><td>'+esc(p.test)+'</td><td class="n">'+p.k+'</td><td class="n">'+p.item_len+'</td><td class="n">'+Math.round(p.cov*100)+'%</td><td class="n">'+p.longest+'</td><td>'+p.rules.map(r=>RN[r]||r).join(', ')+'</td>'+(which==='wet'?'<td>'+esc(p.fate)+'</td>':'')+'<td'+(p.label==='copy'?' class="no"':'')+'>'+esc(p.label)+'</td><td>'+esc(p.first||'')+'</td></tr>'});
  el.innerHTML=h+'</table><p class="small mute">'+P.length+' pairs.</p>'}
const f=$('l9-a1-f');if(f)RD.seg(f,m=>{which=m;a1()});
function a2(){const el=$('l9-a2-prompts');if(!el||el.dataset.done)return;if(!D.prompts){el.innerHTML='<p class="small mute">Pending.</p>';return}
  el.innerHTML=Object.entries(D.prompts).map(([k,v])=>'<details class="l9-why"><summary>'+esc(k)+'</summary><pre class="l9-code">'+esc(v)+'</pre></details>').join('');el.dataset.done=1}
function a3(){const el=$('l9-a3-t');if(!el)return;const T=D.inj_table;if(!T){el.innerHTML='<p class="small mute">The runs are still in the queue.</p>';return}
  let h='<table class="l9-t"><tr>'+T.head.map(x=>'<th'+(x.n?' class="n"':'')+'>'+esc(x.t)+'</th>').join('')+'</tr>';
  T.rows.forEach(r=>{h+='<tr>'+r.map((x,i)=>'<td'+(T.head[i].n?' class="n"':'')+'>'+esc(x)+'</td>').join('')+'</tr>'});el.innerHTML=h+'</table>'}
function all(){a1();a2();a3()}
RD.onRenderAdv(all);RD.onResizeAdv(()=>{});all();
})();
