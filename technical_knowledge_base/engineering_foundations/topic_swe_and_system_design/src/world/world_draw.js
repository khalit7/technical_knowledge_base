// ---- SWWD: SVG drawings of the SWE and system design course's running world, the app (src/world/README.md). ----
// Four figures every lesson reuses:
//   systemDiagram   the growing system: client, the app, and the blocks behind it (database, replica, cache, queue, stream,
//                   model), with one block highlighted as new and a red "wall" marker on the part that broke
//   requestTimeline one request's parts on a time axis, or several requests stacked on a shared axis to show queueing
//   latencyLoad     p50 and p99 latency against utilisation (0 to 1), measured points beside theory lines
//   clusterView     three nodes, a leader, replication arrows, a node down, and a network partition line
// No network, no libraries. Colours come from the page theme's CSS variables (--ink, --mute, --line, --card, --soft, --acc,
// --acc2, --good, --bad, --c1..--c6), so light and dark both work. Every function takes o.width (px) and fits it: at 390 px
// nothing scrolls sideways. SWWD.draw(el, kind, o) draws at the element's measured width; redraw on resize.
// Data: figdata.js (window.SWW_FIG, written by build_numbers.py from the run files) for the app's measured numbers.
(function(root){
'use strict';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const PAL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
let uid=0;
function style(){if(typeof document==='undefined'||document.getElementById('swwd-style'))return;const st=document.createElement('style');st.id='swwd-style';
  st.textContent='.swwd text{font-family:inherit}.swwd .halo{paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}';
  (document.head||document.documentElement).appendChild(st)}
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,body,label)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label||'')+'" style="display:block;max-width:100%;margin:0 auto">'+body+'</svg>';
const tw=(s,fs)=>String(s).length*(fs||12)*0.56;   // rough text width (px) for layout decisions
function fit(s,fs,room){s=String(s);if(tw(s,fs)<=room)return s;while(s.length>4&&tw(s+'…',fs)>room)s=s.slice(0,-1);return s.replace(/\s+$/,'')+'…'}
function fmt(v,d){if(v==null||!isFinite(v))return String(v);if(d===undefined&&Math.abs(v-Math.round(v))<1e-9&&Math.abs(v)<1e4)return String(Math.round(v)).replace(/^-/,'−');d=d===undefined?(Math.abs(v)>=100?0:Math.abs(v)>=10?1:2):d;let s=v.toFixed(d);if(Math.abs(v)>=1e4)s=Math.round(v).toLocaleString('en-US');return s.replace(/^-/,'−')}
function linTicks(lo,hi,n){const span=hi-lo,raw=span/Math.max(1,n),p=Math.pow(10,Math.floor(Math.log10(raw))),m=raw/p,step=(m<1.5?1:m<3?2:m<7?5:10)*p,out=[];for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step)out.push(+v.toPrecision(10));return out}
function logTicks(lo,hi){const dec=Math.log10(hi/lo),mult=dec<2.5?[1,2,5]:[1],out=[];for(let e=Math.floor(Math.log10(lo));e<=Math.ceil(Math.log10(hi));e++)for(const k of mult){const v=k*Math.pow(10,e);if(v>=lo*0.999&&v<=hi*1.001)out.push(v)}return out}
function arrowDefs(id){return '<defs><marker id="'+id+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker>'+
  '<marker id="'+id+'b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--acc)"/></marker></defs>'}

// ------------------------------------------------------------------ 1. the growing system diagram
// o.blocks: which blocks are drawn, in order, from BLOCKS' keys (default: ['db']); o.hl: the key of the block that is new
// in this lesson (drawn in the accent colour); o.wall: {at: 'app' or a block key, label} draws a red wall on the link
// into that box (at:'app' on the client-to-app link); o.apps: copies of the app drawn (1 to 4, default 1);
// o.notes: {key: 'sub label'} replaces a box's sub label (e.g. a measured number); o.title: a caption line above.
const BLOCKS={client:{name:'Client',sub:'browser or phone'},app:{name:'The app',sub:'FastAPI on uvicorn'},
  lb:{name:'Load balancer',sub:'spreads requests'},db:{name:'Postgres',sub:'the primary database'},replica:{name:'Replica',sub:'a copy, a little behind'},
  cache:{name:'Redis cache',sub:'hot reads in memory'},queue:{name:'Job queue',sub:'slow work, later'},stream:{name:'Kafka',sub:'events, in order'},
  model:{name:'Model',sub:'streams tokens'},obs:{name:'Metrics and traces',sub:'Prometheus, Jaeger'},coord:{name:'etcd',sub:'leader and config'}};
