// ---- Lesson 6 engine (L6E): model learning, Dyna-Q, forward search, MCTS and model error on the course's slippery room.
// Pure functions on top of the course world (RLW, ../../src/world/world.js); no DOM. src/lesson_numbers.mjs runs the same file
// in Node to write src/lesson_numbers.json, and src/dyna_room.py checks the Dyna-Q numbers with an independent Python port.
(function(root){
'use strict';
const R=root.RLW;if(!R)return;
// ---- the count model: N(s, a, s'), what was learned from walks ----
// M[s][a] = {n: tries, next: {s': count}, rsum: {s': sum of rewards}}; done is read from the grid's terminal set
function newModel(g){const M=[];for(let s=0;s<g.n;s++)M.push([0,1,2,3].map(()=>({n:0,next:{},rsum:{}})));return M}
function observe(M,s,a,s2,r){const m=M[s][a];m.n++;m.next[s2]=(m.next[s2]||0)+1;m.rsum[s2]=(m.rsum[s2]||0)+r}
// the learned outcomes of (s, a): [[p, s', mean reward, done]], next cells in increasing order
function phat(g,M,s,a){const m=M[s][a];if(m.n===0)return null;
  return Object.keys(m.next).map(Number).sort((x,y)=>x-y).map(s2=>[m.next[s2]/m.n,s2,m.rsum[s2]/m.next[s2],s2 in g.term])}
// one sample from the learned model with one uniform u: walk the outcomes in increasing cell order
function sampleModel(g,M,s,a,u){const m=M[s][a],ks=Object.keys(m.next).map(Number).sort((x,y)=>x-y);let c=0;
  for(const s2 of ks){c=c+m.next[s2];if(u*m.n<c)return[s2,m.rsum[s2]/m.next[s2],s2 in g.term]}
  const s2=ks[ks.length-1];return[s2,m.rsum[s2]/m.next[s2],s2 in g.term]}
// a model learned from k walks of the uniform random policy from a1 (each walk to the goal); rng r
function modelFromWalks(g,k,r){const M=newModel(g),pi=R.uniform(g),eps=[];
  for(let i=0;i<k;i++){const ep=R.episode(g,pi,r,null,100000);eps.push(ep);
    for(let t=0;t<ep.a.length;t++)observe(M,ep.s[t],ep.a[t],ep.s[t+1],ep.r[t])}
  return{M,eps}}
// the learned model as a grid like RLW's, so RLW's planners run on it: outcomes come from the counts;
// a pair never tried is planned as "stay where you are, reward -1" (Sutton and Barto's footnote in section 8.3, for Dyna-Q+)
function learnedGrid(g,M){const h=Object.assign({},g);h.learned=M;return h}
function outcomesL(h,s,a){const o=phat(h,h.learned,s,a);if(!o)return[[1,s,h.step,false,a]];return o.map(x=>[x[0],x[1],x[2],x[3],a])}
function qBackupL(h,V,s,a,gamma){let q=0;for(const o of outcomesL(h,s,a))q=q+o[0]*(o[2]+(o[3]?0:gamma*V[o[1]]));return q}
// value iteration in the learned model; returns V-hat and the greedy policy (first best action in U D L R order: deterministic)
function planInModel(h,gamma,theta){theta=theta===undefined?1e-10:theta;const V=R.zeros(h);
  for(let k=0;k<100000;k++){const old=V.slice();let d=0;
    for(const s of h.live){let b=-Infinity;for(let a=0;a<4;a++){const q=qBackupL(h,old,s,a,gamma);if(q>b)b=q}if(Math.abs(b-old[s])>d)d=Math.abs(b-old[s]);V[s]=b}
    if(d<theta)break}
  // act: the first best move (U D L R order); piT: the plan with ties split evenly between the best moves (as lesson 2's greedy keeps ties)
  const act={},piT=new Array(h.n).fill(null);for(const s of h.live){const q=[0,1,2,3].map(a=>qBackupL(h,V,s,a,gamma));let ba=0,bq=-Infinity;for(let a=0;a<4;a++)if(q[a]>bq+1e-9){bq=q[a];ba=a}act[s]=ba;
    const ties=[0,1,2,3].filter(a=>q[a]>=bq-1e-9);piT[s]=[0,1,2,3].map(a=>ties.includes(a)?1/ties.length:0)}
  return{V,act,pi:R.detPolicy(h,act),piT}}
// the distribution of the cell after k moves of a deterministic policy (act[s]) from s0, in the real room or the learned one;
// the goal keeps its mass (the walk has ended there)
function cellDist(g,act,s0,k,M){let d=new Array(g.n).fill(0);d[s0]=1;const out=[d.slice()];
  for(let t=0;t<k;t++){const nd=new Array(g.n).fill(0);
    for(let s=0;s<g.n;s++){if(d[s]===0)continue;if(s in g.term){nd[s]=nd[s]+d[s];continue}
      const os=M?outcomesL(learnedGrid(g,M),s,act[s]):R.outcomes(g,s,act[s]);for(const o of os)nd[o[1]]=nd[o[1]]+d[s]*o[0]}
    d=nd;out.push(d.slice())}
  return out}
const tv=(p,q)=>{let x=0;for(let i=0;i<p.length;i++)x=x+Math.abs(p[i]-q[i]);return x/2};

// ---- Dyna-Q: Q-learning plus n planning updates per real step on transitions drawn from the count model ----
// rReal drives the agent's choices and the floor; rPlan drives the planning draws (which tried pair, which outcome)
// keep: record max_a Q per cell after every episode
function dyna(g,n,episodes,o){o=o||{};const alpha=o.alpha===undefined?0.1:o.alpha,eps=o.eps===undefined?0.1:o.eps,gamma=o.gamma===undefined?1:o.gamma,mx=o.maxSteps||10000;
  const rReal=o.rReal,rPlan=o.rPlan,Q=[];for(let i=0;i<g.n;i++)Q.push([0,0,0,0]);const M=newModel(g),tried=[],seen={};
  const lens=[],snaps=[],planCounts=[];let planned=0;
  const upd=(s,a,r2,s2,done)=>{let m=Q[s2][0];for(let b=1;b<4;b++)if(Q[s2][b]>m)m=Q[s2][b];const target=done?r2:r2+gamma*m,old=Q[s][a];Q[s][a]=old+alpha*(target-old);return[s,a,s2,r2,done?0:m,target,old,Q[s][a]]};
  const trace=[];
  for(let e=0;e<episodes;e++){let s=g.start,t=0;
    for(t=0;t<mx;t++){const a=R.epsGreedy(Q[s],eps,rReal),x=R.step(g,s,a,rReal);
      const tr=o.traceEp===e?{real:upd(s,a,x.r,x.s,x.done),d:x.d,plans:[]}:(upd(s,a,x.r,x.s,x.done),null);observe(M,s,a,x.s,x.r);const key=s*4+a;if(!seen[key]){seen[key]=1;tried.push([s,a])}
      for(let i=0;i<n;i++){const k=Math.floor(rPlan()*tried.length),ps=tried[k][0],pa=tried[k][1],y=sampleModel(g,M,ps,pa,rPlan()),u=upd(ps,pa,y[1],y[0],y[2]);planned++;
        if(tr)tr.plans.push(u.concat([M[ps][pa].n,M[ps][pa].next[y[0]]]))}
      if(tr){tr.tried=tried.length;tr.Q=Q.map(q=>q.slice());trace.push(tr)}
      if(x.done)break;s=x.s}
    lens.push(Math.min(t+1,mx));planCounts.push(planned);
    if(o.keep)snaps.push(Q.map(q=>Math.max(q[0],q[1],q[2],q[3])))}
  return{Q,M,lens,snaps,planned:planCounts,trace}}

// ---- forward search: a full tree of moves and slips, d levels deep, leaves valued by a guess h ----
function search(g,s,d,h,gamma){gamma=gamma===undefined?1:gamma;const memo={};
  function V(s,d){if(s in g.term)return 0;if(d===0)return h[s];const k=s*64+d;if(k in memo)return memo[k];
    let b=-Infinity;for(let a=0;a<4;a++){const q=Q(s,a,d);if(q>b)b=q}return memo[k]=b}
  function Q(s,a,d){let q=0;for(const o of R.outcomes(g,s,a))q=q+o[0]*(o[2]+(o[3]?0:gamma*V(o[1],d-1)));return q}
  return{V:V(s,d),Q:d>0?[0,1,2,3].map(a=>Q(s,a,d)):null}}
// leaves of that tree (a branch that reaches the goal stops there): 4 moves x 3 slips per level
function leaves(g,s,d){const memo={};function L(s,d){if(s in g.term||d===0)return 1;const k=s*64+d;if(k in memo)return memo[k];
  let c=0;for(let a=0;a<4;a++)for(const o of R.outcomes(g,s,a))c=c+L(o[1],d-1);return memo[k]=c}return L(s,d)}

// ---- Monte Carlo tree search (UCT) with the model: UCB on the moves at each node, slips sampled, the new node valued by h ----
// node {s, N, A: [{N, W, kids: {s': node}} x 4]}; one simulation = selection, expansion, evaluation, backup
function mcts(g,s0,sims,h,o){o=o||{};const c=o.c===undefined?2:o.c,gamma=o.gamma===undefined?1:o.gamma,r=o.r,trace=[];
  const node=s=>({s,N:0,A:[0,1,2,3].map(()=>({N:0,W:0,kids:{},kn:{}}))});const root=node(s0);let nodes=1;
  for(let k=0;k<sims;k++){let nd=root;const path=[],steps=[];let G=0,leafV=0,newCell=null,phase='';
    for(;;){if(nd.s in g.term){leafV=0;phase='goal';break}
      // selection: an untried move first (in U D L R order), else the largest Q + c sqrt(ln N / N(a))
      let a=-1;for(let b=0;b<4;b++)if(nd.A[b].N===0){a=b;break}
      const ucb=[0,1,2,3].map(b=>nd.A[b].N?nd.A[b].W/nd.A[b].N+c*R.sqrt(R.ln(nd.N)/nd.A[b].N):Infinity);
      if(a<0){let best=-Infinity;for(let b=0;b<4;b++)if(ucb[b]>best){best=ucb[b];a=b}}
      const x=R.step(g,nd.s,a,r);path.push([nd,a,x.r,x.s]);steps.push({s:nd.s,a,ucb,to:x.s,d:x.d,r:x.r});
      const e=nd.A[a];if(!(x.s in e.kids)){e.kids[x.s]=node(x.s);nodes++;newCell=x.s;leafV=x.done?0:h[x.s];phase='expand';break}
      nd=e.kids[x.s]}
    // backup: every edge on the path gets one more visit and the return from it
    let ret=leafV;for(let i=path.length-1;i>=0;i--){const p=path[i];ret=p[2]+gamma*ret;p[0].N++;p[0].A[p[1]].N++;p[0].A[p[1]].kn[p[3]]=(p[0].A[p[1]].kn[p[3]]||0)+1;p[0].A[p[1]].W=p[0].A[p[1]].W+ret}
    G=ret;if(o.keep)trace.push({steps,newCell,leafV,G,phase,rootN:root.A.map(e=>e.N),rootQ:root.A.map(e=>e.N?e.W/e.N:null),nodes})}
  return{root,trace,nodes}}
// the tree as plain data for drawing: depth-limited, children sorted by visits
// kn: how many simulations took the move and landed in each child
function treeData(nd,depth){return{s:nd.s,N:nd.N,A:nd.A.map(e=>({N:e.N,Q:e.N?e.W/e.N:null,kids:depth>0?Object.keys(e.kids).map(Number).sort((a,b)=>a-b).map(k=>Object.assign(treeData(e.kids[k],depth-1),{landed:e.kn[k]||0})):[]}))}}

root.L6E={newModel,observe,phat,sampleModel,modelFromWalks,learnedGrid,outcomesL,planInModel,cellDist,tv,dyna,search,leaves,mcts,treeData};
})(typeof window!=='undefined'?window:globalThis);
