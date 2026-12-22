// ---- Reading, Kafka: keys to partitions (Kafka's real murmur2 partitioner), partitions to the consumers of a group ----
// murmur2 is a port of org.apache.kafka.common.utils.Utils.murmur2; it reproduces the six test vectors in Kafka's UtilsTest
// (checked in src/recompute.py and src/check_sim.mjs). Partition = toPositive(murmur2(key bytes)) % partitions.
(function(){
  function murmur2(str){const d=new TextEncoder().encode(str);const len=d.length,m=0x5bd1e995;let h=(0x9747b28c^len)|0;const l4=len>>2;
    for(let i=0;i<l4;i++){const j=i*4;let k=(d[j]|(d[j+1]<<8)|(d[j+2]<<16)|(d[j+3]<<24));k=Math.imul(k,m);k^=k>>>24;k=Math.imul(k,m);h=Math.imul(h,m);h^=k}
    const t=len&~3;switch(len%4){case 3:h^=d[t+2]<<16;case 2:h^=d[t+1]<<8;case 1:h^=d[t];h=Math.imul(h,m)}
    h^=h>>>13;h=Math.imul(h,m);h^=h>>>15;return h|0}
  window.KMURMUR=murmur2;
  const box=document.getElementById('rd-pt-svg');if(!box)return;
  const out=document.getElementById('rd-pt-out'),pS=document.getElementById('rd-pt-p');
  // the 12 events of the run keys (src/runs/l8_keys.json), keyed by user id, in the order they were sent
  const seq=['1','4','1','2','7','4','1','2','2','7','4','1'],users=['1','2','4','7'],col={'1':'var(--c1)','2':'var(--c3)','4':'var(--c2)','7':'var(--c4)'};
  const at=(k,P)=>(murmur2(k)&0x7fffffff)%P;
  function draw(){const P=+pS.value;document.getElementById('rd-pt-pv').textContent=P;
    const lanes=[];for(let p=0;p<P;p++)lanes.push([]);const nth={};
    seq.forEach(k=>{nth[k]=(nth[k]||0)+1;lanes[at(k,P)].push({k:k,n:nth[k]})});
    const W=Math.max(280,RD.width(box)),lh=32,x0=86,H=P*lh+6,cw=Math.min(46,(W-x0-4)/Math.max(6,...lanes.map(l=>l.length)));let b='';
    lanes.forEach((l,p)=>{const y=4+p*lh;b+='<rect x="0" y="'+y+'" width="'+(W-1)+'" height="'+(lh-5)+'" rx="5" fill="var(--soft)" stroke="var(--line)"/>'+RD.t(8,y+18,'partition '+p,{fs:11.5,w:600});
      if(!l.length)b+=RD.t(x0+6,y+18,'empty',{fs:11,fill:'var(--mute)'});
      l.forEach((m,o)=>{const x=x0+o*cw;b+='<rect x="'+x+'" y="'+(y+3)+'" width="'+(cw-3)+'" height="'+(lh-11)+'" rx="4" fill="'+col[m.k]+'"/>'+RD.t(x+(cw-3)/2,y+18,m.k+'abcd'[m.n-1],{fs:11.5,a:'middle',fill:'#fff',w:700})})});
    box.innerHTML=RD.svg(W,H,b,'Twelve events placed in '+P+' partitions by key');
    const moved=users.filter(u=>at(u,P)!==at(u,3)),E=lanes.filter(l=>!l.length).length;
    out.innerHTML='<p class="small">'+users.map(u=>'<b style="color:'+col[u]+'">user '+u+'</b> in partition '+at(u,P)).join('; ')+'. '+(P===3?'':moved.length?'Against 3 partitions, moved: user '+moved.join(', user ')+'. ':'Against 3 partitions, no user moved. ')+(E?E+' partition'+(E>1?'s are':' is')+' empty: four keys are few; a real topic has thousands.':'')+'</p>'}
  pS.addEventListener('input',draw);RD.onRender(draw);RD.onResize(draw);
})();