function box(x,y,w,h,k,o,on){const B=BLOCKS[k]||{name:k,sub:''};const sub=(o.notes&&o.notes[k]!=null)?o.notes[k]:B.sub;const fs=w<130?11.5:12.5;
  let b='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="9" fill="'+(on?'var(--acc2)':'var(--card)')+'" stroke="'+(on?'var(--acc)':'var(--line)')+'" stroke-width="'+(on?2.2:1.3)+'"/>';
  b+=T(x+w/2,y+h/2-(sub?3:-4),fit(B.name,fs,w-12),{fs,a:'middle',w:700,fill:on?'var(--acc)':'var(--ink)'});
  if(sub)b+=T(x+w/2,y+h/2+12,fit(sub,10.5,w-10),{fs:10.5,a:'middle',fill:'var(--mute)'});
  if(on)b+=T(x+w-6,y-5,'new',{fs:10.5,a:'end',fill:'var(--acc)',w:700});
  return b}
function wallMark(x1,y1,x2,y2,label,narrow){const mx=(x1+x2)/2,my=(y1+y2)/2,ang=Math.atan2(y2-y1,x2-x1),nx=-Math.sin(ang),ny=Math.cos(ang),L=16;
  let b='<line x1="'+r1(mx-nx*L)+'" y1="'+r1(my-ny*L)+'" x2="'+r1(mx+nx*L)+'" y2="'+r1(my+ny*L)+'" stroke="var(--bad)" stroke-width="5" stroke-linecap="round"/>';
  if(label){const vertical=Math.abs(Math.cos(ang))<0.5;b+=vertical?T(mx+L+5,my+4,label,{fs:11,fill:'var(--bad)',w:700,cls:'halo'}):T(mx,my-L-5,label,{fs:11,a:'middle',fill:'var(--bad)',w:700,cls:'halo'})}
  return b}
