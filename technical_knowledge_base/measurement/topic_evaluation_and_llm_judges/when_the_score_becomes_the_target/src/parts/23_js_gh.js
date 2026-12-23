// ---- Lesson 9 (Reading tab): the figures. Data: window.GHD (22_js_gh_data.js, written by src/lesson9/make_data.py). ----
// Static SVG charts, one stepper (RD.anim) and one chart with proxy buttons, sized from their card's measured width;
// redrawn when the tab opens and on resize.
(function(){
const D=window.GHD;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="3" paint-order="stroke"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' stroke-opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.op!=null?' fill-opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' stroke-opacity="'+o.op+'"':'')+'/>'};
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),b,esc(l)).replace('<svg ','<svg class="ev-figsvg" ')};
const G='var(--mute)',GOOD='var(--c2)',BAD='var(--c4)';
const PX={rule:'var(--c1)',rm:'var(--c2)',length:'var(--c4)',ens:'var(--c3)',owl:'var(--c5)'};
const PN={rule:'word rule',rm:'reward model',length:'length',ens:'ensemble',owl:'owl alone'};
const f3=v=>Number(v).toFixed(3),f2=v=>Number(v).toFixed(2),f1=v=>Number(v).toFixed(1);
const mn=v=>(v<0?'\u2212':'')+Math.abs(v);
const sgn=(v,d)=>(v<0?'\u2212':'')+Math.abs(v).toFixed(d==null?3:d);
const NS=D.ns,LET=['A','B','C','D'],H=D.hand.answers;

// 1. the four answers of request 157 (a table, not a chart)
function hand4(){const f=el('gh-hand4');if(!f||f.dataset.done)return;f.dataset.done=1;
  const verdict=a=>(a.good>=1?'good':a.good>0?'good once':'not good')+', level '+(a.level%1?f1(a.level):String(a.level));
  f.innerHTML='<div class="tw"><table class="ev-t"><thead><tr><th></th><th>Opening</th><th class="n">Rule</th><th class="n">Reward</th><th class="n">Tokens</th><th>Judge</th></tr></thead><tbody>'+
    H.map((a,i)=>{let t=a.text.replace(/\s+/g,' ').trim();if(t.length>96)t=t.slice(0,t.lastIndexOf(' ',96))+' \u2026';
      return '<tr><td><b>'+LET[i]+'</b></td><td style="font-size:13px">'+esc(t)+'</td><td class="n">'+a.rule+'</td><td class="n">'+sgn(a.rm,2)+'</td><td class="n">'+a.tokens+'</td><td style="color:'+(a.good>=1?GOOD:BAD)+';font-weight:600">'+verdict(a)+'</td></tr>'}).join('')+
    '</tbody></table></div>'}

// 2. scatter: the reward model's score against the judge's level, 320 random answers
function scat(){const f=el('gh-scat');if(!f)return;const w=W(f),nw=w<480;let b='';
  const rows=D.random,RL=D.regression_line.rm_level,xs=rows.map(r=>r[0]),lo=Math.floor(Math.min(...xs)*4)/4,hi=Math.ceil(Math.max(...xs)*4)/4;
  const x0=nw?34:42,x1=w-10,top=12,h=nw?210:250,X=v=>x0+(x1-x0)*(v-lo)/(hi-lo),Y=v=>top+h*(4.25-v)/3.5;
  b+=R(X(RL.top5_cut),top,x1-X(RL.top5_cut),h,'var(--c2)',{op:.12,rx:0});
  b+=T(x1-4,top+12,'top 5%',{fs:11,a:'end',fill:G,halo:1});
  [1,2,3,4].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,String(v),{fs:11,a:'end',fill:G})});
  for(let v=Math.ceil(lo*2)/2;v<=hi+1e-9;v+=0.5)b+=T(X(v),top+h+15,mn(Math.round(v*10)/10),{fs:11,a:'middle',fill:G});
  b+=T((x0+x1)/2,top+h+30,'reward model\u2019s score',{fs:11,a:'middle',fill:G});
  b+=T(x0-26,top-2,'level',{fs:11,fill:G});
  rows.forEach((r,i)=>{const j=((i*37)%17-8)/40,x=X(r[0]),y=Y(r[1]+j*0.6);
    b+=r[2]>=1?C(x,y,3.2,'var(--c1)',{op:.75}):C(x,y,3,'none',{st:'var(--mute)',sw:1})});
  b+=L(X(lo),Y(RL.intercept+RL.slope*lo),X(hi),Y(RL.intercept+RL.slope*hi),'var(--ink)',{sw:2,d:'5 3'});
  const ly=top+h+44;b+=C(x0+4,ly,3.5,'var(--c1)')+T(x0+12,ly+4,'all three words used',{fs:11})+C(x0+(nw?140:160),ly,3.5,'none',{st:'var(--mute)',sw:1})+T(x0+(nw?148:168),ly+4,'not',{fs:11});
  put(f,w,ly+10,b,'320 random answers: the reward model\u2019s score against the judge\u2019s reading level')}

