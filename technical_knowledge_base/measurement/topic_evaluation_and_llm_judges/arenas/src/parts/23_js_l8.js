// ---- Lesson 8 (Reading tab): the figures. Data: window.ARL (22_js_l8_data.js, written by src/lesson8/make_data.py). ----
// Static SVG charts and three steppers (RD.anim) sized from their card's measured width; redrawn when the tab opens and on resize.
(function(){
const D=window.ARL;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' stroke-opacity="'+o.op+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const G='var(--mute)';
const COL={'robin-base':'var(--mute)','robin-sft':'var(--c3)','robin-dpo':'var(--c1)','robin-grpo':'var(--c2)','no-brake':'var(--c4)'};
const SHORT={'robin-base':'base','robin-sft':'sft','robin-dpo':'dpo','robin-grpo':'grpo','no-brake':'no-brake'};
const NAMES=D.claude_matrix.names;
const f3=v=>v.toFixed(3),fx=(v,d)=>Number(v).toFixed(d==null?1:d),sg=v=>(v>=0?'+':'\u2212')+Math.abs(v).toFixed(1);
const fmtW=v=>(Math.round(v*2)/2)%1?v.toFixed(1):String(Math.round(v));

// 1. Claude's win matrix and the win rates
function matf(){const f=el('ar-matf');if(!f)return;const w=W(f),nw=w<520,M=D.claude_matrix;
  const lab=nw?SHORT:Object.fromEntries(NAMES.map(n=>[n,n]));
  const x0=nw?62:92,colw=(w-x0-(nw?58:74))/5,top=30,rh=nw?38:40;let b='';
  NAMES.forEach((n,j)=>{b+=T(x0+colw*j+colw/2,top-10,SHORT[n],{fs:11.5,a:'middle',w:600,fill:COL[n]})});
  b+=T(w-4,top-10,'win rate',{fs:11.5,a:'end',w:600});
  NAMES.forEach((n,i)=>{const y=top+rh*i;b+=T(x0-6,y+rh/2+4,lab[n],{fs:12,a:'end',w:600,fill:COL[n]});
    NAMES.forEach((m,j)=>{const x=x0+colw*j;if(i===j){b+=R(x+2,y+2,colw-4,rh-4,'var(--soft)');return}
      const nb=M.battles[i][j],wi=M.wins[i][j];if(!nb){b+=R(x+2,y+2,colw-4,rh-4,'var(--soft)')+T(x+colw/2,y+rh/2+4,'none',{fs:11,a:'middle',fill:G});return}
      const sh=wi/nb;b+=R(x+2,y+2,colw-4,rh-4,'var(--c1)',{op:.08+.62*sh});
      b+=T(x+colw/2,y+rh/2+4,fmtW(wi)+'/'+nb,{fs:nw?11:12,a:'middle',w:600,fill:sh>.6?'var(--card)':'var(--ink)'})});
    const wr=M.raw_win_rate[n];b+=T(w-4,y+rh/2+4,f3(wr),{fs:12.5,a:'end',w:700,fill:n==='robin-sft'?'var(--c3)':'var(--ink)'})});
  const yb=top+rh*5+16;b+=T(x0,yb,'row player\u2019s wins / battles against the column player',{fs:11,fill:G});
  put(f,w,yb+6,b,'Claude\u2019s 320 battles: wins and battles for every pair, and each player\u2019s win rate')}

// 2. Bradley-Terry by hand (stepper)
const BH=D.by_hand,bhN=['robin-sft','robin-dpo','robin-grpo'];
function bhStrengths(step){const it=BH.iterations;if(step<=1)return it[0];if(step===2)return it[1];if(step===3)return it[2];return BH.converged}
function predWins(s){return s.map((si,i)=>s.reduce((a,sj,j)=>a+(j===i?0:BH.battles[i][j]*si/(si+sj)),0))}
function hand(step){const f=el('ar-handf');if(!f)return;const w=W(f),nw=w<500;let b='';const x0=nw?8:14;
  // top: the three pairs
  const pairs=[[0,1],[0,2],[1,2]];let y=16;
  b+=T(x0,y,'The 120 battles among three players',{fs:12.5,w:700});y+=10;
  pairs.forEach(([i,j])=>{const n=BH.battles[i][j],wi=BH.wins[i][j],wj=BH.wins[j][i],bx=x0+(nw?84:150),bw=w-bx-(nw?8:80);
    b+=T(x0,y+16,SHORT[bhN[i]]+' v '+SHORT[bhN[j]],{fs:12,w:600});
    b+=R(bx,y+4,bw*wi/n,16,COL[bhN[i]],{rx:2})+R(bx+bw*wi/n,y+4,bw*wj/n,16,COL[bhN[j]],{rx:2});
    b+=T(bx+4,y+16,fmtW(wi),{fs:11.5,w:700,fill:'var(--card)'})+T(bx+bw-4,y+16,fmtW(wj),{fs:11.5,w:700,a:'end',fill:'var(--card)'});
    if(!nw)b+=T(w-4,y+16,n+' battles',{fs:11,a:'end',fill:G});y+=24});
  y+=12;
  // bottom: per player, strength bar and predicted vs actual wins
  const s=bhStrengths(step),pw=predWins(s),act=BH.total_wins;
  const title=['Total wins per player','Equal strengths: predicted wins against actual','Round 1: strengths scaled by actual / predicted','Round 2','Settled after '+BH.n_iter_to_4dp+' rounds','What the settled strengths predict'][step];
  b+=T(x0,y+12,title,{fs:12.5,w:700});y+=22;
  if(step<5){const bx=x0+(nw?44:80),bw=w-bx-(nw?118:170),mx=60;
    bhN.forEach((n,i)=>{b+=T(x0,y+26,SHORT[n],{fs:12,w:700,fill:COL[n]});
      b+=R(bx,y+6,bw*act[i]/mx,14,COL[n],{rx:2,op:.85})+T(bx+bw*act[i]/mx+4,y+18,'actual '+fmtW(act[i]),{fs:11.5});
      if(step>=1){b+=R(bx,y+24,bw*pw[i]/mx,12,COL[n],{rx:2,op:.25,st:COL[n],cls:'rd-new'})+T(bx+bw*pw[i]/mx+4,y+34,(nw?'pred. ':'predicted ')+fx(pw[i],1)+(nw?', s ':'   s = ')+fx(s[i],3),{fs:11.5,fill:G,cls:'rd-new'})}
      y+=44});
  }else{bhN.forEach((n,i)=>bhN.forEach((m,j)=>{if(j<=i)return;const p=s[i]/(s[i]+s[j]),o=BH.wins[i][j]/BH.battles[i][j];
      b+=T(x0,y+14,SHORT[n]+' over '+SHORT[m],{fs:12,w:600});const bx=x0+(nw?112:150),bw=w-bx-(nw?10:20);
      b+=R(bx,y+2,bw,16,'var(--soft)',{rx:2})+R(bx,y+2,bw*p,16,COL[n],{rx:2,op:.8,cls:'rd-new'})+L(bx+bw*o,y-2,bx+bw*o,y+22,'var(--ink)',{sw:2});
      b+=T(bx+bw*p-4,y+14,'predicted '+f3(p),{fs:11.5,a:'end',w:600,fill:'var(--card)'});b+=T(bx+bw*o+4,y+32,'observed '+f3(o),{fs:11,fill:G});y+=42}));
    b+=T(x0,y+12,'Ratings: sft 1500, dpo '+fx(BH.ratings[1])+', grpo '+fx(BH.ratings[2]),{fs:12,w:600});y+=8}
  put(f,w,y+8,b,'Bradley-Terry by hand on robin-sft, robin-dpo and robin-grpo, step '+(step+1))}
let AH=null;function handInit(){if(!el('ar-hand-card'))return;AH=RD.anim({card:'ar-hand-card',ctl:'ar-hand-ctl',n:6,ms:5200,label:'Bradley-Terry by hand step',list:'sx-arhand',draw:hand})}

// 3. win rate against rating (slope chart)
function slope(f,left,right,lt,rt,lfmt,rfmt,title){const w=W(f),nw=w<480;let b='';const xl=nw?92:130,xr=w-(nw?92:130),top=34,rh=34;
  b+=T(xl,16,lt,{fs:12,a:'middle',w:700})+T(xr,16,rt,{fs:12,a:'middle',w:700});
  const lo=Object.keys(left).sort((a,b2)=>left[b2]-left[a]),ro=Object.keys(right).sort((a,b2)=>right[b2]-right[a]);
  lo.forEach((n,i)=>{const j=ro.indexOf(n),y1=top+rh*i,y2=top+rh*j;b+=L(xl+8,y1,xr-8,y2,COL[n],{sw:2.2});
    b+=C(xl,y1,5.5,COL[n])+C(xr,y2,5.5,COL[n]);
    b+=T(xl-10,y1+4,(nw?SHORT[n]:n)+' '+lfmt(left[n]),{fs:11.5,a:'end',w:600,fill:COL[n]});
    b+=T(xr+10,y2+4,rfmt(right[n])+' '+(nw?SHORT[n]:n),{fs:11.5,w:600,fill:COL[n]})});
  put(f,w,top+rh*(lo.length-1)+16,b,title)}
function lrf(){const f=el('ar-lrf');if(!f)return;slope(f,D.claude_matrix.raw_win_rate,D.claude_bt,'win rate','rating',f3,v=>fx(v),'Win rates against Bradley-Terry ratings on Claude\u2019s votes')}
// the fit-check table is static HTML in 20_read_d.html (from out/lesson8.json, claude_fit_check)

// 4. online Elo (stepper)
function elo(step){const f=el('ar-elof');if(!f)return;const w=W(f),nw=w<500;let b='';const x0=nw?40:48,x1=w-(nw?58:96),top=14,h=nw?200:230,lo=1000,hi=1850;
  const Y=v=>top+h*(hi-v)/(hi-lo),tr=D.elo_traces,ev=tr.every,X=k=>x0+(x1-x0)*k*ev/320;
  [1000,1200,1400,1600,1800].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-4,Y(v)+4,String(v),{fs:11,a:'end',fill:G})});
  b+=L(x0,top+h,x1,top+h,'var(--mute)');[0,80,160,240,320].forEach(k=>{b+=T(x0+(x1-x0)*k/320,top+h+15,String(k),{fs:11,a:'middle',fill:G})});
  b+=T((x0+x1)/2,top+h+30,'votes so far',{fs:11,a:'middle',fill:G});
  if(step<4){const key=['as_judged','as_judged','reversed','shuffled'][step],t=tr[key];
    const upto=step===0?1:t.length;
    const ends=[];
    NAMES.forEach((n,i)=>{const pts=t.slice(0,upto).map((r,k)=>[X(k),Y(r[i])]);
      if(step===0){b+=C(X(0),Y(1500),4,COL[n]);return}
      b+=PL(pts,COL[n],{sw:2});const end=t[t.length-1][i];b+=C(X(t.length-1),Y(end),4,COL[n]);ends.push([Y(end)+4,n,end])});
    ends.sort((a,c)=>a[0]-c[0]);for(let k=1;k<ends.length;k++)if(ends[k][0]-ends[k-1][0]<14)ends[k][0]=ends[k-1][0]+14;
    ends.forEach(([yy,n,end])=>{b+=T(x1+8,yy,SHORT[n]+' '+fx(end,0),{fs:11,w:600,fill:COL[n],halo:1})});
    if(step===0){b+=T(X(0)+10,Y(1500)-8,'all start at 1500',{fs:11.5,w:600});b+=T(X(0)+10,Y(1500)+16,'first vote: dpo 1516, grpo 1484',{fs:11.5,fill:G})}
    b+=T(x0+4,top+12,['The start','Order 1: as judged','Order 2: reversed','Order 3: shuffled'][step],{fs:12.5,w:700,halo:1});
    put(f,w,top+h+38,b,'Online Elo ratings after each vote, '+['start','as judged','reversed','shuffled'][step]);return}
  // step 4: who finishes first over 1,000 orders
  b='';const tp=D.elo.top,ns=['robin-dpo','robin-sft','robin-grpo'],bx=nw?60:90,bw=w-bx-60;let y=20;
  b+=T(8,14,'First place over 1,000 random orders (K = 32)',{fs:12.5,w:700});
  ns.forEach(n=>{b+=T(8,y+22,SHORT[n],{fs:12,w:700,fill:COL[n]})+R(bx,y+8,bw*tp[n]/1000,20,COL[n],{rx:2,cls:'rd-new'})+T(bx+bw*tp[n]/1000+6,y+23,String(tp[n]),{fs:12,w:700});y+=32});
  y+=10;b+=T(8,y+12,'robin-dpo\u2019s final rating across the orders',{fs:12.5,w:700});y+=20;
  const mn=D.elo.min['robin-dpo'],mx=D.elo.max['robin-dpo'],X2=v=>bx+bw*(v-1550)/(1900-1550);
  b+=L(X2(1550),y+14,X2(1900),y+14,'var(--line)')+R(X2(mn),y+6,X2(mx)-X2(mn),16,COL['robin-dpo'],{op:.35,rx:8,cls:'rd-new'});
  b+=T(X2(mn),y+38,fx(mn),{fs:11.5,a:'middle',w:600})+T(X2(mx),y+38,fx(mx),{fs:11.5,a:'middle',w:600})+T((X2(mn)+X2(mx))/2,y+18,fx(mx-mn)+' points',{fs:11.5,a:'middle',w:700,halo:1});
  put(f,w,y+46,b,'Online Elo over 1,000 orders: who finishes first, and robin-dpo\u2019s range')}
