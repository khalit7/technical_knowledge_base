// The Reading tab's four figures (plain SVG, static: each is a comparison read at once, no animation).
// Data: window.DE (22_js_de_data.js, written by src/mk_numbers.py from the lessons' outputs) for robin's small
// multiples; the movers and the graders' J below are the same numbers as the tables beside them (mk_numbers.py checks
// those tables). The SVGs use a fixed viewBox and scale with the card.
(function(){
  const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim()||'#888';
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x+'" y="'+y+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' font-size="'+(o.fs||11)+'" fill="'+(o.fill||css('--ink'))+'"'+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(l)+'">'+b+'</svg>';

  function ladder(){
    const el=document.getElementById('de-ladder');if(!el)return;
    const R=[['1','The question','L0 L12','rule 0.004 to 0.956; judge: 4, 3, 3 of 40 good'],
      ['2','The items','L4 L10 L11 L12','capitalised 0.008 against 0.800 (CPU)'],
      ['3','The settings','L2','capitals: robin-grpo 0.953 to 0.048'],
      ['4','The grader','L3 L5 L6 L9 L10 L11','160 rule passes the judge called not good'],
      ['5','Check the grader','L5 L7','J: Claude 0.618, Qwen2.5-7B 0.082'],
      ['6','The statistics','L1 L8 L12','seed twins 4.9 points apart'],
      ['7','Validity checks','L4 L8 L9 L10','no-brake 0.994, no good story in 40'],
      ['8','After release','L12','pooled rule passed 6 of 6; gate: 4 fail, 2 to a person']];
    const W=460,rh=46,H=R.length*rh+8;let b='';
    R.forEach((r,i)=>{const y=6+i*rh;
      b+='<rect x="4" y="'+y+'" width="'+(W-8)+'" height="'+(rh-8)+'" rx="8" fill="'+css('--soft')+'" stroke="'+css('--line')+'"/>';
      b+='<circle cx="24" cy="'+(y+19)+'" r="12" fill="'+css('--acc')+'"/>'+T(24,y+23,r[0],{a:'middle',fill:'#fff',w:700,fs:12});
      b+=T(44,y+16,r[1],{w:700,fs:12.5})+T(W-12,y+16,r[2],{a:'end',fs:10.5,fill:css('--acc'),w:600});
      b+=T(44,y+32,r[3],{fs:11,fill:css('--mute')});
      if(i<R.length-1)b+='<path d="M24 '+(y+31)+' V'+(y+rh+7)+'" stroke="'+css('--acc')+'" stroke-width="2"/>';});
    el.innerHTML=svg(W,H,b,'Eight design decisions in order');
  }

  function smm(){
    const el=document.getElementById('de-smm');if(!el||!window.DE)return;const D=window.DE;
    const ks=['base','sft','dpo','grpo','nb'],lab=['base','SFT','DPO','GRPO','no-brake'];
    const P=[['Word rule (all three)','a3',0,1,3],['Word use, partial','wu',0,1,3],['pass^4','ph',0,1,3],
      ['ROUGE-L','rl',0,0.3,3],['Loss (inverted)','ll',1.6,1.0,3],['Opus judge','oj',0,0.7,2],['Arena rating','bt',0,1700,0]];
    // 7 panels: 3 word panels on top, 4 story panels below
    const W=460,pw=W/4,ph=118;let b='';
    const at=(i)=>i<3?[i*(W/3),0,W/3]:[(i-3)*pw,ph+16,pw];
    P.forEach((p,i)=>{const [x0,y0,w]=at(i);const top=y0+20,bot=y0+ph-22,lo=p[2],hi=p[3];
      const word=i<3;const col=word?css('--acc'):css('--c2');
      b+=T(x0+w/2,y0+12,p[0],{a:'middle',fs:10.5,w:600});
      b+='<line x1="'+(x0+6)+'" x2="'+(x0+w-6)+'" y1="'+bot+'" y2="'+bot+'" stroke="'+css('--line')+'"/>';
      const bw=(w-16)/5;
      ks.forEach((k,j)=>{const v=D[p[1]+'_'+k];const bx=x0+8+j*bw;
        if(v===undefined){b+=T(bx+bw/2,bot-4,'n/a',{a:'middle',fs:8.5,fill:css('--mute')});}
        else{const f=Math.max(0,Math.min(1,(v-lo)/(hi-lo)));const hh=f*(bot-top);
          b+='<rect x="'+(bx+2)+'" y="'+(bot-hh)+'" width="'+(bw-4)+'" height="'+Math.max(hh,1)+'" rx="2" fill="'+col+'" opacity="'+(k==='nb'?0.55:0.95)+'"/>';}
        b+=T(bx+bw/2,bot+11,word?(lab[j]==='no-brake'?'nb':lab[j]):['B','S','D','G','nb'][j],{a:'middle',fs:8.5,fill:css('--mute')});});
    });
    b+=T(4,ph+10,'Story measures (each on its own scale; higher is better; B S D G nb = base to no-brake)',{fs:10,fill:css('--mute')});
    el.innerHTML=svg(W,2*ph+18,b,'robin side by side on seven measures');
  }

  function movers(){
    const el=document.getElementById('de-mvf');if(!el)return;
    const R=[['Capitals (robin-grpo)',90.5,0,'L2'],['Judge slot, Qwen2.5-7B',54.4,0,'L6'],['Word order reversed',14.8,0,'L2'],['The parser',13.3,0,'L2'],
      ['Memory of the test',10.0,0,'L4'],['One answer, four draws (range)',9.5,1,'L0'],['Chat template',6.4,0,'L2'],['Judge slot, Claude (n.s.)',5.6,1,'L6'],
      ['Training seed (SFT)',4.9,0,'L1'],['The error bar (95%, 4 answers)',3.2,1,'L1'],['The machine (n.s.)',1.8,1,'L2']];
    const W=460,x0=170,x1=W-40,rh=22,H=R.length*rh+28;let b='';
    [0,25,50,75,100].forEach(v=>{const x=x0+(x1-x0)*v/100;b+='<line x1="'+x+'" x2="'+x+'" y1="4" y2="'+(H-20)+'" stroke="'+css('--line')+'"/>'+T(x,H-6,v,{a:'middle',fs:9.5,fill:css('--mute')});});
    R.forEach((r,i)=>{const y=8+i*rh;const w=(x1-x0)*r[1]/100;
      b+=T(x0-6,y+12,r[0],{a:'end',fs:10.5});
      b+='<rect x="'+x0+'" y="'+(y+2)+'" width="'+Math.max(w,1.5)+'" height="'+(rh-8)+'" rx="2" fill="'+(r[2]?css('--acc'):css('--c2'))+'"/>';
      b+=T(x0+w+4,y+12,r[1].toFixed(1)+' '+r[3],{fs:10,fill:css('--mute')});});
    el.innerHTML=svg(W,H,b,'How far each source moved a score, in points');
  }

  function jdots(){
    const el=document.getElementById('de-jf');if(!el)return;
    // [label, J, model grader?, lesson, sensitivity counts a/n, specificity counts b/m]: the bars are about 95% intervals,
    // J +- 1.96 x sqrt(se(1-se)/n + sp(1-sp)/m), computed here from the counts in the table below the figure
    const R=[["kite's trajectory judge",0.697,1,'L10',168,171,15,21],['Small matcher (trivia)',0.648,1,'L3',31,32,250,368],['Claude, robin pairs',0.618,1,'L7',20,28,47,52],
      ['Faithfulness judge (RAGTruth)',0.514,1,'L11',68,70,38,70],['Qwen2.5-7B + checklist',0.264,1,'L7',9,28,49,52],['Jury of three',0.179,1,'L7',5,28,52,52],
      ['Word rule as "good story"',0.125,0,'L0',46,48,32,192],['Qwen2.5-7B, plain prompt',0.082,1,'L7',5,28,47,52],['Reward model',-0.063,1,'L9',16,28,19,52]];
    const W=460,x0=180,x1=W-50,lo=-0.4,hi=1,rh=24,H=R.length*rh+30;const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let b='';
    [-0.4,-0.2,0,0.2,0.4,0.6,0.8,1].forEach(v=>{const x=X(v);b+='<line x1="'+x+'" x2="'+x+'" y1="4" y2="'+(H-22)+'" stroke="'+css('--line')+'"'+(v===0?' stroke-dasharray="4 3" stroke-width="1.5"':'')+'/>'+T(x,H-8,v.toFixed(1).replace('-','\u2212'),{a:'middle',fs:9.5,fill:css('--mute')});});
    R.forEach((r,i)=>{const y=10+i*rh;const x=X(r[1]);const se=r[4]/r[5],sp=r[6]/r[7];const h=1.96*Math.sqrt(se*(1-se)/r[5]+sp*(1-sp)/r[7]);
      const a=X(Math.max(lo,r[1]-h)),c=X(Math.min(hi,r[1]+h));
      b+=T(x0-8,y+12,r[0],{a:'end',fs:10.5});
      b+='<line x1="'+a+'" x2="'+c+'" y1="'+(y+8)+'" y2="'+(y+8)+'" stroke="'+(r[2]?css('--acc'):css('--mute'))+'" stroke-width="2" opacity="0.45"/>';
      b+='<circle cx="'+x+'" cy="'+(y+8)+'" r="5.5" fill="'+(r[2]?css('--acc'):css('--mute'))+'"/>';
      b+=T(c+6,y+12,r[1].toFixed(3).replace('-','\u2212')+' '+r[3],{fs:9.5,fill:css('--mute')});});
    el.innerHTML=svg(W,H,b,"Youden's J of every grader the course checked, with about 95% intervals");
  }

  function all(){ladder();smm();movers();jdots()}
  all();
  (window.TAB_RENDER=window.TAB_RENDER||{});(window.TAB_RENDER['t-read']=window.TAB_RENDER['t-read']||[]).push(all);
  // redraw when the colour scheme changes (light and dark use different tokens)
  try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',all)}catch(e){}
})();
