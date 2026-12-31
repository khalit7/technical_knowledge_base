// ---- race simulator: the algorithm (no drawing), copied from the root page of the topic; the Python reference and the checks stay there (src/sim/). ----
(function(root){
const SC={};
SC.mulberry32=function(seed){let a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}};
// ---------- concurrency (ref_conc.py) ----------
SC.PROGS={
 nolock:'.main\n.top\nmov 2000, %ax\nadd $1, %ax\nmov %ax, 2000\nsub  $1, %bx\ntest $0, %bx\njgt .top\nhalt',
 tas:'.var mutex\n.var count\n.main\n.top\n.acquire\nmov  $1, %ax\nxchg %ax, mutex\ntest $0, %ax\njne  .acquire\nmov  count, %ax\nadd  $1, %ax\nmov  %ax, count\nmov  $0, mutex\nsub  $1, %bx\ntest $0, %bx\njgt .top\nhalt',
 atomic:'.var count\n.main\n.top\nfetchadd $1, count\nsub  $1, %bx\ntest $0, %bx\njgt .top\nhalt'};
SC.parseX86=function(src){const prog=[],labels={},varaddr={};let nxt=1000;
  for(let line of src.trim().split('\n')){line=line.split('#')[0].trim();if(!line)continue;
    if(line.startsWith('.var')){varaddr[line.split(/\s+/)[1]]=nxt;nxt+=4;continue}
    if(line.startsWith('.')){labels[line]=prog.length;continue}
    const m=line.match(/^(\S+)\s*(.*)$/);const args=m[2]?m[2].split(',').map(a=>a.trim()):[];prog.push([m[1],args])}
  return{prog,labels,varaddr}};
// sched (page only, not in the Python reference): an explicit list of which thread runs each instruction
SC.runX86=function(src,loops,interval,nthreads,seed,maxSteps,sched){nthreads=nthreads||2;maxSteps=maxSteps||100000;
  const P=SC.parseX86(src),prog=P.prog,labels=P.labels,va=P.varaddr,mem={};
  const addr=a=>(a in va)?va[a]:parseInt(a,10);
  const val=(a,regs)=>a[0]==='$'?parseInt(a.slice(1),10):a[0]==='%'?regs[a.slice(1)]:(mem[addr(a)]||0);
  const T=[];for(let i=0;i<nthreads;i++)T.push({pc:0,regs:{ax:0,bx:loops},gt:false,ne:false,done:false});
  const r=seed!=null?SC.mulberry32(seed):null;const setint=()=>r?Math.floor(r()*interval)+1:interval;
  let cur=0,intr=setint(),steps=0;const trace=[],mems=[];const cAddr=('count' in va)?va.count:2000;
  while(steps<maxSteps){if(sched){if(steps>=sched.length)break;cur=sched[steps];if(T[cur].done)cur=nextThread(T,cur)}
    const th=T[cur],ins=prog[th.pc],op=ins[0],a=ins[1],pc0=th.pc;th.pc++;const regs=th.regs;
    if(op==='mov'){const v=val(a[0],regs);if(a[1][0]==='%')regs[a[1].slice(1)]=v;else mem[addr(a[1])]=v}
    else if(op==='add')regs[a[1].slice(1)]+=val(a[0],regs);
    else if(op==='sub')regs[a[1].slice(1)]-=val(a[0],regs);
    else if(op==='test'){const d=val(a[1],regs),s=val(a[0],regs);th.gt=d>s;th.ne=d!==s}
    else if(op==='jgt'){if(th.gt)th.pc=labels[a[0]]}
    else if(op==='jne'){if(th.ne)th.pc=labels[a[0]]}
    else if(op==='xchg'){const m=addr(a[1]),old=mem[m]||0;mem[m]=regs[a[0].slice(1)];regs[a[0].slice(1)]=old}
    else if(op==='fetchadd'){const m=addr(a[1]);mem[m]=(mem[m]||0)+val(a[0],regs)}
    else if(op==='halt')th.done=true;
    else throw new Error('op '+op);
    steps++;trace.push([cur,pc0]);mems.push({count:mem[cAddr]||0,mutex:('mutex' in va)?(mem[va.mutex]||0):null,ax:regs.ax,bx:regs.bx});
    if(T.every(x=>x.done))break;
    if(sched)continue;
    if(th.done)cur=nextThread(T,cur);
    intr--;if(intr===0){intr=setint();cur=nextThread(T,cur)}}
  return{count:mem[cAddr]||0,expected:loops*nthreads,steps,trace,mems,prog,done:T.map(x=>x.done)}};
function nextThread(T,cur){const n=T.length;const order=[];for(let i=cur+1;i<n;i++)order.push(i);for(let i=0;i<=cur;i++)order.push(i);for(const i of order)if(!T[i].done)return i;return cur}
SC.lockProgs=function(ordered){return[['L:A','L:B','W','U:B','U:A'],ordered?['L:A','L:B','W','U:B','U:A']:['L:B','L:A','W','U:A','U:B']]};
SC.canStep=function(progs,t,pcs,held){if(pcs[t]>=5)return false;const s=progs[t][pcs[t]];return!(s[0]==='L'&&held[s.slice(2)]!=null)};
SC.deadlockCount=function(ordered){const progs=SC.lockProgs(ordered),res={complete:0,deadlock:0};
  (function dfs(pcs,held){if(pcs[0]===5&&pcs[1]===5){res.complete++;return}let moved=false;
    for(const t of[0,1])if(SC.canStep(progs,t,pcs,held)){moved=true;const s=progs[t][pcs[t]],h=Object.assign({},held);
      if(s[0]==='L')h[s.slice(2)]=t;else if(s[0]==='U')h[s.slice(2)]=null;const p=pcs.slice();p[t]++;dfs(p,h)}
    if(!moved)res.deadlock++})([0,0],{});return res};
root.SIMCORE=SC;if(typeof module!=='undefined'&&module.exports)module.exports=SC;
})(typeof window!=='undefined'?window:globalThis);
