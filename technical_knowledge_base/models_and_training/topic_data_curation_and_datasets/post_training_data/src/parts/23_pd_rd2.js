// ---- Advanced A1, old section 8: quality across sets (prefix pd; old sections 5 to 7 and their scripts now live in lesson 17) ----
(function(){
const P=window.PD,E=RD.esc,$=id=>document.getElementById(id),{f0,pc,bars}=window.PDU;

(function(){const q=P.quality;if(!q)return;const ks=Object.keys(q.sets);const N={alpaca:'Alpaca',dolly:'Dolly',tulu3_sft:'Tulu 3 SFT',dolci_sft:'Dolci SFT',ufb_h4:'UF (H4)',ufb_argilla:'UF (Argilla)',tulu3_pref:'Tulu 3 pref',olmo2_pref:'OLMo 2 pref',dolci_dpo:'Dolci DPO',rlvr:'Tulu 3 RLVR',openr1:'OpenR1'};
  $('pd-ov').innerHTML='<table class="hm" style="min-width:760px"><thead><tr><th class="mh">Set (rows)</th>'+ks.map(k=>'<th>'+E(N[k]||k)+'</th>').join('')+'</tr></thead><tbody>'+
    ks.map(a=>'<tr><th class="mh">'+E(N[a]||a)+' <small>'+f0(q.sets[a].rows)+'</small></th>'+ks.map(b=>{if(a===b)return '<td class="na">&middot;</td>';const v=q.overlap[a][b];return '<td'+(v?' style="background:color-mix(in srgb,var(--acc) '+Math.min(60,8+Math.log10(v+1)*15)+'%,transparent)"':'')+'>'+(v?f0(v):'')+'</td>'}).join('')+'</tr>').join('')+'</tbody></table>';
  const c=q.contam||{};const names=Object.keys(c);
  if(!names.length){$('pd-contam').innerHTML='<div class="pend"><b>Scan not recorded yet.</b> <code>python -I -B src/scripts/pd_contam.py</code></div>';return}
  const LB=P.contam_lab||{};const NMc={pd_openr1:'OpenR1-Math, 6k',pd_code:'Code problems (tested), 5k',pd_if_multi:'IF_multi_constraints_upto5, all',pd_dolci_rl:'Dolci-Think-RL-7B, 4k',pd_dolci_sft:'Dolci-Instruct-SFT, 4k',pd_dolci_think:'Dolci-Think-SFT-7B, 3k',pd_tulu3_pref:'Tulu 3 8B preferences, 5k',pd_alpaca:'Alpaca, all'};
  $('pd-contam').innerHTML='<table><thead><tr><th>Set (rows scanned)</th><th class="num">Rows sharing a 13-gram</th><th class="num">Pairs over the 50% rule</th><th class="num">Read: copies (rows)</th><th class="num">Variants</th><th class="num">False alarms</th></tr></thead><tbody>'+
    names.map(k=>{const v=c[k],l=LB[k]||{};return '<tr><td>'+E(NMc[k]||k)+' ('+f0(v.docs)+')</td><td class="num">'+f0(v.any13)+'</td><td class="num">'+f0(v.flag_cov8)+'</td><td class="num">'+f0(l.copy||0)+' ('+f0(l.rows_copy||0)+')</td><td class="num">'+f0((l.variant||0)+(l['same question (common trivia)']||0))+'</td><td class="num">'+f0(l['false alarm']||0)+'</td></tr>'}).join('')+'</tbody></table>';
  $('pd-contam-ex').innerHTML=(P.contam_ex||[]).map(e=>'<div class="rd-card"><div class="small"><b>'+E(e.label)+'</b>: '+E(e.bench)+' item '+e.idx+' in '+E(NMc[e.corpus]||e.corpus)+' (coverage '+pc(e.cov8,1,0)+')</div><div class="pd-ex"><div><div class="pd-lab">benchmark item</div><div class="rd-doc">'+E(e.item)+'</div></div><div><div class="pd-lab">training row, matched region</div><div class="rd-doc">'+E(e.excerpt)+'</div></div></div></div>').join('')})();
})();
