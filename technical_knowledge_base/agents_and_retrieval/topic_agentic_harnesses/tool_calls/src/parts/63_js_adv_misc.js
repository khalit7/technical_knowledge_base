// ---- Advanced, A8 and A9: parallel-call bars, the streamed run on a time axis, the interrupt ----
(function(){
  const H=window.HB; if(!H)return; const esc=RD.esc;
  // parallel bars: stacked share of replies with 1, 2, 3+ calls
  const pb=document.getElementById('hb-par-bars');
  if(pb&&H.par){
    const col=['var(--c1)','var(--c2)','var(--c4)'];
    HBV.hbars(pb,H.par.rows.map(r=>({label:r[0],max:1,segs:[1,2,3].map((k,i)=>({v:r[k]/(r[1]+r[2]+r[3]),c:col[i],t:r[k]+' replies with '+(k===3?'3 or more':k)+' calls'})),right:(r[2]+r[3])+' of '+(r[1]+r[2]+r[3])})),
      {max:1,label:'Replies by number of tool calls',legend:[[col[0],'one call'],[col[1],'two'],[col[2],'three or more; the number is replies with several calls']]});
  }
  // the streamed run
  const host=document.getElementById('hb-strm-svg');
  function drawStream(){
    if(!host||!H.cc||!H.cc.stream)return;
    const C=H.cc.stream, w=RD.width(host), L=Math.min(150,w*0.3), R=10, top=18, rowH=30;
    const tmax=Math.max(...C.map(c=>Math.max(c.end||0,...c.blocks.map(b=>b.result||0))))+500;
    const x=t=>L+(w-L-R)*t/tmax;
    let g='';
    for(let s=0;s<=tmax;s+=5000){g+='<line x1="'+x(s)+'" x2="'+x(s)+'" y1="'+(top-6)+'" y2="'+(top+C.length*rowH)+'" stroke="var(--line)"/>'+RD.t(x(s),top-8,(s/1000)+' s',{a:'middle',fs:10,fill:'var(--mute)'})}
    C.forEach((c,i)=>{const y=top+i*rowH+6;
      const label=c.blocks.filter(b=>b.kind==='tool_use').map(b=>b.name).join(', ')||'final answer';
      g+=RD.t(4,y+12,'call '+(i+1)+': '+esc(label),{fs:11});
      g+='<rect x="'+x(c.start)+'" y="'+y+'" width="'+Math.max(2,x(c.end)-x(c.start))+'" height="16" rx="3" fill="var(--acc2)" stroke="var(--acc)"/>';
      const tb=c.blocks.filter(b=>b.kind==='tool_use');
      tb.forEach((b,j)=>{g+='<rect x="'+x(b.start)+'" y="'+(y+3)+'" width="'+Math.max(2,x(b.stop)-x(b.start)-(j<tb.length-1?1.5:0))+'" height="10" rx="2" fill="'+(j%2?'var(--c4)':'var(--c1)')+'"><title>'+esc(b.name)+' arguments streaming: '+b.deltas+' input_json_delta events</title></rect>'});
      tb.forEach(b=>{
        if(b.result)g+='<circle cx="'+x(b.result)+'" cy="'+(y+8)+'" r="4.5" fill="var(--c3)" stroke="var(--bg)"><title>result of '+esc(b.name)+' at '+(b.result/1000).toFixed(2)+' s</title></circle>';
      });
    });
    host.innerHTML=RD.svg(w,top+C.length*rowH+6,g,'Timeline of a streamed Claude Code run');
  }
  if(host){ADV.onRender(drawStream);ADV.onResize(drawStream);drawStream()}
  // the interrupt
  const ib=document.getElementById('hb-intr-body');
  if(ib&&H.cc&&H.cc.interrupt){
    const rows=H.cc.interrupt, task=rows.filter(r=>r.phase==='task'), fol=rows.filter(r=>r.phase==='follow');
    const show=r=>{const m=r.msg;
      if(r.class==='HarnessEvent')return '<tr><td class="num">'+r.t.toFixed(2)+' s</td><td><b>our script</b></td><td><code>client.interrupt()</code></td></tr>';
      if(r.class==='ResultMessage')return '<tr><td class="num">'+r.t.toFixed(2)+' s</td><td>result</td><td><code>subtype: "'+esc(m.subtype)+'"</code>, <code>is_error: '+m.is_error+'</code>, '+m.num_turns+' turns</td></tr>';
      const c=(m.content||[])[0]||{}; let what='';
      if(c.thinking!==undefined)what='(thinking)';else if(c.name)what='tool call <code>'+esc(c.name)+'</code> '+esc(JSON.stringify(c.input));
      else if(c.tool_use_id)what='tool result for that call, <code>is_error: '+c.is_error+'</code>: "'+esc(String(c.content))+'"';
      else if(c.text!==undefined)what='"'+esc(c.text)+'"';
      return '<tr><td class="num">'+r.t.toFixed(2)+' s</td><td>'+(r.class==='UserMessage'?'written by Claude Code':'model')+'</td><td>'+what+'</td></tr>'};
    ib.innerHTML='<div class="tw"><table><thead><tr><th class="num">Time</th><th>From</th><th>What</th></tr></thead><tbody>'+task.map(show).join('')+'</tbody></table></div>';
  }
})();
// ---- A7: the action boundary (HB.boundary) ----
(function(){
  const H=window.HB,X=H&&H.boundary,el=document.getElementById('hb-bnd-bars'); if(!X||!el)return; const esc=RD.esc;
  const rows=[['turn1|nostop','Text protocol, turn 1, no stop sequence'],['turn1|stop','Text protocol, turn 1, stop sequence'],['turn2|nostop','Text protocol, turn 2, no stop sequence'],['turn2|stop','Text protocol, turn 2, stop sequence']];
  const B=X.B, nb=B.length, nu=B.filter(b=>b.user).length, nc=B.filter(b=>b.user&&b.call).length, nr=B.filter(b=>b.resp).length;
  const br=rows.filter(r=>X.A[r[0]]).map(([k,lab])=>{const a=X.A[k];return {label:lab,segs:[{v:a.past/a.n,c:'var(--bad)',t:a.past+' of '+a.n}],right:a.past+' of '+a.n}});
  if(nb)br.push({label:'Native template, continued past <|im_end|>',segs:[{v:nu/nb,c:'var(--bad)',t:nu+' of '+nb}],right:nu+' of '+nb});
  HBV.hbars(el,br,{max:1,label:'Samples in which the model wrote past its action'});
  const tot=Object.values(X.A).reduce((s,a)=>s+a.n,0), past=Object.values(X.A).reduce((s,a)=>s+a.past,0);
  const ex=X.example;
  const ww=document.getElementById('hb-bnd-warn');if(ww&&ex)ww.innerHTML='<pre class="hb-code">'+esc(ex.text)+'</pre>';
})();
