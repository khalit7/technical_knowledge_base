// ---- Reading tab figures (lesson 0). Data: window.L0D (22_js_l0_data.js, written by src/lesson0/make_l0.py); world drawings: window.DCW ----
(function(){
  if(!window.L0D||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,L=window.L0D;
  // the course's names for the recipes (lesson 20's "Which run is which"); the world file's labels are shorter
  if(window.DCW&&DCW.data){const R=DCW.data.runs,nm={raw:'the raw pool',first_noqual:'the first pipeline without quality',fineweb:'FineWeb rows',
      raw_wet:'the raw pool on WET text',first_wet:'the first pipeline without quality, on WET text'};
    Object.keys(nm).forEach(k=>{if(R[k])R[k]=Object.assign({},R[k],{label:nm[k]})});
    if(R.raw_wet)R.raw_wet.color='--mute';if(R.first_wet)R.first_wet.color='--mute'}

  // opening: five raw-pool pages of WARC 0 and their fates
  const FATE={language:'removed at language ID',rules:'removed by a rule filter',exact_dedup:'removed as an exact copy',minhash:'removed as a near copy',url:'removed by the URL filter',kept:'kept'};
  function pages(){const el=$('l0-pages');if(!el||el.dataset.done)return;el.dataset.done=1;
    el.innerHTML=L.pages.pages.map(p=>{const good=p.stage==='kept',why=p.stage==='kept'?'English, passed every rule, no copy kept before it, in the quality top 10%':(p.stage==='language'?'not English ('+p.lang+', '+p.reason.replace(/^.*\((\w+) ([\d.]+)\)$/,'$2')+')':p.stage==='rules'?'its lines repeat':p.stage==='exact_dedup'?'same text as a page already kept':p.reason);
      return '<div class="l0-pg '+(good?'good':'bad')+'"><div class="hd"><b>'+esc(p.domain)+'</b><span class="m">'+p.chars.toLocaleString('en-GB')+' characters of main text</span></div><pre>'+esc(p.lines.slice(0,3).join('\n'))+'\n...</pre><div class="ft">'+(good?'&#10003; ':'&#10007; ')+esc(FATE[p.stage]||p.stage)+': '+esc(why)+'</div></div>'}).join('')}

  // section 1: WARC 0's raw-pool pages by fate (quality is stage 7: those pages count as kept by stages 1 to 6)
  function fate(){const el=$('l0-fate');if(!el)return;const f=L.pages.fates,tot=L.pages.warc0_raw_pool_pages;
    const rows=[['language ID',f.language,'--bad'],['a rule filter',f.rules,'--bad'],['the URL filter',f.url,'--bad'],['an exact copy',f.exact_dedup,'--bad'],['a near copy',f.minhash,'--bad'],['kept by steps 1 to 6',f.kept+f.quality,'--good']];
    el.innerHTML=rows.map(r=>'<div class="row"><span>'+esc(r[0])+'</span><div class="tr"><span style="width:'+Math.max(.4,r[1]/tot*100).toFixed(2)+'%;background:var('+r[2]+')"></span></div><span class="v">'+r[1].toLocaleString('en-GB')+'</span></div>').join('')+
      '<div class="row"><span><b>all raw-pool pages</b></span><span class="l0-mute">of which kept by steps 1 to 6: '+(100*(f.kept+f.quality)/tot).toFixed(1)+'%</span><span class="v"><b>'+tot.toLocaleString('en-GB')+'</b></span></div>'}

  function dcw(id,kind,o){const el=$(id);if(!el||!window.DCW)return;if(!el.clientWidth)return;DCW.draw(el,kind,o)}
  function all(){[pages,fate,
    ()=>dcw('l0-funnel','funnel',{recipe:'first'}),
    ()=>dcw('l0-wet','doc',{name:'extraction'}),
    ()=>dcw('l0-curve','curve',{y:'bpb_c4_domains',recipes:['raw','first_noqual','fineweb'],seed:0}),
    ()=>dcw('l0-sciq','metric',{metric:'sciq_acc',recipes:['raw','first_noqual','fineweb']}),
    ()=>dcw('l0-hs','metric',{metric:'hellaswag_acc',recipes:['raw','first_noqual','fineweb']}),
    ()=>dcw('l0-c4all','metric',{metric:'bpb_c4_domains',recipes:['raw','first_noqual','fineweb','raw_wet','first_wet']})
  ].forEach(f=>{try{f()}catch(e){window.__jsErr&&window.__jsErr(e)}})}
  RD.onRender(all);RD.onResize(all);all();
})();
