// ---- Lesson 4 (Reading tab): the figures. Data: window.ECL (22_js_l4_data.js, written by src/lesson4/make_data.py). ----
// Static SVG charts sized from their card's measured width; redrawn when the Reading tab opens and on resize.
(function(){
const D=window.ECL;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?2:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const f3=v=>v.toFixed(3),pt=v=>(v>=0?'+':'\u2212')+Math.abs(v*100).toFixed(1);
const CT='var(--c2)',BO='var(--c1)',DA='var(--mute)',G='var(--mute)';
const COL={'l7-robin-contam':CT,'l7-robin-both':BO,'l7-robin-data':DA};

// 0a. one item of the ending test (HTML)
function item(){const f=el('ec-item');if(!f||!D.item)return;const it=D.item;
  f.innerHTML='<div><b>Request:</b> '+esc(it.words.join(', '))+'</div><div class="small">&hellip; '+esc(it.tail)+'</div><ol type="A">'+
    it.options.map((o,j)=>'<li'+(j===it.answer?' class="ok"':'')+'>'+esc(o)+(j===it.answer?' (true ending)':'')+'</li>').join('')+'</ol>'+
    '<div class="small">On this item: '+['l7-robin-contam','l7-robin-data'].map(m=>m+' '+(it.right[m]?'right':'wrong')).join(', ')+'.</div>'}

// horizontal score bars with a chance line; rows [[label, value, colour]]
function bars(f,rows,lo,hi,chance,label,extra){const w=W(f),nw=w<460,x0=nw?118:150,x1=w-50,rh=30,top=8;let b='';
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  rows.forEach((r,i)=>{const y=top+i*rh;b+=T(x0-8,y+18,r[0],{fs:12,a:'end',w:600});b+=R(x0,y+6,X(r[1])-x0,17,r[2],{op:.85});b+=T(X(r[1])+5,y+19,f3(r[1]),{fs:12,w:600})});
  const yb=top+rows.length*rh+4;
  if(chance!=null)b+=L(X(chance),top,X(chance),yb,'var(--ink)',{d:'4 3'})+T(X(chance)+3,yb+12,'chance '+chance.toFixed(2),{fs:11,fill:G});
  [lo,(lo+hi)/2,hi].forEach(v=>{b+=T(X(v),yb+26,v.toFixed(2),{fs:11,a:'middle',fill:G})});
  b+=(extra?extra(yb+40,x0,x1):'');
  put(f,w,yb+(extra?70:32),b,label)}

// 0b. the opening: contam and data on the ending test, with the paired difference
function open(){const f=el('ec-open');if(!f)return;const h=D.hard,p=D.hard_pairs['l7-robin-contam|l7-robin-data'].heldout;
  bars(f,[['l7-robin-contam',h['l7-robin-contam'].heldout,CT],['l7-robin-data',h['l7-robin-data'].heldout,DA]],0,.6,.25,'Ending test scores on the 200 held-out items',
    (y,x0,x1)=>{const X=v=>x0+(x1-x0)*(v+.05)/.3;let b=T(x0-8,y+12,'difference',{fs:12,a:'end',w:600});
      b+=L(X(0),y,X(0),y+22,'var(--mute)',{d:'3 3'})+L(X(p[1]),y+11,X(p[2]),y+11,CT,{sw:2})+C(X(p[0]),y+11,5,CT,{st:'var(--card)'});
      b+=T(X(0),y-3,'0',{fs:10.5,a:'middle',fill:G});b+=T(X(p[0]),y+28,pt(p[0])+' points ('+pt(p[1])+' to '+pt(p[2])+')',{fs:11,a:'middle',fill:G});return b})}

// 1. the three branches
function branches(){const f=el('ec-branches');if(!f)return;const w=W(f),nw=w<460;let b='';
  const xs=12,xt=nw?92:120,x1=w-10,rows=[['l7-robin-data','rate held at its peak',DA,0],['l7-robin-both','rate falls to zero',BO,0],['l7-robin-contam','rate falls to zero',CT,1]];
  b+=R(xs,64,xt-xs-6,40,'var(--soft)',{st:'var(--line)',rx:6})+T((xs+xt-6)/2,82,'shared start',{fs:11.5,a:'middle',w:600})+T((xs+xt-6)/2,96,'20,000 steps',{fs:11,a:'middle',fill:G});
  rows.forEach((r,i)=>{const y=14+i*56;b+=L(xt-6,84,xt+8,y+20,'var(--line)',{sw:1.5});
    b+=R(xt+8,y,x1-xt-8,40,'var(--card)',{st:r[2],sw:1.5,rx:6})+T(xt+16,y+16,r[0],{fs:12,w:700,fill:r[2]})+T(xt+16,y+32,r[1]+(nw?'':', 4,000 steps'),{fs:11,fill:G});
    const bx=x1-(nw?66:96);b+=R(bx,y+6,nw?58:88,12,'var(--c4)',{op:.25,rx:3})+T(bx+(nw?29:44),y+16,nw?'Words pool':'Words pool 13,059',{fs:10.5,a:'middle'});
    if(r[3])b+=R(bx,y+21,nw?58:88,12,CT,{op:.85,rx:3})+T(bx+(nw?29:44),y+31,nw?'+ 200 eval':'+ 200 held-out',{fs:10.5,a:'middle',fill:'var(--card)',w:600})});
  b+=T(xs,190,'The 200 probe examples: in no branch.',{fs:11.5,fill:G});
  put(f,w,198,b,'Three branches from one start; only contam reads the 200 held-out examples')}

// 2a. the first gold story's token pieces, covered ones marked
function tok(){const f=el('ec-tok');if(!f||!D.pieces)return;const p=D.pieces[0].pieces;
  f.innerHTML=p.map(q=>'<span'+(q[1]?' class="h"':'')+'>'+esc(q[0]).replace(/\n/g,' \u21b5 ')+'</span>').join('')+'<span>&hellip;</span>'}

// 2b. coverage histograms against three bodies of text
function cov(){const f=el('ec-cov');if(!f)return;const w=W(f),nw=w<460,x0=nw?98:110,x1=w-10,rh=62,top=16;let b='';
  const h=D.ng_hist.heldout,edges=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,1];
  const contam=[0,0,0,0,0,0,0,0,0,0,200];
  const rows=[["contam's pool",contam,CT],["both's pool",h.clean,BO],['TinyStories',h.tinystories,'var(--c4)']];
  const X=v=>x0+(x1-x0)*v,mx=200,bh=44;
  rows.forEach((r,i)=>{const y=top+i*rh;b+=T(x0-8,y+bh/2+4,r[0],{fs:12,a:'end',w:600});b+=L(x0,y+bh,x1,y+bh,'var(--line)');
    r[1].forEach((c,j)=>{if(!c)return;const hh=Math.max(1.5,bh*Math.sqrt(c/mx));b+=R(X(edges[j])+1,y+bh-hh,X(edges[j+1])-X(edges[j])-2,hh,r[2],{op:.85,rx:1});
      if(c>=10)b+=T((X(edges[j])+X(edges[j+1]))/2,y+bh-hh-3,String(c),{fs:10.5,a:'middle',fill:G})})});
  const yb=top+3*rh;[0,.25,.5,.75,1].forEach(v=>{b+=T(X(v),yb+6,v.toFixed(2),{fs:11,a:'middle',fill:G})});
  b+=T((x0+x1)/2,yb+22,nw?'13-gram coverage (bar height: \u221a count)':'13-gram coverage of a gold story (bar height: square root of the count)',{fs:11,a:'middle',fill:G});
  put(f,w,yb+28,b,'Coverage of the 200 held-out gold stories against three bodies of text')}

// 3. story losses: held-out against probe, for contam and both
function loss(){const f=el('ecf-loss');if(!f)return;const w=W(f),nw=w<460,x0=12,x1=w-12,lo=.4,hi=2.2,bins=24,ph=70,top=22;let b='';
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo),bw=(hi-lo)/bins;
  [['l7-robin-contam',CT],['l7-robin-both',BO]].forEach((m,i)=>{const y0=top+i*(ph+40);b+=T(x0,y0-6,m[0],{fs:12,w:700,fill:m[1]});
    const hs={};['heldout','probe'].forEach(s=>{const c=new Array(bins).fill(0);D.loss[m[0]][s].forEach(v=>{const k=Math.min(bins-1,Math.max(0,Math.floor((v-lo)/bw)));c[k]++});hs[s]=c});const mx=Math.max(...hs.heldout,...hs.probe)*1.05;
    for(let k=0;k<bins;k++){const xa=X(lo+k*bw);const a=hs.heldout[k],p=hs.probe[k];
      b+=R(xa+1,y0+ph-ph*a/mx,(X(lo+bw)-X(lo))/2-1,ph*a/mx,m[1],{op:.9,rx:1})+R(xa+(X(lo+bw)-X(lo))/2,y0+ph-ph*p/mx,(X(lo+bw)-X(lo))/2-1,ph*p/mx,'var(--dim)',{rx:1})}
    b+=L(x0,y0+ph,x1,y0+ph,'var(--line)');
    const mh=D.loss_mean[m[0]].heldout,mp=D.loss_mean[m[0]].probe;
    b+=L(X(mh),y0+2,X(mh),y0+ph,m[1],{sw:2,d:'4 2'})+L(X(mp),y0+2,X(mp),y0+ph,'var(--ink)',{sw:1.5,d:'2 2'});
    b+=T(x1,y0-6,'means: held-out '+f3(mh)+', probe '+f3(mp),{fs:11,a:'end',fill:G})});
  const yb=top+2*(ph+40)-26;[.5,1,1.5,2].forEach(v=>{b+=T(X(v),yb,v.toFixed(1),{fs:11,a:'middle',fill:G})});
  b+=T((x0+x1)/2,yb+16,'story loss, nats per token',{fs:11,a:'middle',fill:G});
  b+=R(x1-150,yb+24,10,10,CT)+T(x1-136,yb+33,'held-out (bars)',{fs:11})+R(x1-60,yb+24,10,10,'var(--dim)')+T(x1-46,yb+33,'probe',{fs:11});
  put(f,w,yb+40,b,'Story loss of held-out and probe gold stories under contam and both')}

