// ---- Lesson 13's Reading figures. Data: window.L13 (22_js_l13_data.js); the world's system diagram: window.SWWD.
// Every figure is sized from its container and redrawn on resize. ----
(function(){
if(!window.L13||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L13,W=window.SWWD;
const r1=x=>Math.round(x*10)/10,esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.m?' marker-end="url(#l13ar)"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const DEFS='<defs><marker id="l13ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+DEFS+b+'</svg>';
const wid=el=>RD.width(el);
const usd=v=>'$'+Math.round(v).toLocaleString('en-US');
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const cap=(id,i,n,s)=>{const c=$(id);if(c)c.textContent='Step '+(i+1)+' of '+n+'. '+s};
const stepper=(k,n,draw,label,ms,list)=>{if(!$('l13-'+k))return null;const an=RD.anim({card:'l13-'+k+'-card',ctl:'l13-'+k+'-ctl',n:n,draw:draw,list:list||'sx-'+k,label:label,ms:ms||4600});RD.onResize(()=>an.redraw());return an};

reg(()=>{const el=$('l13-sys');if(el)W.draw(el,'systemDiagram',{blocks:['model','db'],hl:'model',wall:{at:'model',label:'wrong, but no error'}})});
reg(()=>{const el=$('l13-sumsys');if(el)W.draw(el,'systemDiagram',{blocks:['db','queue','obs','model'],hl:'model',notes:{queue:'a table + workers',model:'deadline, fallback'}})});

// 1. the cost of each way of deciding: looks and misses, stacked
reg(()=>{const el=$('l13-cost');if(!el)return;const w=wid(el),rows=D.cost.slice(0,3),x0=78,x1=w-58,mx=860,bh=30,g=20;let b='',y=8;
  rows.forEach(r=>{const a=(x1-x0)*r[1]/mx,m=(x1-x0)*r[2]/mx;b+=T(x0-8,y+20,r[0],{a:'end',w:600})+R(x0,y,a,bh,'var(--c1)')+R(x0+a,y,m,bh,'var(--bad)')+T(x0+a+m+7,y+20,usd(r[1]+r[2]),{w:700,fs:13});
    if(m>70)b+=T(x0+a+m/2,y+20,usd(r[2]),{a:'middle',fill:'#fff',fs:11.5});if(a>44)b+=T(x0+a/2,y+20,usd(r[1]),{a:'middle',fill:'#fff',fs:11.5});y+=bh+g});
  el.innerHTML=SVG(w,y-6,b,'Cost per 1,000 conversations: '+rows.map(r=>r[0]+' '+usd(r[1]+r[2])).join(', '))});

// 2. one conversation, counted twice
const SK=['Eight rows in the table: four from the user, four replies.','Training counted the four blue rows: '+Math.round(D.ex.p*100)+'%, below the line at 20%.','The other service counted all eight: '+Math.round(D.ex.ps*100)+'%, above the line, so it flags.','All 20,000 conversations: the same model, the wrong count in the second bar.'];
stepper('sk',4,i=>{const el=$('l13-sk'),w=wid(el),H=312;let b='';
  if(i<3){const bw=Math.min(190,w*0.5),x=6,rh=24;for(let k=0;k<8;k++){const u=k%2===0,on=i===0||(i===1?u:true),n=i===1?(u?k/2+1:''):i===2?k+1:'';
      b+=R(x+(u?0:18),8+k*(rh+5),bw-18,rh,u?'var(--c1)':'var(--c4)',{rx:6,op:on?0.9:0.18})+T(x+(u?0:18)+10,24+k*(rh+5),u?'user':'reply',{fill:on?'#fff':'var(--mute)',fs:12,w:600});
      if(n!=='')b+=T(x+(u?0:18)+bw-28,24+k*(rh+5),n,{fill:'#fff',fs:12.5,w:700,a:'end'})}
    if(i){const p=i===1?D.ex.p:D.ex.ps,gx=x+bw+24,gw=w-gx-8,hit=p>0.2;b+=T(gx,24,i===1?'count: 4':'count: 8',{fs:16,w:700})+T(gx,54,'chance that a',{fs:11.5,fill:'var(--mute)'})+T(gx,69,'person is needed',{fs:11.5,fill:'var(--mute)'});
      const sx=v=>gx+gw*v/0.5;b+=R(gx,84,gw,24,'var(--soft)',{s:'var(--line)'})+R(gx,84,gw*p/0.5,24,hit?'var(--bad)':'var(--good)')+L(sx(0.2),78,sx(0.2),114,'var(--ink)',{w:1.6,d:'4 3'})+T(sx(0.2),128,'20%',{a:'middle',fs:11.5});
      b+=T(gx,156,Math.round(p*100)+'%: '+(hit?'flagged':'not flagged'),{fs:14,w:700,fill:hit?'var(--bad)':'var(--good)'})}
  }else{const x0=6,mx=520,rows=[D.cost[2],D.cost[3]];let y=10;rows.forEach((r,k)=>{const s=(w-70)/mx,a=r[1]*s,m=r[2]*s;b+=T(x0,y+12,(k?'counting replies too: ':'counting as in training: ')+D.flags[k].toLocaleString('en-US')+' flags',{fs:12.5,w:600})+R(x0,y+20,a,30,'var(--c1)')+R(x0+a,y+20,m,30,'var(--bad)')+T(x0+a/2,y+40,'looks '+usd(r[1]),{a:'middle',fill:'#fff',fs:11})+T(x0+a+m/2,y+40,m>70?'missed '+usd(r[2]):usd(r[2]),{a:'middle',fill:'#fff',fs:11})+T(x0+a+m+6,y+41,usd(r[1]+r[2]),{w:700,fs:13});y+=84});
    b+=T(x0,y+6,'per 1,000 conversations',{fs:11.5,fill:'var(--mute)'})}
  el.innerHTML=SVG(w,H-70,b,SK[i]);cap('l13-sk-cap',i,4,SK[i])},'Step');

// 3. eight weeks
const LP=['Setup: up, the share of the needed conversations that the model missed; across, the week.','The bug starts in week 4, and the misses jump.','The dotted line is what the dashboard shows: how many flags were right. It does not fall.','The numbers at the bottom: what the random looks found among conversations nobody flagged.','The blue line trained with those labels: it recovers. The orange line did not.'];
stepper('lp',5,i=>{const el=$('l13-lp'),w=wid(el),H=300,x0=36,x1=w-12,y0=12,y1=206,X=k=>x0+(x1-x0)*(k+0.5)/8,Y=v=>y1-(y1-y0)*v/0.8,LPD=D.loop;let b='';
  [0,0.2,0.4,0.6,0.8].forEach(v=>b+=L(x0,Y(v),x1,Y(v),'var(--line)')+T(x0-6,Y(v)+4,Math.round(v*100)+'%',{a:'end',fs:11,fill:'var(--mute)'}));
  const upto=i===0?3:8;
  if(i>0)b+=R(x0+(x1-x0)*3/8,y0,(x1-x0)*5/8,y1-y0,'var(--bad)',{op:0.07})+T(x0+(x1-x0)*3/8+5,y0+13,'billing bug',{fs:11.5,fill:'var(--bad)',w:600});
  for(let k=0;k<8;k++)b+=T(X(k),y1+17,k+1,{a:'middle',fs:11.5,fill:'var(--mute)'});b+=T(x1,y1+33,'week',{a:'end',fs:11,fill:'var(--mute)'});
  const ln=(a,c,n,d,dots)=>{let s='';for(let k=1;k<n;k++)s+=L(X(k-1),Y(a[k-1]),X(k),Y(a[k]),c,{w:2.4,d:d});if(dots)for(let k=0;k<n;k++)s+='<circle cx="'+r1(X(k))+'" cy="'+r1(Y(a[k]))+'" r="3.6" fill="'+c+'"/>';return s};
  if(i>=2)b+=ln(LPD.prec,'var(--mute)',8,'2 4')+T(X(0)-6,Y(LPD.prec[0])+17,'flags that were right',{fs:11.5,fill:'var(--mute)'});
  b+=ln(LPD.miss,'var(--bad)',i===1?4:upto,null,1);b+=T(X(0)-6,Y(LPD.miss[0])+18,'missed',{fs:11.5,fill:'var(--bad)',w:600});
  if(i>=4)b+=ln(LPD.missr,'var(--c1)',8,null,1)+T(X(7)+4,Y(LPD.missr[7])+20,'missed, with random looks',{a:'end',fs:11.5,fill:'var(--c1)',w:600});
  if(i>=3){b+=T(x0,y1+54,'needed help, found by the 2% random looks:',{fs:11.5,w:600});LPD.found.forEach((f,k)=>{b+=R(X(k)-14,y1+62,28,22,k===3?'var(--bad)':'var(--soft)',{rx:5,s:'var(--line)'})+T(X(k),y1+77,f,{a:'middle',fs:12,w:700,fill:k===3?'#fff':'var(--ink)'})})}
  el.innerHTML=SVG(w,H,b,LP[i]);cap('l13-lp-cap',i,5,LP[i])},'Step',5600);

// 4. the staged rollout
const RO=['Shadow: all conversations also go to B, but only A decides. B lost here, so it stops at this step.','Canary: if B survives, it decides for 5% of the users.','A/B test: half and half, split at random, and the costs are compared.'];
stepper('ro',3,i=>{const el=$('l13-ro'),w=wid(el),H=272,bw=Math.min(120,w*0.27),xm=w/2-bw/2,xr=w-bw-4,G=(x,y,h,t,s,c)=>R(x,y,bw,h,'var(--card)',{rx:8,s:c,sw:2})+T(x+bw/2,y+h/2-1,t,{a:'middle',w:700,fs:13,fill:c})+T(x+bw/2,y+h/2+15,s,{a:'middle',fs:11,fill:'var(--mute)'});let b='';
  ['1 Shadow','2 Canary','3 A/B test'].forEach((t,k)=>{const sw=(w-8)/3;b+=R(4+k*sw,4,sw-6,28,k===i?'var(--acc)':'var(--soft)',{rx:7})+T(4+k*sw+(sw-6)/2,23,t,{a:'middle',w:700,fs:12.5,fill:k===i?'#fff':'var(--mute)'})});
  b+=G(4,112,60,'Users','all of them','var(--ink)')+G(xm,60,58,'Model A','today\'s','var(--c1)')+G(xm,168,58,'Model B','the candidate','var(--c4)')+G(xr,60,58,'Decision','a person looks','var(--good)');
  const wA=i===0?6:i===1?5.7:3.4,wB=i===0?6:i===1?1.2:3.4;
  b+=L(4+bw,134,xm-4,92,'var(--c1)',{w:wA})+L(4+bw,152,xm-4,194,'var(--c4)',{w:wB,d:i===0?'7 5':null})+L(xm+bw,89,xr-4,89,'var(--c1)',{w:Math.max(2,wA*0.6),m:1});
  const sA=['100%','95%','50%'][i],sB=['a copy','5%','50%'][i];b+=T(4+bw-3,102,sA,{a:'end',w:700,fs:12.5,fill:'var(--c1)'})+T(4+bw-3,192,sB,{a:'end',w:700,fs:12.5,fill:'var(--c4)'});
  if(i===0)b+=L(xm+bw,197,xr-4,197,'var(--c4)',{w:2,d:'5 4',m:1})+G(xr,168,58,'A log','nobody acts','var(--mute)');else b+=L(xm+bw,185,xr+bw/2,122,'var(--c4)',{w:Math.max(1.6,wB*0.6),m:1});
  b+=T(w/2,252,['Question: is B as good on live data?','Question: does anything break?','Question: do B\'s decisions cost less?'][i],{a:'middle',w:600,fs:13});
  el.innerHTML=SVG(w,H-8,b,RO[i]);cap('l13-ro-cap',i,3,RO[i])},'Step');

// 5. one call: the breaker, the main provider with its deadline, the second provider
const FB=['The breaker decides first. Closed: go on to the main provider. Open: the second provider, at once.','The main provider gets 2 seconds for its first token.','The first token is here: the reply streams, and the count goes back to zero.','No token: the breaker counts a failure, and the second provider gets the call.'];
stepper('fk',4,i=>{const el=$('l13-fk'),w=wid(el),H=270,nr=w<420,bw=nr?88:132,bh=58,xa=2,xr=w-bw-2,xb=(xa+xr)/2,yt=34,yb=166;let b='';
  const B=(x,y,t,s,c,on)=>'<g opacity="'+(on?1:0.45)+'">'+R(x,y,bw,bh,'var(--soft)',{s:c,sw:on?2:1.2,rx:8})+T(x+bw/2,y+25,t,{a:'middle',w:600,fs:nr?11.5:13})+T(x+bw/2,y+43,s,{a:'middle',fs:nr?10.5:11.5,fill:'var(--mute)'})+'</g>';
  const g='var(--good)',r='var(--bad)',c='var(--c1)',m='var(--mute)',ym=yt+bh/2,ys=yb+bh/2;
  b+=B(xa,yt,'the app','one message',c,true)+B(xb,yt,'breaker',['open or closed?','closed','failures: 0','failures + 1'][i],i===3?r:c,i!==1)+B(xr,yt,nr?'main':'main provider',['','at most 2 s','first token','error, silence'][i],i===2?g:i===3?r:c,i>0)+B(xr,yb,nr?'second':'second provider',i===3?'at most 2 s':i===0?'if open':'',i===3?g:m,i===0||i===3);
  b+=L(xa+bw+2,ym,xb-3,ym,c,{w:2,m:1});
  if(i===0)b+=L(xb+bw+2,ym,xr-3,ym,c,{w:2,d:'5 4',m:1});if(i===1)b+=L(xb+bw+2,ym,xr-3,ym,c,{w:3,m:1});if(i===2)b+=L(xr-3,ym,xb+bw+3,ym,g,{w:3,m:1});if(i===3)b+=L(xb+bw+2,ym,xr-3,ym,r,{w:2,d:'5 4'});
  if(i===0||i===3)b+=L(xb+bw/2,yt+bh+2,xb+bw/2,ys,i?g:m,{w:i?3:2,d:i?null:'5 4'})+L(xb+bw/2,ys,xr-3,ys,i?g:m,{w:i?3:2,d:i?null:'5 4',m:1});
  b+=T(xa,H-14,['Which way?','Waiting for the first token','The user reads the main provider\'s reply','The user reads the second provider\'s reply'][i],{w:700,fs:12.5,fill:i>1?g:'var(--ink)'});
  el.innerHTML=SVG(w,H,b,FB[i]);cap('l13-fk-cap',i,4,FB[i])},'Step',5200);

// 6. the bill, by messages a day (log scales)
reg(()=>{const el=$('l13-bill');if(!el)return;const w=wid(el),H=316,x0=58,x1=w-12,y0=14,y1=262,lx=v=>x0+(x1-x0)*(Math.log10(v)-3)/5,ly=v=>y1-(y1-y0)*(Math.log10(v)+1)/7,B=D.bill;let b='';
  const cl='<clipPath id="l13bc"><rect x="'+x0+'" y="'+y0+'" width="'+(x1-x0)+'" height="'+(y1-y0)+'"/></clipPath>';
  [0.1,1,10,100,1e3,1e4,1e5,1e6].forEach(v=>b+=L(x0,ly(v),x1,ly(v),'var(--line)')+T(x0-6,ly(v)+4,'$'+(v>=1e6?'1M':v>=1e3?v/1e3+'k':v),{a:'end',fs:11,fill:'var(--mute)'}));
  [[1e3,'1,000'],[1e4,'10,000'],[1e5,'100,000'],[1e6,'1M'],[1e7,'10M'],[1e8,'100M']].forEach((v,k)=>{b+=L(lx(v[0]),y1,lx(v[0]),y1+4,'var(--mute)')+T(lx(v[0]),y1+17,v[1],{a:k===0?'start':k===5?'end':'middle',fs:10.5,fill:'var(--mute)'})});
  b+=T((x0+x1)/2,y1+36,'messages a day; up: dollars a day',{a:'middle',fs:11.5,fill:'var(--mute)'});
  const line=(p,c)=>'<g clip-path="url(#l13bc)">'+L(lx(1e3),ly(1e3*p),lx(1e8),ly(1e8*p),c,{w:2.6})+'</g>';b+=cl+line(B.sonnet,'var(--c4)')+line(B.haiku,'var(--c1)');
  const n=m=>Math.max(2,Math.ceil(Math.ceil(m/86400*B.peak/B.good-1e-9)*1.5));let d='',pv=null;for(let k=0;k<=600;k++){const m=Math.pow(10,3+5*k/600),c=n(m)*B.gpu;d+=(k?(pv!==c?'L'+r1(lx(m))+' '+r1(ly(pv)):'')+'L':'M')+r1(lx(m))+' '+r1(ly(c));pv=c}
  b+='<path d="'+d+'" fill="none" stroke="var(--c2)" stroke-width="2.6"/>';
  b+=T(lx(2.2e5),ly(2.2e5*B.sonnet)-12,'Sonnet 5.6',{a:'end',w:700,fill:'var(--c4)'})+T(lx(2.6e4),ly(2.6e4*B.haiku)+20,'Haiku 5.5',{w:700,fill:'var(--c1)'})+T(lx(1.15e3),ly(n(1e3)*B.gpu)-9,'own GPUs',{w:700,fill:'var(--c2)'});
  b+=L(lx(1e7),y0,lx(1e7),y1,'var(--mute)',{d:'3 4'})+T(lx(1e7)-4,y1-8,'lesson 6',{a:'end',fs:11,fill:'var(--mute)'});
  el.innerHTML=SVG(w,H-10,b,'Dollars a day against messages a day for Sonnet 5.6, Haiku 5.5 and own GPUs')});

// 7. prompt caching: five turns, two layouts
(function(){let mode='before';const n=5;
  const an=stepper('pc',n,i=>{const el=$('l13-pc'),w=wid(el),C=D.conv[mode],x0=52,x1=w-62,mx=C[4].in,X=v=>x0+(x1-x0)*v/mx;let b='',sum=0;
    C.forEach((t,k)=>{const y=22+k*40,on=k<=i;if(!on){b+=T(x0-8,y+17,'turn '+(k+1),{a:'end',fill:'var(--mute)'});return}sum+=t.usd;
      b+=T(x0-8,y+17,'turn '+(k+1),{a:'end',w:k===i?700:400})+R(X(0),y,X(t.c)-X(0),24,'var(--good)')+R(X(t.c),y,X(t.in)-X(t.c),24,'var(--c2)')+T(X(t.in)+5,y+17,'$'+t.usd.toFixed(4),{fs:11.5});
      if(X(t.in-t.c)-X(0)>60)b+=T((X(t.c)+X(t.in))/2,y+16,(t.in-t.c).toLocaleString('en-US'),{a:'middle',fs:11.5,fill:'#fff',w:600});
      if(t.c)b+=T((X(0)+X(t.c))/2,y+16,t.c.toLocaleString('en-US'),{a:'middle',fs:11.5,fill:'#fff',w:600})});
    b+=T(x0,12,'tokens in, and the cost of the turn',{fs:11.5,fill:'var(--mute)'})+T(x0,240,'So far: $'+sum.toFixed(4),{fs:15,w:700});
    el.innerHTML=SVG(w,250,b,(mode==='before'?'Time first':'Time last')+', turn '+(i+1));cap('l13-pc-cap',i,n,(mode==='before'?'The time comes first: nothing matches the turn before.':i?'The time comes last: only the end of the prompt is new.':'The time comes last; this first turn fills the cache.'))},'Turn',3600,'sx-pc-before');
  const seg=$('l13-pc-seg');if(seg&&an)RD.seg(seg,m=>{mode=m;['before','after'].forEach(x=>$('sx-pc-'+x).hidden=x!==m);an.reset(n,'sx-pc-'+m)});
})();

// 8. the design ladder
const LD=[['Prompt','instructions + examples','polite, short, on topic?','passes'],['Retrieval','facts from the help pages','"the price since Monday?"','needs facts'],['Fine-tuning','a manner, learned','"always in our form?"','needs a habit'],['Workflow or agent','several calls','"cancel and refund me"','needs steps']];
const LC=['Start here, and test it.','The model lacks a fact: look it up and put it into the prompt.','The model knows enough but does not behave: train it further.','One call is not enough: several, in a fixed or a chosen order.'];
stepper('ld',4,i=>{const el=$('l13-ld'),w=wid(el),H=272,bh=54;let b='';LD.forEach((s,k)=>{const y=H-14-(k+1)*(bh+9),ind=k*Math.min(26,w*0.05),on=k<=i,cur=k===i,ww=w-8-ind;
    b+=R(4+ind,y,ww,bh,cur?'var(--acc2)':'var(--card)',{rx:8,s:cur?'var(--acc)':'var(--line)',sw:cur?2.2:1.2,op:1});
    b+='<g opacity="'+(on?1:0.35)+'">'+T(16+ind,y+22,(k+1)+' '+s[0],{w:700,fs:13,fill:cur?'var(--acc)':'var(--ink)'})+T(16+ind,y+41,s[1],{fs:11.5,fill:'var(--mute)'});
    b+=(w>400?T(w-14,y+22,k?'failed test:':'first test:',{a:'end',fs:11,fill:k?'var(--bad)':'var(--good)',w:600})+T(w-14,y+41,s[2],{a:'end',fs:11.5}):'')+'</g>'});
  el.innerHTML=SVG(w,H,b,LD[i][0]);cap('l13-ld-cap',i,4,LC[i])},'Step');
})();
