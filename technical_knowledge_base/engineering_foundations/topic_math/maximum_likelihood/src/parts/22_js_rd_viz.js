// ---- Reading tab visuals: base rates (s2), multivariate Gaussian (s6) ----
// Shared numeric helpers for the whole page live on window.PM.
window.PM=(function(){
  function rng(seed){let a=seed>>>0;return function(){a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
  function gauss(r){let u=0;while(u===0)u=r();const v=r();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)}
  function lgamma(x){// Lanczos (g=7, n=9)
    const c=[0.99999999999980993,676.5203681218851,-1259.1392167224028,771.32342877765313,-176.61502916214059,12.507343278686905,-0.13857109526572012,9.9843695780195716e-6,1.5056327351493116e-7];
    if(x<0.5)return Math.log(Math.PI/Math.sin(Math.PI*x))-lgamma(1-x);
    x-=1;let a=c[0];const t=x+7.5;for(let i=1;i<9;i++)a+=c[i]/(x+i);
    return 0.5*Math.log(2*Math.PI)+(x+0.5)*Math.log(t)-t+Math.log(a)}
  function betaPdf(x,a,b){if(x<=0||x>=1){if(x<=0)return a<1?Infinity:(a===1?Math.exp(-lbeta(a,b)):0);return b<1?Infinity:(b===1?Math.exp(-lbeta(a,b)):0)}
    return Math.exp((a-1)*Math.log(x)+(b-1)*Math.log(1-x)-lbeta(a,b))}
  function lbeta(a,b){return lgamma(a)+lgamma(b)-lgamma(a+b)}
  // Simpson on [0,x] with n panels (same rule as recompute.py)
  function betaCdf(x,a,b,n){n=n||4000;if(x<=0)return 0;if(x>=1)return 1;const h=x/n;const f=t=>{if(t<=0)return(a>1)?0:Math.exp(-lbeta(a,b));if(t>=1)return(b>1)?0:Math.exp(-lbeta(a,b));return Math.exp((a-1)*Math.log(t)+(b-1)*Math.log(1-t)-lbeta(a,b))};
    let s=f(0)+f(x);for(let i=1;i<n;i++)s+=(i%2?4:2)*f(i*h);return s*h/3}
  function betaQ(q,a,b){let lo=0,hi=1;for(let i=0;i<50;i++){const m=(lo+hi)/2;if(betaCdf(m,a,b)<q)lo=m;else hi=m}return(lo+hi)/2}
  const f=(v,d)=>(+v).toFixed(d==null?3:d);
  return {rng,gauss,lgamma,lbeta,betaPdf,betaCdf,betaQ,f};
})();
