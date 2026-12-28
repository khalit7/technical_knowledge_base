// The figures of lesson 17, 2D: the course's shared drawings (CUW) and 50_js_fb_data.js (FBD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.FBD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=FBD,A='var(--c1)',L='var(--c2)',K='var(--c3)',O='var(--c4)',M='var(--mute)',LN='var(--line)',I='var(--ink)',B='var(--bad)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=CUW.num;
  $('fb-strip').innerHTML=CUW.strip({lesson:17});$('fb-place').textContent=CUW.place(17);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',mn=v=>String(v).replace('-','−');
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+((o&&o.w)||1)+'"'+(o&&o.d?' stroke-dasharray="5 4"':'')+(o&&o.c?' class="'+o.c+'"':'')+'/>';
  const mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle',fs:13},o)),arr=(x1,y1,x2,y2,c)=>'<g class="rd-new">'+CUW.arrow(x1,y1,x2,y2,{c:c,w:2.2})+'</g>';
  const say=(W,y,s,c)=>{const t=CUW.wrap(s,W-20,12.5);return [rect(1,y,W-2,t.length*17+10,mix(c||M,10),c||LN,{rx:7})+t.map((q,i)=>mid(W/2,y+18+i*17,q,{fs:12.5,w:600})).join(''),y+t.length*17+12]};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},US=v=>num(Math.round(v))+' µs';

  // ---- opening: three pairs of bars
  fig('fb-hero',W=>{let q='',y=2;[['instructions',D.ins[32],D.ins[4],v=>num(Math.round(v))+' million'],['bytes of the weights',4295,671,v=>num(v)+' MB'],['time',D.us[32],D.us[4],US]].forEach(([n,a,b,f])=>{const m=Math.max(a,b);q+=T(1,y+12,n,{fs:13,w:700});y+=19;[['32 bits',a,M],['4 bits',b,G]].forEach(([l,v,c])=>{const w=v/m*(W-3),t=l+': '+f(v),in_=CUW.textWidth(t,12.5)*1.1+12<w;q+=rect(1,y,w,24,mix(c,36),c,{rx:3})+T(in_?8:w+8,y+16.5,t,{fs:12.5,w:600});y+=28});y+=10});return CUW.svg(W,y-10,q,'The 4-bit kernel has more instructions, 6.4 times fewer bytes and takes '+US(D.us[4])+' in place of '+US(D.us[32]))});

  // ---- section 1: how often each weight is used
  fig('fb-uses',W=>{const s=Math.min(27,(W-30)/14),x0=(W-(13*s+26))/2;let q='',y=2;[[6,'six vectors: 168 multiplications',A],[1,'one vector: 28 multiplications',G]].forEach(([v,n,c])=>{q+=T(1,y+12,n,{fs:13,w:700});y+=22;for(let r=0;r<4;r++)for(let k=0;k<7;k++)q+=rect(x0+k*s+1,y+(r+1.5)*s+1,s-2,s-2,mix(c,v===6?40:12),c,{rx:3})+mid(x0+(k+.5)*s,y+(r+2)*s+4.5,String(v),{fs:12.5,w:700});q+=mid(x0+7*s+13,y+3.5*s+5,'×',{fs:16});for(let j=0;j<6;j++)for(let k=0;k<7;k++)q+=rect(x0+7*s+26+j*s+1,y+k*s+1,s-2,s-2,j<v?mix(O,34):'none',j<v?O:LN,{rx:3,d:j>=v});y+=7*s+16});return CUW.svg(W,y-8,q,'With six vectors each of the 28 weights is used six times, with one vector once')});

  // ---- section 2: 7 billion weights
  fig('fb-seven',W=>{const max=16.5;let q='',y=2;[['32 bits, 28 GB: at most 61 tokens per second',16.47],['16 bits, 14 GB: at most 121 tokens per second',8.24]].forEach(([n,v])=>{CUW.wrap(n,W-4,13).forEach(t=>{q+=T(1,y+12,t,{fs:13,w:700});y+=17});y+=3;[['read the weights: '+v.toFixed(1)+' ms',v,O],['calculate: 0.12 ms',.1157,A]].forEach(([t,z,c])=>{const w=Math.max(2,z/max*(W-3)),in_=CUW.textWidth(t,12.5)*1.1+12<w;q+=rect(1,y,w,24,mix(c,36),c,{rx:2})+T(in_?8:w+8,y+16.5,t,{fs:12.5,w:600});y+=28});y+=12});return CUW.svg(W,y-12,q,'Reading takes 16.5 or 8.2 milliseconds, calculating 0.12')});

  // ---- section 3: packing
  const WT=[-.52,.41,.03,.68,-.79,-.18,.22,-.31],XV=[1,4,2,3,5,9,6,8],R=WT.map(w=>Math.round(w/.1)),C=R.map(r=>r+8),H=C.map(c=>c.toString(16));window.FBP={WT,XV,R,C,H};
  const SA=['eight floats of 32 bits: 32 bytes','the same weights, counted in steps of 0.1','rounded to whole steps: from here on 0.41 is 0.4','no code is negative: 0 to 15 fits into 4 bits','8 × 4 bits = 32 bits = 4 bytes: 0x5a60f8c3'];
  function sceneA(W,i){const lw=W>420?84:0,cw=(W-lw-2)/8,x=k=>lw+1+k*cw;let q='',y=2;const row=(n,v,c,on,h)=>{if(lw)q+=T(1,y+19,n,{fs:12.5,w:on?700:0,fill:on?I:M});else{q+=T(1,y+11,n,{fs:12,w:on?700:0,fill:on?I:M});y+=15}v.forEach((t,k)=>{q+=rect(x(k)+1.5,y,cw-3,28,mix(c,on?36:9),on?c:LN,{rx:4,c:on?'rd-new':''})+mid(x(k)+cw/2,y+18.5,mn(t),{fs:12.5,w:on?700:0})});y+=h||36};
    row('weight',WT.map(w=>w.toFixed(2)),A,i===0);if(i>0)row('/ 0.1',WT.map(w=>(w/.1).toFixed(1)),L,i===1);if(i>1)row('rounded',R,L,i===2);if(i>2)row('code: + 8',C,K,i===3);
    if(i>3){row('digit',H,K,true,28);const y0=y,y1=y+62;for(let k=0;k<8;k++)q+=line(x(k)+cw/2,y0+1,x(7-k)+cw/2,y1-1,k<2?G:M,{w:k<2?2.4:1.2,c:'rd-new'});y=y1;for(let k=0;k<8;k++){const last=k>5;q+=rect(x(k)+1.5,y,cw-3,30,mix(last?G:K,last?44:26),last?G:K,{rx:4,sw:last?2:1})+mid(x(k)+cw/2,y+20,H[7-k],{fs:15,w:700})}if(lw)q+=T(1,y+20,'packed',{fs:12.5,w:700});y+=36;q+=T(x(8)-2,y+11,'the first byte: c3',{fs:12.5,a:'end',w:600});y+=20}
    const [n,y2]=say(W,y+4,SA[i],i===4?G:null);return CUW.svg(W,y2,q+n,SA[i])}

  // ---- section 4: unpacking in one lane
  const P=R.map((r,k)=>r*XV[k]),SUM=P.map((_,k)=>P.slice(0,k+1).reduce((a,b)=>a+b,0)),SB=[{k:-1,n:'one read of 4 bytes: eight weights are in the register'},{k:0,n:'3 − 8 = −5, and −5 × 1 = −5'},{k:1,n:'shift by one digit: 12 − 8 = 4, and 4 × 4 = 16'},{k:2,n:'shift by two digits: 8 − 8 = 0, and 0 × 2 = 0'},{k:7,n:'the last weight: 5 − 8 = −3, and −3 × 8 = −24'},{k:7,z:1,n:'−38 × 0.1 = −3.8, the part of these eight weights'}];
  function sceneB(W,i){const s=SB[i],cw=Math.min(46,(W-4)/8),x0=(W-8*cw)/2,x=j=>x0+j*cw;let q='',y=2;const cells=(v,on,c)=>{v.forEach((t,j)=>{const h=on===j;q+=rect(x(j)+1.5,y,cw-3,30,t===''?'none':mix(h?G:c,h?48:16),h?G:t===''?LN:c,{rx:4,sw:h?2.2:1,d:t==='',c:h?'rd-new':''})+mid(x(j)+cw/2,y+20,t,{fs:15,w:700})});y+=38};
    q+=T(x0,y+12,'the word, in a register',{fs:12.5,w:700});y+=18;cells([...H].reverse(),s.k>=0&&!s.z?7-s.k:-1,K);
    const sh=s.k<0?null:4*s.k;q+=T(x0,y+12,s.k<0?'after the shift':'after the shift: word >> '+sh,{fs:12.5,w:700,fill:s.k<0?M:I});y+=18;cells(s.k<0?Array(8).fill(''):[...Array(s.k).fill(''),...[...H].reverse().slice(0,8-s.k)],s.k<0?-1:7,K);
    q+=T(x0+8*cw,y+8,s.k<0?'':'& 15 keeps the last digit: '+H[s.k]+(C[s.k]>9?' = '+C[s.k]:''),{fs:12.5,w:600,a:'end'});y+=22;
    const row=(n,v,f)=>{q+=T(x0,y+11,n,{fs:12.5,w:600});y+=16;v.forEach((t,j)=>{const on=f(j);q+=rect(x(j)+1.5,y,cw-3,25,t===''?'none':mix(on?G:M,on?40:8),on?G:LN,{rx:4,d:t===''})+mid(x(j)+cw/2,y+17,mn(t),{fs:12.5,w:on?700:0})});y+=33};
    const many=i===4;row('x, weights 0 to 7',XV,j=>j===s.k&&!s.z);row('(code − 8) × x',P.map((p,j)=>j<=s.k?p:''),j=>!s.z&&(many?j>2:j===s.k));
    q+=T(x0,y+13,'sum: '+(s.k<0?'0':mn(SUM[s.k]))+(s.z?'  × 0.1 = −3.8':''),{fs:14,w:700});const [n,y2]=say(W,y+24,s.n,s.z?G:null);return CUW.svg(W,y2,q+n,s.n)}
  const play=(k,n,f,label,ms)=>{const el=$('fb-dr-'+k),q=RD.anim({card:'fb-fig-'+k,ctl:'fb-ctl-'+k,n:n,draw:i=>{el.innerHTML=f(RD.width(el),i)},ms:ms||5200,label:label,list:'fb-sx-'+k});RD.onResize(()=>q.redraw())};

  // ---- section 6: bits against time, and one read of x
  fig('fb-bits',W=>{let q='',y=2;[[32,4295],[16,2147],[8,1208],[4,671]].forEach(([b,mb])=>{const v=D.us[b],w=v/D.us[32]*(W-4),l=mb/1.7/D.us[32]*(W-4),t=US(v),in_=CUW.textWidth(t,12.5)*1.1+16<w;q+=T(1,y+12,b+' bits, '+num(mb)+' MB',{fs:12.5,w:700});y+=18;q+=rect(1,y,w,26,mix(b===4?G:M,36),b===4?G:M,{rx:3})+line(1+Math.min(l,W-5),y-3,1+Math.min(l,W-5),y+29,B,{w:2.4})+T(in_?8:w+10,y+17.5,t,{fs:12.5,w:600});y+=36});return CUW.svg(W,y-4,q,'Measured times for 32, 16, 8 and 4 bits beside the least times')});
  fig('fb-x4',W=>{const g=16,w=(W-g)/2,s=(w-10)/32,h=13;let q='';[['one float: 8 lines',1,B],['float4: 8 lines, 4 × as much',4,G]].forEach(([n,k,c],i)=>{const x0=i*(w+g);let y=2;const t=CUW.wrap(n,w,12.5);t.forEach((u,j)=>q+=T(x0,y+12+j*16,u,{fs:12.5,w:700}));y+=38;for(let r=0;r<8;r++){for(let l=0;l<4;l++){const x=x0+l*(8*s+3);q+=rect(x,y,8*s,h,mix(M,8),LN,{rx:2})+rect(x,y,k*s,h,mix(c,70),c,{rx:1})}y+=h+4}});return CUW.svg(W,40+8*17,q,'One read of a warp touches 8 lines in both cases; with float4 it brings four times as many numbers')});

  // ---- section 7: one read of x for two rows
  fig('fb-share',W=>{const s=44,g=Math.min(30,W*.07),x0=Math.max(70,W*.24),cx=k=>x0+k*(s+g)+s/2,ex=x0+2*s+g+12;let q='',y=20;const cell=(k,y,v,c)=>rect(x0+k*(s+g),y,s,34,mix(c,22),c,{rx:5})+mid(cx(k),y+23,mn(v),{fs:16,w:700});q+=T(2,y+22,'x',{fs:14,w:700});[5,6].forEach((v,k)=>q+=cell(k,y,v,O));q+=T(ex,y+14,'read once,',{fs:12.5,w:600})+T(ex,y+30,'used twice',{fs:12.5,w:600});
    [[2,-1,4,'2 × 5 − 1 × 6'],[3,4,39,'3 × 5 + 4 × 6']].forEach(([a,b,r,t],i)=>{const y1=y+76+i*82;[0,1].forEach(k=>q+=CUW.arrow(cx(k)+(i?s/2+5:0),y+36,cx(k)+(i?s/2+5:0),y1-(i?-17:3),{c:O,w:1.8})+(i?'':''));q+=T(2,y1+22,'row '+i,{fs:14,w:700});[a,b].forEach((v,k)=>q+=cell(k,y1,v,G));q+=T(ex+8,y1+14,t,{fs:12.5})+T(ex+8,y1+31,'= '+r,{fs:14,w:700})});return CUW.svg(W,y+76+82+42,q,'The numbers 5 and 6 of x are read once; row 0 with 2 and minus 1 gives 4, row 1 with 3 and 4 gives 39')});

  // ---- section 7: time over the number of vectors, both axes doubling
  fig('fb-vec',W=>{const H0=250,l=44,r=12,t=20,b=38,x=v=>l+6+Math.log2(v)/8*(W-l-r-12),y=u=>t+(1-Math.log2(u/250)/Math.log2(11000/250))*(H0-t-b);let q=T(1,12,'µs',{fs:12,fill:M});[250,500,1000,2000,4000,8000].forEach(v=>q+=line(l,y(v),W-r,y(v),LN)+T(l-5,y(v)+4,num(v),{a:'end',fs:12,fill:M}));[1,2,4,8,16,32,64,128,256].forEach(v=>q+=mid(x(v),H0-b+17,String(v),{fs:12}));q+=mid((l+W-r)/2,H0-4,'vectors at once',{fs:12.5});
    [[1263,A],[395,G]].forEach(([u,c])=>q+=line(l,y(u),W-r,y(u),c,{d:1,w:1.4}));[[D.v16,A],[D.v4,M],[D.v4s,G]].forEach(([m,c])=>{const p=Object.entries(m).map(([v,u])=>[x(+v),y(u)]);q+='<polyline fill="none" stroke="'+c+'" stroke-width="2.6" points="'+p.map(a=>r1(a[0])+','+r1(a[1])).join(' ')+'"/>'+p.map(a=>'<circle cx="'+r1(a[0])+'" cy="'+r1(a[1])+'" r="3.6" fill="'+c+'"/>').join('')});
    let yy=H0+6;[[A,'16 bits, PyTorch, tensor cores'],[M,'4 bits, our simple kernel'],[G,'4 bits, x read once for several rows']].forEach(([c,n])=>{q+=rect(2,yy+3,18,4,c)+T(27,yy+10,n,{fs:12.5});yy+=18});return CUW.svg(W,yy,q,'16-bit weights take about 1,280 microseconds up to 64 vectors; the simple 4-bit kernel is slower from 16 vectors on, the one that shares x from 32 on')});

  // ---- section 8: steps on a line
  fig('fb-coarse',W=>{const w=WT.filter((_,k)=>k!==4),x=v=>10+(v+.65)/1.4*(W-20);let q='',y=2;[[.1,'scale 0.1',G],[.2,'scale 0.2, because of the −1.55 far outside on the left',B]].forEach(([s,n,c])=>{CUW.wrap(n,W-4,12.5).forEach(t=>{q+=T(1,y+12,t,{fs:12.5,w:700});y+=16});y+=20;const y1=y,y2=y+46;q+=line(4,y2,W-4,y2,M);for(let k=Math.ceil(-.62/s);k*s<.75;k++)q+=line(x(k*s),y2-6,x(k*s),y2+6,I,{w:1.6})+(W<420&&s<.15&&k%2?'':mid(x(k*s),y2+21,mn((k*s).toFixed(1).replace('-0.0','0.0')),{fs:11.5}));w.forEach(v=>{const e=Math.round(v/s)*s,bad=Math.abs(v-e)>.05;q+='<circle cx="'+r1(x(v))+'" cy="'+y1+'" r="5" fill="'+(bad?B:A)+'"/>'+line(x(v),y1+5,x(e),y2-7,bad?B:A,{w:bad?2.6:1.6})});y=y2+36});return CUW.svg(W,y-6,q,'With scale 0.1 all seven weights lie near a step; with scale 0.2 three of them are moved far')});
  play('a',5,sceneA,'Step of packing');play('b',6,sceneB,'Step of unpacking');

  // ---- the live box: the sums of sections 2, 3 and 7
  const NB=[.5,1,3,7,14,32],BT=[[32,4],[16,2],[8,1.125],[4,.625]],VS=[1,2,4,8,16,32,64,128,256,512],calc=(n,b,v)=>{const gb=n*b,tb=gb/1.7,tc=2*n*v/121;return {gb,tb,tc,t:Math.max(tb,tc),tok:v/Math.max(tb,tc)*1000}};window.FBL={calc,NB,BT,VS};
  const opt=(id,a,v)=>{$(id).innerHTML=a.map((x,i)=>'<option value="'+i+'"'+(i===v?' selected':'')+'>'+x+'</option>').join('');$(id).addEventListener('change',live)};
  const f=v=>v>=100?num(Math.round(v)):v>=10?v.toFixed(1):v.toFixed(2);
  function live(){const n=NB[$('fb-n').value],[b,by]=BT[$('fb-b').value],v=VS[$('fb-v').value],r=calc(n,by,v),box=(a,c)=>'<div><div class="k">'+a+'</div><div class="v">'+c+'</div></div>',by_=r.tb>=r.tc;
    $('fb-big').innerHTML=box('weights',f(r.gb)+' GB')+box('least time of one step',f(r.t)+' ms')+box('tokens per second at most'+(v>1?', all vectors together':''),num(Math.round(r.tok)));
    const W=RD.width($('fb-two')),m=r.t;let q='',y=2;[['read the weights: '+f(r.tb)+' ms',r.tb,O,by_],['calculate: '+f(r.tc)+' ms',r.tc,A,!by_]].forEach(([t,z,c,on])=>{q+=T(1,y+12,t,{fs:12.5,w:on?700:0});y+=17;q+=rect(1,y,Math.max(2,z/m*(W-3)),20,mix(c,on?46:16),c,{rx:2});y+=29});$('fb-two').innerHTML=CUW.svg(W,y-6,q,'Time for the bytes '+f(r.tb)+' ms, for the calculations '+f(r.tc)+' ms');
    $('fb-say').innerHTML=(by_?'<b>The bytes bind.</b> Fewer bits, or more vectors at once, bring more tokens per second.':'<b>The calculations bind.</b> Fewer bits do not help any more.')+(r.gb>32?' (This model does not fit into the 32 GB of one RTX 5090. The sum is only on paper.)':'')+(b<=8?' The bytes include a scale of 32 bits for each 32 weights.':'')}
  opt('fb-n',NB.map(x=>x+' billion'),3);opt('fb-b',BT.map(x=>x[0]+' bits'),0);opt('fb-v',VS,0);stat.push(live);
  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
