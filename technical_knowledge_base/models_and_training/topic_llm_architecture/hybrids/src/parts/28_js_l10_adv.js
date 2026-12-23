// ---- Lesson 10 (Advanced tab): the tables of every run, from window.L10D ----
(function(){
const D=window.L10D;if(!D)return;const el=id=>document.getElementById(id),f3=x=>(+x).toFixed(3),f2=x=>(+x).toFixed(2),pc=x=>Math.round(x*100)+'%';
const tbl=(head,rows)=>'<table class="l10-t"><thead><tr>'+head.map((h,i)=>'<th'+(i?' class="n"':'')+'>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(i?' class="n"':'')+'>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
function runs(){const e=el('l10-adv-runs');if(!e||!D.wren)return;const rows=[];
  Object.entries(D.wren).forEach(([k,v])=>{v.runs.forEach(r=>{const p=(v.probe||[])[v.runs.indexOf(r)];const nm=p?p.names:null;const at=d=>{const x=nm&&nm.find(n=>n.d===d);return x?f2(x.benefit):''};
    rows.push([v.label+' ('+v.pattern+')',r.seed,r.params.toLocaleString('en-US'),f3(r.heldout),at(16),at(64),at(128),at(192),r.train_s+' s'])})});
  e.innerHTML='<p class="small">Each row one training run. Pattern: a = attention, g = the gated fixed-size layer, block 1 first. Held-out loss in nats per token. Name recall benefit (nats per name piece) at 16, 64, 128 and 192 tokens between the name and its second use.</p>'+tbl(['Design (pattern)','Seed','Learned numbers','Held-out loss','Name 16','Name 64','Name 128','Name 192','Training time'],rows)}
function story(){const e=el('l10-adv-story');if(!e||!D.wren)return;const rows=[];
  Object.entries(D.wren).forEach(([k,v])=>{if(!v.story)return;rows.push([v.label].concat(v.story.map(s=>pc(s.first)+' / '+pc(s.second))))});
  if(!rows.length)return;const Ls=Object.values(D.wren).find(v=>v.story).story.map(s=>s.L);
  e.innerHTML='<p class="small">A story\'s opening repeated: share of tokens predicted exactly, first copy / second copy, mean of 3 seeds, 20 stories, by length of the repeated opening.</p>'+tbl(['Design'].concat(Ls.map(L=>L+' tokens')),rows)}
function granite(){const e=el('l10-adv-granite');if(!e||!D.granite)return;const g=D.granite;let h='';
  if(g.copy)h+='<p class="small">Copying a repeated random text (lesson 9\'s test, 20 texts per length): share of the second copy predicted exactly, and the loss (nats per token) on the first and second copy.</p>'+tbl(['Length','Exact','Loss, first copy','Loss, second copy'],g.copy.map(c=>[c.L.toLocaleString('en-US')+' tokens',pc(c.acc),f2(c.first),f2(c.second)]));
  if(g.remove&&g.remove_base){h+='<p class="small">One block\'s mixing layer removed (its output set to zero). Copying: 256 random tokens, 10 texts. Story loss: 16 TinyStories stories joined, 512 tokens. With nothing removed: '+pc(g.remove_base.acc)+' and '+f3(g.remove_base.story_loss)+'.</p>'+
    tbl(['Block removed','Kind','Copying, exact','Story loss'],g.remove.map(r=>[r.block+1,r.kind==='attention'?'<b>attention</b>':'Mamba-2',pc(r.acc),f3(r.story_loss)]))}
  if(g.headoff)Object.entries(g.headoff).forEach(([k,v])=>{const ra=v.random.map(r=>r.acc).sort((a,b)=>a-b),rl=v.random.map(r=>r.story_loss).sort((a,b)=>a-b);
    h+='<p class="small">'+k+' attention heads switched off: the '+k+' with the highest copy score (heads '+v.best.heads.map(x=>(x[0]+1)+'.'+x[1]).join(', ')+', block.head) left '+pc(v.best.acc)+' copying and story loss '+f3(v.best.story_loss)+'; 10 draws of '+k+' other heads left '+pc(ra[0])+' to '+pc(ra[ra.length-1])+' copying and story loss '+f3(rl[0])+' to '+f3(rl[rl.length-1])+'.</p>'});
  e.innerHTML=h}
function all(){runs();story();granite()}
if(window.RD)RD.onRender(all,'t-adv');all();
})();
