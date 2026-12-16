// ---- RLW: the RL course's running world (src/world/README.md). Pure functions, no DOM. world.py is the reference; check_world.mjs compares them. ----
// Same operations in the same order as world.py, so seeded runs match bit for bit: plain loops, powers by repeated multiplication,
// ln and cos from + - * / only (V8 and libm differ in the last bit of Math.log and Math.cos).
// Cells are numbered i = row * w + column (row 0 at the top); names are column letter then row number, a1 top left (row 1 at the top, unlike chess). Actions 0..3 = U D L R.
(function(root){
'use strict';
// ---- random numbers ----
function rng(seed){let a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
const hs=(seed,a,b)=>(seed*7919+a*104729+b*15485863+13)%4294967296;
const LN2=0.6931471805599453,PI=3.141592653589793;
function ln(x){let e=0;while(x>=1.4142135623730951){x=x/2;e+=1}while(x<0.7071067811865476){x=x*2;e-=1}
  const z=(x-1)/(x+1),z2=z*z;let s=0;for(let k=13;k>0;k--)s=s*z2+1/(2*k-1);return 2*z*s+e*LN2}
function cos2pi(v){const x=2*PI*v-PI,x2=x*x;let s=1;for(let k=22;k>0;k--)s=1-x2/((2*k)*(2*k-1))*s;return -s}
const sqrt=x=>x>0?Math.sqrt(x):0;
function gauss(r){const u=r(),v=r();return sqrt(-2*ln(1-u))*cos2pi(v)}

// ---- grids ----
const DIRS=[[-1,0],[1,0],[0,-1],[0,1]],ACT='UDLR',PERP=[[2,3],[2,3],[0,1],[0,1]];
const cname=(g,i)=>String.fromCharCode(97+i%g.w)+(Math.floor(i/g.w)+1);
const cidx=(g,nm)=>(parseInt(nm.slice(1),10)-1)*g.w+(nm.charCodeAt(0)-97);
// terminals: {cell: reward of the move entering it}; walls stop a move; a cliff cell gives cliffReward and sends the agent to start; slip: probability of each perpendicular way
function makeGrid(o){
  const g={name:o.name||'',w:o.w,h:o.h,n:o.w*o.h,slip:o.slip||0,step:o.stepReward===undefined?-1:o.stepReward,cliffR:o.cliffReward===undefined?-100:o.cliffReward};
  g.start=cidx(g,o.start);g.term={};for(const k in o.terminals)g.term[cidx(g,k)]=o.terminals[k];
  g.walls=new Set((o.walls||[]).map(k=>cidx(g,k)));g.cliff=new Set((o.cliff||[]).map(k=>cidx(g,k)));
  g.goal=Object.keys(o.terminals).filter(k=>o.terminals[k]>=-1).map(k=>cidx(g,k));
  g.live=[];for(let i=0;i<g.n;i++)if(!g.walls.has(i)&&!(i in g.term)&&!g.cliff.has(i))g.live.push(i);
  return g}
function move(g,s,d){const r=Math.floor(s/g.w),c=s%g.w,nr=r+DIRS[d][0],nc=c+DIRS[d][1];
  if(nr<0||nr>=g.h||nc<0||nc>=g.w)return s;const n=nr*g.w+nc;return g.walls.has(n)?s:n}
// [next, reward, done, fell]
function result(g,s,d){const n=move(g,s,d);if(g.cliff.has(n))return[g.start,g.cliffR,false,true];
  if(n in g.term)return[n,g.term[n],true,false];return[n,g.step,false,false]}
// [[p, next, reward, done, direction taken]]: the intended way first, then the two perpendicular ways
function outcomes(g,s,a){if(g.slip===0){const x=result(g,s,a);return[[1,x[0],x[1],x[2],a]]}
  const x=result(g,s,a),out=[[1-2*g.slip,x[0],x[1],x[2],a]];
  for(const d of PERP[a]){const y=result(g,s,d);out.push([g.slip,y[0],y[1],y[2],d])}return out}
// sample one move: {s, r, done, d (direction taken), fell}; one uniform only when the floor slips
function step(g,s,a,r){let d=a;if(g.slip>0){const u=r();d=u<1-2*g.slip?a:u<1-g.slip?PERP[a][0]:PERP[a][1]}
  const x=result(g,s,d);return{s:x[0],r:x[1],done:x[2],d,fell:x[3]}}
const stage1=()=>makeGrid({name:'1. The room',w:4,h:4,start:'a1',terminals:{d4:-1}});
const stage2=()=>makeGrid({name:'2. The slippery floor',w:4,h:4,start:'a1',terminals:{d4:-1},slip:0.1});
const stage3=()=>Object.assign(stage2(),{name:'3. The hidden model'});
function stage4(w){w=w||6;const cols=[];for(let c=0;c<w;c++)cols.push(String.fromCharCode(97+c));
  return makeGrid({name:'4. The cliff',w,h:4,start:'a4',terminals:{[cols[w-1]+'4']:-1},cliff:cols.slice(1,-1).map(c=>c+'4')})}
function stage5(){const walls=[];for(let r=1;r<=15;r++)walls.push('f'+r);for(let r=6;r<=20;r++)walls.push('k'+r);for(let r=1;r<=15;r++)walls.push('p'+r);
  return makeGrid({name:'5. The big room',w:20,h:20,start:'a1',terminals:{t20:-1},walls})}
const stage6=()=>makeGrid({name:'6. The fog',w:5,h:2,start:'a1',terminals:{a2:-10,c2:10,e2:-10},walls:['b2','d2']});
const xy=(g,s)=>[(s%g.w)/(g.w-1),Math.floor(s/g.w)/(g.h-1)];

// ---- policies (arrays over cells: 4 probabilities, null off the live cells) and Bellman backups ----
function uniform(g){const p=new Array(g.n).fill(null);for(const s of g.live)p[s]=[0.25,0.25,0.25,0.25];return p}
function detPolicy(g,acts){const p=new Array(g.n).fill(null);for(const s of g.live)p[s]=[0,1,2,3].map(a=>a===acts[s]?1:0);return p}
function qBackup(g,V,s,a,gamma){let q=0;for(const o of outcomes(g,s,a))q=q+o[0]*(o[2]+(o[3]?0:gamma*V[o[1]]));return q}
function vBackup(g,V,pi,s,gamma){let v=0;for(let a=0;a<4;a++)if(pi[s][a]>0)v=v+pi[s][a]*qBackup(g,V,s,a,gamma);return v}
const zeros=g=>new Array(g.n).fill(0);
// iterative policy evaluation from V = 0 (synchronous, or in place in cell order); history[k] = V after k sweeps
function policyEval(g,pi,gamma,o){o=o||{};const th=o.theta===undefined?1e-10:o.theta,mx=o.maxSweeps||100000;
  const V=zeros(g),hist=[V.slice()],deltas=[];
  for(let k=0;k<mx;k++){const src=o.inPlace?V:V.slice();let delta=0;
    for(const s of g.live){const v=vBackup(g,src,pi,s,gamma),d=Math.abs(v-V[s]);if(d>delta)delta=d;V[s]=v}
    hist.push(V.slice());deltas.push(delta);if(delta<th)break}
  return{history:hist,deltas,sweeps:deltas.length}}
// Gaussian elimination with partial pivoting
function solve(A,b){const n=b.length,M=A.map((r,i)=>r.concat([b[i]]));
  for(let c=0;c<n;c++){let p=c;for(let r=c+1;r<n;r++)if(Math.abs(M[r][c])>Math.abs(M[p][c]))p=r;
    const t=M[c];M[c]=M[p];M[p]=t;
    for(let r=0;r<n;r++)if(r!==c&&M[r][c]!==0){const f=M[r][c]/M[c][c];for(let k=c;k<=n;k++)M[r][k]=M[r][k]-f*M[c][k]}}
  return M.map((r,i)=>r[n]/r[i])}
// V^pi exactly: (I - gamma P) V = r over the live cells
function evalExact(g,pi,gamma){const L=g.live,ix={},n=L.length;L.forEach((s,i)=>ix[s]=i);
  const A=L.map(()=>new Array(n).fill(0)),b=new Array(n).fill(0);
  for(const s of L){const i=ix[s];A[i][i]=A[i][i]+1;
    for(let a=0;a<4;a++){const pa=pi[s][a];if(pa===0)continue;
      for(const o of outcomes(g,s,a)){const w=pa*o[0];b[i]=b[i]+w*o[2];if(!o[3]&&(o[1] in ix))A[i][ix[o[1]]]=A[i][ix[o[1]]]-w*gamma}}}
  const x=solve(A,b),V=zeros(g);for(const s of L)V[s]=x[ix[s]];return V}
// greedy policy, uniform over the actions within tol of the best; also the Q table
function greedy(g,V,gamma,tol){tol=tol===undefined?1e-9:tol;const pi=new Array(g.n).fill(null),Q=new Array(g.n).fill(null);
  for(const s of g.live){const q=[0,1,2,3].map(a=>qBackup(g,V,s,a,gamma));let best=q[0];for(let a=1;a<4;a++)if(q[a]>best)best=q[a];
    const ties=[0,1,2,3].filter(a=>q[a]>=best-tol);pi[s]=[0,1,2,3].map(a=>ties.includes(a)?1/ties.length:0);Q[s]=q}
  return{pi,Q}}
const samePolicy=(g,p1,p2)=>g.live.every(s=>p1[s].every((x,a)=>x===p2[s][a]));
// from pi0 (default uniform random): evaluate exactly, improve greedily keeping ties, until the policy repeats
function policyIteration(g,gamma,pi0){let pi=pi0||uniform(g);const hist=[];
  for(;;){const V=evalExact(g,pi,gamma),np=greedy(g,V,gamma).pi;hist.push({V,pi:np});if(samePolicy(g,np,pi)||hist.length>100)break;pi=np}
  const last=hist[hist.length-1];return{history:hist,iterations:hist.length,V:last.V,pi:last.pi}}
// synchronous value iteration from V = 0 until the largest change < theta
function valueIteration(g,gamma,theta,mx){theta=theta===undefined?1e-10:theta;mx=mx||100000;const V=zeros(g),hist=[V.slice()],deltas=[];
  for(let k=0;k<mx;k++){const old=V.slice();let delta=0;
    for(const s of g.live){let best=-Infinity;for(let a=0;a<4;a++){const q=qBackup(g,old,s,a,gamma);if(q>best)best=q}
      const d=Math.abs(best-old[s]);if(d>delta)delta=d;V[s]=best}
    hist.push(V.slice());deltas.push(delta);if(delta<theta)break}
  return{history:hist,deltas,sweeps:deltas.length,V,pi:greedy(g,V,gamma).pi}}

// ---- episodes and prediction ----
function sampleAction(p,r){const u=r();let c=0;for(let a=0;a<p.length;a++){c=c+p[a];if(u<c)return a}for(let a=p.length-1;a>=0;a--)if(p[a]>0)return a}
// one episode: {s:[S0..ST], a, r:[R1..RT], d (directions taken), done}; a deterministic policy draws no random numbers for its choices
function episode(g,pi,r,start,maxSteps){let s=start===undefined||start===null?g.start:start;maxSteps=maxSteps||1000;
  const S=[s],A=[],R=[],D=[];let done=false;
  for(let t=0;t<maxSteps;t++){const p=pi[s],a=p.indexOf(1)>=0?p.indexOf(1):sampleAction(p,r),x=step(g,s,a,r);
    A.push(a);R.push(x.r);D.push(x.d);S.push(x.s);s=x.s;done=x.done;if(done)break}
  return{s:S,a:A,r:R,d:D,done}}
function returns(ep,gamma){const T=ep.r.length,G=new Array(T+1).fill(0);for(let t=T-1;t>=0;t--)G[t]=ep.r[t]+gamma*G[t+1];return G.slice(0,T)}
// constant-alpha Monte Carlo (every visit, or first visit), applied after each episode in time order
function mcPredict(g,eps,gamma,alpha,firstVisit,V0){const V=V0?V0.slice():zeros(g),hist=[];
  for(const ep of eps){const G=returns(ep,gamma),seen=new Set(),ups=[];
    for(let t=0;t<G.length;t++){const s=ep.s[t];if(firstVisit&&seen.has(s))continue;seen.add(s);const old=V[s];V[s]=old+alpha*(G[t]-old);ups.push({t,s,G:G[t],old,new:V[s]})}
    hist.push({updates:ups,V:V.slice()})}
  return{history:hist,V}}
// TD(0) after every step; V(terminal) = 0
function td0(g,eps,gamma,alpha,V0){const V=V0?V0.slice():zeros(g),hist=[];
  for(const ep of eps){const ups=[],T=ep.r.length;
    for(let t=0;t<T;t++){const s=ep.s[t],n=ep.s[t+1],last=ep.done&&t===T-1,target=ep.r[t]+(last?0:gamma*V[n]),old=V[s];
      V[s]=old+alpha*(target-old);ups.push({t,s,r:ep.r[t],next:n,target,old,new:V[s]})}
    hist.push({updates:ups,V:V.slice()})}
  return{history:hist,V}}
// n-step TD (Sutton and Barto 7.1), in time order
function nstepTD(g,eps,n,gamma,alpha,V0){const V=V0?V0.slice():zeros(g),hist=[];
  for(const ep of eps){const T=ep.r.length,ups=[];
    for(let t=0;t<T;t++){let G=0,gk=1;for(let i=t;i<Math.min(t+n,T);i++){G=G+gk*ep.r[i];gk=gk*gamma}
      if(t+n<T||!ep.done)G=G+gk*V[ep.s[Math.min(t+n,T)]];
      const s=ep.s[t],old=V[s];V[s]=old+alpha*(G-old);ups.push({t,s,target:G,old,new:V[s]})}
    hist.push({updates:ups,V:V.slice()})}
  return{history:hist,V}}
// the lambda-return for every t with V fixed: G^l_t = R_{t+1} + gamma ((1 - lam) V(S_{t+1}) + lam G^l_{t+1})
function lambdaReturns(ep,V,gamma,lam){const T=ep.r.length,out=new Array(T).fill(0);let nxt=0;
  for(let t=T-1;t>=0;t--){const last=ep.done&&t===T-1,vn=last?0:V[ep.s[t+1]];if(t===T-1&&!last)nxt=vn;
    out[t]=ep.r[t]+gamma*((1-lam)*vn+lam*nxt);nxt=out[t]}
  return out}
function offlineLambda(g,eps,gamma,lam,alpha,V0){const V=V0?V0.slice():zeros(g),hist=[];
  for(const ep of eps){const Gl=lambdaReturns(ep,V,gamma,lam),ups=[];
    for(let t=0;t<Gl.length;t++){const s=ep.s[t],old=V[s];V[s]=old+alpha*(Gl[t]-old);ups.push({t,s,target:Gl[t],old,new:V[s]})}
    hist.push({updates:ups,V:V.slice()})}
  return{history:hist,V}}

// ---- control ----
function epsGreedy(Qs,eps,r){if(r()<eps)return Math.floor(r()*4);let best=Qs[0],ties=[0];
  for(let a=1;a<4;a++){if(Qs[a]>best){best=Qs[a];ties=[a]}else if(Qs[a]===best)ties.push(a)}
  return ties.length===1?ties[0]:ties[Math.floor(r()*ties.length)]}
// method 'sarsa' | 'expected_sarsa' | 'q'; Q starts at 0; per-episode sums of rewards, lengths, falls; keep: every episode's transitions [s,a,r,next] and Q after it
function tdControl(g,method,episodes,alpha,eps,gamma,seed,o){o=o||{};const mx=o.maxSteps||10000,r=rng(seed);
  const Q=[];for(let i=0;i<g.n;i++)Q.push([0,0,0,0]);const sums=[],lens=[],falls=[],log=[];
  for(let e=0;e<episodes;e++){let s=g.start,a=epsGreedy(Q[s],eps,r),tot=0,nf=0,t=0;const tr=[];
    for(t=0;t<mx;t++){const x=step(g,s,a,r),n=x.s;tot+=x.r;if(x.fell)nf++;let target,a2=0;
      if(x.done)target=x.r;
      else if(method==='sarsa'){a2=epsGreedy(Q[n],eps,r);target=x.r+gamma*Q[n][a2]}
      else if(method==='q'){let m=Q[n][0];for(let b=1;b<4;b++)if(Q[n][b]>m)m=Q[n][b];target=x.r+gamma*m;a2=epsGreedy(Q[n],eps,r)}
      else{let m=Q[n][0],nt=1;for(let b=1;b<4;b++){if(Q[n][b]>m){m=Q[n][b];nt=1}else if(Q[n][b]===m)nt++}
        let ex=0;for(let b=0;b<4;b++){const p=eps/4+(Q[n][b]===m?(1-eps)/nt:0);ex=ex+p*Q[n][b]}target=x.r+gamma*ex;a2=epsGreedy(Q[n],eps,r)}
      const old=Q[s][a];Q[s][a]=old+alpha*(target-old);if(o.keep)tr.push([s,a,x.r,n]);
      if(x.done)break;s=n;a=a2}
    sums.push(tot);lens.push(Math.min(t+1,mx));falls.push(nf);if(o.keep)log.push({steps:tr,Q:Q.map(q=>q.slice())})}
  return{Q,sums,lens,falls,episodes:log}}
// argmax Q from the start (ties to the first of U D L R), no slipping; cell names, a fall marked with '!'
function greedyPath(g,Q,mx){mx=mx||60;let s=g.start;const path=[cname(g,s)];
  for(let t=0;t<mx;t++){let a=0;for(let b=1;b<4;b++)if(Q[s][b]>Q[s][a])a=b;const x=result(g,s,a);path.push(cname(g,x[0])+(x[3]?'!':''));s=x[0];if(x[2])break}
  return path}

// ---- the doors (bandit) ----
const DOORS=[0.4,1.0,0.7];
// strategy 'greedy' | 'eps' | 'ucb'; o.alpha null: incremental mean, else constant alpha; one Gaussian per step from rNoise (door k pays means[k] + sd z_t)
function banditRun(means,steps,strategy,rNoise,rAct,o){o=o||{};const eps=o.eps===undefined?0.1:o.eps,c=o.c===undefined?2:o.c,alpha=o.alpha===undefined?null:o.alpha,sd=o.sd===undefined?1:o.sd;
  const k=means.length,Q=new Array(k).fill(o.q0||0),N=new Array(k).fill(0),acts=[],rews=[],hist=[];
  for(let t=1;t<=steps;t++){const z=gauss(rNoise);let a;
    if(strategy==='ucb'&&N.includes(0)){const un=[];for(let b=0;b<k;b++)if(N[b]===0)un.push(b);a=un.length>1?un[Math.floor(rAct()*un.length)]:un[0]}
    else if(strategy==='eps'&&rAct()<eps)a=Math.floor(rAct()*k);
    else{let sc=Q;if(strategy==='ucb'){const lt=ln(t);sc=Q.map((q,b)=>q+c*sqrt(lt/N[b]))}
      let best=sc[0],ties=[0];for(let b=1;b<k;b++){if(sc[b]>best){best=sc[b];ties=[b]}else if(sc[b]===best)ties.push(b)}
      a=ties.length===1?ties[0]:ties[Math.floor(rAct()*ties.length)]}
    const rw=means[a]+sd*z;N[a]+=1;Q[a]=Q[a]+(alpha===null?(rw-Q[a])/N[a]:alpha*(rw-Q[a]));acts.push(a);rews.push(rw);if(o.keep)hist.push(Q.slice())}
  return{a:acts,r:rews,Q,N,history:hist}}
function banditExperiment(means,steps,runs,strategy,seed,o){let best=0;for(let a=1;a<means.length;a++)if(means[a]>means[best])best=a;
  const avg=new Array(steps).fill(0),opt=new Array(steps).fill(0);let stuck=0;
  for(let run=0;run<runs;run++){const x=banditRun(means,steps,strategy,rng(hs(seed,1,run)),rng(hs(seed,2,run)),o);
    for(let t=0;t<steps;t++){avg[t]=avg[t]+x.r[t];if(x.a[t]===best)opt[t]++}
    let most=0;for(let a=1;a<means.length;a++)if(x.N[a]>x.N[most])most=a;if(most!==best)stuck++}
  for(let t=0;t<steps;t++)avg[t]=avg[t]/runs;
  return{avg,opt,runs,notBestMost:stuck}}

// ---- the fog (stage 6) ----
const obs=(g,s)=>[0,1,2,3].filter(d=>move(g,s,d)===s).map(d=>ACT[d]).join('');
function obsPolicy(g,table){const p=new Array(g.n).fill(null);for(const s of g.live)p[s]=table[obs(g,s)];return p}
// V^pi(start), or -Infinity when from some reachable state the policy can never finish
function evalFrom(g,pi,start,gamma){gamma=gamma===undefined?1:gamma;const reach=new Set([start]),stack=[start];
  while(stack.length){const s=stack.pop();for(let a=0;a<4;a++){if(pi[s][a]===0)continue;for(const o of outcomes(g,s,a))if(!o[3]&&!reach.has(o[1])){reach.add(o[1]);stack.push(o[1])}}}
  const can=new Set();let ch=true;
  while(ch){ch=false;for(const s of reach){if(can.has(s))continue;
    for(let a=0;a<4;a++){if(pi[s][a]===0)continue;if(outcomes(g,s,a).some(o=>o[3]||can.has(o[1]))){can.add(s);ch=true;break}}}}
  for(const s of reach)if(!can.has(s))return -Infinity;
  const sub=Object.assign({},g,{live:[...reach].sort((a,b)=>a-b)});return evalExact(sub,pi,gamma)[start]}

// ---- the LLM bridge: routes as tokens ----
const TOKENS=['U','D','L','R','END'],MAX_TOKENS=10;
// walk from A1 on the room (walls stay put; reaching D4 does not stop the walk) until END; reward 1 if it ends on D4
function walkRoute(tokens,g){g=g||stage1();let s=g.start;const cells=[cname(g,s)];
  for(const tk of tokens){if(tk==='END')break;s=move(g,s,'UDLR'.indexOf(tk));cells.push(cname(g,s))}
  return{cells,reward:cname(g,s)==='d4'?1:0}}
// a toy tabular policy over prefixes: table['R R D'] = 5 probabilities over U D L R END; other prefixes use the default
const routePolicy=(def,table)=>({default:def,table:table||{}});
const routeProbs=(pol,prefix)=>pol.table[prefix.join(' ')]||pol.default;
function sampleRoute(pol,r){const toks=[];let lp=0;
  while(toks.length<MAX_TOKENS){const p=routeProbs(pol,toks),k=sampleAction(p,r);lp=lp+ln(p[k]);toks.push(TOKENS[k]);if(TOKENS[k]==='END')break}
  return{tokens:toks,logprob:lp}}
// GRPO: (r - mean) / std over the group, population std; 0 when std is 0
function groupAdv(rw){const G=rw.length;let m=0;for(const x of rw)m=m+x;m=m/G;let v=0;for(const x of rw)v=v+(x-m)*(x-m);const sd=sqrt(v/G);
  return{mean:m,std:sd,adv:rw.map(x=>sd>0?(x-m)/sd:0)}}
// P(reward 1) under a prefix-independent policy, by dynamic programming over (cell, tokens used)
function routeSuccess(pol){const g=stage1(),p=pol.default,D4=cidx(g,'d4');let dist={[g.start]:1},win=0;
  for(let k=0;k<MAX_TOKENS;k++){const nd={};for(const s of Object.keys(dist).map(Number).sort((a,b)=>a-b)){const pr=dist[s];
      if(s===D4)win=win+pr*p[4];for(let a=0;a<4;a++){const n=move(g,s,a);nd[n]=(nd[n]===undefined?0:nd[n])+pr*p[a]}}dist=nd}
  for(const s of Object.keys(dist).map(Number).sort((a,b)=>a-b))if(s===D4)win=win+dist[s];
  return win}

root.RLW={rng,hs,ln,cos2pi,sqrt,gauss,DIRS,ACT,PERP,cname,cidx,makeGrid,move,result,outcomes,step,stage1,stage2,stage3,stage4,stage5,stage6,xy,
  uniform,detPolicy,qBackup,vBackup,zeros,policyEval,solve,evalExact,greedy,samePolicy,policyIteration,valueIteration,
  sampleAction,episode,returns,mcPredict,td0,nstepTD,lambdaReturns,offlineLambda,epsGreedy,tdControl,greedyPath,
  DOORS,banditRun,banditExperiment,obs,obsPolicy,evalFrom,TOKENS,MAX_TOKENS,walkRoute,routePolicy,routeProbs,sampleRoute,groupAdv,routeSuccess};
})(typeof window!=='undefined'?window:globalThis);
