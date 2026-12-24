// The figures of lesson 7, 2D, with the course's shared drawings (PTW). Data: 50_js_sg_0data.js; counts and shapes checked by lesson7/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD||!window.SGD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',R='var(--bad)',G='var(--good)',O='var(--c2)',I='var(--ink)',D=SGD,r1=x=>Math.round(x*10)/10,num=PTW.num;
  $('sg-strip').innerHTML=PTW.strip({lesson:7});$('sg-place').textContent=PTW.place(7);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const path=(pts,c)=>'<polyline fill="none" stroke="'+c+'" stroke-width="2.4" stroke-linejoin="round" points="'+pts.map(p=>r1(p[0])+','+r1(p[1])).join(' ')+'"/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(640,RD.width(el)))})},ar=(x1,y1,x2,y2,c)=>PTW.arrow(x1,y1,x2,y2,{c:c||I,w:2});
  // a chart: loss up, steps to the right
  function chart(W,H,ymax,yt,xmax,xt,body,label){const x0=30,x1=W-10,y0=H-26,y1=22,X=v=>x0+(x1-x0)*v/xmax,Y=v=>y0-(y0-y1)*v/ymax;let b=T(2,13,'loss',{fs:12,fill:M});
    yt.forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-7,Y(v)+4,v,{fs:12,a:'end',fill:M})});xt.forEach(v=>{b+=T(X(v),y0+18,v?v:'0 steps',{fs:12,a:v===xmax?'end':v?'middle':'start',fill:M})});
    return PTW.svg(W,H,b+body(X,Y),label)}

  fig('sg-f-open',W=>chart(W,210,4.4,[0,1,2,3,4],600,[0,200,400,600],(X,Y)=>path(D.val.right.map((v,i)=>[X(i*100),Y(v)]),B)+path(D.val.mask.map((v,i)=>[X(i*100),Y(v)]),O)+T(X(480),Y(2.35),'A',{fs:15,w:700,fill:B})+T(X(480),Y(.35),'B',{fs:15,w:700,fill:O}),'Validation loss of A falls from 4.21 to 1.88, of B from 4.23 to 0.05'));

  fig('sg-f-plan',W=>{const w=Math.min(300,W-40),x=(W-w)/2,c=x+w/2,h=40,gap=30;let y=2,b='';
    const box=(t,u,f,s,hh)=>{b+=rect(x,y,w,hh||h,f,s)+T(c,y+17,t,{fs:13,a:'middle',w:700})+T(c,y+33,u,{fs:12,a:'middle'});y+=hh||h},arrow=t=>{b+=ar(c,y+2,c,y+gap-2)+T(c+12,y+19,t,{fs:13,w:600});y+=gap};
    box('x: characters','8 windows of 64','var(--soft)',L);arrow('(8, 64)');box('tok + pos','a row for the character, a row for the place',mix(B,14),B);arrow('(8, 64, 256)');
    for(let i=1;i<=4;i++){b+=rect(x,y,w,28,mix(O,24),O)+T(c,y+19,'block '+i,{fs:13,a:'middle',w:700});y+=28;if(i<4)y+=5}
    arrow('(8, 64, 256)');box('ln_f, a norm','a common size',mix(B,14),B);arrow('(8, 64, 256)');box('head','256 numbers in, 43 scores out',mix(B,14),B);arrow('(8, 64, 43)');box('scores','43 at each of 512 places','var(--soft)',L);
    return PTW.svg(W,y+2,b,'Characters (8, 64); tok plus pos (8, 64, 256); four blocks, same shape; norm, same shape; head; scores (8, 64, 43)')});

  fig('sg-f-block',W=>{const x=34,bw=Math.min(210,(W-90)),bx=Math.max(78,W/2-bw/2+10),c=bx+bw/2;let b='',y=2;b+=T(x+12,16,'x, (B, T, C)',{fs:13,w:700});y=26;const H=356;b+=line(x,8,x,H-6,I,3);
    [['ln1, a norm','attention','places meet here',O],['ln2, a norm','feed-forward','256 to 1,024 to 256',B]].forEach(([n,t,u,col],k)=>{const y0=40+k*158;
      b+=line(x,y0,c,y0,I,2)+ar(c,y0,c,y0+12)+rect(bx,y0+14,bw,28,'var(--soft)',L)+T(c,y0+33,n,{fs:13,a:'middle',w:600})+ar(c,y0+43,c,y0+58)+rect(bx,y0+60,bw,42,mix(col,24),col)+T(c,y0+78,t,{fs:14,a:'middle',w:700})+T(c,y0+95,u,{fs:12,a:'middle'});
      b+=line(c,y0+103,c,y0+122,I,2)+ar(c,y0+122,x+15,y0+122)+'<circle cx="'+x+'" cy="'+(y0+122)+'" r="13" fill="var(--card)" stroke="'+I+'" stroke-width="2"/>'+T(x,y0+128,'+',{fs:18,a:'middle',w:700})+T(x+20,y0+116,'add',{fs:12,fill:M})});
    b+=ar(x,H-14,x,H)+T(x+12,H-4,'x, (B, T, C)',{fs:13,w:700});return PTW.svg(W,H+4,b,'x runs straight down. A copy goes through a norm and attention and is added; another through a norm and the feed-forward part and is added. The shape stays (B, T, C)')});

  fig('sg-f-count',W=>{const bar=(y,parts,all,h)=>{let x=2,b='';parts.forEach(([n,k,c],i)=>{const w=(W-4)*k/all;b+=rect(x+.5,y,Math.max(1.5,w-1),h,mix(c,30),c,{rx:3});if(w>60)b+=T(x+w/2,y+19,n,{fs:12.5,a:'middle',w:600})+T(x+w/2,y+36,num(k),{fs:12,a:'middle'});x+=w});return b};
    const n=W<470;return PTW.svg(W,178,T(2,14,'the model: 3,186,944',{fs:13,w:700})+bar(22,[1,2,3,4].map(i=>['block '+i,789760,O]).concat([['tok',11008,B],['pos',16384,B],['ln_f',512,B]]),3186944,44)+T(2,84,'at the right edge: tok, pos and ln_f, together 27,904',{fs:12,fill:M})+T(2,114,'one block: 789,760',{fs:13,w:700})+bar(122,[['norms',1024,B],['attention',263168,O],['feed-forward',525568,B]],789760,44)+(n?'':''),'Four blocks of 789,760; tok, pos and ln_f 27,904. One block: attention 263,168, feed-forward 525,568, norms 1,024')});

  // Proof 2: one window as 4 rows of 16 characters
  let ver='right',pl=40;const pk=$('sg-f-peek');
  function peek(){const W=Math.min(640,RD.width(pk)),row=D.map[ver][pl],c=(W-40)/16,h=Math.min(38,Math.max(26,c));let b='';
    for(let i=0;i<64;i++){const x=38+(i%16)*c,y=2+(i>>4)*(h+6),v=+row[i],col=i<pl?O:B,ch=D.window[i];b+=rect(x+1,y,c-2,h,v?mix(col,10+v*8):'var(--card)',i===pl?I:v?col:L,{rx:3,sw:i===pl?2.8:1})+T(x+c/2,y+h/2+5,ch===' '?'·':PTW.esc?PTW.esc(ch):RD.esc(ch),{fs:14,a:'middle',w:600});if(i%16===0)b+=T(32,y+h/2+4,i,{fs:12,a:'end',fill:M})}
    const mv=[...row].map(Number),n=mv.filter(v=>v).length,e=mv.slice(0,pl).filter(v=>v).length;pk.innerHTML=PTW.svg(W,4*(h+6),b,'Place '+pl+' changed: '+n+' places move, '+e+' of them earlier');
    $('sg-peek-t').innerHTML='<b>Place '+pl+' changed: '+n+(n===1?' place moves':' places move')+', '+e+' of them earlier.</b>';$('sg-pl-v').textContent=pl}
  $('sg-pl').addEventListener('input',e=>{pl=+e.target.value;peek()});RD.seg($('sg-ver'),m=>{ver=m;peek()});

  fig('sg-f-heart',W=>chart(W,240,4,[0,1,2,3,4],300,[0,100,200,300],(X,Y)=>{const p=a=>a.map((v,i)=>[X(Math.min(299,i*10)),Y(v)]);return line(X(0),Y(2.8),X(300),Y(2.8),M,1.6,1)+T(X(300)-4,Y(2.8)+16,'2.80, its lowest possible',{fs:12,a:'end',fill:M})+path(p(D.heart.softmax),O)+path(p(D.heart.right),B)+T(X(300)-4,Y(3.55)-7,'softmax twice',{fs:13,a:'end',w:700,fill:O})+T(X(300)-4,Y(0)-10,'right',{fs:13,a:'end',w:700,fill:B})},'The right model falls to 0.0033, the one with softmax twice stays at 3.55'));

  fig('sg-f-copy',W=>{const w=Math.min(190,(W-24)/2),x1=W/2-w-8,x2=W/2+8,c1=x1+w/2,c2=x2+w/2;let b='';const box=(x,y,w,t,u,k)=>{b+=rect(x,y,w,44,mix(k,18),k)+T(x+w/2,y+19,t,{fs:13,a:'middle',w:700})+T(x+w/2,y+36,u,{fs:12,a:'middle'})};
    box(x1,2,2*w+16,'the same input, the same learned numbers','8 windows; 3,186,944 numbers',M);b+=ar(c1,48,c1,72)+ar(c2,48,c2,72);box(x1,74,w,'our code','gpt.py',B);box(x2,74,w,"GPT-2's code",'transformers',O);b+=ar(c1,120,c1,144)+ar(c2,120,c2,144);
    box(x1,146,w,'our scores','(8, 64, 43)',B);box(x2,146,w,'their scores','(8, 64, 43)',O);b+=ar(c1,192,c1+30,216)+ar(c2,192,c2-30,216);box(x1,218,2*w+16,'largest difference','A: 0.00000077; C: 1.07',M);
    return PTW.svg(W,266,b,'The same input and learned numbers go through our code and through the code of GPT-2; the scores are compared: A 0.00000077, C 1.07')});

  fig('sg-f-rows',W=>{const n=3,g=14,w=Math.min(150,(W-2*g)/3),h=232;let b='';
    [['A, head 0',0],['C, "head 0"',1],['C, "head 1"',2]].forEach(([t,k])=>{const x=k*(w+g),y=26,col=k?O:B;b+=T(x,14,t,{fs:13,w:700});
      const R=k?[[0,4,(k-1)*16],[4,4,(k-1)*16+1],[-1],[56,4,(k-1)*16+14],[60,4,(k-1)*16+15]]:[[0,1,0],[1,1,1],[-1],[62,1,62],[63,1,63]];
      const H=k?[44,44,36,44,44]:[22,22,124,22,22];let yy=y;const mid=[];R.forEach((q,i)=>{const hh=H[i];if(q[0]<0)b+=T(x+w/2,yy+hh/2+4,'...',{fs:14,a:'middle',fill:M});else{b+=rect(x,yy,w-20,hh-2,mix(col,(k?q[2]:i)%2?30:16),col,{rx:3});for(let l=1;l<q[1];l++)b+=line(x,yy+l*(hh-2)/4,x+w-20,yy+l*(hh-2)/4,col,.7);b+=rect(x+(w-20)/2-30,yy+(hh-2)/2-9,60,18,mix(col,(k?q[2]:i)%2?30:16),'none',{rx:0})+T(x+(w-20)/2,yy+(hh-2)/2+4.5,'place '+q[2],{fs:12.5,a:'middle',w:600})}mid.push(yy+hh/2);yy+=hh});
      const xr=x+w-8;b+=line(x+w-20,mid[4],xr,mid[4],I,1.6)+line(xr,mid[4],xr,mid[0],I,1.6)+ar(xr,mid[0],x+w-19,mid[0]);b+=T(x,yy+16,k?'4 rows a place':'1 row a place',{fs:12,fill:M})});
    return PTW.svg(W,262,b,'A: head 0 has a row for each of the places 0 to 63. C: head 0 holds the places 0 to 15, four rows each; head 1 the places 16 to 31')});

  fig('sg-f-maps',W=>{const n=W<430,s=n?Math.min(200,W-40):(W-44)/3,q=s/64;let b='';[['right','A, the mask'],['mask','B, no mask'],['heads','C, wrong cut']].forEach(([k,t],j)=>{const x=n?30:28+j*(s+8),y=(n?j*(s+48):0)+22;b+=T(x,y-7,t,{fs:13,w:700})+rect(x,y,s,s,'var(--card)',L,{rx:0});
      D.map[k].forEach((r,p)=>{let a=-1;for(let i=0;i<=64;i++){const on=i<64&&r[i]!=='0',early=i<p;if(on&&a<0)a=i;if(a>=0&&(!on||(i===p&&k==='mask'))){b+='<rect x="'+r1(x+a*q)+'" y="'+(y+p*q).toFixed(2)+'" width="'+((i-a)*q).toFixed(2)+'" height="'+(q+.15).toFixed(2)+'" fill="'+(a<p?mix(O,75):mix(B,70))+'"/>';a=on?i:-1}}});
      [0,16,32,48].forEach(v=>{if(!j||n)b+=T(x-4,y+v*q+(v?4:10),v,{fs:11,a:'end',fill:M})});b+=T(x,y+s+15,'0',{fs:11,fill:M})+T(x+s,y+s+15,'63',{fs:11,a:'end',fill:M})});
    return PTW.svg(W,(n?3*(s+48):s+44),b,'A: a triangle, the changed place and all later ones. B: everything. C: four small triangles, one for each quarter of the window')});

  fig('sg-f-mask',W=>{const F=[[2,0,2],[1,2,3],[0,2,2]].map(r=>r.map(v=>v/Math.SQRT2)),n=W<460,c=n?44:Math.min(56,(W-90)/9),h=36;let b='';
    const w=(r,i,m)=>{const e=r.map((v,j)=>m&&j>i?0:Math.exp(v)),s=e.reduce((a,x)=>a+x);return e.map(x=>x/s)};
    const g=(x,y,t,u,f)=>{b+=T(x,y,t,{fs:13,w:700})+T(x,y+17,u,{fs:12,fill:M});for(let j=0;j<3;j++)b+=T(x+j*c+c/2,y+36,j,{fs:12,a:'middle',fill:M});F.forEach((r,i)=>{b+=T(x-6,y+44+i*h+22,i,{fs:12,a:'end',fill:M});f(r,i).forEach(([t,k,p],j)=>{b+=rect(x+j*c+1,y+44+i*h,c-2,h-2,p?mix(k,p):'var(--card)',p?k:L,{rx:4})+T(x+j*c+c/2,y+44+i*h+22,t,{fs:13,a:'middle',w:600})})})};
    const W2=(m)=>(r,i)=>w(r,i,m).map((v,j)=>[v===0?'0':v===1?'1':v.toFixed(2),j>i?O:B,v?10+v*60:0]),sx=n?20:16,dx=3*c+(n?0:34),dy=h*3+62;
    g(sx,14,'fits','query times key / 1.414',r=>r.map(v=>[v.toFixed(2),M,0]));g(n?sx:sx+dx,n?14+dy:14,'with the mask','softmax of the rest',W2(1));g(n?sx:sx+2*dx,n?14+2*dy:14,'without','softmax of the row',W2(0));
    return PTW.svg(W,n?3*dy+2:h*3+62,b,'Fits of place 1: 0.71, 1.41, 2.12. Shares with the mask 0.33, 0.67, 0; without 0.14, 0.28, 0.58')});

  // section 3: cutting into heads
  const dr=$('sg-dr-a'),PC=[B,O,G],draw=i=>{const W=Math.min(600,RD.width(dr)),c=Math.min(46,(W-30)/9),h=34;let b='';
    const cell=(x,y,p,k,nw)=>'<g'+(nw?' class="rd-new"':'')+'>'+rect(x+1,y+1,c-2,h-2,mix(PC[p],30),PC[p],{rx:4})+T(x+c/2,y+h/2+5,p*10+k+1,{fs:14,a:'middle',w:600})+'</g>';
    b+=T(2,14,i===4?'back, shape (3, 4)':'q, shape (3, 4)',{fs:13,w:700});for(let p=0;p<3;p++)for(let k=0;k<4;k++)b+=cell(2+k*c+(i===1||i===2?(k>1?12:0):0),22+p*h,p,k,i===4);
    PC.forEach((q,p)=>{b+=T(4*c+24,22+p*h+22,'place '+p,{fs:13,fill:q,w:700})});
    if(i===1)b+=line(2+2*c+6,20,2+2*c+6,24+3*h,I,2,1);if(i>=3)b+=line(2+2*c,22+h,2+2*c,22+2*h,I,3)+line(2+2*c,22+h,2+4*c,22+h,I,3)+line(2,22+2*h,2+2*c,22+2*h,I,3);
    const y=176,xs=[2,2+2*c+46+Math.min(40,c)];
    ['head 0','head 1'].forEach((t,k)=>{const x=xs[k],on=i>=2;b+=T(x,y-8,i>=3?'"'+t+'"':t,{fs:13,w:700,fill:i>=3?R:I});for(let p=0;p<3;p++)for(let m=0;m<2;m++){if(!on)b+=rect(x+m*c+1,y+p*h+1,c-2,h-2,'none',L,{rx:4,d:1});else{const f=k*6+p*2+m;b+=i===2?cell(x+m*c,y+p*h,p,k*2+m,1):cell(x+m*c,y+p*h,f>>2,f%4,1)}}});
    b+=T(2,y+3*h+24,['3 places, 4 numbers each','(3, 2, 2): places, heads, numbers','(2, 3, 2): right, one row from every place','(2, 3, 2): wrong, "head 0" lacks place 2','read straight on: the rows are whole again'][i],{fs:14,w:700,fill:i>=3?R:i===2?G:I});
    dr.innerHTML=PTW.svg(W,y+3*h+34,b,['q with three places','each row cut in two','head 0: 1 2, 11 12, 21 22; head 1: 3 4, 13 14, 23 24','head 0: 1 2, 3 4, 11 12; head 1: 13 14, 21 22, 23 24','read straight on, the heads give 1 2 3 4, 11 12 13 14, 21 22 23 24'][i])};
  const A=RD.anim({card:'sg-fig-a',ctl:'sg-ctl-a',n:5,ms:5500,label:'Step of the cut into heads',list:'sg-sx-a',draw});
  const all=()=>{stat.forEach(f=>f());peek()};all();RD.onRender(all);RD.onResize(()=>{all();A.redraw()});
})();
