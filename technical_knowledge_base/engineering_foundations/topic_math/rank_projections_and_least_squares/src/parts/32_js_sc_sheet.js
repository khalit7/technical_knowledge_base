// ---- The three 3D stages: the sheet of reachable scores (section 1), a third column (section 2), the closest point (section 4) ----
// Every point is computed from W's columns (1, 0, 1) and (0, 1, -2); nothing is typed in twice. Renderer: 25_js_s3.js.
(function(){
  if(!window.S3||!document.getElementById('stg-rk-sp'))return;
  const c1=[1,0,1],c2=[0,1,-2],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b)=>a.map((v,i)=>v+b[i]),sc=(a,k)=>a.map(v=>v*k),mixOf=(a,b)=>add(sc(c1,a),sc(c2,b)),ln=a=>Math.sqrt(dot(a,a)),un=a=>sc(a,1/ln(a));
  const q1=un([1,0,1]),q2=un([1,1,-1]);                     // two directions at a right angle inside the sheet
  const ease=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a)));

  // ---- sections 1 and 2: cat to the right, dog to the back, sat up
  const S=1,O=[0,2.35,0],P3=s=>[O[0]+s[0]*S,O[1]+s[2]*S,O[2]-s[1]*S],wv=s=>[s[0]*S,s[2]*S,-s[1]*S],Z=[0,0,0];
  function room(R,a){const P=R.P;[['cat',[1,0,0],3],['dog',[0,1,0],2.9],['sat',[0,0,1],2.3]].forEach(([n,d,L])=>{R.line([P3(sc(d,-L*.8)),P3(sc(d,L))],{c:P.mute,w:1.2,a,head:6});R.label(P3(sc(d,L*1.07)),n+"'s score",{fs:12.5,c:P.mute,a,dx:n==='dog'?26:0,dy:n==='dog'?13:0})})}
  function sheet(R,a){const P=R.P,L=2.3,u=sc(wv(q1),2*L),v=sc(wv(q2),2*L),o=P3(add(sc(q1,-L),sc(q2,-L)));R.glass(o,u,v,{c:P.c3,a,nu:6,nv:6,th:.02})}
  function arrow(R,to,c,label,o){o=o||{};const a=o.a===undefined?1:o.a;if(a<=0)return;R.line([P3(o.from||Z),P3(to)],{c,w:o.w||3,head:9,a,dash:o.dash});if(label)R.label(P3(to),label,{fs:12.5,b:1,c,al:o.al||'left',dx:o.dx===undefined?8:o.dx,dy:o.dy||0,a})}
  const RCP=[];for(let a=-2;a<=2;a++)for(let b=-1;b<=1;b++){const p=mixOf(a,b);if(Math.abs(dot(p,q1))<2.25&&Math.abs(dot(p,q2))<2.25)RCP.push(p)};
  S3.stage({id:'stg-rk-sp',list:'sx-rk-sp',fig:'All mixes of two columns make a flat sheet; (0, 0, 1) is not on it',cam:[.78,.34],bounds:[[-2.5,.35,-2.5],[2.7,4.5,2.2]],aspect:.78,view:k=>k===4?{cam:[1.93,.26],bounds:[[-2.5,.35,-2.5],[2.5,4.5,2.5]]}:null,dur:1500,hold:4800,
    draw(R,k,e){const P=R.P;R.grid(-5,5,-5,5,.5);room(R,k===0?1:.6);R.ball(P3(Z),.06,{c:P.ink});
      if(k===0){R.label(P3(Z),'(0, 0, 0)',{fs:12.5,al:'left',dx:8,dy:26});return}
      const pa=k===3?e:k>3?1:0;if(pa>0)sheet(R,pa*.95);
      const ca=k===1?e:k===2?1:.55;arrow(R,c1,P.c1,k<3?'cats column (1, 0, 1)':k===3?'cats':'',{a:ca,dy:-6});arrow(R,c2,P.c4,k<3?'dogs column (0, 1, −2)':k===3?'dogs':'',{a:ca,dy:8});
      if(k===2){const t1=ease(e,0,.5),t2=ease(e,.5,1);arrow(R,sc(c1,1+t1),P.c1,t1>=1?'2 × cats':'',{w:2.4,dy:-8});if(t2>0)R.line([P3(sc(c1,2)),P3(add(sc(c1,2),sc(c2,t2)))],{c:P.c4,w:2.4,head:8});if(e>=.98){R.ball(P3(mixOf(2,1)),.1,{c:P.ink});R.label(P3(mixOf(2,1)),'(2, 1, 0)',{fs:13,b:1,al:'left',dx:10,dy:12})}}
      if(k>=3){RCP.forEach((p,i)=>R.ball(P3(p),.06,{c:P.c3,a:k===3?ease(e,i/20,i/20+.25):.5}));R.ball(P3(mixOf(2,1)),.09,{c:P.ink,a:k===3?1:.5});if(k===3)R.label(P3(mixOf(2,1)),'(2, 1, 0)',{fs:12.5,b:1,al:'left',dx:9,dy:12})}
      if(k===4){R.line([P3(Z),P3([0,0,e])],{c:P.c2,w:2.4,dash:[5,4]});R.ball(P3([0,0,1]),.13,{c:P.c2,a:e});R.label(P3([0,0,1]),'we want (0, 0, 1)',{fs:13,b:1,c:P.c2,al:'left',dx:13,dy:-6,a:e})}}});

  const bell=[2,1,0];
  S3.stage({id:'stg-rk-in',list:'sx-rk-in',fig:'A third column widens the reach only if it leaves the sheet',cam:[.78,.34],bounds:[[-2.5,.35,-2.5],[2.7,4.5,2.2]],aspect:.78,view:k=>k===2?{cam:[1.93,.26],bounds:[[-2.5,.35,-2.5],[2.5,4.5,2.5]]}:null,dur:1500,hold:5200,
    draw(R,k,e){const P=R.P;R.grid(-5,5,-5,5,.5);room(R,.6);sheet(R,.95);R.ball(P3(Z),.06,{c:P.ink});
      arrow(R,c1,P.c1,k===0?'cats column (1, 0, 1)':k===1?'cats':'',{a:k?.7:1,dy:-6});arrow(R,c2,P.c4,k===0?'dogs column (0, 1, −2)':'dogs',{a:k?.7:1,dy:8});
      if(k===1){R.line([P3(Z),P3(c2),P3(bell)],{c:P.mute,w:1.6,dash:[4,4],a:e});arrow(R,sc(bell,e),P.c5,e>=.98?'bell column (2, 1, 0): in the sheet':'',{w:3.6,dy:14})}
      if(k===2){arrow(R,[0,0,1.0*e],P.c2,e>=.98?'bell column (0, 0, 1): out of it':'',{w:3.6,dx:10,dy:-10});
        for(const d of[-1,1])for(const p of[[1,0],[-1,0],[1,1],[-1,-1]]){const b=mixOf(...p);R.line([P3(b),P3(add(b,[0,0,d*e]))],{c:P.c2,w:1.6,head:6,a:.7})}}}});

  // ---- section 4: the sheet turned level, so that "straight down" is down
  const b1=un([-1,-1,1]),b2=un([1,0,1]),up=un([-1,2,1]),K=2.6,Q=[-1.1,1.1,1.6],Wd=p=>[Q[0]+K*dot(p,b1),Q[1]+K*dot(p,up),Q[2]-K*dot(p,b2)];
  const s=[0,0,1],A=[[dot(c1,c1),dot(c1,c2)],[dot(c1,c2),dot(c2,c2)]],r=[dot(c1,s),dot(c2,s)],dt=A[0][0]*A[1][1]-A[0][1]*A[0][1],x=[(A[1][1]*r[0]-A[0][1]*r[1])/dt,(A[0][0]*r[1]-A[0][1]*r[0])/dt],foot=mixOf(...x),tr=mixOf(0,-.5);
  S3.stage({id:'stg-rk-pj',list:'sx-rk-pj',fig:'The closest point is straight below',cam:[.42,.4],bounds:[[-2.4,.35,-2.1],[2.4,2.7,2.2]],aspect:.66,dur:1500,hold:4800,
    draw(R,k,e){const P=R.P,L0=-.55,L1=1.5,M0=-.55,M1=1.45,o=Wd(add(sc(b1,L0),sc(b2,M0))),u=Wd(add(sc(b1,L1),sc(b2,M0))).map((v,i)=>v-o[i]),v=Wd(add(sc(b1,L0),sc(b2,M1))).map((t,i)=>t-o[i]);
      R.grid(-5,5,-5,5,.5);R.glass(o,u,v,{c:P.c3,a:.95,nu:6,nv:6,th:.02});R.ball(Wd(Z),.05,{c:P.ink});R.label(Wd(Z),'(0, 0, 0)',{fs:12,c:P.mute,dy:15,dx:-4,al:'right'});
      const a=k===0?1:.6;R.line([Wd(Z),Wd(c1)],{c:P.c1,w:2.6,head:8,a});R.label(Wd(sc(c1,.8)),'cats column',{fs:12.5,b:1,c:P.c1,al:'right',dx:-10,a});
      R.line([Wd(Z),Wd(sc(c2,-.6))],{c:P.c4,w:2.6,head:8,a});R.label(Wd(sc(c2,-.4)),'minus the dogs column',{fs:12.5,b:1,c:P.c4,al:'left',dx:0,dy:32,a,wide:1});
      R.ball(Wd(s),.1,{c:P.c2});R.label(Wd(s),'we want (0, 0, 1)',{fs:13,b:1,c:P.c2,dy:-15});
      if(k===1){R.ball(Wd(tr),.08,{c:P.c6});R.label(Wd(tr),'(0, −½, 1)',{fs:12.5,b:1,c:P.c6,al:'left',dx:10,dy:-4});R.line([Wd(tr),Wd(tr.map((q,i)=>q+(s[i]-q)*e))],{c:P.c6,w:2.6,head:7});if(e>.95)R.label(Wd(tr.map((q,i)=>(q+s[i])/2)),'0.5',{fs:12.5,b:1,c:P.c6,al:'left',dx:9,dy:-8})}
      if(k>=2){if(k===2)R.line([Wd(s),Wd(s.map((q,i)=>q+(foot[i]-q)*e))],{c:P.acc,w:2.6,dash:[5,4]});const f=k===2?ease(e,.8,1):1;R.ball(Wd(foot),.09,{c:P.ink,a:f});R.label(Wd(foot),'(1/6, −1/3, 5/6)',{fs:13,b:1,al:'left',dx:11,dy:16,a:f})}
      if(k===3){R.line([Wd(foot),Wd(foot.map((q,i)=>q+(s[i]-q)*e))],{c:P.acc,w:3.4,head:8});if(e>.95)R.label(Wd(foot.map((q,i)=>(q+s[i])/2)),'error, length 0.408',{fs:12.5,b:1,c:P.acc,al:'left',dx:11,dy:-4});
        const h=.1;for(const d of[b1,b2]){const g=sc(d,-h),w=sc(up,h);R.line([Wd(add(foot,g)),Wd(add(add(foot,g),w)),Wd(add(foot,w))],{c:P.ink,w:1.5,a:e})}}}});
})();
