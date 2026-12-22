// The Advanced tab's figures (A1 to A3), from lesson 16's page: the null distribution of the coin, power, sign flips, many tests, the peeking table.
window.ST=window.ST||{};ST.pct=(v,d)=>v==null?'n/a':(100*v).toFixed(d==null?1:d)+'%';
(function(){
  const T=RD.t,F=(v,d)=>(+v).toFixed(d);
  const ln=(x1,y1,x2,y2,st)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" style="'+st+'"/>';
  const rc=(x,y,w,h,st)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" style="'+st+'"/>';
  const path=(pts,st)=>'<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('')+'" style="'+st+'"/>';
  // standard normal CDF (Abramowitz and Stegun 7.1.26 on erf, error below 2e-7)
  const Phi=x=>{const z=Math.abs(x)/Math.SQRT2,t=1/(1+0.3275911*z),e=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-0.284496736)*t+0.254829592)*t*Math.exp(-z*z);return x>=0?0.5*(1+e):0.5*(1-e)};
  const npdf=x=>Math.exp(-0.5*x*x)/Math.sqrt(2*Math.PI);
  // text with a halo in the panel colour, so a reference line behind it does not cut through it
  const TH=(x,y,t,o)=>RD.t(x,y,t,o).replace('<text ','<text style="paint-order:stroke;stroke:var(--soft);stroke-width:4px;stroke-linejoin:round" ');
  const reg=(id,f)=>{const el=document.getElementById(id);if(!el)return null;const go=()=>f(el);RD.onAdv(go);RD.onAdvResize(go);go();return go};

  // ---- section 7: the null distribution of heads in 10 fair flips ----
  reg('rd-null-svg',el=>{
    const W=RD.width(el),nar=W<480,H=nar?206:190,L=12,R=12,Tp=nar?40:22,B=34,pw=W-L-R,ph=H-Tp-B,C=[1,10,45,120,210,252,210,120,45,10,1],bw=pw/11;
    const Y=v=>Tp+ph-v/252*ph;let s='';
    C.forEach((c,k)=>{const tail=k>=9||k<=1,x=L+k*bw;s+=rc(x+2,Y(c),bw-4,Tp+ph-Y(c),'fill:'+(tail?'var(--c2)':'var(--dim)'));
      if(W>=480||tail||k===5)s+=T(x+bw/2,Y(c)-4,c+(W>=480?'':''),{fs:10.5,a:'middle',fill:tail?'var(--c2)':'var(--mute)'});
      s+=T(x+bw/2,Tp+ph+14,String(k),{fs:10.5,a:'middle',fill:'var(--mute)',w:k===9?700:400})});
    s+=T(L+9.5*bw,Tp+ph+28,'observed: 9',{fs:11,a:'middle',fill:'var(--c2)',w:600});
    s+=T(L+2,nar?12:Tp-8,'ways out of 1,024',{fs:11,fill:'var(--mute)'})+T(nar?L+2:W-R,nar?27:Tp-8,'orange: as extreme as 9, total 22',{fs:11,a:nar?'start':'end',fill:'var(--c2)'});
    el.innerHTML=RD.svg(W,H,s,'Binomial distribution of heads in ten fair flips with both tails shaded');
  });

  // ---- section 7: power of a two-sided z-test for a half-standard-deviation shift ----
  (function(){const el=document.getElementById('rd-pow-svg'),sl=document.getElementById('rd-pow-n');if(!el||!sl)return;
    function draw(){const n=+sl.value,d=0.5,sh=d*Math.sqrt(n),z=1.959964,pow=Phi(sh-z)+Phi(-sh-z);document.getElementById('rd-pow-nv').textContent=n;
      const W=RD.width(el),H=200,L=12,R=12,Tp=14,B=30,pw=W-L-R,ph=H-Tp-B,lo=-4,hi=9,X=v=>L+(v-lo)/(hi-lo)*pw,Y=v=>Tp+ph-v/0.42*ph;let s='';
      const area=(f,a,b,st)=>{const p=[[X(a),Y(0)]];for(let j=0;j<=80;j++){const v=a+(b-a)*j/80;p.push([X(v),Y(f(v))])}p.push([X(b),Y(0)]);return path(p,st)};
      const f0=v=>npdf(v),f1=v=>npdf(v-sh);
      s+=area(f1,z,hi,'fill:var(--c1);opacity:.35;stroke:none')+area(f1,lo,-z,'fill:var(--c1);opacity:.35;stroke:none')+area(f0,z,hi,'fill:var(--c2);opacity:.6;stroke:none')+area(f0,lo,-z,'fill:var(--c2);opacity:.6;stroke:none');
      const cv=(f,st)=>{const p=[];for(let j=0;j<=260;j++){const v=lo+(hi-lo)*j/260;p.push([X(v),Y(f(v))])}return path(p,st)};
      s+=cv(f0,'fill:none;stroke:var(--mute);stroke-width:1.8')+cv(f1,'fill:none;stroke:var(--c1);stroke-width:2.2');
      [-z,z].forEach(v=>{s+=ln(X(v),Tp,X(v),Tp+ph,'stroke:var(--ink);stroke-dasharray:3 3')});
      s+=ln(L,Y(0),W-R,Y(0),'stroke:var(--mute)');[-4,-2,0,2,4,6,8].forEach(v=>{s+=T(X(v),H-B+14,String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})});
      s+=T(X(0),Y(0.4)-2,'no effect',{fs:11,a:'middle',fill:'var(--mute)'})+T(X(sh)>W*0.6?Math.min(X(sh),W-R-30):Math.max(X(sh)+20,X(1.96)+6),Y(0.4)-2,'shift 0.5σ × √n = '+F(sh,2),{fs:11,a:X(sh)>W*0.6?'end':'start',fill:'var(--c1)'});
      if(W>=520)s+=T(X(-z)-4,Tp+12,'reject beyond ±1.96',{fs:11,a:'end'});
      s+=T(L+pw/2,H-2,'test statistic z',{fs:10.5,a:'middle',fill:'var(--mute)'});
      el.innerHTML=RD.svg(W,H,s,'Null and alternative distributions of the z statistic with the rejection regions shaded');
      document.getElementById('rd-pow-cnt').innerHTML=RD.stat('n',n,'observations')+RD.stat('power',F(100*pow,1)+'%','blue area beyond the lines')+RD.stat('false-positive rate','5.0%','orange area, set by α')+RD.stat('80% power needs','n = 32','31.4 rounded up');
    }
    sl.addEventListener('input',draw);RD.onAdv(draw);RD.onAdvResize(draw);draw();})();

  // ---- section 8: the sign-flip permutation distribution of eight differences ----
  reg('rd-perm-svg',el=>{
    const d=SD.ex.perm,obs=d.reduce((a,b)=>a+b,0)/d.length,ms=[];
    for(let m=0;m<256;m++){let t=0;for(let i=0;i<8;i++)t+=((m>>i)&1?-1:1)*d[i];ms.push(t/8)}
    const W=RD.width(el),bwid=0.02,bins={};ms.forEach(v=>{const b=Math.round(v/bwid);(bins[b]=bins[b]||[]).push(v)});
    const mxc=Math.max(...Object.values(bins).map(a=>a.length)),r=W<480?2.2:2.8,H=Math.max(150,mxc*(2*r+1)+60),L=12,R=12,Tp=20,B=30,pw=W-L-R,ph=H-Tp-B,lo=-0.24,hi=0.24;
    const X=v=>L+(v-lo)/(hi-lo)*pw;let s='',ext=0;
    Object.keys(bins).forEach(b=>{bins[b].sort((p,q)=>Math.abs(p)-Math.abs(q)).forEach((v,j)=>{const e=Math.abs(v)>=Math.abs(obs)-1e-12;if(e)ext++;s+='<circle cx="'+X(b*bwid).toFixed(1)+'" cy="'+(Tp+ph-r-j*(2*r+1)).toFixed(1)+'" r="'+r+'" style="fill:'+(e?'var(--c2)':'var(--dim)')+'"/>'})});
    [-obs,obs].forEach(v=>{s+=ln(X(v),Tp,X(v),Tp+ph,'stroke:var(--c2);stroke-dasharray:3 3')});
    s+=T(X(obs)+4,Tp-6,'observed '+F(obs,4),{fs:11,fill:'var(--c2)',a:X(obs)>W*0.7?'end':'start'})+T(L,Tp-6,ext+' of 256 as extreme',{fs:11,w:600});
    s+=ln(L,Tp+ph,W-R,Tp+ph,'stroke:var(--mute)');[-0.2,-0.1,0,0.1,0.2].forEach(v=>{s+=T(X(v),H-B+14,String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})});
    s+=T(L+pw/2,H-2,'mean difference under one sign pattern',{fs:10.5,a:'middle',fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Dot plot of the 256 sign-flip means with the observed mean marked');
  });

  // ---- section 9: ten sorted p-values against Bonferroni, Holm and Benjamini-Hochberg thresholds ----
  reg('rd-bh-svg',el=>{
    const pv=SD.ex.pv.slice().sort((a,b)=>a-b),m=pv.length,a=0.05,W=RD.width(el),H=230,L=46,R=14,Tp=12,B=34,pw=W-L-R,ph=H-Tp-B,lo=Math.log10(0.0005),hi=0;
    const X=k=>L+(k-0.5)/m*pw,Y=v=>Tp+(hi-Math.log10(v))/(hi-lo)*ph;let s='';
    [0.001,0.01,0.1,1].forEach(v=>{s+=ln(L,Y(v),W-R,Y(v),'stroke:var(--line)')+T(L-4,Y(v)+4,String(v),{fs:10.5,a:'end',fill:'var(--mute)'})});
    let bh=0;pv.forEach((p,i)=>{if(p<=(i+1)*a/m)bh=i+1});
    const thr=(f,st)=>{const p=[];for(let k=1;k<=m;k++){p.push([X(k)-pw/m/2,Y(f(k))]);p.push([X(k)+pw/m/2,Y(f(k))])}return path(p,st)};
    s+=thr(()=>a,'fill:none;stroke:var(--mute);stroke-width:1.5')+thr(()=>a/m,'fill:none;stroke:var(--c4);stroke-width:1.5')+thr(k=>a/(m-k+1),'fill:none;stroke:var(--c3);stroke-width:1.8;stroke-dasharray:5 3')+thr(k=>k*a/m,'fill:none;stroke:var(--c1);stroke-width:2');
    pv.forEach((p,i)=>{s+='<circle cx="'+X(i+1).toFixed(1)+'" cy="'+Y(p).toFixed(1)+'" r="4.5" style="fill:'+(i<bh?'var(--c1)':'var(--bg)')+';stroke:var(--ink);stroke-width:1.3"/>';s+=T(X(i+1),H-B+14,String(i+1),{fs:10.5,a:'middle',fill:'var(--mute)'})});
    s+=T(X(m)+pw/m/2,Y(a)-5,'uncorrected 0.05',{fs:11,a:'end',fill:'var(--mute)'})+T(X(m)+pw/m/2,Y(a/m)+14,'Bonferroni 0.005',{fs:11,a:'end',fill:'var(--c4)'});
    s+=T(X(1.6),Y(0.026),'BH k×0.005',{fs:11,fill:'var(--c1)',w:600})+T(X(7),Y(a/(m-7+1))+15,'Holm 0.05/(11−k)',{fs:11,fill:'var(--c3)'});
    s+=T(L+pw/2,H-2,W<520?'rank k; filled: rejected by BH':'rank k of the sorted p-value; filled: rejected by Benjamini-Hochberg',{fs:10.5,a:'middle',fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H,s,'Sorted p-values against the uncorrected, Bonferroni, Holm and Benjamini-Hochberg thresholds');
  });

  // ---- the peeking table (SD.peek from sims.py) ----
  (function(){const t=document.getElementById('rd-peek-tab');if(!t)return;const P=SD.peek.rate;
    t.innerHTML='<tr><th>Looks, equally spaced up to n = 100</th>'+Object.keys(P).map(k=>'<th class="num">'+k+'</th>').join('')+'</tr><tr><td>False-positive rate</td>'+Object.keys(P).map(k=>'<td class="num">'+ST.pct(P[k])+'</td>').join('')+'</tr>'})();
})();
