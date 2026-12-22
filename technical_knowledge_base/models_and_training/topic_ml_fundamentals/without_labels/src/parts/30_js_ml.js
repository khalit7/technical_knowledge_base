// ---- ML: k-means, k-means++, Gaussian mixture, DBSCAN and PCA, computed in the browser (copied from Trees, forests and boosting, 30_js_ml.js) ----
(function(root){
'use strict';
function rng(seed){let a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1)>>>0;t=(t^((t+(Math.imul(t^(t>>>7),t|61)>>>0))>>>0))>>>0;return ((t^(t>>>14))>>>0)/4294967296}}
function d2(a,b){return (a[0]-b[0])**2+(a[1]-b[1])**2}
function assign(P,C){return P.map(p=>{let b=0,bd=Infinity;C.forEach((c,k)=>{const d=d2(p,c);if(d<bd){bd=d;b=k}});return b})}
function inertia(P,C,lab){return P.reduce((s,p,i)=>s+d2(p,C[lab[i]]),0)}
function lloydStep(P,C){const lab=assign(P,C),k=C.length,S=[...Array(k)].map(()=>[0,0,0]);
  P.forEach((p,i)=>{S[lab[i]][0]+=p[0];S[lab[i]][1]+=p[1];S[lab[i]][2]++});
  return {lab,C:S.map((s,j)=>s[2]?[s[0]/s[2],s[1]/s[2]]:C[j].slice())}}
function initRandom(P,k,r){const idx=[];while(idx.length<k){const i=Math.floor(r()*P.length);if(!idx.includes(i))idx.push(i)}return idx.map(i=>P[i].slice())}
function initPP(P,k,r){const C=[P[Math.floor(r()*P.length)].slice()];
  while(C.length<k){const D=P.map(p=>Math.min(...C.map(c=>d2(p,c))));const tot=D.reduce((a,b)=>a+b,0);let u=r()*tot,i=0;for(;i<P.length-1;i++){u-=D[i];if(u<0)break}C.push(P[i].slice())}return C}
function kmeans(P,C0,maxIt){let C=C0.map(c=>c.slice());const hist=[{C:C.map(c=>c.slice()),lab:assign(P,C)}];
  for(let it=0;it<(maxIt||300);it++){const s=lloydStep(P,C);const moved=s.C.some((c,j)=>d2(c,C[j])>0);C=s.C;hist.push({C:C.map(c=>c.slice()),lab:assign(P,C)});if(!moved)break}
  return {C,hist,lab:assign(P,C),inertia:inertia(P,C,assign(P,C))}}
// full-covariance GMM in 2-D; reg 1e-6 on the diagonal as sklearn
function gmmInit(P,C0){const k=C0.length,n=P.length;const m=[0,1].map(d=>P.reduce((a,p)=>a+p[d],0)/n);
  const v=[0,1].map(d=>P.reduce((a,p)=>a+(p[d]-m[d])**2,0)/n);return {w:new Array(k).fill(1/k),mu:C0.map(c=>c.slice()),S:C0.map(()=>[[v[0],0],[0,v[1]]])}}
function gmmLogp(p,mu,S){const a=S[0][0],b=S[0][1],d=S[1][1],det=a*d-b*b,x=p[0]-mu[0],y=p[1]-mu[1];
  return -Math.log(2*Math.PI)-0.5*Math.log(det)-0.5*(d*x*x-2*b*x*y+a*y*y)/det}
function gmmE(P,g){let ll=0;const R=P.map(p=>{const l=g.mu.map((mu,k)=>Math.log(g.w[k])+gmmLogp(p,mu,g.S[k]));const mx=Math.max(...l);const s=l.reduce((a,v)=>a+Math.exp(v-mx),0);const lz=mx+Math.log(s);ll+=lz;return l.map(v=>Math.exp(v-lz))});return {R,ll:ll/P.length}}
function gmmM(P,R,k){const n=P.length,g={w:[],mu:[],S:[]};
  for(let j=0;j<k;j++){const nk=R.reduce((a,r)=>a+r[j],0)+10*2.220446049250313e-16;const mu=[0,1].map(d=>P.reduce((a,p,i)=>a+R[i][j]*p[d],0)/nk);
    let sxx=0,sxy=0,syy=0;P.forEach((p,i)=>{const x=p[0]-mu[0],y=p[1]-mu[1];sxx+=R[i][j]*x*x;sxy+=R[i][j]*x*y;syy+=R[i][j]*y*y});
    g.w.push(nk/n);g.mu.push(mu);g.S.push([[sxx/nk+1e-6,sxy/nk],[sxy/nk,syy/nk+1e-6]])}
  const sw=g.w.reduce((a,b)=>a+b,0);g.w=g.w.map(v=>v/sw);return g}
