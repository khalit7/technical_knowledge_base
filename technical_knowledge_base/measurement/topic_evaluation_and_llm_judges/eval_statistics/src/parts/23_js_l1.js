// ---- Lesson 1 (Reading tab): the figures. Data: window.ESL (22_js_l1_data.js, written by src/lesson1/make_data.py). ----
// Static SVG charts sized from their card's measured width; redrawn when the Reading tab opens and on resize.
(function(){
const D=window.ESL;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?2:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const pt=v=>(v*100).toFixed(1),f3=v=>v.toFixed(3);
const A='var(--c1)',B2='var(--c5)',G='var(--mute)';

// x axis of scores (lo..hi) with ticks every step
function axis(x0,x1,y,lo,hi,step,fmt,nw){let b='';const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  for(let v=lo;v<=hi+1e-9;v+=step){const s=Math.round(v*1000)/1000;b+=L(X(s),y,X(s),y+4,'var(--mute)')+T(X(s),y+16,fmt(s),{fs:11,a:'middle',fill:G})}
  return b+L(x0,y,x1,y,'var(--mute)')}

// 1. the held-out eval (first answers) against ten evals of fresh requests
function draws(){const f=el('es-draws');if(!f||!D.fresh)return;const w=W(f),nw=w<460,x0=nw?14:20,x1=w-14,lo=.70,hi=.90;let b='';
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  b+=T(x0,16,'Held-out eval, first answers',{fs:12,w:600})+L(x0,34,x1,34,'var(--line)')+C(X(D.one.p),34,6,A,{st:'var(--card)'})+T(X(D.one.p)+9,38,D.one.p.toFixed(3),{fs:11.5,w:600,halo:1});
  b+=T(x0,70,'Ten evals of 200 fresh requests',{fs:12,w:600})+L(x0,92,x1,92,'var(--line)');
  const v=D.fresh.sets.map(s=>s[0]),mn=Math.min(...v),mx=Math.max(...v);b+=R(X(mn),83,X(mx)-X(mn),18,B2,{op:.13,rx:9});
  const seen={};v.forEach(x=>{const k=x.toFixed(3);seen[k]=(seen[k]||0)+1;b+=C(X(x),92-(seen[k]-1)*9,5.5,B2,{st:'var(--card)'})});
  b+=L(X(D.fresh.dpo),100,X(D.fresh.dpo),112,'var(--ink)',{sw:2})+T(X(D.fresh.dpo),126,'all 2,000: '+D.fresh.dpo.toFixed(3),{fs:11,a:'middle',fill:G,halo:1});
  b+=axis(x0,x1,140,lo,hi,nw?.05:.025,v=>v.toFixed(nw?2:3),nw);
  put(f,w,162,b,'robin-dpo scores: the held-out eval on first answers, and ten evals of fresh requests')}

// 2. one eval's 95% interval against the ten fresh evals
function seband(){const f=el('es-seband');if(!f||!D.fresh)return;const w=W(f),nw=w<460,x0=nw?14:20,x1=w-14,lo=.70,hi=.90,o=D.one;let b='';
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
  b+=T(x0,16,'One eval: 158 of 200, its 95% interval',{fs:12,w:600});
  b+=R(X(o.lo),26,X(o.hi)-X(o.lo),20,A,{op:.18,rx:4})+L(X(o.lo),24,X(o.lo),48,A,{sw:2})+L(X(o.hi),24,X(o.hi),48,A,{sw:2})+C(X(o.p),36,6,A,{st:'var(--card)'});
  b+=T(X(o.lo),62,o.lo.toFixed(3),{fs:11.5,a:'middle',fill:A,w:600})+T(X(o.hi),62,o.hi.toFixed(3),{fs:11.5,a:'middle',fill:A,w:600})+T(X(o.p),62,o.p.toFixed(3),{fs:11.5,a:'middle',w:600});
  b+=T(x0,92,'Ten other evals of 200 requests',{fs:12,w:600});
  {const seen={};D.fresh.sets.forEach(s=>{const k=s[0].toFixed(3);seen[k]=(seen[k]||0)+1;b+=C(X(s[0]),114-(seen[k]-1)*9,5,B2,{st:'var(--card)'})})}
  const m=D.fresh.dpo;b+=L(X(m),98,X(m),126,'var(--ink)',{sw:2})+T(X(m),140,'all 2,000: '+m.toFixed(3),{fs:11,a:'middle',fill:G,halo:1});
  b+=axis(x0,x1,154,lo,hi,nw?.05:.025,v=>v.toFixed(nw?2:3),nw);
  put(f,w,176,b,'One eval\'s 95% interval against the scores of ten other evals')}

// 3a. requests by passes out of 4: observed against equal difficulty
function hist(){const f=el('es-hist');if(!f)return;const w=W(f),x0=40,x1=w-10,top=24,h=150,mx=110;let b='';
  const bw=(x1-x0)/5,Y=v=>top+h-h*v/mx;
  b+=R(x0,4,12,12,A)+T(x0+17,14,'what happened',{fs:11.5,w:600})+R(x0+120,4,12,12,'var(--dim)')+T(x0+137,14,'equal difficulty',{fs:11.5,w:600});
  [0,50,100].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,String(v),{fs:11,a:'end',fill:G})});
  for(let j=0;j<5;j++){const cx=x0+bw*j+bw/2,o=D.hist.obs[j],e=D.hist.eq[j],bb=Math.min(26,bw*.34);
    b+=R(cx-bb-1,Y(o),bb,top+h-Y(o),A)+R(cx+1,Y(e),bb,top+h-Y(e),'var(--dim)');
    b+=T(cx-bb/2-1,Y(o)-4,String(o),{fs:11.5,a:'middle',w:600})+T(cx+bb/2+1,Y(e)-4,e<1?e.toFixed(1):String(Math.round(e)),{fs:11,a:'middle',fill:G});
    b+=T(cx,top+h+16,j+' of 4',{fs:11.5,a:'middle'})}
  b+=T((x0+x1)/2,top+h+33,'answers that passed, out of 4 per request',{fs:11,a:'middle',fill:G});
  put(f,w,top+h+40,b,'Number of requests by how many of robin-dpo\'s 4 answers passed')}

