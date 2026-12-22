// The figures of lesson 17. All data come from 22_js_ts_data.js (compute.py); only the four illustration intervals and the 200 ideas are typed in here.
(function(){
  if(!window.MWD||!window.RD||!window.TSD)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>MWD.fmt(v,d),G=(v,d)=>v.toFixed(d).replace('-','−'),D=TSD;
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:17});
  const anims=[],stat=[],truth='var(--c3)',model='var(--c1)',rival='var(--c4)',gold='var(--mw-p5)',ink='var(--ink)',mute='var(--mute)',line='var(--line)',bad='var(--c2)';
  const add=(k,n,draw,label)=>{if($('ts-'+k+'c'))anims.push(RD.anim({card:'ts-'+k+'c',ctl:'ts-'+k+'k',list:'sx-'+k,n,draw,label,ms:5200}))},say=(k,s)=>{$('ts-'+k+'n').innerHTML=s};
  const fixed=(id,f)=>{if($(id))stat.push(()=>f($(id),RD.width($(id))))};
  const R=(x,y,w,h,c,op,st)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" fill="'+c+'" fill-opacity="'+(op==null?1:op)+'"'+(st?' stroke="'+st+'" stroke-width="1.6"':'')+'/>';
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const Dot=(x,y,r,c,st)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+c+'" stroke="'+(st||'var(--card)')+'" stroke-width="'+(st?2:1.2)+'"/>',halo=s=>'<g class="hl">'+s+'</g>';
  const Iv=(a,b,m,y,c,w)=>Ln(a,y,b,y,c,w||4)+Ln(a,y-7,a,y+7,c,2.4)+Ln(b,y-7,b,y+7,c,2.4)+Dot(m,y,6,c);
  // a frame with an x axis. o: {xr, xt, xl, h, yt, yr (top) or [bottom, top], yl, yf, xf}; draw(X, Y, y0, y1, W) gives the marks
  function frame(el,o,draw){const W=RD.width(el),H=o.h||270,L=o.yl?48:14,pw=W-L-12,y0=12,ph=H-y0-(o.pb||(o.xl?42:24)),r=Array.isArray(o.yr)?o.yr:[0,o.yr||1],X=v=>L+(v-o.xr[0])/(o.xr[1]-o.xr[0])*pw,Y=v=>y0+ph-(v-r[0])/(r[1]-r[0])*ph;let b='';
    for(const v of o.yt||[])b+=Ln(L,Y(v),L+pw,Y(v),line,1)+T(L-6,Y(v)+4,o.yf?o.yf(v):F(v),{a:'end',fs:11,fill:mute});
    b+=draw(X,Y,y0,y0+ph,W);b+=Ln(L,y0+ph,L+pw,y0+ph,mute,1.2);for(const v of o.xt||[])b+=Ln(X(v),y0+ph,X(v),y0+ph+4,mute)+T(X(v),y0+ph+16,o.xf?o.xf(v):F(v),{a:'middle',fs:11,fill:mute});
    if(o.xl)b+=T(L+pw/2,y0+ph+(o.pb?o.pb-8:34),o.xl,{a:'middle',fs:12,fill:mute});if(o.yl)b+=T(12,y0+ph/2,o.yl,{a:'middle',fs:12,fill:mute,rot:-90});el.innerHTML=MWD.svg(W,H,b,o.label)}
  const step=(h,from,w,X,Y)=>{let p='M'+X(from).toFixed(1)+' '+Y(0).toFixed(1);h.forEach((v,k)=>{p+='V'+Y(v).toFixed(1)+'H'+X(from+(k+1)*w).toFixed(1)});return p+'V'+Y(0).toFixed(1)};

  // 1 sign flips. Histogram bins are a sixth of the real gain wide, so that bins 7 and up are at least as far out
  const g0=D.tw.gain.mean,bw=g0/6;
  add('nu',5,i=>{const el=$('ts-nuf');if(i<2){const flip=i===1,v=D.g.map((x,k)=>flip?x*D.sign[k]:x),avg=v.reduce((a,x)=>a+x,0)/20;
      frame(el,{h:280,xr:[-.7,19.7],yr:[-1.1,1.15],yt:[-1,0,1],yl:'gain',label:flip?'The twenty gains after one round of coins':'The twenty gains'},(X,Y,y0,y1)=>{const w=X(1)-X(0);let b='';
        v.forEach((x,k)=>{const f=flip&&D.sign[k]<0;b+='<g class="'+(f?'rd-new':'')+'">'+R(X(k)-w*.38,Math.min(Y(x),Y(0)),w*.76,Math.abs(Y(x)-Y(0)),f?bad:model,.75)+'</g>';if(f)b+=T(X(k),y1-4,'↕',{a:'middle',fs:13,fill:bad,w:700})});
        return b+Ln(X(-.7),Y(0),X(19.7),Y(0),mute,1.2)+Ln(X(-.7),Y(avg),X(19.7),Y(avg),ink,1.8,1)+halo(T(X(6.2),Y(avg)-7,'average '+G(avg,3),{fs:13,w:700}))})}
    else{const all=i===4,H=i===2?{}:all?D.dist:D.thousand,tot=all?1:1000,m=i===2?1:Math.max(...Object.values(H))/tot*1.15;
      frame(el,{h:280,xr:[-.38,.38],yr:m,yt:i===2?[]:[0,.05,.1],yl:i===2?'':'fraction of rounds',xt:[-.3,-.2,-.1,0,.1,.2,.3],xl:'average of twenty flipped gains',label:'Averages under the null'},(X,Y,y0,y1)=>{let b='';
        if(i===2)D.rounds.forEach((v,k)=>{const n=D.rounds.slice(0,k).filter(u=>Math.abs(X(u)-X(v))<11).length;b+=Dot(X(v),y1-9-n*13,6,mute)});
        else for(const k in H){const j=+k,a=j>0?(j-1)*bw:j*bw;b+=R(X(a)+.6,Y(H[k]/tot),X(bw)-X(0)-1.2,y1-Y(H[k]/tot),Math.abs(j)>6?bad:mute,Math.abs(j)>6?.85:.45)}
        for(const s of[-1,1])b+=Ln(X(s*g0),y0+18,X(s*g0),y1,bad,1.8,1)+halo(T(X(s*g0),y0+12,s>0?'our gain 0.195':'−0.195',{a:'middle',fs:12.5,w:600,fill:bad}));return b})}
    say('nu',['Twenty gains: average <b>0.195</b>','12 signs flipped: average <b>0.042</b>','Ten rounds of coins: none as far as 0.195','<b>83</b> of 1,000 rounds are as far from 0','84,452 of 1,048,576 = <b>0.081</b>'][i])},'Rounds of coins');

  // 2 two hundred ideas: 20 real ones first; found: 16 real and 9 empty ones
  const empty=[27,48,66,83,101,119,142,163,188];
  add('pv',4,i=>{const el=$('ts-pvf'),W=RD.width(el),c=(W-16)/20,r=c*.32;let b='';
    for(let k=0;k<200;k++){const x=8+(k%20+.5)*c,y=8+(Math.floor(k/20)+.5)*c,real=k<20,hit=real?i>=1&&k<16:i>=2&&empty.includes(k),dim=i===3&&!hit;b+='<g opacity="'+(dim?.18:1)+'">'+(hit?Dot(x,y,r+3.4,'none',ink):'')+Dot(x,y,r,real?truth:mute)+'</g>'}
    el.innerHTML=MWD.svg(W,10*c+16,b,'Two hundred ideas as dots');say('pv',['20 of 200 ideas really help','16 of the 20 are found, 4 are missed','9 of the 180 empty ones look significant','9 of 25 significant results are false: <b>36%</b>'][i])},'Ideas and tests');

  // 3 paired
  const kinds=[];D.a.forEach((a,k)=>{let q=kinds.find(q=>q.a===a&&q.b===D.b[k]);if(!q)kinds.push(q={a,b:D.b[k],g:D.g[k],n:0});q.n++});
  add('pa',3,i=>{const el=$('ts-paf'),t=D.tw,W=RD.width(el);
    if(i<2)frame(el,{h:270,xr:[0,3.7],xt:[0,1,2,3],xl:'loss',label:'Losses of the two models'},(X,Y,y0,y1)=>{const ya=y0+(i?52:60),yb=y1-(i?52:56);let b=halo(T(X(.02),i?ya-34:ya-18,'the model',{fs:13,w:600,fill:model}))+halo(T(X(.02),i?yb+38:yb-18,'the rival',{fs:13,w:600,fill:rival}));
      if(i){kinds.forEach(q=>{b+=Ln(X(q.a),ya,X(q.b),yb,mute,1+q.n*.9)});kinds.forEach(q=>{b+=Dot(X(q.a),ya,5+q.n*.6,model)+Dot(X(q.b),yb,5+q.n*.6,rival)})}
      const m=(q,y,s,c)=>i?Ln(X(q.mean),y-9,X(q.mean),y+9,ink,2.6)+halo(T(X(q.mean),y+(s<0?-17:25),G(q.mean,3),{a:'middle',fs:13,w:700})):Iv(X(q.low),X(q.high),X(q.mean),y,c)+halo(T(X(q.high)+10,y+5,G(q.mean,3)+(W>430?' ('+G(q.low,3)+' to '+G(q.high,3)+')':''),{fs:13,w:600}));
      return b+m(t.model,ya,-1,model)+m(t.rival,yb,1,rival)});
    else frame(el,{h:270,xr:[-1.35,2.35],xt:[-1,0,1,2],xl:'gain (model’s loss minus rival’s loss)',label:'The twenty gains'},(X,Y,y0,y1,W)=>{const ya=y0+92,yb=y1-44;let b=Ln(X(0),y0,X(0),y1,ink,1.4,1);kinds.forEach(q=>{b+=Dot(X(q.g),ya,5+q.n*.6,gold)});
      const near=(a,b_)=>kinds.filter(q=>q.g>a&&q.g<b_).reduce((s,q)=>s+q.n,0);b+=halo(T(X(-.1),ya-20,near(-1,0)+(W>430?' words just below 0':' words'),{a:'middle',fs:12.5}))+halo(T(X(.9),ya-20,near(.5,1)+(W>430?' words near 0.9':' words'),{a:'middle',fs:12.5}));
      return b+Iv(X(t.gain.low),X(t.gain.high),X(t.gain.mean),yb,gold)+halo(T(X(t.gain.high)+10,yb+5,'0.195'+(W>430?' (−0.028 to 0.417)':''),{fs:13,w:600}))+halo(T(X(t.gain.mean),yb-14,'average gain, 95% interval',{a:'middle',fs:12}))});
    say('pa',['Two error bars that overlap','A hard word is hard for both','The gains alone: 0.195, <b>−0.028 to 0.417</b>'][i])},'Two ways to compare');

  // 4 four reports (drawn for illustration)
  fixed('ts-ivf',(el,w)=>frame(el,{h:300,xr:[-1.15,2.5],xl:'gain',label:'Four intervals against zero and against the smallest gain that matters'},(X,Y,y0,y1)=>{const k=.8,rows=[[1.15,2.05,'real, and large enough',truth],[.12,.5,'real, but too small to matter',gold],[-.5,1.75,'not settled: too little data',bad],[-.3,.3,'no gain that matters',mute]];
    let b=Ln(X(0),y0+16,X(0),y1,ink,1.6)+Ln(X(k),y0+16,X(k),y1,ink,1.6,1)+T(X(0),y0+9,'0',{a:'middle',fs:12.5,w:600})+T(X(k),y0+9,'matters from here',{a:'middle',fs:12.5,w:600});
    rows.forEach((r,i)=>{const y=y0+58+i*53;b+=halo(T(X(-1.12),y-15,r[2],{fs:13,w:600}))+Iv(X(r[0]),X(r[1]),X((r[0]+r[1])/2),y,r[3])});return b}));

  // 5 where the true gain must lie: bells in standard errors, marks at 0, 1.960 and 2.802
  const BC=[null,1.95996,2.80159],pdf=x=>Math.exp(-x*x/2)/Math.sqrt(2*Math.PI);
  add('be',3,i=>{const c=BC[i],k=1.95996;frame($('ts-bef'),{h:300,pb:66,xr:[-3.6,6],yr:.54,xl:'gain in standard errors',label:['The bell around 0 and the line at 1.960','A bell centred on the line','A bell centred at 2.802, 0.842 beyond the line'][i]},(X,Y,y0,y1)=>{
      const area=(m,a,z,col,op)=>{let p='M'+X(a).toFixed(1)+' '+Y(0).toFixed(1);for(let x=a;x<z+.001;x+=.04)p+='L'+X(Math.min(x,z)).toFixed(1)+' '+Y(pdf(Math.min(x,z)-m)).toFixed(1);return '<path d="'+p+'L'+X(z).toFixed(1)+' '+Y(0).toFixed(1)+'Z" fill="'+col+'" fill-opacity="'+op+'"/>'};
      const curve=(m,col,w)=>{let p='';for(let x=-3.6;x<=6.001;x+=.05)p+=(p?'L':'M')+X(x).toFixed(1)+' '+Y(pdf(x-m)).toFixed(1);return '<path d="'+p+'" fill="none" stroke="'+col+'" stroke-width="'+w+'"/>'};
      const mark=(x,a,n,s,col)=>Ln(X(x),y1,X(x),y1+6,ink,1.6)+T(X(x)+(a==='end'?5:a==='start'?-5:0),y1+20,n,{a,fs:13,w:700,fill:col||ink})+T(X(x)+(a==='end'?5:a==='start'?-5:0),y1+35,s,{a,fs:12,fill:col||ink});
      let b='';if(c!=null)b+=area(c,-3.6,k,mute,.28)+area(c,k,6,gold,.8)+curve(c,gold,1.6);b+=area(0,-3.6,-k,bad,.8);if(c==null)b+=area(0,k,6,bad,.8);b+=curve(0,mute,1.8);
      b+=Ln(X(k),Y(.5),X(k),y1,ink,1.8,1)+Ln(X(-k),Y(.12),X(-k),y1,ink,1.2,1)+mark(0,'middle','0','no gain')+mark(k,'end','1.960','the line');
      if(i===1)b+=halo(T(X(6),Y(.3),'50%',{a:'end',fs:16,w:700}))+halo(T(X(6),Y(.3)+17,'pass',{a:'end',fs:13}));
      if(i===2){const y=Y(.455);b+=Ln(X(c),y-6,X(c),y1,gold,1.8)+mark(c,'start','2.802','the true gain')+halo(T(X(6),Y(.3),'80%',{a:'end',fs:16,w:700}))+halo(T(X(6),Y(.3)+17,'pass',{a:'end',fs:13}));
        b+=Ln(X(0),y-6,X(0),y+6,ink,1.4)+Ln(X(0),y,X(c),y,ink,1.4)+halo(T(X(k/2),y-7,'1.960',{a:'middle',fs:12.5,w:600}))+halo(T(X(k)+4,y-7,'+ 0.842',{a:'start',fs:12.5,w:600}))}
      return b});
    say('be',['With no gain, 5% of the measured gains pass <b>1.960</b>, on one side or the other','True gain <b>on the line</b>: half of the measured gains pass','True gain at 1.960 + 0.842 = <b>2.802</b>: 80 of 100 measured gains pass'][i])},'Where the true gain lies');

  // 5 power
  const NP=[10,20,24,40];add('po',4,i=>{const n=NP[i],h=D.H[n],z=D.H['null'+n],c=D.tc[n];frame($('ts-pof'),{h:270,xr:[-5,9],yr:.21,yt:[0,.05,.1,.15],yl:'fraction of tests',xt:[-4,-2,0,2,4,6,8],xl:'measured gain in standard errors',label:'Tests of '+n+' words'},(X,Y,y0,y1)=>{
      const cut=a=>{const r=a.slice(4,60);r[0]+=a.slice(0,4).reduce((s,v)=>s+v,0);r[55]+=a.slice(60).reduce((s,v)=>s+v,0);return r},q=cut(h),o=cut(z);let b='';
      q.forEach((v,k)=>{const x=-5+k*.25;if(v){const on=x+.125>c;b+=R(X(x)+.4,Y(v),X(.25)-X(0)-.8,y1-Y(v),on?gold:mute,on?.85:.4)}});
      b+='<path d="'+step(o.map(v=>v),-5,.25,X,Y)+'" fill="none" stroke="'+mute+'" stroke-width="1.8"/>';
      return b+Ln(X(c),y0+18,X(c),y1,ink,1.8,1)+halo(T(X(c),y0+11,'line: '+F(c,2),{a:'middle',fs:12.5,w:600}))+halo(T(X(6.4),y0+34,Math.round(100*D.pw[n])+'% found',{a:'middle',fs:14,w:700}))+halo(T(X(-3.1),y0+34,'no real gain',{a:'middle',fs:12,fill:mute}))});
    say('po','<b>'+n+' words:</b> the gain is found in <b>'+Math.round(100*D.pw[n])+'%</b> of the tests')},'Words per test');

  // 6 twenty stories, 109 sets
  const so=D.sets[0].map((m,k)=>[m,D.sets[1][k]]).sort((a,b)=>a[0]-b[0]);
  add('cl',3,i=>{const el=$('ts-clf'),f=D.f20,W=RD.width(el);
    if(i===0)frame(el,{h:250,xr:[2.75,3.55],xt:[2.8,3,3.2,3.4],xl:'loss',label:'Losses of the two grown models on twenty stories'},(X,Y,y0,y1)=>[['model','the grown model',model],['rival','its rival',rival]].map(([k,s,c],j)=>{const y=y0+62+j*78;return halo(T(X(2.77),y-20,s+': '+G(f[k].mean,3)+' ± '+G(f[k].half,3),{fs:13,w:600,fill:c}))+Iv(X(f[k].low),X(f[k].high),X(f[k].mean),y,c)}).join(''));
    else if(i===1)frame(el,{h:250,xr:[-.03,.1],xt:[-.02,0,.02,.04,.06,.08],xl:'gain',label:'The paired gain on twenty stories'},(X,Y,y0,y1)=>Ln(X(0),y0,X(0),y1,ink,1.4,1)+Iv(X(f.gain.low),X(f.gain.high),X(f.gain.mean),y0+100,gold,5)+halo(T(X(f.gain.mean),y0+74,'0.035 (0.008 to 0.062)',{a:'middle',fs:14,w:700}))+halo(T(X(0)-5,y0+14,'no difference',{a:'end',fs:12,fill:mute})));
    else frame(el,{h:290,xr:[-1,109],yr:[-.055,.1],yt:[-.04,0,.04,.08],yl:'gain',xl:'109 sets of twenty stories, sorted',label:'Gains with intervals of 109 sets'},(X,Y,y0,y1)=>so.map(([m,h],k)=>{const on=m-h>0;return Ln(X(k),Y(m-h),X(k),Y(Math.min(m+h,.1)),on?model:mute,W>430?2:1.3)+Dot(X(k),Y(m),1.6,on?model:mute,on?model:mute)}).join('')+Ln(X(-1),Y(0),X(109),Y(0),ink,1.6)+Ln(X(-1),Y(.0274),X(109),Y(.0274),truth,1.6,1)+halo(T(X(2),Y(.0274)-46,'all stories: 0.0274',{fs:12.5,w:600,fill:truth})));
    say('cl',['Two losses: the intervals overlap','The gain: <b>0.035 ± 0.027</b>, not 0','<b>64 of 109</b> sets find the gain'][i])},'Twenty stories');

  // 7 twenty equal rivals
  add('ma',4,i=>{const el=$('ts-maf');if(i<3){const[m,h]=D.many[i];frame(el,{h:280,xr:[.2,20.8],yr:[-.19,.215],yt:[-.1,0,.1,.2],yl:'measured gain',xt:[1,5,10,15,20],xl:'rival',label:'Twenty equal rivals, round '+(i+1)},(X,Y,y0,y1)=>{const best=m.indexOf(Math.max(...m));return Ln(X(.2),Y(0),X(20.8),Y(0),ink,1.6)+m.map((v,k)=>{const on=Math.abs(v)>h[k],c=on?bad:mute;return Ln(X(k+1),Y(v-h[k]),X(k+1),Y(v+h[k]),c,on?3:2)+Dot(X(k+1),Y(v),4.2,c)}).join('')+halo(T(X(best+1),Y(m[best]+h[best])-6,G(m[best],3),{a:'middle',fs:13,w:700}))})}
    else frame(el,{h:280,xr:[0,.18],yr:.24,yt:[0,.1,.2],yl:'fraction of rounds',xt:[0,.05,.1,.15],xl:'best gain among twenty equal rivals',label:'The best of twenty'},(X,Y,y0,y1)=>D.best.map((p,k)=>R(X(k*.01)+.6,Y(p),X(.01)-X(0)-1.2,y1-Y(p),bad,.6)).join('')+Ln(X(.0678),y0+20,X(.0678),y1,ink,1.8,1)+halo(T(X(.0678)+6,y0+16,'average 0.068',{fs:12.5,w:600}))+Ln(X(.0274),y0+46,X(.0274),y1,truth,1.8,1)+halo(T(X(.0274),y0+40,'our real rival',{a:'middle',fs:12.5,w:600,fill:truth})));
    say('ma',['Round 1: <b>two</b> "winners", best gain 0.088','Round 2: <b>one</b> "winner", best gain 0.081','Round 3: <b>two</b> "winners", best gain 0.117','The best of twenty equal rivals: <b>0.068</b> on average'][i])},'Rounds of twenty rivals');

  // 8 looks
  add('pe',3,i=>{const el=$('ts-pef');if(i<2)frame(el,{h:290,xr:[100,2060],yr:[-3.6,3.6],yt:[-1.96,0,1.96],yf:v=>G(v,v?2:0),yl:'standard errors',xt:[400,800,1200,1600,2000],xl:'words so far',label:'Twenty runs of a test without a real gain'},(X,Y)=>{let b='';D.paths.forEach(p=>{const end=Math.abs(p[9])>1.96,any=p.findIndex(v=>Math.abs(v)>1.96),on=i?any>=0:end;b+='<path d="'+p.map((v,k)=>(k?'L':'M')+X(200*(k+1)).toFixed(1)+' '+Y(v).toFixed(1)).join('')+'" fill="none" stroke="'+(on?bad:mute)+'" stroke-width="'+(on?2.4:1.1)+'" stroke-opacity="'+(on?1:.55)+'"/>'+(i?any>=0?Dot(X(200*(any+1)),Y(p[any]),6,bad):'':Dot(X(2000),Y(p[9]),end?6:3,end?bad:mute))});return b+Ln(X(100),Y(1.96),X(2060),Y(1.96),ink,1.6,1)+Ln(X(100),Y(-1.96),X(2060),Y(-1.96),ink,1.6,1)});
    else{const L=['1','2','5','10','20'];frame(el,{h:290,xr:[-.6,4.6],yr:.3,yt:[0,.05,.1,.2,.3],yf:v=>Math.round(v*100)+'%',yl:'false alarms',xt:[0,1,2,3,4],xf:k=>L[k],xl:'number of looks',label:'False alarms against the number of looks'},(X,Y,y0,y1)=>L.map((k,j)=>R(X(j)-22,Y(D.peek[k]),44,y1-Y(D.peek[k]),j?bad:mute,.7)+halo(T(X(j),Y(D.peek[k])-7,F(100*D.peek[k],1)+'%',{a:'middle',fs:13,w:700}))).join('')+Ln(X(-.6),Y(.05),X(4.6),Y(.05),ink,1.4,1))}
    say('pe',['One look at the end: <b>1 of 20</b> outside','Ten looks: <b>2 of 20</b> outside at some look','Ten looks: <b>20%</b> false alarms'][i])},'Looks');

  // 9 right or wrong: areas in proportion
  add('mt',3,i=>{const el=$('ts-mtf'),W=RD.width(el),q=D.right,tot=q.both+q.only_rival+q.only_model+q.neither,w=W-8,H=230;let b='';
    if(i<2){const dis=q.only_rival+q.only_model,w1=w*q.both/tot,w2=w*dis/tot,w3=w*q.neither/tot,h=H-64,y=34,hr=h*q.only_rival/dis,op=i?.12:.5;
      b+=R(4,y,w1-2,h,truth,op)+R(4+w1+w2+2,y,w3-2,h,mute,op)+R(4+w1,y,w2,hr-1,rival,.85)+R(4+w1,y+hr+1,w2,h-hr-1,model,.85);
      const L=(x,s,n,f)=>'<g opacity="'+(f?.35:1)+'">'+halo(T(x,y+h/2-4,s,{a:'middle',fs:13,w:600})+T(x,y+h/2+15,n,{a:'middle',fs:14,w:700}))+'</g>';b+=L(4+w1/2,'both right','1,399',i)+L(4+w1+w2+w3/2,'both wrong','2,926',i);
      b+=halo(T(4+w1+w2/2,y-12,'only the rival right: 232',{a:'middle',fs:13,w:600,fill:rival}))+halo(T(4+w1+w2/2,y+h+20,'only the model right: 218',{a:'middle',fs:13,w:600,fill:model}))}
    else{const nx=30,c=w/nx,r=c*.34;for(let k=0;k<450;k++){const x=4+(k%nx+.5)*c,y=6+(Math.floor(k/nx)+.5)*Math.min(c,13.5);b+=Dot(x,y,Math.min(r,5),k<232?rival:model)}const y=6+15*Math.min(c,13.5)+20;b+=T(4,y,'232 for the rival',{fs:13,w:600,fill:rival})+T(W-4,y,'218 for the model',{a:'end',fs:13,w:600,fill:model});el.innerHTML=MWD.svg(W,y+10,b,'450 disagreements as coins')}
    if(i<2)el.innerHTML=MWD.svg(W,H,b,'Words by who was right');say('mt',['Only 450 of 4,775 words tell the models apart','Agreements drop out','232 against 218: <b>0.66</b> standard deviations'][i])},'Right or wrong');

  // 10 the table
  add('ab',3,i=>{const el=$('ts-abf'),t=D.table,s=D.five,W=RD.width(el),wide=W<430?'wider':'32 more hidden units',nm=[i?'trick A = seed 4':'trick A',i?'trick B = seed 3':'trick B',wide];
    if(i<2)frame(el,{h:270,xr:[-.008,.034],xt:[0,.01,.02,.03],xl:'gain over the baseline',label:'The rows of the table'},(X,Y,y0,y1)=>Ln(X(0),y0,X(0),y1,ink,1.4,1)+['A','B','hidden'].map((k,j)=>{const y=y0+42+j*70,q=t[k],c=k==='hidden'?rival:i?mute:Math.abs(q.gain)>q.half?gold:mute;return halo(T(k==='hidden'?X(q.gain):X(.008),k==='hidden'?y-16:y+5,nm[j]+(k==='hidden'?'':': '+G(q.gain,4)),{a:k==='hidden'?'middle':'start',fs:13,w:600}))+Iv(X(q.gain-q.half),X(q.gain+q.half),X(q.gain),y,c)}).join(''));
    else frame(el,{h:270,xr:[2.914,2.957],xt:[2.92,2.93,2.94,2.95],xf:v=>v.toFixed(2),xl:'held-out loss (lower is better)',label:'Five seeds of each recipe'},(X,Y,y0,y1)=>[['model','baseline',model,66],['rival',wide,rival,154]].map(([k,l,c,dy])=>{const m=s['mean_'+k],y=y0+dy;return halo(T(X(m),y-22,l+', five seeds',{a:k==='model'&&W<430?'middle':'middle',fs:13,w:600,fill:c}))+Ln(X(m),y-13,X(m),y+13,ink,2)+s[k].map((v,j)=>Dot(X(v),y,6,c)+(k==='model'&&(j===0||j>2)?halo(T(X(v),y+(j===3?26:j===4?26:42),j===0?'baseline':j===3?'B':'A',{a:'middle',fs:12.5,w:600})):'')).join('')}).join(''));
    say('ab',['One run per row: trick A looks real','Tricks A and B: the same recipe, <b>other seeds</b>','Five seeds each: gain <b>0.0278 ± 0.0031</b>'][i])},'The rows and what is behind them');

  const redraw=()=>{stat.forEach(g=>g());anims.forEach(a=>a.redraw())};RD.onRender(redraw);RD.onResize(redraw);
})();
