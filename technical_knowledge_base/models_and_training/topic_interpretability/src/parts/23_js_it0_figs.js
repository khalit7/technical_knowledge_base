// ---- Lesson 0 (Reading tab): the figures. Data: window.IT0D (22_js_it0_data.js, written by src/lesson0/make_l0_data.py). ----
(function(){
const D=window.IT0D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc||(s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))),r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#'+o.arr+')"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+' points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'"/>'};
const C=(x,y,r,c,o)=>{o=o||{};return '<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="'+r+'" fill="'+c+'"'+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1.5)+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const DEF='<defs><marker id="itA" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker><marker id="itO" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--c2)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="it-figsvg" ')};
const AC='var(--c2)',GR='var(--mute)',BL='var(--c1)',GN='var(--good)';
const shown=s=>s.replace(/ /g,'\u2423');
const P1=D.people.p1,P2=D.people.p2,P3=D.people.p3,NL=D.name_last,NT=D.toks.length,NB=7;
const f2=v=>(v<0?'\u2212':'')+Math.abs(v).toFixed(2);

// 1. magpie as a stack: 4 columns (name's earlier pieces, name's last piece, "lives in the town", "of"), blocks 0..6
function stack(){const f=el('it-stackfig');if(!f)return;const w=W(f),narrow=w<430,h=narrow?400:420,top=54,bot=44,x0=narrow?54:70;
  const cols=['name\'s first pieces','name\'s last piece','"lives in the town"','"of"'],n=cols.length,cw=(w-x0-10)/n,Y=b=>h-bot-(b/6)*(h-top-bot);let s='';
  s+=R(x0-4,top-40,w-x0-6,26,'var(--soft)',{st:'var(--line)'})+T(x0+(w-x0-10)/2,top-22,'final norm and output layer: P(next token)',{fs:narrow?11:12,a:'middle'});
  for(let b=0;b<=6;b++){s+=T(x0-8,Y(b)+4,b===0?'before':'after '+b,{fs:11,a:'end',fill:GR});}
  for(let b=1;b<=6;b++){const ym=(Y(b)+Y(b-1))/2;s+=T(narrow?6:10,ym+4,'A F',{fs:10.5,fill:GR});}
  cols.forEach((c,i)=>{const cx=x0+cw*(i+.5);s+=L(cx,Y(0),cx,Y(6)-2,'var(--line)',{sw:6});
    for(let b=0;b<=6;b++)s+=C(cx,Y(b),4.5,i===3?AC:'var(--ink)');
    s+=T(cx,h-bot+18,c,{fs:narrow?10.5:11.5,a:'middle'});});
  for(let b=1;b<=6;b++){const y=(Y(b)+Y(b-1))/2;s+=L(x0+cw*.5+8,y+6,x0+cw*3.5-8,y-6,'var(--mute)',{d:'3 4',arr:'itA'});}
  const rb=(window.IT0D&&IT0D.best_b)||3,rx=x0+cw*1.5;s+=C(rx,Y(rb),10,'none',{st:BL,sw:2.5})+T(rx+14,Y(rb)-10,'changed in section 4',{fs:11,fill:BL,w:600});
  s+=L(x0+cw*3.5,Y(6)-4,x0+cw*3.5,top-12,AC,{sw:1.5,arr:'itO'});
  put(f,w,h,s,'magpie drawn as four token columns rising through six blocks, with read points after each block and one changed vector.')}

// 2. the world: three people, their towns and countries
function world(){const f=el('it-worldfig');if(!f)return;const w=W(f),h=250,ps=[P1,P2,P3],cx=[w*.2,w*.56,w*.86];let s='';
  s+=T(cx[0],20,'person (rung)',{fs:11.5,a:'middle',fill:GR})+T(cx[1],20,'home town',{fs:11.5,a:'middle',fill:GR})+T(cx[2],20,'country',{fs:11.5,a:'middle',fill:GR});
  const towns=[...new Set(ps.map(p=>p.town))],ctry=[...new Set(ps.map(p=>p.country))];
  const yP=i=>52+i*72,yT=t=>52+towns.indexOf(t)*(144/Math.max(1,towns.length-1||1)),yC=c=>52+ctry.indexOf(c)*(144/Math.max(1,ctry.length-1||1));
  ps.forEach((p,i)=>{s+=L(cx[0]+58,yP(i),cx[1]-46,yT(p.town),'var(--mute)',{arr:'itA'});});
  towns.forEach(t=>{const c=ps.find(p=>p.town===t).country;s+=L(cx[1]+46,yT(t),cx[2]-34,yC(c),'var(--mute)',{arr:'itA'});});
  ps.forEach((p,i)=>{s+=R(cx[0]-62,yP(i)-17,124,34,'var(--card)',{st:i===0?AC:'var(--line)',sw:i===0?2:1})+T(cx[0],yP(i)-2,p.name,{fs:11.5,a:'middle',w:600})+T(cx[0],yP(i)+12,'seen '+p.rung+(p.rung===1?' time':' times'),{fs:10.5,a:'middle',fill:GR});});
  towns.forEach(t=>{s+=R(cx[1]-44,yT(t)-13,88,26,'var(--soft)',{st:'var(--line)'})+T(cx[1],yT(t)+4,t,{fs:12,a:'middle'});});
  ctry.forEach(c=>{s+=R(cx[2]-32,yC(c)-13,64,26,'var(--soft)',{st:'var(--line)'})+T(cx[2],yC(c)+4,c,{fs:12,a:'middle'});});
  put(f,w,h,s,'Three people of the fact table, their home towns and countries.')}

