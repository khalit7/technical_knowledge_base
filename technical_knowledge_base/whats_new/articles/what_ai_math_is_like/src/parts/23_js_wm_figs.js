// Reading-tab figures: the hero tower, the NTT multiplication (step animation), the d = 5 recovery (step animation) and
// the saved-against-wasted chart. Numbers come from window.ARTICLE.der (src/recompute.py); the NTT is also computed here.
(function(){
  const $=id=>document.getElementById(id),t=RD.t,D=(window.ARTICLE||{}).der;if(!D)return;
  const W=el=>Math.min(640,RD.width(el)),AN=[];

  // ---- hero: the tower ----
  function hero(){const el=$('wm-hero-svg');if(!el)return;const w=W(el),narrow=w<470;
    const L=[['Recurse: each axis becomes a bucket of axes','amplification, 2021','new'],
      ['Three shears tensored in a cube','tensoring','new'],
      ['Typed pairs swapped via centre and side wires','1981, 2006, 2014','new'],
      ['Batched butterflies as Walsh transforms','Walsh, 1923','old'],
      ['Prime-length FFTs by Rader and Bluestein','1968, 1970','old'],
      ['One FFT as many small ones on distinct primes','Good, 1958','old'],
      ['Multiplication as a convolution, done by FFT','1965, 1971','old'],
      ['Harvey and van der Hoeven framework','2019','base']];
    const bh=narrow?40:34,gap=5,x0=8,bw=w-16;let s='',y=6;
    L.forEach((l,i)=>{const nw=l[2]==='new',base=l[2]==='base';const inset=nw?0:base?0:0;
      const fill=nw?'var(--c2)':base?'var(--soft)':'var(--c1)',op=nw?.16:base?1:.12;
      s+='<rect x="'+(x0+inset)+'" y="'+y+'" width="'+(bw-2*inset)+'" height="'+bh+'" rx="8" fill="'+fill+'" fill-opacity="'+op+'" stroke="'+(nw?'var(--c2)':'var(--line)')+'"/>';
      if(narrow){s+=t(x0+10,y+16,l[0],{fs:12,w:600});s+=t(x0+10,y+32,l[1],{fs:11.5,fill:'var(--mute)'})}
      else{s+=t(x0+12,y+bh/2+4,l[0],{fs:12.5,w:600});s+=t(x0+bw-10,y+bh/2+4,l[1],{fs:12,fill:'var(--mute)',a:'end'})}
      y+=bh+gap});
    // bracket labels
    if(narrow){s+=t(w/2,y+14,'top three: the 2026 construction',{a:'middle',fs:12,fill:'var(--mute)'})+t(w/2,y+30,'lower four: the classic route',{a:'middle',fs:12,fill:'var(--mute)'});y+=16}
    else s+=t(w/2,y+14,'top three: the 2026 construction · lower four: the classic route',{a:'middle',fs:12,fill:'var(--mute)'});
    el.innerHTML=RD.svg(w,y+22,s,'A stack of eight layers: the 2019 framework at the bottom, four classic layers, and three new layers on top');}

  // ---- Fig. 1: the NTT multiplication ----
  const N=D.ntt,P=N.p;
  const ntt=(a,g)=>a.map((_,i)=>a.reduce((s,x,j)=>{let r=1,b=g,e=(i*j)%8;while(e){if(e&1)r=r*b%P;b=b*b%P;e>>=1}return (s+x*r)%P},0));
  // recompute in the browser and compare with the recorded numbers
  const A=ntt(N.a,N.g),B=ntt(N.b,N.g),C=A.map((x,i)=>x*B[i]%P),CV=ntt(C,N.ginv).map(x=>x*N.linv%P);
  const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
  window.WM_NTT_OK=same(A,N.A)&&same(B,N.B)&&same(C,N.C)&&same(CV,N.conv);
  const NAMES=['Split into digits','Transform both (mod 337)','Multiply point by point','Transform back','Carry'];
  function ntDraw(i){const el=$('wm-ntt-svg');if(!el)return;const w=W(el);
    const lab=w<470?56:92,cw=Math.min(52,Math.floor((w-lab-16)/8)),ch=26,x0=lab+6;let s='',y=8;
    function row(name,vals,on,cls,col){s+=t(4,y+ch/2+4,name,{fs:12,fill:on?'var(--ink)':'var(--mute)',w:on?600:400});
      vals.forEach((v,k)=>{const x=x0+k*cw;s+='<rect'+(cls?' class="'+cls+'"':'')+' x="'+x+'" y="'+y+'" width="'+(cw-3)+'" height="'+ch+'" rx="5" fill="'+(on?col:'none')+'" fill-opacity="'+(on?.18:0)+'" stroke="'+(on?col:'var(--line)')+'" stroke-dasharray="'+(on?'0':'4 3')+'"/>';
        if(on)s+=t(x+(cw-3)/2,y+ch/2+4,String(v),{a:'middle',fs:12,w:600})});y+=ch+8}
    const st=k=>i>=k;
    row('1234',N.a,true,'','var(--c1)');row('5678',N.b,true,'','var(--c1)');
    y+=2;s+=t(4,y+6,'transform: evaluate at powers of 85',{fs:11.5,fill:'var(--mute)'});y+=12;
    row(w<470?'T(1234)':'NTT 1234',A,st(1),i===1?'rd-new':'','var(--c3)');row(w<470?'T(5678)':'NTT 5678',B,st(1),i===1?'rd-new':'','var(--c3)');
    row('product',C,st(2),i===2?'rd-new':'','var(--c2)');
    row(w<470?'inverse':'inverse NTT',CV,st(3),i===3?'rd-new':'','var(--c4)');
    // carries
    const dig=[];let c=0;N.conv.forEach(v=>{const z=v+c;dig.push(z%10);c=Math.floor(z/10)});
    row('digits',dig,st(4),i===4?'rd-new':'','var(--good)');
    s+=t(4,y+10,i>=4?'read high to low: 7006652 = 1234 × 5678':'columns: digit position 0 (ones) to 7',{fs:12,fill:i>=4?'var(--ink)':'var(--mute)',w:i>=4?600:400});
    el.innerHTML=RD.svg(w,y+18,s,'Eight-wire number-theoretic transform of 1234 times 5678, step '+(i+1)+' of 5');
    $('wm-ntt-cap').textContent='Step '+(i+1)+' of 5: '+NAMES[i]+'.'}
  if($('wm-ntt'))AN.push(RD.anim({card:'wm-ntt',ctl:'wm-ntt-ctl',n:5,draw:ntDraw,ms:4200,label:'Multiplication step',list:'sx-ntt'}));

  // ---- Fig. 2: recovering direction 123 ----
  const R=D.rec,RN=['Gather into centre wires','Combine c1 + c2 + c3 − c*','Halve and subtract the sides'];
  function recDraw(i){const el=$('wm-rec-svg');if(!el)return;const w=W(el);
    const lab=38,cw=Math.min(50,Math.floor((w-lab-10)/10)),ch=24,x0=lab+4;let s='',y=22;
    const ic={3:'var(--c2)',2:'var(--c5)',1:'var(--mute)'};
    R.dirs.forEach((d,k)=>{const x=x0+k*cw+(cw-3)/2;s+='<text x="'+x+'" y="14" text-anchor="middle" font-size="12" font-weight="600" style="fill:'+ic[R.inter[k]]+'">'+d+'</text>'});
    const rows=['c1','c2','c3','c4','c5','c*'];
    rows.forEach(r=>{const act=i===0||['c1','c2','c3','c*'].includes(r);s+=t(2,y+ch/2+4,r.replace('c','c'),{fs:12,fill:act?'var(--ink)':'var(--mute)',w:600});
      R.member[r].forEach((v,k)=>{const x=x0+k*cw;s+='<rect x="'+x+'" y="'+y+'" width="'+(cw-3)+'" height="'+ch+'" rx="4" fill="'+(v?'var(--c1)':'none')+'" fill-opacity="'+(v?(act?.32:.1):0)+'" stroke="var(--line)"/>';if(v)s+=t(x+(cw-3)/2,y+ch/2+4,(r==='c*'&&i>=1)?'−1':'1',{a:'middle',fs:12,fill:act?'var(--ink)':'var(--mute)'})});y+=ch+4});
    y+=8;
    if(i>=1){s+=t(2,y+ch/2+4,'sum',{fs:12,w:600});
      R.twice.forEach((v,k)=>{const x=x0+k*cw;s+='<rect class="'+(i===1?'rd-new':'')+'" x="'+x+'" y="'+y+'" width="'+(cw-3)+'" height="'+ch+'" rx="4" fill="'+ic[R.inter[k]]+'" fill-opacity="'+(v?.25:.05)+'" stroke="'+ic[R.inter[k]]+'"/>'+t(x+(cw-3)/2,y+ch/2+4,String(v),{a:'middle',fs:12,w:600})});}
    else s+=t(x0,y+ch/2+4,'6 wires now hold a mix of 10 values',{fs:12,fill:'var(--mute)'});
    y+=ch+8;
    if(i>=2){s+=t(2,y+ch/2+4,'result',{fs:12,w:600});
      R.twice.forEach((v,k)=>{const side=R.inter[k]===2?v/2:0,val=v/2-side;const x=x0+k*cw;
        s+='<rect class="rd-new" x="'+x+'" y="'+y+'" width="'+(cw-3)+'" height="'+ch+'" rx="4" fill="'+(val?'var(--c2)':'none')+'" fill-opacity="'+(val?.35:0)+'" stroke="'+ic[R.inter[k]]+'"/>'+t(x+(cw-3)/2,y+ch/2+4,String(val),{a:'middle',fs:12,w:600})});
      y+=ch+4;s+=t(x0,y+12,'½ × sum − ½ × (6 side wires) = X of 123 alone',{fs:12,fill:'var(--ink)'});y+=10}
    else s+=t(x0,y+ch/2+4,i===1?'½ of each one-shared direction still to remove':'',{fs:12,fill:'var(--mute)'});
    y+=ch;
    s+='<text x="'+x0+'" y="'+(y+6)+'" font-size="12" style="fill:var(--c2)">■ 3 shared</text><text x="'+(x0+90)+'" y="'+(y+6)+'" font-size="12" style="fill:var(--c5)">■ 2 shared</text><text x="'+(x0+180)+'" y="'+(y+6)+'" font-size="12" style="fill:var(--mute)">■ 1 shared</text>';
    el.innerHTML=RD.svg(w,y+12,s,'Membership of ten directions in six centre wires and the combination that recovers direction 123, step '+(i+1)+' of 3');
    $('wm-rec-cap').textContent='Step '+(i+1)+' of 3: '+RN[i]+'.'}
  if($('wm-rec'))AN.push(RD.anim({card:'wm-rec',ctl:'wm-rec-ctl',n:3,draw:recDraw,ms:4600,label:'Recovery step',list:'sx-rec'}));

  // ---- Fig. 3: saved over wasted ----
  function count(){const el=$('wm-count-svg');if(!el)return;const w=W(el),h=230,ml=38,mr=12,mt=12,mb=34;
    const G=D.gad.filter(r=>r.h<=40),xs=h=>ml+(h-8)/(40-8)*(w-ml-mr),ymax=6.5,ys=v=>mt+(1-Math.min(v,ymax)/ymax)*(h-mt-mb);
    let s='';for(let v=0;v<=6;v++){s+='<line x1="'+ml+'" x2="'+(w-mr)+'" y1="'+ys(v)+'" y2="'+ys(v)+'" stroke="var(--line)" stroke-width="'+(v===1?1.6:.6)+'"'+(v===1?' stroke-dasharray="5 3"':'')+'/>'+t(ml-6,ys(v)+4,String(v),{a:'end',fs:11})}
    [8,16,22,30,40].forEach(x=>{s+=t(xs(x),h-mb+16,String(x),{a:'middle',fs:11})});s+=t((ml+w-mr)/2,h-4,'axes h',{a:'middle',fs:12,fill:'var(--mute)'});
    const line=(f,col)=>'<path d="'+G.map((r,k)=>(k?'L':'M')+xs(r.h).toFixed(1)+' '+ys(f(r)).toFixed(1)).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="2.4"/>';
    s+=line(r=>r.baby_saved/r.baby_lost,'var(--c1)')+line(r=>r.main_saved/r.main_lost,'var(--c2)');
    s+='<circle cx="'+xs(D.baby_x)+'" cy="'+ys(1)+'" r="4" fill="var(--c1)"/><circle cx="'+xs(D.main_x)+'" cy="'+ys(1)+'" r="4" fill="var(--c2)"/>';
    [[D.baby_x,'var(--c1)'],[D.main_x,'var(--c2)']].forEach(([x,c])=>{s+='<line x1="'+xs(x)+'" x2="'+xs(x)+'" y1="'+ys(1)+'" y2="'+ys(0)+'" stroke="'+c+'" stroke-dasharray="3 3"/>'});
    s+=t(xs(9),ys(6)+4,'one shear saves from h = '+D.baby_x,{fs:12,fill:'var(--c1)',w:600})+t(xs(9),ys(5.2)+4,'three-shear cube saves from h = '+D.main_x,{fs:12,fill:'var(--c2)',w:600});
    s+=t(w-mr-4,ys(1)+16,'1 = break-even',{a:'end',fs:11.5,fill:'var(--mute)'});
    el.innerHTML=RD.svg(w,h,s,'Ratio of saved to wasted slice calls against axes h for one shear and the three-shear cube; crossings at h 10 and 22');}

  function all(){hero();count()}
  RD.onRender(all);RD.onResize(()=>{all();AN.forEach(a=>a.redraw())});all();
})();
