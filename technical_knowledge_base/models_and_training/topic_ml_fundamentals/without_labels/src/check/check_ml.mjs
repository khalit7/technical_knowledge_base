// The Advanced tab's engine (parts/30_js_ml.js) against scikit-learn's outputs (check/ref.json, from ref_sklearn.py).
// Run from src/: node check/check_ml.mjs   (writes check/summary.json)
import fs from 'fs';
eval(fs.readFileSync('parts/30_js_ml.js','utf8'));
const ML=globalThis.ML,R=JSON.parse(fs.readFileSync('check/ref.json')),D=JSON.parse(fs.readFileSync('inputs/datasets.json'));
const out={};const mx=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
const fa=D.faithful,P=fa.x.map((v,i)=>[v,fa.y[i]]),mu=[0,1].map(d=>P.reduce((a,p)=>a+p[d],0)/P.length),sd=[0,1].map(d=>Math.sqrt(P.reduce((a,p)=>a+(p[d]-mu[d])**2,0)/P.length));
const Z=P.map(p=>[(p[0]-mu[0])/sd[0],(p[1]-mu[1])/sd[1]]);
const km=ML.kmeans(Z,[Z[0],Z[1],Z[2]]);out.kmeans={centers:mx(km.C.flat(),R.kmeans.centers.flat()),inertia:[km.inertia,R.kmeans.inertia]};
const g0=ML.gmmInit(Z,[Z[0],Z[1]]);out.gmm={};
for(const it of [1,5,30]){const g=ML.gmm(Z,g0,it).g,r=R.gmm[it];out.gmm[it]=mx([...g.w,...g.mu.flat(),...g.S.flat(2)],[...r.w,...r.mu.flat(),...r.S.flat(2)])}
out.dbscan={};for(const [key,lab] of Object.entries(R.dbscan)){const [nm,eps,ms]=key.split('_');const Q=D[nm].x.map((v,i)=>[v,D[nm].y[i]]);const j=ML.dbscan(Q,+eps,+ms);out.dbscan[key]={same:JSON.stringify(j.lab)===JSON.stringify(lab),clusters:j.nClusters,diff:j.lab.filter((v,i)=>v!==lab[i]).length}}
out.pca={};for(const nm of ['std','raw']){const p=ML.pca(D.wine.X,nm==='std');out.pca[nm]={ratio:mx(p.ratio,R.pca[nm].ratio),c0:mx(p.comps[0],R.pca[nm].c0),c1:mx(p.comps[1],R.pca[nm].c1),r01:p.ratio.slice(0,2)}}
fs.writeFileSync('check/summary.json',JSON.stringify(out,null,1));console.log(JSON.stringify(out,null,0).slice(0,6000));