// 3. activations: attention from the last token (blocks x positions) | the logit lens (rank by block)
let actMode='attn';
function act(){const f=el('it-actfig');if(!f)return;const w=W(f);let s='';
  if(actMode==='attn'){const x0=56,y0=40,cw=(w-x0-8)/NT,chh=24,h=y0+6*chh+64;
    D.toks.forEach((t,i)=>{s+=T(x0+cw*(i+.5),y0+6*chh+16,t===''?'\u2205':shown(t),{fs:cw<34?10.5:11.5,a:'middle',fill:i===NL?BL:(i===NT-1?AC:'var(--ink)'),w:i===NL||i===NT-1?600:400});});
    s+=T(x0,y0-22,'weight from " of" to each position, mean of 6 heads',{fs:11,fill:GR});
    for(let b=0;b<6;b++){const y=y0+b*chh;s+=T(x0-8,y+chh/2+4,'block '+(b+1),{fs:11,a:'end',fill:GR});
      D.attn[b].forEach((v,i)=>{s+=R(x0+cw*i+1,y+1,cw-2,chh-2,AC,{op:Math.max(.04,Math.min(1,v)),rx:2});if(v>=.2)s+=T(x0+cw*(i+.5),y+chh/2+4,v.toFixed(2),{fs:10.5,a:'middle',fill:v>.55?'var(--card)':'var(--ink)'});});}
    put(f,w,h,s,'Attention weight from the last token to each position, per block.');}
  else{const x0=56,y0=20,h=260,pw=w-x0-16,ph=h-y0-56,X=b=>x0+b/6*pw,mx=8192,Y=r=>y0+Math.log10(r)/Math.log10(mx)*ph;
    [1,10,100,1000,8192].forEach(v=>{s+=L(x0,Y(v),w-8,Y(v),'var(--line)',{d:v===1?null:'2 3'})+T(x0-6,Y(v)+4,v===8192?'8,192':String(v),{fs:11,a:'end',fill:GR})});
    for(let b=0;b<=6;b++)s+=T(X(b),h-36,b===0?'before':String(b),{fs:11,a:'middle',fill:GR});s+=T(x0+pw/2,h-18,'after block',{fs:11,a:'middle',fill:GR});
    if(D.lens_med[0])s+=PL(D.lens_med[0].map((r,b)=>[X(b),Y(Math.max(1,r))]),GR,{sw:2,d:'5 4'});
    s+=PL(D.lens_p1[0].map((r,b)=>[X(b),Y(r)]),AC,{sw:2.5});D.lens_p1[0].forEach((r,b)=>{s+=C(X(b),Y(r),3,AC)});
    s+=T(w-12,y0+ph*0.45,'rank of "'+P1.town+'" (1: the guess)',{fs:10.5,a:'end',fill:GR});
    put(f,w,h,s,'Rank of the town after each block.');}}
function actSeg(){const g=el('it-actmode');if(g)RD.seg(g,m=>{actMode=m;act()})}

