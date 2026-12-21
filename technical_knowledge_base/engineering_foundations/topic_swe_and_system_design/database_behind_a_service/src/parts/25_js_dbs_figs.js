// ---- Lesson 2's Reading figures: the system, the schema, the index before and after, the transaction outcome, the
// lost-update stepper, the pool under load, holding a connection through the model call, and the migration timelines.
// Data: window.DBS (22_js_dbs_data.js, written by src/code/l2_page.py from src/runs/); the world's figures: window.SWWD.
// Every chart is sized from its container and redrawn on resize.
(function(){
if(!window.DBS||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.DBS,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.mono?' font-family="ui-monospace,Menlo,monospace"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+esc(s)+'</text>'};
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const fmt=(v,d)=>v==null?'':(d===undefined?(v>=100?Math.round(v).toLocaleString('en-US'):v>=10?v.toFixed(1):v.toFixed(2)):v.toFixed(d));
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const RECT=(x,y,w,h,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx==null?6:o.rx)+'" fill="'+(o.fill||'var(--card)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+'/>'};
const LINE=(x1,y1,x2,y2,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(o.c||'var(--mute)')+'" stroke-width="'+(o.sw||1.3)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};

// 0. the app with this lesson's wall, and (summary) the block it adds
function sys(){const el=$('dbs-sys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','model'],wall:{at:'db',label:'requests meet here'},notes:{db:'one copy of every row'}})}
reg(sys);
function sumsys(){const el=$('dbs-sumsys');if(!el)return;W.draw(el,'systemDiagram',{blocks:['db','model'],hl:['db'],wall:{at:'db',label:'same row at once'},notes:{db:'transactions, a pool of 10'}})}
reg(sumsys);

// 1. the schema
const TABLES=[
 {k:'users',n:'10,000 rows',cols:[['id','bigserial','pk'],['name','text'],['created_at','timestamptz']]},
 {k:'credits',n:'10,000 rows',cols:[['user_id','bigint','pk fk:users'],['balance','integer, CHECK >= 0']]},
 {k:'idempotency_keys',n:'empty here',cols:[['user_id','bigint','pk fk:users'],['key','text','pk'],['response','jsonb'],['created_at','timestamptz']]},
 {k:'conversations',n:'100,000 rows',cols:[['id','bigserial','pk'],['user_id','bigint','fk:users'],['title','text'],['created_at','timestamptz']]},
 {k:'messages',n:'600,000 rows',cols:[['id','bigserial','pk'],['conversation_id','bigint','fk:conversations'],['role','text, user or assistant'],['content','text'],['tokens','integer'],['created_at','timestamptz']]}];
function schema(){const el=$('dbs-schema');if(!el)return;const w=wid(el),narrow=w<560,rowH=18,headH=34,gap=14,pad=6;
  const colW=narrow?w-2*pad:(w-3*pad)/2;const pos={};let b='',yl=pad,yr=pad;
  const order=narrow?['users','credits','idempotency_keys','conversations','messages']:null;
  const place=t=>{const h=headH+t.cols.length*rowH+8;let x,y;
    if(narrow){x=pad;y=yl;yl+=h+gap}else if(['users','credits','idempotency_keys'].includes(t.k)){x=pad;y=yl;yl+=h+gap}else{x=2*pad+colW;y=yr+(t.k==='conversations'?24:0);yr=y+h+gap}
    pos[t.k]={x,y,w:colW,h};};
  (order?order.map(k=>TABLES.find(t=>t.k===k)):TABLES).forEach(place);
  const H=Math.max(...Object.values(pos).map(p=>p.y+p.h))+pad;
  TABLES.forEach(t=>{const p=pos[t.k];b+=RECT(p.x,p.y,p.w,p.h,{rx:8,fill:'var(--card)'});
    b+=RECT(p.x,p.y,p.w,headH-6,{rx:8,fill:'var(--soft)',stroke:'none'});
    b+=T(p.x+10,p.y+18,t.k,{fs:13,w:700,mono:1})+T(p.x+p.w-8,p.y+18,t.n,{fs:11,a:'end',fill:'var(--mute)'});
    t.cols.forEach((c,i)=>{const y=p.y+headH+i*rowH+10,f=c[2]||'';const pk=/pk/.test(f),fk=(f.match(/fk:(\w+)/)||[])[1];
      if(pk)b+=T(p.x+10,y,'PK',{fs:10.5,w:700,fill:'var(--c2)'});b+=T(p.x+(pk?32:10),y,c[0],{fs:12,mono:1,w:pk?700:400});
      const tx=fk?'\u2192 '+fk:c[1];b+=T(p.x+p.w-8,y,tx,{fs:11,a:'end',fill:fk?'var(--acc)':'var(--mute)',w:fk?600:400});
      })});
  el.innerHTML=SVG(w,H,b,'The app\'s five tables in use, with their keys')}
reg(schema);

// 2. the index: log-scale bars, inside Postgres and at the client, with and without
function idx(){const el=$('dbs-idxfig');if(!el||!D.idx)return;const w=wid(el),narrow=w<520;
  const groups=[['Inside Postgres (EXPLAIN ANALYZE)',D.idx.pg],['The app\u2019s whole read, at the client',D.idx.app]];
  const pad=8,lab=narrow?88:110,x0=pad+lab,x1=w-pad-(narrow?58:66),lo=0.001,hi=100,sx=v=>x0+(x1-x0)*(Math.log10(Math.max(v,lo))-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo));
  const bh=20,H=2*(20+2*(bh+5)+10)+40;let y=6,b='',bars='';
  const yEnd=H-40;[0.001,0.01,0.1,1,10,100].forEach(v=>{b+=LINE(sx(v),6,sx(v),yEnd,{c:'var(--line)'})+T(sx(v),yEnd+14,String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})});
  groups.forEach(gp=>{bars+=T(pad,y+13,gp[0],{fs:12,w:700});y+=20;
    [['with the index',gp[1][0],'var(--good)'],['without',gp[1][1],'var(--bad)']].forEach(r=>{
      bars+=T(x0-6,y+bh/2+4,r[0],{fs:11.5,a:'end',fill:'var(--mute)'});
      bars+=RECT(x0,y,Math.max(2,sx(r[1])-x0),bh,{rx:3,fill:r[2],stroke:'none',op:0.85});
      bars+=T(sx(r[1])+5,y+bh/2+4,fmt(r[1],r[1]<0.1?3:r[1]<10?2:1)+' ms',{fs:11.5,w:600,cls:'halo'});y+=bh+5});y+=10});
  b+=bars+T((x0+x1)/2,H-6,'milliseconds, logarithmic scale',{fs:11,a:'middle',fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Query time with and without the index')}
reg(idx);

// 3. a transaction's outcome: two rows of two statements
function atom(){const el=$('dbs-atomfig');if(!el||!D.atom)return;const w=wid(el),narrow=w<520,pad=8;let y=8,b='';
  const rows=[['Each statement on its own',false,D.atom.tx0],['One transaction',true,D.atom.tx1]];
  const sw=(w-2*pad-12)/3;
  rows.forEach(r=>{b+=T(pad,y+12,r[0],{fs:12.5,w:700});y+=20;
    if(r[1])b+=RECT(pad-2,y-4,w-2*pad+4,52,{rx:8,fill:'none',stroke:'var(--acc)',dash:'5 4'})+T(w-pad-4,y+60,'BEGIN \u2026 ROLLBACK',{fs:10.5,a:'end',fill:'var(--acc)',w:600});
    const cells=[['UPDATE credits','balance \u2212 1',r[1]?'undone':'committed',r[1]?'var(--mute)':'var(--bad)'],['INSERT messages','conversation 999,999','fails: foreign key','var(--bad)'],['Left behind',r[2][0]+' credits taken','of 100 messages',r[1]?'var(--good)':'var(--bad)']];
    cells.forEach((c,i)=>{const x=pad+i*(sw+6);b+=RECT(x,y,sw,44,{rx:7,fill:'var(--card)'});
      b+=T(x+sw/2,y+15,c[0],{fs:narrow?10.5:11.5,a:'middle',w:700,mono:i<2})+T(x+sw/2,y+29,c[1],{fs:10.5,a:'middle',fill:'var(--mute)'})+T(x+sw/2,y+41,c[2],{fs:10.5,a:'middle',fill:c[3],w:700});
      if(i<2)b+='<text x="'+r1(x+sw+3)+'" y="'+r1(y+26)+'" font-size="12" text-anchor="middle" fill="var(--mute)">\u203a</text>'});
    y+=r[1]?72:58});
  el.innerHTML=SVG(w,y,b,'A failed handler with and without a transaction')}
reg(atom);

// 4. the lost update stepper
const LU=[
 {cap:'The setup: one credits row (user 7, balance 1); requests A and B, each with its own connection. Time runs downwards.',rows:[],bal:'1'},
 {cap:'A reads 1, and decides 1 is enough.',rows:[['A','SELECT balance \u2192 1']],bal:'1'},
 {cap:'B reads 1 too: A has not written yet.',rows:[['A','SELECT balance \u2192 1'],['B','SELECT balance \u2192 1']],bal:'1'},
 {cap:'A writes 1 \u2212 1 = 0 and commits.',rows:[['A','SELECT balance \u2192 1'],['B','SELECT balance \u2192 1'],['A','UPDATE SET balance = 0; COMMIT']],bal:'0'},
 {cap:'B writes its own 1 \u2212 1 = 0: two replies for one credit. The update is lost.',rows:[['A','SELECT balance \u2192 1'],['B','SELECT balance \u2192 1'],['A','UPDATE SET balance = 0; COMMIT'],['B','UPDATE SET balance = 0; COMMIT','bad']],bal:'0',bad:1},
 {cap:'Fix 1: the read takes the row lock (FOR UPDATE). B\u2019s read waits.',rows:[['A','SELECT ... FOR UPDATE \u2192 1, locked'],['B','SELECT ... FOR UPDATE: waits','wait']],bal:'1'},
 {cap:'A commits 0 and releases the lock; B reads 0 and answers 402.',rows:[['A','SELECT ... FOR UPDATE \u2192 1, locked'],['B','SELECT ... FOR UPDATE: waits','wait'],['A','UPDATE SET balance = 0; COMMIT'],['B','\u2192 0: not enough, 402','good']],bal:'0'},
 {cap:'Fix 2: one statement each. The second finds the condition false and changes nothing: 402.',rows:[['A','UPDATE ... WHERE balance >= 1 \u2192 0'],['B','UPDATE ... WHERE ... \u2192 no row: 402','good']],bal:'0'},
 {cap:'Fix 3: serializable. B\u2019s write is refused (40001); B retries, reads 0, answers 402.',rows:[['A','SELECT balance \u2192 1'],['B','SELECT balance \u2192 1'],['A','UPDATE SET balance = 0; COMMIT'],['B','UPDATE refused: 40001','bad'],['B','retry: SELECT balance \u2192 0: 402','good']],bal:'0'}];
function luDraw(i){const el=$('dbs-lu');if(!el)return;const s=LU[i],w=wid(el),narrow=w<520,pad=8,rowH=narrow?30:32,colA=pad,colW=(w-2*pad-10)/2;let b='';
  const H=50+5*rowH+40;
  b+=RECT(colA,8,colW,26,{rx:6,fill:'var(--soft)'})+T(colA+colW/2,26,'Request A',{fs:12.5,a:'middle',w:700,fill:'var(--c1)'});
  b+=RECT(colA+colW+10,8,colW,26,{rx:6,fill:'var(--soft)'})+T(colA+colW+10+colW/2,26,'Request B',{fs:12.5,a:'middle',w:700,fill:'var(--c2)'});
  for(let k=0;k<5;k++){const y=44+k*rowH;b+=RECT(pad,y,w-2*pad,rowH-6,{rx:6,fill:'none',stroke:'var(--line)',dash:'3 4',op:0.6})}
  s.rows.forEach((r,k)=>{const y=44+k*rowH,x=r[0]==='A'?colA:colA+colW+10,c=r[2]==='bad'?'var(--bad)':r[2]==='good'?'var(--good)':r[2]==='wait'?'var(--mute)':(r[0]==='A'?'var(--c1)':'var(--c2)');
    const isNew=k===s.rows.length-1;b+=RECT(x,y,colW,rowH-6,{rx:6,fill:'var(--card)',stroke:c,sw:r[2]?2:1.3,dash:r[2]==='wait'?'5 3':null,cls:isNew?'rd-new':null});
    b+=T(x+6,y+(rowH-6)/2+4,r[1],{fs:Math.min(11.5,(colW-12)/(r[1].length*0.61)),mono:1,fill:r[2]==='bad'?'var(--bad)':'var(--ink)',cls:isNew?'rd-new':null})});
  const yb=44+5*rowH+4;b+=T(pad,yb+14,'credits row, user 7: balance = '+s.bal,{fs:13,w:700,fill:s.bad?'var(--bad)':'var(--ink)'});
  el.innerHTML=SVG(w,H,b,'Two requests spending one credit');$('dbs-lu-cap').textContent=s.cap}
let luAnim=null;if($('dbs-lu')){luAnim=RD.anim({card:'dbs-lu-card',ctl:'dbs-lu-ctl',n:LU.length,draw:luDraw,list:'sx-dbs-lu',label:'Lost update step',ms:4200});RD.onResize(()=>luAnim.redraw())}

// 5. the pool under load
function pool(){const el=$('dbs-poolfig');if(!el||!D.pool)return;const P=D.pool;
  W.draw(el,'latencyLoad',{series:[{name:'p50, no limit',c:'var(--c1)',points:P.p50},{name:'p99, no limit',c:'var(--bad)',points:P.p99},{name:'p99, 100 ms limit on the wait (answered reads)',c:'var(--good)',points:P.p99lim,dash:'6 4'}],
    xRange:[0.45,1.15],yLog:true,xLabel:'load: share of the pool\u2019s capacity',yLabel:'latency, ms (log)',vline:{x:1,label:'capacity'}})}
reg(pool);
function hold(){const el=$('dbs-holdfig');if(!el||!D.hold)return;const w=wid(el),narrow=w<520,H=narrow?230:260,m={l:narrow?36:44,r:10,t:12,b:52},pw=w-m.l-m.r,ph=H-m.t-m.b;
  const all=D.hold.h0.concat(D.hold.h1),ymax=Math.ceil(Math.max(...all.map(p=>p[1]))/5000)*5,xmax=20,sx=v=>m.l+pw*v/xmax,sy=v=>m.t+ph*(1-v/ymax);let b='';
  for(let v=0;v<=ymax;v+=ymax>20?10:5){b+=LINE(m.l,sy(v),m.l+pw,sy(v),{c:'var(--line)'})+T(m.l-5,sy(v)+4,String(v),{fs:10.5,a:'end',fill:'var(--mute)'})}
  for(let v=0;v<=20;v+=5){b+=T(sx(v),m.t+ph+15,String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})}
  b+=T(m.l+pw/2,m.t+ph+30,'sent at, s into the run',{fs:11,a:'middle',fill:'var(--mute)'})+T(11,m.t+ph/2,'time to answer, s',{fs:11,a:'middle',fill:'var(--mute)',rot:-90});
  D.hold.h1.forEach(p=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]/1000))+'" r="2.6" fill="var(--bad)" opacity="0.75"/>'});
  D.hold.h0.forEach(p=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]/1000))+'" r="2.6" fill="var(--good)" opacity="0.85"/>'});
  const ly=H-8;b+='<circle cx="'+(m.l+6)+'" cy="'+(ly-4)+'" r="4" fill="var(--good)"/>'+T(m.l+14,ly,'borrow twice',{fs:11,fill:'var(--mute)'});
  b+='<circle cx="'+(m.l+(narrow?110:130))+'" cy="'+(ly-4)+'" r="4" fill="var(--bad)"/>'+T(m.l+(narrow?118:138),ly,'hold through the model call',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Messages over time, holding or not holding a connection')}
reg(hold);

// 6. migrations: slowest read and write per 100 ms
const MV=['add_nullable','add_const','add_volatile','index','index_conc','queue','queue_timeout'];
const MLAB={add_nullable:'add column',add_const:'constant default',add_volatile:'computed default',index:'CREATE INDEX',index_conc:'CONCURRENTLY',queue:'behind a long transaction',queue_timeout:'+ lock_timeout'};
let mSel='queue';const msS=v=>v>=1000?(v/1000).toFixed(1)+' s':fmt(v)+' ms';
function migModes(){const box=$('dbs-mig-modes');if(!box||!D.mig)return;box.innerHTML=MV.map(v=>'<button type="button" data-v="'+v+'"'+(v===mSel?' class="on" aria-pressed="true"':' aria-pressed="false"')+'>'+esc(MLAB[v])+'</button>').join('');
  box.querySelectorAll('button').forEach(bt=>bt.onclick=()=>{mSel=bt.dataset.v;migModes();mig()})}
function mig(){const el=$('dbs-migfig');if(!el||!D.mig)return;const x=D.mig[mSel],w=wid(el),narrow=w<520,H=narrow?262:280,m={l:narrow?40:48,r:10,t:16,b:narrow?76:58},pw=w-m.l-m.r,ph=H-m.t-m.b;
  const ymax=Math.max(50,...MV.map(v=>Math.max(...D.mig[v].r,...D.mig[v].w))),lo=0.3,sx=t=>m.l+pw*t/16,sy=v=>m.t+ph*(1-(Math.log10(Math.max(v,lo))-Math.log10(lo))/(Math.log10(ymax*1.2)-Math.log10(lo)));let b='';
  [1,10,100,1000,10000].filter(v=>v<=ymax*1.2).forEach(v=>{b+=LINE(m.l,sy(v),m.l+pw,sy(v),{c:'var(--line)'})+T(m.l-5,sy(v)+4,v>=1000?(v/1000)+' s':v+' ms',{fs:10.5,a:'end',fill:'var(--mute)'})});
  for(let t=0;t<=16;t+=4)b+=T(sx(t),m.t+ph+15,String(t),{fs:10.5,a:'middle',fill:'var(--mute)'});
  b+=T(m.l+pw/2,m.t+ph+30,'seconds into the run',{fs:11,a:'middle',fill:'var(--mute)'});
  x.events.forEach(e=>{if(e[0]==='long_tx_begin'||e[0]==='long_tx_commit'){b+=LINE(sx(e[1]),m.t,sx(e[1]),m.t+ph,{c:'var(--c4)',dash:'4 3'})+(e[0]==='long_tx_begin'?T(sx(e[1])-3,m.t+9,'long tx opens',{fs:10.5,a:'end',fill:'var(--c4)',w:600,cls:'halo'}):T(sx(e[1])+3,m.t+9,'long tx ends',{fs:10.5,fill:'var(--c4)',w:600,cls:'halo'}))}
    else{const a=sx(e[1]),z=Math.max(sx(e[2]),a+2);b+=RECT(a,m.t+ph-8,z-a,8,{rx:2,fill:e[0]==='ddl_done'?'var(--acc)':'var(--bad)',stroke:'none',op:0.7})}});
  const path=(arr,c)=>{let d='';arr.forEach((v,i)=>{if(v<=0)return;d+=(d?'L':'M')+r1(sx(i/10+0.05))+','+r1(sy(v))});return '<path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="1.6"/>'};
  b+=path(x.w,'var(--c2)')+path(x.r,'var(--c1)');
  const ly=m.t+ph+50,lx=narrow?8:m.l;b+=RECT(lx,ly-9,14,3,{rx:1,fill:'var(--c1)',stroke:'none'})+T(lx+18,ly-4,'slowest read',{fs:11,fill:'var(--mute)'});
  b+=RECT(lx+110,ly-9,14,3,{rx:1,fill:'var(--c2)',stroke:'none'})+T(lx+128,ly-4,'slowest write',{fs:11,fill:'var(--mute)'});
  const l2x=narrow?lx:lx+230,l2y=narrow?ly+18:ly;b+=RECT(l2x,l2y-11,14,8,{rx:2,fill:'var(--acc)',stroke:'none',op:0.7})+T(l2x+18,l2y-4,'the change runs',{fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H,b,'Slowest read and write per tenth of a second during a schema change');
  $('dbs-migcap').textContent='Setup: messages enlarged to '+D.migRows+' rows; the app\u2019s reads at 200 a second and direct writes at 50 a second, random moments; the change starts 5 s in. Shown: '+x.name+' ('+x.what+'), repeat '+x.rep+' of 3, the one with the median change time: the change took '+x.took+'; slowest read '+msS(x.rmax)+', slowest write '+msS(x.wmax)+' (the table on the left gives the medians). Bars on the axis: the change running'+(mSel==='queue_timeout'?' (red: attempts that gave up)':'')+'; the y axis is logarithmic.'}
reg(()=>{migModes();mig()});

window.DBSF={T,SVG,RECT,LINE,fmt,r1,esc,reg,wid};
})();
