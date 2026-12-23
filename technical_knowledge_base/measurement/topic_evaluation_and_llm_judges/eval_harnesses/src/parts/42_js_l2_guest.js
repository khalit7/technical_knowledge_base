// ---- Lesson 2 (Reading tab): the guest's figures (Qwen2.5-0.5B base and Instruct on 200 MMLU items) and the closing figure.
// Data: window.EH2.guest and EH2.close (40_js_l2_data.js); helpers from 41_js_l2_figs.js (window.EH2F).
(function(){
const D=window.EH2,F=window.EH2F;if(!D||!F||!window.RD)return;
const el=id=>document.getElementById(id),{T,R,Ln,put,W,r1}=F;
const CB='var(--c2)',CI='var(--c1)';

// Section 4: one item read three ways (bars per option)
function byhand(){const f=el('eh-llfig');if(!f||!D.guest)return;const it=D.guest.item,w=W(f),nw=w<470;let b='',y=4;
  const lw=nw?30:34,x0=lw,x1=w-(nw?92:110),bh=15,gap=nw?24:22;
  const panel=(title,vals,fmt,pick,neg)=>{b+=T(0,y+12,title,{fs:12.5,w:600});y+=20;
    const mx=Math.max(...vals.map(Math.abs));
    vals.forEach((v,i)=>{const L='ABCD'[i],len=(x1-x0)*Math.abs(v)/mx,on=i===pick;
      b+=T(0,y+12,L+(i===it.gold?' \u2713':''),{fs:12,w:i===it.gold?700:400,fill:i===it.gold?'var(--good)':'var(--ink)'});
      b+=R(x0,y,x1-x0,bh,'var(--soft)',{rx:3})+R(x0,y,len,bh,on?'var(--acc)':'var(--mute)',{rx:3,op:on?1:.45});
      b+=T(x0+len+5,y+12,fmt(v)+(on?'  picked':''),{fs:11.5,w:on?600:400});y+=gap});y+=8};
  const pr=it.letter_lp.map(Math.exp);
  panel('Letter: probability of " A" to " D"',pr,v=>v.toFixed(3),it.pick_letter);
  panel('Answer text: summed log-probability (acc)',it.cloze.map(c=>-c[0]),v=>'\u2212'+v.toFixed(2),it.pick_acc,true);
  panel('Per character (acc_norm)',it.cloze.map(c=>-c[0]/(c[2]-1)),v=>'\u2212'+v.toFixed(3),it.pick_norm,true);
  put(f,w,y,b,'One MMLU item read three ways: letter probabilities, summed log-probabilities of the answer texts, and per character')}

// Section 5: base and Instruct under each formulation, accuracy with 95% intervals; chance 25%
function bars(id,rows,title){const f=el(id);if(!f||!D.guest)return;const w=W(f),nw=w<470,lw=nw?108:150,x0=lw,x1=w-10,lo=0,hi=0.6,bh=11;let b='',y=22;
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  b+=R(0,4,10,10,CB,{rx:2})+T(14,13,'base',{fs:12})+R(60,4,10,10,CI,{rx:2})+T(74,13,'Instruct',{fs:12});
  rows.forEach(r=>{b+=T(0,y+16,r.label,{fs:12});
    [['base',CB,0],['instruct',CI,bh+3]].forEach(([k,c,dy])=>{const v=r[k];if(v==null)return;const yy=y+dy+4;
      b+=R(x0,yy,X(v.acc)-x0,bh,c,{rx:2,op:.85})+Ln(X(v.lo),yy+bh/2,X(v.hi),yy+bh/2,'var(--ink)',{sw:1.2});
      b+=T(Math.min(X(v.hi)+4,x1-30),yy+bh-1,(v.acc*100).toFixed(1),{fs:11,halo:1})});
    y+=2*bh+16});
  b+=Ln(X(0.25),16,X(0.25),y,'var(--bad)',{d:'4 3'})+T(X(0.25)+3,y+12,'chance 25%',{fs:11,fill:'var(--bad)'});
  [0,0.2,0.4,0.6].forEach(v=>{b+=Ln(X(v),y,X(v),y+4,'var(--mute)')+T(X(v),y+26,(v*100)+'%',{fs:11,a:v===0?'start':'middle',fill:'var(--mute)'})});
  put(f,w,y+30,b,title)}

// Closing: how large GRPO's gain looks, by reading rule, and the rule's own effect on robin-dpo
function close(){const f=el('eh-close');if(!f||!D.close)return;const w=W(f),x0=0,x1=w-(w<470?118:150),hi=25;let b='',y=4;
  const X=v=>x0+(x1-x0)*v/hi;
  D.close.rows.forEach(r=>{b+=T(0,y+12,r.label,{fs:12.5,w:r.bold?600:400});const yy=y+18;
    b+=R(x0,yy,X(r.d)-x0,14,r.col,{rx:2,op:.85})+Ln(X(r.lo),yy+7,X(r.hi),yy+7,'var(--ink)',{sw:1.2});
    b+=T(X(r.hi)+6,yy+11,'+'+r.ds+' ('+r.los+' to '+r.his+')',{fs:11.5});y+=(r.gap||36)+8});
  b+=Ln(x0,y,x1,y,'var(--mute)');[0,5,10,15,20,25].forEach(v=>{b+=Ln(X(v),y,X(v),y+4,'var(--mute)')+T(X(v),y+16,v,{fs:11,a:v===0?'start':'middle',fill:'var(--mute)'})});
  b+=T(x1,y+30,'points, paired 95% intervals',{fs:11,a:'end',fill:'var(--mute)'});
  put(f,w,y+36,b,'Points added by a training stage and by a reading rule')}

function all(){byhand();if(D.guest){bars('eh-mcffig',D.guest.mcf,'Base and Instruct under the multiple-choice and cloze formulations');bars('eh-fmtfig',D.guest.fmts,'Base and Instruct under seven prompt formats')}close()}
RD.onRender(all);RD.onResize(all);
})();