function gmm(P,g0,iters){let g=g0;const hist=[];for(let it=0;it<iters;it++){const e=gmmE(P,g);hist.push({g,R:e.R,ll:e.ll});g=gmmM(P,e.R,g.mu.length)}const e=gmmE(P,g);hist.push({g,R:e.R,ll:e.ll});return {g,hist}}
function dbscan(P,eps,minPts){const n=P.length,e2=eps*eps,nb=P.map(p=>{const r=[];for(let j=0;j<n;j++)if(d2(p,P[j])<=e2)r.push(j);return r});
  const core=nb.map(r=>r.length>=minPts),lab=new Array(n).fill(-1),order=[];let c=0;
  for(let i=0;i<n;i++){if(lab[i]!==-1||!core[i])continue;const st=[i];
    while(st.length){const v=st.pop();if(lab[v]===-1){lab[v]=c;order.push(v);if(core[v])for(const u of nb[v])if(lab[u]===-1)st.push(u)}}c++}
  return {lab,core,nClusters:c,order}}

// ---------- PCA by Jacobi eigen-decomposition of the covariance matrix ----------
function pca(X,standardise){const n=X.length,p=X[0].length;const m=[...Array(p)].map((_,j)=>X.reduce((a,r)=>a+r[j],0)/n);
  const sd=[...Array(p)].map((_,j)=>Math.sqrt(X.reduce((a,r)=>a+(r[j]-m[j])**2,0)/n));
  const Z=X.map(r=>r.map((v,j)=>standardise?(v-m[j])/sd[j]:v-m[j]));
  const A=[...Array(p)].map((_,i)=>[...Array(p)].map((_,j)=>Z.reduce((a,r)=>a+r[i]*r[j],0)/(n-1)));
  const V=[...Array(p)].map((_,i)=>[...Array(p)].map((_,j)=>i===j?1:0));
  for(let sw=0;sw<100;sw++){let off=0;for(let i=0;i<p;i++)for(let j=i+1;j<p;j++)off+=A[i][j]*A[i][j];if(off<1e-22)break;
    for(let i=0;i<p;i++)for(let j=i+1;j<p;j++){if(Math.abs(A[i][j])<1e-300)continue;const th=(A[j][j]-A[i][i])/(2*A[i][j]);const t=Math.sign(th||1)/(Math.abs(th)+Math.sqrt(th*th+1)),c=1/Math.sqrt(t*t+1),s=t*c;
      for(let k=0;k<p;k++){const aki=A[k][i],akj=A[k][j];A[k][i]=c*aki-s*akj;A[k][j]=s*aki+c*akj}
      for(let k=0;k<p;k++){const aik=A[i][k],ajk=A[j][k];A[i][k]=c*aik-s*ajk;A[j][k]=s*aik+c*ajk}
      for(let k=0;k<p;k++){const vki=V[k][i],vkj=V[k][j];V[k][i]=c*vki-s*vkj;V[k][j]=s*vki+c*vkj}}}
  const ev=[...Array(p)].map((_,i)=>A[i][i]),ord=[...Array(p).keys()].sort((a,b)=>ev[b]-ev[a]),tot=ev.reduce((a,b)=>a+b,0);
  const comps=ord.map(i=>{const v=V.map(r=>r[i]);let mx=0;v.forEach((x,k)=>{if(Math.abs(x)>Math.abs(v[mx]))mx=k});const sg=v[mx]<0?-1:1;return v.map(x=>x*sg)});
  return {vals:ord.map(i=>ev[i]),ratio:ord.map(i=>ev[i]/tot),comps,proj:Z.map(r=>comps.slice(0,2).map(c=>c.reduce((a,v,k)=>a+v*r[k],0))),sd,m}}
root.ML={rng,d2,assign,inertia,lloydStep,initRandom,initPP,kmeans,gmmInit,gmmE,gmmM,gmm,dbscan,pca};
})(typeof window!=='undefined'?window:globalThis);
