// ---- Advanced A3: Wen et al. false-positive rates (static; moved from the old Reading tab in the 2026-12-16 rebuild, where the hero schematic was dropped) ----
(function(){
  const $=id=>document.getElementById(id);
  const T=(x,y,s,o)=>RD.t(x,y,s,Object.assign({fill:'var(--ink)'},o||{}));

  // hero: schematic proxy against gold (shape as in Gao et al. Figure 1; no data)
  // Wen et al. 2024: evaluators' false-positive rate before and after RLHF
  function wen(){
    const box=$('wnSvg');if(!box)return;
    const D=[['QA, general reward model',46.7,70.2],['QA, task-specific reward model',41.0,65.1],['Programming (APPS)',29.6,47.9]];
    const W=RD.width(box),ml=12,mr=16,row=46,mt=6,H=mt+row*D.length+26;
    const x=v=>ml+(W-ml-mr)*v/100;let s='';
    [0,25,50,75,100].forEach(v=>{s+='<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+mt+'" y2="'+(H-22)+'" stroke="var(--line)"/>'+T(x(v),H-8,v+'%',{a:v===0?'start':v===100?'end':'middle',fs:11,fill:'var(--mute)'})});
    D.forEach((d,i)=>{const yy=mt+row*i+30;
      s+=T(ml,yy-14,d[0],{fs:11.5,w:600});
      s+='<line x1="'+x(d[1])+'" x2="'+(x(d[2])-6)+'" y1="'+yy+'" y2="'+yy+'" stroke="var(--bad)" stroke-width="2"/>';
      s+='<path d="M'+(x(d[2])-7)+' '+(yy-4)+'L'+(x(d[2])+1)+' '+yy+'L'+(x(d[2])-7)+' '+(yy+4)+'Z" fill="var(--bad)"/>';
      s+='<circle cx="'+x(d[1])+'" cy="'+yy+'" r="5" fill="var(--mute)"/><circle cx="'+x(d[2])+'" cy="'+yy+'" r="5" fill="var(--bad)"/>';
      s+=T(x(d[1])-8,yy+4,d[1].toFixed(1)+'%',{a:'end',fs:11,fill:'var(--mute)'});
      s+=T(x(d[2])+8,yy+4,d[2].toFixed(1)+'%',{fs:11,fill:'var(--bad)',w:600});
    });
    box.innerHTML='<div class="lg"><span><i style="background:var(--mute)"></i>before RLHF</span><span><i style="background:var(--bad)"></i>after RLHF</span></div>'+RD.svg(W,H,s,'False-positive rate of human evaluators before and after RLHF');
  }

  function all(){wen()}
  RD.onRender(all);RD.onResize(all);all();
})();
