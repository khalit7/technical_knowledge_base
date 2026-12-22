// ---- IT: the Advanced tab's maths, pure functions, copied from lesson 14's page (checked against src/recompute.py by src/check_js.mjs) ----
window.IT=(function(){
  const LN2=Math.log(2);
  const lg=(x,b)=>b===2?Math.log2(x):Math.log(x);
  // entropy, KL in base b (2 or e); terms with p = 0 contribute 0
  const H=(p,b)=>{let s=0;for(const x of p)if(x>0)s-=x*lg(x,b);return s};
  const KL=(p,q,b)=>{let s=0;for(let i=0;i<p.length;i++)if(p[i]>0)s+=p[i]*(q[i]>0?lg(p[i]/q[i],b):Infinity);return s};
  const softmax=z=>{const m=Math.max(...z),e=z.map(v=>Math.exp(v-m)),s=e.reduce((a,b)=>a+b,0);return e.map(v=>v/s)};
  // mulberry32, identical to the Python port in recompute.py
  function mulberry32(a){a=a>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return ((t^(t>>>14))>>>0)/4294967296}}
  const gauss=r=>{const u1=r(),u2=r();return Math.sqrt(-2*Math.log(1-u1))*Math.cos(2*Math.PI*u2)};
  // InfoNCE estimate ln N - L with the optimal critic log p(y|x) - log p(y), correlated Gaussians
  function infonce(rho,N,pairs,seed){
    const r=mulberry32(seed===undefined?7:seed),c=Math.sqrt(1-rho*rho);let tot=0,cnt=0;
    const B=Math.max(1,Math.floor((pairs||2048)/N));
    for(let b=0;b<B;b++){const xs=new Float64Array(N),ys=new Float64Array(N);
      for(let i=0;i<N;i++){const x=gauss(r);const y=rho*x+c*gauss(r);xs[i]=x;ys[i]=y}
      const f=new Float64Array(N);
      for(let i=0;i<N;i++){let m=-Infinity;for(let j=0;j<N;j++){const d=ys[j]-rho*xs[i];f[j]=-d*d/(2*c*c)+ys[j]*ys[j]/2;if(f[j]>m)m=f[j]}
        let s=0;for(let j=0;j<N;j++)s+=Math.exp(f[j]-m);tot+=f[i]-(m+Math.log(s))+Math.log(N);cnt++}}
    return tot/cnt;
  }
  // plug-in mutual information (nats) of two independent uniform m-valued variables
  function miSim(m,N,reps,seed){
    const r=mulberry32(seed===undefined?13:seed);let tot=0;
    for(let k=0;k<(reps||200);k++){const c=new Map(),cx=new Array(m).fill(0),cy=new Array(m).fill(0);
      for(let i=0;i<N;i++){const x=Math.floor(r()*m),y=Math.floor(r()*m),key=x*m+y;c.set(key,(c.get(key)||0)+1);cx[x]++;cy[y]++}
      let s=0;for(const [key,v] of c){const x=Math.floor(key/m),y=key%m;s+=v/N*Math.log(v*N/(cx[x]*cy[y]))}tot+=s}
    return tot/(reps||200);
  }
  return {LN2,H,KL,softmax,mulberry32,gauss,infonce,miSim};
})();
