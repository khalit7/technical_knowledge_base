// Lesson 5 Reading figures (window.L5 from src/lesson5/): the robin pair, counting pairs of votes, the prevalence widget,
// HelpSteer2 coherence shares, agreement intervals, MT-Bench splits. Drawn at the measured width; every number is also in the caption.
(function(){
const D=window.L5;if(!D||!window.RD)return;
const $=id=>document.getElementById(id),E=RD.esc,T=RD.t;
const f3=x=>(x<0?'\u2212':'')+Math.abs(x).toFixed(3),pc=(x,k)=>(100*x).toFixed(k===undefined?1:k)+'%';
// ---- section 1: the pair, shared opening in grey
function pair(){const el=$('hl-pair');if(!el)return;const p=D.robin_pair,a=p.robin_dpo,b=p.robin_grpo;let k=0;while(k<a.length&&a[k]===b[k])k++;
  while(k>0&&a[k-1]!==' '&&a[k-1]!=='\n')k--;
  const box=(nm,t)=>'<div style="margin:6px 0"><b>'+nm+'</b><span class="hl-tag">rule: pass</span><div class="hl-story"><span class="same">'+E(t.slice(0,k))+'</span>'+E(t.slice(k))+'</div></div>';
  el.innerHTML='<div class="small"><b>Request:</b> Words: '+p.words.join(', ')+'</div>'+box('A: robin-dpo',a)+box('B: robin-grpo',b)}
// ---- section 3: three vote patterns, pairs drawn as arcs
function pairs(){const el=$('hl-pairs');if(!el)return;const w=RD.width(el),P=[['AAA',12],['AAB',12],['ABT',10]];
  const col={A:'var(--c1)',B:'var(--c6)',T:'var(--mute)'},cw=w/3,H=176;let b='';
  P.forEach(([v,cnt],i)=>{const cx=cw*i+cw/2,pts=[[cx,40],[cx-cw*0.3,128],[cx+cw*0.3,128]];let ag=0;
    for(let x=0;x<3;x++)for(let y=x+1;y<3;y++){const m=v[x]===v[y];ag+=m;b+='<line x1="'+pts[x][0]+'" y1="'+pts[x][1]+'" x2="'+pts[y][0]+'" y2="'+pts[y][1]+'" stroke="'+(m?'var(--good)':'var(--bad)')+'" stroke-width="'+(m?3.5:2)+'"'+(m?'':' stroke-dasharray="5 4"')+'/>'}
    pts.forEach((q,j)=>{b+='<circle cx="'+q[0]+'" cy="'+q[1]+'" r="15" fill="var(--card)" stroke="'+col[v[j]]+'" stroke-width="2.5"/>'+T(q[0],q[1]+5,v[j]==='T'?'tie':v[j],{a:'middle',fs:13,w:700,fill:col[v[j]]})});
    b+=T(cx,166,ag+' of 3 pairs match',{a:'middle',fs:12.5,w:600})+T(cx,14,v.split('').join(', ').replace('T','tie')+' ('+cnt+' comparisons)',{a:'middle',fs:11.5,fill:'var(--mute)'})});
  el.innerHTML=RD.svg(w,H,b,'Pairs of votes on three comparisons')}
// ---- section 7: prevalence widget (two raters, 100 items, 5 disagreements each way; s items each called good)
function kap(s){const a=s-5,d=95-s,po=(a+d)/100,p=s/100,pe=p*p+(1-p)*(1-p);return{a,d,po,pe,k:(po-pe)/(1-pe)}}
function prev(){const el=$('hl-prev-fig');if(!el)return;const s=+$('hl-prev-s').value,r=kap(s);$('hl-prev-v').textContent=s+'%';
  const w=RD.width(el),h=200,l=40,rr=w-12,t=22,bt=h-30,X=v=>l+(v-50)/45*(rr-l),Y=v=>t+(1-v)/1.15*(bt-t);let b='';
  [0,0.5,1].forEach(v=>{b+='<line x1="'+l+'" x2="'+rr+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="var(--line)"/>'+T(l-5,Y(v)+4,v.toFixed(1),{fs:11,a:'end',fill:'var(--mute)'})});
  [50,60,70,80,90].forEach(v=>{b+=T(X(v),bt+15,v+'%',{fs:11,a:'middle',fill:'var(--mute)'})});
  b+=T((l+rr)/2,h-2,'share of items each rater calls "good"',{fs:11,a:'middle',fill:'var(--mute)'});
  b+='<line x1="'+X(50)+'" x2="'+X(95)+'" y1="'+Y(.9)+'" y2="'+Y(.9)+'" stroke="var(--mute)" stroke-width="2" stroke-dasharray="5 4"/>'+T(X(51),Y(.9)-6,'percent agreement 90% at every setting',{fs:11,fill:'var(--mute)'});
  let pts=[];for(let v=50;v<=95;v++)pts.push(X(v).toFixed(1)+','+Y(kap(v).k).toFixed(1));
  b+='<polyline fill="none" stroke="var(--acc)" stroke-width="2.4" points="'+pts.join(' ')+'"/>';
  b+='<circle cx="'+X(s)+'" cy="'+Y(r.k)+'" r="5" fill="var(--acc)"/>'+T(X(s)+(s>80?-8:8),Y(r.k)+(r.k>.6?18:-8),'kappa '+f3(r.k),{fs:12,w:700,a:s>80?'end':'start',fill:'var(--acc)'});
  el.innerHTML=RD.svg(w,h,b,'Kappa against the share of good labels');
  $('hl-prev-out').innerHTML='<div class="tw"><table class="hl-ct"><tr><th>rater 1 &darr; rater 2 &rarr;</th><th>good</th><th>not</th></tr><tr><th>good</th><td class="d">'+r.a+'</td><td>5</td></tr><tr><th>not</th><td>5</td><td class="d">'+r.d+'</td></tr></table></div>'+
    '<p class="small">p<sub>o</sub> '+r.po.toFixed(2)+' &middot; p<sub>e</sub> = '+(s/100).toFixed(2)+'&sup2; + '+(1-s/100).toFixed(2)+'&sup2; = '+r.pe.toFixed(3)+' &middot; <b>&kappa; '+f3(r.k)+'</b></p>'}
// HelpSteer2 coherence shares
function hsc(){const el=$('hl-hsc');if(!el)return;const sh=D.hs_coherence.shares,w=RD.width(el),l=30,rh=24,H=sh.length*rh+8;let b='';
  sh.forEach((v,i)=>{const y=4+i*rh,x1=l+v*(w-l-60);b+=T(l-8,y+15,String(i),{fs:12,a:'end',w:600})+'<rect x="'+l+'" y="'+(y+3)+'" width="'+(w-l-60)+'" height="15" rx="3" fill="var(--soft)"/><rect x="'+l+'" y="'+(y+3)+'" width="'+(x1-l).toFixed(1)+'" height="15" rx="3" fill="var(--c4)" opacity="'+(.35+.15*i)+'"/>'+T(x1+6,y+15,pc(v),{fs:12,w:600})});
  el.innerHTML=RD.svg(w,H,b,'HelpSteer2 coherence rating shares')}
// ---- section 8: intervals
function ci(){const el=$('hl-ci-fig');if(!el)return;const w=RD.width(el),narrow=w<520,B=D.mt_t1_boot,Bn=D.mt_t1_noties_boot,Pp=D.pair;
  const pa=[['Pooled, ties counted',D.mt_t1.po,B.po.lo,B.po.hi],['Pooled, ties dropped',D.mt_t1_noties.po,Bn.po.lo,Bn.po.hi]];
  const ka=[['Pooled, ties counted',D.mt_t1.kappa,B.kappa.lo,B.kappa.hi],['Pooled, ties dropped',D.mt_t1_noties.kappa,Bn.kappa.lo,Bn.kappa.hi],
    ['Two raters, ties counted (52)',Pp.ties_in.kappa,Pp.boot_ties_in.kappa_lo,Pp.boot_ties_in.kappa_hi],['Two raters, ties dropped (26)',Pp.ties_out.kappa,Pp.boot_ties_out.kappa_lo,Pp.boot_ties_out.kappa_hi]];
  const lw=narrow?0:180,x0=lw+10,x1=w-16,rh=narrow?40:28;let y=6,b='';
  function panel(title,rows,fmt,ticks){b+=T(2,y+12,title,{fs:12.5,w:700});y+=22;const X=v=>x0+v*(x1-x0),y0=y;
    ticks.forEach(t=>{b+='<line x1="'+X(t)+'" x2="'+X(t)+'" y1="'+y0+'" y2="'+(y0+rows.length*rh)+'" stroke="var(--line)"/>'+T(X(t),y0+rows.length*rh+13,fmt(t),{fs:11,a:'middle',fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const yy=y0+i*rh+(narrow?26:14),c=i<2?'var(--c1)':'var(--c2)';
      b+=narrow?T(x0,yy-12,r[0],{fs:11.5}):T(lw,yy+4,r[0],{fs:11.5,a:'end'});
      b+='<line x1="'+X(r[2])+'" x2="'+X(r[3])+'" y1="'+yy+'" y2="'+yy+'" stroke="'+c+'" stroke-width="5" stroke-linecap="round" opacity=".45"/><circle cx="'+X(r[1])+'" cy="'+yy+'" r="5" fill="'+c+'"/>';
      const lab=fmt(r[1]),right=X(r[3])+6<x1-40;b+=T(right?X(r[3])+6:X(r[2])-6,yy+4,lab,{fs:11.5,w:600,a:right?'start':'end'})});
    y=y0+rows.length*rh+26}
  panel('Percent agreement',pa,v=>pc(v,0),[0,.25,.5,.75,1]);panel('Kappa',ka,v=>v.toFixed(2),[0,.25,.5,.75,1]);
  el.innerHTML=RD.svg(w,y,b,'Agreement with bootstrap intervals')}
// ---- section 9: splits on comparisons with 3+ votes
function split(){const el=$('hl-split');if(!el)return;const s=D.mt_t1_splits,w=RD.width(el),parts=[['unanimous',s.unanimous,'var(--good)'],['a win against a tie',s.win_and_tie,'var(--c5)'],['opposite wins',s.opposite_wins,'var(--bad)']];
  const n=s.items_3plus,X=v=>v/n*(w-4);let x=2,b='',ly=56;
  parts.forEach(([nm,v,c],i)=>{const ww=X(v);b+='<rect x="'+x+'" y="6" width="'+(ww-2).toFixed(1)+'" height="30" rx="4" fill="'+c+'" opacity=".75"/>'+T(x+ww/2,26,String(v),{fs:13,w:700,a:'middle',fill:'var(--card)'});x+=ww});
  parts.forEach(([nm,v,c],i)=>{b+='<rect x="2" y="'+(ly+i*20-10)+'" width="11" height="11" rx="2" fill="'+c+'" opacity=".75"/>'+T(19,ly+i*20,nm+': '+v+' of '+n,{fs:12})});
  el.innerHTML=RD.svg(w,ly+3*20-4,b,'MT-Bench comparisons with three or more votes')}
function all(){pair();pairs();prev();hsc();ci();split()}
all();RD.onRender(all);RD.onResize(all);
const sl=$('hl-prev-s');if(sl)sl.addEventListener('input',prev);
})();
