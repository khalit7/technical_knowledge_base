// ---- the lesson's own figures (data: window.CM, written by build_lesson.py): windows as stacks of messages before and after, the round of a compaction step by step, results, the four ways as lines ----
(function(){
  const D=window.CM,$=id=>document.getElementById(id),esc=RD.esc,fmt=n=>Number(n).toLocaleString('en-US');
  const COL={front:'var(--c6)',task:'var(--c4)',model:'var(--c1)',result:'var(--c5)',gone:'var(--mute)',new:'var(--good)'};
  const cut=(s,px,fs)=>{const n=Math.floor(px/(fs*.56));return s.length>n?s.slice(0,Math.max(1,n-1))+'…':s};
  // one window: blocks from top to bottom, height by tokens (at least 16 px); returns svg and height
  function stack(x,w,items,o){o=o||{};const S=o.scale||.034;let y=o.y||0,g='';
    items.forEach(m=>{const h=Math.max(18,m.t*S),c=m.fresh?COL.new:COL[m.k],off=m.off;
      g+='<g'+(m.fresh&&o.fresh?' class="rd-new"':'')+'><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+(h-2)+'" rx="3" fill="'+(off?'none':'color-mix(in srgb,'+c+' 24%,var(--card))')+'" stroke="'+(off?'var(--line)':c)+'"'+(off?' stroke-dasharray="3 3"':'')+'/>';
      if(h>=15){const t=off?'deleted':fmt(m.t);g+=RD.t(x+6,y+12,esc(cut(m.n,w-14-t.length*6.4,11)),{fs:11,fill:off?'var(--mute)':'var(--ink)'})+RD.t(x+w-5,y+12,t,{fs:10.5,a:'end',fill:'var(--mute)'})}
      g+='</g>';y+=h});
    return [g,y]}
  const sum=a=>a.reduce((s,m)=>s+(m.off?0:m.t),0);
  // two windows side by side: before and after
  function pair(id,after,label){const el=$(id);if(!el)return;const f=()=>{const w=RD.width(el),gap=34,cw=(w-gap)/2,B=after==='notes'?D.notesBefore:D.before,A=D.after[after],bt=after==='notes'?D.notesBeforeTokens:D.beforeTokens;
      const a=stack(0,cw,B,{y:24}),b=stack(cw+gap,cw,A,{y:24}),h=Math.max(a[1],b[1])+4,m=24+Math.min(a[1],b[1])/2;
      el.innerHTML=RD.svg(w,h,RD.t(0,13,'before: '+fmt(bt)+' tokens',{fs:12.5,w:600,fill:'var(--ink)'})+RD.t(cw+gap,13,'after: '+fmt(D.afterTokens[after]),{fs:12.5,w:600,fill:'var(--ink)'})+a[0]+b[0]+'<path d="M'+(cw+7)+' '+m+'h'+(gap-16)+'m-6 -5l6 5l-6 5" stroke="var(--mute)" stroke-width="2" fill="none"/>',label)};
    f();RD.onRender(f);RD.onResize(f)}
  pair('cm-fig-drop','drop','The window before and after old results are left out');pair('cm-fig-notes','notes','The window before and after, with notes');pair('cm-fig-fresh','fresh','The window before, and that of a fresh start');
  // the round of a compaction
  if($('cm-cp-card')){const el=$('cm-cp-fig'),B=D.before,K=D.keep,n=B.length;
    const ask={k:'new',n:'program: “write a summary”',t:D.askTokens,fresh:1},sm={k:'model',n:'model: the summary',t:D.sumTokens,fresh:1},put={k:'model',n:'the summary, as a message',t:D.putTokens,fresh:1};
    const ST=[()=>[B],()=>[B.slice(0,n-K).concat([ask]),'sent to the model'],()=>[B.slice(0,n-K).concat([{...ask,fresh:0},sm]),'the model writes'],()=>[B.map((m,i)=>i>1&&i<n-K?{...m,off:1}:m),'the program deletes'],()=>[D.after.compact.map(m=>m.n===D.sumName?{...m,fresh:1}:m),'the new window']];
    const draw=i=>{const w=Math.min(RD.width(el),460),[items,cap]=ST[i](),s=stack(0,w,items,{y:24,fresh:true}),full=stack(0,w,B.slice(0,n-K).concat([ask,sm]),{y:24})[1];
      const tk=i===0?D.beforeTokens:i===1?D.reqTokens:i===2?D.reqTokens+D.sumTokens:D.afterTokens.compact;
      el.innerHTML=RD.svg(w,Math.max(full,stack(0,w,B,{y:24})[1])+4,RD.t(0,13,(cap?cap+': ':'before: ')+fmt(tk)+' tokens',{fs:12.5,w:600,fill:'var(--ink)'})+s[0],'Step '+(i+1)+' of the compaction')};
    RD.anim({card:'cm-cp-card',ctl:'cm-cp-ctl',n:ST.length,draw,ms:4600,label:'Step of the compaction',list:'sx-cmcp'});RD.onResize(()=>draw(+$('cm-cp-ctl-s').value))}
  // tries solved, of 230, with ranges
  function bars(id,rows,label){const el=$(id);if(!el)return;const f=()=>{const w=RD.width(el),L=Math.min(170,w*.4),R=74,bw=w-L-R;let y=4,g='';
      rows.forEach(r=>{const c=r.c||'var(--c1)';g+=RD.t(0,y+16,esc(r.n),{fs:13,w:r.b?600:400,fill:'var(--ink)'})+(r.d?RD.t(0,y+30,esc(r.d),{fs:11,fill:'var(--mute)'}):'');
        g+='<rect x="'+L+'" y="'+(y+3)+'" width="'+bw+'" height="18" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(y+3)+'" width="'+(bw*r.v/r.max)+'" height="18" rx="4" fill="'+c+'"/>'+RD.t(w-2,y+17,r.t,{a:'end',fs:12,fill:'var(--ink)'});y+=r.d?40:30});
      el.innerHTML=RD.svg(w,y,g,label)};f();RD.onRender(f);RD.onResize(f)}
  bars('cm-fig-res',D.res,'Tries solved in each way, of 230');
  // the running try: size of the window at each reply, four ways
  (function(){const el=$('cm-fig-saw');if(!el)return;const f=()=>{const w=RD.width(el),L=40,H=96,top=22,bw=w-L-8,max=8000,N=Math.max(...D.saw.map(s=>s.v.length));let g='',y0=0;
      D.saw.forEach(s=>{const y=v=>y0+top+H*(1-Math.min(v,max)/max),bx=i=>L+bw*i/N,cw=Math.max(2,bw/N-2);
        g+=RD.t(0,y0+13,esc(s.n),{fs:12.5,w:600,fill:'var(--ink)'})+RD.t(w-2,y0+13,esc(s.e),{fs:11.5,a:'end',fill:s.ok?'var(--good)':'var(--bad)'});
        [[8000,'8,000'],[6000,'6,000']].forEach(([v,t])=>{g+='<line x1="'+L+'" x2="'+(w-8)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="'+(v===8000?'var(--bad)':'var(--mute)')+'" stroke-dasharray="4 3"/>'+RD.t(L-5,y(v)+4,t,{fs:10.5,a:'end',fill:'var(--mute)'})});
        s.v.forEach((v,i)=>{g+='<rect x="'+bx(i)+'" y="'+y(v)+'" width="'+cw+'" height="'+(y(0)-y(v))+'" fill="'+(i<D.shared?'var(--line)':s.cut.includes(i)?'var(--good)':'var(--c1)')+'" stroke="'+(i<D.shared?'var(--mute)':'none')+'" stroke-width=".6"/>'});y0+=top+H+16});
      el.innerHTML=RD.svg(w,y0-6,g,'Size of the window at each reply, for the ways to go on')};f();RD.onRender(f);RD.onResize(f)})();
})();
