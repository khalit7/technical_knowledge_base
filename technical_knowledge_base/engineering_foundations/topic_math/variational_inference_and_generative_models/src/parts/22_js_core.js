// ---- The Advanced tab: noise schedules and two moons (check_js.mjs compares the schedules with recompute.py) ----
window.VI=(function(){
  // mulberry32 uniforms and Box-Muller normals (one normal per two uniforms), as the two-moons sampler on Diffusion from zero
  function rng(seed){let a=seed>>>0;const r=()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
    r.g=()=>{const u=1-r(),v=r();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)};return r}
  // ---- diffusion schedules (Ho et al. 2020 linear; Nichol and Dhariwal 2021 cosine, beta clipped at 0.999) ----
  const T=1000;const SCH={};
  (function(){const l=new Float64Array(T);let p=1;for(let t=0;t<T;t++){const b=1e-4+(0.02-1e-4)*t/(T-1);p*=1-b;l[t]=p}SCH.linear=l;
    const c=new Float64Array(T),f=t=>Math.pow(Math.cos((t/T+0.008)/1.008*Math.PI/2),2);let q=1;
    for(let t=1;t<=T;t++){const b=Math.min(Math.max(1-(f(t)/f(0))/(f(t-1)/f(0)),0),0.999);q*=1-b;c[t-1]=q}SCH.cosine=c})();
  const abar=(s,t)=>SCH[s][t-1];
  // data: two moons as in Diffusion from zero src/moons/diffusion.py (noise 0.06, centred at (0.5, 0.25), scaled by 1/0.7), drawn with the page RNG
  function moons(n,seed){const r=rng(seed),X=new Float64Array(2*n),Y=new Int8Array(n);
    for(let p=0;p<n;p++){const y=p%2,th=Math.PI*r();let a=y?1-Math.cos(th):Math.cos(th),b=y?0.5-Math.sin(th):Math.sin(th);
      a+=0.06*r.g();b+=0.06*r.g();X[2*p]=(a-0.5)/0.7;X[2*p+1]=(b-0.25)/0.7;Y[p]=y}return {X,Y}}
  return {rng,abar,SCH,T,moons};
})();
