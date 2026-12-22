// The Reading tab's figures of lesson 20. The numbers come from the world (MW: moods, sessions, EM, the small Gaussian) and from compute.py (LV); check_stages.mjs compares them with out/numbers.json.
// Colours: the model blue, what was seen and its evidence (and the posterior) green, the guess and its bound orange, the gap purple.
(function(){
  if(!window.MWD||!window.RD||!window.MW||!window.LV)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d);
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:20});
  const anims=[],WD=['cat','dog','sat'],model='var(--c1)',seen='var(--c3)',guess='var(--c2)',gapc='var(--c4)',ink='var(--ink)',mute='var(--mute)',line='var(--line)',soft='var(--soft)';
  const add=(k,n,draw,label)=>{if($('lv-'+k+'c'))anims.push(RD.anim({card:'lv-'+k+'c',ctl:'lv-'+k+'k',list:'sx-'+k,n,draw,label,ms:5600}))};
  const R=(x,y,w,h,c,op,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" rx="3" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(o||'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const halo=s=>'<g class="hl">'+s+'</g>',set=(id,s)=>{$(id).innerHTML=s},D3=(v,d)=>v.toFixed(d||3).replace('-','−');
  const MO=['playful','sleepy'],TB=[[3/8,3/8,1/4],[1/8,1/8,3/4]],LX=Math.log;

  // 1 the unit square
  const frac=[['3/8','3/8','1/4'],['1/8','1/8','3/4']];
  add('la',4,i=>{const W=RD.width($('lv-laf')),H=238,S=Math.min(480,W-92),x0=2,y0=22;let b='';
    MO.forEach((m,k)=>{const x=x0+k*S/2,w=S/2-3;b+=T(x+w/2,14,m+' 1/2',{a:'middle',fs:13,w:600});
      if(i===0){b+=R(x,y0,w,H-y0-6,model,k?.62:.28);return}
      let y=y0;TB[k].forEach((v,j)=>{const h=(H-y0-6)*v,on=j===2&&i>1;b+=R(x,y,w,h-2,on?seen:model,on?.85:(i>1?.14:[.28,.42,.62][j]));b+=halo(T(x+w/2,y+h/2+(on?-2:4),WD[j]+' '+frac[k][j],{a:'middle',fs:h<34?11.5:13,w:on?700:500}));if(on)b+=halo(T(x+w/2,y+h/2+14,'area '+['1/8','3/8'][k],{a:'middle',fs:13,w:700}));y+=h})});
    if(i===3){const x=S+22,w=44,h=H-y0-6;b+=T(x+w/2,14,'all: 1',{a:'middle',fs:12,fill:mute})+R(x,y0,w,h,soft,1)+R(x,y0+h/2,w,h*3/8-1,seen,.85)+R(x,y0+h*7/8,w,h/8,seen,.55)+halo(T(x+w/2,y0+h*.69+4,'3/8',{a:'middle',fs:13,w:700})+T(x+w/2,y0+h*.94+4,'1/8',{a:'middle',fs:12.5,w:700}))}
    set('lv-laf',MWD.svg(W,H,b,'A box of area 1, cut by mood and by word'));
    set('lv-lan',['First the mood: 1/2 each','Then a word from that mood\'s table','Two ways to "sat": 1/8 and 3/8','<i>p</i>(sat) = 1/8 + 3/8 = 1/2'][i])},'Steps');

  // 2 belief about the mood
  const SAY=[[],[2],[2,2],[2,2,0]];
  const belief=w=>{const j=TB.map(t=>w.reduce((a,k)=>a*t[k],.5));return j[1]/(j[0]+j[1])};
  add('po',4,i=>{const W=RD.width($('lv-pof')),w=SAY[i],s=belief(w),cw=52;let b=T(2,14,w.length?'words so far':'no word yet',{fs:12.5,fill:mute});
    w.forEach((k,j)=>{b+=R(2+j*(cw+6),22,cw,28,seen,j===w.length-1?.55:.2)+T(2+j*(cw+6)+cw/2,41,WD[k],{a:'middle',fs:13.5,w:600})});
    const p=(W-6)*(1-s);b+=R(2,66,p-2,46,model,.28)+R(2+p,66,W-6-p,46,model,.75);
    b+=T(2,130,'playful '+D3(1-s,i?2:1),{fs:13,w:600})+T(W-4,130,'sleepy '+D3(s,i?2:1),{a:'end',fs:13,w:600});
    set('lv-pof',MWD.svg(W,138,b,'Belief about the mood after '+w.length+' words'));
    set('lv-pon',['Sleepy to playful: 1 to 1','× 3: 3 to 1','× 3: 9 to 1','× 1/3: back to 3 to 1'][i])},'Words');

  // 3 EM
  const em=MW.em(MW.SESSIONS,MW.EM_START,[.5,.5],14);window.LV_LIVE={belief,em};
  // tables before round r and the guesses made with them, from the engine if it gives them, else computed here
  const S4=MW.SESSIONS,run=[];{let tb=MW.EM_START.map(r=>r.slice()),mix=[.5,.5];for(let r=0;r<12;r++){const g=S4.map(c=>{const l=tb.map((t,k)=>LX(mix[k])+c.reduce((a,n,j)=>a+n*LX(t[j]),0));return 1/(1+Math.exp(l[0]-l[1]))});run.push({tb,g,mix});
    const ct=[0,1].map(k=>[0,1,2].map(j=>S4.reduce((a,c,s)=>a+c[j]*(k?g[s]:1-g[s]),0)));tb=ct.map(r=>{const t=r.reduce((a,v)=>a+v,0);return r.map(v=>v/t)});const m=g.reduce((a,v)=>a+v,0)/4;mix=[1-m,m]}}
  window.LV_LIVE.run=run;
  const EM=[[0,-1],[0,0],[1,0],[1,1],[2,1],[10,10]];
  add('em',6,i=>{const W=RD.width($('lv-emf')),[tr,gr]=EM[i],tb=run[tr].tb,g=gr<0?null:run[gr].g,L=122,pw=W-L-48;let b='';
    S4.forEach((c,k)=>{const y=4+k*31;b+=T(2,y+16,(k+1)+':  '+c[0]+' · '+c[1]+' · '+c[2],{fs:12.5});
      if(g){const p=pw*(1-g[k]);b+=R(L,y,p,22,model,.25)+R(L+p,y,pw-p,22,model,.8)+T(W-2,y+16,D3(g[k]),{a:'end',fs:12.5,w:600})}else b+=R(L,y,pw,22,soft,1)+T(L+pw/2,y+16,'?',{a:'middle',fs:13,fill:mute})});
    b+=T(2,142,'session: cat · dog · sat',{fs:11.5,fill:mute})+T(W-2,142,'sleepy',{a:'end',fs:11.5,fill:mute});
    const lit=i===0||i===2||i===4;
    MO.forEach((m,k)=>{const y=158+k*34;b+=T(2,y+18,m,{fs:13,w:600});let x=62;const w=W-64;tb[k].forEach((v,j)=>{const ww=w*v;b+=R(x,y,ww-2,26,j===2?seen:model,j===2?(lit?.8:.4):.18)+halo(T(x+ww/2,y+18,ww>74?WD[j]+' '+D3(v):WD[j],{a:'middle',fs:12.5,w:j===2?700:500}));x+=ww})});
    set('lv-emf',MWD.svg(W,232,b,'Guesses about four sessions, and two word tables'));
    set('lv-emn',['Start: two weak opinions','Guess: 81 to 16, so 0.835','Refit: sat 0.332 and 0.668','Guess: 0.942','Refit: sat 0.279 and 0.721','Ten rounds: sat 0.257 and 0.743'][i])},'Rounds');

  // 4 the bound for every guess
  const J=[1/8,3/8],EV=LX(.5),bd=s=>(1-s)*(LX(J[0])-LX(1-s))+s*(LX(J[1])-LX(s)),GS=[.5,.6,.75,.9];let free=null;window.LV_LIVE.bound=bd;
  const drawEl=s=>{const el=$('lv-elf'),W=RD.width(el),pts=[];for(let k=1;k<100;k++)if(bd(k/100)>=-1.6)pts.push([k/100,bd(k/100)]);
    const H=Math.min(290,Math.max(230,W*.56)),L=46,B=H-42,X=u=>L+(W-L-12)*u,lo=-1.6,hi=-.6,Y=v=>8+(B-8)*(hi-v)/(hi-lo);let b='';
    [-1.6,-1.4,-1.2,-1,-.8,-.6].forEach(v=>{b+=Ln(L,Y(v),W-12,Y(v),line,1)+T(L-6,Y(v)+4,D3(v,1),{a:'end',fs:11.5,fill:mute})});[0,.25,.5,.75,1].forEach(u=>{b+=T(X(u),B+17,F(u,u*4%4&&u!==.5?2:u===.5?1:0),{a:u===1?'end':'middle',fs:11.5,fill:mute})});
    b+=T((L+W)/2,H-5,'guess for sleepy',{a:'middle',fs:12,fill:mute})+Ln(L,Y(EV),W-12,Y(EV),seen,2.4)+'<path d="'+pts.map((p,k)=>(k?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('')+'" fill="none" stroke="'+guess+'" stroke-width="2.4"/>';
    b+=Ln(X(s),Y(EV),X(s),Y(bd(s)),gapc,5)+'<circle cx="'+X(s).toFixed(1)+'" cy="'+Y(bd(s)).toFixed(1)+'" r="5.5" fill="'+guess+'" stroke="var(--card)" stroke-width="2"/>'+halo(T(L+8,Y(EV)-7,'ln p(sat) = −0.693',{fs:12.5,w:600,fill:seen}));
    el.innerHTML=MWD.svg(W,H,b,'The bound for every guess, below the evidence');set('lv-eln','Guess '+F(s,2)+': bound '+D3(bd(s))+', gap '+D3(Math.max(0,EV-bd(s))))};
  add('el',4,i=>{const s=GS[i];free=null;$('lv-els').value=s*100;drawEl(s)},'Guesses');
  if($('lv-els'))$('lv-els').addEventListener('input',e=>{const v=+e.target.value/100,a=window.LV_LIVE.elAnim;if(a)a.go(a.i);free=v;$('lv-els').value=free*100;drawEl(free)});
  window.LV_LIVE.elAnim=anims[anims.length-1];

  // 5 the two KLs from one guess
  const kl=(s,t)=>(1-s)*LX((1-s)/(1-t))+s*LX(s/t),SG=[.5,.75,.9];window.LV_LIVE.kl=kl;
  add('sp',3,i=>{const W=RD.width($('lv-spf')),H=236,L=34,B=H-40,X=s=>L+(W-L-14)*s,Y=v=>10+(B-10)*(1-v/.8),s=SG[i];let b='';
    [0,.2,.4,.6,.8].forEach(v=>{b+=Ln(L,Y(v),W-10,Y(v),line,1)+T(L-6,Y(v)+4,F(v,v?1:0),{a:'end',fs:11.5,fill:mute})});[0,.25,.5,.75,1].forEach(v=>{b+=T(X(v),B+17,F(v,v%1?(v===.5?1:2):0),{a:'middle',fs:11.5,fill:mute})});b+=T((L+W)/2,H-5,'the guess for sleepy',{a:'middle',fs:12,fill:mute});
    const cur=(t,col)=>{let d='';for(let k=1;k<200;k++){const v=kl(k/200,t);if(v<=.8)d+=(d?'L':'M')+X(k/200).toFixed(1)+' '+Y(v).toFixed(1)}return '<path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="2.4"/>'};
    b+=Ln(X(s),Y(.8),X(s),B,guess,2)+cur(.75,gapc)+cur(.5,model);[[.75,gapc],[.5,model]].forEach(([t,c])=>{b+='<circle cx="'+X(s).toFixed(1)+'" cy="'+Y(kl(s,t)).toFixed(1)+'" r="5" fill="'+c+'"/>'});
    b+=halo(T(X(.235),Y(.68),'to the posterior: the gap',{fs:12.5,fill:gapc,w:600})+T(X(.03),Y(.2),'to the prior',{fs:12.5,fill:model,w:600}));
    set('lv-spf',MWD.svg(W,H,b,'Two KL divergences against the guess'));set('lv-spn','To the prior '+D3(kl(s,.5)).replace(/^0.000$/,'0')+', to the posterior '+D3(kl(s,.75)).replace(/^0.000$/,'0'))},'Guesses');

  // 5 the climb
  add('cl',6,i=>{const W=RD.width($('lv-clf')),H=290,L=48,B=H-30,X=k=>L+24+(W-L-46)*k/5,lo=-34.1,hi=-31.6,Y=v=>8+(B-8)*(hi-v)/(hi-lo);let b='';
    [-34,-33.5,-33,-32.5,-32].forEach(v=>{b+=Ln(L,Y(v),W-4,Y(v),line,1)+T(L-6,Y(v)+4,D3(v,1),{a:'end',fs:11.5,fill:mute})});
    ['start','guess','refit','guess','refit','guess'].forEach((s,k)=>{b+=T(X(k),B+18,s,{a:'middle',fs:12,fill:k===i?ink:mute,w:k===i?700:400})});
    const C=LV.climb.slice(0,i+1);[[2,seen],[1,guess]].forEach(([c,col])=>{if(i)b+='<path d="'+C.map((r,k)=>(k?'L':'M')+X(k).toFixed(1)+' '+Y(r[c]).toFixed(1)).join('')+'" fill="none" stroke="'+col+'" stroke-width="2.2"/>'});
    C.forEach((r,k)=>{if(r[2]-r[1]>.001)b+=Ln(X(k),Y(r[2]),X(k),Y(r[1]),gapc,k===i?6:3);b+='<circle cx="'+X(k).toFixed(1)+'" cy="'+Y(r[2]).toFixed(1)+'" r="6" fill="'+seen+'"/><circle cx="'+X(k).toFixed(1)+'" cy="'+Y(r[1]).toFixed(1)+'" r="'+(r[2]-r[1]>.001?5:3.4)+'" fill="'+guess+'"/>'});
    const c=LV.climb[i],g=c[2]-c[1];set('lv-clf',MWD.svg(W,H,b,'Evidence and bound after each half round of EM'));set('lv-cln','ln evidence '+D3(c[2])+', bound '+D3(c[1])+', gap '+D3(Math.max(0,g)))},'Half rounds');

  // 6 a mood that is a number
  const nh=(z,m,v)=>Math.exp(-((z-m)**2)/(2*v))/Math.sqrt(2*Math.PI*v),PX=nh(1.5,0,1.25);
  add('nu',4,i=>{const W=RD.width($('lv-nuf')),H=Math.min(300,Math.max(240,W*.58)),L=34,B=H-40,X=z=>L+(W-L-10)*(z+2.5)/6,Y=v=>10+(B-10)*(1-v/.95);let b='';
    [0,.2,.4,.6,.8].forEach(v=>{b+=Ln(L,Y(v),W-10,Y(v),line,1)+T(L-6,Y(v)+4,F(v,v?1:0),{a:'end',fs:11.5,fill:mute})});[-2,-1,0,1,2,3].forEach(z=>{b+=T(X(z),B+17,F(z),{a:'middle',fs:11.5,fill:mute})});b+=T((L+W)/2,H-5,'mood z',{a:'middle',fs:12,fill:mute});
    const cur=(f,col,o)=>{o=o||{};let d='';for(let z=-2.5;z<=3.501;z+=.03)d+=(d?'L':'M')+X(z).toFixed(1)+' '+Y(f(z)).toFixed(1);return (o.fill?'<path d="'+d+'L'+X(3.5)+' '+Y(0)+'L'+X(-2.5)+' '+Y(0)+'Z" fill="'+col+'" fill-opacity="'+o.fill+'"/>':'')+'<path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="'+(o.w||2.2)+'"'+(o.dash?' stroke-dasharray="6 4"':'')+' stroke-opacity="'+(o.op||1)+'"/>'};
    const prior=z=>nh(z,0,1),like=z=>nh(1.5,z,.25),post=z=>nh(z,1.2,.2);
    if(i<2)b+=cur(prior,model,{fill:i?0:.18});
    if(i===1){b+=cur(like,model,{dash:1});for(let z=-1;z<=3;z+=.5)b+=R(X(z-.25)+.8,Y(prior(z)*like(z)),X(.5)-X(0)-1.6,Y(0)-Y(prior(z)*like(z)),seen,.85);b+=halo(T(X(-2.3),Y(.36),'prior',{fs:12.5,fill:model,w:600})+T(X(1.95),Y(.72),'p(1.5 | mood)',{fs:12.5,fill:model,w:600}))}
    if(i>=2){b+=cur(post,seen,{fill:.25})+(i===2?cur(prior,model,{op:.45}):'');b+=halo(T(X(1.65),Y(.8),'posterior',{fs:12.5,fill:seen,w:600}))}
    if(i===3)b+=cur(z=>nh(z,.9,.3),guess)+halo(T(X(-.75),Y(.36),'guess',{fs:12.5,fill:guess,w:600}));
    set('lv-nuf',MWD.svg(W,H,b,'Bell curves over the hidden mood'));
    set('lv-nun',['Before: N(0, 1)','Strips: 0.290 × 0.5 = 0.145, the evidence','After: N(1.2, 0.2)','The guess: N(0.9, 0.3)'][i]);
    set('lv-nup',['Blue: how likely each mood is before anything is measured. The area under the curve is 1.','Solid: height of the prior. Dashed: how likely the measurement 1.5 is for each mood. Green strips: the two multiplied.','Green: the products, divided by the evidence, so that the area is 1 again. Pale blue: the prior.','Green: the posterior, which in a real model we do not have. Orange: our guess.'][i])},'Steps');

  // 7 clouds
  const CL=[{m:[0,0],L:[[1,0],[0,1]]},{m:[1,-.5],L:[[.5,0],[0,2]]},{m:[0,0],L:[[1,0],[.8,.6]]},{m:[0,0],L:[[1,0],[.8,.6]]}];
  add('mv',4,i=>{const W=RD.width($('lv-mvf')),H=300,u=Math.min((H-20)/11.4,W/9),cx=W/2,cy=H/2-u*.4,X=v=>cx+u*v,Y=v=>cy-u*v,c=CL[i],at=(a,b)=>[c.m[0]+c.L[0][0]*a+c.L[0][1]*b,c.m[1]+c.L[1][0]*a+c.L[1][1]*b];let b='',ax='';
    const nx=Math.min(6,Math.floor((W/2-4)/u));b+=Ln(4,Y(0),W-4,Y(0),mute,1)+Ln(X(0),4,X(0),H-4,mute,1);for(let k=-nx;k<=nx;k++)if(k&&k%2===0)ax+=T(X(k),Y(0)+15,F(k),{a:'middle',fs:11,fill:mute});[-4,-2,2,4].forEach(k=>{ax+=T(X(0)-6,Y(k)+4,F(k),{a:'end',fs:11,fill:mute})});
    const dots=LV.cloud.map(p=>at(p[0],p[1]));b+='<g fill="'+(i===1?guess:model)+'" fill-opacity="'+(i===3?.25:.45)+'">'+dots.map(p=>'<circle cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="1.9"/>').join('')+'</g>';
    const ell=(f,col,w)=>[1,2].map(r=>{let d='';for(let k=0;k<=72;k++){const t=k/72*2*Math.PI,p=f(r*Math.cos(t),r*Math.sin(t));d+=(k?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)}return '<path d="'+d+'Z" fill="none" stroke="'+col+'" stroke-width="'+w+'"/>'}).join('');
    b+=ell(at,i===1?guess:i===3?mute:model,i===3?1.4:2.2);if(i===3)b+=ell((a,c2)=>[.6*a,.6*c2],guess,2.6);
    b+=halo(ax+T(W-4,Y(0)-7,'first number',{a:'end',fs:11.5,fill:mute})+T(X(0)+7,12,'second number',{fs:11.5,fill:mute}));set('lv-mvf',MWD.svg(W,H,b,'600 draws of two numbers'));set('lv-mvn2',['Round: variances 1 and 1','Stretched: variances 0.25 and 4','Leaning: covariance 0.8','The posterior leans, the guess cannot: a gap is left'][i])},'Clouds');

  // 8 one step of the smallest VAE
  add('va',6,i=>{const W=RD.width($('lv-vaf')),w=Math.min(118,(W-44)/3),xs=[w/2+3,W/2,W-w/2-3],y1=52,y2=172,h=46;let b='';
    const box=(k,y,t,s,col,on,st)=>{const x=xs[k];return R(x-w/2,y-h/2,w,h,col||soft,col?(on?.3:.13):1,' stroke="'+(st&&on?ink:col||line)+'" stroke-width="'+(on&&st?2.4:1.2)+'"')+T(x,y+(s?-3:5),t,{a:'middle',fs:13,w:600})+(s?T(x,y+15,s,{a:'middle',fs:W<380?11:12}):'')};
    const arr=(x1,ya,x2,yb,c,ww)=>{const a=Math.atan2(yb-ya,x2-x1),q=t=>(x2-8*Math.cos(a+t)).toFixed(1)+' '+(yb-8*Math.sin(a+t)).toFixed(1);return Ln(x1,ya,x2-5*Math.cos(a),yb-5*Math.sin(a),c||mute,ww||2)+'<path d="M'+x2.toFixed(1)+' '+yb.toFixed(1)+'L'+q(.45)+'L'+q(-.45)+'Z" fill="'+(c||mute)+'"/>'};
    const back=i===5;[[1,y1,1],[2,y1,1],[2,y2,2],[1,y2,3],[0,y2,3]].forEach(([k,y,s])=>{if(i<s)b+=R(xs[k]-w/2,y-h/2,w,h,'none',0,' stroke="'+line+'" stroke-dasharray="4 4"')});b+=box(0,y1,'x = 1.5','what is seen',seen,i===0,1);
    if(i>=1)b+=box(1,y1,'encoder','',guess,i===1,1)+box(2,y1,'mean 0.9','sd 0.548',guess,i===1,1)+(back?'':arr(xs[0]+w/2+2,y1,xs[1]-w/2-2,y1)+arr(xs[1]+w/2+2,y1,xs[2]-w/2-2,y1));
    if(i>=2)b+=box(2,y2,'z = 0.188','0.9 − 0.548 × 1.3',guess,i===2,1)+(back?'':arr(xs[2],y1+h/2+2,xs[2],y2-h/2-2))+T(xs[2],y2+h/2+34,'dice: ε = −1.3',{a:'middle',fs:12.5,w:600,fill:mute})+arr(xs[2],y2+h/2+20,xs[2],y2+h/2+2);
    if(i>=3)b+=box(1,y2,'decoder','',model,i===3,1)+box(0,y2,'0.188','rebuilt',model,i===3,1)+(back?'':arr(xs[2]-w/2-2,y2,xs[1]+w/2+2,y2)+arr(xs[1]-w/2-2,y2,xs[0]+w/2+2,y2));
    if(i>=3)b+=Ln(xs[0],y1+h/2+3,xs[0],y2-h/2-3,seen,1.6,1)+halo(T(xs[0]+8,(y1+y2)/2+4,'ln p(x | z) = −3.669',{fs:12.5,w:600}));
    if(i>=4)b+=T(xs[2]+w/2,16,'KL to the prior: 0.657',{a:'end',fs:12.5,w:600,fill:guess});
    if(back)b+=arr(xs[0]+w/2+2,y2,xs[1]-w/2-2,y2,gapc,3)+arr(xs[1]+w/2+2,y2,xs[2]-w/2-2,y2,gapc,3)+arr(xs[2],y2-h/2-2,xs[2],y1+h/2+2,gapc,3)+arr(xs[2]-w/2-2,y1,xs[1]+w/2+2,y1,gapc,3)+T(2,y2+h/2+34,'purple: slopes, going back',{fs:12.5,w:600,fill:gapc});
    set('lv-vaf',MWD.svg(W,236,b,'Encoder, draw and decoder with numbers'));
    set('lv-van',['In: <i>x</i> = 1.5','Guess: N(0.9, 0.3)','Draw: <i>z</i> = 0.9 − 0.548 × 1.3 = 0.188','Rebuilt 0.188, seen 1.5: ln <i>p</i> = −3.669','Loss of this draw: 3.669 + 0.657 = 4.326','One step for both networks'][i])},'Steps');

  const redraw=()=>{anims.forEach(a=>{if(a===window.LV_LIVE.elAnim&&free!=null)drawEl(free);else a.redraw()})};RD.onRender(redraw);RD.onResize(redraw);
})();