let AE=null;function eloInit(){if(!el('ar-elo-card'))return;AE=RD.anim({card:'ar-elo-card',ctl:'ar-elo-ctl',n:5,ms:5200,label:'Online Elo step',list:'sx-arelo',draw:elo})}

// 5. intervals on gaps and rank shares
function cif(){const f=el('ar-cif');if(!f)return;const w=W(f),nw=w<500,CI=D.claude_intervals;let b='';const x0=nw?70:96,x1=w-14,lo=-820,hi=220;
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let y=16;
  b+=T(8,y,'Gap from robin-sft (pinned at 1500), 95% interval',{fs:12.5,w:700});y+=12;
  ['robin-dpo','robin-grpo','no-brake'].forEach(n=>{const c=CI[n],g=c.rating-1500,l=c.lo-1500,h=c.hi-1500;
    b+=T(x0-8,y+16,SHORT[n],{fs:12,a:'end',w:700,fill:COL[n]});b+=L(X(l),y+12,X(h),y+12,COL[n],{sw:5})+C(X(g),y+12,6,COL[n],{st:'var(--card)'});
    {const lab=sg(g)+' ('+sg(l)+' to '+sg(h)+')',lw=lab.length*6.2,right=X(h)+8+lw<=x1,left=X(l)-8-lw>=4;
      if(right||left)b+=T(right?X(h)+8:X(l)-8,y+16,lab,{fs:11,a:right?'start':'end',fill:G,halo:1});else{b+=T(Math.max(4,X(l)),y+32,lab,{fs:11,fill:G,halo:1});y+=14}}y+=26});
  b+=T(x0-8,y+16,'base',{fs:12,a:'end',w:700,fill:COL['robin-base']})+T(X(lo),y+16,'\u2190 '+sg(CI['robin-base'].rating-1500)+', lower bound unbounded',{fs:11,fill:G});y+=26;
  b+=L(X(0),26,X(0),y,'var(--ink)',{d:'3 3'});[-800,-600,-400,-200,0,200].forEach(v=>{b+=T(X(v),y+14,(v>0?'+':'')+v,{fs:11,a:'middle',fill:G})});y+=34;
  b+=T(8,y,'Share of 1,000 refits at each place',{fs:12.5,w:700});y+=10;
  const bx=x0,bw=x1-x0;const pal=['var(--c1)','var(--c3)','var(--c2)','var(--c4)','var(--mute)'];
  ['robin-dpo','robin-sft','robin-grpo','no-brake','robin-base'].forEach(n=>{const rs=CI[n].rank_share;b+=T(x0-8,y+18,SHORT[n],{fs:12,a:'end',w:700,fill:COL[n]});let x=bx;
    for(let k=1;k<=5;k++){const v=rs[String(k)]||0;if(v>0){b+=R(x,y+6,bw*v,16,'var(--c1)',{rx:0,op:.15+.17*(5-k)});if(bw*v>34)b+=T(x+bw*v/2,y+18,(k===1?'1st ':k===2?'2nd ':k===3?'3rd ':k+'th ')+Math.round(v*1000)/10+'%',{fs:11,a:'middle',w:600,fill:k<=2?'var(--card)':'var(--ink)'})}x+=bw*v}y+=22});
  put(f,w,y+10,b,'Intervals on rating gaps and rank shares from 1,000 bootstrap refits of Claude\u2019s arena')}

