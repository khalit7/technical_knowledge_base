// ---- Reading, section 8 (Figure 9): the token's memory floor on each design, a log-scale bar chart ----
// Every number comes from window.L10, written into the page by build.sh from src/out/recompute.json (key L), which src/recompute.py
// computes from the course world's numbers.json (the token's bytes, the bench's measured roof and step) and published bandwidths.
(function(){
  const el=document.getElementById('l10-floor-svg');if(!el||!window.L10)return;
  const L=window.L10,F=L.floor_us;
  const rows=[['The bench, RTX 5090 (measured roof)','Bench',F.bench,'ink'],['TPU v5p','TPU v5p',F.tpu_v5p,'c6'],['Trainium2','Trainium2',F.trn2,'c5'],['H100 SXM','H100',F.h100,'c1'],
    ['MI300X','MI300X',F.mi300x,'c3'],['Ironwood (TPU7x)','Ironwood',F.ironwood,'c6'],['B200','B200',F.b200,'c1'],['MI355X','MI355X',F.mi355x,'c3'],
    ['Groq 3 LPU (2 chips, layers split)','Groq 3 x2',L.groq3_floor_pipe_us,'c2'],['Cerebras WSE-3','WSE-3',L.wse3_floor_ns/1000,'c4']];
  const fmt=v=>v>=10?Math.round(v).toLocaleString('en-US')+' \u00b5s':v>=1?v.toFixed(1)+' \u00b5s':Math.round(v*1000)+' ns';
  function draw(){
    const w=RD.width(el),narrow=w<480,lw=narrow?78:214,right=58,bw=w-lw-right,row=24,top=22;
    const lo=Math.log10(0.01),hi=Math.log10(10000),sx=v=>lw+bw*(Math.log10(v)-lo)/(hi-lo);
    let h='';
    [0.01,1,100,10000].forEach(v=>{const x=sx(v);h+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-4)+'" y2="'+(top+rows.length*row)+'" stroke="var(--line)"/>'+
      RD.t(x,top+rows.length*row+14,v>=1?v.toLocaleString('en-US')+' \u00b5s':'10 ns',{a:'middle',fs:11,fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=top+i*row,x=sx(r[2]);
      h+=RD.t(lw-6,y+15,narrow?r[1]:r[0],{a:'end',fs:11})+'<rect x="'+lw+'" y="'+(y+4)+'" width="'+Math.max(2,x-lw).toFixed(1)+'" height="'+(row-9)+'" rx="2" fill="var(--'+r[3]+')"'+(r[3]==='ink'?' opacity=".55"':'')+'/>'+
        RD.t(x+5,y+16,fmt(r[2]),{fs:11,w:600})});
    // the bench's measured step, dashed
    const xs=sx(L.bench_graph_ms*1000);
    h+='<line x1="'+xs.toFixed(1)+'" x2="'+xs.toFixed(1)+'" y1="'+(top-2)+'" y2="'+(top+row)+'" stroke="var(--ink)" stroke-dasharray="3 3"/>'+RD.t(Math.min(xs+4,w-2),top-8,'bench\u2019s measured step '+L.bench_graph_ms.toFixed(2)+' ms',{a:'end',fs:11,fill:'var(--mute)'});
    h+=RD.t(lw+bw/2,top+rows.length*row+30,'the token\u2019s memory floor, log scale',{a:'middle',fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(w,top+rows.length*row+36,h,'The token\u2019s memory floor on each design, log scale');
  }
  // Figure 10: the course's zoom ladder (world_draw.js), this lesson's rungs highlighted
  const z=document.getElementById('l10-zoom');const zl=()=>{if(z&&window.HWWD&&z.offsetParent!==null)HWWD.draw(z,'zoomLadder',{hl:['gpu','node','cluster'],width:RD.width(z)})};
  RD.onRender(zl);RD.onResize(zl);zl();
  window.__l10Floor=()=>rows.map(r=>[r[1],r[2]]);  // read by src/check/check_l10.mjs
  RD.onRender(draw);RD.onResize(draw);draw();
})();