// 4a. the measure: one row of positions, the prompt then the town's pieces fed in; where each piece is chosen, and which positions read the name
function posrow(){const f=el('it-posfig');if(!f)return;const w=W(f),ins=D.toks.concat(D.ans.slice(0,-1)),n=ins.length,NT0=D.toks.length,x0=6,cw=(w-12)/n,h=236,yb=96,bh=26;let s='';
  const cx=i=>x0+cw*(i+.5),fs=cw<30?9.5:11;
  ins.forEach((t,i)=>{const nm=i>=1&&i<=NL,fed=i>=NT0;
    s+=R(x0+cw*i+1.5,yb,cw-3,bh,nm?'var(--acc2)':'var(--soft)',{st:fed?AC:'var(--line)',sw:fed?1.6:1});
    s+=T(cx(i),yb+17,t===''?'\u2205':shown(t),{fs,a:'middle',fill:i===NT0-1?AC:'var(--ink)'});});
  D.ans.forEach((a,j)=>{const i=NT0-1+j;s+=L(cx(i),yb-2,cx(i),yb-30,AC,{sw:1.5,arr:'itO'})+T(cx(i),yb-36,shown(a),{fs:fs+.5,a:'middle',fill:AC,w:600});});
  s+=T(cx(NT0-1)-cw*.5-4,yb-52,'chosen here:',{fs:10.5,a:'end',fill:GR});
  const nx=(cx(1)+cx(NL))/2;
  D.ans.forEach((a,j)=>{const i=NT0-1+j,x2=cx(i),yy=yb+bh+4,dep=26+j*14;s+='<path d="M'+r1(nx)+','+yy+' C'+r1(nx)+','+(yy+dep)+' '+r1(x2)+','+(yy+dep)+' '+r1(x2)+','+(yy+4)+'" fill="none" stroke="'+BL+'" stroke-width="1.3" stroke-dasharray="3 3" marker-end="url(#itA)"/>';});
  s+=T(x0,yb+bh+62,'dashed: each of these positions reads the name',{fs:10.5,fill:BL});
  s+=T(w-6,h-6,'a copy at "of" fixes only the first choice',{fs:10.5,a:'end',fill:AC});
  s+=T(w-6,h-26,'orange borders: the town\'s pieces, fed in',{fs:10.5,a:'end',fill:AC});
  put(f,w,h,s,'One row of positions: the prompt, then the town\'s pieces fed in; each town piece is chosen at the position before it, and each of those positions reads the name.')}

// 4. activation patching: a stepper on the p1 pair (seed 0), then the share curves (3 seeds)
const bestB=D.best_b,BT=D.best_t;
function pOf(sh){return D.p_corr+sh*(D.p_clean-D.p_corr)}
function bars(s,x,y,w,items){const bw=w-150;items.forEach((it,i)=>{const yy=y+i*26;s.v+=T(x,yy+13,it[0],{fs:11.5})+R(x+140,yy+2,bw,16,'var(--soft)',{rx:3})+R(x+140,yy+2,Math.max(1,bw*Math.max(0,it[1])),16,it[2],{rx:3,cls:'rd-new'})+T(x+144+Math.max(1,bw*Math.max(0,it[1])),yy+14,it[1].toFixed(it[1]<0.001?4:(it[1]<0.1?3:2)),{fs:11,w:600});});}
function patchDraw(k){const f=el('it-patchfig');if(!f)return;const w=W(f),h=330;let s={v:''};const x0=8;const cap=el('it-patchcap');
  if(k<=3){const y0=18,cw=(w-16)/NT,lab=k===0?'clean run: '+P1.name:(k===1?'corrupted run: '+P2.name:'corrupted run, with clean vectors copied in after block '+bestB);
    s.v+=T(x0,y0,lab,{fs:12,w:600});
    for(let b=0;b<=6;b++){const y=y0+14+(6-b)*20;s.v+=T(w-8,y+12,'',{});for(let i=0;i<NT;i++){const on=b===bestB&&((k===2&&i===BT)||(k===3&&i>=1&&i<=NL));s.v+=R(x0+cw*i+2,y,cw-4,16,on?BL:(k>0&&i>=1&&i<=NL?'var(--acc2)':'var(--soft)'),{rx:2,cls:on?'rd-new':''});}}
    D.toks.forEach((t,i)=>{s.v+=T(x0+cw*(i+.5),y0+14+7*20+10,k===0||i<1||i>NL?(t===''?'\u2205':shown(t)):'\u00b7',{fs:cw<34?10.5:11.5,a:'middle',fill:i===NT-1?AC:'var(--ink)'})});
    s.v+=T(x0,y0+14+7*20+28,'rows: before any block (bottom) to after block 6 (top)',{fs:10.5,fill:GR});
    const pt=k===0?D.p_clean:(k===1?D.p_corr:pOf(k===2?D.grid[bestB][BT]:D.grid_all[bestB]));
    bars(s,x0,y0+14+7*20+44,w-16,[['P(whole "'+P1.town+'")',pt,AC]]);
    if(cap)cap.textContent=k===0?'Clean run: P("'+P1.town+'") = '+D.p_clean.toFixed(2)+'.':k===1?'Corrupted run: P("'+P1.town+'") = '+(D.p_corr<0.001?D.p_corr.toFixed(4):D.p_corr.toFixed(3))+'.':k===2?'One vector, the name\'s best single piece ("'+shown(D.toks[BT])+'") after block '+bestB+': P = '+pt.toFixed(3)+', share '+f2(D.grid[bestB][BT])+'.':'Every piece of the name after block '+bestB+': P = '+pt.toFixed(2)+', share '+f2(D.grid_all[bestB])+'.';}
  else{const x0c=44,y0=20,pw=w-x0c-14,ph=h-y0-80,X=b=>x0c+b/6*pw,Y=v=>y0+(1-(Math.max(-.1,Math.min(1.1,v))+.1)/1.2)*ph;
    [0,.5,1].forEach(v=>{s.v+=L(x0c,Y(v),w-8,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0c-6,Y(v)+4,String(v),{fs:11,a:'end',fill:GR})});
    for(let b=0;b<=6;b++)s.v+=T(X(b),h-60,b===0?'before':String(b),{fs:11,a:'middle',fill:GR});s.v+=T(x0c+pw/2,h-42,'copied after block',{fs:11,a:'middle',fill:GR});
    D.seeds.forEach((sd,i)=>{const o={sw:i?1.4:2.6,op:i?.55:1};s.v+=PL(sd.real_all.map((v,b)=>[X(b),Y(v)]),BL,o)+PL(sd.best.map((v,b)=>[X(b),Y(v)]),BL,Object.assign({d:'4 4'},o))+PL(sd.real_of.map((v,b)=>[X(b),Y(v)]),AC,o);});
    s.v+=T(X(0)+4,Y(D.seeds[0].real_all[0])-8,'the whole name',{fs:11.5,fill:BL,w:600})+T(X(1),Y(D.seeds[0].best[1])-8,'the best single piece',{fs:11,fill:BL})+T(w-10,Y(1)+16,'" of"',{fs:11.5,a:'end',fill:AC,w:600});
    s.v+=T(x0c,h-24,'share restored, mean over pairs',{fs:10.5,fill:GR})+T(x0c,h-8,'thick: seed 0; thin: seeds 1 and 2',{fs:10.5,fill:GR});
    if(cap)cap.textContent='Mean share over every pair, by block: the whole name, its best single piece, and the last token.';}
  put(f,w,h,s.v,'Activation patching on one pair of prompts, then the mean share by block.')}
