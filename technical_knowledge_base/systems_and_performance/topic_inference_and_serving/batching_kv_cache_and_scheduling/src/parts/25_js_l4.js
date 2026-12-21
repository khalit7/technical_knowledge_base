// ---- Lesson 4's figures (Reading tab): the desk card, reserved against used, the paging stepper, the fit waves, token gaps
// of preempted answers, block names of the hash chain, eviction after a filler, the room in one picture.
// Measured numbers come from window.KV (22_js_l4_data.js, written by src/code/l4_numbers.py); drawings from the world's INFWD.
(function(){
const $=id=>document.getElementById(id),F=INFWD.fmt,T=RD.t;
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const fmtN=v=>Math.round(v).toLocaleString('en-US');
// ---- opening: the desk card
on('kv-desk',el=>INFWD.draw(el,'deskCard',{}));

// ---- section 1: twelve chat requests, reserved room against used (to scale), contiguous or in pages
let fragMode='contig';
function fragSVG(W){
  const S=KV.chat.sample,cap=KV.chat.cap,bt=KV.chat.bt,narrow=W<520,l=narrow?30:44,r=8,rowH=narrow?15:17,gap=5,top=8;
  const maxT=Math.max(...S.map(q=>q.p+cap)),sx=v=>(W-l-r)*v/maxT;let b='',res=0,used=0,held=0;
  S.forEach((q,i)=>{const y=top+i*(rowH+gap),u=q.p+q.a;used+=u;
    b+=T(l-6,(y+rowH*0.72).toFixed(1),String(i+1),{fs:10.5,a:'end',fill:'var(--mute)'});
    if(fragMode==='contig'){const R=q.p+cap;res+=R;
      b+='<rect x="'+l+'" y="'+y+'" width="'+sx(R).toFixed(1)+'" height="'+rowH+'" rx="2" fill="var(--soft)" stroke="var(--line)"/>';
      b+='<rect x="'+l+'" y="'+y+'" width="'+sx(q.p).toFixed(1)+'" height="'+rowH+'" fill="var(--c2)"/>';
      b+='<rect x="'+(l+sx(q.p)).toFixed(1)+'" y="'+y+'" width="'+sx(q.a).toFixed(1)+'" height="'+rowH+'" fill="var(--c1)"/>';
    }else{const nb=Math.ceil((u-1)/bt);held+=nb*bt;
      for(let k=0;k<nb;k++){const x=l+sx(k*bt),w=Math.max(1,sx(bt)-1),f=Math.min(1,Math.max(0,(u-1-k*bt)/bt));
        b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+w.toFixed(1)+'" height="'+rowH+'" fill="var(--soft)" stroke="var(--line)" stroke-width="0.6"/>';
        b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+(w*f).toFixed(1)+'" height="'+rowH+'" fill="'+(k*bt<q.p?'var(--c2)':'var(--c1)')+'"/>'}}});
  let y=top+S.length*(rowH+gap)+6;
  [0,1000,2000,3000,4000].forEach(v=>{const x=l+sx(v);if(x>W-r)return;b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(y-4)+'" y2="'+y+'" stroke="var(--mute)"/>'+T(x.toFixed(1),y+12,fmtN(v),{fs:10,a:v===0?'start':'middle',fill:'var(--mute)'})});
  b+=T(W-r,y+26,'token positions',{fs:10.5,a:'end',fill:'var(--mute)'});y+=40;
  const leg=[['var(--c2)','prompt'],['var(--c1)','answer'],['var(--soft)',fragMode==='contig'?'reserved, never written':'rest of a block, empty']];
  let lx=l;leg.forEach(([c,t])=>{const w=t.length*6+24;if(lx+w>W-r){lx=l;y+=15}b+='<rect x="'+lx+'" y="'+(y-9)+'" width="10" height="10" rx="2" fill="'+c+'" stroke="var(--line)"/>'+T(lx+14,y,t,{fs:10.5,fill:'var(--ink)'});lx+=w});
  const share=fragMode==='contig'?used/res:used/held;
  return {svg:RD.svg(W,y+6,b,'Twelve chat requests, reserved room against used room'),share}}
function drawFrag(){const box=$('kv-frag-svg');if(!box)return;const o=fragSVG(RD.width(box));box.innerHTML=o.svg;
  $('kv-frag-cap').textContent=fragMode==='contig'?
    'Contiguous: each request reserves its prompt plus 4,096 answer positions. These 12 use '+F(o.share*100,1)+'% of what they reserve; all 256 chat requests, 13.3%.':
    'Pages: each request holds whole blocks of 64 positions, only as its tokens fill them. These 12 use '+F(o.share*100,1)+'% of the blocks they hold; all 256, 94.3%.'}
if($('kv-frag-modes'))RD.seg($('kv-frag-modes'),m=>{fragMode=m;drawFrag()});
on('kv-frag-svg',drawFrag);

// ---- section 2: three requests in a pool of 24 blocks (illustrative); fill = tokens in each block
const PG=[
 {t:{},cap:'24 free blocks. Nothing is reserved for anyone yet.'},
 {t:{A:[[0,64],[1,64],[2,22]]},cap:'A: 150 prompt tokens, 3 blocks (the third 22 of 64 full).'},
 {t:{A:[[0,64],[1,64],[2,22]],B:[[3,40]]},cap:'B: 40 prompt tokens, 1 block. Neither answer has room set aside.'},
 {t:{A:[[0,64],[1,64],[2,64],[5,10]],B:[[3,64],[4,28]]},cap:'Both decode, one token a step: B\u2019s block fills first (24 positions were left) and B takes block 4; A\u2019s fills 18 steps later and A takes block 5.'},
 {t:{A:[[0,64],[1,64],[2,64],[5,20]],B:[[3,64],[4,38]],C:[[6,64],[7,46]]},cap:'C: 110 prompt tokens, blocks 6 and 7.'},
 {t:{B:[[3,64],[4,48]],C:[[6,64],[7,56]]},cap:'A finishes: its blocks go back to the toy\u2019s free list last block first (5, 2, 1, 0), so block 0 is on top.'},
 {t:{B:[[3,64],[4,58]],C:[[6,64],[7,64],[0,2]]},cap:'C grows past 128 tokens and takes block 0, one of A\u2019s: the toy hands out the block freed last first. Any free block fits any request.'}];
const NM=['A','B','C'];
if($('kv-page-card')){
  const draw=i=>{const st=PG[i],bl=Array.from({length:24},()=>({r:null}));
    NM.forEach((n,ri)=>(st.t[n]||[]).forEach(([k,f])=>{bl[k]={r:ri,fill:f}}));
    INFWD.draw($('kv-page-svg'),'kvGrid',{blocks:bl,blockTokens:64,cols:RD.width($('kv-page-svg'))<520?8:12,names:{0:'A',1:'B',2:'C'},label:'A pool of 24 blocks'});
    $('kv-page-tab').innerHTML=NM.filter(n=>st.t[n]).map(n=>'block table '+n+': ['+st.t[n].map(x=>x[0]).join(', ')+']').join('<br>')||'no block tables yet';
    $('kv-page-cap').textContent=st.cap};
  const A=RD.anim({card:'kv-page-card',ctl:'kv-page-ctl',n:PG.length,draw,list:'kv-page-sx',label:'Paging step'});
  RD.onResize(()=>A.redraw())}

// ---- section 3: preemptions against N (measured) and the rule N - 291
on('kv-cap-svg',el=>{const P=KV.fit,ns=P.map(r=>r.n),lo=Math.min(...ns),hi=Math.max(...ns);
  INFWD.draw(el,'latencyLoad',{xLog:false,yLog:false,xRange:[lo-6,hi+6],yRange:[0,100],height:RD.width(el)<520?230:260,
    xLabel:'requests in the wave, N',yLabel:'requests preempted',
    series:[{name:'measured (median of 3)',points:P.map(r=>[r.n,r.p]),c:'var(--c1)'},
            {name:'rule: N \u2212 291 above 291',points:[[lo,0],[291,0],[hi,hi-291]],c:'var(--c2)',dash:'6 4'}],
    marks:[{x:291,label:'291 fit'}],label:'Preemptions against the wave size'})});

// ---- section 4: token arrivals of preempted and untouched answers in a wave of 320
on('kv-pre-svg',el=>{const G=KV.gaps;if(!G){el.textContent='(run pending)';return}
  const st=G.streams.map((s,i)=>({label:(s.preempted?'preempted ':'untouched ')+(i%6+1),t:s.t_ms}));
  const all=st.flatMap(s=>s.t);
  INFWD.draw(el,'tokenGaps',{streams:st,range:[Math.min(...all),Math.max(...all)],threshold:500,label:'Token arrivals, wave of 320'});
  const pre=G.streams.filter(s=>s.preempted).map(s=>{let g=0;for(let i=1;i<s.t_ms.length;i++)g=Math.max(g,s.t_ms[i]-s.t_ms[i-1]);return g});
  $('kv-pre-cap').textContent='These six preempted answers each stop once, for '+F(Math.min(...pre)/1000,1)+' to '+F(Math.max(...pre)/1000,1)+' s, then carry on (over section 3\u2019s three waves of 320, the 29 preempted paused 2.8 s at the median); the untouched answers never pause for more than a few decode steps.'});

// ---- section 5: the block names of two questions (and of the second with a date added)
let pfxMode='same';
function drawPfx(){const el=$('kv-pfx-svg');if(!el)return;const W=RD.width(el),narrow=W<520,a=KV.names.q0,b=pfxMode==='same'?KV.names.q1:KV.names.q1_dated;
  const n=a.length,cols=narrow?16:32,cell=(W-16)/cols,rows=Math.ceil(n/cols);let s='',y=8;
  const row=(lab,names,cmp)=>{s+=T(8,y+11,lab,{fs:11,fill:'var(--mute)'});y+=16;
    for(let i=0;i<n;i++){const x=8+(i%cols)*cell,yy=y+Math.floor(i/cols)*(cell+2),same=cmp&&names[i]===cmp[i];
      s+='<rect x="'+x.toFixed(1)+'" y="'+yy.toFixed(1)+'" width="'+(cell-2).toFixed(1)+'" height="'+(cell-2).toFixed(1)+'" rx="2" fill="'+(cmp?(same?'var(--c4)':'var(--bad)'):'var(--c1)')+'" opacity="0.85"/>'}
    y+=rows*(cell+2)+4;
    s+=T(8,y+10,names.slice(0,3).join(' \u2192 ')+' \u2192 \u2026 \u2192 '+names[n-1],{fs:10.5,fill:'var(--ink)'});y+=22};
  row('question 1: its 32 full blocks, named in a chain',a,null);
  row(pfxMode==='same'?'question 2: the same 32 names':'question 2, a date after the first word',b,a);
  const hit=b.filter((x,i)=>x===a[i]).length;
  s+='<rect x="8" y="'+(y-1)+'" width="10" height="10" rx="2" fill="var(--c4)"/>'+T(22,y+8,'name found: block reused',{fs:10.5,fill:'var(--ink)'})+
     '<rect x="'+(narrow?8:190)+'" y="'+(narrow?y+15:y-1)+'" width="10" height="10" rx="2" fill="var(--bad)"/>'+T(narrow?22:204,narrow?y+24:y+8,'new name: computed again',{fs:10.5,fill:'var(--ink)'});
  y+=narrow?34:18;el.innerHTML=RD.svg(W,y,s,'Block names of two questions');
  $('kv-pfx-cap').textContent=pfxMode==='same'?
    hit+' of 32 blocks match: question 2 computes only its last '+(2074-64*hit)+' tokens (its prompt is 2,074 tokens).':
    'One token changed in block 1 changes its name, and through the chain every name after it: '+hit+' of 32 match.'}

if($('kv-pfx-modes'))RD.seg($('kv-pfx-modes'),m=>{pfxMode=m;drawPfx()});
on('kv-pfx-svg',drawPfx);

// ---- section 6: C's first token after a filler of N requests
on('kv-evict-svg',el=>{const E=KV.evict2;if(!E){el.textContent='(run pending)';return}
  const pts=E.map(r=>[r.blocks,r.C]).sort((x,y)=>x[0]-y[0]);
  INFWD.draw(el,'latencyLoad',{xLog:false,yLog:false,xRange:[pts[0][0]-200,pts[pts.length-1][0]+200],yRange:[0,170],height:RD.width(el)<520?230:260,
    xLabel:'blocks handed to the filler (N requests \u00d7 16)',yLabel:'C: first token (ms)',
    series:[{name:'question C (median of 2)',points:pts,c:'var(--c1)'}],
    target:{y:KV.evict.A,label:'nothing cached: '+F(KV.evict.A,0)+' ms'},marks:[{x:3695,label:'3,695 usable blocks'}],label:'First token of C after the filler'});
  const hitN=E.filter(r=>r.C_hits>0).map(r=>r.n),miss=E.filter(r=>r.C_hits===0).map(r=>r.n);
  $('kv-evict-cap').textContent='C still finds the system prompt after fillers of up to '+Math.max(...hitN)+' requests; after '+Math.min(...miss)+' or more it is gone.'});

// ---- summary: the room in one picture (illustrative)
on('kv-sum-svg',el=>{const bl=Array.from({length:40},()=>({r:null}));
  [0,1,2,3].forEach(k=>{bl[k]={r:0,shared:true}});
  [[4,64],[5,30]].forEach(([k,f])=>{bl[k]={r:0,fill:f}});[[9,50]].forEach(([k,f])=>{bl[k]={r:1,fill:f}});
  [[12,64],[13,12]].forEach(([k,f])=>{bl[k]={r:2,fill:f}});[[16,64],[17,64],[18,64],[21,40]].forEach(([k,f])=>{bl[k]={r:4,fill:f}});
  INFWD.draw(el,'kvGrid',{blocks:bl,blockTokens:64,cols:RD.width(el)<520?8:10,names:{0:'request 1',1:'request 2',2:'request 3',4:'request 4 (no shared prompt)'},
    sharedLabel:'system prompt blocks, one copy for requests 1 to 3',label:'The cache room in one picture'})});
})();
