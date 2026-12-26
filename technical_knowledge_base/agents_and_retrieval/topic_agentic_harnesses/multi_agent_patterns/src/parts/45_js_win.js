// ---- A6 (Advanced): four runs as bars, with and without a subagent. From lesson 6 (its 31_js_read.js); data: window.HCTX, window/make_window.py ----
(function(){
const S=window.HCTX.sessions,E=RD.esc;
const fmt=n=>Math.round(n).toLocaleString('en-US');
const call=c=>c.in+c.cw+c.cr;
// horizontal bars in SVG. rows: [{n, segs:[[value,colour,title]], val, head, dot}], o: {max, log:[lo,hi]}
function bars(el,rows,o){
  o=o||{};const W=RD.width(el),narrow=W<520,vw=narrow?62:78,nw=narrow?0:Math.min(210,Math.round(W*0.32));
  const bx=narrow?4:nw+8,bw=Math.max(60,W-bx-vw-6),rh=narrow?36:24;
  const sc=v=>o.log?Math.max(0,(Math.log10(Math.max(v,1))-Math.log10(o.log[0]))/(Math.log10(o.log[1])-Math.log10(o.log[0]))):v/o.max;
  let y=4,g='';
  rows.forEach(r=>{
    if(r.head){g+=RD.t(4,y+14,E(r.head),{fs:12,w:600});y+=20;return}
    const ty=narrow?y+11:y+15,by=narrow?y+15:y+5,bh=narrow?14:14;
    const dot=r.dot===undefined?'':'<circle cx="'+(narrow?8:9)+'" cy="'+(ty-4)+'" r="4.5" '+(r.dot?'fill="var(--good)"':'fill="none" stroke="var(--bad)" stroke-width="1.6"')+'/>';
    g+=dot+RD.t(narrow?(r.dot===undefined?4:17):(r.dot===undefined?4:18),ty,E(r.n),{fs:11.5});
    g+='<rect x="'+bx+'" y="'+by+'" width="'+bw+'" height="'+bh+'" rx="2" fill="var(--soft)"/>';
    let x=bx;
    if(o.log){const v=r.segs.reduce((a,s)=>a+s[0],0),w=bw*sc(v);g+='<rect x="'+x+'" y="'+by+'" width="'+w+'" height="'+bh+'" rx="2" fill="'+r.segs[0][1]+'"><title>'+E(r.segs[0][2]||'')+'</title></rect>'}
    else r.segs.forEach(s=>{const w=bw*sc(s[0]);if(w<=0)return;g+='<rect x="'+x+'" y="'+by+'" width="'+w+'" height="'+bh+'" fill="'+s[1]+'"><title>'+E(s[2]||'')+'</title></rect>';x+=w});
    g+=RD.t(W-4,narrow?by+11:ty,r.val,{fs:11.5,a:'end'});
    y+=rh});
  el.innerHTML=RD.svg(W,y+4,g,o.label||'');
}
// 6. subagents
function sa(){
  const el=document.getElementById('hc-sa');if(!el)return;
  const runs=[['sb_none','No subagent, run 1'],['sb_none_r2','No subagent, run 2'],['sb_agent','Subagent, run 1'],['sb_agent_r2','Subagent, run 2']];
  const R=runs.map(([l,n])=>{const s=S[l],m=s.calls.filter(c=>c.w==='m'),sb=s.calls.filter(c=>c.w==='s'),f=s.finals[s.finals.length-1];
    return {n,main:call(m[m.length-1]),sub:sb.length?call(sb[sb.length-1]):0,tot:f.mu.in+f.mu.cw+f.mu.cr,cost:f.cost}});
  const max=Math.max(...R.map(r=>r.tot)),rows=[];
  R.forEach(r=>{rows.push({head:r.n+'   $'+r.cost.toFixed(3)});
    [['main window at the end',r.main,'var(--c2)'],['subagent window at its end',r.sub,'var(--c6)'],['all input processed',r.tot,'var(--dim)']].forEach(([nm,v,col])=>rows.push({n:nm,segs:[[v,col,nm]],val:v?fmt(v):'none'}))});
  bars(el,rows,{max,label:'Main window, subagent window and total input processed, four runs'});
}
sa();RD.onRender(sa);RD.onResize(sa);
// drawn at a fallback width while its block is closed
const d=document.getElementById('hc-sa').closest('details');d.addEventListener('toggle',()=>{if(d.open)sa()});
})();