let patchA=null;
function patchInit(){if(!el('it-patchfig'))return;if(!patchA&&RD.anim)patchA=RD.anim({card:'it-patchcard',ctl:'it-patchctl',n:5,draw:patchDraw,list:'sx-patch',ms:5200,label:'Step of the patch'});else patchDraw(0)}

// 5. the control: the whole name copied, from the clean person against a same-town donor, 3 seeds
function ctl(){const f=el('it-ctlfig');if(!f)return;const w=W(f),h=270,x0=44,y0=18,pw=w-x0-14,ph=h-y0-72,X=b=>x0+b/6*pw,Y=v=>y0+(1-(Math.max(-.1,Math.min(1.1,v))+.1)/1.2)*ph;let s='';
  [0,.5,1].forEach(v=>{s+=L(x0,Y(v),w-8,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-6,Y(v)+4,String(v),{fs:11,a:'end',fill:GR})});
  for(let b=0;b<=6;b++)s+=T(X(b),h-52,b===0?'before':String(b),{fs:11,a:'middle',fill:GR});s+=T(x0+pw/2,h-34,'whole name copied after block',{fs:11,a:'middle',fill:GR});
  D.seeds.forEach((sd,i)=>{const o={sw:i?1.4:2.6,op:i?.55:1};s+=PL(sd.real_all.map((v,b)=>[X(b),Y(v)]),BL,o)+PL(sd.ctl_all.map((v,b)=>[X(b),Y(v)]),GR,Object.assign({d:'5 4'},o));});
  s+=T(X(0)+4,Y(1)-8,'donor: '+P1.first+' (another town)',{fs:11.5,fill:BL,w:600})+T(X(0)+4,Y(0)-8,'donor: '+P3.first+' (same town as '+P2.first+')',{fs:11.5,fill:GR,w:600});
  s+=T(x0,h-16,'share of the clean town restored; thick: seed 0',{fs:10.5,fill:GR});
  put(f,w,h,s,'The control: copying a same-town donor\'s name restores nothing.')}

function all(){stack();world();act();posrow();ctl();if(patchA)patchA.redraw()}
actSeg();patchInit();RD.onRender(all);RD.onResize&&RD.onResize(()=>{stack();world();act();posrow();patchA?patchA.redraw():patchDraw(0);ctl()});
})();
