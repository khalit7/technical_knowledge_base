// ---- The released maze transformer, run in plain JS (window.LWM). Our own implementation of the forward pass that the paper's
// Appendix B.1 and Figure 15 (ARCH.md) describe: embedding = row table + column table + character table; one block looped R = 2n times:
// 4 attention heads of width 8 (scores Q K^T / sqrt 8, row maximum subtracted), h += attention; h += ReLU(h W1 + b1) W2 + b2; no norm;
// readout argmax(h Wout + bout) over "# SGo". The weights are the 922 nonzero numbers of maze.npz (window.LWW, written by
// mk_paper.py from inputs/maze_weights.json). Attention is computed over each cell's 5 x 5 neighbourhood, the paper's own shortcut
// (Appendix D: weight outside it is below e^-400); maze_forward.py checks that this gives the identical state to full attention, and
// check_forward.mjs checks this file against maze_forward.py loop by loop. Only cells whose 5 x 5 neighbourhood changed in the previous
// loop are recomputed (the paper's second shortcut, exact).
(function(){
if(!window.LWW)return;
const CH='# SGo',DM=35,NH=4,DK=8,FF=86;
// sparse lists [row, col, value] from the flat [index, value] pairs
function sp(name){const m=LWW[name],c=m.shape.length>1?m.shape[1]:1;return m.nz.map(([i,v])=>[Math.floor(i/c),i%c,v])}
function dense(name){const m=LWW[name],a=new Float64Array(m.shape.reduce((x,y)=>x*y,1));m.nz.forEach(([i,v])=>a[i]=v);return {a,shape:m.shape}}
const NAMES=['emb.row','emb.col','emb.char','L0.Wq','L0.Wk','L0.Wv','L0.Wo','L0.W1','L0.b1','L0.W2','L0.b2','out.W','out.b'];
// a weight set: dense arrays plus sparse lists of their nonzeros (the lists are what the loops below run over)
function weights(blend,seed){
  const W={};const rnd=seed!=null?gauss(seed):null;
  NAMES.forEach(n=>{const d=dense(n);if(blend){for(let i=0;i<d.a.length;i++)d.a[i]=(1-blend)*d.a[i]+blend*0.02*rnd()}W[n]=d});
  const lst=(n)=>{const d=W[n],c=d.shape.length>1?d.shape[1]:1,o=[];for(let i=0;i<d.a.length;i++)if(d.a[i]!==0)o.push(Math.floor(i/c),i%c,d.a[i]);return o};
  W.q=lst('L0.Wq');W.k=lst('L0.Wk');W.v=lst('L0.Wv');W.o=lst('L0.Wo');W.w1=lst('L0.W1');W.w2=lst('L0.W2');
  W.b1=W['L0.b1'].a;W.b2=W['L0.b2'].a;W.ow=lst('out.W');W.ob=W['out.b'].a;W.blend=blend||0;return W}
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function gauss(seed){const u=mulberry(seed);return ()=>{let a=0,b=0;while(a===0)a=u();b=u();return Math.sqrt(-2*Math.log(a))*Math.cos(2*Math.PI*b)}}
const BASE=weights(0);
// the state of one run
function create(grid,W){W=W||BASE;const H=grid.length,Wd=grid[0].length,n=H*Wd,h=new Float64Array(n*DM);
  const er=W['emb.row'].a,ec=W['emb.col'].a,ex=W['emb.char'].a;
  for(let r=0;r<H;r++)for(let c=0;c<Wd;c++){const i=r*Wd+c,id=CH.indexOf(grid[r][c]);for(let j=0;j<DM;j++)h[i*DM+j]=er[r*DM+j]+ec[c*DM+j]+ex[id*DM+j]}
  return {grid,H,Wd,n,h,W,loop:0,changed:null,buf:new Float64Array(n*20),fixed:false,R:2*n}}
// one loop; noise: standard deviation of Gaussian noise added to every number the heads copy (an experiment of ours, not the paper's)
function step(S,noise,rng){const {H,Wd,n,W}=S,h=S.h,DMn=DM;
  // which cells to recompute: every cell within 2 of a cell that changed last loop (the 5 x 5 attention window)
  let todo;if(!S.changed||noise||W.blend){todo=null}else{const m=new Uint8Array(n);let any=false;
    for(let i=0;i<n;i++)if(S.changed[i]){any=true;const r=(i/Wd)|0,c=i%Wd;for(let dr=-2;dr<=2;dr++){const r2=r+dr;if(r2<0||r2>=H)continue;for(let dc=-2;dc<=2;dc++){const c2=c+dc;if(c2>=0&&c2<Wd)m[r2*Wd+c2]=1}}}
    if(!any){S.fixed=true;S.loop++;return 0}todo=m}
  // queries, keys and values of every cell (sparse products), as numpy computes h @ Wq etc. before the update
  const Q=new Float64Array(n*32),K=new Float64Array(n*32),V=new Float64Array(n*32);
  const mm=(L,out)=>{for(let i=0;i<n;i++){const hi=i*DMn,oi=i*32;for(let t=0;t<L.length;t+=3)out[oi+L[t+1]]+=h[hi+L[t]]*L[t+2]}};
  mm(W.q,Q);mm(W.k,K);mm(W.v,V);
  const nh=new Float64Array(h),ch=new Uint8Array(n);let nchg=0;const sc=new Float64Array(25),idx=new Int32Array(25);
  const att=new Float64Array(DMn),hv=new Float64Array(32),z=new Float64Array(FF),isq=1/Math.sqrt(DK);
  for(let i=0;i<n;i++){if(todo&&!todo[i])continue;const r=(i/Wd)|0,c=i%Wd;let m=0;
    for(let dr=-2;dr<=2;dr++){const r2=r+dr;if(r2<0||r2>=H)continue;for(let dc=-2;dc<=2;dc++){const c2=c+dc;if(c2>=0&&c2<Wd)idx[m++]=r2*Wd+c2}}
    hv.fill(0);
    for(let k=0;k<NH;k++){const o=k*DK;let mx=-Infinity;
      for(let a=0;a<m;a++){let s=0;const j=idx[a]*32+o,q=i*32+o;for(let d=0;d<DK;d++)s+=Q[q+d]*K[j+d];s*=isq;sc[a]=s;if(s>mx)mx=s}
      let tot=0;for(let a=0;a<m;a++){sc[a]=Math.exp(sc[a]-mx);tot+=sc[a]}
      for(let d=0;d<DK;d++){let v=0;for(let a=0;a<m;a++)v+=sc[a]/tot*V[idx[a]*32+o+d];hv[o+d]=v}}
    att.fill(0);for(let t=0;t<W.o.length;t+=3)att[W.o[t+1]]+=hv[W.o[t]]*W.o[t+2];
    const b=i*DMn;
    // the 20 buffer numbers the heads write (columns 15 to 34); noise goes only there
    for(let j=0;j<DMn;j++){let a=att[j];if(noise&&j>=15)a+=noise*rng();nh[b+j]=h[b+j]+a}
    for(let j=0;j<20;j++)S.buf[i*20+j]=nh[b+15+j];
    z.set(W.b1);for(let t=0;t<W.w1.length;t+=3)z[W.w1[t+1]]+=nh[b+W.w1[t]]*W.w1[t+2];
    for(let f=0;f<FF;f++)if(z[f]<0)z[f]=0;
    const add=new Float64Array(DMn);for(let t=0;t<W.w2.length;t+=3)add[W.w2[t+1]]+=z[W.w2[t]]*W.w2[t+2];
    for(let j=0;j<DMn;j++){nh[b+j]=nh[b+j]+add[j]+W.b2[j];if(nh[b+j]!==h[b+j])ch[i]=1}
    if(ch[i])nchg++}
  S.h=nh;S.changed=ch;S.loop++;if(!nchg)S.fixed=true;return nchg}
function readout(S){const {H,Wd,W}=S,out=[];for(let r=0;r<H;r++){let row='';for(let c=0;c<Wd;c++){const i=r*Wd+c;let best=-Infinity,bi=0;
  for(let o=0;o<5;o++){let s=W.ob[o];for(let t=0;t<W.ow.length;t+=3)if(W.ow[t+1]===o)s+=S.h[i*DM+W.ow[t]]*W.ow[t+2];if(s>best){best=s;bi=o}}row+=CH[bi]}out.push(row)}return out}
// the search state of a cell: residue flags m0..m2, pointer (down, left, right, up), path flag
function flags(S,i){const b=i*DM+7,a=[];for(let j=0;j<8;j++)a.push(S.h[b+j]);return a}
// reference: breadth-first search from G; from S always step to the first neighbour (down, left, right, up) one closer (the dataset's tie-break)
function bfs(grid){const H=grid.length,Wd=grid[0].length;let S=-1,G=-1;for(let r=0;r<H;r++)for(let c=0;c<Wd;c++){if(grid[r][c]==='S')S=r*Wd+c;if(grid[r][c]==='G')G=r*Wd+c}
  const d=new Int32Array(H*Wd).fill(-1);d[G]=0;const q=[G];const DIR=[[1,0],[0,-1],[0,1],[-1,0]];
  for(let h=0;h<q.length;h++){const u=q[h],r=(u/Wd)|0,c=u%Wd;for(const [dr,dc] of DIR){const r2=r+dr,c2=c+dc;if(r2<0||r2>=H||c2<0||c2>=Wd)continue;const v=r2*Wd+c2;if(grid[r2][c2]==='#'||d[v]>=0)continue;d[v]=d[u]+1;q.push(v)}}
  if(d[S]<0)return {ok:false};const out=grid.map(r=>r.split(''));let u=S;
  while(u!==G){const r=(u/Wd)|0,c=u%Wd;for(const [dr,dc] of DIR){const r2=r+dr,c2=c+dc;if(r2<0||r2>=H||c2<0||c2>=Wd)continue;const v=r2*Wd+c2;if(d[v]>=0&&d[v]===d[u]-1){u=v;break}}if(u!==G)out[(u/Wd)|0][u%Wd]='o'}
  return {ok:true,D:d[S],answer:out.map(r=>r.join('')),dist:d}}
// our maze generator (illustrative, not Maze-Hard): random walls, then S and G at the two ends of a longest shortest path
function maze(side,seed,density){const u=mulberry(seed);const p=density==null?0.38:density;
  for(let tries=0;tries<200;tries++){const g=[];for(let r=0;r<side;r++){let row='';for(let c=0;c<side;c++)row+=u()<p?'#':' ';g.push(row)}
    const open=[];for(let i=0;i<side*side;i++)if(g[(i/side)|0][i%side]===' ')open.push(i);if(open.length<2)continue;
    const far=(src)=>{const d=new Int32Array(side*side).fill(-1);d[src]=0;const q=[src];let last=src;for(let h=0;h<q.length;h++){const x=q[h];last=x;const r=(x/side)|0,c=x%side;
      for(const [dr,dc] of [[1,0],[0,-1],[0,1],[-1,0]]){const r2=r+dr,c2=c+dc;if(r2<0||r2>=side||c2<0||c2>=side)continue;const v=r2*side+c2;if(g[r2][c2]==='#'||d[v]>=0)continue;d[v]=d[x]+1;q.push(v)}}return [last,d[last],q.length]};
    const a0=open[Math.floor(u()*open.length)];const [a,,size]=far(a0);if(size<side*side*0.35)continue;const [b,D]=far(a);if(D<side)continue;
    const G2=g.map(r=>r.split(''));G2[(a/side)|0][a%side]='S';G2[(b/side)|0][b%side]='G';return G2.map(r=>r.join(''))}
  return null}
window.LWM={weights,create,step,readout,flags,bfs,maze,gauss,mulberry,CH,base:BASE};
})();
