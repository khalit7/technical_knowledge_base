// ---- OS simulators: the algorithms (no drawing). Mirrors src/sim/ref_*.py line for line; src/sim/check_js.mjs
// runs this file in Node on every case of src/sim/ref_out.json and requires identical results. ----
// Copied from the root page of the topic, scheduling only; the checks stay there (src/sim/).
(function(root){
const SC={};
// ---------- seeded generator (ref_common.py) ----------
SC.mulberry32=function(seed){let a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}};
SC.randJobs=function(seed,n,maxRun,maxArrive,io){n=n||4;maxRun=maxRun||40;maxArrive=maxArrive==null?20:maxArrive;const r=SC.mulberry32(seed),jobs=[];
  for(let i=0;i<n;i++){const arrive=i===0?0:Math.floor(r()*(maxArrive+1));const run=2+Math.floor(r()*(maxRun-1));const iof=(io&&r()<0.5)?(2+Math.floor(r()*7)):0;jobs.push({id:i,arrive,run,io:iof})}return jobs};
// ---------- scheduling (ref_sched.py) ----------
SC.NICE_WEIGHT=[88761,71755,56483,46273,36291,29154,23254,18705,14949,11916,9548,7620,6100,4904,3906,3121,2501,1991,1586,1277,
  1024,820,655,526,423,335,272,215,172,137,110,87,70,56,45,36,29,23,18,15];
SC.weight=nice=>SC.NICE_WEIGHT[nice+20];
function period(nr,lat,mg){return nr<=Math.floor(lat/mg)?lat:nr*mg}
SC.period=period;
function argmin(arr,key){let bi=0,bk=null;for(let x=0;x<arr.length;x++){const k=key(x);if(bk===null||k<bk){bk=k;bi=x}}return bi}
function cfsPreempt(S,W,queue,cur,used,lat,mg){if(!queue.length)return false;const nr=queue.length+1;let sumw=W[cur];for(const i of queue)sumw+=W[i];
  const ideal=period(nr,lat,mg)*W[cur]/sumw;if(used>=ideal-1e-9)return true;if(used<mg)return false;
  let left=Infinity;for(const i of queue)left=Math.min(left,S[i].vr);return S[cur].vr-left>ideal}
// o: {q, io_time, latency, min_gran}; returns {timeline, jobs:[{id,turnaround,response,wait}], avg, vr (CFS: per tick vruntimes)}
SC.schedule=function(jobs,policy,o){o=o||{};const q=o.q||4,ioT=o.io_time==null?5:o.io_time,lat=o.latency||48,mg=o.min_gran||6;
  const n=jobs.length,S=jobs.map(j=>({rem:j.run,burst:0,first:-1,end:-1,io_until:-1,vr:0,blocked:0})),W=jobs.map(j=>SC.weight(j.nice||0));
  let queue=[],cur=null,used=0,pending=null,t=0,rqMin=0,done=0;const timeline=[],vrs=[],states=[];
  const limit=jobs.reduce((s,j)=>s+j.run,0)*(1+ioT)+Math.max(...jobs.map(j=>j.arrive))+10;
  while(done<n&&t<limit){
    for(let i=0;i<n;i++)if(jobs[i].arrive===t){
      if(policy==='CFS'){const nr=queue.length+(cur!==null?1:0)+1;let sumw=W[i];for(const k of queue)sumw+=W[k];if(cur!==null)sumw+=W[cur];
        S[i].vr=Math.max(S[i].vr,rqMin+period(nr,lat,mg)*W[i]/sumw*1024/W[i])}
      queue.push(i)}
    for(let i=0;i<n;i++)if(S[i].io_until===t){S[i].io_until=-1;if(policy==='CFS')S[i].vr=Math.max(S[i].vr,rqMin-lat/2);queue.push(i)}
    if(pending!==null){queue.push(pending);pending=null}
    if(policy==='STCF'&&cur!==null&&queue.length){const b=queue[argmin(queue,x=>S[queue[x]].rem*1e6+x)];if(S[b].rem<S[cur].rem){queue.push(cur);cur=null}}
    if(cur===null&&queue.length){let k=0;
      if(policy==='SJF'||policy==='STCF')k=argmin(queue,x=>S[queue[x]].rem*1e6+x);
      else if(policy==='CFS'){let bk=0,bv=Infinity;for(let x=0;x<queue.length;x++)if(S[queue[x]].vr<bv){bv=S[queue[x]].vr;bk=x}k=bk}
      cur=queue.splice(k,1)[0];used=0}
    states.push(jobs.map((j,i)=>i===cur?'R':S[i].end>=0?'D':j.arrive>t?'-':S[i].io_until>t?'B':'W'));
    if(cur===null){timeline.push(-1);for(let i=0;i<n;i++)if(S[i].io_until>t)S[i].blocked++;if(policy==='CFS')vrs.push(S.map(s=>s.vr));t++;continue}
    const s=S[cur];if(s.first<0)s.first=t;timeline.push(cur);s.rem--;s.burst++;used++;s.vr+=1024/W[cur];
    for(let i=0;i<n;i++)if(S[i].io_until>t)S[i].blocked++;
    t++;
    if(policy==='CFS'){let m=s.vr;for(const i of queue)m=Math.min(m,S[i].vr);rqMin=Math.max(rqMin,m);vrs.push(S.map(x=>x.vr))}
    const io=jobs[cur].io||0;
    if(s.rem===0){s.end=t;done++;cur=null}
    else if(io&&s.burst===io){s.burst=0;s.io_until=t+ioT;cur=null}
    else if(policy==='RR'&&used>=q){pending=cur;cur=null}
    else if(policy==='CFS'&&cfsPreempt(S,W,queue,cur,used,lat,mg)){pending=cur;cur=null}
  }
  const r=finish(jobs,S,timeline);r.states=states;if(policy==='CFS')r.vr=vrs;return r};
function finish(jobs,S,timeline){const rows=jobs.map((j,i)=>{const ta=S[i].end-j.arrive;return{id:j.id,turnaround:ta,response:S[i].first-j.arrive,wait:ta-j.run-S[i].blocked}});
  const avg={};['turnaround','response','wait'].forEach(k=>{avg[k]=Math.round(rows.reduce((s,r)=>s+r[k],0)/rows.length*1e4)/1e4});return{timeline,jobs:rows,avg}}
// port of OSTEP mlfq.py; quanta and allot listed high priority first
SC.mlfq=function(jobs,quanta,allot,boost,ioT){const nq=quanta.length,quantum={},allotment={};for(let i=0;i<nq;i++){quantum[nq-1-i]=quanta[i];allotment[nq-1-i]=allot[i]}
  const hi=nq-1,queue={};for(let k=0;k<nq;k++)queue[k]=[];const J=[],ioDone={};
  jobs.forEach(j=>{J.push({cur:hi,ticks:quantum[hi],allot:allotment[hi],start:j.arrive,run:j.run,left:j.run,io:j.io||0,doingIO:true,first:-1,end:-1});(ioDone[j.arrive]=ioDone[j.arrive]||[]).push(J.length-1)});
  let t=0,fin=0;const timeline=[],levels=[],blocked=J.map(()=>0),states=[],lvl=[];
  while(fin<J.length){
    if(boost>0&&t!==0&&t%boost===0){for(let k=0;k<nq-1;k++){for(const j of queue[k])if(!J[j].doingIO)queue[hi].push(j);queue[k]=[]}
      for(const j of J)if(j.left>0){j.cur=hi;j.ticks=quantum[hi];j.allot=allotment[hi]}}
    if(ioDone[t])for(const j of ioDone[t]){J[j].doingIO=false;queue[J[j].cur].push(j)}
    let cq=-1;for(let k=hi;k>=0;k--)if(queue[k].length){cq=k;break}
    const c0=cq===-1?-1:queue[cq][0];states.push(J.map((j,i)=>i===c0?'R':j.end>=0?'D':j.start>t?'-':j.doingIO?'B':'W'));lvl.push(J.map(j=>j.cur));
    if(cq===-1){timeline.push(-1);levels.push(-1);J.forEach((j,i)=>{if(j.doingIO&&j.start<=t&&j.left>0)blocked[i]++});t++;continue}
    const c=queue[cq][0],j=J[c];j.left--;j.ticks--;if(j.first===-1)j.first=t;timeline.push(c);levels.push(cq);
    J.forEach((x,i)=>{if(i!==c&&x.doingIO&&x.start<=t&&x.left>0)blocked[i]++});
    t++;
    if(j.left===0){j.end=t;fin++;queue[cq].shift();continue}
    let issued=false;
    if(j.io>0&&(j.run-j.left)%j.io===0){issued=true;queue[cq].shift();j.doingIO=true;(ioDone[t+ioT]=ioDone[t+ioT]||[]).push(c)}
    if(j.ticks===0){if(!issued)queue[cq].shift();j.allot--;
      if(j.allot===0){if(cq>0){j.cur=cq-1;j.ticks=quantum[cq-1];j.allot=allotment[cq-1];if(!issued)queue[cq-1].push(c)}
        else{j.ticks=quantum[cq];j.allot=allotment[cq];if(!issued)queue[cq].push(c)}}
      else{j.ticks=quantum[cq];if(!issued)queue[cq].push(c)}}
  }
  const r=finish(jobs,J.map((j,i)=>({first:j.first,end:j.end,blocked:blocked[i]})),timeline);r.levels=levels;r.states=states;r.jobLevels=lvl;r.nq=nq;return r};
root.SIMCORE=SC;if(typeof module!=='undefined'&&module.exports)module.exports=SC;
})(typeof window!=='undefined'?window:globalThis);
