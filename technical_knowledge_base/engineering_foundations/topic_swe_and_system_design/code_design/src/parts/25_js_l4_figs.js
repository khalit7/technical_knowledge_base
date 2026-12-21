// ---- Lesson 4's figures: the system diagram, the concern barcode, the test grid, the refactor stepper, module blocks,
// the import graph, the AI-style test. Data: window.L4 (23_js_l4_data.js, from src/code/l4_page.py). 2D SVG, drawn at the measured width.
(function(){
const D=window.L4,K=window.CDS,$=id=>document.getElementById(id),esc=K.esc,T=K.T,box=K.box,arrow=K.arrow,svg=K.svg;
const sys=(id,o)=>{const el=$(id);if(!el||!window.SWWD)return;const f=()=>{try{window.SWWD.draw(el,'systemDiagram',o)}catch(e){window.__jsErr&&window.__jsErr(id+': '+e.message)}};f();RD.onRender(f);RD.onResize(f)};
sys('l4-sys',{blocks:['db','model'],wall:{at:'app',label:'one fix, written in every branch'},notes:{app:'the send handler: 83 lines'}});
sys('l4-sys2',{blocks:['db','model'],notes:{app:'one class owns the charge'}});

// 0. the charge: the key's row and the credit, from the claim to its three endings (static)
K.mount('l4-chargefig',w=>{const fs=11.5,lh=fs*1.32,pad=8;
  const top={t:'Claimed (first transaction)',l:['row (user, key), response empty','credit spent'],c:'var(--acc)'};
  const ends=[{t:'Stored',e:'reply saved',l:['row keeps the reply','a retry gets it back, not charged'],c:'var(--good)'},
    {t:'Released',e:'a handled failure',l:['credit refunded, row deleted','a retry runs as new'],c:'var(--c3)'},
    {t:'Stuck',e:'neither (a cut reply)',l:['credit spent, response empty','every retry: 409, forever'],c:'var(--bad)',dash:true}];
  const narrow=w<520,ind=narrow?26:0,cw=narrow?w-ind:(w-24)/3,tw=narrow?w:Math.min(w,320);
  const wl=(d,ww)=>{const ls=[];d.l.forEach(p=>K.wrap(p,ww-2*pad,fs).forEach(x=>ls.push(x)));return ls};
  let b='',y=0;const tl=wl(top,tw),th=24+tl.length*lh+6,tx=(w-tw)/2;
  b+=box(tx+.5,y+.5,tw-1,th,{stroke:top.c,fill:'var(--acc2)'})+T(tx+pad,y+17,top.t,{fs:12.5,w:600});
  tl.forEach((x,i)=>{b+=T(tx+pad,y+34+i*lh,x,{fs})});y+=th+(narrow?12:44);
  const laid=ends.map(d=>({d,ls:wl(d,cw)}));const eh=Math.max(...laid.map(o=>24+o.ls.length*lh+6));
  const gap=narrow?30:0;
  laid.forEach((o,i)=>{const d=o.d,x=narrow?ind:i*(cw+12),yy=narrow?y+18+i*(eh+gap):y;
    if(narrow){b+=arrow(10,yy+12,ind-3,yy+12,d.c);b+=T(ind,yy-4,d.e,{fs:10.5,fill:d.c})}
    else{const fx=tx+tw*(i+1)/4;b+=arrow(fx,th+2,x+cw/2,yy-3,d.c);const mx=(fx+x+cw/2)/2;b+=T(i===0?mx-8:i===1?fx+6:mx+8,th+24,d.e,{fs:10.5,fill:d.c,a:i===0?'end':'start'})}
    b+=box(x+.5,yy+.5,cw-1,eh,{stroke:d.c,dash:d.dash})+T(x+pad,yy+17,d.t,{fs:12.5,w:600,fill:d.c});
    o.ls.forEach((t,k)=>{b+=T(x+pad,yy+34+k*lh,t,{fs})})});
  if(narrow)b+='<line x1="10" y1="'+(th+1)+'" x2="10" y2="'+(y+18+2*(eh+gap)+12)+'" stroke="var(--mute)" stroke-width="1.6"/>';
  const H=narrow?y+18+3*eh+2*gap+4:y+eh+4;
  return svg(w,H,b,'The idempotency key and credit: claimed, then stored, released or stuck')});

// 6. fix A's change map: every line of each diff as a thin bar (green added, red removed, grey context), indent kept
K.mount('l4-fixmap',w=>{const M=D.fixmap,cols=[['step0'],['step10']];
  const cnt=k=>({a:M[k].filter(x=>x.k==='a').length,d:M[k].filter(x=>x.k==='d').length,h:M[k].filter(x=>x.k==='h').length});
  const g=24,cw=(w-g)/2,rh=4,top=22,ch=0.9;let b='',H=0;
  cols.forEach(([k],j)=>{const x0=j*(cw+g),c=cnt(k),L=M[k];
    b+=T(x0,13,(k==='step0'?'Step 0':'Step 10')+': +'+c.a+' / \u2212'+c.d,{fs:12.5,w:600});
    L.forEach((l,i)=>{const y=top+i*rh;if(l.k==='h'){b+='<line x1="'+x0+'" x2="'+(x0+cw)+'" y1="'+(y+rh/2)+'" y2="'+(y+rh/2)+'" stroke="var(--line)" stroke-dasharray="3 3"/>';return}
      const xi=x0+Math.min(cw*0.5,l.i*ch*2.2),wl=Math.max(3,Math.min(cw-(xi-x0),l.n*ch*2.2));
      b+='<rect x="'+xi+'" y="'+y+'" width="'+wl+'" height="'+(rh-1)+'" rx="1" fill="'+(l.k==='a'?'var(--good)':l.k==='d'?'var(--bad)':'var(--mute)')+'" opacity="'+(l.k==='c'?0.3:0.9)+'"/>'});
    H=Math.max(H,top+L.length*rh)});
  return svg(w,H+6,b,"Fix A's diff at step 0 and at step 10, one bar per line")});

// 1. the concern barcode: one row per handler line, one column per concern
const CN=['who','charge','store','model','reply','plumbing'],CC={who:'var(--c1)',charge:'var(--bad)',store:'var(--c3)',model:'var(--c4)',reply:'var(--c5)',plumbing:'var(--mute)'};
const cxSteps=[{f:null,cap:'Rows: the 83 lines of the step 0 handler; columns: six concerns. A filled cell: that line serves that concern.'},
 {f:'charge',cap:'The charge: '+D.concerns.lines.charge+' lines in '+D.concerns.runs.charge+' separate runs. One rule, written in five places.'},
 {f:'reply',cap:'The reply: '+D.concerns.runs.reply+' runs, in two copies of the same work (whole and streamed).'},
 {f:'plumbing',cap:'The plumbing: '+D.concerns.lines.plumbing+' lines in '+D.concerns.runs.plumbing+' runs, threaded between everything else.'}];
function cxDraw(i){const el=$('l4-cxfig');if(!el)return;const w=K.W(el),st=cxSteps[i],L=D.concerns.labels,n=L.length;
  const lw=Math.min(150,w*0.3),cw=(w-lw-30)/CN.length,rh=Math.max(3.4,Math.min(5,380/n)),top=34;let b='';
  CN.forEach((c,j)=>{const x=lw+30+j*cw;const on=!st.f||st.f===c;
    b+=T(x+cw/2,12,c,{a:'middle',fs:11,w:st.f===c?700:400,fill:on?'var(--ink)':'var(--mute)'});
    b+=T(x+cw/2,26,D.concerns.lines[c]+' lines',{a:'middle',fs:10,fill:'var(--mute)'})});
  L.forEach((c,k)=>{const y=top+k*rh;if(c==='-')return;const j=CN.indexOf(c);if(j<0)return;const x=lw+30+j*cw;
    const on=!st.f||st.f===c;b+='<rect x="'+(x+2)+'" y="'+y+'" width="'+(cw-4)+'" height="'+(rh-0.6)+'" fill="'+CC[c]+'" opacity="'+(on?0.9:0.18)+'"/>'});
  [1,20,40,60,83].forEach(k=>{b+=T(lw+24,top+(k-0.5)*rh+3,'line '+k,{a:'end',fs:10,fill:'var(--mute)'})});
  b+=T(4,top+8,'top of the handler',{fs:10.5,fill:'var(--mute)'});b+=T(4,top+n*rh-2,'bottom',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=svg(w,top+n*rh+6,b,'The 83 lines of the send handler coloured by concern');$('l4-cx-cap').textContent=st.cap}
if($('l4-cxfig')){const a=RD.anim({card:'l4-cx-card',ctl:'l4-cx-ctl',n:cxSteps.length,draw:cxDraw,list:'sx-l4-cx',label:'Concern step',ms:4200});RD.onResize(()=>a.redraw())}

// 2. the test grid
(function(){const el=$('l4-testgrid');if(!el)return;const col=k=>k<=5?'var(--c1)':k<=10?'var(--good)':'var(--bad)';
  el.innerHTML=D.tests.map(t=>{const k=+t.slice(5,7);return '<div style="--sw:'+col(k)+'"><b>'+esc(t.slice(5))+'</b></div>'}).join('')})();

// 3. the refactor stepper: bars = handler lines, dots = complexity, squares = the 14 tests
const RS=D.steps.map(s=>({k:s.step,name:s.name,lines:s.lines,cc:s.cc,failed:s.failed,n:s.n,add:s.add,rem:s.rem}));
RS.push({k:'R',name:'the same design written in one go',lines:D.rewrite.lines,cc:D.rewrite.cc,failed:D.rewrite.failed,n:14,rw:true});
const short={0:'as is',1:'tests',2:'policy',3:'errors',4:'release_key',5:'open_turn',6:'cancel',7:'save_reply',8:'Depends',9:'events',10:'Turn',R:'rewrite'};
function refDraw(i){const el=$('l4-reffig');if(!el)return;const w=K.W(el),H=230,m={l:34,r:30,t:16,b:44},pw=w-m.l-m.r,ph=H-m.t-m.b,nb=RS.length,bw=pw/nb;
  const yL=v=>m.t+ph-ph*v/90,yC=v=>m.t+ph-ph*v/15;let b='';
  [0,30,60,90].forEach(v=>{b+='<line x1="'+m.l+'" x2="'+(w-m.r)+'" y1="'+yL(v)+'" y2="'+yL(v)+'" stroke="var(--line)"/>'+T(m.l-4,yL(v)+4,String(v),{a:'end',fs:10,fill:'var(--mute)'})});
  [0,5,10,15].forEach(v=>{b+=T(w-m.r+4,yC(v)+4,String(v),{fs:10,fill:'var(--c4)'})});
  b+=T(m.l,10,'handler lines (bars)',{fs:10.5,fill:'var(--mute)'})+T(w-m.r,10,'complexity (dots)',{a:'end',fs:10.5,fill:'var(--c4)'});
  RS.forEach((s,j)=>{if(j>i)return;const x=m.l+j*bw+bw*0.15,cur=j===i;const fail=s.failed.length>0;
    b+='<rect x="'+x+'" y="'+yL(s.lines)+'" width="'+bw*0.7+'" height="'+(yL(0)-yL(s.lines))+'" rx="2" fill="'+(s.rw?'var(--bad)':cur?'var(--acc)':'var(--acc2)')+'" stroke="'+(s.rw?'var(--bad)':'var(--acc)')+'" opacity="'+(cur?1:0.75)+'"/>';
    b+=T(x+bw*0.35,yL(s.lines)-4,String(s.lines),{a:'middle',fs:10,fill:'var(--ink)'});
    b+='<circle cx="'+(x+bw*0.35)+'" cy="'+yC(s.cc)+'" r="4" fill="var(--c4)" stroke="var(--bg)"/>';
    b+=T(x+bw*0.35,H-m.b+14,String(s.k),{a:'middle',fs:10.5,w:cur?700:400})});
  RS.forEach((s,j)=>{if(j%2&&w<520)return;b+=T(m.l+j*bw+bw*0.5,H-m.b+27,short[s.k],{a:'middle',fs:9,fill:'var(--mute)'})});
  const s=RS[i],sq=Math.min(18,(w-20)/14-3);let y=H+6;b+=T(0,y+8,'the 14 tests on this copy:',{fs:11,fill:'var(--mute)'});y+=14;
  for(let t=1;t<=14;t++){const nm=D.tests[t-1],f=s.failed.indexOf(nm)>=0;b+='<rect x="'+((t-1)*(sq+3))+'" y="'+y+'" width="'+sq+'" height="'+sq+'" rx="3" fill="'+(f?'var(--bad)':'var(--good)')+'"/>'+T((t-1)*(sq+3)+sq/2,y+sq/2+4,String(t).padStart(2,'0'),{a:'middle',fs:8.5,fill:'var(--bg)'})}
  el.innerHTML=svg(w,y+sq+4,b,'Handler lines and complexity at each refactoring step, and the 14 tests');
  const pass=14-s.failed.length;$('l4-ref-cap').textContent=(s.rw?'The rewrite':'Step '+s.k)+': '+s.name+'. '+s.lines+' lines, complexity '+s.cc+'; '+pass+' of 14 tests pass'+(s.add?'; the step added '+s.add+' and removed '+s.rem+' lines':'')+'.'}
if($('l4-reffig')){const a=RD.anim({card:'l4-ref-card',ctl:'l4-ref-ctl',n:RS.length,draw:refDraw,list:'sx-l4-ref',label:'Refactoring step',ms:3800});RD.onResize(()=>a.redraw())}

// 4. module blocks: width = parameters, height = lines of the body
function blocks(el,items,o){const w=K.W(el),gap=10,maxL=Math.max(...items.map(d=>d.lines)),hmax=o.h||190,unit=Math.min(26,(w-50-gap*items.length)/items.reduce((a,d)=>a+Math.max(1,d.params),0));
  let x=0,b='';const base=hmax+34;
  items.forEach(d=>{const bw=Math.max(1,d.params)*unit,bh=Math.max(6,hmax*d.lines/maxL),deep=d.lines/Math.max(1,d.params)>=6;
    b+='<rect x="'+x+'" y="'+(base-bh)+'" width="'+bw+'" height="'+bh+'" rx="3" fill="'+(deep?'var(--acc2)':'var(--soft)')+'" stroke="'+(deep?'var(--acc)':'var(--line)')+'"/>';
    b+='<rect x="'+x+'" y="'+(base-bh)+'" width="'+bw+'" height="4" fill="var(--bad)"/>';
    b+=T(x+bw/2,base-bh-4,String(d.lines),{a:'middle',fs:10,fill:'var(--ink)'});
    const lbl=d.name;b+='<g transform="translate('+(x+bw/2)+','+(base+8)+') rotate(35)">'+T(0,0,lbl,{fs:10,mono:true,fill:'var(--ink)'})+'</g>';
    x+=bw+gap});
  b+=T(0,12,o.title||'',{fs:10.5,fill:'var(--mute)'});
  return svg(w,base+70,b,o.label||'Module blocks')}
const depthItems=()=>{const it=D.blocks.slice();it.sort((a,b)=>b.lines/Math.max(1,b.params)-a.lines/Math.max(1,a.params));return it};
K.mount('l4-depthfig',(w,el)=>blocks(el,depthItems(),{title:'height: lines of the body; width: parameters a caller passes',label:'Step 10 functions as blocks'}));
addEventListener('DOMContentLoaded',()=>{if(window.CD&&CD.depth)K.mount('adv-depth',(w,el)=>{const it=CD.depth.map(d=>({name:d.name,params:d.params,lines:d.body}));it.sort((a,b)=>b.lines/Math.max(1,b.params)-a.lines/Math.max(1,a.params));return blocks(el,it,{title:'height: lines of the body; width: parameters',label:'The earlier demo service functions as blocks',h:150})})});

// 5. the import graph of the app's modules
K.mount('l4-impfig',(w)=>{const G=D.graph,mods=Object.keys(G).filter(k=>k!=='main');
  const importers=mods.filter(m=>(G[m]||[]).length),targets=new Set(mods.flatMap(m=>G[m]||[]));
  const order=mods.filter(m=>!importers.includes(m)&&!targets.has(m)).sort().concat(importers.sort(),[...targets].sort());
  const bh=26,gap=8,x0=Math.round(w*0.42),bw=Math.min(190,w-x0-46),mw=Math.min(130,x0-40),H=order.length*(bh+gap);
  const pos={};order.forEach((m,i)=>{pos[m]={x:x0,y:4+i*(bh+gap)}});
  const my=H/2-18;let b=box(0,my,mw,36,{hl:true})+T(mw/2,my+23,'main.py',{a:'middle',fs:12,w:700,mono:true});
  order.forEach(m=>{const p=pos[m];b+=arrow(mw,my+18,p.x-3,p.y+bh/2,'var(--line)')});
  order.forEach(m=>{(G[m]||[]).forEach(t=>{const a=pos[m],c=pos[t],xr=x0+bw,dx=26;
    b+='<path d="M'+xr+' '+(a.y+bh/2)+' C'+(xr+dx)+' '+(a.y+bh/2)+' '+(xr+dx)+' '+(c.y+bh/2)+' '+(xr+6)+' '+(c.y+bh/2)+'" fill="none" stroke="var(--c4)" stroke-width="1.6"/>'+arrow(xr+8,c.y+bh/2,xr+1,c.y+bh/2,'var(--c4)')})});
  order.forEach(m=>{const p=pos[m];b+=box(p.x,p.y,bw,bh,{})+T(p.x+8,p.y+17,m+'.py',{fs:11,mono:true})});
  b+=T(0,H+14,'grey: main.py imports it; purple: imports between the others',{fs:10.5,fill:'var(--mute)'});
  return svg(w,H+20,b,'Imports between the app modules')});

// 6. the AI-style test, as text
(function(){const el=$('l4-aicode');if(!el||!D.ai_src)return;el.innerHTML=D.ai_src.split('\n').map(l=>{const e=esc(l);return l.trim().startsWith('#')?'<span class="cm">'+e+'</span>':e.replace(/(#.*)$/,'<span class="cm">$1</span>')}).join('\n')})();

// 7. Advanced A4: ports and adapters as layers
K.mount('adv-layers',(w)=>{const rows=[['api/','the FastAPI routers'],['services/','the use cases'],['domain/ + ports.py','pure rules; the interfaces they need'],['postgres_store.py, http_model.py','adapters: implement the ports']];
  let b='',y=4;const bh=48;rows.forEach((r,i)=>{const core=i===2;b+=box(0,y,w,bh,{hl:core})+T(10,y+20,r[0],{fs:12,w:700,mono:true})+T(10,y+37,r[1],{fs:11,fill:'var(--mute)'});
    if(i<2)b+=arrow(w/2,y+bh,w/2,y+bh+16,'var(--c4)');if(i===3)b+=arrow(w*0.7,y,w*0.7,y-16,'var(--c4)');y+=bh+18});
  b+=T(w-6,y+2,'arrows: imports, all pointing toward domain/',{a:'end',fs:10.5,fill:'var(--mute)'});return svg(w,y+8,b,'Ports and adapters layers')});
})();