// 3b. standard error against answers per request, and greedy
function kbars(){const f=el('es-kbars');if(!f)return;const w=W(f),nw=w<460,x0=nw?150:160,x1=w-46,rh=30,top=6;let b='';
  const rows=[['1 answer',D.k['1']],[nw?'4 (the eval)':'4 answers (the eval)',D.k['4']],[nw?'16':'16 answers',D.k['16']],['infinitely many',D.k['1000']]];
  if(D.greedy)rows.push([nw?'greedy (1 fixed)':'greedy, 1 fixed answer',D.greedy.se]);
  const mx=Math.max(...rows.map(r=>r[1]))*1.05,X=v=>x0+(x1-x0)*v/mx,fl=D.k['1000'];
  rows.forEach((r,i)=>{const y=top+i*rh;b+=T(x0-8,y+19,r[0],{fs:12,a:'end',w:i===1?700:400});b+=R(x0,y+7,X(r[1])-x0,16,i===4?B2:A,{op:i===3?.5:.85});b+=T(X(r[1])+5,y+20,(r[1]*100).toFixed(2),{fs:12,w:600})});
  b+=L(X(fl),top,X(fl),top+rows.length*rh+2,'var(--ink)',{d:'4 3'})+T(X(fl)+3,top+rows.length*rh+14,'question part alone '+(fl*100).toFixed(2),{fs:11,fill:G});
  put(f,w,top+rows.length*rh+22,b,'robin-dpo standard error in points by answers per request')}

// 4. naive against clustered standard errors
function clubars(){const f=el('es-clubars');if(!f)return;const w=W(f),nw=w<460,x0=nw?86:100,x1=w-44,rh=50,top=26;let b='';
  const mx=.022,X=v=>x0+(x1-x0)*v/mx;
  b+=R(x0,4,12,12,'var(--dim)')+T(x0+17,14,nw?'naive':'naive (800 independent)',{fs:11.5,w:600})+R(x0+(nw?80:190),4,12,12,A)+T(x0+(nw?97:207),14,nw?'clustered':'clustered by request',{fs:11.5,w:600});
  D.clu.forEach((c,i)=>{const y=top+i*rh;b+=T(x0-8,y+22,c.name,{fs:12,a:'end',w:600});
    b+=R(x0,y+4,X(c.naive)-x0,15,'var(--dim)')+T(X(c.naive)+4,y+16,(c.naive*100).toFixed(2),{fs:11.5});
    b+=R(x0,y+21,X(c.clu)-x0,15,A)+T(X(c.clu)+4,y+33,(c.clu*100).toFixed(2),{fs:11.5,w:600})});
  [0,.01,.02].forEach(v=>{b+=L(X(v),top,X(v),top+3*rh,'var(--line)')+T(X(v),top+3*rh+14,pt(v)+(v?'':' points'),{fs:11,a:v?'middle':'start',fill:G})});
  put(f,w,top+3*rh+22,b,'Naive and clustered standard errors of each checkpoint\'s score, in points')}

