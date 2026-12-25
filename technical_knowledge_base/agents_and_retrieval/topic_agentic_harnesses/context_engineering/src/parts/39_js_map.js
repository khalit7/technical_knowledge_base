// ---- Aider's repository map (Advanced, A5): real PageRank on mini-SWE-agent's source; three situations as a stepper, four budgets ----
(function(){
  const D=window.HM_DATA;if(!D||!document.getElementById('hm-card'))return;
  const $=id=>document.getElementById(id),esc=RD.esc,T=RD.t;
  const F=D.files.map(f=>f[0]),ORDER=['cold','chat','chat_ident'];
  // the three situations are explained by the step list ol#sx-hm on the left (one item each)
  let sc='cold',bud='1024',all=false;
  const shown=t=>{const s=new Set();t.split('\n').forEach(l=>{if(l.endsWith(':')&&!/^[\s│⋮]/.test(l))s.add(l.slice(0,-1))});return s};
  function draw(){
    const S=D.sc[sc],M=S.maps[bud],inMap=shown(M.text),chat=new Set(S.chat),el=$('hm-bars');
    const mx=Math.max(...ORDER.map(k=>Math.max(...D.sc[k].rank)));
    const idx=F.map((f,i)=>i).filter(i=>S.rank[i]>0).sort((a,b)=>S.rank[b]-S.rank[a]);
    const n=all?idx.length:Math.min(20,idx.length),w=RD.width(el),narrow=w<560,L=narrow?0:250,RW=48;let g='',y=2;
    idx.slice(0,n).forEach(i=>{const f=F[i],r=S.rank[i],c=chat.has(f)?'var(--c3)':(inMap.has(f)?'var(--acc)':'var(--dim)'),mv=S.mentioned.includes(f)||chat.has(f);
      if(narrow){g+=T(0,y+11,esc(f),{fs:11,fill:'var(--ink)',w:mv?600:null});y+=14}else g+=T(0,y+12,esc(f),{fs:11.5,fill:'var(--ink)',w:mv?600:null});
      const x0=L+(narrow?0:6),bw=w-x0-RW;g+='<rect x="'+x0+'" y="'+(y+2)+'" width="'+bw+'" height="11" rx="3" fill="var(--soft)"/><rect x="'+x0+'" y="'+(y+2)+'" width="'+Math.max(1,bw*r/mx).toFixed(1)+'" height="11" rx="2" fill="'+c+'"/>'+T(w-2,y+12,r.toFixed(3),{a:'end',fs:11,fill:'var(--ink)'});
      y+=narrow?17:17});
    el.innerHTML=RD.svg(w,y+2,g,'PageRank of files in the repository map');
    $('hm-all').textContent=all?'Show the top 20 only':'Show all '+idx.length+' ranked files';
    $('hm-text').textContent=M.text;
    $('hm-tok').textContent=' map is '+M.tokens.toLocaleString('en-US')+' tokens ('+M.chars.toLocaleString('en-US')+' characters), '+inMap.size+' files';
  }
  RD.anim({card:'hm-card',ctl:'hm-anim',n:3,ms:5200,label:'Situation',list:'sx-hm',draw:i=>{sc=ORDER[i];draw()}});
  $('hm-bud').addEventListener('change',e=>{bud=e.target.value;draw()});
  $('hm-all').addEventListener('click',()=>{all=!all;draw()});
  ADV.onRender(draw);ADV.onResize(draw);
})();
