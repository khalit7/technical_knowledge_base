// ---- Scene, Fig. 1 (the idea): the VM's stack as glass plates, the direct path streaming through it and the crossing that costs (renderer v2) ----
// The VM this page ran in (QEMU 5.2 on Hypervisor.framework, an M1 Pro). The GPU half of the former figure is told in lesson 20.
// The exit cost is the page's measured median (VD.hvf.mmio_med); everything else is structure from section A2.
(function(){
  if(!document.getElementById('stg-hero')||!window.VD)return;const {mix}=S3;
  const PW=2.5,PD=1.5,ex=VD.hvf.mmio_med.toFixed(2);
  // [label, short label (phone), y, colour key]
  const VM=[['your process · EL0','process',3.0,'c1'],['guest kernel · EL1','guest kernel',2.1,'c1'],['hypervisor · EL2, QEMU','hypervisor',1.2,'c2']];
  function draw(R,k,e){const P=R.P,nar=R.W<520;R.grid(-2.8,2.8,-1.6,1.6,.5);
    VM.forEach(([l,s,y,c],i)=>{const a=k===1&&i===2?.3:k===2&&i===0?.4:1;R.glass([-PW/2,y,-PD/2],[PW,0,0],[0,0,PD],{c:P[c],a,nu:6,nv:4,th:.03});
      R.label([-PW/2,y,0],nar?s:l,{fs:12.5,b:1,al:'right',dx:-8,c:P.ink,a:Math.max(.45,a)})});
    R.box([0,0,0],[1.9,.42,1.1],{fill:mix(P.paper,P.c3,.45),a:1});R.label([-.95,.21,0],nar?'CPU':'CPU and memory · M1 Pro',{fs:12.5,b:1,al:'right',dx:-8});
    R.label([0,3.0,-PD/2],'the VM',{serif:true,fs:15,b:1,dy:-16,c:P.ink});
    // 1. guest code runs directly: a stream from the process straight through to the CPU
    if(k===1){R.flow([[.3,3.02,.1],[.3,.45,.1]],{c:P.acc,a:e,r:.09,speed:1.3});
      R.label([PW/2,1.65,0],nar?'no exit':'runs directly: no exit',{al:'left',fs:12.5,b:1,c:P.acc,a:e,dx:8})}
    // 2. a VM exit: from the guest kernel down to the hypervisor and back
    if(k===2){const g=[-.1,2.12,0],h=[.5,1.22,0];R.flowArc(g,h,.2,{c:P.bad,a:e,r:.09,n:7,speed:1.2});R.flowArc([h[0]+.1,h[1],h[2]],[g[0]+.8,g[1],g[2]],.2,{c:P.bad,a:e,r:.075,n:7,speed:1.2});
      R.glow([.5,1.22,0],.5,{c:P.bad,a:e*.8});R.label([PW/2,1.65,0],nar?ex+' µs':'VM exit · '+ex+' µs',{al:'left',fs:13,b:1,dx:8,c:P.bad,a:e})}
  }
  S3.stage({id:'stg-hero',list:'sx-hero',fig:'Fig. 1 · one stack, one rule',cam:[.2,.32],bounds:[[-3.1,0,-.95],[3.0,3.4,.95]],aspect:.62,dur:1400,hold:4800,draw,
    margin:w=>w<520?[16,8,16,8]:[20,14,20,14]});
})();