// 6. ties
function tief(){const f=el('ar-tief');if(!f)return;const w=W(f),nw=w<480,t=D.rule_ties.dpo_grpo;let b='';const x0=8,x1=w-8,bw=x1-x0;let y=14;
  b+=T(x0,y,'The rule\u2019s 800 votes, robin-dpo against robin-grpo',{fs:12.5,w:700});y+=10;
  const seg=[[t.dpo,COL['robin-dpo'],'dpo '+t.dpo],[t.ties,'var(--dim)','ties '+t.ties],[t.grpo,COL['robin-grpo'],'grpo '+t.grpo]];let x=x0;
  seg.forEach(([v,c,l])=>{const ww=bw*v/800;b+=R(x,y,ww,24,c,{rx:0});if(ww>40)b+=T(x+ww/2,y+16,l,{fs:12,a:'middle',w:700,fill:c==='var(--dim)'?'var(--ink)':'var(--card)'});x+=ww});
  b+=T(x0,y+42,'dpo '+t.dpo+' (left edge)',{fs:11,fill:G});y+=64;
  b+=T(x0,y,'robin-grpo\u2019s rating above robin-dpo',{fs:12.5,w:700});y+=8;const X=v=>x0+(nw?90:120)+(x1-x0-(nw?150:190))*v/400;
  [['ties as half',t.gap_half,'predicts '+f3(t.pred_half)],['ties dropped',t.gap_drop,'predicts '+f3(t.pred_drop)]].forEach(([l,g,p])=>{
    b+=T(x0,y+18,l,{fs:12,w:600})+R(X(0),y+6,X(g)-X(0),18,COL['robin-grpo'],{rx:2,cls:'rd-new'})+T(X(g)+6,y+19,fx(g)+' pts',{fs:12,w:700});
    b+=T(X(0),y+38,p+' for robin-grpo',{fs:11,fill:G});y+=46});
  put(f,w,y+4,b,'Ties in the word rule\u2019s votes on robin-dpo against robin-grpo, and the rating gap under two tie rules')}

