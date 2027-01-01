// ---- DCW: the shared drawings of the data curation course (src/world/README.md). No libraries; needs world_data.js before it. ----
// DCW.draw(el, kind, o) draws at the element's measured width and may be called again on resize.
// Colours by meaning, the same in every lesson: kept --good, removed --bad (always with a word or a sign too).
// Recipes: raw pool --c4, first pipeline --c1, first pipeline without quality --c5, FineWeb rows --c6, first pipeline on WET text --mute.
(function(root){
'use strict';
const D=root.DCW_DATA,esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const num=n=>Number(n).toLocaleString('en-US'),pct=(a,b)=>b?(100*a/b).toFixed(a/b<0.1?1:0)+'%':'';
const CSS='.dcw{font-size:14px;line-height:1.5;min-width:0;margin:10px 0;color:var(--ink);container:dcw/inline-size}.dcw *{box-sizing:border-box}.dcw .dcw_mut{color:var(--mute);font-size:12.5px}'+
 '.dcw svg{display:block;max-width:100%}.dcw .dcw_lg{display:flex;flex-wrap:wrap;gap:3px 14px;margin:6px 0 0;font-size:12.5px}.dcw .dcw_sw{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px;background:var(--k)}'+
 '.dcw .dcw_doc{border:1px solid var(--line);border-radius:9px;overflow:hidden;background:var(--card)}.dcw .dcw_hd{display:flex;flex-wrap:wrap;gap:2px 10px;align-items:baseline;padding:6px 11px;border-bottom:1px solid var(--line);background:var(--soft)}.dcw .dcw_hd b{font-size:13px}'+
 '.dcw .dcw_ln{display:grid;grid-template-columns:20px minmax(0,1fr);gap:0 6px;padding:2px 10px 2px 6px;border-top:1px solid color-mix(in srgb,var(--line) 60%,transparent)}.dcw .dcw_ln:first-child{border-top:0}.dcw .dcw_ln>span:first-child{font-weight:700;text-align:center}'+
 '.dcw .dcw_ln pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font-family:inherit;font-size:13px;line-height:1.5}.dcw .dcw_keep>span:first-child{color:var(--good)}.dcw .dcw_drop{background:color-mix(in srgb,var(--bad) 11%,var(--card))}.dcw .dcw_drop>span:first-child{color:color-mix(in srgb,var(--bad) 62%,var(--ink))}.dcw .dcw_drop pre{color:var(--mute);text-decoration:line-through;text-decoration-color:color-mix(in srgb,var(--bad) 70%,transparent)}'+
 '.dcw .dcw_why{display:block;font-size:12px;color:var(--mute)}.dcw .dcw_ln>div{min-width:0}';
function style(){if(typeof document==='undefined'||document.getElementById('dcw-style'))return;const s=document.createElement('style');s.id='dcw-style';s.textContent=CSS;document.head.appendChild(s)}
const wrap=h=>`<div class="dcw">${h}</div>`,k=c=>`--k:var(${c})`;
const T=(x,y,t,o={})=>`<text x="${x.toFixed?x.toFixed(1):x}" y="${y.toFixed?y.toFixed(1):y}" font-size="${o.s||12.5}" ${o.a?`text-anchor="${o.a}"`:''} ${o.w?`font-weight="${o.w}"`:''} fill="var(${o.c||'--ink'})">${esc(t)}</text>`;
// T2: a label too long for the 170 px label column is split at its last comma when both parts fit, else wrapped at spaces into lines of at most 24 characters (wide layouts only).
const T2=(x,y,t,o={})=>{if(t.length<=22)return T(x,y,t,o);const c=t.lastIndexOf(', ');if(c>0&&c<24&&t.length-c-2<=24)return T(x,y-7.5,t.slice(0,c+1),o)+T(x,y+7.5,t.slice(c+2),o);const L=[];for(const w of t.split(' ')){const l=L.length?L[L.length-1]:null;if(l!==null&&(l+' '+w).length<=24)L[L.length-1]=l+' '+w;else L.push(w)}const dy=L.length>2?12.5:15;return L.map((l,i)=>T(x,y+(i-(L.length-1)/2)*dy,l,o)).join('')};

// funnel {recipe:'first' (default) | 'first_wet', at: stage index lit (optional), upto: stages after it drawn faintly, reasons: show the top reasons of the lit stage}
// One row per stage: a bar of the pages that go on (kept) and, after it, the pages this stage removed. Widths are to scale with the pages at the start.
function funnel(o,W){const F=D.funnel[o.recipe||'first'],n=W<520,top=Math.max(...F.stages.map(x=>x.kept+(x.removed||0))),rowh=n?46:40,lab=n?0:200,x0=lab+8,bw=W-x0-(n?8:190),h=F.stages.length*rowh+4;let s='';
  F.stages.forEach((st,i)=>{const y=i*rowh+(n?18:6),faint=o.upto!==undefined&&i>o.upto,lit=o.at===i,kw=Math.max(1,st.kept/top*bw),rw=st.removed?Math.max(1.5,st.removed/top*bw):0;
    s+=`<g opacity="${faint?.16:1}">`;if(lit)s+=`<rect x="0" y="${y-(n?16:4)}" width="${W}" height="${rowh-2}" rx="7" fill="color-mix(in srgb,var(--c1) 10%,var(--card))"/>`;
    s+=n?T(x0,y-4,st.label,{w:650}):T(lab,y+15,st.label,{a:'end',w:lit?750:600});
    s+=`<rect x="${x0}" y="${y}" width="${kw.toFixed(1)}" height="22" rx="3" fill="var(--good)" opacity=".85"/>`;
    if(rw)s+=`<rect x="${(x0+kw+1).toFixed(1)}" y="${y}" width="${rw.toFixed(1)}" height="22" rx="3" fill="var(--bad)" opacity=".55"/>`;
    const lbl=i===0?`${num(st.kept)} pages`:`${num(st.kept)} kept${st.removed?`, −${num(st.removed)}`:''}`;
    if(n)s+=T(W-8,y-4,lbl,{a:'end',c:'--mute',s:12});else s+=T(Math.min(x0+kw+rw+8,W-182),y+15,lbl,{c:'--ink',s:12.5});s+='</g>'});
  let rs='';const L=o.at!==undefined&&o.reasons!==false?F.stages[o.at]:null;
  if(L&&L.reasons&&L.reasons.length)rs=`<div class="dcw_mut" style="margin-top:6px"><b style="color:var(--ink)">${esc(L.label)}</b> removed ${num(L.removed)} pages: ${L.reasons.map(([r,c])=>`${esc(r)} ${num(c)}`).join('; ')}${L.other?`; other reasons ${num(L.other)}`:''}.</div>`;
  return wrap(`<svg viewBox="0 0 ${W} ${h}" width="${W}" height="${h}" role="img" aria-label="Pages kept and removed at each stage">${s}</svg><div class="dcw_lg"><span><span class="dcw_sw" style="${k('--good')};opacity:.85"></span>kept, goes on</span><span><span class="dcw_sw" style="${k('--bad')};opacity:.55"></span>removed by this stage (−)</span></div>${rs}<div class="dcw_mut">${esc(F.note)}</div>`)}

// doc {name}: one page, line by line: ✓ kept, ✗ dropped (struck through, with the reason). Names: Object.keys(DCW_DATA.docs).
function doc(o){const d=D.docs[o.name];if(!d)throw Error('DCW: no doc '+o.name);const kept=d.lines.filter(l=>l.keep).length;
  return wrap(`<div class="dcw_doc"><div class="dcw_hd"><b>${esc(d.title)}</b><span class="dcw_mut">${esc(d.where)}; ${kept} of ${d.lines.length} lines kept</span></div>${d.lines.map(l=>`<div class="dcw_ln ${l.keep?'dcw_keep':'dcw_drop'}"><span aria-label="${l.keep?'kept':'dropped'}">${l.keep?'✓':'✗'}</span><div><pre>${esc(l.t)}</pre>${!l.keep&&l.why?`<span class="dcw_why">${esc(l.why)}</span>`:''}</div></div>`).join('')}</div><div class="dcw_mut">${esc(d.note||'')}</div>`)}

// metric {metric: a key of DCW_DATA.metrics, recipes: list (default all with runs)}: each recipe a row; its seeds as dots, the band from the lowest to the highest seed, a tick at the mean.
function metric(o,W){const M=D.metrics[o.metric];if(!M)throw Error('DCW: no metric '+o.metric);const R=(o.recipes||Object.keys(D.runs)).filter(r=>D.runs[r]&&D.runs[r].seeds.length);
  const ch=M.chance!==undefined&&o.chance!==false,top=ch?18:0,n=W<520,lab=n?0:170,x0=lab+12,x1=W-14,rowh=n?50:38,h=R.length*rowh+34+top,vals=R.flatMap(r=>D.runs[r].seeds.map(s=>s.final[o.metric]));
  let lo=Math.min(...vals),hi=Math.max(...vals);if(ch){lo=Math.min(lo,M.chance);hi=Math.max(hi,M.chance)}const pad=(hi-lo)*.08||.01;lo-=pad;hi+=pad;const dg=Math.max(2,Math.ceil(-Math.log10((hi-lo)/(n?4:6)))+1);
  const X=v=>x0+(v-lo)/(hi-lo)*(x1-x0);let s='';const ticks=n?4:6;
  for(let i=0;i<=ticks;i++){const v=lo+(hi-lo)*i/ticks;s+=`<line x1="${X(v).toFixed(1)}" x2="${X(v).toFixed(1)}" y1="4" y2="${h-26}" stroke="var(--line)"/>`+T(X(v),h-10,v.toFixed(dg),{a:i===0?'start':i===ticks?'end':'middle',c:'--mute',s:11.5})}
  if(ch)s+=`<line x1="${X(M.chance).toFixed(1)}" x2="${X(M.chance).toFixed(1)}" y1="${n?top+20:16}" y2="${h-26}" stroke="var(--mute)" stroke-dasharray="4 3" stroke-width="1.5"/>`+T(X(M.chance),12,'chance',{a:X(M.chance)>x1-40?'end':X(M.chance)<x0+40?'start':'middle',c:'--mute',s:12});
  R.forEach((r,i)=>{const run=D.runs[r],v=run.seeds.map(s=>s.final[o.metric]),mn=Math.min(...v),mx=Math.max(...v),mean=v.reduce((a,b)=>a+b,0)/v.length,y=top+i*rowh+(n?30:20),c=run.color;
    s+=n?T(x0,y-14,run.label,{w:650}):T2(lab,y+4,run.label,{a:'end',w:650});
    s+=`<rect x="${(X(mn)-3).toFixed(1)}" y="${y-9}" width="${(X(mx)-X(mn)+6).toFixed(1)}" height="18" rx="9" fill="var(${c})" opacity=".2"/>`;
    v.forEach(x=>{s+=`<circle cx="${X(x).toFixed(1)}" cy="${y}" r="4.5" fill="var(${c})" stroke="var(--card)" stroke-width="1.2"/>`});
    s+=`<line x1="${X(mean).toFixed(1)}" x2="${X(mean).toFixed(1)}" y1="${y-12}" y2="${y+12}" stroke="var(--ink)" stroke-width="2"/>`;
    const tx=mean.toFixed(Math.max(dg,M.digits||3));s+=n?T(x1,y-14,tx,{a:'end',c:'--mute',s:12}):''});
  return wrap(`<svg viewBox="0 0 ${W} ${h}" width="${W}" height="${h}" role="img" aria-label="${esc(M.label)} for each recipe, with the spread over seeds">${s}</svg><div class="dcw_mut"><b style="color:var(--ink)">${esc(M.label)}</b>, ${M.better==='lower'?'lower is better':'higher is better'}. Dots: one run each (seeds); band: lowest to highest seed; black tick: the mean.</div>`)}

// curve {y:'loss' (training loss, default) or a metric key (measured at the evaluations), recipes: list (default all), seed: 0 (one run per recipe) or 'all'}
function curve(o,W){const y=o.y||'loss',R=(o.recipes||Object.keys(D.runs)).filter(r=>D.runs[r]&&D.runs[r].seeds.length),n=W<520,l=n?40:48,r=12,t=10,h=n?220:270,b=h-40;
  const series=[];R.forEach(rc=>D.runs[rc].seeds.forEach(sd=>{if(o.seed!=='all'&&sd.seed!==(o.seed||0))return;const pts=y==='loss'?sd.losses:sd.evals.map(e=>[e.tokens,e[y]]);if(pts&&pts.length)series.push({rc,sd:sd.seed,pts})}));
  const xs=series.flatMap(q=>q.pts.map(p=>p[0])),ys=series.flatMap(q=>q.pts.slice(y==='loss'?3:0).map(p=>p[1]));const xm=Math.max(...xs);let y0=Math.min(...ys),y1=Math.max(...ys);const pd=(y1-y0)*.06;y0-=pd;y1+=pd;
  const X=v=>l+v/xm*(W-l-r),Y=v=>t+(y1-v)/(y1-y0)*(b-t);let s='';
  for(let i=0;i<=4;i++){const v=y0+(y1-y0)*i/4;s+=`<line x1="${l}" x2="${W-r}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="var(--line)"/>`+T(l-5,Y(v)+4,v.toFixed(2),{a:'end',c:'--mute',s:11.5})}
  const st=[1,2,4,5,10,20,25,40,50,100,200,500].map(x=>x*1e6).find(x=>xm/x<=(n?4:5))||xm/4;for(let v=0;v<=xm+1;v+=st){s+=T(X(v),b+16,(v/1e6).toFixed(0)+'M',{a:v===0?'start':X(v)>W-r-20?'end':'middle',c:'--mute',s:11.5})}
  s+=T((l+W-r)/2,h-4,y==='loss'?'tokens read (steps × 32,768)':'tokens read',{a:'middle',c:'--mute',s:12});
  series.forEach(q=>{const c=D.runs[q.rc].color;s+=`<path d="${q.pts.filter(p=>p[1]<=y1).map((p,i)=>(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('')}" fill="none" stroke="var(${c})" stroke-width="${q.sd===(o.seed||0)?2.2:1.2}" opacity="${q.sd===(o.seed||0)?1:.55}"/>`;if(y!=='loss')q.pts.forEach(p=>{s+=`<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="3" fill="var(${c})"/>`})});
  const lbl=y==='loss'?'training loss (nats per token)':D.metrics[y].label;
  return wrap(`<svg viewBox="0 0 ${W} ${h}" width="${W}" height="${h}" role="img" aria-label="${esc(lbl)} during training">${s}</svg><div class="dcw_lg">${R.map(rc=>`<span><span class="dcw_sw" style="${k(D.runs[rc].color)}"></span>${esc(D.runs[rc].label)}</span>`).join('')}</div><div class="dcw_mut">${esc(lbl)}${o.seed==='all'?'; thin lines: other seeds':''}.${y==='loss'?' Training loss is on each recipe\'s own text, so recipes are compared on the reference sets, not on this.':''}</div>`)}

const KINDS={funnel,doc,metric,curve};
function draw(el,kind,o){style();if(!KINDS[kind])throw Error('DCW: no drawing '+kind);const W=Math.floor(el.clientWidth);if(!W)return;el.innerHTML=KINDS[kind](o||{},W)}
root.DCW={draw,data:D,...KINDS};
})(typeof window!=='undefined'?window:globalThis);
