// ---- A tiny U-MoLT and a loop-residual twin, in float64, for the "Run the recurrence" widget ----
// Written for this page from the paper's equations (sections 3.1 to 3.5, Eqs. 1 to 7) and checked line by line against the
// structure of the released u_molt.py (hustvl/MoLT at commit 1313b83): loop KV encoder (embedding restart, memory KV from the
// preceding loop's normalised output at j<t, one softmax over sequence and depth KV), cross-only decoder reading z at j<=t.
// src/molt_toy.py is the same model in numpy; src/check_forward.mjs runs this file in node and compares every logit.
// Weights are random (mulberry32 normals, std scale/sqrt(fan-in)): the stabilisation result is exact for any weights.
(function(G){
  function rng(seed){let a=seed>>>0;return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
  const CFG={V:12,D:8,H:2,HKV:1,HD:4,LE:2,LD:2,F:16,T:8,theta:10000,eps:1e-6};
  function build(seed,scale,T){
    const c=Object.assign({},CFG,{T:T||CFG.T});const r=rng(seed);
    const nrm=()=>{const u1=1-r(),u2=r();return Math.sqrt(-2*Math.log(u1))*Math.cos(2*Math.PI*u2)};
    const toks=[];for(let i=0;i<c.T;i++)toks.push(Math.floor(r()*c.V));
    const mat=(n,m,s)=>{const M=[];for(let i=0;i<n;i++){const row=[];for(let j=0;j<m;j++)row.push(nrm()*s);M.push(row)}return M};
    const kv=c.HKV*c.HD;
    const E=mat(c.V,c.D,1);
    const lay=(mem)=>{const s=scale/Math.sqrt(c.D),L={Wq:mat(c.D,c.D,s),Wk:mat(c.D,kv,s),Wv:mat(c.D,kv,s),Wo:mat(c.D,c.D,s)};
      if(mem){L.Wmk=mat(c.D,kv,s);L.Wmv=mat(c.D,kv,s)}L.W1=mat(c.D,c.F,s);L.W3=mat(c.D,c.F,s);L.W2=mat(c.F,c.D,scale/Math.sqrt(c.F));return L};
    const enc=[],dec=[];for(let i=0;i<c.LE;i++)enc.push(lay(true));for(let i=0;i<c.LD;i++)dec.push(lay(false));
    return {c,toks,E,enc,dec};
  }
  const mv=(x,W)=>{const m=W[0].length,o=new Array(m).fill(0);for(let i=0;i<x.length;i++){const xi=x[i],Wi=W[i];for(let j=0;j<m;j++)o[j]+=xi*Wi[j]}return o};
  const rms=(x,eps)=>{let s=0;for(const v of x)s+=v*v;const k=1/Math.sqrt(s/x.length+eps);return x.map(v=>v*k)};
  const add=(a,b)=>a.map((v,i)=>v+b[i]);
  const silu=v=>v/(1+Math.exp(-v));
  // RoPE, non-interleaved halves, per head; qk-norm per head first
  function headsNormRope(x,nh,hd,pos,theta,eps,norm){const o=[];for(let h=0;h<nh;h++){let v=x.slice(h*hd,(h+1)*hd);if(norm)v=rms(v,eps);
      const half=hd/2,y=new Array(hd);for(let i=0;i<half;i++){const f=Math.pow(theta,-(2*i)/hd),a=pos*f,cs=Math.cos(a),sn=Math.sin(a);y[i]=v[i]*cs-v[i+half]*sn;y[i+half]=v[i+half]*cs+v[i]*sn}o.push(y)}return o}
  const heads=(x,nh,hd)=>{const o=[];for(let h=0;h<nh;h++)o.push(x.slice(h*hd,(h+1)*hd));return o};
  function projKV(c,src,Wk,Wv,pos){return {k:headsNormRope(mv(src,Wk),c.HKV,c.HD,pos,c.theta,c.eps,true),v:heads(mv(src,Wv),c.HKV,c.HD)}}
  // one softmax over a list of {k,v} entries (sequence then depth), GQA: query head h reads kv head floor(h/groups)
  function attend(c,q,ents){const g=c.H/c.HKV,out=[];for(let h=0;h<c.H;h++){const kh=Math.floor(h/g);
      if(!ents.length){out.push(...new Array(c.HD).fill(0));continue}
      const s=ents.map(e=>{let d=0;for(let i=0;i<c.HD;i++)d+=q[h][i]*e.k[kh][i];return d/Math.sqrt(c.HD)});
      const mx=Math.max(...s);let Z=0;const p=s.map(v=>{const w=Math.exp(v-mx);Z+=w;return w});
      const o=new Array(c.HD).fill(0);ents.forEach((e,j)=>{const w=p[j]/Z;for(let i=0;i<c.HD;i++)o[i]+=w*e.v[kh][i]});out.push(...o)}return out}
  function mlp(L,x){const a=mv(x,L.W1),b=mv(x,L.W3);return mv(a.map((v,i)=>silu(v)*b[i]),L.W2)}
  // encoder over all positions for one loop. mode 'kv': loop KV (memory from zPrev at j<t, own+bank depth);
  // mode 'res': loop residual twin (start from zPrev, ordinary causal attention at j<=t, no depth KV)
  function encLoop(M,mode,zPrev){const c=M.c,T=M.toks.length;
    let X=M.toks.map((tk,t)=>(mode==='res'&&zPrev)?zPrev[t].slice():M.E[tk].slice());
    const banks=X.map(()=>[]);
    M.enc.forEach(L=>{const A=X.map(x=>rms(x,c.eps));
      const Q=A.map((a,t)=>headsNormRope(mv(a,L.Wq),c.H,c.HD,t,c.theta,c.eps,true));
      const own=A.map((a,t)=>projKV(c,a,L.Wk,L.Wv,t));
      const mem=(mode==='kv'&&zPrev)?zPrev.map((z,t)=>projKV(c,z,L.Wmk,L.Wmv,t)):null;
      X=X.map((x,t)=>{let ents;
        if(mode==='kv'){const seq=[];for(let j=0;j<t;j++)seq.push(mem?mem[j]:own[j]);ents=seq.concat(banks[t],[own[t]])}
        else{ents=[];for(let j=0;j<=t;j++)ents.push(own[j])}
        let y=add(x,mv(attend(c,Q[t],ents),L.Wo));return add(y,mlp(L,rms(y,c.eps)))});
      own.forEach((o,t)=>banks[t].push(o))});
    return {raw:X,z:X.map(x=>rms(x,c.eps))}}
  function decode(M,raw,z){const c=M.c;let Y=raw.map(x=>x.slice());
    M.dec.forEach(L=>{const kv=z.map((zz,t)=>projKV(c,zz,L.Wk,L.Wv,t));
      Y=Y.map((y,t)=>{const a=rms(y,c.eps),q=headsNormRope(mv(a,L.Wq),c.H,c.HD,t,c.theta,c.eps,true);
        const ents=kv.slice(0,t+1);let u=add(y,mv(attend(c,q,ents),L.Wo));return add(u,mlp(L,rms(u,c.eps)))})});
    return Y.map(y=>{const h=rms(y,c.eps);return M.E.map(e=>{let d=0;for(let i=0;i<c.D;i++)d+=h[i]*e[i];return d})})}
  // fixed-r unroll: logits after every loop 1..R (the decoder runs on each loop's output, as loop forcing supervises)
  function unroll(M,mode,R){let z=null;const out=[];for(let r=1;r<=R;r++){const e=encLoop(M,mode,z);out.push(decode(M,e.raw,e.z));z=e.z}return out}
  // Mixture-of-Loops decoding from empty caches: one encoder traversal and one decoder traversal per token
  function mol(M){const c=M.c,T=M.toks.length,memC=M.enc.map(()=>[]),decC=M.dec.map(()=>[]),logits=[];
    for(let t=0;t<T;t++){let x=M.E[M.toks[t]].slice();const bank=[];
      M.enc.forEach((L,i)=>{const a=rms(x,c.eps),q=headsNormRope(mv(a,L.Wq),c.H,c.HD,t,c.theta,c.eps,true),own=projKV(c,a,L.Wk,L.Wv,t);
        const ents=memC[i].concat(bank,[own]);let y=add(x,mv(attend(c,q,ents),L.Wo));x=add(y,mlp(L,rms(y,c.eps)));bank.push(own)});
      const z=rms(x,c.eps);M.enc.forEach((L,i)=>memC[i].push(projKV(c,z,L.Wmk,L.Wmv,t)));
      let y=x.slice();M.dec.forEach((L,i)=>{decC[i].push(projKV(c,z,L.Wk,L.Wv,t));const a=rms(y,c.eps),q=headsNormRope(mv(a,L.Wq),c.H,c.HD,t,c.theta,c.eps,true);
        let u=add(y,mv(attend(c,q,decC[i]),L.Wo));y=add(u,mlp(L,rms(u,c.eps)))});
      const h=rms(y,c.eps);logits.push(M.E.map(e=>{let d=0;for(let k=0;k<c.D;k++)d+=h[k]*e[k];return d}))}
    return logits}
  const dist=(a,b)=>{let m=0;for(let i=0;i<a.length;i++)m=Math.max(m,Math.abs(a[i]-b[i]));return m};
  // the widget's numbers: distance at every (loop r, position t) from a deep unroll (R=T+12 loops)
  function run(seed,scale,mode,R,T){const M=build(seed,scale,T),Tn=M.toks.length,deep=Tn+12,U=unroll(M,mode,deep);
    const ref=U[deep-1],D=[];for(let r=1;r<=R;r++)D.push(ref.map((v,t)=>dist(U[r-1][t],v)));
    const res={M,D,deep};if(mode==='kv'){const m=mol(M);res.molGap=Math.max(...m.map((v,t)=>dist(v,ref[t])))}return res}
  G.MOLT={CFG,rng,build,unroll,mol,run,dist};
})(typeof window!=='undefined'?window:globalThis);