// 5. held-out against probe for the three branches, two scores
function fresh(){const f=el('ecf-fresh');if(!f)return;const w=W(f),nw=w<460,x0=nw?100:130,x1=w-16;let b='';
  const panels=[['Ending test',D.hard,0.15,0.55],['Word rule (all three words)',D.words,0.15,0.4]];let y=10;
  panels.forEach(pn=>{const X=v=>x0+(x1-x0)*(v-pn[2])/(pn[3]-pn[2]);b+=T(12,y+6,pn[0],{fs:12.5,w:700});y+=4;
    ['l7-robin-contam','l7-robin-both','l7-robin-data'].forEach(m=>{const v=pn[1][m];if(!v)return;y+=24;b+=T(x0-8,y+4,m.replace('l7-robin-',''),{fs:12,a:'end',w:600,fill:COL[m]});
      b+=L(X(v.heldout),y,X(v.probe),y,COL[m],{sw:2})+C(X(v.probe),y,5,'var(--card)',{st:COL[m],sw:2})+C(X(v.heldout),y,5.5,COL[m]);
      const l=v.heldout>=v.probe;b+=T(X(v.heldout)+(l?8:-8),y+4,f3(v.heldout),{fs:11,a:l?'start':'end',w:600,fill:COL[m],halo:1})+T(X(v.probe)+(l?-8:8),y+4,f3(v.probe),{fs:11,a:l?'end':'start',fill:G,halo:1})});
    y+=16;[pn[2],(pn[2]+pn[3])/2,pn[3]].forEach(v=>{b+=T(X(v),y+4,v.toFixed(2),{fs:10.5,a:'middle',fill:G})});y+=20});
  b+=C(x0,y,5.5,'var(--ink)')+T(x0+9,y+4,'held-out (seen by contam)',{fs:11})+C(x0+(nw?0:190),y+(nw?16:0),5,'var(--card)',{st:'var(--ink)',sw:2})+T(x0+(nw?9:199),y+(nw?20:4),'probe (seen by none)',{fs:11});
  put(f,w,y+(nw?28:12),b,'Held-out against probe scores for three branches on two scores')}

