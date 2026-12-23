// ---- Lesson 8 (Reading tab): the figures. Data: window.L8D (22_js_l8_data.js, written by src/lesson8/make_l8_data.py). ----
(function(){
const D=window.L8D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="4" paint-order="stroke" stroke-linejoin="round"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#l8ar)"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const DEF='<defs><marker id="l8ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="l8-figsvg" ')};
const mn=s=>String(s).replace(/-/g,'\u2212'),pc=(v,d)=>(v*100).toFixed(d==null?0:d)+'%',f2=v=>mn(v.toFixed(2)),vec=a=>'('+a.map(v=>mn(String(+v.toFixed(3)))).join(', ')+')';
const FF='var(--c3)',GR='var(--mute)',EC=['var(--c1)','var(--c4)','var(--c3)','var(--c2)'];

// 1. three layers to scale
function scale(){const f=el('l8-scale');if(!f)return;const w=W(f),x0=4,full=w-8,u=full/4096,bh=30;let b='',y=16;
  const row=(ttl,sub,draw)=>{b+=T(x0,y,ttl,{fs:12,w:600})+T(w-4,y,sub,{fs:11,a:'end',fill:GR});y+=8;draw(y);y+=bh+26};
  row('wren as built','1,024 units, all run',y=>{b+=R(x0,y,1024*u,bh,FF,{rx:3})});
  row('wide wren','4,096 units, all run',y=>{b+=R(x0,y,4096*u,bh,FF,{rx:3})});
  row('MoE wren','8 experts of 512, 2 run',y=>{const g=3,ew=(full-7*g)/8;for(let i=0;i<8;i++){const on=i===2||i===5;b+=R(x0+i*(ew+g),y,ew,bh,on?FF:'transparent',{st:FF,sw:1.2,d:on?null:'3 3',rx:3})+T(x0+i*(ew+g)+ew/2,y+bh/2+4,'E'+(i+1),{fs:10.5,a:'middle',fill:on?'#fff':GR,w:on?700:400})}});
  b+=T(x0,y-6,'width of each box \u221d hidden units; lit = run for one token',{fs:10.5,fill:GR});
  put(f,w,y,b,'One block\u2019s feed-forward layer in three versions of wren, drawn to scale.')}

// 2. the router on the toy, step by step
const X=D.toy,EX=D.experts;
function rt(i){const f=el('l8-rt');if(!f)return;const w=W(f),nw=w<500,tk=i<6?'the':'dog',t=X[tk],h=300;let b='';
  const c0=4,c1=nw?92:118,c2=nw?(w*.55):(w*.52),rowH=52,y0=34;
  b+=T(c0,16,'token',{fs:11,fill:GR,w:600})+T(c1,16,'router score',{fs:11,fill:GR,w:600})+T(c2,16,i>=4?'expert writes':'',{fs:11,fill:GR,w:600});
  b+=R(c0,y0+rowH,c1-c0-14,70,'var(--acc2)',{rx:6})+T(c0+(c1-c0-14)/2,y0+rowH+30,'"'+tk+'"',{fs:14,a:'middle',w:700})+T(c0+(c1-c0-14)/2,y0+rowH+50,vec(t.x),{fs:nw?10.5:12,a:'middle'});
  const chosen=t.top.map(v=>v-1);
  for(let e=0;e<4;e++){const y=y0+e*rowH,on=i>=2&&chosen.includes(e)||i>=6,off=i>=2&&!chosen.includes(e),gi=chosen.indexOf(e);
    b+=T(c1,y+8,'expert '+(e+1)+(nw?'':', row '+vec(EX[e].router)),{fs:10.5,fill:EC[e],w:600});
    b+=R(c1,y+13,c2-c1-18,28,off?'transparent':'var(--card)',{st:EC[e],sw:off?1:1.5,d:off?'3 3':null,rx:5});
    if(i>=1||i>=6)b+=T(c1+(c2-c1-18)/2,y+32,mn(String(t.scores[e])),{fs:12.5,a:'middle',w:600,fill:off?GR:'var(--ink)',cls:i===1||i===6?'rd-new':''});
    if(i>=3&&gi>=0){b+=T(c2-22,y+32,'g '+t.gates[gi].toFixed(2),{fs:11,a:'end',fill:EC[e],w:700,cls:i===3?'rd-new':''})}
    if(i>=4&&gi>=0){const o=t.expert_out[e+1];b+=L(c2-16,y+27,c2+4,y+27,'var(--mute)',{arr:1});b+=R(c2+8,y+13,w-c2-12,28,'var(--card)',{st:EC[e],sw:1.5,rx:5})+T(c2+8+(w-c2-12)/2,y+32,vec(o),{fs:12,a:'middle',cls:i===4||i===6?'rd-new':''})}
    else if(i>=2&&off)b+=T(c2+8,y+32,'not run',{fs:11,fill:GR})}
  if(i>=5){const g=t.gates,o=t.out;b+=R(4,y0+4*rowH+6,w-8,44,'var(--acc2)',{rx:6});
    b+=T(w/2,y0+4*rowH+26,g[0].toFixed(2)+' \u00d7 E'+t.top[0]+' + '+g[1].toFixed(2)+' \u00d7 E'+t.top[1]+' = '+vec(o.map(v=>+v.toFixed(2))),{fs:nw?11.5:13,a:'middle',w:700,cls:'rd-new'});
    b+=T(w/2,y0+4*rowH+42,'what the layer adds to "'+tk+'"',{fs:10.5,a:'middle',fill:GR})}
  else if(i===0)b+=T(w/2,y0+4*rowH+28,'4 experts of one hidden unit each; keep the best 2',{fs:11.5,a:'middle',fill:GR});
  put(f,w,h,b,'The router on the toy, step '+(i+1)+' of 7.')}

// 3. loads after training, no balancing against the balancing loss
function load(){const f=el('l8-load');if(!f)return;const R_=D.runs;if(!R_.moe_none||!R_.moe_aux)return;const w=W(f),gap=14,pw=(w-gap-22)/2,cw=pw/8,ch=Math.min(30,cw*.8),h=26+6*ch+30;let b='';
  [['no balancing',R_.moe_none.load[0]],['balancing loss',R_.moe_aux.load[0]]].forEach((p,j)=>{const x0=22+j*(pw+gap);b+=T(x0,14,p[0],{fs:12,w:600});
    p[1].forEach((row,r)=>{row.forEach((v,c)=>{const y=22+r*ch;b+=R(x0+c*cw+1,y+1,cw-2,ch-2,FF,{op:Math.min(1,.06+v/.5),rx:2});
      if(cw>=24)b+=T(x0+c*cw+cw/2,y+ch/2+4,v<.005?'0':String(Math.round(v*100)),{fs:cw>=34?11:9.5,a:'middle',fill:v>.25?'#fff':'var(--ink)'})});
      if(j===0)b+=T(18,22+r*ch+ch/2+4,String(r+1),{fs:10,a:'end',fill:GR})})});
  b+=T(4,h-6,'rows: blocks 1 to 6; columns: experts 1 to 8; numbers: % of choices',{fs:10.5,fill:GR});put(f,w,h,b,'Expert loads per block, without and with balancing.')}

// 4. three ways to cut 4,096 units
function cut(){const f=el('l8-cut');if(!f)return;const w=W(f),full=w-8,bh=28;let b='',y=16;
  const row=(ttl,n,lit,shared)=>{b+=T(4,y,ttl,{fs:11.5,w:600});y+=8;const tot=4096+(shared?256:0),u=full/4352,g=2;let x=4;
    if(shared){b+=R(x,y,256*u,bh,'var(--c5)',{rx:2})+T(x+128*u,y+bh+13,'shared',{fs:10,a:'middle',fill:'var(--c5)'});x+=256*u+6}
    const ew=(4096*u-(n-1)*g)/n;for(let i=0;i<n;i++){const on=lit.includes(i);b+=R(x+i*(ew+g),y,ew,bh,on?FF:'transparent',{st:FF,sw:1,d:on?null:'2 2',rx:2})}
    y+=bh+(shared?28:20)};
  row('8 experts of 512, 2 chosen',8,[2,5]);row('16 experts of 256, 4 chosen',16,[1,6,9,13]);row('1 shared + 16 routed of 256, 3 chosen',16,[3,8,12],1);
  put(f,w,y,b,'Three ways to cut the MoE layer, drawn to scale.')}

// 5. losses: dense, MoE variants, wide
function cmp(){const f=el('l8-cmp');if(!f)return;const R_=D.runs,rows=[['base','wren as built (dense)','5.9 M / 5.9 M'],['moe_none','MoE, no balancing',''],['moe_aux','MoE, balancing loss','15.3 M / 5.9 M'],['moe_bias','MoE, bias balancing',''],['fine','MoE, 16 experts, 4 chosen',''],['fine_shared','MoE, 1 shared + 16, 3 chosen',''],['wide','wide wren (dense)','15.3 M / 15.3 M']].filter(r=>R_[r[0]]);
  const w=W(f),nw=w<520,lw=nw?0:178,x0=lw+8,pw=w-x0-12,rh=nw?44:30,h=24+rows.length*rh+26;const all=rows.flatMap(r=>R_[r[0]].losses),lo=Math.floor((Math.min(...all)-.01)*100)/100,hi=Math.ceil((Math.max(...all)+.01)*100)/100,X=v=>x0+(v-lo)/(hi-lo)*pw;let b='';
  for(let v=lo;v<=hi+1e-9;v+=.02){b+=L(X(v),14,X(v),h-24,'var(--line)',{d:'2 3'})+T(X(v),h-10,v.toFixed(2),{fs:10.5,a:'middle',fill:GR})}
  rows.forEach((r,j)=>{const y=24+j*rh+(nw?16:0),d=R_[r[0]],c=r[0]==='base'||r[0]==='wide'?GR:FF;
    b+=T(nw?4:4,nw?y-8:y+4,r[1]+(r[2]?'  ('+r[2]+')':''),{fs:11,w:r[2]?600:400});
    d.losses.forEach(v=>b+='<circle cx="'+r1(X(v))+'" cy="'+r1(y)+'" r="4" fill="'+c+'" opacity=".55"/>');
    b+=L(X(d.mean),y-8,X(d.mean),y+8,c,{sw:2.5})+T(X(d.mean)+6,y-6,d.mean.toFixed(3),{fs:10.5,fill:'var(--ink)',halo:1})});
  b+=T(x0,h-24+0,'',{});b+=T(w-4,h-24,'held-out loss \u2192 lower is better',{fs:10,a:'end',fill:GR});put(f,w,h,b,'Held-out loss of dense and MoE versions of wren.')}

// 6. OLMoE: same first-choice expert, by kind of pair and layer
function ol(){const f=el('l8-ol');if(!f||!D.olmoe)return;const Ls=D.olmoe.layers,w=W(f),h=250,x0=38,y0=16,pw=w-x0-10,ph=h-y0-76;
  const ks=[['same token, different topic','var(--c1)',''],['same token, same topic','var(--c1)','5 4'],['different token, same topic','var(--c4)',''],['different token, different topic','var(--c4)','5 4']];
  const mx=Math.min(1,Math.ceil(Math.max(...Ls.flatMap(l=>ks.map(k=>l.pairs[k[0]].rate)))*10)/10),X=i=>x0+i*pw/(Ls.length-1),Y=v=>y0+ph-v/mx*ph;let b='';
  for(let v=0;v<=mx+1e-9;v+=mx>.5?.2:.1)b+=L(x0,Y(v),w-6,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-4,Y(v)+4,pc(v),{fs:10,a:'end',fill:GR});
  ks.forEach(k=>{b+='<polyline points="'+Ls.map((l,i)=>r1(X(i))+','+r1(Y(l.pairs[k[0]].rate))).join(' ')+'" fill="none" stroke="'+k[1]+'" stroke-width="2"'+(k[2]?' stroke-dasharray="'+k[2]+'"':'')+'/>'});
  Ls.forEach((l,i)=>{if(i%3===0||i===Ls.length-1)b+=T(X(i),y0+ph+14,String(l.layer),{fs:10,a:'middle',fill:GR})});
  b+=T(x0+pw/2,y0+ph+28,'layer',{fs:10.5,a:'middle',fill:GR});
  ks.forEach((k,j)=>{const lx=4+(j%2)*(w/2),ly=h-28+Math.floor(j/2)*15;b+=L(lx,ly-4,lx+22,ly-4,k[1],{sw:2,d:k[2]||null})+T(lx+26,ly,k[0],{fs:10.5})});
  put(f,w,h,b,'OLMoE: how often two tokens get the same first-choice expert, by layer.')}

const ra=el('l8-rt-card')?RD.anim({card:'l8-rt-card',ctl:'l8-rt-ctl',n:7,ms:4600,label:'Step',list:'sx-l8-rt',draw:rt}):null;
const all=()=>{scale();load();cut();cmp();ol();if(ra)ra.redraw()};
RD.onRender(all,'t-read');RD.onResize(all,'t-read');all();
})();
