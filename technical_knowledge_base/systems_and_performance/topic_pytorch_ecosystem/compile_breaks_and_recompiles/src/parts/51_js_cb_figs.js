// The figures of lesson 17, 2D, with the course's shared drawings (PTW). Counts and times come from window.CBD (lesson17/build_data.py --figures).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=v=>Math.round(v).toLocaleString('en-US'),D=window.CBD;
  $('cb-strip').innerHTML=PTW.strip({lesson:17});$('cb-place').textContent=PTW.place(17);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const mono=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||13)+'" font-family="ui-monospace,Menlo,Consolas,monospace" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+' xml:space="preserve">'+s+'</text>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(600,RD.width(el)))})};

  // section 1: the function above or on the left, what becomes of it beside it. State per step: line lit; graph 1 (0 no, 1 being read, 2 there, 3 runs); Python; graph 2
  const da=$('cb-dr-a'),SRC=['scores = table[x]','print("largest score:",','      scores.max().item())','return softmax(scores)'];
  const ST=[{l:[0],g:['look-up'],a:1,b:0,p:0,t:'call 1: reading'},{l:[2],g:['look-up','max'],a:1,b:0,p:0,t:'call 1: reading'},{l:[1,2],g:['look-up','max'],a:2,b:0,p:0,t:'call 1: stop, a real number is needed',stop:1},{l:[1,2],g:['look-up','max'],a:3,b:0,p:1,t:'call 1: graph 1 runs, Python prints'},{l:[3],g:['look-up','max'],a:2,b:1,p:2,t:'call 1: reading on, and graph 2 runs'},{l:[],g:['look-up','max'],a:3,b:3,p:1,t:'call 2: nothing is read'}];
  const drawA=i=>{const W=Math.min(600,RD.width(da)),nar=W<440,s=ST[i],lw=nar?W-4:W*.47,rx=nar?2:W*.52,rw=nar?W-4:W*.48-4,ry=nar?146:0;let b=T(2,16,'the function',{fs:13,fill:M,w:600});
    SRC.forEach((q,k)=>{const on=s.l.includes(k),py=on&&(s.stop||s.p===1);b+=rect(2,24+k*28,lw,25,on?mix(py?O:B,22):'var(--soft)',on?(py?O:B):L)+mono(9,41+k*28,q,{fs:nar?13:Math.min(13,(lw-14)/14.6)})});
    b+=T(rx,ry+16,s.t,{fs:13,w:700,fill:s.stop?O:'var(--ink)'});
    const box=(y,h,on,name,ops,run,c)=>(on?'<g class="'+(on===1||run?'rd-new':'')+'">':'<g>')+rect(rx,y,rw,h,on?mix(c,run?30:13):'none',on?c:L,{d:!on||on===1&&!run,sw:run?2.4:1.2})+T(rx+9,y+18,name,{fs:13,w:700,fill:on?'var(--ink)':M})+(run?T(rx+rw-9,y+18,'runs',{fs:12.5,a:'end',w:700,fill:c}):'')+(on?T(rx+9,y+36,ops,{fs:13}):'')+'</g>';
    b+=box(ry+24,46,s.a,'compiled graph 1',s.g.join(', '),s.a===3,B)+box(ry+78,46,s.p?2:0,'Python',s.p?'prints 1.79999...':'',s.p===1,O)+box(ry+132,46,s.b,'compiled graph 2',s.b?'softmax':'',s.b===3||i===4,B);
    da.innerHTML=PTW.svg(W,ry+184,b,'Step '+(i+1)+': '+s.t)};
  const A=RD.anim({card:'cb-fig-a',ctl:'cb-ctl-a',n:6,ms:4800,list:'cb-sx-a',label:'Step',draw:drawA});

  // section 1, second half: one forward pass as a lane, for three places of the alarm
  fig('cb-f-places',W=>{const hat='<defs><pattern id="cb-hat" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V7" stroke="'+M+'" stroke-width="2"/></pattern></defs>';let b=hat,y=0;
    const seg=(x,w,k)=>k==='c'?rect(x,y+24,w,30,mix(B,34),B,{rx:4}):k==='p'?rect(x,y+24,w,30,O,O,{rx:2}):rect(x,y+24,w,30,'url(#cb-hat)',M,{rx:4});
    const lane=(t,S)=>{b+=T(2,y+16,t,{fs:13.5,w:700});const tot=S.reduce((a,s)=>a+s[1],0),u=(W-4-(S.length-1)*2)/tot;let x=2;S.forEach(s=>{b+=seg(x,s[1]*u,s[0]);x+=s[1]*u+2});y+=76};
    lane('nowhere: 1 run',[['c',100]]);lane('after the loop: 2 runs',[['c',88],['p',3],['c',9]]);
    const S=[['e',9]];for(let k=0;k<4;k++)S.push(['c',12],['p',3],['c',4.5]);S.push(['e',12]);const y0=y;lane('in the block: 8 runs',S);
    const tot=S.reduce((a,s)=>a+s[1],0),u=(W-4-(S.length-1)*2)/tot,bx=k=>2+9*u+2+k*(19.5*u+6);for(let k=0;k<4;k++)b+=T(bx(k)+(19.5*u+4)/2,y0+70,W<400?String(k):'block '+k,{fs:12,a:'middle',fill:M});
    return PTW.svg(W,y,b,'One forward pass: one run of one compiled graph; two runs with the alarm after the loop; eight runs with Python between them when the alarm is in the block')});

  // section 1, third part: the rest after a break, in guess and in the loop of the GPT
  fig('cb-f-rest',W=>{let b='',y=0;const bx=(x,w,t,c,o)=>rect(x,y,w,34,c==='x'?'var(--soft)':mix(c,26),c==='x'?L:c,{rx:4,d:o})+T(x+w/2,y+22,t,{fs:13,a:'middle'}),br=x=>'<path d="M'+r1(x)+' '+(y-5)+'V'+(y+39)+'" stroke="'+O+'" stroke-width="4"/>';
    b+=T(2,16,'in guess: one rest',{fs:13.5,w:700});y=30;b+=bx(2,W*.42,'up to the print',B)+br(W*.42+7)+bx(W*.42+12,W*.42,'the rest: softmax',G);y+=66;
    b+=T(2,y,'in the loop: a rest in every round',{fs:13.5,w:700});y+=14;const u=(W-4)/4;
    for(let r=0;r<3;r++){const x0=2+r*u*.72,w1=u*.62;b+=bx(x0,w1,W<440?String(r+1):'round '+(r+1),B)+br(x0+w1+5)+bx(x0+w1+10,W-2-(x0+w1+10),'the rest: '+(r===2?'round 4':r===1?'rounds 3 and 4':'rounds 2 to 4'),G,1);y+=50}
    b+=T(2,y+12,'and round 4 breaks as well',{fs:13,fill:M});return PTW.svg(W,y+20,b,'In guess one new function is enough after the break. In the loop the rest holds the next rounds, which break again, so every round needs another one')});

  // section 2: the levels of the message; section 3: the lanes before and after the repair
  fig('cb-f-msg',W=>{const R=[['model.py, line 142','x = blk(x)','in the loop over the blocks',B],['watched.py, line 5','if x.isnan().any():','the line to repair',O],['the reason','data-dependent branching','the if needs a real number',O]];let b='';R.forEach(([h,c,t,col],i)=>{const x=i*(W<400?10:22),y=i*92;b+=rect(x+1,y+1,W-2-x-(W<400?0:8),64,mix(col,i===1?26:12),col,{sw:i===1?2.4:1.2})+T(x+12,y+20,h,{fs:13.5,w:700})+mono(x+12,y+38,c)+T(x+12,y+56,t,{fs:13,fill:M});if(i<2)b+='<path d="M'+(x+34)+' '+(y+66)+'V'+(y+84)+'" stroke="var(--ink)" stroke-width="1.6"/><path d="M'+(x+29.5)+' '+(y+82)+'h9l-4.5 9z" fill="var(--ink)"/>'});return PTW.svg(W,252,b,'model.py line 142 calls watched.py line 5, whose if needs a real number')});
  if(D)fig('cb-f-rep',W=>{const hat='<defs><pattern id="cb-hat2" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V7" stroke="'+M+'" stroke-width="2"/></pattern></defs>';let b=hat;const S=[['e',9]];for(let k=0;k<4;k++)S.push(['c',12],['p',2.8],['c',5]);S.push(['e',12]);const tot=S.reduce((a,s)=>a+s[1],0),u=(W-4-(S.length-1)*2)/tot;let x=2;
    b+=T(2,16,'with .item() and if: '+D.rep[0]+' runs',{fs:13.5,w:700});S.forEach(([k,w])=>{const c=k==='c'?B:k==='p'?O:M;b+=rect(x,24,w*u,34,k==='c'?mix(B,34):k==='p'?O:'url(#cb-hat2)',c,{rx:k==='p'?2:4});x+=w*u+2});for(let k=0;k<4;k++)b+=T(2+9*u+2+k*(19.8*u+6)+(19.8*u+4)/2,75,W<400?String(k):'block '+k,{fs:12,a:'middle',fill:M});
    b+=T(2,108,'with torch.where: '+D.rep[1]+' run',{fs:13.5,w:700})+rect(2,116,W-4,34,mix(B,34),B,{rx:4});return PTW.svg(W,154,b,'Before the repair '+D.rep[0]+' runs with Python between them, after it one run')});

  // section 3: the rule about a number: where the cut falls, and which second piece each of four calls uses
  fig('cb-f-number',W=>{let b='',y=0;const a=W*.3,g=54,x2=a+g+6,w2=W-2-x2,V=[['2.0','fixed: / 2.0','read',B],['4.0','open: / item','read again',B],['8.0','open: / item','kept',G],['16.0','open: / item','kept',G]];
    b+=T(2,16,'first piece',{fs:13.5,w:700})+T(a+g/2+4,16,'the cut',{fs:13.5,a:'middle',w:700,fill:O})+T(W-2,16,'second piece',{fs:13.5,w:700,a:'end'});y=26;
    V.forEach(([v,t,how,c],i)=>{b+=rect(2,y,a-4,38,mix(i?G:B,i?16:30),i?G:B)+T(a/2,y+24,'x.max()',{fs:13,a:'middle'})+rect(a+4,y,g-4,38,mix(O,34),O,{rx:3})+T(a+g/2+2,y+24,v,{fs:13.5,a:'middle',w:700})+rect(x2,y,w2,38,mix(c,c===G?16:30),c)+T(x2+10,y+24,t,{fs:13,w:600})+(W<420?'':T(W-12,y+24,how,{fs:12.5,a:'end',fill:M}));y+=46});
    return PTW.svg(W,y,b,'The number 2.0 is written into the second piece; with 4.0 the piece is read again and left open; 8.0 and 16.0 use the open one')});

  // sections 4 and 5: rows of squares, one for each call
  const sq=(W,rows,h)=>{const n=rows[0][1].length,cw=(W-4)/n;let b='',y=0;rows.forEach(([name,V,R])=>{b+=T(2,y+16,name,{fs:13.5,w:700});V.forEach((v,j)=>{const c=R[j]==='R'?B:R[j]==='='?G:O;b+=rect(2+j*cw+1,y+24,cw-2,34,mix(c,R[j]==='='?16:34),c,{rx:4})+T(2+(j+.5)*cw,y+38,String(v),{fs:n>6&&W<420?11:12.5,a:'middle'})+T(2+(j+.5)*cw,y+53,R[j]==='R'?'R':R[j]==='='?'=':'-',{fs:12.5,a:'middle',w:700,fill:'var(--ink)'})});y+=h});return [b,y]};
  if(D)fig('cb-f-calls',W=>{const V=[[8,8,8,5,8,8,8,5,8,8,8,5],[1,1.25,1.5,1.75,2,2.25,2.5,2.75,3,3.25,3.5,3.75],[1,2,3,4,5,6,7,8,9,10,11,12],[0,1,2,3,4,5,6,7,8,9,10,11]],N=['size of the batch','temperature, a float','rounds of a loop','counter in the model'];
    const [b,y]=sq(W,N.map((n,i)=>[n,W<420?V[i].map(v=>String(v).replace(/^0/,'0')):V[i],D.calls[i]]),70);return PTW.svg(W,y-8,b,'Twelve calls for each of four functions: '+N.map((n,i)=>n+' '+D.calls[i].join(' ')).join('; '))});
  if(D)fig('cb-f-sizes',W=>{const V=[64,32,48,16,1,64],R=D.sizes,c=k=>R[k].filter(x=>x==='R').length;const [b,y]=sq(W,[['as it is: '+c('as it is')+' readings',V,R['as it is']],['dynamic=True: '+c('dynamic=True')+' readings',V,R['dynamic=True']],['dynamic=False: '+c('dynamic=False')+' readings',V,R['dynamic=False']]],72);return PTW.svg(W,y-8,b,'Window lengths 64, 32, 48, 16, 1, 64 under three settings, with the calls that were read')});

  // section 6: first step in seconds
  if(D)fig('cb-f-first',W=>{const F=D.first,mx=Math.max(...F.whole,...F.blocks),x0=74,w=v=>(W-x0-52)*v/mx;let b='',y=0;[['whole model compiled','whole',B],['block by block','blocks',G]].forEach(([n,k,c])=>{b+=T(2,y+16,n,{fs:14,w:700});F[k].forEach((v,j)=>{const yy=y+24+j*32;b+=T(2,yy+18,(j?8:4)+' blocks',{fs:13,fill:M})+rect(x0,yy,w(v),26,mix(c,40),c,{rx:4})+T(x0+w(v)+6,yy+18,v.toFixed(1)+' s',{fs:13,w:600})});y+=100});return PTW.svg(W,y-10,b,'First step: whole model '+F.whole.join(' and ')+' seconds with 4 and 8 blocks; block by block '+F.blocks.join(' and '))});

  // section 7: what each cause has cost by a given step
  if(D)fig('cb-f-cost',W=>{const N=Math.ceil(D.even*2/5000)*5000,mx=N*D.diff/1000,H=236,x=v=>42+v/N*(W-58),y=v=>H-36-v/mx*(H-62),ln=(a,b2,c)=>'<path d="M'+r1(x(0))+' '+r1(y(a))+'L'+r1(x(N))+' '+r1(y(b2))+'" stroke="'+c+'" stroke-width="2.6" fill="none"/>';let b='<path d="M42 14V'+(H-36)+'H'+(W-8)+'" stroke="'+L+'" fill="none"/>';
    for(const v of [0,N/2,N])b+=T(x(v),H-18,num(v),{fs:12,a:v===N?'end':'middle',fill:M});const st=mx>8?5:mx>4?2:1;for(let v=st;v<mx;v+=st)b+=T(37,y(v)+4,v+' s',{fs:12,a:'end',fill:M})+'<path d="M42 '+r1(y(v))+'H'+(W-8)+'" stroke="'+L+'" stroke-width=".7"/>';
    b+=rect(x(D.band[0]),14,x(D.band[1])-x(D.band[0]),H-50,'color-mix(in srgb,var(--mute) 16%,transparent)','none',{rx:0});b+=ln(D.number,D.number,B)+ln(0,mx,O)+'<circle cx="'+r1(x(D.even))+'" cy="'+r1(y(D.number))+'" r="5" fill="var(--ink)"/>'+T(x(D.even)+4,y(D.number)+22,'equal at about '+num(D.even),{fs:13,w:600});
    b+=T(x(N*.86),y(mx*.86)-8,'the alarm',{fs:13.5,a:'end',fill:O,w:700})+T(x(N*.02),y(D.number)-9,'the number',{fs:13.5,fill:B,w:700})+T(W-8,H-2,'training steps',{fs:12,a:'end',fill:M});
    return PTW.svg(W,H+2,b,'Extra seconds against training steps: the number costs '+D.number+' s at once, the alarm '+D.diff+' ms a step; equal at about '+num(D.even)+' steps')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);if(RD.onResize)RD.onResize(()=>{all();A.redraw()});
})();
