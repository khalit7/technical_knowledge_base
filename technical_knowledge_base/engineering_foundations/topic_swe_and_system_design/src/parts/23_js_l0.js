// ---- Lesson 0 (Reading tab): the figures. Data: window.L0D (22_js_l0_data.js, from src/lesson0/l0_numbers.py); the course's
// shared figures are drawn by window.SWWD (world/world_draw.js): systemDiagram and requestTimeline. The sequence diagram of
// section 3 is drawn here.
(function(){
const D=window.L0D,H=window.SWWD;if(!D||!H)return;
const el=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+esc(s)+'</text>'};
const fresh=f=>{const s=f.querySelector('svg');if(s)s.classList.add('rd-new')};
const redraws=[];const onR=f=>{redraws.push(f)};
RD.onResize(()=>redraws.forEach(f=>{try{f()}catch(e){}}));

// 1. the app as it runs in this lesson (static)
function sys(){const f=el('l0-sysf');if(!f)return;H.draw(f,'systemDiagram',{width:W(f),blocks:['db','model'],
  notes:{client:'browser or script',app:'FastAPI on uvicorn, 1 core',db:'the database, 2 cores',model:'the model stub, 1 core'},
  label:'The client calls the app; the app calls Postgres and the model stub'})}
sys();onR(sys);RD.onRender(sys);

// 2. the network path: round trips on a new and a reused connection
const rtt=D.rtt,ft=D.first_token,half=rtt/2;
const NET=[
  {rows:[[],[]],marks:[]},
  {rows:[[],[]],marks:[{at:0,label:'DNS: answered from a cache, 0 ms'}]},
  {rows:[[{ms:rtt,label:'TCP',c:0}],[]],marks:[]},
  {rows:[[{ms:rtt,label:'TCP',c:0},{ms:rtt,label:'TLS',c:1}],[]],marks:[{at:2*rtt,label:'the request leaves at '+H.fmt(2*rtt,0)+' ms'}]},
  {rows:[[{ms:rtt,label:'TCP',c:0},{ms:rtt,label:'TLS',c:1},{ms:half,label:'request',c:2},{ms:ft,label:'the app',c:3},{ms:half,label:'reply',c:2}],[]],marks:[]},
  {rows:[[{ms:rtt,label:'TCP',c:0},{ms:rtt,label:'TLS',c:1},{ms:half,label:'request',c:2},{ms:ft,label:'the app',c:3},{ms:half,label:'reply',c:2}],
         [{ms:half,label:'request',c:2},{ms:ft,label:'the app',c:3},{ms:half,label:'reply',c:2}]],marks:[]}];
const netA=RD.anim({card:'l0-netc',ctl:'l0-netk',n:NET.length,ms:4200,label:'Step',list:'sx-l0-net',draw(i){const f=el('l0-netf');const s=NET[i];
  H.draw(f,'requestTimeline',{width:W(f),max:300,unit:'ms',marks:s.marks,
    rows:[{label:'new connection',segs:s.rows[0]},{label:'reused connection',segs:s.rows[1]}].filter((r,k)=>k===0||i>=5),
    label:'Milliseconds to the first piece of the reply: new connection '+H.fmt(D.far_new_first,0)+' ms, reused '+H.fmt(D.far_reused_first,0)+' ms'});fresh(f)}});
onR(()=>netA.redraw());

// 3. the send path as a sequence diagram (not to scale)
const LANES=['Client','The app','Postgres','Model stub'];
// [from, to, label, step]
const MSG=[[0,1,'POST /v1/conversations/42/messages',1],[1,1,'check the access token',1],
  [1,2,'BEGIN; SELECT owner of 42',2],[2,1,'user 5',2],
  [1,2,'UPDATE credits ... balance >= 1',3],[2,1,'1 row: spent',3],
  [1,2,'INSERT message; SELECT last 10',4],[1,2,'COMMIT',4],[2,1,'committed',4],
  [1,3,'the last 10 messages',5],[3,1,'first token',5],
  [1,0,'token, token, token ...',6],[3,1,'255 more tokens',6],
  [1,2,'INSERT reply; COMMIT',7],[1,0,'event: done',7]];
function seq(i){const f=el('l0-dbf');if(!f)return;const w=W(f),narrow=w<520,pad=8,top=36,row=narrow?27:25,fs=narrow?10.5:11.5;
  const xs=LANES.map((_,k)=>pad+(narrow?34:50)+k*((w-2*pad-(narrow?68:100))/3));
  let b='<defs><marker id="l0sqa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--mute)"/></marker><marker id="l0sqb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--acc)"/></marker></defs>';
  const H2=top+MSG.length*row+14;
  LANES.forEach((n,k)=>{b+=T(xs[k],14,narrow&&n==='Model stub'?'Model':n,{fs:narrow?11:12.5,a:'middle',w:700});b+='<line x1="'+r1(xs[k])+'" x2="'+r1(xs[k])+'" y1="22" y2="'+r1(H2)+'" stroke="var(--line)" stroke-width="2"/>'});
  const yOf=j=>top+j*row+row/2;
  // transaction bands
  const band=(j0,j1,dash,lab)=>{const y0=yOf(j0)-row+5,y1=yOf(j1)+row/2-3,x0=xs[1]-6,x1=xs[2]+6;
    b+='<rect x="'+r1(x0)+'" y="'+r1(y0)+'" width="'+r1(x1-x0)+'" height="'+r1(y1-y0)+'" rx="6" fill="none" stroke="var(--c2)" stroke-width="1.4"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
    const ls=lab.split(' ');b+=T(x1+5,(y0+y1)/2-2,ls[0],{fs:10,fill:'var(--c2)',w:600,cls:'halo'})+T(x1+5,(y0+y1)/2+10,ls.slice(1).join(' '),{fs:10,fill:'var(--c2)',w:600,cls:'halo'})};
  if(i>=2)band(2,i>=4?8:(i>=3?5:3),true,i>=4?'transaction 1':'transaction 1, open');
  if(i>=7)band(13,13,false,'transaction 2');
  MSG.forEach((m,j)=>{if(m[3]>i)return;const on=m[3]===i,y=yOf(j),c=on?'var(--acc)':'var(--mute)';
    if(m[0]===m[1]){const x=xs[m[0]];b+='<circle cx="'+r1(x)+'" cy="'+r1(y)+'" r="4" fill="'+c+'"/>'+T(x+8,y+4,m[2],{fs,fill:on?'var(--ink)':'var(--mute)',w:on?600:400,cls:'halo'});return}
    const x1=xs[m[0]],x2=xs[m[1]],d=x2>x1?1:-1;
    b+='<line x1="'+r1(x1+d*3)+'" y1="'+r1(y)+'" x2="'+r1(x2-d*4)+'" y2="'+r1(y)+'" stroke="'+c+'" stroke-width="'+(on?2:1.3)+'" marker-end="url(#'+(on?'l0sqb':'l0sqa')+')"/>';
    const lab=m[2],lw=lab.length*fs*0.56,mid=(x1+x2)/2;let tx=Math.max(pad+lw/2,Math.min(w-pad-lw/2,mid));
    b+=T(tx,y-4,lab,{fs,a:'middle',fill:on?'var(--ink)':'var(--mute)',w:on?600:400,cls:'halo'})});
  f.innerHTML='<svg class="swwd" viewBox="0 0 '+w+' '+r1(H2+6)+'" width="'+w+'" height="'+r1(H2+6)+'" role="img" aria-label="The send path in order: the request, transaction 1 (owner, spend, store, history, commit), the model call, the stream, transaction 2" style="display:block;max-width:100%;margin:0 auto">'+b+'</svg>';fresh(f)}
const dbA=RD.anim({card:'l0-dbc',ctl:'l0-dbk',n:8,ms:4200,label:'Step',list:'sx-l0-db',draw:seq});
onR(()=>dbA.redraw());

// 4. one read, split (static)
function lat(){const f=el('l0-latf');if(!f)return;H.draw(f,'requestTimeline',{width:W(f),max:0.5,unit:'ms',
  rows:[{label:'one read, at the client',segs:[{ms:D.split_net_p50_ms,label:'network and framework',c:0},{ms:D.split_app_p50_ms,label:'app code',c:3},{ms:D.split_db_p50_ms,label:'database',c:1}]},
        {label:'Postgres alone',segs:[{ms:D.pg_alone_p50_ms,label:'the query',c:1}]}],
  label:'One read: network and framework 0.331 ms, app code 0.017 ms, database 0.092 ms; Postgres alone 0.043 ms'})}
lat();onR(lat);RD.onRender(lat);

// 5. one streamed message
const bm=D.before_model,tt=D.ttft_stub,toks=D.stub_tokens_part,after=D.send_total-bm-D.stub_schedule;
const ST=[
  {max:45,rows:[{label:'the stub',segs:[]},{label:'at the client',segs:[]}]},
  {max:45,rows:[{label:'the stub',start:bm,segs:[{ms:tt,label:'wait before token 1',c:1}]},{label:'at the client',segs:[{ms:bm,label:'the app and hops',wait:true},{ms:tt,label:'the stub\u2019s wait',c:1}]}],marks:[{at:D.first_token,label:'first token, '+H.fmt(D.first_token,1)+' ms'}]},
  {max:2600,rows:[{label:'the stub',start:bm,segs:[{ms:tt,label:'wait',c:1},{ms:toks,label:'255 tokens, 9.73 ms each',c:4}]},{label:'at the client',segs:[]}]},
  {max:45,rows:[{label:'the stub',start:bm,segs:[{ms:tt,label:'wait before token 1',c:1}]},{label:'at the client',segs:[{ms:bm,label:'the app and hops',wait:true},{ms:tt,label:'the stub\u2019s wait',c:1}]}],marks:[{at:bm,label:'stub bar drawn from 6.1 ms'}]},
  {max:2600,rows:[{label:'the stub',start:bm,segs:[{ms:tt,label:'wait',c:1},{ms:toks,label:'255 tokens, 9.73 ms each',c:4}]},{label:'at the client',segs:[{ms:bm,label:'the app before',wait:true},{ms:tt,label:'wait',c:1},{ms:toks,label:'255 tokens',c:4},{ms:after,label:'the app after',wait:true}]}],marks:[{at:D.send_total,label:'reply complete, '+H.fmt(D.send_total,1)+' ms'}]}];
ST.splice(2,2);   // the schedule-only and bar-start frames: their text moved to the aside (review round 4)
const stA=RD.anim({card:'l0-stc',ctl:'l0-stk',n:ST.length,ms:4600,label:'Step',list:'sx-l0-st',draw(i){const f=el('l0-stf');const s=ST[i];
  H.draw(f,'requestTimeline',{width:W(f),max:s.max,unit:'ms from pressing Send',totals:false,rows:s.rows,marks:s.marks||[],
    label:'One streamed message: first token '+H.fmt(D.first_token,1)+' ms, reply complete at '+H.fmt(D.send_total,1)+' ms'});fresh(f)}});
onR(()=>stA.redraw());

// 6. throughput: 8 and 64 users on one copy of the app
function thr(){const f=el('l0-thrf');if(!f||!D.cpu_app_8)return;const work=D.cpu_app_8;
  H.draw(f,'requestTimeline',{width:W(f),max:20,unit:'ms per read',
    rows:[{label:'8 users',segs:[{ms:work,label:'app CPU',c:3},{ms:Math.max(0,D.little8-work),label:'waiting and the rest',wait:true}]},
          {label:'64 users',segs:[{ms:work,label:'app CPU',c:3},{ms:Math.max(0,D.little64-work),label:'waiting and the rest',wait:true}]}],
    label:'One read with 8 users: '+H.fmt(D.little8,1)+' ms; with 64 users: '+H.fmt(D.little64,1)+' ms; the app\u2019s CPU work per read is the same'})}
thr();onR(thr);RD.onRender(thr);

// 7. the walls, one per step (the course's growing diagram)
const WL=[
  {blocks:['db','model']},
  {blocks:['db','model'],apps:3,hl:'app',wall:{at:'app',label:'one copy is full'},notes:{apps:'3 copies behind a load balancer'}},
  {blocks:['db','model'],apps:3,wall:{at:'db',label:'one row, many writers'},notes:{apps:'3 copies behind a load balancer',db:'transactions, a pool'}},
  {blocks:['db','model'],apps:3,wall:{at:'app',label:'slow before full'},notes:{apps:'headroom kept: lessons 5, 6'}},
  {blocks:['db','cache','model'],apps:3,hl:'cache',wall:{at:'db',label:'the same reads again'}},
  {blocks:['db','cache','queue','model'],apps:3,hl:'queue',wall:{at:'model',label:'slower than a user waits'}},
  {blocks:['db','cache','queue','stream','model'],apps:3,hl:'stream',wall:{at:'stream',label:'who saw what'}},
  {blocks:['db','replica','cache','queue','stream','model'],apps:3,hl:'replica',wall:{at:'db',label:'one machine'}},
  {blocks:['db','replica','cache','queue','stream','coord','model'],apps:3,hl:'coord',wall:{at:'coord',label:'one leader'}},
  {blocks:['db','replica','cache','queue','stream','coord','model'],apps:3,wall:{at:'db',label:'a slow dependency'},notes:{apps:'timeouts, budgets, breakers'}},
  {blocks:['db','replica','cache','queue','stream','coord','model','obs'],apps:3,hl:'obs',wall:{at:'obs',label:'nobody can see'}},
  {blocks:['db','replica','cache','queue','stream','coord','model','obs'],apps:3}];
const wallA=RD.anim({card:'l0-wallc',ctl:'l0-wallk',n:WL.length,ms:4600,label:'Wall',list:'sx-l0-walls',draw(i){const f=el('l0-wallf');const s=WL[i];
  const notes=Object.assign({model:'the model stub'},s.notes||{});if(!notes.apps&&s.apps>1)notes.apps=s.apps+' copies behind a load balancer';
  H.draw(f,'systemDiagram',{width:W(f),blocks:s.blocks,apps:s.apps||1,hl:s.hl||[],wall:s.wall||null,notes,
    title:i===0?'Lesson 0: the app as measured':i===WL.length-1?'Every box answers one wall':'Wall '+i+' of 10'});fresh(f)}});
onR(()=>wallA.redraw());
})();
