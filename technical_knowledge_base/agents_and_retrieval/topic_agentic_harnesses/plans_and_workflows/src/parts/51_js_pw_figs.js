// ---- the lesson's own figures: the fixed path, path against loop, six shapes, the plan in the window, bars (data: window.PW, written by build_lesson.py) ----
(function(){
  const D=window.PW, esc=RD.esc, $=id=>document.getElementById(id);
  const say=(c,k,t)=>'<div class="pw-say'+(c?' '+c:'')+'"><span class="k">'+k+'</span><pre>'+esc(t)+'</pre></div>';
  const defs='<defs><marker id="pw-ah" viewBox="0 0 8 8" refX="6.5" refY="4" markerWidth="8" markerHeight="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>';
  // a graph: nodes {id:[x 0..1, y px, label, kind]}, arrows [from, to, who, label, bend]; kind m: the model writes here, p: the program works here, e: end
  const K={m:'var(--c1)',p:'var(--mute)',e:'var(--good)',u:'var(--c4)'};
  function graph(w,h,N,A,label){
    const narrow=w<400,bw=narrow?78:98,bh=34,X=x=>bw/2+4+x*(w-bw-8);let g=defs;
    A.forEach(([a,b,who,t,bend])=>{const p=N[a],q=N[b];let x1=X(p[0]),y1=p[1],x2=X(q[0]),y2=q[1],d,tx,ty;
      if(bend){const dn=y2>y1?1:-1,s=bend;d='M'+(x1+s*bw/2)+' '+y1+' C'+(x1+s*(bw/2+44))+' '+y1+' '+(x2+s*(bw/2+44))+' '+y2+' '+(x2+s*(bw/2+5))+' '+y2;tx=(x1+x2)/2+s*(bw/2+38);ty=(y1+y2)/2+4}
      else{const dy=y2-y1;y1+=Math.sign(dy)*bh/2;y2-=Math.sign(dy)*(bh/2+5);d='M'+x1+' '+y1+' L'+x2+' '+y2;tx=(x1+x2)/2+8;ty=(y1+y2)/2+4}
      g+='<path d="'+d+'" fill="none" stroke="'+(who==='m'?'var(--c1)':'var(--mute)')+'" stroke-width="'+(who==='m'?3:2.2)+'"'+(who==='m'?' stroke-dasharray="6 4"':'')+' marker-end="url(#pw-ah)"/>';
      if(t){const an=bend?(bend>0?'start':'end'):'start';g+=RD.t(bend?tx-bend*(narrow?-4:0):tx,ty,t,{fs:12,fill:'var(--ink)',a:an})}});
    Object.values(N).forEach(([x,y,t,k])=>{const c=K[k];g+='<rect x="'+(X(x)-bw/2)+'" y="'+(y-bh/2)+'" width="'+bw+'" height="'+bh+'" rx="'+(k==='e'?17:8)+'" fill="color-mix(in srgb,'+c+' 14%,var(--card))" stroke="'+c+'"/>'+RD.t(X(x),y+4.5,t,{a:'middle',fs:narrow?11.5:13,w:600,fill:'var(--ink)'})});
    return RD.svg(w,h,g,label)}
  const M=.5,S=[
    ['Chain with a check',{a:[M,24,'task','u'],b:[M,98,'find','m'],g:[M,172,'file exists?','p'],c:[M,246,'change','m'],t:[M,320,'test','p'],x:[1,172,'stop','e']},[['a','b','p'],['b','g','p'],['g','c','p','yes'],['c','t','p'],['g','x','p','',0]]],
    ['Choice of path',{a:[M,24,'task','u'],r:[M,98,'which kind?','m'],b:[.12,190,'path: bug','p'],c:[.88,190,'path: feature','p'],t:[M,300,'end','e']},[['a','r','p'],['r','b','m','','' ],['r','c','m'],['b','t','p'],['c','t','p']]],
    ['Side by side',{a:[M,24,'task','u'],b:[0,140,'rounding?','m'],c:[M,140,'count?','m'],d:[1,140,'date?','m'],t:[M,256,'put together','p'],e:[M,322,'end','e']},[['a','b','p'],['a','c','p'],['a','d','p'],['b','t','p'],['c','t','p'],['d','t','p'],['t','e','p']]],
    ['Handing out',{a:[M,24,'task','u'],o:[M,92,'list the parts','m'],b:[0,180,'part 1','m'],c:[M,180,'part 2','m'],d:[1,180,'part ...','m'],t:[M,262,'put together','m'],e:[M,326,'end','e']},[['a','o','p'],['o','b','m'],['o','c','m'],['o','d','m'],['b','t','p'],['c','t','p'],['d','t','p'],['t','e','p']]],
    ['Check and send back',{a:[M,24,'task','u'],c:[M,110,'change','m'],t:[M,206,'test','p'],e:[M,302,'end','e']},[['a','c','p'],['c','t','p'],['t','e','p','passed'],['t','c','p','not yet',1]]],
    ['The loop',{a:[M,24,'task','u'],m:[M,120,'model','m'],b:[0,232,'read','p'],c:[M,232,'change','p'],d:[1,232,'run','p'],e:[1,120,'end','e']},[['a','m','p'],['m','b','m'],['m','c','m'],['m','d','m'],['m','e','m','',0]]]];
  const pat=i=>{const el=$('pw-pat-fig'),w=RD.width(el);let [n,N,A]=S[i];
    let s=graph(w,350,N,A.filter(a=>!(N[a[0]][1]===N[a[1]][1])),n);
    // arrows between two boxes on one line
    const narrow=w<400,bw=narrow?78:98,X=x=>bw/2+4+x*(w-bw-8);let extra='';A.filter(a=>N[a[0]][1]===N[a[1]][1]).forEach(([a,b,who])=>{const y=N[a][1];extra+='<path d="M'+(X(N[a][0])+bw/2)+' '+y+'H'+(X(N[b][0])-bw/2-5)+'" stroke="'+(who==='m'?'var(--c1)':'var(--mute)')+'" stroke-width="'+(who==='m'?3:2.2)+'"'+(who==='m'?' stroke-dasharray="6 4"':'')+' fill="none" marker-end="url(#pw-ah)"/>';if(i===0)extra+=RD.t(X(N[b][0])-bw/2-10,y-8,'no',{a:'end',fs:12,fill:'var(--ink)'})});
    if(i===5)extra+=RD.t(w/2,300,'every result goes back to the model',{a:'middle',fs:12.5,fill:'var(--mute)'})+RD.t(w/2,318,'(these arrows are the program\'s and always there)',{a:'middle',fs:11.5,fill:'var(--mute)'});
    el.innerHTML='<div class="pw-ttl" style="margin:0 0 4px">'+(i+1)+' '+n+'</div>'+s.replace('</svg>',extra+'</svg>')};
  const P=RD.anim({card:'pw-pat-card',ctl:'pw-pat-ctl',n:S.length,draw:pat,ms:6000,label:'Shape',list:'sx-pwpat'});RD.onResize(()=>P.redraw());
  // section 8: the written workflow as a graph
  const script=()=>{const el=$('pw-script-fig');el.innerHTML=graph(RD.width(el),236,{l:[.5,24,'list the files','m'],a:[0,120,'file 1','m'],b:[.5,120,'file 2','m'],c:[1,120,'file ...','m'],e:[.5,212,'all answers','p']},[['l','a','p'],['l','b','p'],['l','c','p'],['a','e','p'],['b','e','p'],['c','e','p']],'One agent lists the files, one agent for each file, the program collects the answers')};
  RD.onRender(script);RD.onResize(script);
  // a recorded run, message by message: earlier ones as one line, the newest whole; D.path / D.todo = [{w:'p'|'m', k:title, s:short, t:text, plan:text, null or absent}]
  const feed=(card,fig,ctl,list,E,label)=>{if(!E)return;const el=$(fig);
    const draw=i=>{let h='<div class="pw-feed">';for(let j=0;j<i;j++)h+='<div class="pw-past"><span class="pw-who '+E[j].w+'">'+(E[j].w==='m'?'model':'program')+'</span>'+esc(E[j].s)+'</div>';
      const e=E[i];h+='<div class="pw-say'+(e.w==='m'?'':' r')+'"><span class="k"><span class="pw-who '+e.w+'">'+(e.w==='m'?'model':'program')+'</span>'+esc(e.k)+'</span><pre>'+esc(e.t)+'</pre></div></div>';
      if(e.plan!==undefined)h+=e.plan===null?'<div class="pw-plan"><span class="k">There is no plan yet.</span></div>':'<div class="pw-plan"><span class="k">'+(i===E.length-1?'The plan at the end of the try. The program shows it as before; it checks nothing:':'The program puts this at the end of the messages before the next reply:')+'</span><pre>Your plan now:\n'+esc(e.plan)+'</pre></div>';
      el.innerHTML=h};
    const P=RD.anim({card,ctl,n:E.length,draw,ms:6500,label,list});RD.onResize(()=>P.redraw())};
  feed('pw-path-card','pw-path-fig','pw-path-ctl','sx-pwpath',D.path,'Message');feed('pw-todo-card','pw-todo-fig','pw-todo-ctl','sx-pwtodo',D.todo,'Moment');
  // solved tries: rows [name, note, solved, of, from, to (not drawn), colour, sub-heading?]
  const barfig=(id,R,label)=>{if(!R)return;const f=()=>{const el=$(id),w=RD.width(el),L=Math.min(158,w*.4),bw=w-L-50;let g='',y=4;
      R.forEach(([a,b,n,of,lo,hi,c,head,first])=>{if(head){g+=RD.t(0,y+14,head,{fs:12.5,w:650,fill:'var(--mute)'});y+=24}const p=100*n/of;
        g+=RD.t(0,y+14,a,{fs:13,w:600,fill:'var(--ink)'})+RD.t(0,y+30,b,{fs:11,fill:'var(--mute)'})+'<rect x="'+L+'" y="'+(y+5)+'" width="'+bw+'" height="18" rx="4" fill="var(--soft)"/><rect x="'+L+'" y="'+(y+5)+'" width="'+(bw*p/100)+'" height="18" rx="4" fill="'+c+'"'+(first?' opacity=".45"':'')+'/>'+(first?'<rect x="'+L+'" y="'+(y+5)+'" width="'+(bw*first/of)+'" height="18" rx="4" fill="'+c+'"/>':'')+RD.t(w-2,y+19,Math.round(p)+'%',{a:'end',fs:13,w:600,fill:'var(--ink)'});y+=46});
      el.innerHTML=RD.svg(w,y,g,label+': '+R.map(r=>r[0]+' '+r[2]+' of '+r[3]).join(', '))};RD.onRender(f);RD.onResize(f)};
  barfig('pw-bars',D.bars,'Solved tries');barfig('pw-pbars',D.pbars,'Solved tries with a plan given');
})();
