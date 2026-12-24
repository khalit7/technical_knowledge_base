// The figures of lesson 23, 2D, with the course's shared drawings (PTW). Every number stands in lesson23/l23.json or rough.json, or is worked out by hand on the page (lesson23/check_numbers.py).
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',V='var(--c4)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('sh-strip').innerHTML=PTW.strip({lesson:23});$('sh-place').textContent=PTW.place(23);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(a,b,c,d,s,w,e)=>'<line x1="'+r1(a)+'" y1="'+r1(b)+'" x2="'+r1(c)+'" y2="'+r1(d)+'" stroke="'+s+'" stroke-width="'+(w||1.2)+'"'+(e?' stroke-dasharray="4 3"':'')+'/>';
  const box=(x,y,w,h,c,t,o)=>{o=o||{};const y0=y+h/2-(t.length-1)*8+4.5;return rect(x,y,w,h,o.d?'var(--card)':mix(c,o.p||18),c,o)+t.map((s,i)=>T(x+w/2,y0+i*16,s,{fs:i?12:13,a:'middle',w:i?400:700,fill:i?M:I})).join('')};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};
  const cell=(x,y,w,h,v,c,on)=>rect(x,y,w,h,mix(c,on?42:12),c,{rx:0,sw:on?2.4:1})+T(x+w/2,y+h/2+5,v,{fs:15,a:'middle',w:on?700:400});

  // start: the loss of the package on the two inputs, with the loss of knowing nothing
  fig('sh-f-puzzle',W=>{const u=(W-60)/5,Y=[30,86];let b='';[['x, stored row by row',1.92,G],['turned, stored column by column',4.63,X]].forEach(([n,v,c],i)=>{b+=T(2,Y[i]-6,n,{fs:13,w:600})+rect(2,Y[i],v*u,26,mix(c,50),c,{rx:2})+T(8+v*u,Y[i]+18,v.toFixed(2),{fs:14,w:700})});
    const x=2+4.17*u;b+=line(x,22,x,122,I,1.6,1)+T(x+4,140,'knowing nothing: 4.17',{fs:12.5,a:'end',fill:M});return PTW.svg(W,148,b,'Loss of the package: 1.92 for x, 4.63 for turned. Knowing nothing gives 4.17')});

  // section 1: three files
  fig('sh-f-files',W=>{const w=(W-4-3*8)/4,c=w+8;let b='';[['weights file',['weights'],['gpt.py','Python','PyTorch']],['exported program',['weights','list'],['Python','PyTorch']],['compiled package',['weights','code'],['C++ lib.']]].forEach(([n,a,d],i)=>{const y=i*84;b+=T(2,y+16,n,{fs:13.5,w:700});a.concat(d).forEach((t,j)=>{b+=box(2+j*c,y+24,w,40,j<a.length?B:M,[t],{d:j>=a.length,p:24})})});return PTW.svg(W,236,b,'Weights file: weights inside; needs gpt.py, Python and PyTorch. Exported program: weights and list inside; needs Python and PyTorch. Compiled package: weights and code inside; needs the C++ library of PyTorch')});

  // section 2: the recording grows
  const da=$('sh-dr-a'),PYL=['def forward(self, x):','h = self.tok(x)','  + self.pos(...)','for block in blocks:','  h = block(h)','return self.head(...)'],on=[[0],[1],[2],[3,4],[5]],REC=[[],['embedding'],['arange, embedding_1','add'],['block 1: 22 lines','block 2: 22 lines','block 3: 22 lines','block 4: 22 lines'],['layer_norm','linear']];
  const sa=i=>{const W=Math.min(620,RD.width(da)),w=W*.52,x2=w+14,w2=W-x2-2;let b=T(2,14,'Python',{fs:13,fill:M})+T(x2,14,'the list',{fs:13,fill:M})+rect(2,22,w-2,176,'var(--card)',L)+rect(x2,22,w2,300,'var(--card)',B,{d:i<4,sw:1.4});
    PYL.forEach((s,k)=>{const y=30+k*27,act=on[i].includes(k);if(act)b+=rect(6,y,w-10,24,mix(O,30),O,{rx:4,sw:1});b+=T(12+(s.startsWith('  ')?14:0),y+17,s.trim(),{fs:W<400?11.5:13,fill:i===4&&k<5?M:I,w:act?700:400})});
    let y=44;REC.slice(0,i+1).forEach((r,k)=>r.forEach(s=>{b+='<g'+(k===i?' class="rd-new"':'')+'>'+rect(x2+7,y-15,w2-14,24,mix(B,k===i?34:12),B,{rx:4,sw:.8})+T(x2+14,y+2,s,{fs:W<400?11.5:13,w:k===i?700:400})+'</g>';y+=30}));if(i===0)b+=T(x2+12,46,'still empty',{fs:12.5,fill:M});
    b+=i===0?box(2,216,w-2,52,V,['fake tensor for x','8 by 64, no numbers'],{d:1}):'';b+=T(2,344,(i+1)+'. '+['Python starts, x is a fake tensor','one lookup, one line','the places are looked up and added','the loop runs, four copies stay','the list is complete: 94 operations'][i],{fs:13,fill:M});da.innerHTML=PTW.svg(W,350,b,'step '+(i+1))};
  const A=RD.anim({card:'sh-fig-a',ctl:'sh-ctl-a',n:5,ms:5200,label:'Step of the export',list:'sh-sx-a',draw:sa});

  // section 3: the square of sizes
  fig('sh-f-sizes',W=>{const s=Math.min(250,W-110),x0=54,y0=22,px=v=>x0+v/80*s,py=v=>y0+s-v/80*s,big=px(100/80*64),k=s/110,qx=v=>x0+v*k,qy=v=>y0+s-v*k;let b=line(x0,y0,x0,y0+s,I,1.4)+line(x0,y0+s,x0+s+20,y0+s,I,1.4)+rect(qx(1),qy(64),63*k,63*k,mix(B,24),B,{rx:0});
    b+=T(x0-8,qy(64)+5,'64',{fs:12.5,a:'end'})+T(x0-8,qy(8)+5,'8',{fs:12.5,a:'end'})+T(qx(64),y0+s+18,'64',{fs:12.5,a:'middle'})+T(qx(20),y0+s+18,'20',{fs:12.5,a:'middle'})+T(qx(100),y0+s+18,'100',{fs:12.5,a:'middle'})+T(qx(50),y0+s+38,'places (characters in a text)',{fs:12.5,a:'middle',fill:M})+T(2,14,'texts',{fs:12.5,fill:M});
    const dot=(p,t,c,l,a,dx,dy)=>'<circle cx="'+r1(qx(p))+'" cy="'+r1(qy(t))+'" r="6" fill="'+c+'"/>'+T(qx(p)+dx,qy(t)+dy,l,{fs:12.5,w:700,a:a});b+=dot(64,8,O,'example 8 × 64','end',-10,-8)+dot(20,3,B,'3 × 20','start',9,0)+dot(100,2,X,'refused','middle',0,-12);return PTW.svg(W,y0+s+46,b,'A square from 1 to 64 texts and 1 to 64 places is allowed. The example is 8 by 64. 2 by 100 lies outside and is refused')});

  // section 4: two walks
  const db=$('sh-dr-b'),ST=[1,4,2,5,3,6],TB=[[1,2,3],[4,5,6]];
  const sb=i=>{const W=Math.min(620,RD.width(db)),c=Math.min(46,(W-20)/6.4),x0=8;let b=T(2,16,'the table: both tensors',{fs:13,fill:M});TB.forEach((r,a)=>r.forEach((v,j)=>{b+=cell(x0+j*c,24+a*36,c,36,v,a?O:B,i===0||(i===2||i===3)&&a===0||i===4&&a===1)}));
    b+=T(x0+3*c+12,47,'text 1',{fs:12.5,fill:B,w:700})+T(x0+3*c+12,83,'text 2',{fs:12.5,fill:O,w:700});
    if(i>=1){b+='<g'+(i===1?' class="rd-new"':'')+'>'+T(2,124,'the storage of the turned one',{fs:13,fill:M});const walk=i===2?[0,2,4]:i===3?[0,1,2]:i===4?[3,4,5]:[];ST.forEach((v,j)=>{b+=cell(x0+j*c,132,c,36,v,TB[0].includes(v)?B:O,walk.includes(j)||i===1)});b+='</g>';
      for(let k=0;k<walk.length-1;k++){const a=x0+walk[k]*c+c/2,z=x0+walk[k+1]*c+c/2,col=i===2?G:X;b+='<path d="M'+r1(a)+' 170 Q'+r1((a+z)/2)+' '+(i===2?200:190)+' '+r1(z-3)+' 173" fill="none" stroke="'+col+'" stroke-width="2.2"/><circle cx="'+r1(z-2)+'" cy="172" r="3.4" fill="'+col+'"/>'}}
    const row=(y,t,v,k,ok)=>T(2,y,t,{fs:13,fill:M})+v.map((n,j)=>cell(x0+j*c,y+8,c,34,n,k,1)).join('')+T(x0+3*c+12,y+30,ok,{fs:13,w:700,fill:k});
    if(i>=2)b+='<g'+(i===2?' class="rd-new"':'')+'>'+row(222,'PyTorch reads for text 1',[1,2,3],G,'right')+'</g>';if(i===3)b+='<g class="rd-new">'+row(286,'the package reads for text 1',[1,4,2],X,'wrong')+'</g>';if(i===4)b+='<g class="rd-new">'+row(286,'the package reads for text 2',[5,3,6],X,'wrong')+'</g>';
    b+=T(2,352,(i+1)+'. '+['the same 2 by 3 numbers','stored column by column','PyTorch jumps by its stride, 2','the package walks on by 1','no error: all are valid numbers'][i],{fs:13,fill:M});db.innerHTML=PTW.svg(W,358,b,'step '+(i+1))};
  const A2=RD.anim({card:'sh-fig-b',ctl:'sh-ctl-b',n:5,ms:5200,label:'Step of the walk',list:'sh-sx-b',draw:sb});

  // section 5: eight weights, one scale and two
  fig('sh-f-groups',W=>{const v=[.06,-.15,.084,.034,-1.5,.46,.94,-.22],one=[0,-.2,0,0,-1.6,.4,1,-.2],two=[.06,-.16,.08,.04,-1.6,.4,1,-.2],l=4,w=(W-l-4)/8;let b='';const f=(z,k)=>k<4?z/.2*44:z/1.6*44;
    [[one,'one scale: 0.2',0],[two,'two scales: 0.02 and 0.2',158]].forEach(([q,t,y],m)=>{const y0=y+82;b+=T(2,y+14,t,{fs:13.5,w:700})+line(l,y0,W-2,y0,I,1);q.forEach((z,k)=>{const x=l+k*w,h=f(z,k);b+=(z?rect(x+w*.18,h>0?y0-h:y0,w*.64,Math.abs(h),mix(k<4?O:B,45),k<4?O:B,{rx:2}):T(x+w/2,y0-22,'0',{fs:14,a:'middle',w:700,fill:X}))+line(x+w*.06,y0-f(v[k],k),x+w*.94,y0-f(v[k],k),I,2)});b+=line(l+4*w,y+26,l+4*w,y+136,L,1.4,1)});
    b+=T(l+2*w,314,'enlarged 8 times',{fs:12,a:'middle',fill:M})+T(l+6*w,314,'last four',{fs:12,a:'middle',fill:M});return PTW.svg(W,320,b,'With one scale of 0.2 three of the first four weights become 0. With a scale of 0.02 for the first four they come back nearly unchanged')});

  // section 6: bytes
  fig('sh-f-bytes',W=>{const u=(W-4)/12770304;let b='';[['float32',12582912,0,'12,770,304'],['8 bits',3145728,46080,'3,379,200'],['4 bits, groups of 32',1572864,786432,'2,546,688']].forEach(([n,a,s,t],i)=>{const y=i*62;let x=2;b+=T(2,y+15,n,{fs:13.5,w:700})+T(W-2,y+15,t+' bytes',{fs:13,a:'end'});[[a,B],[s,O],[187392,M]].forEach(([v,c])=>{if(v){b+=rect(x,y+22,v*u,26,mix(c,60),c,{rx:0,sw:.8});x+=v*u}})});return PTW.svg(W,176,b,'float32 12,770,304 bytes, 8 bits 3,379,200, 4 bits 2,546,688, of which 187,392 stay in float32 each time')});

  // section 7: times against float32, logarithmic
  fig('sh-f-speed',W=>{const D=[['1 row',[@@SPEED 1@@]],['512 rows',[@@SPEED 3@@]]],N=['8 bits','8 bits, input too','4 bits'],l=2,lg=v=>Math.log(v)/Math.log(4),lo=-1,hi=3.35,X0=l,u=(W-X0-52)/(hi-lo),px=v=>X0+(lg(v)-lo)*u;let b='',y=0;D.forEach(([t,r])=>{b+=T(2,y+15,t,{fs:14,w:700});r.forEach((v,k)=>{const yy=y+24+k*40,a=px(1),z=px(v),c=v<1?G:X;b+=T(2,yy+11,N[k],{fs:12.5,fill:M})+rect(Math.min(a,z),yy+16,Math.abs(z-a),15,mix(c,50),c,{rx:2})+T(v<1?a+6:z+6,yy+29,(v<1?v.toFixed(2):v<10?v.toFixed(1):Math.round(v))+' ×',{fs:13,w:700})});r.forEach((v,k)=>{b+=line(px(1),y+37+k*40,px(1),y+58+k*40,I,1.8)});y+=158});[1/4,1,4,16,64].forEach(v=>{b+=T(Math.max(12,px(v)),y+10,v===.25?'¼':v,{fs:12,a:'middle',fill:M})});return PTW.svg(W,y+16,b,'Time against float32')});

  // section 8: four differences, logarithmic
  fig('sh-f-ship',W=>{const D=[['compiled, against the model','0.000004',4e-6,G],['8 bits, against float32','0.03',.03,B],['4 bits, against float32','0.36',.36,O],['compiled, turned input','11.4',11.4,X]],lo=-6.4,u=(W-84)/(1.3-lo);let b='';D.forEach(([n,t,v,c],i)=>{const y=i*46,w=(Math.log10(v)-lo)*u;b+=T(2,y+13,n,{fs:12.5})+rect(2,y+19,w,18,mix(c,50),c,{rx:2})+T(8+w,y+33,t,{fs:13,w:700})});for(let e=-6;e<=1;e++){const x=2+(e-lo)*u;b=line(x,16,x,180,L,1)+b}b+=T(2,198,'From one grey line to the next: 10 times more.',{fs:12.5,fill:M});return PTW.svg(W,204,b,'Largest difference of a score: compiled 0.000004, 8 bits 0.03, 4 bits 0.36, compiled with a turned input 11.4')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();A2.redraw()});
})();
