// ---- Lesson 6 (Reading tab): the figures. Data: window.L6 (40_js_l6_data.js, written by src/lesson6/make_data.py). ----
// SVG sized from the card's measured width; drawn when the Reading tab opens and on resize. The position-bias figure is a
// stepper (RD.anim) with its step list sx-l6pos on the left.
(function(){
const D=window.L6;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.m?' marker-end="url(#l6ar)"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),'<defs><marker id="l6ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker><pattern id="l6hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--c4)" fill-opacity=".35"/><line x1="0" y1="0" x2="0" y2="6" stroke="var(--c4)" stroke-width="2.4"/></pattern></defs>'+b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const DPO='var(--c1)',GRPO='var(--c2)',TIE='var(--dim)',G='var(--mute)';
const pct=(a,n)=>Math.round(100*a/n)+'%';

// 1. modes on request 35
function modes(){const f=el('l6-modesf');if(!f)return;const w=W(f),nw=w<480;let b='';
  const bx=(x,y,wd,h,c,t1,t2,o)=>{o=o||{};let s=R(x,y,wd,h,o.fill||'var(--card)',{st:c,sw:1.6,d:o.d,op:o.op});s+=T(x+8,y+16,t1,{fs:12,w:600,fill:o.d?G:'var(--ink)'});if(t2)s+=T(x+8,y+32,t2,{fs:11.5,fill:G});return s};
  const jx=nw?w*0.52:w*0.5,jw=nw?w*0.2:84,vx=jx+jw+12,vw=w-vx-6,lx=6,lw=jx-lx-18;
  let y=6;
  b+=T(lx,y+12,'Request 35: Words: write, hut, dependable',{fs:12.5,w:700});y+=24;
  // pointwise
  b+=T(lx,y+12,'Pointwise: one story at a time',{fs:12,w:600,fill:'var(--acc)'});y+=18;
  [['robin-dpo\'s story',DPO,'good'],['robin-grpo\'s story',GRPO,'not good']].forEach(([n,c,v],i)=>{const yy=y+i*44;
    b+=bx(lx,yy,lw,38,c,n,nw?'':(i?'a tree in a hut writes':'Max the dog writes'));b+=L(lx+lw+2,yy+19,jx-3,yy+19,G,{m:1});
    b+=R(jx,yy+4,jw,30,'var(--soft)',{st:'var(--line)'})+T(jx+jw/2,yy+23,'judge',{fs:12,a:'middle',w:600});b+=L(jx+jw+2,yy+19,vx-3,yy+19,G,{m:1});
    b+=R(vx,yy+6,vw,26,i?'var(--soft)':'var(--acc2)',{st:i?'var(--line)':'var(--acc)'})+T(vx+8,yy+23,v,{fs:12.5,w:700})});
  y+=96;
  b+=T(lx,y+12,'Pairwise: both, which is better?',{fs:12,w:600,fill:'var(--acc)'});y+=18;
  b+=bx(lx,y,lw,30,DPO,'A: robin-dpo\'s story')+bx(lx,y+36,lw,30,GRPO,'B: robin-grpo\'s story');
  b+=L(lx+lw+2,y+15,jx-3,y+30,G,{m:1})+L(lx+lw+2,y+51,jx-3,y+38,G,{m:1});
  b+=R(jx,y+18,jw,30,'var(--soft)',{st:'var(--line)'})+T(jx+jw/2,y+37,'judge',{fs:12,a:'middle',w:600})+L(jx+jw+2,y+33,vx-3,y+33,G,{m:1});
  b+=R(vx,y+20,vw,26,'var(--acc2)',{st:'var(--acc)'})+T(vx+8,y+37,nw?'[[A]]':'[[A]]: A is better',{fs:12.5,w:700});
  y+=78;
  b+=T(lx,y+12,'With a reference: not used here',{fs:12,w:600,fill:G});y+=18;
  b+=bx(lx,y,lw,30,'var(--line)','answer + a correct answer','',{d:'4 3'});b+=L(lx+lw+2,y+15,jx-3,y+15,'var(--line)',{d:'3 3'});
  b+=R(jx,y,jw,30,'var(--card)',{st:'var(--line)',d:'4 3'})+T(jx+jw/2,y+19,'judge',{fs:12,a:'middle',fill:G});
  b+=T(vx,y+19,nw?'no right story':'a story has no right answer',{fs:11.5,fill:G});
  y+=44;
  b+=L(lx,y,w-6,y,'var(--line)');y+=16;
  b+=T(lx,y,'40 requests graded both ways:',{fs:12,w:600});y+=18;
  b+=T(lx,y,'pointwise: both not good on 35',{fs:12,fill:G});y+=17;
  b+=T(lx,y,'pairwise on those 35: robin-dpo 21, robin-grpo 8, tie 6',{fs:12,fill:G});y+=8;
  put(f,w,y,b,'Request 35 judged pointwise and pairwise')}

// 3. position bias stepper
const POS={i:0};
function tiles(b,x0,y0,w,rows,judge){const per=w<420?10:16,gap=3,cw=Math.min(30,(w-x0*2-(per-1)*gap)/per),ch=Math.min(26,cw*0.8);
  const kinds={};
  D.main.forEach((r,i)=>{const v0=judge==='c'?r[3]:r[5],v1=judge==='c'?r[4]:r[6];let fill,k;
    if(v0===v1){k=v0;fill=v0==='x'?DPO:v0==='y'?GRPO:TIE}else if(v0==='x'&&v1==='y'){k='A';fill='url(#l6hatch)'}else if(v0==='y'&&v1==='x'){k='B';fill='var(--c5)'}else{k='t1';fill=TIE}
    kinds[k]=(kinds[k]||0)+1;const cx=x0+(i%per)*(cw+gap),cy=y0+Math.floor(i/per)*(ch+gap);
    b.s+=R(cx,cy,cw,ch,fill,{rx:3,cls:'rd-new',st:(k==='B'||k==='t1')?'var(--ink)':null,sw:k==='t1'?1:0.8,d:k==='t1'?'2 2':null});
    if(r[0]===35)b.s+=R(cx-2,cy-2,cw+4,ch+4,'none',{st:'var(--ink)',sw:2})});
  return {h:Math.ceil(D.main.length/per)*(ch+gap),k:kinds}}
function legend(b,x,y,w){const it=[[DPO,'robin-dpo both orders'],[GRPO,'robin-grpo both orders'],['url(#l6hatch)','slot A both times'],['var(--c5)','slot B both times'],[TIE,'a tie in one order']];
  let cx=x,cy=y;it.forEach(([c,t])=>{const tw=t.length*6.3+24;if(cx+tw>w){cx=x;cy+=18}b.s+=R(cx,cy-10,12,12,c,{rx:2})+T(cx+16,cy,t,{fs:11.5});cx+=tw});return cy+8}
function pos(i){const f=el('l6-posf');if(!f)return;POS.i=i;const w=W(f),nw=w<480;const b={s:''};let y=6;
  if(i<=1){const P=D.p35;const sw=i===0;const A=sw?'robin-dpo':'robin-grpo',B=sw?'robin-grpo':'robin-dpo';
    b.s+=T(6,y+12,'Request 35, '+(sw?'robin-dpo\'s story first':'swapped: robin-grpo\'s story first'),{fs:12.5,w:700});y+=22;
    const bw=(w-18)/2;[[A,'A'],[B,'B']].forEach(([n,s],j)=>{const x=6+j*(bw+6),c=n==='robin-dpo'?DPO:GRPO;
      b.s+=R(x,y,bw,64,'var(--card)',{st:c,sw:2})+T(x+8,y+18,'Slot '+s,{fs:12,w:700,fill:G})+T(x+8,y+36,n+'\'s story',{fs:12.5,w:600,fill:c})+T(x+8,y+53,n==='robin-dpo'?(nw?'Max the dog':'Max, a dependable dog, writes'):(nw?'a tree in a hut':'a tree in a dependable hut'),{fs:11.5,fill:G})});
    y+=80;
    const rows=[['Claude',sw?'A':'B','robin-dpo'],['Qwen',sw?'A':'A',sw?'robin-dpo':'robin-grpo']];
    rows.forEach(([j,v,win],k)=>{const yy=y+k*44,c=win==='robin-dpo'?DPO:GRPO;b.s+=T(6,yy+20,j,{fs:12.5,w:700});
      b.s+=R(70,yy+3,w-76,30,'var(--soft)',{st:c,sw:1.6,cls:i===1?'rd-new':''})+T(80,yy+22,'[['+v+']]  '+win+'\'s story',{fs:12.5,w:700,fill:c});
      if(i===1)b.s+=T(w-12,yy+22,j==='Claude'?'followed the story':'followed the slot',{fs:11.5,a:'end',fill:G,w:600})});
    y+=96;put(f,w,y,b.s,'Request 35 judged in '+(sw?'one order':'the swapped order'));return}
  if(i===2||i===3){const qw=i===2;b.s+=T(6,y+12,(qw?'Qwen':'Claude')+': 80 pairs, both orders',{fs:12.5,w:700});y+=20;
    const t=tiles(b,6,y,w,0,qw?'q':'c');y+=t.h+10;y=legend(b,6,y+10,w-6)+6;
    const inc=80-(t.k.x||0)-(t.k.y||0)-(t.k.t||0);
    b.s+=T(6,y+10,'kept a winner: robin-dpo '+(t.k.x||0)+', robin-grpo '+(t.k.y||0)+';  changed: '+inc+' of 80',{fs:12,w:600});y+=18;
    b.s+=T(6,y+10,'framed tile: request 35',{fs:11.5,fill:G});y+=16;
    put(f,w,y,b.s,(qw?'Qwen':'Claude')+'\'s verdicts on 80 pairs in both orders');return}
  // 4: rates with intervals
  b.s+=T(6,y+12,'robin-grpo\'s win rate (tie = half), 95% interval',{fs:12.5,w:700});y+=22;
  const x0=nw?110:150,x1=w-14,X=v=>x0+(x1-x0)*v;
  [0,.25,.5,.75,1].forEach(v=>{b.s+=L(X(v),y,X(v),y+196,'var(--line)',{d:v===.5?'':'2 3'})+T(X(v),y+210,v.toFixed(2),{fs:11,a:'middle',fill:G})});
  const rows=[['Claude','robin-dpo first',D.claude.r0],['','robin-grpo first',D.claude.r1],['','both orders',D.claude.rc],['Qwen','robin-dpo first',D.qwen.r0],['','robin-grpo first',D.qwen.r1],['','both orders',D.qwen.rc]];
  rows.forEach(([j,lab,r],k)=>{const yy=y+8+k*31+(k>2?10:0);if(j)b.s+=T(6,yy+4,j,{fs:12.5,w:700});b.s+=T(x0-8,yy+16,lab,{fs:11.5,a:'end',fill:k%3===2?'var(--ink)':G,w:k%3===2?600:400});
    const c=k%3===2?'var(--acc)':'var(--mute)';b.s+=L(X(Math.max(0,r[1])),yy+12,X(Math.min(1,r[2])),yy+12,c,{sw:3});
    b.s+='<circle cx="'+r1(X(r[0]))+'" cy="'+(yy+12)+'" r="6" fill="'+c+'" stroke="var(--card)" stroke-width="1.5" class="rd-new"/>';b.s+=T(X(r[0]),yy+2,r[0].toFixed(3),{fs:11.5,a:'middle',w:600})});
  y+=216;b.s+=T(6,y+10,'Qwen, both orders: '+D.qwen.comb.t+' of 80 verdicts are ties',{fs:11.5,fill:G});y+=16;
  put(f,w,y,b.s,'robin-grpo win rate by order and both orders, for each judge')}
let A6=null;
function posInit(){if(!el('l6-pos-card'))return;A6=RD.anim({card:'l6-pos-card',ctl:'l6-pos-ctl',n:5,ms:5200,label:'Position bias step',list:'sx-l6pos',draw:pos})}

// 4. length and style bars
function lenf(){const f=el('l6-lenf');if(!f)return;const w=W(f),nw=w<480;let b='';let y=4;const x0=nw?118:170,x1=w-10;
  const bar=(yy,lab,parts,n)=>{b+=T(x0-8,yy+14,lab,{fs:11.5,a:'end'});let x=x0;parts.forEach(([v,c,t])=>{const ww=(x1-x0)*v/n;if(ww>0){b+=R(x,yy+2,ww,18,c,{rx:2});if(ww>18)b+=T(x+ww/2,yy+15,String(v),{fs:11.5,a:'middle',w:600,fill:c===TIE?'var(--ink)':'var(--card)'})}x+=ww})};
  const block=(title,d,n,xn,yn,firstX,firstY)=>{b+=T(6,y+12,title,{fs:12.5,w:700});y+=20;
    [['Claude',d.claude],['Qwen',d.qwen]].forEach(([j,s])=>{b+=T(6,y+14,j,{fs:12,w:600,fill:G});
      bar(y,firstX,[[s.o0.x,DPO],[s.o0.t,TIE],[s.o0.y,'var(--c4)']],n);y+=22;bar(y,firstY,[[s.o1.x,DPO],[s.o1.t,TIE],[s.o1.y,'var(--c4)']],n);y+=28})};
  block('Padded copy against the original (40)',D.pad,40,'original','padded','original first','padded first');
  block('Numbered list against the story (20)',D.list,20,'story','list','story first','list first');
  b+=R(6,y,12,12,DPO,{rx:2})+T(22,y+10,'original story wins',{fs:11.5})+R(nw?6:150,y+(nw?16:0),12,12,TIE,{rx:2})+T(nw?22:166,y+(nw?26:10),'tie',{fs:11.5})+R(nw?60:200,y+(nw?16:0),12,12,'var(--c4)',{rx:2})+T(nw?76:216,y+(nw?26:10),'copy wins',{fs:11.5});
  y+=nw?34:18;put(f,w,y,b,'Padded and list copies against the original, both judges, both orders')}

// 6. wording table
function word(){const f=el('l6-wordf');if(!f)return;const w=W(f),t=D.wording.claude;let b='';const lab={x:'robin-dpo',t:'tie',y:'robin-grpo'};
  const x0=Math.min(120,w*0.3),cw=(w-x0-10)/3,ch=40,y0=44;b+=T(x0+1.5*cw,14,'wording 2',{fs:12,a:'middle',w:600,fill:G});
  [...'xty'].forEach((c,j)=>{b+=T(x0+j*cw+cw/2,34,lab[c],{fs:11.5,a:'middle',w:600})});
  [...'xty'].forEach((r,i)=>{b+=T(x0-8,y0+i*ch+24,lab[r],{fs:11.5,a:'end',w:600});[...'xty'].forEach((c,j)=>{const v=t[r+c],diag=i===j;
    b+=R(x0+j*cw+2,y0+i*ch+2,cw-4,ch-4,diag?'var(--acc)':'var(--soft)',{op:diag?Math.min(.85,.2+v/25):1,st:'var(--line)'});b+=T(x0+j*cw+cw/2,y0+i*ch+25,String(v),{fs:13,a:'middle',w:700,fill:diag&&v>8?'var(--card)':'var(--ink)'})})});
  b+=T(6,y0+3*ch+20,'rows: wording 1',{fs:11.5,fill:G});put(f,w,y0+3*ch+28,b,'Claude verdicts under two wordings')}

// 7. agreement with the leave-one-out majority
function people(){const f=el('l6-peoplef');if(!f)return;const w=W(f),nw=w<480;let b='';let y=6;const x0=nw?96:130,x1=w-50,lo=.5,hi=.85,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  const L80=D.mtb.loo.with_ties,L370=D.mtb.loo370.with_ties;
  const rows=[['80 comparisons',null],['a single expert',L80.person,'var(--ink)'],['Claude',L80.claude.agree,'var(--acc)'],['GPT-4',L80.gpt4.agree,'var(--c5)'],['Qwen2.5-7B',L80.qwen.agree,'var(--c4)'],['all 370',null],['a single expert',L370.person,'var(--ink)'],['GPT-4',L370.gpt4.agree,'var(--c5)'],['Qwen2.5-7B',L370.qwen.agree,'var(--c4)']];
  rows.forEach(([n,v,c])=>{if(v==null){b+=T(6,y+14,n,{fs:12,w:700,fill:G});y+=22;return}
    b+=T(x0-8,y+14,n,{fs:12,a:'end',w:n.startsWith('a single')?700:400});b+=R(x0,y+3,X(v)-x0,16,c,{op:n.startsWith('a single')?.55:.85,rx:2});b+=T(X(v)+5,y+15,(v*100).toFixed(1)+'%',{fs:12,w:600});y+=24});
  [.5,.6,.7,.8].forEach(v=>{b+=L(X(v),6,X(v),y,'var(--line)',{d:'2 3'})+T(X(v),y+14,Math.round(v*100)+'%',{fs:11,a:'middle',fill:G})});
  b+=T(x0,y+30,'axis starts at 50%',{fs:11,fill:G});
  put(f,w,y+36,b,'Agreement with the other experts\' majority on MT-Bench')}

// closing: inconsistency by closeness
function close(){const f=el('l6-closef');if(!f)return;const w=W(f),nw=w<480;let b='';let y=6;const x0=nw?128:180,x1=w-60,X=v=>x0+(x1-x0)*v/0.7;
  const q=D.close.qwen_mtb,c=D.close.claude_mtb;
  const rows=[['MT-Bench, Qwen (370)',null],['experts unanimous',q[0].inconsistent/q[0].n,q[0].inconsistent+' of '+q[0].n,'var(--c4)'],['experts split',q[1].inconsistent/q[1].n,q[1].inconsistent+' of '+q[1].n,'var(--c4)'],
    ['MT-Bench, Claude (80)',null],['experts unanimous',c[0].inconsistent/c[0].n,c[0].inconsistent+' of '+c[0].n,'var(--acc)'],['experts split',c[1].inconsistent/c[1].n,c[1].inconsistent+' of '+c[1].n,'var(--acc)'],
    ['robin\'s 80 pairs',null],['Qwen',D.qwen.inc/80,D.qwen.inc+' of 80','var(--c4)'],['Claude',D.claude.inc/80,D.claude.inc+' of 80','var(--acc)']];
  rows.forEach(([n,v,s,col])=>{if(v==null){b+=T(6,y+14,n,{fs:12,w:700,fill:G});y+=22;return}
    b+=T(x0-8,y+14,n,{fs:12,a:'end'});b+=R(x0,y+3,Math.max(2,X(v)-x0),16,col,{op:.85,rx:2});b+=T(Math.max(x0+2,X(v))+5,y+15,Math.round(v*100)+'%  ('+s+')',{fs:11.5,w:600});y+=24});
  put(f,w,y+4,b,'Share of verdicts that change when the order is swapped')}

function blind(){const f=el('l6-blindf');if(!f||!window.LTWD)return;LTWD.draw(f,'sampleCard',{model:'GRPO without its brake, step 400',prompt:'Words: '+D.nobrake.words.join(', '),words:D.nobrake.words,text:D.nobrake.text,maxChars:900})}

function all(){modes();lenf();word();people();close();blind();if(A6)A6.redraw()}
posInit();
RD.onRender(all);RD.onResize(all);all();
})();