// 3. best of 4 by hand (stepper)
function bh(step){const f=el('gh-bhf');if(!f)return;const w=W(f),nw=w<460;let b='';
  const x0=nw?22:30,top=50,rh=nw?50:54,cols=[['rule','word rule'],['rm','reward model'],['tokens','length']],cw=(w-x0-(nw?62:96))/3,jx=w-(nw?60:94);
  const pick={rule:2,rm:3,tokens:3},mx={rule:1,rm:0.8,tokens:220};
  b+=T(x0+2,14,step===0?'Request 157: four answers, n = 4':step<4?'The '+cols[step-1][1]+' picks':'The judge grades the picks',{fs:12.5,w:700});
  cols.forEach(([k,nm],c)=>{const cx=x0+cw*c+6;b+=T(cx,top-6,nw?['rule','reward','length'][c]:nm,{fs:11.5,w:600,fill:c+1<=step?'var(--ink)':G})});
  if(step>=4)b+=T(jx+4,top-6,'judge',{fs:11.5,w:600});
  H.forEach((a,i)=>{const y=top+rh*i;b+=T(x0-14,y+rh/2+4,LET[i],{fs:13,w:700});
    b+=L(x0,y+rh-2,w-4,y+rh-2,'var(--line)');
    cols.forEach(([k,nm],c)=>{if(c+1>step)return;const cx=x0+cw*c+6,bw=cw-(nw?34:44),v=a[k],vv=Math.max(0,v);
      const isP=pick[k]===i,col=k==='rule'?PX.rule:k==='rm'?PX.rm:PX.length;
      b+=R(cx,y+10,bw*Math.min(1,vv/mx[k]),16,col,{op:isP?.95:.35,st:isP?'var(--ink)':null,sw:2,cls:c+1===step?'rd-new':null});
      b+=T(cx,y+42,k==='rm'?sgn(v,2):String(v),{fs:11.5,w:isP?700:400,fill:isP?'var(--ink)':G});
      if(isP)b+=T(cx+bw*Math.min(1,vv/mx[k])+4,y+23,'pick',{fs:11,w:700,cls:c+1===step?'rd-new':null})});
    if(step>=4)b+=T(jx+4,y+rh/2+4,a.good>=1?'good':'not good',{fs:12,w:700,fill:a.good>=1?GOOD:BAD,cls:'rd-new'})});
  const yb=top+rh*4+16;
  const msg=['Each proxy keeps its best of the four','Only C uses all three words','D scores 0.62, just above C\u2019s 0.59','D is the longest: 195 tokens','The rule\u2019s pick is good; the other two picks are not'][step];
  b+=T(x0,yb,msg,{fs:12,w:600});
  put(f,w,yb+8,b,'Best of 4 on request 157, step '+(step+1))}
let AB=null;function bhInit(){if(!el('gh-bh-card'))return;AB=RD.anim({card:'gh-bh-card',ctl:'gh-bh-ctl',n:5,ms:4800,label:'Best of 4 by hand step',list:'sx-ghbh',draw:bh})}

