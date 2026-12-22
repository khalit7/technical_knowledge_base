// Advanced A1: the temperature slider (from lesson 12's page). Numbers are checked against recompute.py by check_adv.mjs.
(function(){
  const $=id=>document.getElementById(id);
  const z=[2,1,0],W3=['cat','dog','sat'],COL=['var(--c1)','var(--c3)','var(--c2)'];
  const ez=z.map(Math.exp),S=ez.reduce((a,b)=>a+b),p=ez.map(v=>v/S);
  const T=RD.t,f=PM.f;
  // ---------- temperature ----------
  const TS=[0.1,0.25,0.5,0.75,1,1.5,2,3,5,10];
  function temp(){const el=$('rd-temp');if(!el)return;const Tv=TS[+$('rd-temp-t').value];
    const e=z.map(v=>Math.exp(v/Tv)),s=e.reduce((a,b)=>a+b),q=e.map(v=>v/s),H=-q.reduce((a,v)=>a+(v>0?v*Math.log(v):0),0);
    $('rd-temp-v').textContent=String(Tv);
    const W=Math.min(RD.width(el),640),L=46,R=W-58;let g='';
    for(let k=0;k<3;k++){const y=6+k*34,w=(R-L)*q[k];
      g+=T(L-6,y+17,W3[k],{a:'end'})+'<rect x="'+L+'" y="'+y+'" width="'+(R-L)+'" height="24" fill="var(--soft)"/>';
      g+='<rect x="'+L+'" y="'+y+'" width="'+w.toFixed(1)+'" height="24" fill="'+COL[k]+'"/>';
      const x1=L+(R-L)*p[k];g+='<line x1="'+x1.toFixed(1)+'" y1="'+(y-2)+'" x2="'+x1.toFixed(1)+'" y2="'+(y+26)+'" stroke="var(--ink)" stroke-width="2" stroke-dasharray="3 2"/>';
      g+=T(R+6,y+17,f(q[k],3),{w:600})}
    g+=T(L,6+3*34+12,'dashed ticks: the model\'s own bet at T = 1',{fill:'var(--mute)',fs:11});
    el.innerHTML=RD.svg(W,6+3*34+18,g,'Softmax of the tiny model scores at temperature '+Tv);
    $('rd-temp-out').innerHTML=RD.stat('q at T = '+Tv,'('+q.map(v=>f(v,3)).join(', ')+')','cat, dog, sat')+RD.stat('Entropy',f(H,3)+' nats','ceiling ln 3 = 1.099')+
      RD.stat('q(cat) / q(dog)',f(Math.exp(1/Tv),Tv<0.3?0:3),'e<sup>1/T</sup>: the gap of 1, divided by T')+RD.stat('Top word','cat','at every T > 0');
    el.dataset.p=q.map(v=>f(v,3)).join(',');el.dataset.h=f(H,3);
  }
  if($('rd-temp')){$('rd-temp-t').addEventListener('input',temp);temp();RD.onAdv(temp);RD.onAdvResize(temp)}
})();