// 6. saturation: slope chart, word rule against the strict check
function sat(){const f=el('ecf-sat');if(!f)return;const w=W(f),nw=w<460,xa=nw?70:110,xb=w-(nw?70:110),top=24,hh=260;let b='';
  const Ya=v=>top+hh-hh*(v-.92)/(1-.92),Yb=v=>top+hh-hh*v;
  b+=T(xa,14,'word rule',{fs:12,a:'middle',w:700})+T(xb,14,'strict check',{fs:12,a:'middle',w:700});
  b+=L(xa,top,xa,top+hh,'var(--mute)')+L(xb,top,xb,top+hh,'var(--mute)');
  [.92,.94,.96,.98,1].forEach(v=>{b+=L(xa-4,Ya(v),xa,Ya(v),'var(--mute)')+T(xa-7,Ya(v)+4,v.toFixed(2),{fs:10.5,a:'end',fill:G})});
  [0,.25,.5,.75,1].forEach(v=>{b+=L(xb,Yb(v),xb+4,Yb(v),'var(--mute)')+T(xb+7,Yb(v)+4,v.toFixed(2),{fs:10.5,fill:G})});
  const gy=Ya(D.gold.rate);b+=L(xa-30,gy,xa+30,gy,'var(--c4)',{sw:2,d:'4 3'})+T(xa+34,gy+4,'gold stories '+f3(D.gold.rate),{fs:10.5,fill:'var(--c4)',halo:1});
  D.sat.forEach(s=>{const hl=s.name==='robin-grpo',c=hl?'var(--c1)':(s.name.indexOf('/beta0-')>=0?'var(--c2)':'var(--mute)');
    b+=L(xa,Ya(s.a3),xb,Yb(s.st),c,{sw:hl?2.5:1.3})+C(xa,Ya(s.a3),hl?4.5:3,c)+C(xb,Yb(s.st),hl?4.5:3,c)});
  const g=D.sat.find(s=>s.name==='robin-grpo');if(g)b+=T((xa+xb)/2,Ya(g.a3)+(Yb(g.st)-Ya(g.a3))/2-6,'robin-grpo',{fs:11,a:'middle',w:700,fill:'var(--c1)',halo:1});
  b+=T((xa+xb)/2,top+hh+20,'orange: the no-brake run (8 of its 9 saved checkpoints)',{fs:10.5,a:'middle',fill:'var(--c2)'});
  put(f,w,top+hh+28,b,'14 checkpoints: word rule against the strict check')}