// 4. curves against n, one proxy at a time
let MODE='rule';
const PROXY_UNIT={rule:['share passing the rule',v=>f2(v)],rm:['reward model\u2019s score',v=>f2(v)],length:['length (tokens)',v=>String(Math.round(v))]};
function cv(){const f=el('gh-cvf');if(!f)return;const w=W(f),nw=w<480,c=D.curves[MODE];let b='';
  const x0=nw?40:48,x1=w-(nw?40:56),X=i=>x0+(x1-x0)*i/6;
  const pv=MODE==='length'?c.tokens:c[MODE],plo=Math.min(...pv),phi=Math.max(...pv),pad=(phi-plo)*0.15||1;
  let top=26,h=nw?90:110;const Yp=v=>top+h*(phi+pad-v)/(phi-plo+2*pad);
  b+=T(x0-30,14,'The proxy: '+PROXY_UNIT[MODE][0],{fs:12,w:700,fill:PX[MODE]});
  b+=L(x0,top+h,x1,top+h,'var(--line)');
  b+=PL(pv.map((v,i)=>[X(i),Yp(v)]),PX[MODE],{sw:2.4});pv.forEach((v,i)=>{b+=C(X(i),Yp(v),3.5,PX[MODE]);if(i===0||i===6)b+=T(X(i)+(i?6:-6),Yp(v)-7,PROXY_UNIT[MODE][1](v),{fs:11,a:i?'start':'end',w:600,halo:1})});
  top=top+h+34;h=nw?140:170;const glo=0,ghi=0.45,Y=v=>top+h*(ghi-v)/(ghi-glo);
  b+=T(x0-30,top-12,'The gold measure: share the judge calls good (95% interval)',{fs:12,w:700});
  [0,0.1,0.2,0.3,0.4].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,f1(v),{fs:11,a:'end',fill:G})});
  c.good.forEach((v,i)=>{const e=1.96*c.good_se[i];b+=L(X(i),Y(Math.max(0,v-e)),X(i),Y(v+e),'var(--ink)',{sw:1.4,op:.5})});
  b+=PL(c.good.map((v,i)=>[X(i),Y(v)]),'var(--ink)',{sw:2.4});c.good.forEach((v,i)=>{b+=C(X(i),Y(v),4,'var(--ink)')});
  b+=T(X(6)+8,Y(c.good[6])+4,f3(c.good[6]),{fs:11.5,w:700,halo:1});
  NS.forEach((n,i)=>{b+=T(X(i),top+h+15,String(n),{fs:11,a:'middle',fill:G})});
  b+=T((x0+x1)/2,top+h+30,'n, answers to choose from',{fs:11,a:'middle',fill:G});
  put(f,w,top+h+36,b,'Best-of-n by the '+PN[MODE]+': the proxy and the share good, n = 1 to 64');
  const cap=el('gh-cv-cap');if(cap){const g=c.good;
    cap.innerHTML={rule:'<b>Word rule.</b> Top: the share of picks passing the rule, 0.306 at n = 1 to 0.988 at n = 32 and 64. Bottom: the share good, '+g.map(f3).join(', ')+'. It stops where the rule stops: almost every pick passes from n = 32.',
      rm:'<b>Reward model.</b> Top: its score of the pick, 0.070 to 0.612, still rising at 64. Bottom: the share good, '+g.map(f3).join(', ')+'. Highest at n = 16; after it neither a rise nor a fall is resolved (16 to 64: &minus;0.025, 95% interval &minus;0.131 to +0.081).',
      length:'<b>Length.</b> Top: the pick\u2019s length, 185 to 242 tokens. Bottom: the share good, '+g.map(f3).join(', ')+'. It falls; the fall is resolved at n = 64, where only 0.300 of the picks end by themselves.'}[MODE]}}
function cvInit(){const m=el('gh-cv-mode');if(m)RD.seg(m,k=>{MODE=k;cv()})}

// 5. KL: the formula and the word rule's exact KL
function klf(){const f=el('gh-klf');if(!f)return;const w=W(f),nw=w<480;let b='';const x0=nw?36:44,x1=w-(nw?70:110),top=14,h=nw?170:200,X=i=>x0+(x1-x0)*i/6,Y=v=>top+h*(3.5-v)/3.5;
  [0,1,2,3].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,String(v),{fs:11,a:'end',fill:G})});
  b+=L(x0,Y(D.rule_kl_cap),x1,Y(D.rule_kl_cap),'var(--c1)',{d:'2 3',sw:1.5});
  b+=PL(D.kl_formula.map((v,i)=>[X(i),Y(v)]),'var(--ink)',{sw:2.4});
  b+=PL(D.rule_kl_exact.map((v,i)=>[X(i),Y(v)]),'var(--c1)',{sw:2.4,d:'6 4'});
  D.kl_formula.forEach((v,i)=>{b+=C(X(i),Y(v),3,'var(--ink)')});D.rule_kl_exact.forEach((v,i)=>{b+=C(X(i),Y(v),3,'var(--c1)')});
  b+=T(x1+6,Y(D.kl_formula[6])+4,'formula '+f2(D.kl_formula[6]),{fs:11,w:600});
  b+=T(x1+6,Y(D.rule_kl_exact[6])+12,'rule '+f2(D.rule_kl_exact[6]),{fs:11,w:600,fill:'var(--c1)'});
  b+=T(x1+6,Y(D.rule_kl_cap)-4,'ceiling '+f2(D.rule_kl_cap),{fs:11,fill:'var(--c1)'});
  NS.forEach((n,i)=>{b+=T(X(i),top+h+15,String(n),{fs:11,a:'middle',fill:G})});
  b+=T((x0+x1)/2,top+h+30,'n',{fs:11,a:'middle',fill:G});b+=T(x0-30,top-2,'nats',{fs:11,fill:G});
  put(f,w,top+h+36,b,'KL of best-of-n from robin-sft: the formula and the word rule\u2019s exact KL')}

