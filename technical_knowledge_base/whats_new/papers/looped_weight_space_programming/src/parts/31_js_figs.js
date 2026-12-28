// ---- The paper tab's figures. Fig. 1 (the loop on a small maze, RD.anim, from window.LWTRACE: the released weights' real states),
// Fig. 2 (one cell's 35 numbers, live from window.LWM), Fig. 3 (one head's scores, live), Fig. 4 (snapping, slider), Figs. 5 to 10
// (charts from window.PAPER.tables, the transcribed tables). Numbers typed here are only those the paper prints in its text or
// figures and not in a table: they carry a comment saying where.
(function(){
if(!window.PAPER||!window.RD)return;
const TB={};PAPER.tables.forEach(t=>TB[t.id]=t);
const S=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+(l||'')+'" style="max-width:100%;height:auto;display:block">'+b+'</svg>';
const tx=(x,y,t,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' fill="'+(o.c||'var(--ink)')+'"'+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'>'+t+'</text>'};
const rc=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="'+(o.r==null?3:o.r)+'" fill="'+f+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.da?' stroke-dasharray="'+o.da+'"':'')+'/>'};
const ln=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.sw||1.2)+'"'+(o.da?' stroke-dasharray="'+o.da+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
const W=el=>{const w=el&&el.clientWidth;return w&&w>60?Math.floor(w):Math.max(280,Math.min(640,(document.documentElement.clientWidth||900)-60))};
function fit2(id,f){const el=document.getElementById(id);if(!el)return;let lw=-1;const go=()=>{const w=el.clientWidth;if(w>0&&w!==lw){lw=w;f()}};
  if('ResizeObserver' in window)new ResizeObserver(()=>requestAnimationFrame(go)).observe(el);RD.onRender(()=>{lw=-1;go()});go()}
const num=s=>{const m=String(s).replace(/,/g,'').match(/-?\d+(\.\d+)?/);return m?+m[0]:null};
const RES=['color-mix(in srgb,var(--c1) 20%,var(--bg))','color-mix(in srgb,var(--c1) 40%,var(--bg))','color-mix(in srgb,var(--c1) 60%,var(--bg))'];
const BLUE_S='#2a78d6';

// ---------- Fig. 1: the loop on the small maze (real states from LWTRACE) ----------
const TRc=window.LWTRACE;
// the seven moments of the step list: loop numbers into TRc.states (the last state is loop 15, after which nothing changes)
const MOM=[0,1,4,7,9,14,15];
const CAP=['Before loop 1: G is the only visited cell (residue 0); S is the only path cell.','Loop 1: G\'s open neighbours are visited, residue 1.','Loop 4: 17 cells visited; visited cells point one step closer to G.','Loop 7 = D: the wave reaches S.','Loop 9: S points (from loop 8) and the first path cell joins.','Loop 14 = 2D: the readout shows the whole shortest path.','Loop 15: G joins the path; from loop 16 no number changes.'];
function drawMaze(host,grid,st,o){o=o||{};const H=grid.length,Wd=grid[0].length,w=W(host);const cs=Math.min(o.max||56,Math.floor((w-4)/Wd)),gw=cs*Wd,gh=cs*H,x0=Math.floor((w-gw)/2);let s='';
  for(let r=0;r<H;r++)for(let c=0;c<Wd;c++){const i=r*Wd+c,ch=grid[r][c],x=x0+c*cs,y=2+r*cs,f=st?st[i]:null;
    let fill='var(--soft)';if(ch==='#')fill='var(--mute)';else if(f){const k=f.slice(0,3).indexOf(1);if(k>=0)fill=RES[k]}
    const onPath=f&&f[7]&&ch!=='S'&&ch!=='G';if(onPath)fill='var(--c2)';
    s+=rc(x+1,y+1,cs-2,cs-2,fill,{r:3,cls:o.newSet&&o.newSet.has(i)?'rd-new':''});
    if(f&&ch!=='#'){const k=f.slice(0,3).indexOf(1);if(k>=0&&cs>=26)s+=tx(x+5,y+14,k,{fs:11,c:onPath?'#fff':'var(--ink)'});
      const pd=f.slice(3,7).indexOf(1);if(pd>=0&&cs>=18){const cx=x+cs/2,cy=y+cs/2,L=cs*0.3,d=[[0,1],[-1,0],[1,0],[0,-1]][pd];
        s+='<line x1="'+(cx-d[0]*L*0.4).toFixed(1)+'" y1="'+(cy-d[1]*L*0.4).toFixed(1)+'" x2="'+(cx+d[0]*L).toFixed(1)+'" y2="'+(cy+d[1]*L).toFixed(1)+'" stroke="'+(onPath?'#fff':'var(--ink)')+'" stroke-width="1.6" marker-end="url(#lwAh)"/>'}}
    if(ch==='S'||ch==='G')s+='<circle cx="'+(x+cs/2)+'" cy="'+(y+cs/2)+'" r="'+(cs*0.28).toFixed(1)+'" fill="'+(ch==='S'?BLUE_S:'var(--c3)')+'"'+(f&&f[7]?' stroke="var(--c2)" stroke-width="3"':'')+'/>'+(cs>=26?tx(x+cs/2,y+cs/2+4,ch,{fs:11,a:'middle',c:'#fff',w:600}):'')}
  const defs='<defs><marker id="lwAh" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--mute)"/></marker></defs>';
  return S(w,gh+4,defs+s,o.label||'maze')}
if(TRc&&document.getElementById('lwWave')){
  let prev=-1;
  const draw=i=>{const t=MOM[i],st=TRc.states[t];const ns=new Set();if(prev>=0&&i===prev+1){const p=TRc.states[MOM[prev]];st.forEach((f,j)=>{if(f.join()!==p[j].join())ns.add(j)})}prev=i;
    const vis=st.filter(f=>f.slice(0,3).some(x=>x)).length,path=st.filter(f=>f[7]).length;
    document.getElementById('lwWaveSvg').innerHTML=drawMaze(document.getElementById('lwWaveSvg'),TRc.grid,st,{newSet:ns,label:'Fig. 1, loop '+t});
    document.getElementById('lwWaveCap').innerHTML=CAP[i]+' <span class="mute">('+vis+' visited, '+path+' path flags on)</span>'};
  const an=RD.anim({card:'lwWave',ctl:'lwWaveCtl',n:MOM.length,list:'sx-wave',label:'Moment',ms:4600,draw});
  fit2('lwWaveSvg',()=>an.redraw());
}

// ---------- Fig. 2: the start cell's 35 numbers after loop 9 (live) ----------
if(window.LWM&&TRc&&document.getElementById('lwHs')){
  const run=LWM.create(TRc.grid);for(let t=0;t<9;t++)LWM.step(run);
  const Wd=TRc.grid[0].length,si=3*Wd+1,h=run.h.slice(si*35,si*35+35),buf=run.buf.slice(si*20,si*20+20);
  const f=v=>{const r=Math.round(v*1e6)/1e6;return Object.is(r,-0)?'0':String(r)};
  const G=[['Cell description (embedding, fixed)',['1','r','c','r²+c²','wall','start','goal'],[...h.slice(0,7)]],
    ['Search state (rewritten every loop)',['m0','m1','m2','↓','←','→','↑','path'],[...h.slice(7,15)]],
    ['Buffer: what each head copied this loop (cleared by the MLP)',['↓m0','↓m1','↓m2','↓path','↓ptr','←m0','←m1','←m2','←path','←ptr','→m0','→m1','→m2','→path','→ptr','↑m0','↑m1','↑m2','↑path','↑ptr'],[...buf]]];
  let s='<div class="lw-hs">';G.forEach(([t,ls,vs],g)=>{s+='<div class="g"><div class="gt">'+t+'</div><div class="cells">';ls.forEach((l,j)=>{const v=vs[j];s+='<div class="c'+(Math.abs(v)>1e-9?(g===1?' on':' nz'):'')+'"><b>'+l+'</b>'+f(v)+'</div>'});s+='</div></div>'});
  document.getElementById('lwHsBox').innerHTML=s+'</div>';
  const after=run.h.slice(si*35+15,si*35+35).every(x=>x===0);
  const DN=['below','to the left','to the right','above'];const desc=[0,1,2,3].map(k=>{const b=buf.slice(5*k,5*k+5),r=[0,1,2].find(j=>Math.abs(b[j]-1)<1e-9);return 'the cell '+DN[k]+(r==null?' is not visited (a wall or not reached: all 0)':' has residue '+r+(b[3]>0.5?' and its path flag on':''))});
  const dist=LWM.bfs(TRc.grid).D;
  document.getElementById('lwHsCap').innerHTML='S sits at row 3, column 1, so r² + c² = 10. Its distance to G is '+dist+', and '+dist+' mod 3 = '+(dist%3)+': flag m'+(dist%3)+' is on. Its pointer is on <b>'+['↓','←','→','↑'][[0,1,2,3].find(k=>h[10+k]>0.5)]+'</b>, toward the neighbour one step closer to G, and its path flag is on (it starts the path). In the buffer, '+desc.join('; ')+'. After the loop, the 20 buffer numbers are '+(after?'all exactly 0':'not all 0')+'.'
  window.LW_FIG2={h:[...h],buf:[...buf]}}

// ---------- Fig. 3: one head's scores over the 5 x 5 window (live) ----------
if(window.LWM&&TRc&&document.getElementById('lwLook')){
  const grid=TRc.grid,Hh=grid.length,Wd=grid[0].length,R0=2,C0=3,run=LWM.create(grid),Wt=LWM.base;
  const q=(i,k)=>{const o=new Float64Array(8);for(let t=0;t<Wt.q.length;t+=3){const j=Wt.q[t+1];if(j>=8*k&&j<8*k+8)o[j-8*k]+=run.h[i*35+Wt.q[t]]*Wt.q[t+2]}return o};
  const kk=(i,k)=>{const o=new Float64Array(8);for(let t=0;t<Wt.k.length;t+=3){const j=Wt.k[t+1];if(j>=8*k&&j<8*k+8)o[j-8*k]+=run.h[i*35+Wt.k[t]]*Wt.k[t+2]}return o};
  let head=0;const NAMES=['down','left','right','up'],OFF=[[1,0],[0,-1],[0,1],[-1,0]];
  function draw(){const host=document.getElementById('lwLookSvg'),w=W(host),cs=Math.min(64,Math.floor((w-8)/5)),x0=Math.floor((w-5*cs)/2);
    const ci=R0*Wd+C0,qv=q(ci,head);const sc=[];let mx=-Infinity;
    for(let r=0;r<Hh;r++)for(let c=0;c<Wd;c++){const kv=kk(r*Wd+c,head);let s=0;for(let d=0;d<8;d++)s+=qv[d]*kv[d];s/=Math.sqrt(8);sc.push(s);if(s>mx)mx=s}
    let tot=0;sc.forEach(v=>{tot+=Math.exp(v-mx)});const tr=R0+OFF[head][0],tc=C0+OFF[head][1];
    let s='';for(let dr=-2;dr<=2;dr++)for(let dc=-2;dc<=2;dc++){const r=R0+dr,c=C0+dc,x=x0+(dc+2)*cs,y=2+(dr+2)*cs;if(r<0||r>=Hh||c<0||c>=Wd){s+=rc(x+1,y+1,cs-2,cs-2,'none',{st:'var(--line)',da:'3 3'});continue}
      const v=Math.round(sc[r*Wd+c]-mx),isT=r===tr&&c===tc;
      s+=rc(x+1,y+1,cs-2,cs-2,isT?'var(--c2)':grid[r][c]==='#'?'color-mix(in srgb,var(--mute) 55%,var(--bg))':'var(--soft)',{r:4,st:dr===0&&dc===0?'var(--ink)':null,sw:2.5});
      s+=tx(x+cs/2,y+cs/2+4,(v===0?'0':'−'+Math.abs(v)),{fs:12,a:'middle',w:isT?700:400,c:isT?'#fff':'var(--ink)'})}
    host.innerHTML=S(w,5*cs+4,s,'Fig. 3, head '+NAMES[head]);
    const wt=1/tot;document.getElementById('lwLookCap').innerHTML='Head <b>'+NAMES[head]+'</b>: target row '+tr+', column '+tc+' scores 0; its softmax weight computes to '+(wt===1?'exactly 1 in float64':wt.toFixed(12))+' (the rest, below 2 × 10⁻⁴², cannot be added to 1). Scores fall as −100 × squared distance from the target.'}
  document.querySelectorAll('#lwLookH button').forEach(b=>b.addEventListener('click',()=>{head=+b.dataset.m;document.querySelectorAll('#lwLookH button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});draw()}));
  fit2('lwLookSvg',draw)}

// ---------- Fig. 4: snapping ----------
if(document.getElementById('lwSnap')){
  const tau=z=>Math.max(0,z)-Math.max(0,z-1);const E=document.getElementById('lwSnapE');
  function draw(){const e=+E.value,host=document.getElementById('lwSnapSvg'),w=W(host),h=Math.min(250,Math.max(200,w*0.5)),pl=34,pr=10,pt=12,pb=30;
    const X=z=>pl+(w-pl-pr)*(z+1.5)/4,Y=v=>pt+(h-pt-pb)*(1.15-v)/1.4;let s='';
    s+=rc(X(0),Y(1.15),X(1)-X(0),Y(-0.25)-Y(1.15),'color-mix(in srgb,var(--bad) 14%,transparent)',{r:0});
    [-1,0,1,2].forEach(z=>{s+=ln(X(z),Y(-0.25),X(z),Y(1.15),'var(--line)')+tx(X(z),h-pb+16,z,{fs:11,a:'middle',c:'var(--mute)'})});
    [0,1].forEach(v=>{s+=ln(pl,Y(v),w-pr,Y(v),'var(--line)')+tx(pl-6,Y(v)+4,v,{fs:11,a:'end',c:'var(--mute)'})});
    s+=tx((pl+w-pr)/2,h-3,'z (input of the pair)',{fs:11,a:'middle',c:'var(--mute)'});
    const pts=[];for(let z=-1.5;z<=2.5001;z+=0.05)pts.push(X(z).toFixed(1)+','+Y(tau(z)).toFixed(1));s+='<polyline points="'+pts.join(' ')+'" fill="none" stroke="var(--ink)" stroke-width="2.2"/>';
    s+=tx(X(0.5),Y(1.15)+12,'not exact',{fs:11,a:'middle',c:'var(--bad)'});
    [[-0.5,'answer 0'],[1.5,'answer 1']].forEach(([z0,l],j)=>{const z=z0+e,v=tau(z),ok=(j===0?v===0:v===1);
      s+=ln(X(z0),Y(tau(z0)),X(z),Y(v),'var(--mute)',{da:'3 3'});
      s+='<circle cx="'+X(z0).toFixed(1)+'" cy="'+Y(tau(z0)).toFixed(1)+'" r="4" fill="none" stroke="var(--mute)"/>';
      s+='<circle cx="'+X(z).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="6.5" fill="'+(ok?'var(--c3)':'var(--bad)')+'"/>';
      s+=tx(Math.max(pl+62,Math.min(w-pr-62,X(z))),Y(v)+(j===0?-12:22),l+': τ = '+(Math.round(v*100)/100),{fs:12,a:'middle',w:600,c:ok?'var(--good)':'var(--bad)'})});
    host.innerHTML=S(w,h,s,'Fig. 4, snapping');
    document.getElementById('lwSnapV').textContent=(e>0?'+':e<0?'−':'')+Math.abs(e).toFixed(2);
    const v0=tau(-0.5+e),v1=tau(1.5+e),ok=v0===0&&v1===1;
    document.getElementById('lwSnapCap').innerHTML=ok?'With an error of '+(e>=0?'+':'−')+Math.abs(e).toFixed(2)+' both outputs are still exactly 0 and 1: the error does not reach the next loop.':'An error of '+(e>=0?'+':'−')+Math.abs(e).toFixed(2)+' pushes '+(v0!==0?'the "0" case':'the "1" case')+' into the band: the output is now '+(v0!==0?v0.toFixed(2):v1.toFixed(2))+', and the error is carried into the flag.'}
  E.addEventListener('input',draw);fit2('lwSnapSvg',draw)}

// ---------- shared horizontal bar chart ----------
function hbars(host,rows,o){const w=W(host),nar=w<480,lw=nar?Math.min(150,w*0.42):Math.min(210,w*0.36),hasW=rows.some(r=>r.w),rw=hasW?(nar?50:64):38,bh=nar?19:21,gap=5,pt=6,h=pt+rows.length*(bh+gap)+24;
  const X=v=>lw+(w-lw-rw)*v/(o.max||100);let s='';const fit=(t,px,fs)=>{const n=Math.floor(px/(fs*0.56));return t.length>n?t.slice(0,Math.max(4,n-1))+'…':t};
  [0,25,50,75,100].filter(v=>v<=(o.max||100)).forEach(v=>{s+=ln(X(v),pt-2,X(v),h-22,'var(--line)')+tx(X(v),h-8,v,{fs:11,a:'middle',c:'var(--mute)'})});
  rows.forEach((r,i)=>{const y=pt+i*(bh+gap),fs=nar?11:12;s+=tx(lw-6,y+bh/2+4,fit(r.n,lw-10,fs),{fs,a:'end',w:r.bold?600:400});
    if(r.lo!=null){s+=rc(X(r.lo),y+3,Math.max(2,X(r.v)-X(r.lo)),bh-6,r.c,{op:.85,r:2})}
    else s+=rc(X(0),y+3,Math.max(2,X(r.v)-X(0)),bh-6,r.c,{op:r.op||.9,r:2,st:r.hatch?'var(--ink)':null,da:r.hatch?'3 2':null});
    const lab=String(r.lab!=null?r.lab:r.v),lwid=lab.length*6.6+6,inside=X(r.v)+lwid>w-rw+(hasW?0:rw-2);
    s+=inside?tx(X(r.v)-5,y+bh/2+4,lab,{fs:11,a:'end',c:r.hatch?'var(--ink)':'#fff',w:600}):tx(X(r.v)+5,y+bh/2+4,lab,{fs:11,c:'var(--ink)',w:600});
    if(r.w)s+=tx(w-2,y+bh/2+4,r.w,{fs:11,a:'end',c:'var(--mute)'})});
  return S(w,h,s,o.label||'')}

// ---------- Fig. 5: Maze-Hard ----------
if(document.getElementById('lwMaze')){
  const t1=TB['S3.T1'].rows,get=n=>{const r=t1.find(r=>r[0]===n);return num(r[1])};
  const rows=[{n:'Written transformer',v:get('Written Transformer (ours)'),c:'var(--c2)',w:'19,936',bold:1},
   {n:'LDT (text, not Table 1)',v:99.8,c:'var(--c1)',w:'1.8M',hatch:1,op:.45},   // §3 text and Figure 1; G.1: not a Table 1 row
   {n:'GPT-6.2 Sol (text)',v:get('GPT-6.2 Sol'),c:'var(--c5)',w:'API'},{n:'EBR',v:get('EBR (1.8M)'),c:'var(--c1)',w:'1.8M'},{n:'FPRM',v:get('FPRM'),c:'var(--c1)',w:'7M'},
   {n:'Looped Flows',v:get('Looped Flows'),c:'var(--c1)',w:''},{n:'TRM',v:get('TRM (5–7M)'),c:'var(--c1)',w:'5–7M'},{n:'HRM',v:get('HRM (27M)'),c:'var(--c1)',w:'27M'},
   {n:'Standard transformer',v:get('Std. transformer (6.4M)'),c:'var(--c1)',w:'6.4M'},{n:'Claude Opus 5.5 (text)',v:get('Claude Opus 5.5'),c:'var(--c5)',w:'API'},
   {n:'GPT-5.4 (text)',v:get('GPT-5.4'),c:'var(--c5)',w:'API'},{n:'Looped transformer',v:get('Looped transformer (1.7M)'),c:'var(--c1)',w:'1.7M'},
   {n:'Written architecture, trained',v:get('Our architecture, GD'),c:'var(--c4)',w:'19,936',bold:1,lab:'0'}];
  window.LW_FIG5=rows;
  fit2('lwMazeSvg',()=>{document.getElementById('lwMazeSvg').innerHTML=hbars(document.getElementById('lwMazeSvg'),rows,{label:'Fig. 5, Maze-Hard'})})}

// ---------- Fig. 6: the ladder (Table 7) ----------
if(document.getElementById('lwLad')){
  const t7=TB['A5.T7'].rows.slice(1);const rng=s=>{s=String(s);if(s==='–')return null;const m=s.match(/([\d.]+)\s*to\s*([\d.]+)/);if(m)return [+m[1],+m[2]];const p=s.match(/([\d.]+)\s*±\s*([\d.]+)/);if(p)return [+p[1]-+p[2],+p[1]+ +p[2],+p[1]];return [+s,+s]};
  const NM={'MLP':'MLP only','Value, output and MLP weights':'value, output, MLP','Query and key weights':'query and key only','Attention and MLP':'attention and MLP','Attention and MLP, 100,000 updates':'attn + MLP, 100k','Plain MLP on the neighborhood':'plain MLP, 3 × 3'};
  const L=t7.map(r=>({n:NM[r[0]]||r[0],a:rng(r[1]),m:rng(r[3])}));window.LW_FIG6=L;
  function draw(){const host=document.getElementById('lwLadSvg'),w=W(host),nar=w<480,lw=nar?132:172,bh=11,pt=8,rowh=34,h=pt+L.length*rowh+26,X=v=>lw+(w-lw-(nar?62:78))*v/100;let s='';
    [0,25,50,75,100].forEach(v=>{s+=ln(X(v),pt-4,X(v),h-24,'var(--line)')+tx(X(v),h-9,v,{fs:11,a:'middle',c:'var(--mute)'})});
    L.forEach((r,i)=>{const y=pt+i*rowh;s+=tx(lw-6,y+rowh/2+2,r.n,{fs:nar?11:12,a:'end'});
      [[r.a,'var(--c1)',0],[r.m,'var(--c2)',1]].forEach(([v,c,j])=>{const yy=y+3+j*(bh+3);if(!v){s+=tx(X(0)+4,yy+bh-1,'not scored',{fs:11,c:'var(--mute)'});return}
        const lo=v[0],hi=v[1];if(hi-lo>0.6)s+=rc(X(0),yy,X(lo)-X(0),bh,c,{op:.9,r:1})+rc(X(lo),yy,Math.max(2,X(hi)-X(lo)),bh,c,{op:.4,r:1});else s+=rc(X(0),yy,Math.max(2,X(hi)-X(0)),bh,c,{op:.9,r:1});
        const lab=v.length>2?v[2]+' ± '+(v[1]-v[2]).toFixed(1):(hi-lo>0.6?lo+'–'+hi:String(hi));s+=tx(X(hi)+4,yy+bh-1,lab,{fs:11,w:600})})});
    host.innerHTML=S(w,h,s,'Fig. 6, the ladder')}
  fit2('lwLadSvg',draw)}

// ---------- Fig. 7: maze size against path length and loops ----------
if(document.getElementById('lwGen')){
  const t6=TB['A4.T6'].rows.slice(1).map(r=>{const p=r[2].replace(/,/g,'').split(/[–-]/).map(Number);return {side:num(r[0]),lo:p[0],hi:p[1]||p[0],ex:r[3]}});
  const LOOPS=[[30,256],[100,768],[512,3776],[100000,238791]];   // Figure 9's printed loop counts (median loops needed per size)
  window.LW_FIG7={t6,LOOPS};
  function draw(){const host=document.getElementById('lwGen'+'Svg'),w=W(host),h=Math.min(300,Math.max(230,w*0.55)),pl=56,pr=14,pt=12,pb=34,lg=Math.log10;
    const X=v=>pl+(w-pl-pr)*(lg(v)-lg(20))/(lg(2e5)-lg(20)),Y=v=>pt+(h-pt-pb)*(1-(lg(v)-lg(50))/(lg(1e6)-lg(50)));let s='';
    [100,1e3,1e4,1e5,1e6].forEach(v=>{s+=ln(pl,Y(v),w-pr,Y(v),'var(--line)')+tx(pl-5,Y(v)+4,v>=1e6?'10⁶':v>=1e3?(v/1e3)+'k':v,{fs:11,a:'end',c:'var(--mute)'})});
    [30,100,1e3,1e4,1e5].forEach(v=>{s+=ln(X(v),h-pb,X(v),h-pb+4,'var(--mute)')+tx(X(v),h-pb+16,v>=1e3?(v/1e3)+'k':v,{fs:11,a:'middle',c:'var(--mute)'})});
    s+=tx((pl+w-pr)/2,h-4,'maze side (cells per row)',{fs:11,a:'middle',c:'var(--mute)'});
    s+='<text x="11" y="'+((pt+h-pb)/2)+'" font-size="11" text-anchor="middle" fill="var(--mute)" transform="rotate(-90 11 '+((pt+h-pb)/2)+')">path steps, loops</text>';
    // the 2-loops-per-step guide through the 100,000 point
    s+=ln(X(30),Y(2*109),X(1e5),Y(2*119395),'var(--mute)',{da:'4 3'});
    t6.forEach(r=>{s+=rc(X(r.side)-5,Y(r.hi)-2,10,Math.max(5,Y(r.lo)-Y(r.hi)+4),'var(--c1)',{op:.8,r:2})});
    LOOPS.forEach(([sd,l])=>{s+='<circle cx="'+X(sd).toFixed(1)+'" cy="'+Y(l).toFixed(1)+'" r="5" fill="var(--c2)"/>'});
    s+=tx(X(100000)-8,Y(238791)-8,'238,791 loops',{fs:11,a:'end',c:'var(--c2)',w:600});s+=tx(X(30)+8,Y(256)-8,'256',{fs:11,c:'var(--c2)',w:600});
    s+=tx(X(100000)-8,Y(119395)+16,'path 119,395',{fs:11,a:'end',c:'var(--c1)',w:600});
    host.innerHTML=S(w,h,s,'Fig. 7, maze size against loops')}
  fit2('lwGenSvg',draw)}

// ---------- Fig. 8: Table 2 ----------
if(document.getElementById('lwText')){
  const t2=TB['S6.T2'].rows.slice(1).map(r=>({n:r[0].replace(/^\+ /,'+ '),v:num(r[1])}));
  const rows=t2.map(r=>({n:r.n.length>30&&W(document.getElementById('lwTextSvg'))<480?r.n.slice(0,28)+'…':r.n,full:r.n,v:r.v,c:/Written/.test(r.n)?'var(--c2)':'var(--c5)',bold:/Written/.test(r.n)}));window.LW_FIG8=rows;
  fit2('lwTextSvg',()=>{const host=document.getElementById('lwTextSvg'),nar=W(host)<480;rows.forEach(r=>{r.n=nar&&r.full.length>30?r.full.slice(0,28)+'…':r.full});host.innerHTML=hbars(host,rows,{label:'Fig. 8, Table 2',right:0})})}

// ---------- Fig. 9: every Table 1 column ----------
if(document.getElementById('lwBench')){
  const t1=TB['S3.T1'].rows,cols=t1[1];const body=t1.filter(r=>r.length===17&&r[0]!=='Model');
  const TR=body.slice(0,8),LL=body.slice(8,21),WR=body.find(r=>/Written/.test(r[0]));
  const idx=cols.map((c,i)=>[c,i]).filter(([c,i])=>i>0&&c!=='Avg.');
  const data=idx.map(([c,i])=>{const bt=TR.reduce((a,r)=>num(r[i])>a.v?{v:num(r[i]),n:r[0]}:a,{v:-1}),bl=LL.reduce((a,r)=>num(r[i])>a.v?{v:num(r[i]),n:r[0]}:a,{v:-1});return {c,t:bt,l:bl,w:num(WR[i]),longer:i>11}});
  window.LW_FIG9=data;
  function draw(){const host=document.getElementById('lwBenchSvg'),w=W(host),lw=62,rowh=24,pt=8,h=pt+data.length*rowh+26,X=v=>lw+(w-lw-14)*v/100;let s='';
    [0,25,50,75,100].forEach(v=>{s+=ln(X(v),pt-4,X(v),h-24,'var(--line)')+tx(X(v),h-9,v,{fs:11,a:'middle',c:'var(--mute)'})});
    data.forEach((d,i)=>{const y=pt+i*rowh+rowh/2;if(d.longer&&!data[i-1].longer)s+=ln(4,y-rowh/2,w-4,y-rowh/2,'var(--mute)',{da:'2 3'});
      s+=tx(lw-8,y+4,d.c,{fs:12,a:'end',w:d.longer?600:400});s+=ln(X(0),y,X(100),y,'var(--line)');
      const pts=[[d.t.v,'var(--c1)',5],[d.l.v,'var(--c5)',5],[d.w,'var(--c2)',6.5]];
      pts.forEach(([v,c,r])=>{s+='<circle cx="'+X(v).toFixed(1)+'" cy="'+y+'" r="'+r+'" fill="'+c+'" opacity=".9"><title>'+v+'</title></circle>'})});
    s+=tx(4,h-9,'longer ↓',{fs:11,c:'var(--mute)'});
    host.innerHTML=S(w,h,s,'Fig. 9, Table 1 columns')}
  fit2('lwBenchSvg',draw)}

// ---------- Fig. 10: Table 19 ----------
if(document.getElementById('lwAttr')){
  const t19=TB['A9.T19'].rows.slice(2).map(r=>({n:r[0],units:num(r[1]),need:num(r[2]),ap:num(r[2])-num(r[3]),ig:num(r[2])-num(r[5])}));window.LW_FIG10=t19;
  const rows=[];t19.forEach(r=>{rows.push({n:r.n+', AP',v:100*r.ap/r.need,lab:r.ap+' of '+r.need,c:'var(--c1)'});rows.push({n:r.n+', IG',v:100*r.ig/r.need,lab:r.ig+' of '+r.need,c:'var(--c2)'})});
  fit2('lwAttrSvg',()=>{document.getElementById('lwAttrSvg').innerHTML=hbars(document.getElementById('lwAttrSvg'),rows,{label:'Fig. 10, Table 19',right:0})})}
})();
