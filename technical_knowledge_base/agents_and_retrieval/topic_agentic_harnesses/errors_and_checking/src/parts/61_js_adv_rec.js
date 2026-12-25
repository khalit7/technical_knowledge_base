// ---- Advanced A5: what one retry recovered, per model (the older page's chart, its four counts of 6 October 2026) ----
(function(){const el=document.getElementById('ec-rec-bars');if(!el)return;
  HBV.hbars(el,[['Claude Haiku 4.5',3,13],['Claude Haiku 4.5 (thinking on)',6,11],['Claude Sonnet 5.5',3,6],['Qwen3 4B',2,24]].map(([l,a,b])=>({label:l,segs:[{v:a/b,c:'var(--c3)',t:a+' of '+b}],right:a+' of '+b})),{max:1,label:'Refusals repaired by one retry, per model'})})();