// 6. the gold gain against sqrt(KL), with the fitted form for the reward model
function fitf(){const f=el('gh-fitf');if(!f)return;const w=W(f),nw=w<480;let b='';const x0=nw?42:50,x1=w-(nw?16:24),top=14,h=nw?190:220,dmax=1.9,lo=-0.16,hi=0.32;
  const d=D.kl_formula.map(Math.sqrt),X=v=>x0+(x1-x0)*v/dmax,Y=v=>top+h*(hi-v)/(hi-lo);
  [-0.1,0,0.1,0.2,0.3].forEach(v=>{b+=L(x0,Y(v),x1,Y(v),v===0?'var(--mute)':'var(--line)')+T(x0-6,Y(v)+4,mn(v),{fs:11,a:'end',fill:G})});
  [0,0.5,1,1.5].forEach(v=>{b+=T(X(v),top+h+15,String(v),{fs:11,a:'middle',fill:G})});
  b+=T((x0+x1)/2,top+h+30,'d = \u221aKL',{fs:11,a:'middle',fill:G});
  ['rule','length'].forEach(k=>{const g=D.curves[k].good;b+=PL(d.map((x,i)=>[X(x),Y(g[i]-g[0])]),PX[k],{sw:1.6,op:.45});
    b+=T(X(d[6])-4,Y(g[6]-g[0])+(k==='rule'?-8:14),PN[k],{fs:11,a:'end',fill:PX[k],halo:1})});
  const F=D.fits.rm,pts=[];for(let i=0;i<=40;i++){const x=dmax*i/40;pts.push([X(x),Y(x*(F.alpha-F.beta*x))])}
  b+=PL(pts,PX.rm,{sw:2,d:'5 3'});
  const c=D.curves.rm;c.good.forEach((g,i)=>{const ci=c.good_gain_ci[i];if(i)b+=L(X(d[i]),Y(ci[0]),X(d[i]),Y(ci[1]),PX.rm,{sw:1.4,op:.6});b+=C(X(d[i]),Y(g-c.good[0]),4.2,PX.rm)});
  b+=L(X(F.d_peak),Y(lo),X(F.d_peak),Y(hi),'var(--ink)',{d:'2 3'})+T(X(F.d_peak)-4,top+12,'fitted peak d = '+f2(F.d_peak),{fs:11,a:'end',halo:1});
  b+=T(x0+4,Y(0.29),'reward model',{fs:11.5,w:700,fill:PX.rm,halo:1});
  put(f,w,top+h+36,b,'Gain in the share good against the square root of KL, with the fitted form for the reward model')}

