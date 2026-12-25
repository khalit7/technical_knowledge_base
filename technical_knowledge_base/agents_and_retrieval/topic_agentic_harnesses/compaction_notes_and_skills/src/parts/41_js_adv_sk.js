// ---- Advanced, B2: skills against a memory file (numbers from window.HCTX, built by src/older/extract.py) ----
window.HCV=(function(){
const H=window.HCTX,S=H.sessions,E=RD.esc;
const fmt=n=>Math.round(n).toLocaleString('en-US');
const k=n=>n>=1000?(n/1000).toFixed(n>=10000?0:1).replace(/\.0$/,'')+'k':String(Math.round(n));
const CAT={'System tools':'var(--c1)','System prompt':'var(--c4)','Memory files':'var(--c3)','Skills':'var(--c6)','Messages':'var(--c2)','Autocompact buffer':'var(--dim)','Free space':'var(--soft)'};
const ORDER=['System tools','System prompt','Memory files','Skills','Messages','Autocompact buffer','Free space'];
const LBL={'System tools':'Tool definitions','System prompt':'System prompt','Memory files':'Memory files','Skills':'Skill descriptions','Messages':'History','Autocompact buffer':'Buffer','Free space':'Free'};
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
// 5. skills against CLAUDE.md
function sk(){
  const el=document.getElementById('hc-sk');if(!el)return;
  const R=[['Fresh session',S.ctx0.ctx[0]],['Skill tool + our skill',S.ctx_sk_skill.ctx[0]],['Same text as CLAUDE.md',S.ctx_sk_claudemd.ctx[0]]];
  const K=['System tools','System prompt','Memory files','Skills'],max=Math.max(...R.map(r=>r[1].total));
  bars(el,R.map(([n,c])=>({n,segs:K.filter(key=>c.cats[key]).map(key=>[c.cats[key],CAT[key],LBL[key]+' '+fmt(c.cats[key])]),val:fmt(c.total)})),{max,label:'Startup context by category'});
  el.insertAdjacentHTML('beforeend','<div class="hc-legend">'+K.map(key=>'<span><i style="background:'+CAT[key]+'"></i>'+LBL[key]+'</span>').join('')+'</div>');
}
sk();ADV.onRender(sk);ADV.onResize(sk);
return {bars,fmt};
})();
