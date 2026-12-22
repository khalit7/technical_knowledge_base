// ---- Advanced figures: the two layouts (A2) and attention's backward shapes (A5f). Drawn at the measured width and redrawn on resize. ----
(function(){
  const D=window.MCD;if(!D)return;
  const f3=v=>(Math.abs(v)<5e-13?0:v)<0?'−'+Math.abs(v).toFixed(3):(Math.abs(v)<5e-13?0:v).toFixed(3);
  const fz=v=>Math.abs(v)<5e-13?'0':f3(v);
  const vec=a=>'('+a.map(fz).join(', ')+')';
  const T=RD.t,esc=RD.esc;
  const box=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="6" fill="'+(o.fill||'var(--bg)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+'/>'};
  const arrow=(x1,y1,x2,y2,col)=>{const a=Math.atan2(y2-y1,x2-x1),s=6;
    return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+col+'" stroke-width="1.6"/><path d="M'+x2+' '+y2+'L'+(x2-s*Math.cos(a-0.45))+' '+(y2-s*Math.sin(a-0.45))+'L'+(x2-s*Math.cos(a+0.45))+' '+(y2-s*Math.sin(a+0.45))+'Z" fill="'+col+'"/>'};

  // ---------- section 2: the same six slopes in the two layouts ----------
  function drawLay(){const el=document.getElementById('mc-lay');if(!el)return;
    const w=RD.width(el),g=D.tiny.gW,cw=Math.max(44,Math.min(56,Math.floor((w-110)/5))),ch=24,words=['cat','dog','sat'];
    let s='',x0=30,y0=34;
    s+=T(x0,14,'W.grad (3 × 2)',{fs:12,w:600,fill:'var(--ink)'});
    for(let i=0;i<3;i++){s+=T(x0-4,y0+i*ch+16,words[i],{a:'end',fs:11,fill:'var(--mute)'});
      for(let j=0;j<2;j++){const hl=i===2&&j===0;s+=box(x0+j*cw,y0+i*ch,cw-2,ch-2,{fill:hl?'var(--acc2)':'var(--soft)',stroke:hl?'var(--acc)':'var(--line)'})+T(x0+j*cw+cw/2,y0+i*ch+15,f3(g[i][j]),{a:'middle',fs:11,fill:'var(--ink)'})}}
    const x1=x0+2*cw+38;
    s+=arrow(x0+2*cw+6,y0+ch*1.5,x1-6,y0+ch*1.5,'var(--mute)')+T(x0+2*cw+19,y0+ch*1.5-6,'ᵀ',{a:'middle',fs:12,fill:'var(--mute)'});
    s+=T(x1,14,'numerator layout (2 × 3)',{fs:12,w:600,fill:'var(--ink)'});
    for(let j=0;j<2;j++)for(let i=0;i<3;i++){const hl=i===2&&j===0;s+=box(x1+i*cw,y0+j*ch,cw-2,ch-2,{fill:hl?'var(--acc2)':'var(--soft)',stroke:hl?'var(--acc)':'var(--line)'})+T(x1+i*cw+cw/2,y0+j*ch+15,f3(g[i][j]),{a:'middle',fs:11,fill:'var(--ink)'})}
    for(let i=0;i<3;i++)s+=T(x1+i*cw+cw/2,y0+2*ch+14,words[i],{a:'middle',fs:11,fill:'var(--mute)'});
    const need=x1+3*cw+2;
    el.innerHTML=RD.svg(Math.max(w,need),y0+3*ch+10,s,'The same gradient in two layouts')}

  // ---------- section 6f: attention's backward pass, shapes to scale (T = 8 queries and keys, d = 4) ----------
  function drawAtt(){const el=document.getElementById('mc-att');if(!el)return;
    const w=RD.width(el),u=w<420?4.5:6,Tn=8,dn=4,gap=w<420?16:28;
    const rowF=[['Q','T×d',Tn,dn,0],['Kᵀ','d×T',dn,Tn,0],['S','T×T',Tn,Tn,1],['A','T×T',Tn,Tn,1],['V','T×d',Tn,dn,0],['O','T×d',Tn,dn,0]];
    const rowB=[['Ō','T×d',Tn,dn,0],['V̄','T×d',Tn,dn,0],['Ā','T×T',Tn,Tn,1],['D','T',Tn,1,2],['S̄','T×T',Tn,Tn,1],['Q̄ K̄','T×d',Tn,dn,0]];
    let s='',H=0;
    const draw=(row,y,title,col)=>{s+=T(0,y-10,title,{fs:12,w:600,fill:col});let x=0;
      row.forEach(r=>{const bw=r[3]*u,bh=r[2]*u,fill=r[4]===1?'var(--acc2)':r[4]===2?'var(--c5)':'var(--soft)',st=r[4]===1?'var(--acc)':'var(--mute)',yb=y+(Tn-r[2])*u;
        s+=box(x,yb,bw,bh,{fill,stroke:st});
        s+=T(x+bw/2,y+Tn*u+14,r[0],{a:'middle',fs:11,w:600,fill:'var(--ink)'})+T(x+bw/2,y+Tn*u+27,r[1],{a:'middle',fs:10.5,fill:'var(--mute)'});
        x+=Math.max(bw,34)+gap});return x};
    const xa=draw(rowF,24,'forward: S = QKᵀ/√d, A = softmax(S), O = AV','var(--ink)');
    const yb=24+Tn*u+30+32;
    const xb=draw(rowB,yb,'backward: from Ō to Q̄, K̄ and V̄','var(--acc)');
    H=yb+Tn*u+32;
    el.innerHTML=RD.svg(Math.max(w,xa,xb),H,s,'Shapes in attention forward and backward')}

  const all=()=>{drawLay();drawAtt()};
  RD.onAdv(all);RD.onAdvResize(all);all();
})();
// charts inside closed details have no width until opened: redraw everything when one opens
document.addEventListener('toggle',e=>{if(e.target.open)dispatchEvent(new Event('resize'))},true);
