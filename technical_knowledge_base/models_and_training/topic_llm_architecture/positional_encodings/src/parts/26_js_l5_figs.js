// ---- Lesson 5 (Reading tab): the figures. Data: window.L5D (26_js_l5_data.js, written by src/lesson5/make_l5_data.py). ----
(function(){
const D=window.L5D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(String(s))+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#'+o.arr+')"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const PL=(pts,c,o)=>{o=o||{};return '<polyline fill="none" stroke="'+c+'" stroke-width="'+(o.sw||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+' points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'"/>'};
const mk=(id,c)=>'<marker id="'+id+'" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="'+c+'"/></marker>';
const DEF='<defs>'+mk('l5aq','var(--c1)')+mk('l5ak','var(--c4)')+mk('l5am','var(--mute)')+'</defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="l5-figsvg" ')};
const pc=v=>(v*100).toFixed(v<.1?1:0)+'%',tr=s=>String(s).trim()||String(s);
const QC='var(--c1)',KC='var(--c4)',AC='var(--c2)';
// a line chart helper: series [{name,pts:[[x,y]],c,d}], axes
function chart(f,o){const w=W(f),nw=w<470,h=o.h||(nw?220:250),ml=nw?34:40,mr=nw?64:84,mt=14,mb=34,pw=w-ml-mr,ph=h-mt-mb;
  const X=x=>ml+(x-o.x0)/(o.x1-o.x0)*pw,Y=y=>mt+ph-(y-o.y0)/(o.y1-o.y0)*ph;let b='';
  o.yt.forEach(t=>{b+=L(ml,Y(t),ml+pw,Y(t),'var(--line)')+T(ml-4,Y(t)+4,t,{fs:11,a:'end',fill:'var(--mute)'})});
  o.xt.forEach(t=>{b+=T(X(t),mt+ph+15,t,{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T(ml+pw/2,h-4,o.xl,{fs:11.5,a:'middle',fill:'var(--mute)'});
  (o.vl||[]).forEach(v=>{b+=L(X(v.x),mt,X(v.x),mt+ph,'var(--mute)',{d:'4 3'})+T(X(v.x)+4,mt+10,v.t,{fs:11,fill:'var(--mute)'})});
  (o.hl||[]).forEach(v=>{b+=L(ml,Y(v.y),ml+pw,Y(v.y),'var(--mute)',{d:'4 3'})+T(ml+pw*.42,Y(v.y)-5,v.t,{fs:11,fill:'var(--mute)'})});
  const ends=[];o.series.forEach(s=>{const p=s.pts.map(q=>[X(q[0]),Y(Math.min(o.y1,q[1]))]);b+=PL(p,s.c,{d:s.d,sw:2.2});s.pts.forEach((q,i)=>{if(s.dots)b+='<circle cx="'+r1(p[i][0])+'" cy="'+r1(p[i][1])+'" r="2.6" fill="'+s.c+'"/>'});ends.push({y:p[p.length-1][1],x:p[p.length-1][0],s})});
  ends.sort((a,c)=>a.y-c.y);let last=-99;ends.forEach(e=>{const y=Math.max(e.y+4,last+13);last=y;b+=T(e.x+5,y,e.s.name,{fs:11.5,fill:e.s.c,w:600})});
  put(f,w,h,b,o.label)}

// 1a. the pair: five likeliest next tokens, NoPE without and with the mask, first run
function pair(){const f=el('l5-pair');if(!f)return;const w=W(f),nw=w<470,P=D.pair.runs,cols=[['nope_nomask_s0','no mask'],['nope_mask_s0','mask kept']],rows=[[0,'"… Tim threw the bone."'],[1,'"… the bone threw Tim."']];
  const gx=nw?6:12,cw=(w-gx)/2,rh=19,bh=5*rh+28;let b='';const mx=Math.max(...cols.map(c=>Math.max(...P[c[0]][0].concat(P[c[0]][1]).map(t=>t[1]))));
  cols.forEach((c,ci)=>{const x=ci*(cw+gx);b+=T(x+2,14,'wren, no place rows, '+c[1],{fs:nw?11.5:12.5,w:700,fill:ci?AC:'var(--mute)'});
    rows.forEach((r,ri)=>{const y=24+ri*(bh+8);b+=T(x+2,y+12,r[1],{fs:11,fill:'var(--mute)'});const lw=nw?40:50;
      P[c[0]][r[0]].forEach((t,k)=>{const yy=y+18+k*rh,bw=(cw-lw-48)*t[1]/mx;b+=T(x+lw-4,yy+12,tr(t[0]),{fs:nw?11:12,a:'end'});b+=R(x+lw,yy+2,Math.max(1.5,bw),rh-6,ci?AC:'var(--mute)',{op:ci?.85:.5});b+=T(x+lw+bw+4,yy+12,pc(t[1]),{fs:11})})})});
  put(f,w,24+2*(bh+8),b,'The five likeliest next tokens after two sentences with the same tokens in a different order')}

// 1b. the probe: error in positions by block
const PN={nope_mask:['NoPE + mask','var(--c2)'],nope_nomask:['no mask','var(--mute)'],learned_mask:['learned','var(--c1)'],nope_untrained_mask:['untrained','var(--c5)']};
function probe(){const f=el('l5-probe');if(!f)return;
  chart(f,{x0:0,x1:6,y0:0,y1:70,xt:[0,1,2,3,4,5,6],yt:[0,20,40,60],xl:'after block (0: the input)',label:'Probe error in positions by block',hl:[{y:D.probe_chance,t:'blind guessing'}],
    series:Object.keys(PN).map(k=>({name:PN[k][0],c:PN[k][1],dots:1,d:k==='nope_untrained_mask'?'5 3':null,pts:D.probe[k].map((v,i)=>[i,v])}))});
  // the probe table is written into the page by build.sh
}

// 2. clock hands: sinusoidal rows at two speeds, positions 1 to 12
function clock(){const f=el('l5-clock');if(!f)return;const w=W(f),nw=w<470,n=12,cols=nw?4:6,cw=w/cols,rr=Math.min(cw*.36,40),rh=2*rr+34;let b='';
  for(let p=1;p<=n;p++){const cx=((p-1)%cols+.5)*cw,cy=Math.floor((p-1)/cols)*rh+rr+8;
    b+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(rr)+'" fill="var(--soft)" stroke="var(--line)"/>';
    [[1,AC,rr*.92,2.6],[.1,QC,rr*.62,3.4]].forEach(([s,c,len,sw])=>{const a=p*s;b+=L(cx,cy,cx+len*Math.sin(a),cy-len*Math.cos(a),c,{sw})});
    b+=T(cx,cy+rr+15,'position '+p,{fs:11,a:'middle',fill:'var(--mute)'})}
  const y=Math.ceil(n/cols)*rh+8;b+=L(8,y,26,y,AC,{sw:2.6})+T(30,y+4,'fast: 1 radian per position',{fs:11.5})+L(nw?8:w/2,y+(nw?18:0),(nw?26:w/2+18),y+(nw?18:0),QC,{sw:3.4})+T((nw?30:w/2+22),y+4+(nw?18:0),'slow: 0.1 radian',{fs:11.5});
  put(f,w,y+(nw?28:12),b,'Two clock hands for positions 1 to 12')}

// 3. RoPE on one dial (stepper, 5 steps)
const RS=[null,[3,2],[10,9],[103,102],[3,1]];
function rope(i){const f=el('l5-rope-fig');if(!f)return;const w=W(f),nw=w<470,h=nw?250:290,cx=nw?w*.36:w*.34,cy=h/2+4,rr=Math.min(h*.36,cx-20);let b='';
  b+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(rr)+'" fill="var(--soft)" stroke="var(--line)"/>'+L(cx-rr,cy,cx+rr,cy,'var(--line)')+L(cx,cy-rr,cx,cy+rr,'var(--line)');
  const st=RS[i],aq=st?st[0]*.5:0,ak=st?st[1]*.5:0,sc=st?2*Math.cos((st[0]-st[1])*.5):2;
  const P=(a,len)=>[cx+len*Math.cos(a),cy-len*Math.sin(a)];
  const k=P(ak,rr*.95),q=P(aq,rr*.5);
  if(st){const a0=Math.min(aq,ak),a1=Math.max(aq,ak),ra=rr*.3;const p0=P(a0,ra),p1=P(a1,ra);b+='<path d="M'+r1(p0[0])+','+r1(p0[1])+' A'+r1(ra)+','+r1(ra)+' 0 0 0 '+r1(p1[0])+','+r1(p1[1])+'" fill="none" stroke="var(--mute)" stroke-width="1.5" class="rd-new"/>'}
  b+=L(cx,cy,k[0],k[1],KC,{sw:3,arr:'l5ak',cls:'rd-new'})+L(cx,cy,q[0],q[1],QC,{sw:3,arr:'l5aq',cls:'rd-new'});
  const tx=nw?cx+rr+10:cx+rr+20,fs=nw?11.5:12.5;let y=cy-rr+10;const line=(s,o)=>{b+=T(tx,y,s,Object.assign({fs},o||{}));y+=fs+7};
  line(st?'"bone" at '+st[1]+', "the" at '+st[0]:'unturned',{w:700});
  line('key: turned '+ak.toFixed(1),{fill:KC,w:600});line('query: turned '+aq.toFixed(1),{fill:QC,w:600});
  line('between: '+(aq-ak).toFixed(1)+' radian');y+=6;line('score '+sc.toFixed(3),{w:700,fs:fs+2,fill:AC});
  if(st)line('= 2 × cos '+(aq-ak).toFixed(1),{fill:'var(--mute)'});
  put(f,w,h,b,'RoPE on one pair, step '+(i+1))}
const ra=el('l5-rope-card')?RD.anim({card:'l5-rope-card',ctl:'l5-rope-ctl',n:5,ms:4400,label:'Step',list:'sx-l5-rope',draw:rope}):null;

// 4. ALiBi on the toy: scores before and after, both orders
function alibi(){const f=el('l5-alibi-fig');if(!f)return;const t=D.toy,w=W(f),nw=w<470;let b='';
  const sets=[['dog bone the',['dog','bone','the'],[-4,4,2],t.alibi_dbt],['bone dog the',['bone','dog','the'],[4,-4,2],t.alibi_bdt]];
  const gh=nw?150:160,cw=(w-20)/3,Y0=v=>v;let y0=4;
  sets.forEach(s=>{b+=T(4,y0+13,'"'+s[0]+'": the last "the" asks; brings back '+s[3].back.toFixed(3),{fs:nw?11.5:12.5,w:700});const base=y0+22+(gh-60)/2+6,sc=(gh-70)/16;
    b+=L(6,base,w-6,base,'var(--line)');
    s[1].forEach((wd,k)=>{const x=10+k*cw,bw=Math.min(28,cw/4),before=s[2][k],after=s[3].scores[k];
      b+=R(x+cw/2-bw-2,before>0?base-before*sc:base,bw,Math.abs(before)*sc,'var(--mute)',{op:.45});
      b+=R(x+cw/2+2,after>0?base-after*sc:base,bw,Math.abs(after)*sc,AC,{op:.85});
      b+=T(x+cw/2-bw/2-2,(before>0?base-before*sc-4:base+Math.abs(before)*sc+12),before,{fs:11,a:'middle',fill:'var(--mute)'});
      b+=T(x+cw/2+bw/2+2,(after>0?base-after*sc-4:base+Math.abs(after)*sc+12),after,{fs:11,a:'middle',fill:AC,w:600});
      b+=T(x+cw/2,y0+gh+4,wd+' ('+(2-k)+' back): '+(s[3].w[k]<.001?s[3].w[k].toFixed(4):s[3].w[k].toFixed(3)),{fs:nw?10.5:11.5,a:'middle'})});
    y0+=gh+16});
  put(f,w,y0,b,'ALiBi on the toy: scores before and after the penalty')}

// 5. the five schemes: loss dots, and loss by position past 256
const SC={learned:['learned','var(--c1)'],nope:['NoPE','var(--mute)'],sin:['sinusoids','var(--c5)'],rope:['RoPE','var(--c2)'],alibi:['ALiBi','var(--c3)']};
function loss(){const f=el('l5-loss');if(!f)return;const w=W(f),nw=w<470;
  const top=document.createElement('div'),bot=document.createElement('div');f.innerHTML='';f.appendChild(top);f.appendChild(bot);
  const ks=Object.keys(SC),x0=1.78,x1=1.91,ml=nw?70:84,mr=16,pw=w-ml-mr,X=v=>ml+(v-x0)/(x1-x0)*pw;let b='';
  [1.8,1.85,1.9].forEach(t=>{b+=L(X(t),6,X(t),ks.length*26+8,'var(--line)')+T(X(t),ks.length*26+22,t.toFixed(2),{fs:11,a:'middle',fill:'var(--mute)'})});
  ks.forEach((k,i)=>{const y=18+i*26,v=D.loss[k],m=v.reduce((a,c)=>a+c,0)/v.length;b+=T(ml-8,y+4,SC[k][0],{fs:12,a:'end',w:600,fill:SC[k][1]});
    b+=L(X(m),y-8,X(m),y+8,SC[k][1],{sw:3});v.forEach(x=>{b+='<circle cx="'+r1(X(x))+'" cy="'+y+'" r="3.6" fill="'+SC[k][1]+'" opacity=".75"/>'})});
  b+=T(ml+pw/2,ks.length*26+38,'held-out loss, texts of 256 (lower is better)',{fs:11.5,a:'middle',fill:'var(--mute)'});
  top.innerHTML=RD.svg(w,ks.length*26+44,b,'Held-out loss of five schemes, three runs each').replace('<svg ','<svg class="l5-figsvg" ');
  chart(bot,{x0:0,x1:1024,y0:1.5,y1:6,xt:[0,256,512,768,1024],yt:[2,3,4,5,6],xl:'position in a text of 1,024 tokens',label:'Loss by position past the trained length',vl:[{x:256,t:'trained length'}],
    series:['nope','sin','rope','alibi'].map(k=>({name:SC[k][0],c:SC[k][1],pts:D.past[k].map((v,i)=>[i*32+16,v])}))})}

// 6a. robin's rows: similarity by distance
function robin(){const f=el('l5-robin');if(!f)return;const c=D.robin_cos;
  chart(f,{x0:0,x1:255,y0:-.4,y1:1,xt:[1,50,100,150,200],yt:[-.4,-.2,0,.2,.4,.6,.8,1],xl:'distance between two positions',label:"Robin's place rows and sinusoids: similarity by distance",h:220,
    series:[{name:'sinusoids',c:'var(--c5)',d:'5 4',pts:D.sin_cos.map((v,i)=>[i+1,v])},{name:'robin',c:'var(--c1)',pts:c.map((v,i)=>[i+1,v])}]})}

// 6b. guest: share by pair
function gshare(){const f=el('l5-gshare');if(!f)return;const w=W(f),nw=w<470,s=D.g_share,mx=Math.max(...s),ml=30,pw=w-ml-8,h=170,ph=120,bw=pw/s.length;let b='';
  [0,.05,.1,.15].forEach(t=>{const y=10+ph-t/mx*ph*.95;if(t<=mx)b+=L(ml,y,w-8,y,'var(--line)')+T(ml-4,y+4,t?t.toFixed(2):'0',{fs:11,a:'end',fill:'var(--mute)'})});
  s.forEach((v,i)=>{const bh=v/mx*ph*.95,c=i<8?QC:i>=24?AC:'var(--mute)';b+=R(ml+i*bw+1,10+ph-bh,bw-2,bh,c,{rx:1,op:.85})});
  [0,8,16,24,31].forEach(i=>{b+=T(ml+i*bw+bw/2,10+ph+14,i,{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T(ml,h-6,'pair (0: fastest, 31: slowest)',{fs:11.5,fill:'var(--mute)'});b+=T(ml+pw*.55,24,'8 slowest: '+(s.slice(24).reduce((a,c)=>a+c,0)).toFixed(2),{fs:11.5,a:'end',fill:AC,w:600});
  put(f,w,h,b,"Each of the guest's pairs' share of query size times key size")}

// 6c. head kinds under removal
function heads(){const f=el('l5-heads');if(!f)return;const w=W(f),nw=w<470,G=D.g2;let b='';
  const avg=(d,k)=>{const v=Object.values(d).map(x=>x[k]);return v.reduce((a,c)=>a+c,0)/v.length};
  const kinds=[['previous-token heads',G.prev],['copying heads',G.copy]],bars=[['all','all pairs','var(--ink)'],['nf','without fastest 8',QC],['ns','without slowest 8',AC],['rmed','without 8 random','var(--mute)']];
  const lw=nw?118:140,pw=w-lw-46,rh=17;let y=4;
  kinds.forEach(([name,d])=>{b+=T(4,y+13,name+' ('+Object.keys(d).length+')',{fs:12.5,w:700});y+=20;
    bars.forEach(([k,lab,c])=>{const v=avg(d,k);b+=T(lw-6,y+12,lab,{fs:11.5,a:'end'})+R(lw,y+2,pw*v,rh-5,c,{op:.8})+T(lw+pw*v+4,y+12,v.toFixed(2),{fs:11.5});y+=rh});y+=10});
  b+=T(lw,y+6,'weight on the right token, 0 to 1',{fs:11.5,fill:'var(--mute)'});
  put(f,w,y+12,b,'Weight on the right token with pairs removed, by kind of head')}

function all(){pair();probe();clock();alibi();loss();robin();gshare();heads();if(ra)ra.redraw&&ra.redraw()}
RD.onRender(all);RD.onResize(all);all();
})();
