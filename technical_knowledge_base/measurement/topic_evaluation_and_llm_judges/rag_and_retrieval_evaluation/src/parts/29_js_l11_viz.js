// ---- Reading tab (lesson 11): wren's figures, drawn from window.L11 (29_js_l11_data.js, written by lesson11/make_data.py).
// Each figure is 2D SVG drawn at its measured width (RD.fig: redrawn on tab render and resize); every number is also in its caption.
(function(){
  const L=window.L11; if(!L) return;
  const esc=RD.esc, NS='http://www.w3.org/2000/svg';
  const svg=(W,H,body,label)=>`<svg class="ev-figsvg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}">${body}</svg>`;
  const T=(x,y,s,o={})=>`<text x="${x}" y="${y}" font-size="${o.fs||12}" fill="${o.c||'var(--ink)'}" text-anchor="${o.a||'start'}"${o.w?` font-weight="${o.w}"`:''}>${esc(s)}</text>`;
  const R=(x,y,w,h,f,o={})=>`<rect x="${x}" y="${y}" width="${Math.max(0,w)}" height="${Math.max(0,h)}" rx="${o.rx==null?2:o.rx}" fill="${f}"${o.s?` stroke="${o.s}" stroke-width="${o.sw||1}"`:''}${o.op?` opacity="${o.op}"`:''}/>`;
  const Ln=(x1,y1,x2,y2,c,o={})=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${o.w||1}"${o.d?` stroke-dasharray="${o.d}"`:''}/>`;
  const vlab={SUPPORT:'supported',CONTRADICT:'contradicted',NEI:'not enough information'};
  const ansVerdict={SUPPORT:'Supported',CONTRADICT:'Contradicted',NEI:'Unable to answer'};

  // Opening: claim 540 or 1270, the three abstracts BM25 put in the prompt, and the answer.
  const open=document.getElementById('wr-open'), mode=document.getElementById('wr-open-mode');
  if(open&&mode){
    const show=q=>{const w=L.worked[q], a=w.answers.bm25;
      open.innerHTML=`<div class="wr-card"><p class="q">Claim ${q}: "${esc(w.claim)}"</p>
<p class="small">SciFact's verdict: <b>${vlab[w.label]}</b></p>
<p class="small" style="margin:6px 0 0">BM25's top 3, the passages in wren's prompt:</p>
<ol class="wr-p">${a.titles.map(t=>`<li>${esc(t)}</li>`).join('')}</ol>
<div class="wr-ans"><b>wren:</b> ${esc(a.answer)}</div>
<p class="small">Graded: <span class="wr-bad">wrong</span> (said ${ansVerdict[a.verdict]}; the verdict is ${vlab[w.label]}).</p></div>`;
      mode.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.c===q));};
    mode.addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(b.dataset.c)});
    show('540');
  }

  // 1. The split: 188 squares in two columns (evidence in the prompt or not), filled when right; the oracle bar below.
  RD.fig('wr-split',(el,W)=>{
    const s=L.split.bm25, o=L.split.oracle, n=s.in_right+s.in_wrong+s.out_right+s.out_wrong;
    const cols=Math.max(8,Math.min(16,Math.floor((W*0.62-20)/14))), sz=Math.min(13,Math.floor((W*0.62-20)/cols)-2), g=sz+2;
    const inN=s.in_right+s.in_wrong, rowsIn=Math.ceil(inN/cols);
    const xIn=6, xOut=xIn+cols*g+28, colsOut=Math.max(3,Math.floor((W-xOut-6)/g));
    let b=T(xIn,14,`Marked abstract in the prompt: ${inN}`,{w:600})+T(xOut,14,`Not in it: ${s.out_right+s.out_wrong}`,{w:600});
    const cell=(x0,i,c,right)=>{const x=x0+(i%c)*g,y=24+Math.floor(i/c)*g;return R(x,y,sz,sz,right?'var(--acc)':'var(--bg)',{s:right?'var(--acc)':'var(--bad)',sw:1.2})};
    for(let i=0;i<inN;i++) b+=cell(xIn,i,cols,i<s.in_right);
    for(let i=0;i<s.out_right+s.out_wrong;i++) b+=cell(xOut,i,colsOut,i<s.out_right);
    let y=24+rowsIn*g+16;
    b+=T(xIn,y,`${s.in_right} right, ${s.in_wrong} wrong`,{c:'var(--mute)'})+T(xOut,y,`${s.out_right} right, ${s.out_wrong} wrong`,{c:'var(--mute)'});
    y+=14; b+=R(xIn,y,12,12,'var(--acc)')+T(xIn+16,y+10,'right',{fs:11.5,c:'var(--mute)'})+R(xIn+60,y,12,12,'var(--bg)',{s:'var(--bad)',sw:1.2})+T(xIn+76,y+10,'wrong',{fs:11.5,c:'var(--mute)'});
    y+=30; const bw=W-12, sc=bw/n;
    b+=T(6,y,`Right answers out of ${n}`,{w:600}); y+=8;
    const bar=(lab,v,yy,c)=>T(6,yy+11,`${lab}: ${v}`,{fs:11.5})+R(6,yy+15,v*sc,14,c)+R(6,yy+15,bw,14,'none',{s:'var(--line)'});
    b+=bar('wren with BM25',s.in_right+s.out_right,y,'var(--acc)'); y+=36;
    b+=bar('oracle context (the marked abstracts)',o.in_right,y,'var(--c2)'); y+=36;
    el.innerHTML=svg(W,y,b,`The split of 188 answerable claims: ${s.in_right} right and ${s.in_wrong} wrong with the evidence in the prompt, ${s.out_right} right and ${s.out_wrong} wrong without; oracle ${o.in_right} right`);
  });

  // 2. Claim 540: BM25's and the hybrid's top 10, marked abstracts highlighted, the prompt's cut at k = 3.
  RD.fig('wr-rank',(el,W)=>{
    const w=L.worked['540'], cw=(W-18)/2, rh=26, m=w.metrics;
    let b='';
    [['BM25','bm25'],['hybrid','hybrid']].forEach(([lab,k],j)=>{
      const x=6+j*(cw+6); b+=T(x,14,lab,{w:700});
      w[k].top.slice(0,10).forEach((d,i)=>{const y=22+i*rh, mk=d[2];
        b+=R(x,y,cw,rh-4,mk?'color-mix(in srgb,var(--acc) 22%,transparent)':'var(--soft)',{s:mk?'var(--acc)':'var(--line)',rx:5});
        b+=T(x+6,y+15,String(i+1),{fs:11.5,w:700,c:mk?'var(--acc)':'var(--mute)'});
        const max=Math.floor((cw-30)/6.1), t=d[1].length>max?d[1].slice(0,max-1)+'…':d[1];
        b+=T(x+24,y+15,t,{fs:11,c:mk?'var(--ink)':'var(--mute)'});
      });
      const ms=m[k]; let y=22+10*rh+16;
      [['hit@3',ms['3'].hit],['recall@3',ms['3'].recall],['precision@3',ms['3'].precision],['reciprocal rank',ms['3'].rr10],['nDCG@10',ms['3'].ndcg10]].forEach(([n,v],i)=>{
        b+=T(x,y+i*16,`${n}: ${(+v).toFixed(3).replace(/\.?0+$/,'')||'0'}`,{fs:11.5});});
    });
    b+=Ln(2,22+3*rh-2,W-2,22+3*rh-2,'var(--bad)',{w:1.5,d:'5 4'})+T(6,22+10*rh+16+5*16+6,'dashed line: the prompt\u2019s cut, k = 3',{fs:11,c:'var(--bad)'});
    el.innerHTML=svg(W,22+10*rh+16+5*16+14,b,'Claim 540: BM25 ranks the marked abstract 7th, the hybrid 3rd');
  });

  // 3. Depth (lines over k = 1, 3, 5, 10) and position (three bars).
  RD.fig('wr-depth',(el,W)=>{
    const D=L.depth, ks=[1,3,5,10], P=L.position;
    const x0=40, x1=W-108, H=200, y0=20, y1=H-26, sx=k=>x0+(ks.indexOf(k))/(ks.length-1)*(x1-x0), sy=v=>y1-(v-40)/(190-40)*(y1-y0);
    let b='';
    [50,100,150].forEach(v=>{b+=Ln(x0,sy(v),x1,sy(v),'var(--line)')+T(x0-6,sy(v)+4,String(v),{fs:10.5,a:'end',c:'var(--mute)'})});
    ks.forEach(k=>{b+=T(sx(k),y1+16,`k = ${k}`,{fs:11,a:'middle',c:'var(--mute)'})});
    const ser=[['evidence in','hit_ans','var(--mute)','of 188'],['answerable right','right_ans','var(--acc)','of 188'],['no-info right','right_nei','var(--bad)','of 112']];
    ser.forEach(([lab,key,c])=>{
      b+=`<polyline fill="none" stroke="${c}" stroke-width="2.2" points="${ks.map(k=>`${sx(k)},${sy(D[k][key])}`).join(' ')}"/>`;
      ks.forEach(k=>{b+=`<circle cx="${sx(k)}" cy="${sy(D[k][key])}" r="3.5" fill="${c}"/>`;b+=T(sx(k),sy(D[k][key])-7,String(D[k][key]),{fs:10.5,a:'middle',c})});
      b+=T(x1+8,sy(D[10][key])+4,lab,{fs:10.5,c,w:600});
    });
    let y=H+14; b+=T(6,y,'Marked abstract 1st, 2nd or 3rd: right, of 188',{w:600,fs:12}); y+=8;
    const bw=W-60;
    [1,2,3].forEach((p,i)=>{const yy=y+i*22, v=P[p].right;
      b+=T(6,yy+13,`pos ${p}`,{fs:11.5,c:'var(--mute)'})+R(50,yy,bw*v/188,16,'var(--acc)')+R(50,yy,bw,16,'none',{s:'var(--line)'})+T(54,yy+12,String(v),{fs:11.5,c:'var(--bg)',w:700});});
    y+=3*22+4;
    el.innerHTML=svg(W,y,b,'Depth: evidence found and answers right as k grows; position: 132, 121, 120 right');
  });

  // 4. Claim 1270: passage 1's sentence, the answer, the judge's statements.
  const ff=document.getElementById('wr-faith');
  if(ff){const w=L.worked['1270'], st=L.judged['wren-1270'], a=w.answers.bm25;
    const chip={supported:['s','supported'],contradicted:['c','contradicted'],not_in_passages:['n','not in the passages']};
    ff.innerHTML=`<div class="wr-card"><p class="q">Claim 1270 (verdict: contradicted)</p>
<p class="small">Passage 1, the marked abstract: "${esc(w.bm25.top[0][1])}...", which says <span class="wr-quote">"Self-harm rates were more than ten times higher in female prisoners than in male inmates"</span>.</p>
<div class="wr-ans"><b>wren:</b> ${esc(a.answer)}</div>
<p class="small" style="margin:8px 0 2px"><b>The judge's statements</b></p>
<ul class="wr-claims">${st.map(c=>`<li><span class="wr-chip ${chip[c.verdict][0]}">${chip[c.verdict][1]}</span>${esc(c.claim)}${c.passages.length?` <span class="small">(passage ${c.passages.join(', ')})</span>`:''}</li>`).join('')}</ul>
<p class="small">Faithfulness: ${st.filter(c=>c.verdict==='supported').length}/${st.length}. Graded against the verdict: <span class="wr-bad">wrong</span>.</p></div>`;}

  // 5. Faithful x right: four tiles sized by count.
  RD.fig('wr-fxr',(el,W)=>{
    const x=L.wren_judge.faithful_x_right, get=(f,r)=>x[`${f?'faithful':'unfaithful'}_${r?'right':'wrong'}`];
    const v=[[get(1,1),get(1,0)],[get(0,1),get(0,0)]], lw=86, cw=(W-lw-12)/2, ch=70;
    let b=T(lw+cw/2,14,'right',{a:'middle',w:600})+T(lw+cw*1.5+6,14,'wrong',{a:'middle',w:600});
    ['fully faithful','not faithful'].forEach((r,i)=>{b+=T(4,24+i*(ch+6)+ch/2+4,r,{fs:11.5,w:600});
      [0,1].forEach(j=>{const n=v[i][j], xx=lw+j*(cw+6), yy=22+i*(ch+6), good=(i===0&&j===0)||(i===1&&j===1);
        b+=R(xx,yy,cw,ch,good?'var(--soft)':'color-mix(in srgb,var(--c4) 16%,transparent)',{s:'var(--line)',rx:8});
        b+=T(xx+cw/2,yy+34,String(n),{fs:22,a:'middle',w:700});
        b+=T(xx+cw/2,yy+54,(i===0&&j===1)?'sourced but wrong':(i===1&&j===0)?'right, not sourced':'',{fs:10.5,a:'middle',c:'var(--mute)'});});});
    el.innerHTML=svg(W,22+2*(ch+6)+4,b,`Faithful and right ${v[0][0]}, faithful and wrong ${v[0][1]}, unfaithful and right ${v[1][0]}, unfaithful and wrong ${v[1][1]}`);
  });

  // 6. Context precision on claim 540 (hybrid), then the judge against the marks on 450 passages.
  RD.fig('wr-ctx',(el,W)=>{
    const w=L.worked['540'], rel=L.judged_relevant['wrenh-540'], top=w.hybrid.top.slice(0,3), rh=28;
    let b=T(6,14,'Claim 540, the hybrid\u2019s three passages',{w:600}), y=22;
    const max=Math.floor((W-150)/6.1);
    top.forEach((d,i)=>{const t=d[1].length>max?d[1].slice(0,max-1)+'…':d[1];
      b+=R(6,y,W-12,rh-4,'var(--soft)',{s:'var(--line)',rx:5})+T(12,y+16,`${i+1}  ${t}`,{fs:11});
      b+=T(W-80,y+16,rel[i]?'judge: yes':'judge: no',{fs:11,a:'end',w:600,c:rel[i]?'var(--good)':'var(--mute)'});
      b+=T(W-12,y+16,d[2]?'marked':'',{fs:11,a:'end',w:600,c:'var(--acc)'}); y+=rh;});
    y+=6; b+=T(6,y+10,'Context precision: 0.833 judged, 0.333 from the marks',{fs:11.5,c:'var(--mute)'}); y+=30;
    const m=L.wren_judge.relevance_judge_vs_label; b+=T(6,y,'All 450 passages of 150 answers',{w:600}); y+=8;
    const lw=120, cw=(W-lw-12)/2, ch=46;
    b+=T(lw+cw/2,y+12,'marked',{a:'middle',fs:11.5,w:600})+T(lw+cw*1.5+6,y+12,'not marked',{a:'middle',fs:11.5,w:600}); y+=18;
    const cells=[[m['judge rel / label rel'],m['judge rel / label not']],[m['judge not / label rel'],m['judge not / label not']]];
    ['judge: relevant','judge: not'].forEach((r,i)=>{b+=T(6,y+i*(ch+6)+ch/2+4,r,{fs:11.5,w:600});
      [0,1].forEach(j=>{const xx=lw+j*(cw+6),yy=y+i*(ch+6);b+=R(xx,yy,cw,ch,i===j?'var(--soft)':'color-mix(in srgb,var(--c4) 16%,transparent)',{s:'var(--line)',rx:8})+T(xx+cw/2,yy+29,String(cells[i][j]),{fs:18,a:'middle',w:700});});});
    y+=2*(ch+6);
    el.innerHTML=svg(W,y+4,b,'Context precision for claim 540 and the judge against the marks');
  });

  // 8. Judge and NLI against RAGTruth's spans.
  RD.fig('wr-agree',(el,W)=>{
    const r=L.ragtruth.rt, bw=W-140;
    let b='', y=8;
    [['Claude judge',r.judge],['NLI (deberta-v3)',r.nli]].forEach(([lab,m])=>{
      b+=T(6,y+12,lab,{w:700}); y+=20;
      [['answers with marked spans: flagged',m.tp,m.tp+m.fn,'var(--acc)'],['clean answers: flagged',m.fp,m.fp+m.tn,'var(--bad)']].forEach(([l,v,n,c])=>{
        b+=T(6,y+12,l,{fs:11,c:'var(--mute)'}); y+=16;
        b+=R(6,y,bw*v/n,16,c)+R(6,y,bw,16,'none',{s:'var(--line)'})+T(bw+12,y+12,`${v} of ${n}`,{fs:11.5,w:600}); y+=24;});
      b+=T(6,y+8,`sensitivity ${m.sens.toFixed(3)}, specificity ${m.spec.toFixed(3)}, J ${m.J.toFixed(3)}`,{fs:11,c:'var(--mute)'}); y+=22;});
    el.innerHTML=svg(W,y,b,'Judge: 68 of 70 marked flagged, 32 of 70 clean flagged; NLI: 70 of 70 and 56 of 70');
  });

  // 10. Forest plot: hybrid minus BM25, paired, with 95% intervals.
  RD.fig('wr-cmp',(el,W)=>{
    const c=L.compare, rows=[['nDCG@10, 300 claims',c.ndcg10_all],['hit@3, 188 answerable',c.hit3_ans],['right, 188 answerable',c.right_ans],['right, all 300',c.right_all]];
    const lo=-0.06, hi=0.14, x0=10, x1=W-10, sx=v=>x0+(v-lo)/(hi-lo)*(x1-x0), rh=50;
    let b=Ln(sx(0),8,sx(0),8+rows.length*rh,'var(--mute)',{d:'3 3'})+T(sx(0),8+rows.length*rh+14,'0 (no change)',{fs:10.5,a:'middle',c:'var(--mute)'});
    [-0.05,0.05,0.1].forEach(v=>{b+=T(sx(v),8+rows.length*rh+14,(v>0?'+':'\u2212')+Math.abs(v).toFixed(2),{fs:10.5,a:'middle',c:'var(--mute)'})});
    rows.forEach(([lab,[d,[a,z],up,dn]],i)=>{const y=8+i*rh, ok=a>0||z<0;
      b+=T(x0,y+12,`${lab}: ${d>=0?'+':'\u2212'}${Math.abs(d).toFixed(3)}  (${up} better, ${dn} worse)`,{fs:11.5,w:600});
      b+=Ln(sx(a),y+28,sx(z),y+28,ok?'var(--acc)':'var(--mute)',{w:2.5})+`<circle cx="${sx(d)}" cy="${y+28}" r="5" fill="${ok?'var(--acc)':'var(--bg)'}" stroke="${ok?'var(--acc)':'var(--mute)'}" stroke-width="2"/>`;});
    el.innerHTML=svg(W,8+rows.length*rh+22,b,'Hybrid minus BM25 with paired 95% intervals');
  });
})();
