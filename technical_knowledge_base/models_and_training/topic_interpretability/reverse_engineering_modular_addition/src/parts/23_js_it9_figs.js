// ---- Lesson 9 figures: data window.IT9D (22_js_it9_data.js, written by src/l9/make_l9_data.py). ----
(function(){
  if(!window.RD||!window.IT9D)return;
  const D=IT9D,t=RD.t,SEEDS=['seed0','seed1','seed2','seed3','seed4'];
  const SC=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)'];
  const $=id=>document.getElementById(id);
  const wOf=el=>Math.max(290,Math.min(660,RD.width(el)-8));
  const draws=[];const reg=f=>draws.push(f);
  const ttl=s=>'<p class="it9-ttl">'+s+'</p>';
  const line=(x1,y1,x2,y2,c,o)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'"'+(o||'')+'/>';
  const poly=(pts,c,o)=>'<polyline points="'+pts.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')+'" fill="none" stroke="'+c+'"'+(o||'')+'/>';
  const lx=(v,lo,hi,x0,x1)=>x0+(Math.log10(v)-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo))*(x1-x0);
  function logXAxis(x0,x1,y,lo,hi,ticks){let s=line(x0,y,x1,y,'var(--line)');ticks.forEach(v=>{const x=lx(v,lo,hi,x0,x1);s+=line(x,y,x,y+4,'var(--mute)')+t(x,y+16,v>=1000?(v/1000)+'k':String(v),{a:'middle',fs:11,fill:'var(--mute)'})});return s}

  // opening: the model as a block diagram
  const ael=$('it9-archfig');
  if(ael)reg(()=>{const W=wOf(ael),H=250,cx=W/2;let s='';
    const box=(x,y,w,h,lab,sub,c)=>'<rect x="'+(x-w/2)+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="var(--soft)" stroke="'+(c||'var(--line)')+'"/>'+t(x,y+h/2+(sub?-2:4),lab,{a:'middle',fs:12.5,w:600})+(sub?t(x,y+h/2+13,sub,{a:'middle',fs:11,fill:'var(--mute)'}):'');
    const tx=[cx-90,cx,cx+90];['90','40','='].forEach((v,i)=>{s+=box(tx[i],8,54,28,v,'',i===2?'var(--acc)':'')});
    s+=t(cx+125,26,'tokens',{fs:11,fill:'var(--mute)'});
    tx.forEach(x=>{s+=line(x,36,x,52,'var(--mute)')});
    s+=box(cx,52,Math.min(W-20,300),36,'embedding W_E','each number: 128 values');
    s+=line(cx,88,cx,102,'var(--mute)');
    s+=box(cx,102,Math.min(W-20,300),34,'attention, 4 heads','brings a and b to "="');
    s+=line(cx,136,cx,150,'var(--mute)');
    s+=box(cx,150,Math.min(W-20,300),34,'feed-forward, 512 neurons','ReLU');
    s+=line(cx,184,cx,198,'var(--mute)');
    s+=box(cx,198,Math.min(W-20,300),36,'unembedding W_U','113 logits, one per answer c');
    ael.innerHTML=RD.svg(W,H,s,'the modular addition model, one block');
  });

  // section 1: accuracy curves, five seeds, log x
  const acc=$('it9-accfig');
  if(acc)reg(()=>{const W=wOf(acc),H=300,x0=40,x1=W-12,y0=250,h=200,lo=50,hi=40000;let s='';
    [0,0.5,1].forEach(v=>{const y=y0-v*h;s+=line(x0,y,x1,y,'var(--line)')+t(x0-5,y+4,v.toFixed(1),{a:'end',fs:11,fill:'var(--mute)'})});
    s+=line(x0,y0-h/113,x1,y0-h/113,'var(--mute)',' stroke-dasharray="3 3"');
    s+=logXAxis(x0,x1,y0,lo,hi,[100,1000,10000,40000]);s+=t((x0+x1)/2,y0+32,'training step (log scale)',{a:'middle',fs:11.5,fill:'var(--mute)'});
    SEEDS.slice().reverse().forEach(sd=>{const i=SEEDS.indexOf(sd),L=D.acc[sd];
      s+=poly(L.map(r=>[lx(r[0],lo,hi,x0,x1),y0-r[1]*h]),SC[i],' stroke-width="1.5" stroke-dasharray="4 3" opacity=".8"');
      s+=poly(L.map(r=>[lx(r[0],lo,hi,x0,x1),y0-r[2]*h]),SC[i],' stroke-width="'+(i===0?2.6:1.6)+'"')});
    let lxp=x0+4;SEEDS.forEach((sd,i)=>{s+='<rect x="'+lxp+'" y="6" width="10" height="10" fill="'+SC[i]+'"/>'+t(lxp+13,15,'seed '+i,{fs:11.5});lxp+=W<420?52:62});
    s+=t(x1,y0-h+14,'dashed: training pairs',{a:'end',fs:11,fill:'var(--mute)'})+t(x1,y0-h+28,'solid: held-out pairs',{a:'end',fs:11,fill:'var(--mute)'});
    acc.innerHTML=ttl('Training pairs fitted by step 150; held-out pairs only thousands of steps later')+RD.svg(W,H,s,'accuracy curves');
  });

  // section 2: embedding spectrum, three modes
  const wef=$('it9-wefig');let wem='seed0';
  if(wef){const sg=$('it9-weseg');if(sg)RD.seg(sg,v=>{wem=v;drawWE()})}
  function drawWE(){const W=wOf(wef),H=230,x0=38,x1=W-8,y0=190,h=150,v=D.we[wem],mx=0.3,bw=(x1-x0)/56;let s='';
    [0,0.1,0.2,0.3].forEach(q=>{const y=y0-q/mx*h;s+=line(x0,y,x1,y,'var(--line)')+t(x0-4,y+4,q.toFixed(1),{a:'end',fs:11,fill:'var(--mute)'})});
    const top=v.map((x,i)=>[x,i]).sort((a,b)=>b[0]-a[0]).slice(0,6).map(p=>p[1]);
    v.forEach((x,i)=>{const hh=Math.min(x,mx)/mx*h,big=top.includes(i)&&x>0.03;s+='<rect x="'+(x0+i*bw+1)+'" y="'+(y0-hh)+'" width="'+Math.max(1,bw-2)+'" height="'+hh+'" fill="'+(big?'var(--acc)':'var(--mute)')+'" opacity="'+(big?1:.55)+'"/>';
      if(big)s+=t(x0+(i+.5)*bw,y0-hh-4,String(i+1),{a:'middle',fs:11,w:600})});
    [1,10,20,30,40,50,56].forEach(k=>{s+=t(x0+(k-.5)*bw,y0+14,String(k),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=t((x0+x1)/2,y0+30,'frequency k',{a:'middle',fs:11.5,fill:'var(--mute)'});
    const six=top.reduce((a,i)=>a+v[i],0);
    s+=t(x1,14,'top six hold '+six.toFixed(2),{a:'end',fs:12,w:600});
    const name={seed0:'seed 0 at step 40,000',init:'seed 0 untrained (step 0)',wd0:'seed 0 without weight decay, step 40,000'}[wem];
    wef.innerHTML=ttl('Share of the embedding at each frequency: '+name)+RD.svg(W,H,s,'embedding Fourier spectrum')}
  if(wef)reg(drawWE);

  // section 3: W_L spectrum per seed
  const wlf=$('it9-wlfig');
  if(wlf)reg(()=>{const W=wOf(wlf),x0=52,x1=W-8,cw=(x1-x0)/56,rh=28,y0=22,H=y0+5*rh+40;let s='';
    SEEDS.forEach((sd,r)=>{const v=D.wl[sd],ks=D.key[sd],y=y0+r*rh;s+=t(x0-6,y+rh/2+4,'seed '+r,{a:'end',fs:12});
      v.forEach((x,i)=>{const a=Math.min(1,x/0.3);s+='<rect x="'+(x0+i*cw)+'" y="'+(y+2)+'" width="'+cw+'" height="'+(rh-4)+'" fill="var(--acc)" fill-opacity="'+(0.04+0.96*a).toFixed(3)+'"'+(ks.includes(i+1)?' stroke="var(--ink)" stroke-width="1.5"':'')+'/>'});
      if(W>=480)ks.forEach(k=>{s+=t(x0+(k-.5)*cw,y+rh/2+4,String(k),{a:'middle',fs:10.5,fill:'var(--card)',w:700})})});
    [1,10,20,30,40,50,56].forEach(k=>{s+=t(x0+(k-.5)*cw,y0+5*rh+14,String(k),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=t((x0+x1)/2,y0+5*rh+30,'frequency k (outlined: key, share at least 5%)',{a:'middle',fs:11.5,fill:'var(--mute)'});
    wlf.innerHTML=ttl('Which frequencies the output is built from, seed by seed')+RD.svg(W,H,s,'neuron to logit map spectrum by seed');
  });

  // circle drawing helper: xy list of 113 points, scale R for radius rmax
  function ring(cx,cy,R,rmax,xy,o){o=o||{};let s='<circle cx="'+cx+'" cy="'+cy+'" r="'+R+'" fill="none" stroke="var(--line)" stroke-dasharray="3 4"/>';
    const P=xy.map(p=>[cx+p[0]/rmax*R,cy-p[1]/rmax*R]);
    P.forEach((p,a)=>{const hl=o.hl&&o.hl[a];s+='<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="'+(hl?5.5:2.6)+'" fill="'+(hl||'var(--mute)')+'" opacity="'+(hl?1:.75)+'"/>'});
    if(o.labels)Object.keys(o.labels).forEach(a=>{const p=P[a],dx=p[0]-cx,dy=p[1]-cy,n=Math.hypot(dx,dy)||1;s+=t(p[0]+dx/n*14,p[1]+dy/n*14+4,o.labels[a],{a:'middle',fs:12,w:700,fill:o.hl&&o.hl[a]||'var(--ink)'})});
    return {s,P}}

  // section 4: the algorithm on (90, 40), six steps
  const alc=$('it9-algfig');
  if(alc){const E=D.ex,xy=E.circle,rmax=Math.max(...xy.map(p=>Math.hypot(p[0],p[1])));
    const caps=['Seed 0\'s embedding of all 113 numbers in its frequency-25 plane: a ring. 0 and 1 are labelled; 1 sits '+E.measured['1']+'&deg; round from 0.',
      '90 sits at '+E.measured['90']+'&deg; and 40 at '+E.measured['40']+'&deg; (angles from 0, in the direction 1 lies).',
      'Add the angles: '+E.measured['90']+' + '+E.measured['40']+' &minus; 360 = '+((E.measured['90']+E.measured['40'])%360).toFixed(1)+'&deg;. 17 sits at '+E.measured['17']+'&deg;.',
      'Score each answer c by cos(w(a + b &minus; c)) at k = 25: 1 at c = 17, but 8 and 26 score 0.9985.',
      'Sum of the four key waves (k = 5, 9, 25, 48): 4 at c = 17; every other c is lower.',
      'The model\'s logits for "90 40 =" (orange) and the fitted sum of four cosines (grey): the top answer is 17.'];
    const an=RD.anim({card:'it9-algcard',ctl:'it9-algctl',n:6,list:'it9-algsx',label:'Algorithm step',ms:4600,draw(i){
      const W=wOf(alc);let s='';const R=Math.min(112,W/2-40),cx=W/2,cy=R+30;
      const hl={},lab={0:'0',1:'1'};if(i>=1){hl[90]='var(--c1)';hl[40]='var(--c2)';lab[90]='90';lab[40]='40'}if(i>=2){hl[17]='var(--acc)';lab[17]='17'}
      const rg=ring(cx,cy,R,rmax,xy,{hl,labels:lab});s+=rg.s;
      if(i===2){[[90,'var(--c1)'],[40,'var(--c2)'],[17,'var(--acc)']].forEach(([a,c])=>{s+=line(cx,cy,rg.P[a][0],rg.P[a][1],c,' stroke-width="2"')})}
      let H=cy+R+34;
      if(i>=3){const y0=H+150,h=120,x0=40,x1=W-10,X=c=>x0+c/112*(x1-x0);let g='';
        let series,lo,hi;
        if(i===3){series=[[E.waves['25'],'var(--acc)']];lo=-1;hi=1}
        else if(i===4){const sm=E.waves['25'].map((_,c)=>E.key.reduce((a,k)=>a+E.waves[String(k)][c],0));series=[[sm,'var(--acc)']];lo=-4;hi=4}
        else{series=[[E.fit,'var(--mute)'],[E.logits,'var(--c2)']];lo=Math.min(...E.logits,...E.fit);hi=Math.max(...E.logits,...E.fit)}
        const Y=v=>y0-(v-lo)/(hi-lo)*h;
        [lo,0,hi].forEach(v=>{g+=line(x0,Y(v),x1,Y(v),'var(--line)')+t(x0-4,Y(v)+4,(Math.abs(v)<1e-9?0:v).toFixed(i===3?1:0),{a:'end',fs:11,fill:'var(--mute)'})});
        series.forEach(([v,c])=>{g+=poly(v.map((y,cc)=>[X(cc),Y(y)]),c,' stroke-width="1.8"')});
        g+=line(X(17),y0,X(17),y0-h,'var(--acc)',' stroke-dasharray="3 3"')+t(X(17)+4,y0-h+10,'c = 17',{fs:11.5,w:700});
        [0,17,56,112].forEach(c=>{g+=t(X(c),y0+14,String(c),{a:'middle',fs:11,fill:'var(--mute)'})});
        g+=t((x0+x1)/2,y0+28,'candidate answer c',{a:'middle',fs:11.5,fill:'var(--mute)'});
        const lab3=['','','','score on frequency 25 alone','sum over the four key frequencies','logit (orange) and fit (grey)'][i];
        g+=t(x0,H+14,lab3,{fs:12,w:600});
        s+=g;H=y0+34}
      alc.innerHTML=ttl('"90 40 =" on seed 0: addition as rotation')+RD.svg(W,H,s,'Fourier multiplication on 90 plus 40');
      $('it9-algcap').innerHTML=caps[i]}});
    reg(()=>an.redraw())}

  // section 5: loss per measurement, log axis, one dot per seed
  const abl=$('it9-ablfig');
  if(abl)reg(()=>{const W=wOf(abl),rows=[['full model','test'],['restricted','rest'],['random frequencies','rand'],['excluded','excl'],['neurons: key directions','keep'],['neurons: without them','null']];
    const lab0=W<470?120:150,x0=lab0,x1=W-14,rh=30,y0=40,H=y0+rows.length*rh+36,lo=1e-9,hi=30;let s='';
    const X=v=>lx(Math.max(lo,Math.min(hi,v)),lo,hi,x0,x1);
    [1e-8,1e-6,1e-4,1e-2,1].forEach(v=>{s+=line(X(v),y0-6,X(v),y0+rows.length*rh,'var(--line)')+t(X(v),y0+rows.length*rh+14,'1e'+Math.round(Math.log10(v)),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=line(X(Math.log(113)),y0-10,X(Math.log(113)),y0+rows.length*rh,'var(--ink)',' stroke-dasharray="4 3"')+t(X(Math.log(113)),y0-14,'guess',{a:'middle',fs:11,fill:'var(--mute)'});
    rows.forEach(([lab,k],r)=>{const y=y0+r*rh+rh/2;s+=t(x0-8,y+4,lab,{a:'end',fs:11.5});
      SEEDS.forEach((sd,i)=>{let v=D.fin[sd][k];if(k==='rand'){const a=v.slice().sort((p,q)=>p-q);v=(a[9]+a[10])/2}
        s+='<circle cx="'+X(v).toFixed(1)+'" cy="'+(y+(i-2)*3)+'" r="4.5" fill="'+SC[i]+'" opacity=".9"/>'})});
    s+=t((x0+x1)/2,H-4,'loss (log scale; lower is better)',{a:'middle',fs:11.5,fill:'var(--mute)'});
    let lxp=8;SEEDS.forEach((sd,i)=>{s+='<circle cx="'+(lxp+5)+'" cy="10" r="4.5" fill="'+SC[i]+'"/>'+t(lxp+13,14,(W<420?'':'seed ')+i,{fs:11.5});lxp+=W<420?30:58});
    abl.innerHTML=ttl('Keep only the named waves: still perfect. Remove them: it fails')+RD.svg(W,H,s,'restricted and excluded loss by seed');
  });

  // section 6: seed 0 through training, circle plus losses with a marker
  const pc=$('it9-progfig');
  if(pc){const steps=D.anim,frames=D.circ,cur=D.cur.seed0;const fr=st=>frames.find(f=>f.step===st);
    const rmax=Math.max(...frames[frames.length-1].xy.map(p=>Math.hypot(p[0],p[1])));
    const caps=steps.map(st=>{const r=cur.find(x=>x[0]===st);return 'Step '+st.toLocaleString('en-GB')+': held-out accuracy '+r[3].toFixed(2)+'; losses: held-out '+r[2].toPrecision(2)+', restricted '+r[4].toPrecision(2)+', excluded '+r[5].toPrecision(2)+'.'});
    const an=RD.anim({card:'it9-progcard',ctl:'it9-progctl',n:steps.length,list:'it9-progsx',label:'Training step',ms:4200,draw(i){
      const W=wOf(pc),side=W>=560,st=steps[i];let s='';
      const R=side?Math.min(95,W*0.2):Math.min(100,W/2-30),cx=side?R+26:W/2,cy=R+40;
      const f=fr(st);s+=ring(cx,cy,R,rmax,f.xy,{}).s;
      s+=t(cx,cy+R+26,'frequency-25 plane; order '+f.order.toFixed(2),{a:'middle',fs:11,fill:'var(--mute)'});
      const gx0=side?2*R+90:46,gx1=W-10,gy0=side?cy+R:2*R+110+190,gh=side?2*R-10:170,lo=1e-9,hi=40,sx0=100,sx1=40000;
      const X=v=>lx(Math.max(sx0,v),sx0,sx1,gx0,gx1),Y=v=>gy0-(Math.log10(Math.max(lo,Math.min(hi,v)))-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo))*gh;
      [1e-8,1e-4,1].forEach(v=>{s+=line(gx0,Y(v),gx1,Y(v),'var(--line)')+t(gx0-4,Y(v)+4,'1e'+Math.round(Math.log10(v)),{a:'end',fs:11,fill:'var(--mute)'})});
      s+=line(gx0,Y(Math.log(113)),gx1,Y(Math.log(113)),'var(--ink)',' stroke-dasharray="4 3"');
      const ser=[[1,'training','var(--mute)',' stroke-dasharray="4 3"'],[2,'held-out','var(--c2)',''],[4,'restricted','var(--acc)',''],[5,'excluded','var(--c4)','']];
      const rows=cur.filter(x=>x[0]>=100);
      ser.forEach(([c,lab,col,da])=>{s+=poly(rows.map(x=>[X(x[0]),Y(x[c])]),col,' stroke-width="1.8"'+da)});
      ser.forEach(([c,lab,col],j)=>{const lx0=gx0+j*Math.min(92,(gx1-gx0)/4);s+='<rect x="'+lx0+'" y="'+(gy0-gh-16)+'" width="10" height="3" fill="'+col+'"/>'+t(lx0+13,gy0-gh-11,lab,{fs:11})});
      const xm=X(Math.max(100,st));s+=line(xm,gy0,xm,gy0-gh,'var(--ink)',' stroke-width="1.5"');
      [100,1000,10000,40000].forEach(v=>{s+=t(X(v),gy0+14,v>=1000?(v/1000)+'k':String(v),{a:'middle',fs:11,fill:'var(--mute)'})});
      s+=t((gx0+gx1)/2,gy0+28,'step (log scale)',{a:'middle',fs:11,fill:'var(--mute)'});
      const H=side?Math.max(cy+R+34,gy0+36):gy0+36;
      pc.innerHTML=ttl('Seed 0 through training, step '+st.toLocaleString('en-GB'))+RD.svg(W,H,s,'seed 0 embedding and losses through training');
      $('it9-progcap').innerHTML=caps[i]}});
    reg(()=>an.redraw())}

  // section 7: three runs from seed 0's start
  const wdf=$('it9-wdfig');
  if(wdf)reg(()=>{const W=wOf(wdf),x0=50,x1=W-10,lo=100,hi=40000,runs=[['seed0','weight decay 1.0, 30% of pairs','var(--c1)'],['seed0_wd0','no weight decay','var(--c2)'],['seed0_frac50','weight decay, 50% of pairs','var(--c3)']];
    const ya=190,ha=110,yb=370,hb=130,H=yb+36;let s='';const X=v=>lx(Math.max(lo,v),lo,hi,x0,x1);
    [0,0.5,1].forEach(v=>{s+=line(x0,ya-v*ha,x1,ya-v*ha,'var(--line)')+t(x0-5,ya-v*ha+4,v.toFixed(1),{a:'end',fs:11,fill:'var(--mute)'})});
    s+=t(x0,ya-ha-8,'held-out accuracy',{fs:11.5,w:600});
    const wm=6000;[0,2000,4000,6000].forEach(v=>{const y=yb-v/wm*hb;s+=line(x0,y,x1,y,'var(--line)')+t(x0-5,y+4,v?(v/1000)+'k':'0',{a:'end',fs:11,fill:'var(--mute)'})});
    s+=t(x0,yb-hb-8,'sum of squared weights',{fs:11.5,w:600});
    runs.forEach(([rn,lab,c],j)=>{const C=D.cur[rn].filter(x=>x[0]>=lo);
      s+=poly(C.map(x=>[X(x[0]),ya-x[3]*ha]),c,' stroke-width="2"');s+=poly(C.map(x=>[X(x[0]),yb-x[6]/wm*hb]),c,' stroke-width="2"');
      s+='<rect x="'+x0+'" y="'+(4+j*14)+'" width="10" height="10" fill="'+c+'"/>'+t(x0+14,13+j*14,lab,{fs:11.5})});
    [100,1000,10000,40000].forEach(v=>{s+=t(X(v),yb+14,v>=1000?(v/1000)+'k':String(v),{a:'middle',fs:11,fill:'var(--mute)'})});
    s+=t((x0+x1)/2,yb+28,'step (log scale)',{a:'middle',fs:11,fill:'var(--mute)'});
    wdf.innerHTML=ttl('Without weight decay the weights grow and it does not generalise (one run)')+RD.svg(W,H,s,'weight decay runs');
  });

  // Advanced A4: per-seed table
  const a4=$('it9-a4t');
  if(a4){const e=x=>x<0.01?x.toExponential(1).replace('e',' e'):x.toFixed(x<1?3:2);
    const rows=[['key frequencies',s=>D.fin[s].key.join(', ')],['held-out loss',s=>e(D.fin[s].test)],['held-out accuracy',s=>D.fin[s].test_acc.toFixed(4)],
      ['restricted loss (held-out)',s=>e(D.fin[s].rest)],['excluded loss (training)',s=>e(D.fin[s].excl)],['excluded accuracy (training)',s=>D.fin[s].excl_acc.toFixed(3)],
      ['random frequencies kept: median (range)',s=>{const a=D.fin[s].rand.slice().sort((p,q)=>p-q);return e((a[9]+a[10])/2)+' ('+e(a[0])+' to '+e(a[19])+')'}],
      ['neurons along key directions: loss',s=>e(D.fin[s].keep)],['neurons without them: loss',s=>e(D.fin[s].null)],
      ['sum of cosines: share of variance',s=>D.fin[s].fve.toFixed(3)],['fitted weights alpha',s=>D.fin[s].alpha.map(x=>x.toFixed(1)).join(', ')],
      ['neurons at 85% or more',s=>D.fin[s].neur.toFixed(3)],['right-answer logit: share explained by a - b',s=>D.fin[s].pizza.share.toFixed(2)],
      ['memorisation ends',s=>D.ph[s]?D.ph[s].mem_end.toLocaleString('en-GB'):''],['key waves alone: half right',s=>D.ph[s]?D.ph[s].restricted_acc_half.toLocaleString('en-GB'):''],
      ['cleanup starts',s=>D.ph[s]?D.ph[s].circuit_end.toLocaleString('en-GB'):''],['whole model: half right',s=>D.ph[s]?D.ph[s].test_acc_half.toLocaleString('en-GB'):''],
      ['cleanup ends',s=>D.ph[s]?D.ph[s].cleanup_end.toLocaleString('en-GB'):''],['held-out 0.99 (every 10 steps)',s=>D.g99[s].toLocaleString('en-GB')]];
    const cols=SEEDS.concat(['seed0_frac50']);
    let h='<table class="it9-t"><thead><tr><th>Measure</th>'+cols.map(c=>'<th class="n">'+(c==='seed0_frac50'?'seed 0, 50% of pairs':'seed '+c.slice(4))+'</th>').join('')+'</tr></thead><tbody>';
    rows.forEach(([lab,f])=>{h+='<tr><td>'+lab+'</td>'+cols.map(c=>'<td class="n">'+f(c)+'</td>').join('')+'</tr>'});
    a4.innerHTML=h+'</tbody></table>'}

  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));draws.forEach(f=>f());
})();
