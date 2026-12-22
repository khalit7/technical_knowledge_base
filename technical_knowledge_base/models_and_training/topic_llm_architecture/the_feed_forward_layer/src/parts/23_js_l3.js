// ---- Lesson 3 (Reading tab): the figures. Data: window.L3D (22_js_l3_data.js, written by src/lesson3/make_l3_data.py). ----
(function(){
const D=window.L3D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="4" paint-order="stroke" stroke-linejoin="round"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#l3ar)"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const DEF='<defs><marker id="l3ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="l3-figsvg" ')};
const pc=(v,d)=>(v*100).toFixed(d==null?(v<.1?1:0):d)+'%',mn=s=>String(s).replace('-','\u2212');
const f2=v=>mn(v.toFixed(2)),f3=v=>mn(v.toFixed(3)),vec=a=>'('+a.map(v=>mn(+v.toFixed(3))).join(', ')+')';
const FF='var(--c3)',AT='var(--c2)',GR='var(--mute)',U1='var(--c1)',U2='var(--c4)';

// 1. loss by kind of token, three models
function kinds(){const f=el('l3-kinds');if(!f)return;const w=W(f),h=238,K=D.kinds,ms=[['base','as built',GR,1],['noffn','no feed-forward',AT,.45],['attn18','18 attention layers',AT,1]],cats=['already in the text','new','rest of a word'];
  const x0=34,y0=20,ph=h-y0-58,mx=3.2,Y=v=>y0+ph-v/mx*ph,gw=(w-x0-6)/3,bw=Math.min(34,(gw-18)/3);let b='';
  [0,1,2,3].forEach(v=>{b+=L(x0,Y(v),w-4,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-5,Y(v)+4,String(v),{fs:11,a:'end',fill:GR})});
  cats.forEach((c,i)=>{const gx=x0+i*gw+(gw-3*bw-8)/2;ms.forEach((m,j)=>{const v=K[m[0]][i],x=gx+j*(bw+4);b+=R(x,Y(v),bw,Y(0)-Y(v),m[2],{op:m[3],rx:2})+T(x+bw/2,Y(v)-4,v.toFixed(2),{fs:10.5,a:'middle',fill:GR})});
    b+=T(x0+i*gw+gw/2,Y(0)+15,c,{fs:11.5,a:'middle'})});
  const nw=w<520;ms.forEach((m,j)=>{const lx=nw?x0+(j%2)*(w-x0)/2:x0+j*(w-x0)/3,ly=nw?h-26+Math.floor(j/2)*15:h-18;b+=R(lx,ly,11,11,m[2],{op:m[3],rx:2})+T(lx+15,ly+10,(nw?'':'wren ')+m[1],{fs:11})});
  b+=T(x0-28,y0-6,'loss',{fs:11,fill:GR});put(f,w,h,b,'Loss by kind of token for three versions of wren.')}

// 2. the toy, step by step
const TY=D.toy;
function toy(i){const f=el('l3-toy');if(!f)return;const w=W(f),nw=w<480,tk=i<4?'the':i===4?'dog':i===5?'bone':'the',t=TY[tk],lin=i===6;
  const h=nw?300:270,cx=nw?6:12,colW=(w-2*cx)/4;let b='';
  const xs=[cx,cx+colW,cx+2*colW,cx+3*colW],hd=['token x','score k · x','bend','writes'];
  hd.forEach((s,j)=>b+=T(xs[j]+colW/2,16,s,{fs:11.5,a:'middle',fill:GR,w:600}));
  b+=R(xs[0]+6,60,colW-14,90,'var(--acc2)',{rx:6})+T(xs[0]+colW/2-1,86,'"'+tk+'"',{fs:14,a:'middle',w:700})+T(xs[0]+colW/2-1,110,vec(t.stream),{fs:nw?11:12.5,a:'middle'});
  const units=[{k:'(1, \u22121)',v:'(0.5, 0)',c:U1},{k:'(\u22121, 1)',v:'(0, 0.5)',c:U2}];
  units.forEach((u,j)=>{const y=44+j*76,sc=t.pre[j],bent=lin?sc:Math.max(0,sc),out=j?[0,bent*0.5]:[bent*0.5,0];
    b+=T(xs[1]+4,y-6,'unit '+(j+1)+', key '+u.k,{fs:10.5,fill:u.c,w:600});
    const on1=i>=1,on2=i>=2,on3=i>=3;
    b+=R(xs[1]+4,y,colW-12,34,on1?'var(--card)':'transparent',{st:u.c,sw:on1?1.5:1,d:on1?null:'3 3',rx:5})+(on1?T(xs[1]+colW/2-2,y+22,f3(sc),{fs:13,a:'middle',w:600,cls:i===1?'rd-new':''}):'');
    const asleep=on2&&bent===0;
    b+=R(xs[2]+4,y,colW-12,34,on2?(asleep?'transparent':'var(--card)'):'transparent',{st:u.c,sw:on2?1.5:1,d:on2&&!asleep?null:'3 3',rx:5})+(on2?T(xs[2]+colW/2-2,y+22,asleep?'0 (asleep)':f3(bent),{fs:asleep?11.5:13,a:'middle',w:600,fill:asleep?GR:'var(--ink)',cls:i===2?'rd-new':''}):'');
    b+=R(xs[3]+4,y,colW-12,34,on3&&!asleep?'var(--card)':'transparent',{st:u.c,sw:on3?1.5:1,d:on3&&!asleep?null:'3 3',rx:5})+(on3?T(xs[3]+colW/2-2,y+22,asleep?'nothing':vec(out),{fs:nw?10.5:12,a:'middle',fill:asleep?GR:'var(--ink)',cls:i===3?'rd-new':''}):'')+(on3&&!nw?T(xs[3]+colW/2-2,y+48,'value '+u.v,{fs:10,a:'middle',fill:GR}):'');
    if(on1)b+=L(xs[0]+colW-8,105,xs[1]+2,y+17,'var(--mute)',{arr:1});if(on2)b+=L(xs[1]+colW-8,y+17,xs[2]+2,y+17,'var(--mute)',{arr:1});if(on3)b+=L(xs[2]+colW-8,y+17,xs[3]+2,y+17,'var(--mute)',{arr:1})});
  if(i>=3){const o=lin?t.linear:t.ffn;b+=R(cx,200,w-2*cx,nw?84:56,'var(--acc2)',{rx:6});
    b+=T(w/2,222,'the layer writes '+vec(o)+(lin?'  (no bend: both units speak)':''),{fs:nw?12:13.5,a:'middle',w:700,cls:'rd-new'});
    b+=T(w/2,244,lin?'every token gets the same matrix [[0.5, \u22120.5], [\u22120.5, 0.5]] times x':'"'+tk+'" becomes '+vec(t.stream.map((v,k)=>v+o[k]))+' after the layer is added',{fs:nw?10.5:12,a:'middle',fill:GR})}
  else if(i===0){b+=T(w/2,222,'three tokens, as attention left them:',{fs:11.5,a:'middle',fill:GR});b+=T(w/2,240,'"dog" (0, 4), "bone" (3.964, 0.036), "the" (2.575, 0.18)',{fs:nw?10.5:11.5,a:'middle',fill:GR})}
  put(f,w,h,b,'The toy feed-forward layer, step '+(i+1)+' of 7.')}

// 3. the toy's layer as two rules (static)
function rules(){const f=el('l3-rules');if(!f)return;const w=W(f),nw=w<480,h=168,t=TY.the,cs=nw?[0,.2,.4,.6,.78]:[0,.17,.37,.55,.75],hd=['unit','key','score on "the"','bent','value × bent'];let b='';
  hd.forEach((s,j)=>b+=T(8+cs[j]*(w-16),16,s,{fs:11,fill:GR,w:600}));
  [[U1,'(1, \u22121)',t.pre[0],'(0.5, 0)'],[U2,'(\u22121, 1)',t.pre[1],'(0, 0.5)']].forEach((u,j)=>{const y=30+j*48,bt=Math.max(0,u[2]),o=j?[0,bt*.5]:[bt*.5,0];
    b+=R(4,y,w-8,38,'var(--card)',{st:u[0],sw:1.3,rx:6})+T(8+cs[0]*(w-16)+4,y+24,String(j+1),{fs:13,w:700,fill:u[0]})+T(8+cs[1]*(w-16),y+24,u[1],{fs:12})+T(8+cs[2]*(w-16),y+24,f3(u[2]),{fs:12})+T(8+cs[3]*(w-16),y+24,f3(bt),{fs:12,fill:bt?'var(--ink)':GR})+T(8+cs[4]*(w-16),y+24,u[3]+' × '+f3(bt),{fs:nw?10:11.5})});
  b+=T(8,152,'sum of the values: (1.198, 0)  =  the layer\u2019s output',{fs:12.5,w:700});put(f,w,h,b,'The toy layer as two key-value rules.')}

// 4. loss against hidden width
function width(){const f=el('l3-width-fig');if(!f)return;const w=W(f),h=230,V=D.width,x0=40,y0=14,pw=w-x0-14,ph=h-y0-44,lo=1.78,hi=2.16,X=i=>x0+20+i*(pw-40)/3,Y=v=>y0+(hi-v)/(hi-lo)*ph;let b='';
  [1.8,1.9,2.0,2.1].forEach(v=>b+=L(x0,Y(v),w-8,Y(v),'var(--line)',{d:'2 3'})+T(x0-5,Y(v)+4,v.toFixed(1),{fs:11,a:'end',fill:GR}));
  [['noffn','no feed-forward',AT],['attn18','18 attention layers',AT]].forEach(r=>{const y=Y(V[r[0]]);b+=L(x0,y,w-8,y,r[2],{d:'5 4',sw:1.4})+T(w-10,y-5,r[1]+' '+V[r[0]].toFixed(3),{fs:10.5,a:'end',fill:r[2],halo:1})});
  const m=V.runs.map(rs=>rs.reduce((a,c)=>a+c,0)/rs.length);
  b+='<polyline points="'+m.map((v,i)=>r1(X(i))+','+r1(Y(v))).join(' ')+'" fill="none" stroke="'+FF+'" stroke-width="2"/>';
  V.runs.forEach((rs,i)=>{rs.forEach((v,k)=>b+='<circle cx="'+r1(X(i)+(k-1)*5)+'" cy="'+r1(Y(v))+'" r="3" fill="'+FF+'" opacity=".55"/>');b+=T(X(i),Y(m[i])+18,m[i].toFixed(3),{fs:11,a:'middle',w:600,halo:1});b+=T(X(i),h-22,String(V.h[i]),{fs:11.5,a:'middle'})});
  b+=T(x0+(pw)/2,h-6,'hidden width F (wren\u2019s width D = 256)',{fs:11,a:'middle',fill:GR})+T(4,y0+4,'loss',{fs:11,fill:GR});put(f,w,h,b,'Held-out loss of wren at four hidden widths.')}

// 5. where the learned numbers sit
function share(){const f=el('l3-share');if(!f)return;const w=W(f),h=128,S=D.share,x0=w<470?52:62,bw=w-x0-10;let b='';
  [['robin',S.robin],['guest',S.guest]].forEach((r,j)=>{const y=12+j*50,[ff,at,tot]=r[1],a=ff/tot,c=at/tot;b+=T(4,y+21,r[0]==='guest'?'the guest':'robin',{fs:12,w:600});
    b+=R(x0,y,bw*a,30,FF,{rx:2})+R(x0+bw*a,y,bw*c,30,AT,{rx:0})+R(x0+bw*(a+c),y,bw*(1-a-c),30,GR,{op:.45,rx:2});
    b+=T(x0+6,y+20,'feed-forward '+pc(a,1),{fs:11.5,fill:'#fff',w:600})+(bw*c>60?T(x0+bw*a+4,y+20,pc(c,1),{fs:11,fill:'#fff'}):'')});
  b+=T(x0,h-6,'green: feed-forward; orange: attention; grey: the rest',{fs:10.5,fill:GR});put(f,w,h,b,'Share of learned numbers in feed-forward layers and attention.')}

// 6. the matrices to scale
function mats(){const f=el('l3-mats');if(!f)return;const w=W(f),M=D.mats,s=(w-110)/M.guest[1],h=Math.round(M.guest[0]*s*3+M.robin[0]*s*2+110);let b='',y=16;
  [['robin, plain: up and down',M.robin,[FF,FF]],['the guest, gated: gate, up and down',M.guest,['var(--c5)',FF,FF]]].forEach(r=>{const [D_,F_,n]=r[1];b+=T(4,y,r[0],{fs:11.5,w:600});y+=8;
    for(let k=0;k<n;k++){const last=k===n-1;b+=R(4,y,F_*s,D_*s,r[2][k],{op:last?.85:.6,rx:1})+T(F_*s+10,y+D_*s/2+4,(last?'down ':k===0&&n===3?'gate ':'up ')+(last?F_+' \u2192 '+D_:D_+' \u2192 '+F_),{fs:10.5,fill:GR});y+=D_*s+4}
    y+=22});
  put(f,w,y-10,b,'Feed-forward matrices of robin and the guest drawn to scale.')}

// 7. one of robin's units
function unit(){const f=el('l3-unit');if(!f)return;const w=W(f),U=D.unit,nw=w<520,lw=nw?w:w*.62,h=nw?250:150;let b='';
  b+=T(4,14,'wakes most on',{fs:11,fill:GR,w:600});
  const cx=Math.round(lw*.62);U.keys.forEach((k,j)=>{const y=34+j*28,ctx='\u2026'+k[0].slice(nw?-26:-24).replace(/\n/g,' ');b+=T(cx,y,ctx,{fs:11.5,fill:GR,a:'end'})+T(cx+3,y,k[1].trim(),{fs:12,w:700,fill:FF})+T(cx+3+k[1].trim().length*7.4+6,y,'\u2192 '+k[2].trim(),{fs:11,fill:GR})});
  const x1=nw?4:lw+10,y1=nw?150:14;b+=T(x1,y1,'its value pushes up',{fs:11,fill:GR,w:600});
  U.words.slice(0,8).forEach((t,j)=>{const col=nw?j%4:j%2,row=nw?Math.floor(j/4):Math.floor(j/2),cw=nw?(w-8)/4:(w-x1-6)/2,x=x1+col*cw,y=y1+10+row*28;b+=R(x,y,cw-6,22,FF,{op:.18,rx:11})+T(x+(cw-6)/2,y+15,'"'+t+'"',{fs:11.5,a:'middle'})});
  put(f,w,h,b,'Robin, block 8, unit 392: what wakes it and what it pushes.')}

// 8. readable units by block
function readable(){const f=el('l3-readable');if(!f)return;const w=W(f),h=250,Rd=D.readable;let b='';
  const panel=(arr,y,ph,ttl,mx)=>{const x0=34,bw=(w-x0-6)/arr.length,Y=v=>y+ph-v/mx*ph;b+=T(4,y-6,ttl,{fs:11.5,w:600});
    [0,.25,.5].filter(v=>v<=mx).forEach(v=>b+=T(x0-4,Y(v)+4,pc(v,0),{fs:10,a:'end',fill:GR}));
    arr.forEach((v,i)=>{b+=R(x0+i*bw+1,Y(v),bw-2,Y(0)-Y(v),FF,{op:.8,rx:1});if(arr.length<10||i%4===0||i===arr.length-1)b+=T(x0+i*bw+bw/2,y+ph+12,String(i+1),{fs:10,a:'middle',fill:GR})});
    b+=L(x0,Y(.05),w-4,Y(.05),'var(--ink)',{d:'4 3'})};
  panel(Rd.robin,20,70,'robin, by block',.2);panel(Rd.guest,140,80,'the guest, by block',.5);put(f,w,h,b,'Share of readable units per block.')}

// 9. removals
function remove(){const f=el('l3-remove');if(!f)return;const w=W(f),h=210,Rm=D.remove,ser=[['the fact\u2019s strongest units',0,FF,1],['random units',4,GR,.5]];
  const x0=36,y0=22,ph=h-y0-60,Y=v=>y0+ph-v*ph,gw=(w-x0-6)/3,bw=Math.min(34,(gw-20)/2);let b='';
  [0,.5,1].forEach(v=>b+=L(x0,Y(v),w-4,Y(v),'var(--line)',{d:v?'2 3':null})+T(x0-4,Y(v)+4,pc(v,0),{fs:10.5,a:'end',fill:GR}));
  ['1','10','100'].forEach((k,i)=>{const gx=x0+i*gw+(gw-2*bw-6)/2;ser.forEach((sr,j)=>{const v=Rm[k][sr[1]],x=gx+j*(bw+6);b+=R(x,Y(v),bw,Y(0)-Y(v),sr[2],{op:sr[3],rx:1})+T(x+bw/2,Y(v)-4,pc(v,0),{fs:10,a:'middle',fill:GR,halo:1})});b+=T(x0+i*gw+gw/2,Y(0)+15,k+' removed',{fs:11.5,a:'middle'})});
  ser.forEach((sr,j)=>{const x=4+j*(w/2),y=h-18;b+=R(x,y,10,10,sr[2],{op:sr[3],rx:2})+T(x+14,y+9,sr[0],{fs:10.5})});
  b+=T(x0+4,y0-8,'share still right',{fs:10.5,fill:GR,halo:1});put(f,w,h,b,'Share of facts still answered right after removing units.')}

// 10. the push on " Paris": positive sum, negative sum, net, ten strongest, on one axis
function push(){const f=el('l3-push');if(!f)return;const w=W(f),Pu=D.push,rows=[['positive pushes',Pu[0],FF],['negative pushes',Pu[1],AT],['net',Pu[2],'var(--ink)'],['ten strongest units',Pu[3],U1]];
  const lw=w<470?118:140,x0=lw+(w-lw-10)*(45/90),sc=(w-lw-14)/90,X=v=>x0+v*sc,h=rows.length*30+30;let b=L(X(0),6,X(0),h-22,'var(--mute)');
  rows.forEach((r,i)=>{const y=10+i*30,v=r[1];b+=T(4,y+14,r[0],{fs:11.5})+R(Math.min(X(0),X(v)),y,Math.max(2,Math.abs(v)*sc),18,r[2],{op:.85,rx:2})+T(v>=0?X(v)+4:X(v)-4,y+14,(v>0?'+':'\u2212')+Math.abs(v).toFixed(v<10&&v>-10?2:1),{fs:11,a:v>=0?'start':'end',w:600,halo:1})});
  [-40,-20,0,20,40].forEach(t=>b+=T(X(t),h-8,String(t).replace('-','\u2212'),{fs:10,a:'middle',fill:GR}));
  put(f,w,h,b,'Positive, negative and net pushes on Paris.')}
const ta=el('l3-toy-card')?RD.anim({card:'l3-toy-card',ctl:'l3-toy-ctl',n:7,ms:4600,label:'Step',list:'sx-l3-toy',draw:toy}):null;
function all(){[kinds,rules,width,share,mats,unit,readable,push,remove].forEach(g=>{try{g()}catch(e){console.error(e)}});if(ta)ta.redraw()}
RD.onRender(all,'t-read');RD.onResize(all,'t-read');
})();
