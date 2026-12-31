// The figures of lesson 20, 2D: the course's shared drawings (OSW) and 40_js_gd_data.js (GDD, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.GDD)return;const $=id=>document.getElementById(id),T=OSW.text,D=GDD,B='var(--c1)',K='var(--c2)',V='var(--c5)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('gd-strip').innerHTML=OSW.strip({lesson:20});$('gd-place').textContent=OSW.place(20);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};if(el)stat.push(d);return d};
  const box=(x,y,w,h,c,a,b,o)=>{o=o||{};return rect(x,y,w,h,mix(c,o.lit?34:14),c,{sw:o.lit?2.4:1.3,d:o.d})+T(x+w/2,y+(b?h/2-3:h/2+5),a,{a:'middle',w:700,fs:o.fs||13})+(b?T(x+w/2,y+h/2+14,b,{a:'middle',fs:12,fill:M}):'')};
  const border=(y,W)=>line(0,y,W,y,R,1.8,1);

  // ---- hero: three answers
  fig('gd-hero',W=>{const q=[[D.rt,'the program\'s CUDA','torch.version.cuda',B],[D.smi,'the driver\'s CUDA','top line of nvidia-smi',K],[D.nvcc,'the compiler\'s CUDA','nvcc --version',M]];let b='';
    q.forEach(([v,n,t,c],i)=>{const y=2+i*74;b+=rect(1,y,W-2,64,mix(c,10),c,{sw:1.5})+T(16,y+42,v,{w:700,fs:27})+T(96,y+28,n,{w:700,fs:14})+T(96,y+48,t,{fs:12.5,fill:M})});
    return svg(W,222,b,q.map(z=>z[1]+': '+z[0]+' ('+z[2]+')').join('; '))});

  // ---- the floors
  fig('gd-stack',W=>{let b='';const F=[['PyTorch',D.torch,B],['CUDA runtime',D.rt,B],['libcuda','driver '+D.drv,K]],h=44;let y=2;
    b+=rect(1,y,W-2,178,'none',I,{sw:1.4})+T(11,y+18,'your process',{w:700,fs:13});y+=26;F.forEach(([n,v,c],i)=>{b+=box(10,y,W-20,h-4,c,'','')+T(20,y+25,n,{w:700,fs:13.5})+T(W-20,y+25,v,{a:'end',fs:12.5});y+=h+4});
    b+=border(196,W)+T(W-2,191,'user mode',{a:'end',fs:12,fill:M})+T(W-2,211,'kernel',{a:'end',fs:12,fill:M});
    b+=arr(W*.35,176,W*.35,222,K,2.6)+rect(1,225,W-2,48,mix(K,16),K,{sw:1.4})+T(20,254,'kernel module',{w:700,fs:13.5})+T(W-20,254,'driver '+D.drv,{a:'end',fs:12.5});
    b+=arr(W*.35,275,W*.35,294,K,2.6)+rect(1,297,W-2,46,mix(M,12),M,{sw:1.4})+T(20,325,'the card',{w:700,fs:13.5})+T(W-20,325,'RTX 5090',{a:'end',fs:12.5});
    return svg(W,347,b,'In your process: PyTorch, the CUDA runtime and libcuda. Below the border to the kernel: the kernel module, then the card. libcuda and the kernel module have the same version')});

  // ---- stepper: one launch
  const dA=i=>{const el=$('gd-dr-a'),W=RD.width(el),cw=(W-26)/4,yr=106;let b=rect(1,2,W-2,208,mix(B,5),B,{sw:1.4})+T(11,21,'memory of your process',{w:700,fs:13});
    const has=i>=0,o=i>=1,p=i>=2;
    b+=rect(11,32,W*.52,38,o?mix(B,i===1?40:18):'none',o?B:L,{sw:i===1?2.6:1.2,d:!o})+T(21,56,o?'order: "square"':'place for orders',{fs:13,w:o?700:400});
    b+=T(11,96,'ring 7',{fs:12.5,w:600});
    for(let k=0;k<4;k++){const x=11+k*(cw+1.3),used=k<2,mine=k===2&&p;b+=rect(x,yr,cw-4,34,mine?mix(B,i===2?40:18):used?mix(M,14):'none',mine?B:M,{sw:mine&&i===2?2.6:1.1,d:!used&&!mine,rx:4})+T(x+cw/2-2,yr+22,used?'done':mine?'5000':k,{a:'middle',fs:12.5,w:mine?700:400})}
    const px=11+(p?3:2)*(cw+1.3)+cw/2-2;b+=arr(px,166,px,144,I,2.2)+T(px,180,'put = '+(p?3:2),{a:'middle',w:700,fs:13});
    if(o&&p)b+=arr(11+2*(cw+1.3)+cw/2,yr-2,Math.min(W*.52,11+2*(cw+1.3)+cw/2),73,B,1.8);
    b+=rect(11,168,Math.min(120,W*.36),34,mix(V,i===3?46:14),V,{sw:i===3?2.8:1.3})+T(11+Math.min(120,W*.36)/2,190,'doorbell',{a:'middle',w:700,fs:13});
    b+=border(222,W);
    const kw=W*.42,gx=W*.5;b+=rect(gx,250,W-gx-1,62,mix(G,i===4?40:10),G,{sw:i===4?2.6:1.3})+T(gx+(W-gx)/2,275,'the card',{a:'middle',w:700,fs:13.5})+T(gx+(W-gx)/2,295,i===4?'runs "square"':i===3?'hears the bell':'idle',{a:'middle',fs:12.5});
    b+=rect(1,250,kw,62,mix(K,i===0?40:8),K,{sw:i===0?2.6:1.2})+T(1+kw/2,275,'kernel module',{a:'middle',w:700,fs:13})+T(1+kw/2,295,i===0?'prepares all this':'not asked',{a:'middle',fs:12.5});
    if(i===0)b+=arr(kw*.72,206,kw*.72,247,K,3);
    if(i===3)b+=arr(Math.min(120,W*.36)+4,204,gx+22,247,V,3.6);
    if(i===4)b+=arr(gx+(W-gx)*.3,247,11+2*(cw+1.3)+cw*.55,146,G,3.2)+T(gx+(W-gx)*.3+10,240,'fetches it',{fs:12.5,w:600,halo:true});
    b+=T(2,336,['System calls: many, but only once','System calls for this launch: 0','System calls for this launch: 0','System calls for this launch: 0','System calls for this launch: 0'][i],{w:700,fs:14});
    el.innerHTML=svg(W,344,b,['libcuda asks the kernel module once; ring and doorbell are ready','The order is written','Place 2 points to the order, put is 3','The doorbell is written: the card notices','The card fetches the order, runs it and marks it as done'][i])};
  const aA=RD.anim({card:'gd-fig-a',ctl:'gd-ctl-a',n:5,draw:dA,ms:4200,label:'Step of the launch',list:'gd-sx-a'});

  // ---- the container
  fig('gd-boxfig',W=>{let b=rect(1,2,W-2,232,mix(I,3),I,{sw:1.6,d:1})+T(11,21,'the container',{w:700,fs:13.5}),y=30;const n=W<400;
    b+=box(11,y,W-22,38,B,'PyTorch','')+box(11,y+44,W-22,38,B,'CUDA runtime','');y=122;
    b+=box(11,y,W-22,38,K,'libcuda','')+box(11,y+44,W-22,54,K,n?'/dev/nvidia0 ...':'/dev/nvidia0, nvidiactl, nvidia-uvm','and the permission to open them',{fs:12.5});
    b+=T(W-20,54,'image',{a:'end',fs:12,fill:M})+T(W-20,98,'image',{a:'end',fs:12,fill:M})+T(W-20,146,'lent',{a:'end',fs:12,fill:M});
    b+=arr(W/2,222,W/2,252,K,2.8)+border(243,W);
    b+=rect(1,255,W-2,52,mix(K,16),K,{sw:1.6})+T(W/2,276,'kernel module',{a:'middle',w:700,fs:13.5})+T(W/2,295,'in the one kernel of the host',{a:'middle',fs:12.5})+box(1,315,W-2,34,M,'the card','');
    return svg(W,353,b,'In the container: PyTorch and CUDA runtime from the image; libcuda, the device files and the permission lent by the host. Below: the kernel module in the host\'s kernel, and the card')});

  // ---- sharing
  fig('gd-sharefig',W=>{const x0=2,w=W-54,h=56,u=w/20;let b='',y=0;const bl=(x,yy,ww,hh,c,t)=>rect(x,yy,ww,hh,mix(c,34),c,{rx:3,sw:1.2})+(t?T(x+ww/2,yy+hh/2+5,t,{a:'middle',w:700,fs:13}):'');
    [['turns','20 ms'],['MPS','10 ms'],['MIG, two halves','10 ms']].forEach(([t,e],i)=>{b+=T(x0,y+16,t,{w:700,fs:13.5});y+=23;b+=rect(x0,y,w,h,'none',L,{rx:3});
      if(i===0)for(let k=0;k<4;k++)b+=bl(x0+k*5*u,y+(k%2?h/2:0),5*u,h/2,k%2?V:B,k%2?'B':'A');
      else b+=bl(x0,y,10*u,h/2,B,'A')+bl(x0,y+h/2,10*u,h/2,V,'B');
      if(i===2)b+=line(x0,y+h/2,x0+w,y+h/2,I,3.4);
      b+=T(W-2,y+h/2+5,e,{a:'end',w:700,fs:13});y+=h+14});
    b+=arr(x0,y+2,x0+w,y+2,M,1.6)+T(x0,y+20,'0',{fs:12})+T(x0+10*u,y+20,'10 ms',{a:'middle',fs:12})+T(x0+w,y+20,'20 ms',{a:'end',fs:12});
    return svg(W,y+26,b,'Turns: A and B alternate on half of the card and are done after 20 ms. MPS: side by side, 10 ms. MIG: side by side with a fixed wall, 10 ms')});

  // ---- Xid ladder
  fig('gd-xidfig',W=>{const S=[['13, 31, 43, 94','start the program again','you',B],['48, 95, 119, 120','reset the card','root, nobody using it',K],['119 or 120 again, 79','restart the machine','root; all programs end',V],['79 again, 48 again','change card, plug or power','a person at the machine',R]];let b='';
    S.forEach(([x,a,w,c],i)=>{const y=2+i*80,q=i*10;b+=rect(1+q,y,W-2-q,62,mix(c,12),c,{sw:1.5})+T(13+q,y+20,'Xid '+x,{fs:12.5,fill:M})+T(13+q,y+38,a,{w:700,fs:13.5})+T(13+q,y+55,w,{fs:12.5});if(i<3)b+=arr(30+q,y+64,30+q,y+79,M,2)});
    return svg(W,308,b,S.map(z=>'Xid '+z[0]+': '+z[1]+' ('+z[2]+')').join('; '))});

  // ---- S and D
  fig('gd-stuckfig',W=>{const x0=2,w=W-4,u=w/8,bar=(y,x,ww,c,t)=>rect(x0+x*u,y,ww*u,30,mix(c,30),c,{rx:3})+T(x0+(x+ww/2)*u,y+20,t,{a:'middle',w:700,fs:13});
    let b=T(x0+u,14,'KILL',{a:'middle',w:700,fs:13,fill:R})+T(x0+6.7*u,14,'thaw',{a:'middle',w:700,fs:13,fill:G});
    b+=T(x0,50,'the sleeper',{fs:13,w:600})+bar(58,0,1,G,'S')+T(x0+u+8,78,'gone at once',{fs:12.5});
    b+=T(x0,120,'the writer',{fs:13,w:600})+bar(128,0,1,K,'D')+bar(128,1,5.7,K,'D, KILL is noted')+T(x0+6.7*u+7,148,'gone',{fs:12.5});
    b+=line(x0+u,20,x0+u,34,R,2)+line(x0+u,55,x0+u,91,R,2.4)+line(x0+u,125,x0+u,161,R,2.4)+line(x0+6.7*u,20,x0+6.7*u,161,G,2,1);
    b+=arr(x0,176,x0+w,176,M,1.6)+T(x0,194,'0',{fs:12})+T(x0+u,194,'1 s',{a:'middle',fs:12})+T(x0+6.7*u,194,'over 6 s',{a:'middle',fs:12});
    return svg(W,200,b,'KILL after one second ends the sleeper at once. The writer stays in state D with KILL noted until the file system is thawed more than five seconds later; then it is gone')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw()});
})();
