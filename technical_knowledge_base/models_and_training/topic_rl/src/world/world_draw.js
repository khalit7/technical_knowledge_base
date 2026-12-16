// ---- RLWD: SVG drawings of the RL course's world (src/world/README.md). Needs world.js (RLW). Returns SVG strings; a page composes figures from them. ----
// Colours come from the page theme's CSS variables (light and dark); the cliff and pits use --rlw-cliff, defined below for both themes.
// Size from the measured width of the container (RLWD.draw does it); text is at least 11 px on screen at any width.
(function(root){
'use strict';
const W=()=>root.RLW;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
// numbers as a reader wants them: integers plainly, otherwise d decimals (default 1), a true minus sign
function fmt(v,d){if(v===-Infinity)return '−∞';if(v===Infinity)return '∞';d=d===undefined?1:d;
  const s=Math.abs(v-Math.round(v))<1e-9?String(Math.round(v)):v.toFixed(d);return s.replace(/^-/,'−').replace(/^−0(\.0*)?$/,'0')}
// the two colours the theme lacks (a dark red for the cliff and pits, and the text on it), injected once
function style(){if(typeof document==='undefined'||document.getElementById('rlwd-style'))return;const st=document.createElement('style');st.id='rlwd-style';
  st.textContent=':root{--rlw-cliff:#9a3030;--rlw-on-cliff:#fff;--rlw-walk:var(--c2)}@media (prefers-color-scheme:dark){:root{--rlw-cliff:#a8403a;--rlw-on-cliff:#fff}}'+
    '.rlwd text{font-family:inherit}.rlwd .halo{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}';
  (document.head||document.documentElement).appendChild(st)}
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.op?' opacity="'+o.op+'"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,body,label)=>'<svg class="rlwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+body+'</svg>';
function arrowHead(x1,y1,x2,y2,sz,col,op){const a=Math.atan2(y2-y1,x2-x1),b=0.5;
  return '<path d="M'+r1(x2)+' '+r1(y2)+'L'+r1(x2-sz*Math.cos(a-b))+' '+r1(y2-sz*Math.sin(a-b))+'L'+r1(x2-sz*Math.cos(a+b))+' '+r1(y2-sz*Math.sin(a+b))+'Z" fill="'+col+'"'+(op<1?' opacity="'+op+'"':'')+'/>'}

// layout of a grid inside width px: o.maxCell caps the cell (default 92), o.coords draws column letters and row numbers outside
function layout(g,o){const co=o.coords!==false,L=co?18:2,Tp=co?18:2,width=o.width||360;
  const c=Math.max(12,Math.min(o.maxCell||104,Math.floor((width-L-4)/g.w)));
  return{c,L,T:Tp,w:L+g.w*c+2,h:Tp+g.h*c+2,co}}
const cxy=(g,Lo,s)=>[Lo.L+(s%g.w)*Lo.c,Lo.T+Math.floor(s/g.w)*Lo.c];

// the grid. o: {width, maxCell, coords, names (cell names in the corner; default on when the cell has room and no Q),
//  V (array over cells: printed and shaded), vDigits, shade (default true with V), range [lo, hi] for the shading, vTerminal (print V on terminals),
//  Q (array of [U,D,L,R] per cell, at the edges), qDigits, pi (policy: arrows, thinner and fainter for lower probability), arrows ('pi' only on live cells),
//  walk (cell indices or names, a line with a dot per step), walkUpto (draw the first k moves; the agent sits at the end), agent (a cell: the agent's dot),
//  hl (cells outlined in --acc, or {cell: css colour}), fill ({cell: css colour}: a soft tint), text ({cell: string} in the centre), sides (draw the walls each cell observes: the fog),
//  label (aria-label)}
function grid(g,o){o=o||{};style();const Lo=layout(g,o),c=Lo.c,R=W(),ix=x=>typeof x==='string'?R.cidx(g,x):x;let b='';
  const fsV=c>=64?14:c>=44?12:11,fsS=11,hasQ=!!o.Q,names=o.names===undefined?(c>=40&&!hasQ):o.names;
  // shading range
  let lo=Infinity,hi=-Infinity;if(o.V){for(const s of g.live){if(o.V[s]<lo)lo=o.V[s];if(o.V[s]>hi)hi=o.V[s]}if(o.range){lo=o.range[0];hi=o.range[1]}}
  if(Lo.co){for(let x=0;x<g.w;x++)if(c>=22||x%5===0||x===g.w-1)b+=T(Lo.L+x*c+c/2,13,String.fromCharCode(97+x),{a:'middle',fill:'var(--mute)',fs:fsS});
    for(let y=0;y<g.h;y++)if(c>=22||y%5===0||y===g.h-1)b+=T(Lo.L-5,Lo.T+y*c+c/2+4,String(y+1),{a:'end',fill:'var(--mute)',fs:fsS})}
  for(let s=0;s<g.n;s++){const[x,y]=cxy(g,Lo,s);const wall=g.walls.has(s),cl=g.cliff.has(s),tm=(s in g.term),pit=tm&&g.term[s]<-1,goal=tm&&!pit;
    let f='var(--card)',fo='';
    if(wall){f='var(--mute)';fo=' fill-opacity=".55"'}else if(cl||pit)f='var(--rlw-cliff)';else if(goal){f='var(--good)';fo=' fill-opacity=".32"'}
    else if(o.fill&&o.fill[R.cname(g,s)]!==undefined){f=o.fill[R.cname(g,s)];fo=' fill-opacity=".35"'}
    else if(o.V&&o.shade!==false&&hi>lo){const t=Math.max(0,Math.min(1,(o.V[s]-lo)/(hi-lo)));f='var(--c1)';fo=' fill-opacity="'+(0.05+0.4*t).toFixed(3)+'"'}
    b+='<rect x="'+x+'" y="'+y+'" width="'+c+'" height="'+c+'" fill="'+f+'"'+fo+' stroke="var(--line)" stroke-width="1"/>';
    if(c<26)continue;
    const nm=R.cname(g,s);
    if(cl)b+=T(x+c/2,y+c/2+4,c>=40?fmt(g.cliffR):'',{a:'middle',fill:'var(--rlw-on-cliff)',fs:11});
    if(pit)b+=T(x+c/2,y+c/2+(c>=48?-2:4),c>=48?'pit':fmt(g.term[s]),{a:'middle',fill:'var(--rlw-on-cliff)',fs:11,w:600})+(c>=48?T(x+c/2,y+c/2+12,fmt(g.term[s]),{a:'middle',fill:'var(--rlw-on-cliff)',fs:11}):'');
    const gy=o.walk||o.agent!==undefined?y+c-7-(g.term[s]>0&&c>=48?12:0):y+c/2+(g.term[s]>0&&c>=48?-2:4);
    if(goal&&!(o.V&&o.vTerminal))b+=T(x+c/2,gy,'goal',{a:'middle',fill:'var(--good)',fs:c>=48?12:11,w:600})+(g.term[s]>0&&c>=48?T(x+c/2,gy+14,'+'+g.term[s],{a:'middle',fill:'var(--good)',fs:11}):'');
    if(names&&!wall&&!cl&&!pit&&!(goal&&c<80))b+=o.sides?T(x+9,y+19,nm,{fill:'var(--mute)',fs:fsS}):T(x+6,y+15,nm,{fill:'var(--mute)',fs:fsS});
    if(s===g.start&&!cl)b+=c>=44||!o.V?T(x+c-4,y+c-5,'S',{a:'end',fill:'var(--acc)',fs:12,w:700}):'<rect x="'+(x+1.5)+'" y="'+(y+1.5)+'" width="'+(c-3)+'" height="'+(c-3)+'" fill="none" stroke="var(--acc)" stroke-width="2"/>';
  }
  // the sides a cell observes as walls (the fog)
  if(o.sides)for(const s of g.live){const[x,y]=cxy(g,Lo,s),i=4,m=[[x+i,y+i,x+c-i,y+i],[x+i,y+c-i,x+c-i,y+c-i],[x+i,y+i,x+i,y+c-i],[x+c-i,y+i,x+c-i,y+c-i]];
    for(let d=0;d<4;d++)if(R.move(g,s,d)===s){const q=m[d];b+='<line x1="'+q[0]+'" y1="'+q[1]+'" x2="'+q[2]+'" y2="'+q[3]+'" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"/>'}}
  // Q at the edges: four triangles by the diagonals, the number in each, the best in bold
  if(hasQ&&c>=26)for(const s of g.live){const q=o.Q[s];if(!q)continue;const[x,y]=cxy(g,Lo,s);
    b+='<path d="M'+x+' '+y+'L'+(x+c)+' '+(y+c)+'M'+(x+c)+' '+y+'L'+x+' '+(y+c)+'" stroke="var(--line)" stroke-width="1"/>';
    let bm=q[0];for(let a=1;a<4;a++)if(q[a]>bm)bm=q[a];
    const nar=c<70,pos=[[x+c/2,y+c*0.2+4,'middle'],[x+c/2,y+c*0.8+4,'middle'],nar?[x+3,y+c/2+4,'start']:[x+c*0.22,y+c/2+4,'middle'],nar?[x+c-3,y+c/2+4,'end']:[x+c*0.78,y+c/2+4,'middle']];
    for(let a=0;a<4;a++)b+=T(pos[a][0],pos[a][1],fmt(q[a],Math.abs(q[a])>=10?0:(o.qDigits===undefined?(nar?0:1):o.qDigits)),{a:pos[a][2],fs:11,w:q[a]>=bm-1e-9?700:400,fill:q[a]>=bm-1e-9?'var(--ink)':'var(--mute)'})}
  // values in the centre (or custom text)
  for(const s of g.live.concat(o.vTerminal?Object.keys(g.term).map(Number):[])){const[x,y]=cxy(g,Lo,s);
    const nm=R.cname(g,s),txt=o.text&&o.text[nm]!==undefined?o.text[nm]:(o.V&&!hasQ&&c>=26?fmt(o.V[s],o.vDigits):null);
    if(txt!==null&&txt!==undefined&&txt!=='')b+=T(x+c/2,o.pi&&!hasQ&&o.pi[s]?y+c*0.8+1:y+c/2+(names?7:5),txt,{a:'middle',fs:fsV,w:600,cls:'halo'})}
  // policy arrows
  if(o.pi&&!hasQ)for(const s of g.live){const p=o.pi[s];if(!p)continue;let pm=0;for(const v of p)if(v>pm)pm=v;const[x,y]=cxy(g,Lo,s),both=!!(o.V||o.text),cx=x+c/2,cy=both?y+c*0.36:y+c/2;
    const len=c*(both?0.25:0.34);
    for(let a=0;a<4;a++){if(!(p[a]>0))continue;const k=p[a]/pm,sw=(1.2+2*k*(c>=40?1:0.6)),op=0.45+0.55*k,d=W().DIRS[a],x0=cx+d[1]*c*0.06,y0=cy+d[0]*c*0.06,x2=cx+d[1]*len,y2=cy+d[0]*len;
      b+='<line x1="'+r1(x0)+'" y1="'+r1(y0)+'" x2="'+r1(x2-d[1]*4)+'" y2="'+r1(y2-d[0]*4)+'" stroke="var(--acc)" stroke-width="'+sw.toFixed(2)+'" opacity="'+op.toFixed(2)+'" stroke-linecap="round"/>'+arrowHead(x0,y0,x2,y2,Math.max(5,c*0.09),'var(--acc)',op)}}
  // highlights
  if(o.hl){const H=Array.isArray(o.hl)?Object.fromEntries(o.hl.map(k=>[k,'var(--acc)'])):o.hl;
    for(const k in H){const s=ix(isNaN(+k)?k:+k),[x,y]=cxy(g,Lo,s);b+='<rect x="'+(x+2)+'" y="'+(y+2)+'" width="'+(c-4)+'" height="'+(c-4)+'" fill="none" stroke="'+H[k]+'" stroke-width="3" rx="3"/>'}}
  // the walk: a line through cell centres, a dot per step, dashed for a jump (a fall sends the agent back to the start), a ring when the agent stayed put
  if(o.walk&&o.walk.length){const cells=o.walk.map(ix),k=o.walkUpto===undefined?cells.length-1:Math.min(o.walkUpto,cells.length-1),ctr=s=>{const[x,y]=cxy(g,Lo,s);return[x+c/2,y+c/2]};
    const lw=Math.max(2,c*0.045),dr=Math.max(2.6,c*0.05);
    for(let i=1;i<=k;i++){const[a1,b1]=ctr(cells[i-1]),[a2,b2]=ctr(cells[i]),man=Math.abs(cells[i]%g.w-cells[i-1]%g.w)+Math.abs(Math.floor(cells[i]/g.w)-Math.floor(cells[i-1]/g.w));
      if(man===0)b+='<circle cx="'+r1(a2)+'" cy="'+r1(b2)+'" r="'+r1(dr*2.2)+'" fill="none" stroke="var(--rlw-walk)" stroke-width="1.5"/>';
      else b+='<line x1="'+r1(a1)+'" y1="'+r1(b1)+'" x2="'+r1(a2)+'" y2="'+r1(b2)+'" stroke="var(--rlw-walk)" stroke-width="'+r1(lw)+'" stroke-linecap="round"'+(man>1?' stroke-dasharray="5 5" opacity=".7"':'')+'/>'}
    for(let i=0;i<=k;i++){const[a,bb]=ctr(cells[i]);b+='<circle cx="'+r1(a)+'" cy="'+r1(bb)+'" r="'+r1(dr)+'" fill="var(--rlw-walk)"/>'}
    if(o.agent===undefined){const[a,bb]=ctr(cells[k]);b+='<circle cx="'+r1(a)+'" cy="'+r1(bb)+'" r="'+r1(Math.max(6,c*0.12))+'" fill="var(--acc)" stroke="var(--card)" stroke-width="2"/>'}}
  if(o.agent!==undefined&&o.agent!==null){const s=ix(o.agent),[x,y]=cxy(g,Lo,s);b+='<circle cx="'+r1(x+c/2)+'" cy="'+r1(y+c/2)+'" r="'+r1(Math.max(6,c*0.12))+'" fill="var(--acc)" stroke="var(--card)" stroke-width="2"/>'}
  return svg(Lo.w,Lo.h,b,o.label||(g.name+': grid'))}

// the three doors of lesson 1. o: {width, means (true means; shown when o.showMeans), Q (estimates), N (pulls), pick (the door just opened, 0-based), reward (what it paid), best (outline)}
function doors(o){o=o||{};style();const k=(o.means||W().DOORS).length,width=o.width||360,gap=Math.max(10,width*0.04);
  const dw=Math.min(120,(width-gap*(k+1))/k),dh=Math.min(150,dw*1.35),top=o.reward!==undefined?30:8,rows=(o.Q?1:0)+(o.N?1:0)+(o.showMeans?1:0),h=top+dh+10+rows*17+4;
  const x0=(width-(k*dw+(k-1)*gap))/2;let b='';
  for(let d=0;d<k;d++){const x=x0+d*(dw+gap),y=top,pk=o.pick===d,best=o.best===d;
    b+='<path d="M'+r1(x)+' '+r1(y+dh)+'V'+r1(y+dw/2)+'A'+r1(dw/2)+' '+r1(dw/2)+' 0 0 1 '+r1(x+dw)+' '+r1(y+dw/2)+'V'+r1(y+dh)+'Z" fill="'+(pk?'var(--acc2)':'var(--soft)')+'" stroke="'+(pk?'var(--acc)':best?'var(--good)':'var(--line)')+'" stroke-width="'+(pk||best?2.5:1.2)+'"/>';
    b+='<circle cx="'+r1(x+dw*0.78)+'" cy="'+r1(y+dh*0.6)+'" r="'+r1(Math.max(2.5,dw*0.04))+'" fill="var(--mute)"/>';
    b+=T(x+dw/2,y+dh*0.55,'Door '+(d+1),{a:'middle',fs:dw>=70?14:12,w:600});
    let yy=y+dh+16;
    if(o.Q){b+=T(x+dw/2,yy,'Q '+(o.Q[d]===null?'?':fmt(o.Q[d],2)),{a:'middle',fs:12,w:600});yy+=17}
    if(o.N){b+=T(x+dw/2,yy,'N '+o.N[d],{a:'middle',fs:11,fill:'var(--mute)'});yy+=17}
    if(o.showMeans){b+=T(x+dw/2,yy,'true '+fmt((o.means||W().DOORS)[d],1),{a:'middle',fs:11,fill:'var(--good)'});yy+=17}
    if(pk&&o.reward!==undefined)b+=T(x+dw/2,20,'paid '+fmt(o.reward,2),{a:'middle',fs:12,w:700,fill:'var(--acc)'})}
  return svg(width,h,b,o.label||'The three doors')}

// the route-as-tokens bridge: the room with the route walked, and the tokens under it. o: {width, tokens, upto (tokens shown so far; default all), maxCell, reward (show the reward chip at the end; default true)}
function route(o){o=o||{};style();const R=W(),g=R.stage1(),toks=o.tokens||[],k=o.upto===undefined?toks.length:o.upto,width=o.width||360;
  const shown=toks.slice(0,k),wr=R.walkRoute(shown),done=k>=toks.length&&(toks[toks.length-1]==='END'||toks.length>=R.MAX_TOKENS);
  const map=grid(g,{width:Math.min(width,o.mapWidth||Math.min(width,340)),maxCell:o.maxCell||68,walk:wr.cells,names:false,label:'The room with the route walked'});
  // chips: one per token slot (10), filled as tokens arrive, then the reward
  const n=R.MAX_TOKENS,gap=4,cw=Math.min(40,(width-8-gap*n)/(n+1.6)),ch=Math.max(24,Math.min(30,cw*0.9)),rw=cw*1.6;let b='';const x0=4;
  for(let i=0;i<n;i++){const x=x0+i*(cw+gap),t=toks[i],has=i<k&&t!==undefined,cur=i===k-1;
    b+='<rect x="'+r1(x)+'" y="4" width="'+r1(cw)+'" height="'+r1(ch)+'" rx="5" fill="'+(has?(cur?'var(--acc2)':'var(--soft)'):'none')+'" stroke="'+(has?(cur?'var(--acc)':'var(--line)'):'var(--line)')+'"'+(has?'':' stroke-dasharray="3 3"')+'/>';
    if(has)b+=T(x+cw/2,4+ch/2+4,t==='END'?(cw>=34?'END':'E'):t,{a:'middle',fs:t==='END'&&cw<34?12:12,w:600})}
  if(o.reward!==false){const x=x0+n*(cw+gap);const rv=done?wr.reward:null;
    b+='<rect x="'+r1(x)+'" y="4" width="'+r1(rw)+'" height="'+r1(ch)+'" rx="5" fill="'+(rv===1?'var(--good)':'none')+'" fill-opacity=".3" stroke="'+(rv===null?'var(--line)':rv===1?'var(--good)':'var(--mute)')+'"'+(rv===null?' stroke-dasharray="3 3"':'')+'/>';
    b+=T(x+rw/2,4+ch/2+4,rv===null?'r ?':'r = '+rv,{a:'middle',fs:12,w:600,fill:rv===null?'var(--mute)':'var(--ink)'})}
  const chips=svg(x0+n*(cw+gap)+rw+4,ch+8,b,'The route as tokens: '+shown.join(' '));
  return '<div class="rlwd-route" style="display:flex;flex-direction:column;align-items:center;gap:8px">'+map+chips+'</div>'}

// draw into an element at its measured width: RLWD.draw(el, 'grid', g, o) or RLWD.draw(el, 'doors', o) / 'route'
function draw(el,kind,a,b){if(!el)return;const w=Math.max(260,(el.clientWidth||Math.min(860,(typeof innerWidth!=='undefined'?innerWidth:400)-40)));
  if(kind==='grid')el.innerHTML=grid(a,Object.assign({width:w},b||{}));else if(kind==='doors')el.innerHTML=doors(Object.assign({width:w},a||{}));else el.innerHTML=route(Object.assign({width:w},a||{}))}

root.RLWD={grid,doors,route,draw,fmt,layout,style};
})(typeof window!=='undefined'?window:globalThis);