function systemDiagram(o){o=o||{};const W=o.width||640,narrow=W<560,blocks=o.blocks||['db'],hl=[].concat(o.hl||[]),apps=Math.max(1,Math.min(4,o.apps||1));
  const id='swwdA'+(uid++);let b=arrowDefs(id),H;const pad=8,topT=o.title?20:0;
  const line=(x1,y1,x2,y2,on)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(on?'var(--acc)':'var(--mute)')+'" stroke-width="'+(on?2:1.4)+'" marker-end="url(#'+id+(on?'b':'')+')"/>';
  const wall=o.wall||null;
  if(o.title)b+=T(pad,14,fit(o.title,12,W-2*pad),{fs:12,w:600,fill:'var(--mute)'});
  if(!narrow){
    const bh=50,gap=10,colW=Math.min(170,(W-2*pad)/3.6),n=blocks.length,rightH=n*bh+(n-1)*gap,appH=bh+(apps-1)*8;
    H=topT+Math.max(rightH,appH,bh)+2*pad+6;const cy=topT+pad+(H-topT-2*pad)/2;
    const xc=pad,xa=W/2-colW/2-(n?colW*0.35:0),xr=W-pad-colW;
    b+=box(xc,cy-bh/2,colW*0.8,bh,'client',o,hl.includes('client'));
    for(let i=apps-1;i>=0;i--)b+=box(xa+i*8,cy-appH/2+i*8,colW,bh,'app',o,hl.includes('app')&&i===0);
    if(o.notes&&o.notes.apps)b+=T(xa+colW/2,cy+appH/2+16,o.notes.apps,{fs:10.5,a:'middle',fill:'var(--mute)'});
    const x1=xc+colW*0.8,x2=xa;b+=line(x1+2,cy,x2-3,cy,hl.includes('app'));
    if(wall&&wall.at==='app')b+=wallMark(x1,cy,x2,cy,wall.label);
    blocks.forEach((k,i)=>{const y=topT+pad+(H-topT-2*pad-rightH)/2+i*(bh+gap),ym=y+bh/2,on=hl.includes(k);
      b+=box(xr,y,colW,bh,k,o,on);const ax=xa+colW+(apps-1)*8;b+=line(ax+2,cy+(ym-cy)*0.15,xr-3,ym,on);
      if(wall&&wall.at===k)b+=wallMark(ax,cy+(ym-cy)*0.15,xr,ym,wall.label)});
  }else{
    // narrow: client, the app, then the blocks in two columns either side of a trunk line from the app; each block gets a
    // short arrow off the trunk, so no arrow crosses a box. A note on the copies of the app becomes the app's sub label.
    const bw=Math.min(180,W-2*pad),bh=46,x=(W-bw)/2,gap=26,cw=(W-2*pad-gap)/2,rows=Math.ceil(blocks.length/2);
    const o2=Object.assign({},o,{notes:Object.assign({},o.notes||{},o.notes&&o.notes.apps?{app:o.notes.apps}:{})});
    let y=topT+pad;b+=box(x,y,bw,bh,'client',o2,hl.includes('client'));const yc=y+bh;y+=bh+34;
    const appH=bh+(apps-1)*7;for(let i=apps-1;i>=0;i--)b+=box(x+i*7,y+i*7,bw-(apps-1)*7,bh,'app',o2,hl.includes('app')&&i===0);
    b+=line(W/2,yc+2,W/2,y-3,hl.includes('app'));if(wall&&wall.at==='app')b+=wallMark(W/2,yc,W/2,y,wall.label,true);
    const ya=y+appH;y=ya+22;const yLast=y+(rows-1)*(bh+14)+bh/2;
    if(blocks.length)b+='<line x1="'+r1(W/2)+'" y1="'+r1(ya)+'" x2="'+r1(W/2)+'" y2="'+r1(yLast)+'" stroke="var(--mute)" stroke-width="1.4"/>';
    blocks.forEach((k,i)=>{const r=Math.floor(i/2),c=i%2,bx=c?W/2+gap/2:pad,by=y+r*(bh+14),ym=by+bh/2,on=hl.includes(k);
      b+=box(bx,by,cw,bh,k,o2,on);const x1=W/2,x2=c?bx:bx+cw;b+=line(x1+(c?1:-1),ym,x2+(c?-3:3),ym,on);
      if(wall&&wall.at===k){const mx=(x1+x2)/2;b+='<line x1="'+r1(mx)+'" y1="'+r1(ym-9)+'" x2="'+r1(mx)+'" y2="'+r1(ym+9)+'" stroke="var(--bad)" stroke-width="5" stroke-linecap="round"/>'}});
    H=y+rows*(bh+14)+pad+(wall&&wall.at!=='app'&&wall.label?18:0);
    if(wall&&wall.at!=='app'&&wall.label)b+=T(W/2,H-pad-2,'wall: '+wall.label,{fs:11,a:'middle',fill:'var(--bad)',w:700});
  }
  return svg(W,H,b,o.label||('The app and its blocks: '+['client','app'].concat(blocks).map(k=>(BLOCKS[k]||{name:k}).name).join(', ')))}