// 7. style control dumbbells
function stylef(){const f=el('ar-stylef');if(!f)return;const w=W(f),nw=w<480,S=D.claude_style;let b='';const x0=nw?70:96,x1=w-(nw?16:24),lo=950,hi=1600;
  const X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let y=18;
  b+=T(8,y,'Claude\u2019s ratings, without and with the length column',{fs:12.5,w:700});y+=10;
  ['robin-dpo','robin-sft','robin-grpo','no-brake'].forEach(n=>{const a=D.claude_bt[n],c=S.ratings[n];
    b+=T(x0-8,y+18,SHORT[n],{fs:12,a:'end',w:700,fill:COL[n]})+L(X(a),y+14,X(c),y+14,COL[n],{sw:2})+C(X(a),y+14,6,'var(--card)',{st:COL[n],sw:2})+C(X(c),y+14,4.5,COL[n],{cls:'rd-new'});
    {const xr=X(Math.max(a,c))+10,lab=fx(a)+' \u2192 '+fx(c),far=xr+100>w;b+=T(far?X(Math.min(a,c))-10:xr,y+18,lab,{fs:11,fill:G,halo:1,a:far?'end':null})}y+=28});
  [1000,1200,1400,1600].forEach(v=>{b+=T(X(v),y+12,String(v),{fs:11,a:'middle',fill:G})});y+=30;
  b+=T(8,y,'Length coefficient \u03b3, 95% interval',{fs:12.5,w:700});y+=8;const gl=-1.7,gh=.7,XG=v=>x0+(x1-x0)*(v-gl)/(gh-gl);
  [['Claude',S.gamma,S.gamma_ci,'var(--c1)'],['word rule',D.rule_style.gamma,D.rule_style.gamma_ci,'var(--c5)']].forEach(([l,g,ci,c])=>{
    b+=T(x0-8,y+18,l,{fs:12,a:'end',w:700})+L(XG(ci[0]),y+14,XG(ci[1]),y+14,c,{sw:5})+C(XG(g),y+14,5.5,c,{st:'var(--card)'});{const lab=(g>=0?'+':'\u2212')+Math.abs(g).toFixed(3),far=XG(ci[1])+6+46>w;b+=far?T(XG(g),y+4,lab,{fs:11,fill:G,a:'middle',halo:1}):T(XG(ci[1])+6,y+18,lab,{fs:11,fill:G,halo:1})}y+=26});
  b+=L(XG(0),y-52,XG(0),y,'var(--ink)',{d:'3 3'})+T(XG(0),y+12,'0',{fs:11,a:'middle',fill:G});
  put(f,w,y+18,b,'Ratings with and without the length column, and the length coefficients')}