// 5. the 5 x 5 grid: requests by robin-dpo passes (rows) and robin-grpo passes (columns)
function grid(){const f=el('es-grid');if(!f)return;const w=W(f),nw=w<460,x0=nw?64:86,top=34,cs=Math.min(nw?52:64,(w-x0-12)/5);let b='';
  const mx=Math.max(...D.grid.flat());
  b+=T(x0+cs*2.5,14,'robin-grpo: answers that passed, of 4',{fs:12,a:'middle',w:600});
  for(let j=0;j<5;j++)b+=T(x0+cs*j+cs/2,top-6,String(j),{fs:12,a:'middle',fill:G});
  for(let i=0;i<5;i++){b+=T(x0-8,top+cs*i+cs/2+4,String(i),{fs:12,a:'end',fill:G});
    for(let j=0;j<5;j++){const v=D.grid[i][j],op=v?(.12+.78*Math.sqrt(v/mx)):0;
      b+=R(x0+cs*j+1,top+cs*i+1,cs-2,cs-2,i===j?'var(--c4)':(j>i?A:'var(--bad)'),{op:op,rx:4})+R(x0+cs*j+1,top+cs*i+1,cs-2,cs-2,'none',{st:'var(--line)',rx:4});
      if(v)b+=T(x0+cs*j+cs/2,top+cs*i+cs/2+5,String(v),{fs:13,a:'middle',w:700,halo:1})}}
  b+='<text transform="translate('+(nw?14:22)+','+r1(top+cs*2.5)+') rotate(-90)" font-size="12" text-anchor="middle" font-weight="600" fill="var(--ink)">robin-dpo: passed, of 4</text>';
  put(f,w,top+cs*5+8,b,'The 200 requests by how many answers passed for robin-dpo (rows) and robin-grpo (columns)')}

// 6. bootstrap histogram with the formula's curve
function boot(){const f=el('es-boothist');if(!f)return;const o=D.boot,w=W(f),x0=36,x1=w-10,top=10,h=150;let b='';
  const n=o.hist.length,lo=o.hist_lo,hi=lo+n*o.hist_w,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo),mx=Math.max(...o.hist),Y=c=>top+h-h*c/(mx*1.1);
  o.hist.forEach((c,j)=>{b+=R(X(lo+j*o.hist_w)+.5,Y(c),X(lo+(j+1)*o.hist_w)-X(lo+j*o.hist_w)-1,top+h-Y(c),A,{op:.75,rx:1})});
  const m=D.dpo_score,s=o.formula_se;let p='';for(let k=0;k<=120;k++){const v=lo+(hi-lo)*k/120,dens=o.B*o.hist_w*Math.exp(-.5*((v-m)/s)**2)/(s*Math.sqrt(2*Math.PI));p+=(k?'L':'M')+r1(X(v))+','+r1(Y(dens))}
  b+='<path d="'+p+'" fill="none" stroke="var(--ink)" stroke-width="2"/>';
  b+=L(X(o.pct_lo),top,X(o.pct_lo),top+h,B2,{sw:1.6,d:'4 3'})+L(X(o.pct_hi),top,X(o.pct_hi),top+h,B2,{sw:1.6,d:'4 3'});
  b+=T(X(o.pct_lo)-3,top+12,o.pct_lo.toFixed(3),{fs:11,a:'end',fill:B2,w:600,halo:1})+T(X(o.pct_hi)+3,top+12,o.pct_hi.toFixed(3),{fs:11,fill:B2,w:600,halo:1});
  b+=axis(x0,x1,top+h,.76,.88,.04,v=>v.toFixed(2));
  b+=T((x0+x1)/2,top+h+32,'robin-dpo score in a resampled eval',{fs:11,a:'middle',fill:G});
  put(f,w,top+h+40,b,'Histogram of 2,000 bootstrap scores of robin-dpo with the formula\'s bell curve')}

