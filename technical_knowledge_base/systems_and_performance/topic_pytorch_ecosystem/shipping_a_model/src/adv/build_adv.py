"""Writes parts/40_js_sh_adv.js (the two float8 training curves of Advanced A3) from inputs/torchao_lab.json. usage: python3 -B adv/build_adv.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); F = json.load(open(H + '/inputs/torchao_lab.json'))['float8_emulated_small']; r = lambda k: json.dumps([round(v, 3) for v in F[k]], separators=(',', ':'))
open(H + '/../parts/40_js_sh_adv.js', 'w').write('''// written by src/adv/build_adv.py from adv/inputs/torchao_lab.json; do not edit by hand. Loss of 60 training steps, float32 and emulated float8 (Advanced A3)
(function(){const el=document.getElementById('fst-f8-svg');if(!el||!window.RD)return;const a=''' + r('float32') + ''',b=''' + r('float8_emulated') + ''';
  const draw=()=>{const w=Math.min(620,RD.width(el)),h=200,L=34,R=8,Y=v=>14+(6-v)/4*150,X=i=>L+(w-L-R)*i/59;let s='';for(let g=2;g<=6;g++)s+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+Y(g)+'" y2="'+Y(g)+'" stroke="var(--line)"/>'+RD.t(L-6,Y(g)+4,g,{a:'end',fs:12,fill:'var(--mute)'});
    [[a,'var(--c1)'],[b,'var(--c2)']].forEach(([q,c])=>{s+='<path d="'+q.map((v,i)=>(i?'L':'M')+X(i).toFixed(1)+','+Y(v).toFixed(1)).join('')+'" fill="none" stroke="'+c+'" stroke-width="2"/>'});
    s+=RD.t(X(26),Y(5),'float32',{fs:13,fill:'var(--c1)',w:700})+RD.t(X(26),Y(5)+18,'float8, emulated',{fs:13,fill:'var(--c2)',w:700})+RD.t(w-R,h-8,'training step, 1 to 60',{a:'end',fs:12,fill:'var(--mute)'});el.innerHTML=RD.svg(w,h,s,'Loss over 60 steps: both curves fall from above 4 to about 2.2; float8 has a spike of 5.39 at one step')};
  draw();RD.onRender(draw);RD.onResize(draw)})();
''')