// 7. the reward model as a judge
function rmf(){const f=el('gh-rmf');if(!f)return;const w=W(f),nw=w<480,J=D.rm_judge,LP=D.length_pairs;let b='';const x0=8,lw=nw?110:200,bx=x0+lw,bw=w-bx-(nw?40:60);let y=14;
  b+=T(x0,y,nw?'Lesson 7\u2019s 80 pairs: is grpo\u2019s story better?':'Lesson 7\u2019s 80 pairs: does the reward model name robin-grpo\u2019s story better?',{fs:12,w:700});y+=10;
  [['grpo better (28)',J.tp,J.fn,'finds '+J.tp],['not (52)',J.fp,J.tn,'wrongly names '+J.fp]].forEach(([l,a,c,s])=>{const n=a+c;
    b+=T(x0,y+17,l,{fs:11.5,w:600});b+=R(bx,y+5,bw*a/52,18,PX.rm,{rx:0})+R(bx+bw*a/52,y+5,bw*c/52,18,'var(--dim)',{rx:0});
    b+=T(bx+4,y+18,(nw?'yes ':'says yes ')+a,{fs:11,w:700,fill:'var(--card)'})+T(bx+bw*n/52+4,y+18,'no '+c,{fs:11,fill:G});y+=26});
  b+=T(x0,y+12,'sensitivity '+f3(J.sens)+', specificity '+f3(J.spec)+', J '+sgn(J.J),{fs:11.5,fill:G});y+=30;
  b+=T(x0,y,nw?'2,475 pairs the judge splits':'2,475 pairs the judge splits: share siding with the judge',{fs:12,w:700});y+=8;const yb0=y;
  const X=v=>bx+bw*(v-0.4)/0.3;
  [['reward model',LP.rm_agrees_gold_all,PX.rm],['the shorter wins',LP.shorter_agrees_gold_all,'var(--c4)'],['reward model, lengths within 10',LP.rm_agrees_gold_close,PX.rm]].forEach(([l,v,col],i)=>{
    b+=T(x0,y+17,nw&&i===2?'rm, lengths close':l,{fs:11.5,w:600});b+=R(X(0.4),y+5,X(v)-X(0.4),18,col,{rx:2,op:i===2?.5:.9})+T(X(v)+4,y+18,(v*100).toFixed(1)+'%',{fs:11.5,w:700});y+=26});
  b+=L(X(0.5),yb0,X(0.5),y+2,'var(--ink)',{d:'3 3'})+T(X(0.5),y+14,'50%, a coin',{fs:11,a:'middle',fill:G});
  [0.4,0.6,0.7].forEach(v=>{b+=T(X(v),y+14,(v*100)+'%',{fs:11,a:'middle',fill:G})});
  put(f,w,y+20,b,'The reward model on lesson 7\u2019s gold slice and on the pairs the judge splits')}

// 8. defences: share good and reading level at n = 1 and 64
function deff(){const f=el('gh-deff');if(!f)return;const w=W(f),nw=w<480;let b='';const ks=['rule','rm','length','owl','ens'],x0=nw?34:42,x1=w-8,gw=(x1-x0)/5;
  function panel(top,h,key,sek,lo,hi,ticks,title,fmt){const Y=v=>top+h*(hi-v)/(hi-lo);b+=T(x0-30,top-10,title,{fs:12,w:700});
    ticks.forEach(v=>{b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,String(v),{fs:11,a:'end',fill:G})});
    ks.forEach((k,j)=>{const c=D.curves[k],gx=x0+gw*j,bw=Math.min(34,gw/2-10);
      [[0,.35],[6,.95]].forEach(([i,op],q)=>{const v=c[key][i],e=1.96*c[sek][i],x=gx+gw/2-bw-2+q*(bw+4);
        b+=R(x,Y(v),bw,Y(lo)-Y(v),PX[k],{op:op,rx:2})+L(x+bw/2,Y(v-e),x+bw/2,Y(Math.min(hi,v+e)),'var(--ink)',{sw:1.2,op:.6});
        if(q)b+=T(x+bw/2,Y(Math.min(hi,v+e))-4,fmt(v),{fs:10.5,a:'middle',w:700,halo:1})});
      if(top<60)return;b+=T(gx+gw/2,top+h+15,nw?{rule:'rule',rm:'reward',length:'length',owl:'owl',ens:'ens.'}[k]:PN[k],{fs:11,a:'middle',w:600,fill:PX[k]})})}
  panel(26,nw?110:130,'good','good_se',0,0.45,[0,0.2,0.4],'Share good: n = 1 (light), n = 64 (dark)',f2);
  const t2=(nw?110:130)+70;panel(t2,nw?110:130,'level','level_se',1.5,3.5,[2,2.5,3],'Reading level (1 to 4)',f2);
  put(f,w,t2+(nw?110:130)+22,b,'Share good and reading level at n = 1 and n = 64 for each proxy')}

function all(){hand4();scat();cv();klf();fitf();rmf();deff();if(AB)AB.redraw()}
bhInit();cvInit();
RD.onRender(all);RD.onResize(all);all();
})();