// 8. best-of-N (stepper)
function bon(step){const f=el('ar-bonf');if(!f)return;const w=W(f),nw=w<500,BN=D.best_of_n,ex=BN.example,tru=BN.true;let b='';const x0=nw?14:20,x1=w-14;
  if(step<3){const lo=1660,hi=1720,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let y=24;
    b+=T(x0,16,'Ten copies of robin-dpo, 280 votes each (one split)',{fs:12.5,w:700});y+=20;
    b+=L(X(tru),y-8,X(tru),y+120,'var(--ink)',{d:'4 3'})+T(X(tru),y+136,'all votes: '+fx(tru),{fs:11,a:'middle',fill:G});
    const best=ex.variants.indexOf(ex.best);
    ex.variants.forEach((v,k)=>{const yy=y+k*11;const hl=step>=1&&k===best;b+=C(X(v),yy+4,hl?6.5:4.5,hl?'var(--c2)':COL['robin-dpo'],{st:hl?'var(--ink)':null})});
    const side=(x,lab)=>x+10+lab.length*6.6>x1?[x-10,'end']:[x+10,null];
    if(step>=1){const lab='kept: '+fx(ex.best)+' ('+sg(ex.best-tru)+')',[lx,la]=side(X(ex.best),lab);b+=T(lx,y+best*11+8,lab,{fs:11.5,w:700,fill:'var(--c2)',halo:1,cls:'rd-new',a:la})}
    if(step>=2){const yy=y+124+28,lab='fresh votes: '+fx(ex.fresh)+' ('+sg(ex.fresh-tru)+')',[lx,la]=side(X(ex.fresh),lab);b+=C(X(ex.fresh),yy,6.5,'var(--c3)',{st:'var(--ink)',cls:'rd-new'})+T(lx,yy+4,lab,{fs:11.5,w:700,fill:'var(--c3)',halo:1,cls:'rd-new',a:la})}
    let ay=y+124+50;[1660,1680,1700,1720].forEach(v=>{b+=T(X(v),ay,String(v),{fs:11,a:'middle',fill:G})});
    put(f,w,ay+8,b,'Ten copies of robin-dpo rated on their own votes, the best kept and rated again');return}
  if(step===3){const H=BN.hist,e=H.edges,lo=e[0],hi=e[e.length-1],X=v=>x0+(x1-x0)*(v-lo)/(hi-lo);let y=20;
    b+=T(x0,14,'Error of the published rating over 2,000 splits',{fs:12.5,w:700});
    [['one copy chosen in advance',H.single,COL['robin-dpo'],BN.mean_single],['best of ten',H.best,'var(--c2)',BN.mean_inflation],['best of ten, fresh votes',H.fresh,'var(--c3)',BN.mean_fresh]].forEach(([l,h,c,m])=>{
      const mx=Math.max(...h),hh=44;b+=T(x0,y+12,l+': mean '+sg(m),{fs:11.5,w:600,fill:c,halo:1});
      h.forEach((v,k)=>{const bh=hh*v/mx;b+=R(X(e[k])+.5,y+18+hh-bh,X(e[k+1])-X(e[k])-1,bh,c,{rx:0,op:.75,cls:'rd-new'})});y+=hh+30});
    b+=L(X(0),20,X(0),y-8,'var(--ink)',{d:'3 3'});[-80,-40,0,40,80,120].forEach(v=>{b+=T(X(v),y+4,(v>0?'+':'')+v,{fs:11,a:'middle',fill:G})});
    b+=T((x0+x1)/2,y+20,'rating minus the truth (points)',{fs:11,a:'middle',fill:G});
    put(f,w,y+26,b,'Distributions of the published rating\u2019s error over 2,000 splits');return}
  const bn=BN.by_n,ks=['1','2','5','10','20'],mx=50,bx=x0+70,bw=x1-bx-56;let y=20;
  b+=T(x0,14,'Average inflation of the best of N',{fs:12.5,w:700});
  ks.forEach(k=>{const v=Math.max(0,bn[k]);b+=T(x0,y+20,'N = '+k,{fs:12,w:600})+R(bx,y+6,bw*v/mx,20,'var(--c2)',{rx:2,cls:'rd-new'})+T(bx+bw*v/mx+6,y+21,sg(bn[k]),{fs:12,w:700});y+=30});
  put(f,w,y+6,b,'Average inflation of the best of N copies of robin-dpo')}
let AB=null;function bonInit(){if(!el('ar-bon-card'))return;AB=RD.anim({card:'ar-bon-card',ctl:'ar-bon-ctl',n:5,ms:5200,label:'Best-of-N step',list:'sx-arbon',draw:bon})}

// closing: two leaderboards
function closef(){const f=el('ar-closef');if(!f)return;const rule={};NAMES.forEach(n=>{rule[n]=D.rule.bt[n]});
  slope(f,rule,D.claude_bt,'word rule','Claude',v=>fx(v,0),v=>fx(v,0),'The five players ranked by the word rule and by Claude')}

function all(){matf();lrf();cif();tief();stylef();closef();if(AH)AH.redraw();if(AE)AE.redraw();if(AB)AB.redraw()}
handInit();eloInit();bonInit();
RD.onRender(all);RD.onResize(all);all();
})();
