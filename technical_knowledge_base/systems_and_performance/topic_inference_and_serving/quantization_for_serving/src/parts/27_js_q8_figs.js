// ---- Lesson 8's figures (Reading tab): the puzzle, one stored group, bytes per step, the step rule, the kernels,
// the 256-user sweep, the fp8 cache, quality. Measured numbers come from window.L8 (22_js_q8_data.js, written by
// src/code/q8_numbers.py from src/runs/).
(function(){
const $=id=>document.getElementById(id),T=RD.t,esc=RD.esc;
const F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const box=(x,y,w,h,fill,stroke,rx,extra)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,+w).toFixed(1)+'" height="'+(+h).toFixed(1)+'" rx="'+(rx==null?6:rx)+'" fill="'+fill+'" stroke="'+(stroke||'var(--line)')+'"'+(extra||'')+'/>';
const line=(x1,y1,x2,y2,c,w,dash)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(w||1.2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const D=window.L8||{};
// format colours, the same in every figure
const C={bf16:'var(--c1)',fp8:'var(--c2)',awq:'var(--c3)',awqt:'var(--c5)',q4:'var(--c4)',kv8:'var(--c6)'};
// horizontal bars: rows [{label, v, c, note, head}]
function hbars(W,rows,o){o=o||{};const narrow=W<460,l=o.l||(narrow?112:170),r=o.r||70,rh=o.rh||20,g=o.g||9,top=o.top||4;
  const mx=o.max||Math.max(...rows.map(x=>x.v||0))*1.04;let b='';
  rows.forEach((x,i)=>{const y=top+i*(rh+g);
    if(x.head){b+=T(4,y+rh-5,esc(x.label),{fs:11.5,w:700,fill:'var(--ink)'});return}
    const w=(W-l-r)*x.v/mx;
    b+=T(l-6,y+rh/2+4,esc(x.label),{fs:narrow?10.5:11.5,a:'end',fill:'var(--ink)'});
    b+=box(l,y,w,rh,x.c||'var(--c1)','none',3);
    if(x.mark!=null){const xm=l+(W-l-r)*x.mark/mx;b+=line(xm,y-2,xm,y+rh+2,'var(--ink)',1.6,'3 2')}
    b+=T(l+w+5,y+rh/2+4,esc(x.note!=null?x.note:F(x.v)),{fs:11,fill:'var(--ink)',w:600})});
  return {b,h:top+rows.length*(rh+g)}}

// ---- opening: the puzzle (one user's ms per token, 256 users' tokens a second)
on('q8-puz',el=>{const P=D.puzzle;if(!P)return;const W=RD.width(el);let b='',y=0;
  b+=T(4,y+12,'One user: ms per answer token (lower is better)',{fs:12,w:700});y+=20;
  const a=hbars(W,P.rows.map(r=>({label:r.label,v:r.c1,c:C[r.k],note:F(r.c1,2)+' ms'})),{top:y});b+=a.b;y=a.h+12;
  b+=T(4,y+12,'256 users: answer tokens a second (higher is better)',{fs:12,w:700});y+=20;
  const c=hbars(W,P.rows.filter(r=>r.c256!=null).map(r=>({label:r.label,v:r.c256,c:C[r.k],note:F(r.c256)})),{top:y});b+=c.b;y=c.h+4;
  el.innerHTML=RD.svg(W,y,b,'Time per token at one user and throughput at 256 users for the 7B stored in bf16, fp8 and 4 bits')});

// ---- section 1: one group of 128 weights in 4 bits
on('q8-group',el=>{const G=D.group;if(!G)return;const W=RD.width(el),narrow=W<480;let b='',y=4;
  const n=Math.max(6,Math.min(16,Math.floor((W-16)/44))),cw=(W-16)/n;   // as many of the group's 128 weights as fit
  b+=T(4,y+11,'The first '+n+' of one group\u2019s 128 weights (bf16, 2 bytes each)',{fs:11.5,w:700});y+=18;
  G.w.slice(0,n).forEach((v,i)=>{b+=box(8+i*cw,y,cw-2,24,'var(--soft)','var(--line)',3)+T(8+i*cw+cw/2-1,y+16,(v>=0?'':'\u2212')+Math.abs(v).toFixed(4),{fs:9.5,a:'middle'})});y+=32;
  b+=T(4,y+11,narrow?'Stored: a 4-bit code each':'Stored: a 4-bit code each, plus one scale and one zero point for all 128',{fs:11.5,w:700});y+=18;
  G.q.slice(0,n).forEach((q,i)=>{b+=box(8+i*cw,y,cw-2,24,C.awq,'none',3)+T(8+i*cw+cw/2-1,y+16,String(q),{fs:11,a:'middle',fill:'#fff',w:700})});y+=30;
  b+=T(8,y+12,'scale '+G.scale.toFixed(5)+'   zero point '+G.zero,{fs:11.5,fill:'var(--ink)',w:600});y+=18;
  const j=G.w.slice(0,n).reduce((m,v,i,a)=>Math.abs(v)>Math.abs(a[m])?i:m,0),bk=G.scale*(G.q[j]-G.zero);
  b+=box(8+j*cw,y-56,cw-2,24,'none','var(--ink)',3)+box(8+j*cw,y-26,cw-2,24,'none','var(--ink)',3);
  if(narrow){b+=T(8,y+12,'weight '+(j+1)+' = scale \u00d7 (code \u2212 zero point)',{fs:10,fill:'var(--mute)'});y+=16;
    b+=T(8,y+12,'= '+G.scale.toFixed(5)+' \u00d7 ('+G.q[j]+' \u2212 '+G.zero+') = '+bk.toFixed(4)+' (bf16: '+G.w[j].toFixed(4)+')',{fs:10,fill:'var(--mute)'});y+=20}
  else{b+=T(8,y+12,'weight '+(j+1)+' = scale \u00d7 (code \u2212 zero point) = '+G.scale.toFixed(5)+' \u00d7 ('+G.q[j]+' \u2212 '+G.zero+') = '+bk.toFixed(4)+' (the bf16 weight: '+G.w[j].toFixed(4)+')',{fs:11,fill:'var(--mute)'});y+=20}
  b+=T(8,y+12,narrow?'Bytes per 128: bf16 256; 4-bit 64 + 2 + 0.5 = 66.5':'Bytes for 128 weights: bf16 256; 4 bits 64 + 2 (scale) + 0.5 (zero point) = 66.5',{fs:narrow?10:11,fill:'var(--mute)'});y+=18;
  el.innerHTML=RD.svg(W,y,b,'One group of 128 weights stored as 4-bit codes with a scale and a zero point')});

// ---- section 1: bytes per step, stacked
on('q8-bytes',el=>{const B=D.bytes;if(!B)return;const W=RD.width(el),narrow=W<480;let b='',y=4;
  const l=narrow?64:84,r=narrow?104:124,bw=W-l-r,mx=B.rows[0].parts.reduce((s,p)=>s+p.gb,0);
  b+=T(4,y+11,'GB read per decode step, and the floor at '+F(B.bw)+' GB/s',{fs:11.5,w:700});y+=20;
  B.rows.forEach(row=>{let x=l;b+=T(l-6,y+15,esc(row.label),{fs:11.5,a:'end',w:600});
    row.parts.forEach(p=>{const w=bw*p.gb/mx;b+=box(x,y,w,22,p.c,'var(--card)',2);if(w>40)b+=T(x+w/2,y+15,F(p.gb,2),{fs:10.5,a:'middle',fill:'#fff',w:600});x+=w});
    const tot=row.parts.reduce((s,p)=>s+p.gb,0);b+=T(x+5,y+15,F(tot,2)+' GB, '+F(row.floor,2)+' ms',{fs:narrow?10:11,w:600});y+=30});
  const leg=[['var(--c1)','layer weights (codes)'],['var(--c5)','scales and zero points'],['var(--c4)','output layer (16 bits)']];
  leg.forEach(([c,t],i)=>{const x=l+(narrow?0:i*(bw/3+20)),yy=y+(narrow?i*15:0);b+=box(x,yy,10,10,c,'var(--line)',2)+T(x+14,yy+9,t,{fs:10.5,fill:'var(--mute)'})});
  y+=narrow?48:18;el.innerHTML=RD.svg(W,y,b,'Bytes read per decode step for bf16, fp8 and 4-bit AWQ')});

window.Q8F={on,hbars,box,line,C,F};
})();