// ------------------------------------------------------------------ 2. request timeline
// o.rows: [{label, start?:ms, segs:[{ms, label?, c?:index or css, wait?:true}]}] on one shared time axis (o.max or the
// latest end). A segment with wait:true is time spent queueing (hatched). o.unit (default 'ms'); o.marks: [{at, label}]
// vertical dashed lines (arrivals, deadlines). Narrow widths put each row's label above its bar.
function requestTimeline(o){o=o||{};const W=o.width||640,rows=o.rows||[],unit=o.unit||'ms',narrow=W<520,id='swwdH'+(uid++);
  const labW=narrow?0:Math.min(150,Math.max(40,...rows.map(r=>tw(r.label,12)))+12),pad=8,x0=pad+labW,x1=W-pad-(narrow?4:54);
  const end=r=>(r.start||0)+r.segs.reduce((s,g)=>s+g.ms,0),max=o.max||Math.max(...rows.map(end));
  const sx=v=>x0+(x1-x0)*v/max,barH=narrow?18:20;let y=pad+(o.marks&&o.marks.length?14:0),b='';
  b+='<defs><pattern id="'+id+'" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--soft)"/><line x1="0" y1="0" x2="0" y2="6" stroke="var(--mute)" stroke-width="2" opacity="0.55"/></pattern></defs>';
  const col=(g,gi)=>typeof g.c==='number'?PAL[g.c%6]:(g.c||PAL[gi%6]);const legend={};
  const y0=y;
  rows.forEach(r=>{if(narrow){b+=T(pad,y+11,fit(r.label,12,W-2*pad),{fs:12,w:600});y+=15}else b+=T(x0-8,y+barH/2+4,fit(r.label,12,labW-10),{fs:12,a:'end',w:600});
    let x=r.start||0;
    r.segs.forEach((g,gi)=>{const xa=sx(x),xb=sx(x+g.ms),fill=g.wait?'url(#'+id+')':col(g,gi);
      b+='<rect x="'+r1(xa)+'" y="'+r1(y)+'" width="'+r1(Math.max(1,xb-xa))+'" height="'+barH+'" fill="'+fill+'" opacity="'+(g.wait?1:0.9)+'" stroke="var(--card)" stroke-width="1"/>';
      if(g.label){if(xb-xa>tw(g.label,10.5)+8)b+=T((xa+xb)/2,y+barH/2+4,g.label,{fs:10.5,a:'middle',fill:g.wait?'var(--ink)':'#fff',w:600});else legend[g.label]=g.wait?'url(#'+id+')':col(g,gi)}
      x+=g.ms});
    const t=end(r),ts=fmt(t)+' '+unit,tx=sx(t)+5;
    if(o.totals!==false){if(tx+tw(ts,11)<=W-2)b+=T(tx,y+barH/2+4,ts,{fs:11,fill:'var(--mute)'});else b+=T(sx(t)-3,y-3,ts,{fs:11,a:'end',fill:'var(--mute)'})}
    y+=barH+(narrow?10:8)});
  (o.marks||[]).forEach(m=>{const x=sx(m.at);b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+r1(y0-4)+'" y2="'+r1(y-4)+'" stroke="var(--bad)" stroke-dasharray="4 3" stroke-width="1.4"/>';
    if(m.label){const right=x>W*0.6;b+=T(right?x-3:x+3,y0-6,fit(m.label,10.5,right?x-pad:W-x-pad),{fs:10.5,a:right?'end':'start',fill:'var(--bad)',w:600,cls:'halo'})}});
  const ticks=linTicks(0,max,narrow?4:6);b+='<line x1="'+x0+'" x2="'+r1(x1)+'" y1="'+r1(y)+'" y2="'+r1(y)+'" stroke="var(--line)"/>';
  ticks.forEach(v=>{const lab=fmt(v);b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+r1(y)+'" y2="'+r1(y+4)+'" stroke="var(--mute)"/>'+T(Math.max(x0+tw(lab,10.5)/2,Math.min(x1-tw(lab,10.5)/2,sx(v))),y+16,lab,{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=T(W-pad,y+30,unit,{fs:10.5,a:'end',fill:'var(--mute)'});y+=34;
  const lk=Object.keys(legend);if(lk.length){let lx=x0,ly=y+4;lk.forEach(k=>{const w=tw(k,10.5)+24;if(lx+w>W-pad&&lx>x0){lx=x0;ly+=15}
    b+='<rect x="'+r1(lx)+'" y="'+r1(ly-8)+'" width="10" height="10" fill="'+legend[k]+'"/>'+T(lx+14,ly+1,k,{fs:10.5,fill:'var(--mute)'});lx+=w});y=ly+8}
  return svg(W,y+4,b,o.label||'Request timeline')}

// ------------------------------------------------------------------ 3. latency against load
// o.series: [{name, points:[[util, ms]], c?, dash?:'5 4' (theory lines), dots?:false}]; x is utilisation 0 to 1 (o.xRange);
// o.yLog for a log y axis; o.yRange; o.vline: {x, label} (e.g. capacity); o.xLabel, o.yLabel. The legend sits below the plot.
function latencyLoad(o){o=o||{};const W=o.width||640,narrow=W<520,series=o.series||[];
  const legRows=(()=>{let rows=1,lx=0;series.forEach(s=>{const w=tw(s.name,10.5)+30;if(lx+w>W-60&&lx>0){rows++;lx=0}lx+=w});return rows})();
  const H=(o.height||(narrow?270:330))+legRows*15;const m={l:narrow?42:52,r:12,t:12,b:40+legRows*15},pw=W-m.l-m.r,ph=H-m.t-m.b;
  const ys=series.flatMap(s=>s.points.map(p=>p[1])).filter(v=>v>0);const xr=o.xRange||[0,1];
  const yr=o.yRange||(o.yLog?[Math.pow(10,Math.floor(Math.log10(Math.min(...ys)))),Math.pow(10,Math.ceil(Math.log10(Math.max(...ys))))]:[0,Math.max(...ys)*1.08]);
  const sx=v=>m.l+pw*(v-xr[0])/(xr[1]-xr[0]);
  const sy=o.yLog?(v=>m.t+ph*(1-(Math.log10(Math.max(v,yr[0]))-Math.log10(yr[0]))/(Math.log10(yr[1])-Math.log10(yr[0])))):(v=>m.t+ph*(1-(v-yr[0])/(yr[1]-yr[0])));
  const id='swwdC'+(uid++);let b='<clipPath id="'+id+'"><rect x="'+m.l+'" y="'+(m.t-2)+'" width="'+pw+'" height="'+(ph+4)+'"/></clipPath>';
  (o.yLog?logTicks(yr[0],yr[1]):linTicks(yr[0],yr[1],narrow?4:6)).forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(m.l+pw)+'" y1="'+r1(sy(v))+'" y2="'+r1(sy(v))+'" stroke="var(--line)"/>'+T(m.l-5,sy(v)+4,fmt(v,v<1?1:0),{fs:10.5,a:'end',fill:'var(--mute)'})});
  linTicks(xr[0],xr[1],narrow?4:5).forEach(v=>{b+='<line x1="'+r1(sx(v))+'" x2="'+r1(sx(v))+'" y1="'+(m.t+ph)+'" y2="'+(m.t+ph+4)+'" stroke="var(--mute)"/>'+T(sx(v),m.t+ph+15,Math.round(v*100)+'%',{fs:10.5,a:sx(v)>m.l+pw-14?'end':'middle',fill:'var(--mute)'})});
  b+=T(m.l+pw/2,m.t+ph+31,o.xLabel||'utilisation (share of the time the server is busy)',{fs:11,a:'middle',fill:'var(--mute)'});
  b+=T(12,m.t+ph/2,o.yLabel||'latency, ms'+(o.yLog?' (log)':''),{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  if(o.vline){const x=sx(o.vline.x);b+='<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+m.t+'" y2="'+(m.t+ph)+'" stroke="var(--bad)" stroke-dasharray="4 3" stroke-width="1.4"/>';if(o.vline.label)b+=T(x-4,m.t+12,o.vline.label,{fs:11,a:'end',fill:'var(--bad)',w:600,cls:'halo'})}
  b+='<g clip-path="url(#'+id+')">';
  series.forEach((s,i)=>{const c=s.c||PAL[i%6],pts=s.points.filter(p=>p[1]!=null&&p[1]>0);if(!pts.length)return;
    b+='<polyline fill="none" stroke="'+c+'" stroke-width="'+(s.dash?1.8:2.2)+'"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' points="'+pts.map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
    if(s.dots!==false&&!s.dash)pts.forEach(p=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]))+'" r="3" fill="'+c+'" stroke="var(--card)" stroke-width="1"/>'})});
  b+='</g>';
  let lx=m.l,ly=H-legRows*15+4;series.forEach((s,i)=>{const c=s.c||PAL[i%6],w=tw(s.name,10.5)+30;if(lx+w>W-4&&lx>m.l){lx=m.l;ly+=15}
    b+='<line x1="'+r1(lx)+'" x2="'+r1(lx+16)+'" y1="'+r1(ly-4)+'" y2="'+r1(ly-4)+'" stroke="'+c+'" stroke-width="2.2"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+'/>'+T(lx+20,ly,s.name,{fs:10.5,fill:'var(--mute)'});lx+=w});
  return svg(W,H,b,o.label||'Latency against utilisation')}

// ------------------------------------------------------------------ 4. cluster view
// o.nodes: [{name, role:'leader'|'follower'|'candidate'|'down', note?}] (three by default, named node 1 to node 3);
// o.arrows: [{from, to, label?, bad?}] (replication or votes, by node name); o.partition: [names on the cut-off side];
// o.term: a line under the title (e.g. 'term 3'); o.title.
function clusterView(o){o=o||{};const W=o.width||640,narrow=W<520,id='swwdK'+(uid++);
  const nodes=o.nodes||[{name:'node 1',role:'leader'},{name:'node 2',role:'follower'},{name:'node 3',role:'follower'}];
  const pad=8,topT=(o.title?18:0)+(o.term?16:0),R=narrow?30:36,H=(narrow?250:240)+topT;
  const pos={};const cx=W/2,n=nodes.length;
  nodes.forEach((nd,i)=>{let x,y;if(n===3){const P=[[cx,topT+pad+R+16],[cx-Math.min(W*0.33,200),H-pad-R-30],[cx+Math.min(W*0.33,200),H-pad-R-30]];[x,y]=P[i]}
    else{x=pad+R+(W-2*pad-2*R)*(n===1?0.5:i/(n-1));y=topT+(H-topT)/2}pos[nd.name]=[x,y]});
  let b=arrowDefs(id);if(o.title)b+=T(pad,13,fit(o.title,12,W-2*pad),{fs:12,w:600,fill:'var(--mute)'});if(o.term)b+=T(pad,topT-3,o.term,{fs:11,fill:'var(--mute)'});
  if(o.partition&&o.partition.length){const cut=o.partition.map(k=>pos[k]).filter(Boolean),rest=nodes.filter(nd=>!o.partition.includes(nd.name)).map(nd=>pos[nd.name]);
    const a=[cut.reduce((s,p)=>s+p[0],0)/cut.length,cut.reduce((s,p)=>s+p[1],0)/cut.length],c=[rest.reduce((s,p)=>s+p[0],0)/rest.length,rest.reduce((s,p)=>s+p[1],0)/rest.length];
    const mx=(a[0]+c[0])/2,my=(a[1]+c[1])/2,dx=c[0]-a[0],dy=c[1]-a[1],L=Math.hypot(dx,dy)||1,nx=-dy/L,ny=dx/L,E=Math.max(W,H);
    b+='<line x1="'+r1(mx-nx*E)+'" y1="'+r1(my-ny*E)+'" x2="'+r1(mx+nx*E)+'" y2="'+r1(my+ny*E)+'" stroke="var(--bad)" stroke-width="2.2" stroke-dasharray="8 5"/>';
    const lab='network partition',lw=tw(lab,11);const sgn=(mx+nx*100<W/2)?1:-1;let tx=Math.max(pad+lw/2,Math.min(W-pad-lw/2,mx+sgn*nx*(narrow?110:220))),ty=my+sgn*ny*(narrow?110:220)-6;ty=Math.max(topT+14,Math.min(H-8,ty));
    b+=T(tx,ty,lab,{fs:11,a:'middle',fill:'var(--bad)',w:700,cls:'halo'})}
  (o.arrows||[]).forEach(ar=>{const p=pos[ar.from],q=pos[ar.to];if(!p||!q)return;const dx=q[0]-p[0],dy=q[1]-p[1],L=Math.hypot(dx,dy),ux=dx/L,uy=dy/L,off=4;
    const x1=p[0]+ux*(R+3)-uy*off,y1=p[1]+uy*(R+3)+ux*off,x2=q[0]-ux*(R+5)-uy*off,y2=q[1]-uy*(R+5)+ux*off;
    b+='<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(ar.bad?'var(--bad)':'var(--acc)')+'" stroke-width="1.8"'+(ar.bad?' stroke-dasharray="4 3"':'')+' marker-end="url(#'+id+'b)"/>';
    if(ar.label){const lw=tw(ar.label,10.5),d=Math.abs(uy)*lw/2+Math.abs(ux)*7+4,mx=(x1+x2)/2-uy*d,my=(y1+y2)/2+ux*d+4;b+=T(Math.max(pad+lw/2,Math.min(W-pad-lw/2,mx)),my,ar.label,{fs:10.5,a:'middle',fill:'var(--mute)',cls:'halo'})}});
  nodes.forEach(nd=>{const [x,y]=pos[nd.name],down=nd.role==='down',lead=nd.role==='leader',cand=nd.role==='candidate';
    b+='<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+R+'" fill="'+(lead?'var(--acc2)':'var(--card)')+'" stroke="'+(down?'var(--mute)':lead?'var(--acc)':cand?'var(--c5)':'var(--line)')+'" stroke-width="'+(lead?2.4:1.5)+'"'+(down?' stroke-dasharray="4 3" opacity="0.6"':'')+'/>';
    const nm=String(nd.name),base=narrow?11.5:12.5,fits=f=>nm.length*0.64*f<=2*R-8;
    if(fits(base)||nm.indexOf(' ')<0){const nfs=Math.min(base,(2*R-8)/(Math.max(1,nm.length)*0.64));b+=T(x,y+1,nm,{fs:r1(nfs),a:'middle',w:700,fill:down?'var(--mute)':'var(--ink)'})}
    else{const i=nm.indexOf(' '),l1=nm.slice(0,i),l2=nm.slice(i+1),nfs=Math.min(base-1,(2*R-10)/(Math.max(l1.length,l2.length)*0.64));
      b+=T(x,y-9,l1,{fs:r1(nfs),a:'middle',w:700,fill:down?'var(--mute)':'var(--ink)'})+T(x,y+3,l2,{fs:r1(nfs),a:'middle',w:700,fill:down?'var(--mute)':'var(--ink)'})}
    b+=T(x,y+15,down?'down':nd.role,{fs:10.5,a:'middle',fill:lead?'var(--acc)':down?'var(--bad)':'var(--mute)',w:lead?700:400});
    if(down)b+='<path d="M'+r1(x-R*0.55)+','+r1(y-R*0.55)+' L'+r1(x+R*0.55)+','+r1(y+R*0.55)+' M'+r1(x+R*0.55)+','+r1(y-R*0.55)+' L'+r1(x-R*0.55)+','+r1(y+R*0.55)+'" stroke="var(--bad)" stroke-width="2.5" opacity="0.8"/>';
    if(nd.note){const lw=tw(nd.note,10.5),ty=y+R+14;b+=T(Math.max(pad+lw/2,Math.min(W-pad-lw/2,x)),ty,fit(nd.note,10.5,W-2*pad),{fs:10.5,a:'middle',fill:'var(--mute)',cls:'halo'})}});
  return svg(W,H,b,o.label||('Cluster: '+nodes.map(nd=>nd.name+' '+nd.role).join(', ')))}

function draw(el,kind,o){o=Object.assign({},o||{});style();const w=Math.max(260,Math.floor(el.getBoundingClientRect().width||el.clientWidth||640));o.width=o.width||w;
  const f={systemDiagram,requestTimeline,latencyLoad,clusterView}[kind];if(!f)throw new Error('SWWD: no figure '+kind);el.innerHTML=f(o);return el}
root.SWWD={systemDiagram,requestTimeline,latencyLoad,clusterView,draw,fmt,BLOCKS};
})(typeof window!=='undefined'?window:globalThis);
