// ---- Advanced tab: tables and numbers filled from window.DPT (recorded data); from lesson 18's 24_dpt_rd.js ----
(function(){
  const D=window.DPT,U=window.DU,{$,esc,comma,table,set}=U;
  // ---- 5. DTensor ----
  const pr=D.dprop.cases;
  set('dpt-prop',table(['Operation','Inputs','Output placement','Collectives inserted','Local output shape','Correct'],pr.map(c=>['<code>'+c[0]+'</code>',c[1].map(p=>p.replace('S0','S(0)').replace('S1','S(1)')).join(' , '),c[2]?c[2].map(U.pl).join(', ').replace('P(sum)','P'):'',c[6]?'<span class="dpt-no">'+esc(c[6])+'</span>':(Object.keys(c[3]).length?Object.keys(c[3]).map(k=>c[3][k]+' '+k.replace(/_/g,'-')).join(', '):'none'),c[4]?'('+c[4].join(', ')+')':'',c[5]?'<span class="dpt-ok">yes</span>':''])));
  const fl=D.dprop.from_local;
  set('dpt-fl','two (2, 3) pieces became a global '+JSON.stringify(fl.global_shape)+' DTensor with no collective, and <code>to_local()</code> returned the same storage ('+fl.to_local_is_same_storage+'); <code>run_check=True</code>, which verifies the metadata agrees across ranks, cost '+Object.values(fl.comms_run_check_true)[0]+' all-gathers.');
  set('dpt-fl-uneven','without a shape, pieces of 2 and 1 rows were taken as '+JSON.stringify(fl.uneven_without_shape.global_shape)+'; with <code>shape=(3, 2)</code>, '+JSON.stringify(fl.uneven_with_shape.global_shape)+' and a correct full tensor of '+fl.uneven_with_shape.full_rows+' rows');
  const cop=D.dprop.custom;
  set('dpt-cop0','<code>'+esc(cop.without_strategy.error)+'</code>');
  set('dpt-cop',Object.keys(cop).filter(k=>k!=='without_strategy').map(k=>esc(k.replace('with_strategy ','x/s placements ').replace(/S0/g,'S(0)').replace(/S1/g,'S(1)'))+' &rarr; output '+cop[k].out.join(',')+', '+(Object.keys(cop[k].comms).length?Object.keys(cop[k].comms).map(c=>cop[k].comms[c]+' '+c):'no collective')+', correct: '+cop[k].ok).join('\n'));
  // ---- 7. CP ----
  const c2=D.cp.cp,c4=D.cp.cp_w4;
  set('dpt-cp0','<code>'+esc(c2[0].public.error)+'</code>');
  set('dpt-cp1',U.sci(Math.max(...c2.concat(c4).map(r=>r.ring.max_abs_diff_vs_full)))+' on 2 and on 4 processes');
  set('dpt-cp2',c2[0].ring.coll.map(c=>c[0].replace('_','-')+' of '+comma(c[1])+' B in').join(', ')+' on 2 processes');
  set('dpt-cp3',c4[0].a2a.coll.length+' all-to-alls of '+comma(c4[0].a2a.coll[0][1])+' B on 4 processes, '+c2[0].a2a.coll.length+' on 2');
  // ---- 8. PP table ----
  const SCH=['GPipe','1F1B','Interleaved1F1B','LoopedBFS','InterleavedZeroBubble','ZBVZeroBubble','DualPipeV'];
  const fm=(p,m)=>((p-1)/(m+p-1)).toFixed(2);
  set('dpt-pptbl',table(['Schedule','Stages per rank','Bubble m = 4 (rank 0, rank 1)','Bubble m = 8','Formula m = 4, 8','Step m = 4','Peak m = 4 (rank 0, 1)'],SCH.map(s=>{const a=D.pp[s+'_w2_m4'],b=D.pp[s+'_w2_m8'];
    return [s,a[0].stages.length+(a[0].stages.length>1?' ('+a.map(r=>'['+r.stages.join(',')+']').join(' ')+')':''),a.map(r=>r.bubble.toFixed(2)).join(', '),b.map(r=>r.bubble.toFixed(2)).join(', '),fm(2,4)+', '+fm(2,8),a[0].step.toFixed(0)+' ms',a.map(r=>U.mb(r.mem,0)).join(', ')]})));
  const zr=D.pp['ZBVZeroBubble_w2_m4'][0].tied_ratio;set('dpt-tied',zr.toFixed(2));
  // ---- 10. 3-D ----
  const c3=D.c3;
  set('dpt-c3',table(['Rank','(pp, dp, tp)','pp group','dp group','tp group','Local weights','Loss (last stage, micro-batches)','Gradient vs one process'],c3.map((r,i)=>[i,'('+r.coord.pp+', '+r.coord.dp+', '+r.coord.tp+')',r.groups.pp.join(','),r.groups.dp.join(','),r.groups.tp.join(','),comma(r.local)+' B',r.losses.length?r.losses.map(v=>v.toFixed(4)).join(', '):'(first stage)',U.sci(r.gd)])));
  const axes=r=>['tp','dp','pp'].map(a=>{const m={};r.coll.filter(c=>c[1]===a).forEach(c=>{m[c[0]]=(m[c[0]]||0)+c[4]});return a+': '+Object.keys(m).map(o=>m[o]+' '+o.replace('_','-')+'s').join(' and ')}).join('; ');
  set('dpt-c3c','rank 0 (first stage) '+axes(c3[0])+'. Rank 4 (last stage) '+axes(c3[4])+'. The dp reductions happen once per step, not per micro-batch: the pipeline asks FSDP2 to reduce only after the last micro-batch.');
  const pq=c3[0].params.find(p=>p[0]==='blocks.0.mlp.fc.weight');
  set('dpt-c3p','<code>'+pq[4].map(U.pl).join(', ')+'</code> on <code>('+pq[3].join(', ')+')</code>, local '+JSON.stringify(pq[2])+' of '+JSON.stringify(pq[1]));
  U.wirePredict(document.getElementById('t-adv'));
})();
