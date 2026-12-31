// ---- TLB simulator: the array walk and the real chart, copied from the root page (31_js_sim_e_vm.js) ----
(function(){
const SC=window.SIMCORE,A=window.SIMA,D=window.SIMDATA;if(!document.getElementById('sim-tlb-card'))return;
const $=id=>document.getElementById(id);
const hex=(v,w)=>'0x'+v.toString(16).padStart(w||1,'0');
const bin=(v,n)=>v.toString(2).padStart(n,'0');
// ---------- 2b. TLB ----------
const TL={shape:'16x16',page:128,ent:4,ord:'row'};let tres=null,tother=null,taddr=[],rows=16,cols=16,base=0;
function tlbCompute(){if(TL.shape==='19'){rows=1;cols=10;base=100;$('sim-tlb-page').disabled=true}else{[rows,cols]=TL.shape.split('x').map(Number);base=0;$('sim-tlb-page').disabled=false}
  const page=TL.shape==='19'?16:TL.page,ent=TL.shape==='19'?16:TL.ent;
  const run=o=>{const a=SC.arrayTrace(rows,cols,o,base);return{a,r:SC.tlbTrace(a,page,ent),page}};
  const x=run(TL.ord),y=run(TL.ord==='row'?'col':'row');tres=x;tother=y;taddr=x.a;tl.reset(taddr.length,taddr.length-1)}
function tlbDraw(i){if(!tres)return;const el=$('sim-tlb-svg'),W=Math.min(420,Math.max(260,A.width(el))),cw=Math.min(26,(W-30)/cols),ch=Math.min(26,cw),page=tres.page;
  let o='';const seen={};for(let k=0;k<=i&&k<taddr.length;k++)seen[taddr[k]]=tres.r.seq[k];
  for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){const ad=base+(r*cols+c)*4,pg=Math.floor(ad/page),x=24+c*cw,y=4+r*ch;
    o+=A.R(x,y,cw-1,ch-1,A.JOBCOL[pg%6],{op:0.22});
    if(ad in seen)o+='<circle cx="'+(x+cw/2-0.5)+'" cy="'+(y+ch/2-0.5)+'" r="'+Math.max(1.5,cw*0.2)+'" fill="'+(seen[ad]?'var(--good)':'var(--bad)')+'"/>';
    if(ad===taddr[i])o+=A.R(x-0.5,y-0.5,cw,ch,'none',{st:'var(--ink)',sw:2})}
  for(let r=0;r<rows;r+=Math.max(1,Math.ceil(rows/8)))o+=A.T(20,4+r*ch+ch*0.7,String(r),{a:'end',fs:9,fill:'var(--mute)'});
  el.innerHTML=A.svg(W,rows*ch+10,o,'Array cells coloured by page; dots mark hits (green) and misses (red)');
  const st=tres.r.states[i]||[];$('sim-tlb-tlb').innerHTML=st.map(v=>'<span class="sim-chip'+(v===Math.floor(taddr[i]/page)?(tres.r.seq[i]?' hit':' miss'):'')+'">page '+v+'</span>').join('')||'<span class="mute small">empty</span>';
  let h=0;for(let k=0;k<=i;k++)h+=tres.r.seq[k];
  const ad=taddr[i],idx=(ad-base)/4;
  $('sim-tlb-cap').innerHTML='Access '+(i+1)+' of '+taddr.length+': element ['+Math.floor(idx/cols)+']['+(idx%cols)+'] at address '+ad+', page '+Math.floor(ad/page)+': <b>'+(tres.r.seq[i]?'TLB hit':'TLB miss')+'</b>'+(tres.r.seq[i]?'':' (walk the page table, then cache the translation'+(st.length>=(TL.shape==='19'?16:TL.ent)&&i>0?', evicting the least recently used':'')+')')+'.';
  const pct=x=>(100*x.r.hits/x.a.length).toFixed(1)+'%';
  $('sim-tlb-stats').innerHTML='<div class="stat"><div class="k">Hits so far</div><div class="v">'+h+' / '+(i+1)+'</div><div class="d">'+TL.ord+' order</div></div>'+
    '<div class="stat"><div class="k">Hit rate, whole walk</div><div class="v">'+pct(tres)+'</div><div class="d">'+(TL.ord==='row'?'row by row':'column by column')+'</div></div>'+
    '<div class="stat"><div class="k">The other order</div><div class="v">'+pct(tother)+'</div><div class="d">'+(TL.ord==='row'?'column by column':'row by row')+'</div></div>'}
const tl=A.anim({card:'sim-tlb-card',ctl:'sim-tlb-ctl',n:256,draw:tlbDraw,ms:90,label:'Access'});
$('sim-tlb-shape').addEventListener('change',e=>{TL.shape=e.target.value;tlbCompute()});
$('sim-tlb-page').addEventListener('change',e=>{TL.page=+e.target.value;tlbCompute()});
$('sim-tlb-ent').addEventListener('change',e=>{TL.ent=+e.target.value;tlbCompute()});
A.seg($('sim-tlb-ord'),m=>{TL.ord=m;tlbCompute();tl.go(0)});
tlbCompute();
// real TLB chart
(function(){const pts={'4k':[],huge:[]};D.raw.tlb.forEach(l=>{const m=l.match(/^(4k|huge) pages\s+(\d+) ns_per_access ([\d.]+)/);if(m)pts[m[1]].push([+m[2],+m[3]])});
  const w=D.raw.tlb.find(l=>/^walk/.test(l)).match(/row_major_ns ([\d.]+) col_major_ns ([\d.]+) ratio ([\d.]+)/);
  $('sim-tlb-walk').textContent=w[1]+' ns per element row by row, '+w[2]+' ns column by column ('+w[3]+'× slower)';
  $('sim-tlb-raw').textContent=D.raw.tlb.join('\n');
  function draw(){const el=$('sim-tlb-real'),W=Math.max(290,Math.min(720,A.width(el))),H=210,x0=40,pw=W-x0-24,ph=H-50;
    const lx=v=>x0+Math.log2(v)/14*pw,ly=v=>10+ph-v/12*ph;let o='';
    for(let v=0;v<=12;v+=3)o+='<line x1="'+x0+'" x2="'+(x0+pw)+'" y1="'+ly(v)+'" y2="'+ly(v)+'" stroke="var(--line)"/>'+A.T(x0-4,ly(v)+3,String(v),{a:'end',fs:10,fill:'var(--mute)'});
    for(let k=0;k<=14;k+=(W<450?4:2))o+=A.T(lx(1<<k),H-26,String(1<<k),{a:'middle',fs:10,fill:'var(--mute)'});
    o+=A.T(x0+pw/2,H-10,'pages touched (log scale)',{a:'middle',fs:10.5,fill:'var(--mute)'})+A.T(4,10,'ns',{fs:10,fill:'var(--mute)'});
    [['4k','var(--c2)','4 KiB pages'],['huge','var(--c1)','2 MiB huge pages']].forEach(([k,c,n],j)=>{o+='<path d="'+pts[k].map((p,q)=>(q?'L':'M')+lx(p[0]).toFixed(1)+' '+ly(p[1]).toFixed(1)).join('')+'" fill="none" stroke="'+c+'" stroke-width="2"/>'+
      pts[k].map(p=>'<circle cx="'+lx(p[0]).toFixed(1)+'" cy="'+ly(p[1]).toFixed(1)+'" r="2.5" fill="'+c+'"/>').join('')+A.R(x0+8,14+j*15,10,10,c)+A.T(x0+22,23+j*15,n,{fs:10.5})});
    el.innerHTML=A.svg(W,H,o,'Nanoseconds per access against pages touched, 4 KiB against huge pages')}
  draw();A.onResize(draw);A.onRender(draw)})();
A.onResize(()=>tl.redraw());
})();
