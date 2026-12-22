// ---- The 3D stage of section 7: the height x'Sx over the plane, for four symmetric matrices. Every height is computed. Renderer: 25_js_s3.js ----
(function(){
  if(!window.S3||!document.getElementById('stg-eg-pd'))return;const r5=Math.sqrt(5),h=Math.SQRT1_2;
  const F=[{S:[[1,0],[0,3]],l:[1,3],v:[[1,0],[0,1]]},{S:[[2,-2],[-2,5]],l:[1,6],v:[[2/r5,1/r5],[-1/r5,2/r5]]},{S:[[1,-1],[-1,1]],l:[0,2],v:[[h,h],[h,-h]]},{S:[[1,2],[2,1]],l:[3,-1],v:[[h,h],[h,-h]]}];
  const H=(S,a,b)=>S[0][0]*a*a+2*S[0][1]*a*b+S[1][1]*b*b,K=2,U=.55,Y0=1.35,N=12,M=5;             // floor units per 1 of x, height units, height of 0, rings
  const pt=(a,b,y)=>[a*K,Y0+y*U,-b*K];
  // a round patch of the surface: rings of equal height would hide the shape, so rings of equal distance from 0
  S3.stage({id:'stg-eg-pd',list:'sx-eg-pd',fig:'Height above the floor',cam:[.62,.5],bounds:[[-2.2,0,-2.2],[2.2,4.9,2.2]],aspect:.8,dur:1300,hold:5200,
    draw(R,k,e){const P=R.P,f=F[k],g=F[Math.max(0,k-1)],t=k?e:1,y=(a,b)=>H(g.S,a,b)*(1-t)+H(f.S,a,b)*t;R.grid(-3.5,3.5,-3.5,3.5,.5);
      for(let i=0;i<M;i++)for(let j=0;j<2*N;j++){const q=(u,w)=>{const s=u/M,an=w*Math.PI/N;return pt(s*Math.cos(an),s*Math.sin(an),y(s*Math.cos(an),s*Math.sin(an)))},m=y((i+.5)/M*Math.cos((j+.5)*Math.PI/N),(i+.5)/M*Math.sin((j+.5)*Math.PI/N));
        R.quad([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],{fill:S3.mix(P.paper,m<-1e-9?P.c4:P.c3,.18+.5*Math.min(1,Math.abs(m)/4)),fa:.82,ea:.22,lw:.7})}
      R.line([pt(-1.12,0,-Y0/U),pt(1.12,0,-Y0/U)],{c:P.mute,w:1.2,head:6});R.line([pt(0,-1.12,-Y0/U),pt(0,1.12,-Y0/U)],{c:P.mute,w:1.2,head:6});R.label(pt(1.2,0,-Y0/U),'a',{fs:13,c:P.mute,b:1});R.label(pt(0,1.2,-Y0/U),'b',{fs:13,c:P.mute,b:1});
      const a=k?S3.cl((e-.6)/.4,0,1):1;[[0,P.c1],[1,P.c2]].forEach(([i,c])=>{const v=f.v[i],p=[];for(let s=-1;s<=1.001;s+=.08)p.push(pt(s*v[0],s*v[1],f.l[i]*s*s));R.line(p,{c,w:4,a,top:true});const z=i===0||f.l[i]<0?1:-1,w=pt(z*v[0]*1.04,z*v[1]*1.04,f.l[i]);R.label(w,'λ = '+(f.l[i]<0?'−':'')+Math.abs(f.l[i]),{fs:13.5,b:1,c,a,dy:f.l[i]<0?18:f.l[i]?-13:16})});
      R.ball(pt(0,0,0),.06,{c:P.ink,top:true})}});
})();
