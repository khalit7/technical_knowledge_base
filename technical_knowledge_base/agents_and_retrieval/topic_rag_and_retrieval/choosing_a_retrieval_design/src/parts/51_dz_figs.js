// ---- the page's three figures ----
(function(){
const $=id=>document.getElementById(id);if(!$('dz-f1'))return;
// Fig. 1: where the evidence is lost (runs/out.json, "steps"; the sum of the losses is checked by check_numbers.py)
(function(){const S=[['The claims',188,''],['in the first 100',187,'search by words and meaning, merged: loses 1'],['in the 10 reranked',183,'below place ten: loses 4'],['in the prompt',176,'the reranker puts it fourth to tenth: loses 7'],['right verdict',148,'wren reads: loses 28'],['with exact quote',127,'a program checks the quote: 21 are not exact, or from another text']];
  $('dz-f1').innerHTML='<div class="dz-h">The chain</div><div class="dz-boxes">'+[['before','text out, cut, index'],['each question','search, merge, rerank, answer'],['all the time','fresh, allowed, fast, judged']].map(b=>'<span><small>'+b[0]+'</small>'+b[1]+'</span>').join('')+'</div><div class="dz-h">Claims with their evidence still there, of 188</div><div class="dz-fun">'+S.map((s,i)=>'<span>'+s[0]+'</span><span class="b'+(i>3?' r':'')+'"><i style="width:'+100*s[1]/188+'%"></i></span><span class="v">'+s[1]+'</span>'+(s[2]?'<span class="l">'+s[2]+'</span>':'')).join('')+'</div>'})();
// Fig. 2: claim 48, question by question
(function(){const Q=[['In the library, as text?','yes'],['Whole, in one passage?','yes'],['In the first list?','yes'],['Among the three handed over?','no'],['Used rightly, once handed over?','no']];
  const E=['<p><b>Claim:</b> &ldquo;A total of 1,000 people in the UK are asymptomatic carriers of vCJD infection.&rdquo;</p><p><b>Right:</b> Contradicted. <b>wren:</b> &ldquo;Unable to answer&rdquo;, no passage, no quote.</p>',
  '<p>&ldquo;Of the 32,441 appendix samples 16 were positive for abnormal PrP, indicating an overall prevalence of 493 per million population (95% confidence interval 282 to 801 per million).&rdquo;</p>',
  '<p>One abstract is one passage: the sentence stands there with its study around it.</p>',
  '<p>Place by words: <b>1</b>. Place by meaning: <b>147</b>. Place in the merged list: <b>6</b>.</p>',
  '<p>Place after the reranker: <b>4</b>. Handed over: places 1 to 3. One place short.</p>',
  '<p>Handed over as the first of three: &ldquo;Unable to answer&rdquo;.</p><p>Handed over alone: &ldquo;The claim states 1,000 people, while the passage indicates a prevalence of 493 per million, which is lower than the claim.&rdquo; Verdict: Contradicted.</p>'];
  RD.anim({card:'dz-f2c',ctl:'dz-f2k',n:6,ms:6500,list:'sx-dz2',label:'The questions, one after the other',draw:i=>{$('dz-f2').innerHTML='<div class="dz-q">'+Q.map((q,j)=>'<div class="'+(j===i-1?'now':'')+(j>i-1?' off':'')+'"><span>'+(j+1)+'. '+q[0]+'</span><b class="'+(j>i-1?'':q[1]==='yes'?'y':'x')+'">'+(j>i-1?'?':q[1])+'</b></div>').join('')+'</div><div class="dz-ev">'+E[i]+'</div>'}})})();
// Fig. 3: the difference that each step made, with its range (DZD, written by mk_rows.py)
(function(){let m='300';const el=$('dz-f3');
  const draw=()=>{const D=window.DZD,W=Math.min(560,RD.width(el)),l=Math.min(130,W*.36),rh=30,H=D.length*rh+64,lo=-78,hi=56,X=v=>l+8+(v-lo)/(hi-lo)*(W-l-16);let s='';
    [-60,-40,-20,0,20,40].forEach(v=>{s+='<line x1="'+X(v)+'" x2="'+X(v)+'" y1="6" y2="'+(H-38)+'" stroke="'+(v?'var(--line)':'var(--mute)')+'"/>'+RD.t(X(v),H-22,(v>0?'+':v<0?'\u2212':'')+Math.abs(v),{fs:12,a:'middle',fill:'var(--mute)'})});
    D.forEach((d,i)=>{const y=6+rh*(i+.5)+(i>4?8:0)+(i>6?8:0)-3,[v,a,b]=d[m],c=a>0?'var(--good)':b<0?'var(--bad)':'var(--dim)',k=a>0||b<0?c:'var(--mute)';
      if(i===5||i===7)s+='<line x1="0" x2="'+W+'" y1="'+(y-rh/2-1)+'" y2="'+(y-rh/2-1)+'" stroke="var(--line)" stroke-dasharray="4 3"/>';
      s+=RD.t(0,y+4,d.n,{fs:12.5,fill:'var(--ink)',w:i===5||i===6?650:0})+'<line x1="'+X(a)+'" x2="'+X(b)+'" y1="'+y+'" y2="'+y+'" stroke="'+k+'" stroke-width="3" stroke-linecap="round"/><circle cx="'+X(v)+'" cy="'+y+'" r="5" fill="'+k+'"/>'});
    s+=RD.t(l+(W-l)/2,H-5,'right answers gained, of every 100',{fs:12,a:'middle',fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Difference in right answers for eleven steps, with 95% ranges; the numbers stand in the tables of this section')};
  RD.seg($('dz-f3s'),v=>{m=v;draw()});draw();RD.onRender(draw);RD.onResize(draw)})();
})();