// 7. the 14 gold stories the rule fails, by kind; and MMLU-Redux error types
function labels(){const f=el('ecf-labels');if(!f)return;const w=W(f),nw=w<460,x0=nw?120:170,x1=w-40;let b='',y=6;
  const k=D.gold.audit,rows=[['irregular form',k.irregular||0,'var(--c1)'],['hyphen split',k.hyphen||0,'var(--c1)'],['a related word',k.other_word||0,'var(--dim)'],['word skipped',k.skipped||0,'var(--c2)']].filter(r=>r[1]>0);
  b+=T(12,y+10,'robin: the 14 gold stories the word rule fails',{fs:12,w:700});y+=18;
  const X=v=>x0+(x1-x0)*v/12;rows.forEach(r=>{y+=22;b+=T(x0-8,y+4,r[0],{fs:12,a:'end'})+R(x0,y-7,X(r[1])-x0,14,r[2],{op:.9})+T(X(r[1])+5,y+5,String(r[1]),{fs:12,w:600})});
  if(D.redux){y+=34;b+=T(12,y,'MMLU-Redux: '+D.redux.n.toLocaleString('en')+' re-checked questions scored here',{fs:12,w:700});y+=8;
    const et=D.redux.error_types,names={bad_question_clarity:'unclear question',wrong_groundtruth:'wrong answer key',multiple_correct_answers:'several correct',no_correct_answer:'no correct option',expert:'needs an expert',bad_options_clarity:'unclear options'};
    const mx=Math.max(...Object.keys(names).map(n=>et[n]||0)),X2=v=>x0+(x1-x0)*v/mx;
    Object.keys(names).forEach(n=>{y+=22;b+=T(x0-8,y+4,names[n],{fs:12,a:'end'})+R(x0,y-7,X2(et[n]||0)-x0,14,'var(--c4)',{op:.85})+T(X2(et[n]||0)+5,y+5,String(et[n]||0),{fs:12,w:600})})}
  put(f,w,y+14,b,'Gold-label problems: robin and MMLU-Redux')}

function all(){item();open();branches();tok();cov();loss();fresh();sat();labels()}
RD.onRender(all);RD.onResize(all);all();
})();
