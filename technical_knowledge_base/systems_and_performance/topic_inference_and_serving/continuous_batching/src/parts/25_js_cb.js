// ---- Lesson 3's figures: the desk card, the decode step against B, the three schedules (illustrative), the sweep, the FLOPs, the cap, the summary timeline.
// Measured numbers come from window.CB (22_js_cb_data.js, written by src/code/l3_numbers.py) and the world's INFW_FIG; drawings from the world's INFWD.
(function(){
const $=id=>document.getElementById(id),F=INFWD.fmt;
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
// ---- opening: the desk card
on('cb-desk',el=>INFWD.draw(el,'deskCard',{}));
// ---- section 1: the decode step against B (measured, memory floor, compute floor)
on('cb-dec-svg',el=>{const D=CB.decode;INFWD.draw(el,'latencyLoad',{yLog:false,xRange:[0.8,330],yRange:[0,24],
  xLabel:'requests in each step, B (log scale)',yLabel:'ms per decode step',
  series:[{name:'measured step',points:D.map(r=>[r[0],r[1]]),c:'var(--c1)'},
          {name:'memory floor',points:D.map(r=>[r[0],r[2]]),c:'var(--c2)',dash:'6 4'},
          {name:'arithmetic floor',points:D.map(r=>[r[0],r[3]]),c:'var(--c4)',dash:'6 4'}],
  marks:[{x:Math.round(CB.cross),label:'floors cross, B \u2248 '+Math.round(CB.cross)}],label:'Decode step time against the batch'})});
// ---- sections 2 to 4: one input, three schedules (illustrative, steps not milliseconds)
// A request needs one prefill step (which gives its first token) and then len-1 decode steps. 4 slots; dynamic's window is 2 steps.
const REQS=[[0,9],[2,7],[5,4],[8,13],[9,4],[10,7],[11,6],[12,13],[12,8],[14,6],[17,3],[17,6]].map(([a,l],i)=>({id:i,arrive:a,len:l}));
const SLOTS=4,WIN=2,NAME='ABCDEFGHIJKL';
function sim(pol){
  const R=REQS.map(r=>Object.assign({},r,{slot:null,start:null,first:null,end:null}));
  const cells=[],waitN=[];let t=0,run=[],batchEnd=-1;const done=()=>R.every(r=>r.end!=null);
  while(!done()&&t<400){
    const waiting=R.filter(r=>r.arrive<=t&&r.start==null);
    if(pol==='continuous'){
      run=run.filter(r=>r.end==null);const used=new Set(run.map(r=>r.slot));
      for(const r of waiting){if(run.length>=SLOTS)break;let s=0;while(used.has(s))s++;used.add(s);r.slot=s;r.start=t;run.push(r)}
      for(const r of run){const k=t-r.start;cells.push({t,s:r.slot,id:r.id,k:k===0?'P':'D'});if(k===0)r.first=t;if(k===r.len-1)r.end=t}
    }else{
      if(t>batchEnd){let go=false;
        if(waiting.length){const more=R.some(r=>r.arrive>t);
          go=waiting.length>=SLOTS||!more||(pol==='dynamic'&&t>=Math.min(...waiting.map(r=>r.arrive))+WIN)}
        if(go){run=waiting.slice(0,SLOTS);run.forEach((r,i)=>{r.slot=i;r.start=t;r.first=t});batchEnd=t+Math.max(...run.map(r=>r.len))-1}else run=[]}
      if(t<=batchEnd)for(const r of run){const k=t-r.start;cells.push({t,s:r.slot,id:r.id,k:k===0?'P':k<r.len?'D':'W'});if(k===r.len-1)r.end=t}
    }
    waitN.push(R.filter(r=>r.arrive<=t&&r.start==null).length);t++}
  const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
  return {R,cells,waitN,T:t,wasted:cells.filter(c=>c.k==='W').length,
    wait:mean(R.map(r=>r.first-r.arrive)),lat:mean(R.map(r=>r.end-r.arrive+1))};
}
const SIM={static:sim('static'),dynamic:sim('dynamic'),continuous:sim('continuous')};
window.CB_SIM=SIM;   // read by src/code/check_ui.mjs
const TMAX=Math.max(...Object.values(SIM).map(s=>s.T));
function schedSVG(pol,W){
  const S=SIM[pol],narrow=W<520,l=narrow?34:52,r=8,top=30,rowH=narrow?16:20,gap=3,cw=(W-l-r)/TMAX;
  const col={P:'var(--c2)',D:'var(--c1)',W:'var(--mute)'};let b='';
  // arrivals: a tick and the request's letter above the grid
  const at={};S.R.forEach(q=>{(at[q.arrive]=at[q.arrive]||[]).push(NAME[q.id])});
  Object.keys(at).forEach(t=>{const x=l+(+t+0.5)*cw;b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(top-8)+'" y2="'+(top-2)+'" stroke="var(--mute)"/>'+
    RD.t(x.toFixed(1),top-11,at[t].join(''),{fs:narrow?8.5:10,a:'middle',fill:'var(--mute)'})});
  b+=RD.t(2,top-11,narrow?'in':'arrive',{fs:10,fill:'var(--mute)'});
  for(let s=0;s<SLOTS;s++){const y=top+s*(rowH+gap);b+=RD.t(2,y+rowH*0.7,narrow?'s'+(s+1):'slot '+(s+1),{fs:10.5,fill:'var(--mute)'})+
    '<rect x="'+l+'" y="'+y+'" width="'+(W-l-r).toFixed(1)+'" height="'+rowH+'" fill="var(--soft)" opacity=".5"/>'}
  S.cells.forEach(c=>{const x=l+c.t*cw,y=top+c.s*(rowH+gap);
    b+='<rect x="'+(x+0.4).toFixed(1)+'" y="'+y+'" width="'+Math.max(1,cw-0.8).toFixed(1)+'" height="'+rowH+'" fill="'+col[c.k]+'"'+(c.k==='W'?' opacity=".4"':'')+'/>';
    if(c.k==='P'&&cw>=8)b+=RD.t((x+cw/2).toFixed(1),y+rowH*0.7,NAME[c.id],{fs:narrow?8.5:10,a:'middle',fill:'#fff',w:700})});
  // waiting requests per step, as a small bar row under the slots
  const wy=top+SLOTS*(rowH+gap)+4,wh=narrow?14:18,mx=Math.max(4,...SIM.static.waitN);
  b+=RD.t(2,wy+wh*0.75,narrow?'wait':'waiting',{fs:10.5,fill:'var(--mute)'});
  S.waitN.forEach((n,t)=>{if(!n)return;const h=wh*n/mx;b+='<rect x="'+(l+t*cw+0.4).toFixed(1)+'" y="'+(wy+wh-h).toFixed(1)+'" width="'+Math.max(1,cw-0.8).toFixed(1)+'" height="'+h.toFixed(1)+'" fill="var(--c5)"/>'});
  // time axis
  const ay=wy+wh+4;b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+ay+'" y2="'+ay+'" stroke="var(--line)"/>';
  for(let t=0;t<=TMAX;t+=10){if(Math.abs(t-S.T)<5)continue;const x=l+t*cw;b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+ay+'" y2="'+(ay+4)+'" stroke="var(--mute)"/>'+RD.t(x.toFixed(1),ay+15,String(t),{fs:10,a:'middle',fill:'var(--mute)'})}
  b+='<line x1="'+(l+S.T*cw).toFixed(1)+'" x2="'+(l+S.T*cw).toFixed(1)+'" y1="'+(top-4)+'" y2="'+ay+'" stroke="var(--ink)" stroke-dasharray="3 3"/>'+
    RD.t((l+S.T*cw-3).toFixed(1),ay+15,'done',{fs:10,a:'end',fill:'var(--ink)',w:600});
  b+=RD.t(((l+W-r)/2).toFixed(1),ay+28,'engine steps (one forward pass each)',{fs:10.5,a:'middle',fill:'var(--mute)'});
  // legend
  const leg=[['var(--c2)','prefill (first token)'],['var(--c1)','decode step'],['var(--mute)','finished row, wasted'],['var(--c5)','requests waiting']];
  let lx=l,ly=ay+44;leg.forEach(([c,t])=>{const w=t.length*6+22;if(lx+w>W-r){lx=l;ly+=15}b+='<rect x="'+lx+'" y="'+(ly-9)+'" width="10" height="10" rx="2" fill="'+c+'"'+(c==='var(--mute)'?' opacity=".4"':'')+'/>'+RD.t(lx+14,ly,t,{fs:10.5,fill:'var(--mute)'});lx+=w});
  return '<svg viewBox="0 0 '+W+' '+(ly+6)+'" width="'+W+'" height="'+(ly+6)+'" role="img" aria-label="Schedule of 12 requests on 4 slots, '+pol+' batching" style="display:block;max-width:100%">'+b+'</svg>';
}
const SCAP={static:'Static: a batch starts only when 4 requests wait, and runs to its longest answer.',
  dynamic:'Dynamic: a batch starts when 4 wait or when the oldest has waited 2 steps; it still runs to its longest answer.',
  continuous:'Continuous: before every step, finished requests leave and waiting ones take the free slots.'};
function schedCap(pol){const S=SIM[pol];return SCAP[pol]+
  ' All done after '+S.T+' steps; '+S.wasted+' row-steps spent on finished rows; a request waits '+F(S.wait,1)+' steps on average for its first token and is done '+F(S.lat,1)+' steps after it arrives.'}
['cb-s1','cb-s2','cb-s3'].forEach(id=>{const box=$(id+'-svg');if(!box)return;let pol=($(id+'-modes').querySelector('button.on')||{}).dataset.m||'static';
  const draw=()=>{box.innerHTML=schedSVG(pol,RD.width(box));$(id+'-cap').textContent=schedCap(pol)};
  RD.seg($(id+'-modes'),m=>{pol=m;draw()});on(id+'-svg',draw)});
// ---- section 5: the sweep (CB.sweep rows: users, tokens/s, ms per token, first token ms, typical gap ms, TFLOP/s)
on('cb-sw1',el=>{const S=CB.sweep;INFWD.draw(el,'latencyLoad',{height:RD.width(el)<520?220:250,yLabel:'output tokens/s (desk)',yRange:[50,20000],
  series:[{name:'desk output tokens per second',points:S.map(r=>[r[0],r[1]]),c:'var(--c1)',labels:S.map(r=>(RD.width(el)<520?[1,256]:[1,64,256]).includes(r[0])?F(r[1],0):'')}],
  marks:[{x:256,label:'cap 256'}],label:'Throughput against users'})});
on('cb-sw2',el=>{const S=CB.sweep;INFWD.draw(el,'latencyLoad',{height:RD.width(el)<520?250:280,yLabel:'ms (log scale)',yRange:[5,40000],
  series:[{name:'first token (median)',points:S.map(r=>[r[0],r[3]]),c:'var(--c5)'},
          {name:'each user: ms per token',points:S.map(r=>[r[0],r[2]]),c:'var(--c2)'},
          {name:'typical gap between tokens',points:S.map(r=>[r[0],r[4]]),c:'var(--c1)',dash:'5 3'}],
  marks:[{x:256,label:'cap'}],label:'Latency against users'})});
// ---- section 5: one average second at 256 users, rebuilt from the sweep's rates (CB.second, from l3_numbers.py)
on('cb-sec-svg',el=>{const W=RD.width(el),narrow=W<520,S=CB.second['256'],l=8,r=8,bw=W-l-r,x=ms=>l+bw*ms/1000;
  const nb=Math.floor(S.nbig),frac=S.nbig-nb,nc=Math.round(S.ncheap),seq=[];let c=nc;
  for(let i=0;i<=nb;i++){const w=i<nb?1:frac;if(w>0.05)seq.push({k:'B',ms:S.big_ms*w,part:w<1});const k=Math.min(c,Math.ceil(c/(nb+1-i)));for(let j=0;j<k;j++)seq.push({k:'C',ms:S.cheap_ms});c-=k}
  let b='',t=0,y=26,h=34;const ends=[];
  b+=RD.t(l,14,'engine steps in one second',{fs:11,fill:'var(--mute)'});
  seq.forEach(q=>{const x0=x(t),x1=x(t+q.ms);b+='<rect x="'+(x0+0.5).toFixed(1)+'" y="'+y+'" width="'+Math.max(1,x1-x0-1).toFixed(1)+'" height="'+h+'" fill="'+(q.k==='B'?'var(--c2)':'var(--c1)')+'"'+(q.part?' opacity=".6"':'')+'/>';
    if(q.k==='B'&&x1-x0>(narrow?40:70))b+=RD.t(((x0+x1)/2).toFixed(1),y+h/2+4,narrow?'budget':(q.part?'0.6 of a step':'budget step'),{fs:10.5,a:'middle',fill:'#fff',w:700});
    t+=q.ms;ends.push(t)});
  const uy=y+h+30;b+=RD.t(l,uy-12,'one user\'s tokens (one per step)',{fs:11,fill:'var(--mute)'});
  b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+uy+'" y2="'+uy+'" stroke="var(--line)"/>';
  ends.forEach(e=>{b+='<circle cx="'+x(e).toFixed(1)+'" cy="'+uy+'" r="3.5" fill="var(--ink)"/>'});
  const ay=uy+22;[0,250,500,750,1000].forEach(v=>{b+='<line x1="'+x(v).toFixed(1)+'" x2="'+x(v).toFixed(1)+'" y1="'+(ay-6)+'" y2="'+(ay-2)+'" stroke="var(--mute)"/>'+RD.t(x(v).toFixed(1),ay+10,v+(v===1000?' ms':''),{fs:10,a:v===0?'start':v===1000?'end':'middle',fill:'var(--mute)'})});
  let ly=ay+30;const leg=[['var(--c2)','budget step: ~'+F(Math.round(S.room/100)*100,0)+' prompt tokens + ~'+F(Math.round(S.running/10)*10,0)+' decodes, ~'+F(Math.round(S.big_ms/5)*5,0)+' ms'],['var(--c1)','decode-only step, '+F(S.cheap_ms,1)+' ms']];
  let lx=l;leg.forEach(([c2,tx])=>{const w=tx.length*5.9+22;if(lx+w>W-r){lx=l;ly+=15}b+='<rect x="'+lx+'" y="'+(ly-9)+'" width="10" height="10" rx="2" fill="'+c2+'"/>'+RD.t(lx+14,ly,tx,{fs:10.5,fill:'var(--mute)'});lx+=w});
  ly+=18;b+=RD.t(l,ly,ends.length+' tokens: '+F(1000/ends.length,0)+' ms apart on average; '+nc+' of the gaps are '+F(S.cheap_ms,1)+' ms',{fs:11,w:600});
  el.innerHTML=RD.svg(W,ly+6,b,'One second of engine steps at 256 users')});
// ---- section 6: TFLOP/s performed at each level, split into prompt reading and answer tokens
on('cb-flop-svg',el=>{const W=RD.width(el),narrow=W<520,S=CB.sweep,l=narrow?40:52,r=10,t=22,h=narrow?170:200,pk=CB.peak,mx=240;
  const bw=(W-l-r)/S.length,y=v=>t+h-h*v/mx;let b='';
  [0,50,100,150,200].forEach(v=>{b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+y(v).toFixed(1)+'" y2="'+y(v).toFixed(1)+'" stroke="var(--line)" stroke-width=".6"/>'+RD.t(l-5,(y(v)+4).toFixed(1),String(v),{fs:10,a:'end',fill:'var(--mute)'})});
  b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+y(pk).toFixed(1)+'" y2="'+y(pk).toFixed(1)+'" stroke="var(--bad)" stroke-dasharray="6 4" stroke-width="1.5"/>'+
    RD.t(W-r-2,(y(pk)-5).toFixed(1),'compute roof '+F(pk,1)+' TFLOP/s',{fs:10.5,a:'end',fill:'var(--bad)',w:600});
  S.forEach((row,i)=>{const v=row[5],x=l+i*bw+bw*0.18,w=bw*0.64,p=v*CB.prefill_share;
    b+='<rect x="'+x.toFixed(1)+'" y="'+y(p).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+(t+h-y(p)).toFixed(1)+'" fill="var(--c2)"/>'+
       '<rect x="'+x.toFixed(1)+'" y="'+y(v).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+(y(p)-y(v)).toFixed(1)+'" fill="var(--c1)"/>'+
       RD.t((x+w/2).toFixed(1),(y(v)-4).toFixed(1),F(v,v<10?1:0),{fs:10.5,a:'middle',w:600})+
       RD.t((x+w/2).toFixed(1),t+h+14,String(row[0]),{fs:10.5,a:'middle',fill:'var(--mute)'})});
  b+=RD.t(((l+W-r)/2).toFixed(1),t+h+28,'users',{fs:10.5,a:'middle',fill:'var(--mute)'})+RD.t(2,12,'TFLOP/s',{fs:10.5,fill:'var(--mute)'});
  const ly=t+h+44;b+='<rect x="'+l+'" y="'+(ly-9)+'" width="10" height="10" fill="var(--c2)"/>'+RD.t(l+14,ly,'reading prompts ('+Math.round(CB.prefill_share*100)+'%)',{fs:10.5,fill:'var(--mute)'})+
    '<rect x="'+(l+(narrow?150:180))+'" y="'+(ly-9)+'" width="10" height="10" fill="var(--c1)"/>'+RD.t(l+(narrow?164:194),ly,'answer tokens',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,ly+6,b,'Arithmetic performed per second at each number of users')});
// ---- section 7: 512 users with the cap at 256 and at 512
on('cb-cap-svg',el=>{const W=RD.width(el),narrow=W<520,C=CB.cap,l=narrow?8:8,r=10,mx=512,bw=W-l-r,x=v=>l+bw*v/mx;let b='',y=18;
  const bar=(title,run,wait,note)=>{b+=RD.t(l,y,title,{fs:12,w:700});y+=8;
    b+='<rect x="'+l+'" y="'+y+'" width="'+(x(run)-l).toFixed(1)+'" height="22" fill="var(--c1)"/>'+'<rect x="'+x(run).toFixed(1)+'" y="'+y+'" width="'+(x(run+wait)-x(run)).toFixed(1)+'" height="22" fill="var(--c5)"/>'+
       RD.t(l+6,y+15,run+' running',{fs:11,fill:'#fff',w:700})+RD.t((x(run+wait)-6).toFixed(1),y+15,wait+' waiting',{fs:11,fill:'#fff',w:700,a:'end'});
    y+=36;b+=RD.t(l,y,note,{fs:11,fill:'var(--mute)'});y+=26};
  bar('Cap 256 (default)',C.run256,512-C.run256,F(C.tok_s_cap,0)+' tokens/s; first token '+F(C.ttft512/1000,1)+' s (median)');
  const yk=y+8;bar('Cap 512',C.running_max,512-C.running_max,F(C.tok_s_lift,0)+' tokens/s; '+C.preempt+' preempted per run');
  const kx=x(C.kv_full).toFixed(1);b+='<line x1="'+kx+'" x2="'+kx+'" y1="'+(yk-6)+'" y2="'+(yk+26)+'" stroke="var(--bad)" stroke-width="2"/>'+
    RD.t(kx,yk-9,(narrow?'cache: ':'cache holds ')+C.kv_full+' full requests',{fs:10.5,a:'middle',fill:'var(--bad)',w:600});
  b+=RD.t(l,y,'most requests running at once (bars to scale, 512 users)',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,y+6,b,'512 users with the batch cap at 256 and at 512')});
// ---- summary: one request's life at 1, 64 and 512 users (sweep medians)
on('cb-tl',el=>{const S=CB.sweep,row=u=>S.find(r=>r[0]===u),seg=u=>{const r=row(u);return [{kind:u===512?'queue':'prefill',ms:r[3],label:u===512?'queue, then prefill':u===1?'prefill':'prefill with others'},{kind:'decode',ms:255*r[2],label:'255 tokens'}]};
  INFWD.draw(el,'requestTimeline',{rows:[{label:'1 user',segs:seg(1)},{label:'64 users',segs:seg(64)},{label:'512 users',segs:seg(512)}],hl:['prefill','queue','decode'],unit:'s',label:'One request at 1, 64 and 512 users'})});
})();
