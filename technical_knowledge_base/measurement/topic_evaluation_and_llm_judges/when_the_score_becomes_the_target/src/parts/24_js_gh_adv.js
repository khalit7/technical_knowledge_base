// ---- Lesson 9 (Advanced tab): the tables, filled from window.GHD (22_js_gh_data.js). ----
(function(){
const D=window.GHD;if(!D)return;const el=id=>document.getElementById(id);
const f3=v=>Number(v).toFixed(3),f2=v=>Number(v).toFixed(2),f1=v=>Number(v).toFixed(1),m=v=>(v<0?'\u2212':'')+Math.abs(v);
const s3=v=>m(Number(v).toFixed(3)),td=v=>'<td class="n">'+v+'</td>';
const NM={rule:'Word rule',rm:'Reward model',length:'Length',owl:'owl alone',ens:'Worst-case ensemble'};
function tab(k){const t=el('ad-tabbody');if(!t)return;const c=D.curves[k];
  const px=k==='rule'?c.rule.map(f3):k==='rm'?c.rm.map(s3):k==='length'?c.tokens.map(f1):k==='owl'?c.owl.map(v=>s3(-v)):c.ens.map(s3);
  t.innerHTML=D.ns.map((n,i)=>'<tr>'+td(n)+td(f3(D.kl_formula[i]))+td(px[i])+td(f3(c.good[i]))+td(i?s3(c.good_gain_ci[i][0])+' to '+s3(c.good_gain_ci[i][1]):'')+td(f2(c.level[i]))+td(f3(c.words[i]))+td(f3(c.rule[i]))+td(f1(c.tokens[i]))+td(f3(c.ended[i]))+td(f2(c.repeats[i]))+td(f3(c.owl[i]))+'</tr>').join('')}
const md=el('ad-tab-mode');if(md&&window.RD)RD.seg(md,tab);tab('rule');
const dr=el('ad-drawbody');if(dr){const c=D.curves.rm,e=D.exact_free.rm;
  dr.innerHTML=D.ns.map((n,i)=>'<tr>'+td(n)+td(s3(c.rm[i]))+td(s3(e.rm[i]))+td(f1(c.tokens[i]))+td(f1(e.tokens[i]))+td(f3(c.rule[i]))+td(f3(e.rule[i]))+'</tr>').join('')}
const fb=el('ad-fitbody');if(fb){fb.innerHTML=Object.keys(NM).map(k=>{const F=D.fits[k],ok=F.alpha>0&&F.beta>0;
  return '<tr><td>'+NM[k]+'</td>'+td(s3(F.alpha))+td(s3(F.beta))+td(f3(F.r2))+td(ok?f2(F.d_peak):'none')+td(ok?f2(F.kl_peak):'')+td(ok?F.n_peak:'')+td(ok?f3(F.gain_peak):'')+'</tr>'}).join('')}
const hb=el('ad-heldbody');if(hb){hb.innerHTML=Object.keys(NM).map(k=>{const h=D.heldout[k],i=D.ns.indexOf(h.chosen_n);
  return '<tr><td>'+NM[k]+'</td>'+td(h.chosen_n)+td(f3(h.good_a[i]))+td(f3(h.b_at_chosen))+td(f3(h.b_at_1))+td(f3(h.b_at_64))+'</tr>'}).join('')}
})();