// 7. seed twins per stage, each with its 95% interval; one panel per stage, 16 points wide
function seeds(){const f=el('es-seedf');if(!f)return;const w=W(f),nw=w<460,x0=nw?84:100,x1=w-14;let b='',y=6;
  const labs={SFT:['robin-sft','seed 1','seed 2'],DPO:['robin-dpo','seed 1','seed 2'],GRPO:['robin-grpo','seed 1']};
  Object.keys(D.seeds).forEach(st=>{const S=D.seeds[st],c=(Math.min(...S.scores)+Math.max(...S.scores))/2,lo=c-.09,hi=c+.09,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);
    b+=T(4,y+14,st,{fs:12.5,w:700});
    S.scores.forEach((v,i)=>{const yy=y+22+i*22,e=1.96*S.se[i];b+=T(x0-8,yy+4,labs[st][i],{fs:11.5,a:'end'});
      b+=L(X(v-e),yy,X(v+e),yy,A,{sw:2})+L(X(v-e),yy-5,X(v-e),yy+5,A,{sw:2})+L(X(v+e),yy-5,X(v+e),yy+5,A,{sw:2})+C(X(v),yy,5,A,{st:'var(--card)'})+T(X(v),yy-8,S.lab[i],{fs:11,a:'middle',w:600,halo:1})});
    const yb=y+22+S.scores.length*22;
    const t0=Math.ceil(lo*50)/50;for(let v=t0;v<=hi;v+=.04){b+=L(X(v),yb-4,X(v),yb,'var(--mute)')+T(X(v),yb+11,v.toFixed(2),{fs:10.5,a:'middle',fill:G})}
    b+=L(x0,yb-4,x1,yb-4,'var(--mute)');y=yb+22});
  put(f,w,y,b,'Scores of seed twins at each stage with 95% intervals')}

// 8. MDE against requests (log scale), paired with 4 answers and unpaired with one
function mde(){const f=el('es-mde');if(!f)return;const o=D.mde,w=W(f),nw=w<460,x0=40,x1=w-26,top=12,h=170;let b='';
  const nl=50,nh=5000,X=n=>x0+(x1-x0)*Math.log(n/nl)/Math.log(nh/nl),ym=.25,Y=v=>top+h-h*Math.min(v,ym)/ym;
  [0,.05,.1,.15,.2,.25].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,String(Math.round(v*100)),{fs:11,a:'end',fill:G})});
  [50,100,200,500,1000,2000,5000].forEach(n=>{if(nw&&(n===50||n===500||n===5000))return;b+=L(X(n),top+h,X(n),top+h+4,'var(--mute)')+T(X(n),top+h+16,n.toLocaleString('en-US'),{fs:11,a:'middle',fill:G})});
  const line=(sd,c,lab)=>{let p='';for(let k=0;k<=80;k++){const n=nl*Math.pow(nh/nl,k/80);p+=(k?'L':'M')+r1(X(n))+','+r1(Y(o.z*sd/Math.sqrt(n)))}return '<path d="'+p+'" fill="none" stroke="'+c+'" stroke-width="2.4"/>'};
  b+=line(o.unpaired_sd,B2)+line(o.paired_sd,A);
  b+=L(x0,Y(.03),x1,Y(.03),'var(--ink)',{d:'5 4'})+T(x1,Y(.03)-5,'3 points',{fs:11,a:'end',w:600,halo:1});
  const np=Math.pow(o.z*o.paired_sd/.03,2),nu=Math.pow(o.z*o.unpaired_sd/.03,2);
  b+=C(X(np),Y(.03),5,A,{st:'var(--card)'})+C(X(nu),Y(.03),5,B2,{st:'var(--card)'})+C(X(969),Y(.03),4.5,'var(--ink)',{st:'var(--card)'});
  b+=L(X(200),top,X(200),top+h,'var(--mute)',{d:'2 3'})+T(X(200)+4,top+10,'robin: 200',{fs:11,fill:G,halo:1});
  b+=T(X(70),Y(o.z*o.unpaired_sd/Math.sqrt(70))-8,'unpaired, 1 answer',{fs:11.5,fill:B2,w:600,halo:1});
  b+=T(X(nw?90:62),Y(o.z*o.paired_sd/Math.sqrt(nw?90:62))+20,'paired, 4 answers',{fs:11.5,fill:A,w:600,halo:1});
  b+=T(x0+2,top+h+32,'requests (log scale); vertical: MDE in points',{fs:11,fill:G});
  put(f,w,top+h+40,b,'Minimum detectable effect against the number of requests')}

function all(){draws();seband();hist();kbars();clubars();grid();boot();seeds();mde()}
all();RD.onRender(all);RD.onResize(all);
})();
