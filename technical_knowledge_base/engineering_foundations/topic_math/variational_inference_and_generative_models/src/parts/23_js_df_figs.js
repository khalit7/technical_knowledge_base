// The Reading tab's figures of lesson 21. Everything is worked out here from the two pauses (DF) and compared with out/numbers.json by check_stages.mjs.
// Colours: data and truth green, the model blue, a guess or a walk orange, the clue purple.
(function(){
  if(!window.MWD||!window.RD)return;const $=id=>document.getElementById(id),T=MWD.text,F=(v,d)=>v.toFixed(d).replace('-','−');
  const strip=$('pz-strip');if(strip)strip.innerHTML=MWD.strip({lesson:21});
  const D=[-5,10],P=[2/3,1/3],bell=(x,m,s)=>Math.exp(-(((x-m)/s)**2)/2)/(s*Math.sqrt(2*Math.PI));
  const share=(x,s,p=P)=>{const l=D.map((d,k)=>Math.log(p[k])-(((x-d)/s)**2)/2),m=Math.max(...l),w=l.map(v=>Math.exp(v-m)),t=w[0]+w[1];return w.map(v=>v/t)};
  const guess=(x,s,p)=>{const w=share(x,s,p);return w[0]*(x-D[0])/s+w[1]*(x-D[1])/s},q=(x,s)=>P[0]*bell(x,D[0],s)+P[1]*bell(x,D[1],s);
  const LAD=[64,32,16,8,4,2,0],walk=(x,l)=>{const o=[x];for(let i=0;i+1<l.length;i++){x-=(l[i]-l[i+1])*guess(x,l[i]);o.push(x)}return o};
  window.DF={share,guess,walk,LAD};
  const truth='var(--c3)',model='var(--c1)',go='var(--c2)',clue='var(--c4)',ink='var(--ink)',mute='var(--mute)',line='var(--line)';
  const add=(k,n,draw,label)=>{if($('df-'+k+'c'))RD.anim({card:'df-'+k+'c',ctl:'df-'+k+'k',list:'sx-'+k,n,draw,label,ms:5600})};
  const Ln=(a,b,c,d,col,w,dash)=>'<line x1="'+a.toFixed(1)+'" y1="'+b.toFixed(1)+'" x2="'+c.toFixed(1)+'" y2="'+d.toFixed(1)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(dash?' stroke-dasharray="5 4"':'')+'/>';
  const Dot=(x,y,r,c)=>'<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+r+'" fill="'+c+'" stroke="var(--card)" stroke-width="2"/>';
  const Arr=(a,b,y,col,w)=>{const s=Math.sign(b-a)||1;return Ln(a,y,b-s*7,y,col,w||3)+'<path d="M'+b.toFixed(1)+' '+y+'l'+(-s*10)+' -6v12z" fill="'+col+'"/>'};
  const Cur=(f,a,b,X,Y,col,o)=>{o=o||{};let d='';for(let k=0;k<=200;k++){const v=a+(b-a)*k/200;d+=(k?'L':'M')+X(v).toFixed(1)+' '+Y(f(v)).toFixed(1)}return(o.fill?'<path d="'+d+'L'+X(b).toFixed(1)+' '+Y(0).toFixed(1)+'L'+X(a).toFixed(1)+' '+Y(0).toFixed(1)+'Z" fill="'+col+'" fill-opacity="'+o.fill+'"/>':'')+'<path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="'+(o.w||2.4)+'" stroke-opacity="'+(o.op||1)+'"/>'};
  const halo=s=>'<g class="hl">'+s+'</g>',set=(id,s)=>{$(id).innerHTML=s};
  const axis=(X,B,L,R,ts,name)=>Ln(L,B,R,B,mute,1)+ts.map(t=>Ln(X(t),B,X(t),B+4,mute,1)+T(X(t),B+18,F(t,0),{a:'middle',fs:12,fill:mute})).join('')+(name?T((L+R)/2,B+36,name,{a:'middle',fs:12,fill:mute}):'');

  // 1 the crowd at five levels
  const AD=[[0,18,[-15,-5,0,10,15]],[2,18,[-15,-5,0,10,15]],[4,24,[-20,-5,0,10,20]],[8,36,[-30,-15,0,15,30]],[64,200,[-200,-100,0,100,200]]];
  add('ad',5,i=>{const W=RD.width($('df-adf')),H=236,[s,r,ts]=AD[i],X=v=>14+(W-28)*(v+r)/(2*r),B=H-44,top=s?Math.max(q(D[0],s),q(0,s),q(-1.5,s)):1,Y=v=>B-(B-26)*v/top;let b=axis(X,B,8,W-8,ts,'the number (level '+s+')');
    if(!s)D.forEach((d,k)=>{const y=B-(B-26)*P[k];b+='<rect x="'+(X(d)-9).toFixed(1)+'" y="'+y.toFixed(1)+'" width="18" height="'+(B-y).toFixed(1)+'" rx="3" fill="'+truth+'" fill-opacity=".75"/>'+T(X(d),y-7,['2/3','1/3'][k],{a:'middle',fs:13,w:600})});
    else b+=Cur(v=>q(v,s),-r,r,X,Y,truth,{fill:.22});
    const x=10-.6*s;b+=Dot(X(x),B-1,6.5,go)+(s?halo(T(X(x)+(s===64?-10:0),B-13,F(x,1),{a:'middle',fs:13,w:700,fill:go})):'');
    set('df-adf',MWD.svg(W,H,b,'The crowd at noise level '+s));
    set('df-adn',s?'Level '+s+': 10 + '+s+' × (−0.6) = '+F(x,1):'Clean: two pauses, and nothing between them')},'Levels');

  // 2 two pasts of 5.2
  add('gu',5,i=>{const W=RD.width($('df-guf')),H=210,X=v=>16+(W-32)*(v+8)/21,B=H-46,w=share(5.2,8),e=guess(5.2,8);let b=axis(X,B,8,W-8,[-5,0,5,10],'the number');
    D.forEach((d,k)=>{const op=i<3?.8:.25+.75*w[k];b+='<rect x="'+(X(d)-7).toFixed(1)+'" y="'+(B-22)+'" width="14" height="22" rx="3" fill="'+truth+'" fill-opacity="'+op+'"/>'});
    b+=Ln(X(5.2),24,X(5.2),B,ink,1.4,1)+halo(T(X(5.2),17,'5.2',{a:'middle',fs:14,w:700}));
    if(i>=1)b+=Arr(X(-5),X(5.2),62,i===4?line:go,i>=3?8*w[0]:3)+halo(T((X(-5)+X(5.2))/2,51,'noise 1.275'+(i>=3?', share 0.5151':''),{a:'middle',fs:12.5,w:600}));
    if(i>=2)b+=Arr(X(10),X(5.2),96,i===4?line:go,i>=3?8*w[1]:3)+halo(i>=3?T(X(10)+4,85,'−0.6, share 0.4849',{a:'end',fs:12.5,w:600}):T((X(10)+X(5.2))/2,85,'noise −0.6',{a:'middle',fs:12.5,w:600}));
    if(i===4){const c=5.2-8*e;b+=Arr(X(c),X(5.2),128,model,4)+halo(T(X(c)-8,132,'average 0.3658',{a:'end',fs:12.5,w:700,fill:model}))+Dot(X(c),B,6,model)+halo(T(X(c),B-12,'2.274',{a:'middle',fs:12.5,w:700,fill:model}))}
    set('df-guf',MWD.svg(W,H,b,'The two ways to reach 5.2'));
    set('df-gun',['Seen: 5.2 at level 8','From −5: (5.2 + 5) ÷ 8 = 1.275','From 10: (5.2 − 10) ÷ 8 = −0.6','Shares 0.5151 and 0.4849','Best guess: noise 0.3658, clean 2.274'][i])},'Steps');

  // 3 the slope of ln q
  add('sc',4,i=>{const W=RD.width($('df-scf')),H=250,a=-25,z=30,X=v=>36+(W-48)*(v-a)/(z-a),B=H-44,f=i===0?v=>Math.log(bell(v,10,8)):i===1?v=>Math.log(bell(v,-5,8)):v=>Math.log(q(v,8)),hi=-1.9,lo=-9,Y=v=>14+(B-14)*(hi-v)/(hi-lo);let b=axis(X,B,30,W-8,[-20,-10,0,10,20,30],'the number at level 8');
    [-3,-5,-7,-9].forEach(v=>{b+=Ln(30,Y(v),W-8,Y(v),line,1)+T(26,Y(v)+4,F(v,0),{a:'end',fs:12,fill:mute})});{let u=a,w=z;while(f(u)<lo)u+=.1;while(f(w)<lo)w-=.1;b+=Cur(f,u,w,X,Y,truth)}
    const sl=[.075,-1.275/8,-guess(5.2,8)/8,-guess(5.2,8)/8][i],y0=f(5.2);b+=Ln(X(-6.8),Y(y0-12*sl),X(17.2),Y(y0+12*sl),go,3)+Dot(X(5.2),Y(y0),6,go);
    if(i<2)b+=halo(T(X(i?-5:10),Y(f(i?-5:10))+34,i?'around −5':'around 10',{a:'middle',fs:12.5,fill:truth,w:600}));
    if(i===3)b+=Arr(X(5.2),X(5.2+64*sl),B-14,go,4)+halo(T(X(6.4),B-10,'5.2 → 2.27',{fs:13,w:700,fill:go}));
    set('df-scf',MWD.svg(W,H,b,'ln of the height, and its slope at 5.2'));
    set('df-scn',['Long pauses: slope 0.075','Short pauses: slope −0.159','The crowd: slope −0.0457','5.2 + 64 × (−0.0457) = 2.27'][i])},'Steps');

  // 4 six paths
  const S0=[-90,-45,-12,15,36,80],PA=S0.map(x=>walk(x,LAD)),RG=[110,60,34,24,17,14,13];window.DF.paths=PA;
  add('wa',7,i=>{const W=RD.width($('df-waf')),row=44,H=7*row+18,L=58,X=(v,k)=>L+(W-L-10)*(v+RG[k])/(2*RG[k]),Y=k=>30+k*row;let b='';
    LAD.forEach((s,k)=>{const top=s?Math.max(q(-5,s),q(0,s),q(-1.5,s)):1;b+=T(2,Y(k)+4,'level '+s,{fs:12.5,w:k===i?700:400,fill:k===i?ink:mute})+Ln(L,Y(k),W-8,Y(k),line,1);
      if(s&&k<=i)b+=Cur(v=>q(v,s),-RG[k],RG[k],v=>X(v,k),v=>Y(k)-26*v/top,truth,{fill:k===i?.28:.1,w:1.2,op:k===i?1:.4});
      D.forEach(d=>{b+=Ln(X(d,k),Y(k)-5,X(d,k),Y(k)+5,truth,2.4)})});
    PA.forEach(p=>{for(let k=0;k<i;k++)b+=Ln(X(p[k],k),Y(k),X(p[k+1],k+1),Y(k+1),go,1.8);for(let k=0;k<=i;k++)b+=Dot(X(p[k],k),Y(k),k===i?6:3.4,go)});
    b+=T(X(-5,6),H-2,'−5',{a:'middle',fs:12.5,w:600,fill:truth})+T(X(10,6),H-2,'10',{a:'middle',fs:12.5,w:600,fill:truth});
    set('df-waf',MWD.svg(W,H,b,'Six numbers walk from level 64 to level '+LAD[i]));
    set('df-wan','The start '+S0[4]+(i?' is now at '+F(PA[4][i],1):', and five others'))},'Levels');

  // 5 two normals
  add('kl',4,i=>{const W=RD.width($('df-klf')),H=236,a=-9,z=21,X=v=>12+(W-24)*(v-a)/(z-a),B=H-46,sd=Math.sqrt(12),Y=v=>B-(B-52)*v/bell(0,0,sd);let b=axis(X,B,8,W-8,[-5,0,5,10,15,20],'the number at level 4');
    const c=5.2-8*guess(5.2,8),m=.75*c+1.3;
    if(i>=1)b+=Cur(v=>bell(v,8.8,sd),a,z,X,Y,truth,{fill:.2})+Ln(X(8.8),Y(bell(0,0,sd)),X(8.8),B,truth,1.4,1)+halo(T(X(8.8),42,'8.8',{a:'middle',fs:13,w:700,fill:truth}));
    if(i>=2)b+=Cur(v=>bell(v,m,sd),a,z,X,Y,model,{fill:.2})+Ln(X(m),Y(bell(0,0,sd)),X(m),B,model,1.4,1)+halo(T(X(m),42,'3.005',{a:'middle',fs:13,w:700,fill:model}));
    if(i<3)b+=Dot(X(5.2),B,6,ink)+halo(T(X(5.2),B-11,'5.2',{a:'middle',fs:13,w:700}));
    if(i<2)b+=Dot(X(10),B,6,truth)+halo(T(X(10),B-11,'10',{a:'middle',fs:13,w:700,fill:truth}));
    if(i===2)b+=Dot(X(c),B,6,model)+halo(T(X(c)-4,B-11,'2.274',{a:'end',fs:13,w:700,fill:model}));
    if(i===3)b+=Arr(X(8.8),X(m),20,go,4)+halo(T((X(m)+X(8.8))/2,13,'5.795',{a:'middle',fs:12.5,w:700,fill:go}));
    set('df-klf',MWD.svg(W,H,b,'The true step back and the model step'));
    set('df-kln',['Known to all: 5.2. Not known to the model: 10','True step: ¾ × 10 + ¼ × 5.2 = 8.8','Model: ¾ × 2.274 + ¼ × 5.2 = 3.005','KL = 5.795² ÷ 24 = 1.399'][i])},'Steps');

  // 6 guidance on a line
  add('gd',3,i=>{const W=RD.width($('df-gdf')),H=176,X=v=>16+(W-32)*(v+7)/23,B=H-44,e0=guess(5.2,8),e1=guess(5.2,8,[.4,.6]),c=[5.2-8*e0,5.2-8*e1,5.2-8*(e0+3*(e1-e0))];let b=axis(X,B,8,W-8,[-5,0,5,10,15],'clean guess');
    D.forEach(d=>{b+=Ln(X(d),B-20,X(d),B,truth,5)});window.DF.guided=c;
    b+=Dot(X(c[0]),B,7,model)+halo(T(X(c[0]),B-14,'2.274',{a:'middle',fs:13,w:700,fill:model}));
    if(i>=1)b+=Dot(X(c[1]),B,7,clue)+halo(T(X(c[1]),B-14,'6.078',{a:'middle',fs:13,w:700,fill:clue}))+Arr(X(c[0]),X(c[1]),72,clue,4)+halo(T((X(c[0])+X(c[1]))/2,62,'the clue',{a:'middle',fs:12.5,fill:clue,w:600}));
    if(i>=2)b+=Dot(X(c[2]),B,7,go)+halo(T(X(c[2]),B-14,'13.686',{a:'middle',fs:13,w:700,fill:go}))+Arr(X(c[0]),X(c[2]),34,go,4)+halo(T((X(c[0])+X(c[2]))/2,24,'three times as far',{a:'middle',fs:12.5,fill:go,w:600}));
    set('df-gdf',MWD.svg(W,H,b,'Clean guesses without the clue, with it, and guided'));
    set('df-gdn',['Without the clue: 2.274','With the yawn: 6.078','Guided, size 3: 13.686, beyond the longest pause'][i])},'Steps');

  // 7 roads and the walk in time
  const speed=(y,t)=>{const s=t/(1-t),x=y/(1-t),g=guess(x,s);return g-(x-s*g)};window.DF.speed=speed;
  const EP=[-1.9,-1.2,-.6,-.1,.5,1.1,1.8],ST=[-1.8,-.9,-.2,.2,.7,1.7];
  const FL=ST.map(y=>{const o=[[1,y]];const n=600;for(let k=n;k>0;k--){const t=Math.min(k/n,.9995);y-=(t-(k-1)/n)*speed(y,t);if(k%10===1)o.push([(k-1)/n,y])}return o});window.DF.ends=FL.map(o=>o.at(-1)[1]);
  add('fl',4,i=>{const W=RD.width($('df-flf')),H=290,L=34,B=H-40,X=t=>L+(W-L-34)*t,Y=v=>14+(B-14)*(11-v)/18;let b='';
    [-5,0,5,10].forEach(v=>{b+=Ln(L,Y(v),X(1),Y(v),line,1)+T(L-11,Y(v)+4,F(v,0),{a:'end',fs:12,fill:mute})});[0,.5,1].forEach(t=>{b+=T(X(t),B+18,String(t),{a:'middle',fs:12,fill:mute})});b+=T((L+X(1))/2,B+35,'time t',{a:'middle',fs:12,fill:mute});
    const roads=(op,w)=>D.map((d,k)=>EP.map(e=>Ln(X(0),Y(d),X(1),Y(e),truth,w)).join('')).join('').replace(/\/>/g,' stroke-opacity="'+op+'"/>');
    if(i===0)b+=Ln(X(0),Y(10),X(1),Y(-.6),truth,3)+Dot(X(1),Y(-.6),6,truth)+halo(T(X(1)-8,Y(-.6)+22,'noise −0.6',{a:'end',fs:12.5,w:600}));
    if(i===1)b+=roads(.75,1.6);
    if(i===2){b+=roads(.22,1.2);const t=8/9,y=5.2/9;D.forEach((d,k)=>{const v=[6.275,-10.6][k];b+=Ln(X(0),Y(d),X(1),Y(y+v/9),truth,2.6)});b+=Ln(X(t-.3),Y(y+.3*1.908),X(1),Y(y-1.908/9),go,4)+Dot(X(t),Y(y),6.5,go)+halo(T(X(.5),Y(-3.6),'6.275',{a:'middle',fs:13,w:700,fill:truth})+T(X(.5),Y(6.9),'−10.6',{a:'middle',fs:13,w:700,fill:truth})+T(X(.6),Y(2.3),'average −1.908',{a:'middle',fs:13,w:700,fill:go}))}
    if(i===3)b+=roads(.16,1.2)+FL.map(o=>'<path d="'+o.map((p,k)=>(k?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('')+'" fill="none" stroke="'+go+'" stroke-width="2.6"/>'+Dot(X(1),Y(o[0][1]),4.5,go)).join('');
    D.forEach(d=>{b+=Dot(X(0),Y(d),6,truth)});
    set('df-flf',MWD.svg(W,H,b,'Straight roads from pauses to noise, and the walk with the average speed'));
    set('df-fln',['Speed on this road: −0.6 − 10 = −10.6','Many pairs, many crossings','At one place, on average: −1.908','Back from noise with the average speed'][i])},'Steps');
})();
