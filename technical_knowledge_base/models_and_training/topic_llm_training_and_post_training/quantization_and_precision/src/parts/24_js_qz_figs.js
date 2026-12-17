// ---- Reading tab (lesson 13): the figures on robin-sft. Data: window.QZD (24_js_qz_0data.js, written by src/make_data.py);
// the GPTQ example: window.QV.gptq() (22_js_qviz.js); the shared world figures: window.LTWD (../../src/world/world_draw.js). ----
(function(){
  const D=window.QZD,$=id=>document.getElementById(id);
  if(!D)return;
  const T=RD.t,f=(x,k)=>(+x).toFixed(k==null?3:k);
  const sweep=(b,gr,g,o)=>D.sweep.find(r=>r.bits===b&&r.gran===gr&&(gr!=='group'||r.g===g)&&r.sym===((o&&o.sym===false)?false:true)&&r.embed===!!(o&&o.embed));

  // ---------- Fig. 1: one group of 64 real weights through int4, step by step ----------
  const w=D.w64.weights,G=D.w64.group;
  function strip(W,H,step,mode,src){ // bars for weights, the 15 levels, stored values
    const sc=src||G,pl=W<520?34:42,pr=6,pt=10,pb=18,iw=W-pl-pr,ih=H-pt-pb;
    const lim=Math.max(0.11,7*G.scale*1.02),Y=v=>pt+ih/2-v/lim*(ih/2),bw=iw/64;let s='';
    s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+Y(0).toFixed(1)+'" y2="'+Y(0).toFixed(1)+'" stroke="var(--mute)"/>';
    for(const v of [-0.1,-0.05,0,0.05,0.1])s+=T(pl-4,Y(v)+4,(v>0?'+':'')+v,{a:'end',fs:10.5,fill:'var(--mute)'});
    if(step>=1){for(let k=-7;k<=7;k++){const y=Y(k*sc.scale);if(y<pt-1||y>pt+ih+1)continue;s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--c4)" stroke-opacity="'+(k===0?.0:.45)+'" stroke-dasharray="3 3"/>'}}
    for(let i=0;i<64;i++){const x=pl+i*bw+bw*0.15,v=w[i],y0=Y(0),y1=Y(v);
      s+='<rect x="'+x.toFixed(1)+'" y="'+Math.min(y0,y1).toFixed(1)+'" width="'+(bw*0.7).toFixed(1)+'" height="'+Math.max(0.6,Math.abs(y1-y0)).toFixed(1)+'" fill="var(--c1)" fill-opacity="'+(step>=2?.25:.75)+'"/>';
      if(step>=2){const q=sc.deq[i],yq=Y(q);
        if(q===0)s+='<circle class="rd-new" cx="'+(x+bw*0.35).toFixed(1)+'" cy="'+y0.toFixed(1)+'" r="'+Math.max(2,Math.min(3.5,bw*0.3)).toFixed(1)+'" fill="var(--bad)"/>';
        else s+='<rect class="rd-new" x="'+x.toFixed(1)+'" y="'+(yq-1.5).toFixed(1)+'" width="'+(bw*0.7).toFixed(1)+'" height="3" fill="var(--good)"/>';
        if(step>=3&&q!==0)s+='<line x1="'+(x+bw*0.35).toFixed(1)+'" x2="'+(x+bw*0.35).toFixed(1)+'" y1="'+y1.toFixed(1)+'" y2="'+yq.toFixed(1)+'" stroke="var(--bad)" stroke-width="1.4"/>'}}
    if(step>=1&&mode!=='plain'){const i=3,x=pl+i*bw+bw*0.5;s+=T(Math.min(W-pr-150,x+6),Y(w[i])-4,'largest: '+f(w[i],4),{fs:11,fill:'var(--c1)',cls:'halo'})}
    s+=T(pl,H-3,'the 64 weights in order (input columns 0 to 63)',{fs:10.5,fill:'var(--mute)'});
    return RD.svg(W,H,s,'64 weights of robin-sft and their int4 values')}
  if($('qz-f1')){
    const caps=['The setup: 64 real weights of robin-sft (row 0, input columns 0 to 63, of block 0\'s query matrix), drawn as bars. Most lie between −0.05 and +0.05; the largest is 0.1038.',
      'The scale: s = 0.1038 / 7 = '+f(G.scale,5)+' (rounded to a 16-bit number). The dashed purple lines are the 15 values int4 can store here: −7s to +7s.',
      'Round to nearest: each weight moves to the closest line (green marks). The code stored is the line\'s number, −7 to 7. '+G.zeros+' weights round to 0 (orange dots).',
      'The error: the red ticks join each weight to its stored value. None is longer than s / 2 = '+f(G.scale/2,4)+'; over the 64 weights the error is '+f(100*G.rel_error,1)+'% of their size.'];
    const a=RD.anim({card:'qz-f1c',ctl:'qz-f1ctl',n:4,list:'qz-f1s',label:'Step',draw(i){const el=$('qz-f1');el.innerHTML=strip(RD.width(el),W1(),i);$('qz-f1cap').textContent=caps[i]}});
    function W1(){const W=RD.width($('qz-f1'));return W<520?190:230}
    RD.onResize(()=>a.redraw());
  }

  // ---------- Fig. 2: the same 64 weights under three scales ----------
  function f2(){const el=$('qz-f2');if(!el)return;const W=RD.width(el),H=W<520?150:175;let h='';
    for(const [k,lab] of [['group','a scale for these 64 (per group)'],['channel','the scale of row 0 (per channel)'],['tensor','the scale of the whole matrix (per tensor)']]){
      const S=D.w64[k];h+='<div class="sub2"><b>'+lab+'</b>: s = '+f(S.scale,4)+', '+S.zeros+' of 64 stored as 0, error '+f(100*S.rel_error,0)+'%</div>'+stripScale(W,H,S)}
    el.innerHTML=h}
  function stripScale(W,H,S){return strip(W,H,2,'plain',S)}
  if($('qz-f2')){RD.onRender(f2);RD.onResize(f2);f2()}

  // ---------- Fig. 3: held-out loss against granularity, for int8, int4 and int3 ----------
  function f3(){const el=$('qz-f3');if(!el)return;const W=RD.width(el),narrow=W<520,H=narrow?280:320,pl=narrow?40:48,pr=narrow?52:74,pt=narrow?56:40,pb=narrow?44:40,iw=W-pl-pr,ih=H-pt-pb;
    const cats=[['tensor',0,'matrix'],['channel',0,'row'],['group',256,'256'],['group',128,'128'],['group',64,'64'],['group',32,'32'],['group',16,'16']];
    const lo=1.71,hi=2.0,Y=v=>pt+ih-(Math.min(v,hi)-lo)/(hi-lo)*ih,X=i=>pl+(i+0.5)*iw/cats.length;let s='';
    for(const v of [1.75,1.8,1.9,2.0]){const y=Y(v);s+='<line x1="'+pl+'" x2="'+(pl+iw)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--line)"/>'+T(pl-5,y+4,f(v,2),{a:'end',fs:11,fill:'var(--mute)'})}
    cats.forEach((c,i)=>{s+=T(X(i),pt+ih+15,c[2],{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=T(pl+iw/2,H-6,narrow?'who shares a scale (group size)':'who shares one scale: the whole matrix, a row, or a group of g weights',{a:'middle',fs:11.5,fill:'var(--mute)'});
    const yb=Y(D.base.heldout_loss);s+='<line x1="'+pl+'" x2="'+(pl+iw)+'" y1="'+yb.toFixed(1)+'" y2="'+yb.toFixed(1)+'" stroke="var(--ink)" stroke-dasharray="4 4"/>'+T(pl+iw+4,yb+4,narrow?'bf16':'bf16 '+f(D.base.heldout_loss,3),{fs:11,fill:'var(--ink)'});
    s+=T(pl,12,'off the top (held-out loss):',{fs:11,fill:'var(--mute)'});
    let row=0;
    [[8,'var(--c1)'],[4,'var(--c3)'],[3,'var(--c2)']].forEach(([b,col])=>{const pts=cats.map((c,i)=>{const r=sweep(b,c[0],c[1]);return r?[i,r.heldout_loss]:null}).filter(Boolean);
      let d='';pts.forEach(([i,v],k)=>{d+=(k?'L':'M')+X(i).toFixed(1)+' '+Y(v).toFixed(1)});s+='<path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="2"'+(pts.some(p=>p[1]>hi)?' stroke-dasharray="1 0"':'')+'/>';
      const off=[];pts.forEach(([i,v])=>{if(v>hi){off.push(cats[i][2]+' '+f(v,2));s+='<path d="M'+X(i).toFixed(1)+' '+(pt-2)+'l-5 8h10z" fill="'+col+'"/>'}else s+='<circle cx="'+X(i).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="3.6" fill="'+col+'"/>'});
      if(off.length){s+=T(pl+(narrow?0:160)+row*(narrow?0:1)*0,12+14*(row+ (narrow?1:0)),'int'+b+': '+off.join(', '),{fs:11,fill:col,w:600});row++}
      const last=pts[pts.length-1];s+=T(X(last[0])+8,Y(last[1])+(b===8?4:b===4?-6:4),'int'+b,{fs:12,fill:col,w:600,cls:'halo'})});
    el.innerHTML=RD.svg(W,H,'<g class="ltwd">'+s+'</g>','Held-out loss of robin-sft against granularity')}
  if($('qz-f3')){RD.onRender(f3);RD.onResize(f3);f3()}

  // ---------- Fig. 4: what changes when you judge: KL, flips and word use against the noise floor ----------
  function f4(){const el=$('qz-f4');if(!el)return;const W=RD.width(el),narrow=W<520;
    const rows=[['unquantized',null],['int8, per channel',sweep(8,'channel',0)],['int4, group of 64',sweep(4,'group',64)],['int4, per channel',sweep(4,'channel',0)],['int3, group of 64',sweep(3,'group',64)],['int3, per channel',sweep(3,'channel',0)]];
    const nw=D.noise.word_use,lo=Math.min(...nw),hi=Math.max(...nw);
    const pl=narrow?118:150,pr=46,rh=26,pt=22,H=pt+rows.length*rh+30,iw=W-pl-pr,X=v=>pl+(v-0.4)/(0.75-0.4)*iw;let s='';
    s+='<rect x="'+X(lo).toFixed(1)+'" y="'+(pt-6)+'" width="'+(X(hi)-X(lo)).toFixed(1)+'" height="'+(rows.length*rh+6)+'" fill="var(--c4)" fill-opacity=".14"/>';
    s+=T(X(hi),pt-9,narrow?'noise floor (four seed sets)':'noise floor: unquantized, four seed sets',{fs:11,fill:'var(--c4)',a:'end',cls:'halo'});
    for(const v of [0.4,0.5,0.6,0.7]){const x=X(v);s+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(pt-4)+'" y2="'+(pt+rows.length*rh)+'" stroke="var(--line)"/>'+T(x,pt+rows.length*rh+14,f(v,1),{a:'middle',fs:11,fill:'var(--mute)'})}
    s+=T(pl+iw/2,H-3,narrow?'word use, 800 answers':'word use (share of the three words used), 800 answers',{a:'middle',fs:11,fill:'var(--mute)'});
    rows.forEach(([lab,r],i)=>{const y=pt+i*rh+rh/2,v=r?r.word_use:D.base.word_use;s+=T(pl-6,y+4,lab,{a:'end',fs:11.5});
      s+='<line x1="'+X(0.4).toFixed(1)+'" x2="'+X(v).toFixed(1)+'" y1="'+y+'" y2="'+y+'" stroke="var(--c1)" stroke-opacity=".35" stroke-width="2"/><circle cx="'+X(v).toFixed(1)+'" cy="'+y+'" r="4.5" fill="var(--c1)"/>'+T(X(v)+8,y+4,f(v,3),{fs:11,cls:'halo'})});
    el.innerHTML=RD.svg(W,H,'<g class="ltwd">'+s+'</g>','Word use of each quantized robin-sft against the noise floor')}
  if($('qz-f4')){RD.onRender(f4);RD.onResize(f4);f4()}

  // ---------- Fig. 5: a real int4 kernel against bf16, by batch ----------
  function f5(){const el=$('qz-f5');if(!el||!D.bench||!window.LTWD)return;const b=D.bench[0];
    LTWD.draw(el,'lossCurves',{logX:true,logY:true,xRange:[0.8,1300],yRange:[15,6000],xLabel:'tokens multiplied at once (batch)',yLabel:'microseconds per call',
      runs:[{name:'bf16 weights',points:b.points.map(p=>[p[0],p[1]]),color:'var(--c1)'},{name:'int4 weights (groups of 128)',points:b.points.map(p=>[p[0],p[2]]),color:'var(--c3)'}]})}
  if($('qz-f5')){RD.onRender(f5);RD.onResize(f5);f5()}

  // ---------- Fig. 6: the guest's massive activations on the first token, against robin's largest activation ----------
  function f6(){const el=$('qz-f6');if(!el||!D.guest_pos0||!window.LTWD)return;
    LTWD.draw(el,'lossCurves',{logY:true,xRange:[-0.5,23.5],yRange:[1,3000],xLabel:'layer of the guest (Qwen2.5-0.5B-Instruct)',yLabel:'largest |value| into the down matrix',
      hlines:[{y:D.robin_peak,label:'robin-sft, largest anywhere: '+f(D.robin_peak,1)}],
      runs:[{name:'first token of a story',points:D.guest_pos0.map(p=>[p[0],p[1]]),color:'var(--c2)'},
            {name:'every other token',points:D.guest_pos0.map(p=>[p[0],p[2]]),color:'var(--c1)'}]})}
  if($('qz-f6')){RD.onRender(f6);RD.onResize(f6);f6()}

  // ---------- Fig. 7: GPTQ on four weights, column by column (illustrative inputs) ----------
  if($('qz-f7')&&window.QV){
    const R=QV.gptq(),G7=R.G;
    function draw7(i){const el=$('qz-f7'),W=RD.width(el),H=W<520?230:260,pl=40,pr=10,pt=12,pb=34,iw=W-pl-pr,ih=H-pt-pb;
      const lo=-1.125,hi=0.875,Y=v=>pt+(hi-v)/(hi-lo)*ih,X=k=>pl+(k+0.5)*iw/4;let s='';
      for(let v=-1;v<=0.751;v+=0.25){const y=Y(v);s+='<line x1="'+pl+'" x2="'+(pl+iw)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--c4)" stroke-opacity=".45" stroke-dasharray="3 3"/>'+T(pl-5,y+4,(v>0?'+':'')+v.toFixed(2),{a:'end',fs:10.5,fill:'var(--mute)'})}
      const st=R.states[Math.min(i,4)];
      for(let k=0;k<4;k++){const x=X(k);s+=T(x,H-16,'w'+(k+1),{a:'middle',fs:12,w:600})+T(x,H-3,'column '+(k+1),{a:'middle',fs:10.5,fill:'var(--mute)'});
        s+='<circle cx="'+x.toFixed(1)+'" cy="'+Y(G7.w[k]).toFixed(1)+'" r="4" fill="none" stroke="var(--mute)"/>';
        const cur=st.cur[k];
        if(k<st.q.length){s+='<rect class="rd-new" x="'+(x-12).toFixed(1)+'" y="'+(Y(st.q[k])-2).toFixed(1)+'" width="24" height="4" fill="var(--good)"/>'+T(x+16,Y(st.q[k])+4,f(st.q[k],2),{fs:11,fill:'var(--good)',cls:'halo'})}
        else{if(Math.abs(cur-G7.w[k])>1e-9)s+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+Y(G7.w[k]).toFixed(1)+'" y2="'+Y(cur).toFixed(1)+'" stroke="var(--acc)" stroke-width="2"/>';
          s+='<circle class="rd-new" cx="'+x.toFixed(1)+'" cy="'+Y(cur).toFixed(1)+'" r="5" fill="var(--acc)"/>'+T(x+9,Y(cur)+4,f(cur,3),{fs:11,fill:'var(--acc)',cls:'halo'})}
        if(i>=4){const rq=R.rtn[k];s+='<path d="M'+(x-16)+' '+Y(rq).toFixed(1)+'h-6" stroke="var(--bad)" stroke-width="3"/>'}}
      el.innerHTML=RD.svg(W,H,'<g class="ltwd">'+s+'</g>','GPTQ on four weights');
      $('qz-f7cap').textContent=['Grey rings: the four weights as trained. Purple dashed lines: the values a 0.25 step can store.','Column 1 is rounded (green); its error is pushed into the columns not yet rounded (blue moves), most into w2.','w2, moved, now rounds to −0.75 rather than −1.00; its own error moves w3 and w4.','w3 rounds; the last column absorbs what is left.','All four stored. Orange ticks on the left of each column: what round-to-nearest would store.'][Math.min(i,4)]}
    const a7=RD.anim({card:'qz-f7c',ctl:'qz-f7ctl',n:5,list:'qz-f7s',label:'Step',draw:draw7});
    RD.onResize(()=>a7.redraw());
  }

  // ---------- Fig. 8: the methods on robin (held-out loss) ----------
  function f8(){const el=$('qz-f8');if(!el||!D.methods)return;const W=RD.width(el),narrow=W<520;
    const rows=[];D.methods.forEach(m=>{const nm='int'+m.bits+(m.gran==='channel'?' per channel':' group of 64');[['rtn','round to nearest','var(--mute)'],['gptq','GPTQ','var(--c1)'],['awq','AWQ','var(--c3)']].forEach(([k,lab,col],j)=>rows.push({g:nm,lab,col,v:m[k].heldout_loss,first:j===0}))});
    const vmax=Math.max(...rows.map(r=>r.v)),x1=Math.min(3.0,Math.ceil(vmax*10)/10),pl=narrow?96:130,pr=50,rh=19,pt=8;let y=pt,s='';const H=pt+rows.length*rh+D.methods.length*24+30,iw=W-pl-pr,X=v=>pl+(Math.min(v,x1)-1.7)/(x1-1.7)*iw;
    const xb=X(D.base.heldout_loss);
    rows.forEach(r=>{if(r.first){y+=8;s+=T(4,y+11,r.g,{fs:11.5,w:600});y+=16}
      s+=T(pl-6,y+rh/2+4,r.lab,{a:'end',fs:11});s+='<rect x="'+pl+'" y="'+(y+3)+'" width="'+Math.max(1,X(r.v)-pl).toFixed(1)+'" height="'+(rh-6)+'" rx="2" fill="'+r.col+'" fill-opacity=".8"/>'+T(Math.min(X(r.v),pl+iw)+4,y+rh/2+4,f(r.v,4)+(r.v>x1?' ↗':''),{fs:11,cls:'halo'});y+=rh});
    s+='<line x1="'+xb.toFixed(1)+'" x2="'+xb.toFixed(1)+'" y1="'+pt+'" y2="'+y+'" stroke="var(--ink)" stroke-dasharray="4 4"/>'+T(xb+3,y+14,'bf16 '+f(D.base.heldout_loss,3),{fs:11});
    s+=T(pl,H-2,'held-out loss (axis starts at 1.7)',{fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,'<g class="ltwd">'+s+'</g>','Held-out loss of robin-sft under three quantization methods')}
  if($('qz-f8')){RD.onRender(f8);RD.onResize(f8);f8()}

  // ---------- Fig. 9: QAT training curves ----------
  function f9(){const el=$('qz-f9');if(!el||!D.qat||!window.LTWD)return;const pick=D.qat.filter(x=>x.bits===3).concat(D.qat.filter(x=>x.bits===4&&x.qat));
    LTWD.draw(el,'lossCurves',{xLabel:'training step (one epoch of the SFT data)',yLabel:'training loss on answer tokens',
      runs:pick.map(x=>({name:x.qat?('QAT, int'+x.bits+(x.gran==='channel'?' per channel':' groups of 64')):'control (no QAT)',points:x.curve,color:x.qat?(x.bits===3?'var(--c2)':'var(--c3)'):'var(--c1)',dash:x.qat?null:'5 4'}))})}
  if($('qz-f9')){RD.onRender(f9);RD.onResize(f9);f9()}

  // ---------- samples and the pipeline ----------
  function cards(){const el=$('qz-s0');if(!el||!window.LTWD)return;const t=sweep(4,'tensor',0),g=sweep(4,'group',64);
    el.innerHTML='<div id="qz-s0a"></div><div id="qz-s0b" style="margin-top:8px"></div>';
    LTWD.draw($('qz-s0a'),'sampleCard',{model:'robin-sft, int4, one scale per matrix',prompt:'Words: dog, ball, happy',words:['dog','ball','happy'],text:t.lesson0,seed:0,maxChars:520});
    LTWD.draw($('qz-s0b'),'sampleCard',{model:'robin-sft, int4, one scale per 64 weights',prompt:'Words: dog, ball, happy',words:['dog','ball','happy'],text:g.lesson0,seed:0,maxChars:520})}
  if($('qz-s0')){RD.onRender(cards);RD.onResize(cards);cards()}
  function pipe(){const el=$('qz-pipe');if(el&&window.LTWD)LTWD.draw(el,'pipeline',{hl:'quant'})}
  if($('qz-pipe')){RD.onRender(pipe);RD.onResize(pipe);pipe()}
})();
