// The figures of lesson 11, 2D: the course's shared drawings (CUW) and 50_js_cm_data.js (CMD, recorded).
(function(){
  if(!window.CUW||!window.RD||!window.CMD)return;
  const $=id=>document.getElementById(id),T=CUW.text,D=CMD,A='var(--c1)',B='var(--c2)',G='var(--c3)',M='var(--mute)',LN='var(--line)',I='var(--ink)',num=CUW.num,r1=x=>Math.round(x*10)/10;
  $('cm-strip').innerHTML=CUW.strip({lesson:11});$('cm-place').textContent=CUW.place(11);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',MO='ui-monospace,Menlo,Consolas,monospace';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 3"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const code=(x,y,s,fs,o)=>T(x,y,s,Object.assign({fs:fs},o||{})).replace('<text ','<text style="font-family:'+MO+'" ');
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1.5)+'"'+(o.d?' stroke-dasharray="4 3"':'')+'/>'};
  const down=(x,y1,y2,c)=>line(x,y1,x,y2-6,c)+'<path d="M'+r1(x-5)+' '+r1(y2-8)+'h10l-5 8z" fill="'+c+'"/>',right=(x1,x2,y,c)=>line(x1,y,x2-6,y,c)+'<path d="M'+r1(x2-8)+' '+r1(y-5)+'v10l8 -5z" fill="'+c+'"/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};
  const note=(W,y,s)=>rect(1,y,W-2,27,mix(M,10),LN,{rx:7})+T(W/2,y+18,s,{a:'middle',fs:W<380?11.5:12.5,w:600});

  fig('cm-hero',W=>{const mx=3700,sc=(W-2)/mx;let y=2,b='';[['v = v * 0.99f + 0.01f','kernel one',D.one],['v = v * 0.99 + 0.01','kernel two',D.two]].forEach(([t,n,v],k)=>{const c=k?B:G;b+=T(0,y+13,n,{fs:13.5,w:700})+code(0,y+33,t,13)+rect(1,y+42,v*sc,26,mix(c,16),c)+rect(1,y+42,316*sc,26,mix(c,60),c)+(k?T(v*sc-8,y+60,num(v)+' µs',{a:'end',fs:13,w:700}):T(v*sc+9,y+60,num(v)+' µs',{fs:13,w:700}));y+=92});
    return CUW.svg(W,y-14,b,'Kernel one: '+D.one+' µs. Kernel two: '+num(D.two)+' µs. The memory needs at least 316 µs for each')});

  fig('cm-st',W=>{const R=[['C++','what you write','y[i] = x[i] * x[i];','1 line that works',A],['PTX','for an imagined card','mul.f32 %r7, %r6, %r6;','18 instructions, as many registers as needed',G],['machine code','for the RTX 5090','FMUL R7, R2, R2 ;','17 instructions, real registers',B]];let b='',y=1;
    R.forEach(([n,w,c,s,col],k)=>{b+=rect(1,y,W-2,82,mix(col,10),col,{rx:9})+T(14,y+22,n,{fs:15,w:700})+T(W-14,y+22,w,{a:'end',fs:12.5,fill:M})+code(14,y+46,c,W<380?12:13.5)+T(14,y+68,s,{fs:12.5});y+=82;if(k<2){b+=down(28,y+2,y+34,M)+T(42,y+23,k?'nvcc, second half: ptxas':'nvcc, first half',{fs:12.5,w:600});y+=36}});
    b+=down(28,y+2,y+34,M)+T(42,y+23,'this one runs on the card',{fs:12.5,w:600});return CUW.svg(W,y+36,b,'C++, then PTX with 18 instructions, then machine code with 17 instructions')});

  // thread 6: registers and memory through the five PTX lines
  const PL=['mul.wide.s32 %rd5, %r1, 4;','add.s64 %rd6, %rd3, %rd5;','ld.global.b32 %r6, [%rd6];','mul.f32 %r7, %r6, %r6;','st.global.b32 [%rd7], %r7;'],PN=['6 × 4 = 24','1000 + 24 = 1024','at address 1024 lies 2.5','2.5 × 2.5 = 6.25','6.25 goes to address 2024'];
  const elp=$('cm-dr-p');
  function sceneP(W,s){const lw=Math.min(190,W*.46),rx=lw+26,rw=W-rx-1,rh=29;let b=code(0,15,PL[s],W<380?12:14,{w:700})+T(0,36,PN[s],{fs:13});
    b+=T(0,64,'registers of thread 6',{fs:12.5,w:700});
    [['%r1','6','i',-1],['%rd3','1000','start of x',-1],['%rd7','2024','place in y',-1],['%rd5','24','bytes',0],['%rd6','1024','place in x',1],['%r6','2.5','the number',2],['%r7','6.25','its square',3]].forEach(([n,v,w,k],i)=>{const y=72+i*rh,on=s>=k,now=s===k;b+=rect(1,y,lw,rh-4,on?mix(A,now?45:10):'none',on?A:LN,{d:!on,c:now?'rd-new':'',sw:now?2:1})+code(8,y+17,n,12.5,{fill:on?I:M})+(on?T(62,y+17,v,{fs:13,w:700})+(lw>170?T(lw-6,y+17,w,{a:'end',fs:11.5,fill:M}):''):'')});
    const m=(y0,t,base,V,hot,k)=>{let q=T(rx,y0-8,t,{fs:12.5,w:700});V.forEach((v,i)=>{const h=i===1&&s===k,yy=y0+i*24;q+=rect(rx,yy,rw,22,h?mix(B,45):mix(M,7),h?B:LN,{rx:3,sw:h?2:1,c:h?'rd-new':''})+T(rx+7,yy+15.5,String(base+20+i*4),{fs:12,fill:M})+T(rx+rw-8,yy+15.5,v,{a:'end',fs:13,w:h?700:500})});return q};
    b+=m(72,'memory: x',1000,['5','2.5','−1'],1,2)+m(176,'memory: y',2000,['?',s>=4?'6.25':'?','?'],1,4);
    if(s===2)b+=line(rx-2,107,lw+3,72+5*rh+12,B,{w:2.4});if(s===4)b+=line(lw+3,72+6*rh+12,rx-2,211,B,{w:2.4});
    return CUW.svg(W,72+7*rh+4,b,PL[s]+' '+PN[s])}
  const ap=RD.anim({card:'cm-fig-p',ctl:'cm-ctl-p',n:5,draw:i=>{elp.innerHTML=sceneP(RD.width(elp),i)},ms:5200,label:'PTX line',list:'cm-sx-p'});RD.onResize(()=>ap.redraw());

  fig('cm-map',W=>{const n=W<430,L=[['1','mul.wide.s32','× 4 bytes'],['2','add.s64','+ start of x'],['3','ld.global.b32','read'],['4','mul.f32','multiply'],['5','st.global.b32','write']],R=[['IMAD.WIDE','× 4 and + start'],['LDG.E','read'],['FMUL','multiply'],['STG.E','write']],w=W*.40,x2=W-w-1,rh=50;let b=T(1,14,'PTX',{fs:13,w:700})+T(x2,14,'machine code',{fs:13,w:700});
    const yr=j=>j?22+(j+1)*rh:22+rh/2,ln=[0,0,1,2,3];L.forEach((l,i)=>{const y=22+i*rh,c=i<2?A:i===2||i===4?B:G;b+=rect(1,y,w,rh-8,mix(c,14),c)+code(9,y+18,l[1],n?11.5:13,{w:700})+T(9,y+34,l[2],{fs:12,fill:M})+line(w+4,y+21,x2-4,yr(ln[i])+21,c,{w:2})});
    R.forEach((l,j)=>{const y=yr(j),c=j===0?A:j===2?G:B;b+=rect(x2,y,w,rh-8,mix(c,14),c)+code(x2+8,y+18,l[0],n?11.5:13,{w:700})+T(x2+8,y+34,l[1],{fs:12,fill:M})});
    return CUW.svg(W,22+5*rh,b,'mul.wide and add become one IMAD.WIDE; ld becomes LDG, mul.f32 becomes FMUL, st becomes STG')});

  fig('cm-dbl',W=>{let b=T(0,14,'kernel one, 0.99f',{fs:13,w:700})+rect(1,22,96,30,mix(G,35),G)+code(49,41,'FFMA',13.5,{a:'middle',w:700})+T(0,78,'kernel two, 0.99',{fs:13,w:700});const w=(W-34)/3;['to 64 bits','DFMA','to 32 bits'].forEach((t,i)=>{const x=1+i*(w+16);b+=rect(x,86,w,30,mix(B,35),B)+(i===1?code(x+w/2,105,t,13.5,{a:'middle',w:700}):T(x+w/2,105,t,{a:'middle',fs:12.5,w:700}))+(i<2?right(x+w+1,x+w+15,101,M):'')});
    b+=T(0,146,'units of one SM',{fs:13,w:700});const c=(W-2)/32;for(let i=0;i<128;i++)b+=rect(1+(i%32)*c+.5,154+Math.floor(i/32)*13,c-1.4,11,mix(G,50),'none',{rx:1.5});b+=T(0,222,'128 for float32: 4 warps in one tick',{fs:12.5});for(let i=0;i<2;i++)b+=rect(1+i*c+.5,232,c-1.4,11,B,'none',{rx:1.5});b+=T(0,260,'2 for 64 bits: 1 warp in 32 / 2 = 16 ticks',{fs:12.5});
    return CUW.svg(W,266,b,'Kernel one: one FFMA per step. Kernel two: three instructions per step. An SM has 128 units for float32 and 2 for 64 bits')});

  // aliasing in one place: plain against promise
  const PA=[['LDG','read a',1,'1',null],['FADD','a + a',1,'2',null],['STG','write 2',2,'2',null],['LDG','read a again',2,'2',null],['FADD','2 + 2',2,'4',null],['STG','write 4',4,'4',null]],PR=[['LDG','read a',1,'1'],['FFMA','1 × 2 + 1',1,'3'],['STG','write 3',3,'3']],ela=$('cm-dr-a');
  function sceneA(W,s){const g=14,w=(W-g)/2,rh=33;let b='';[[PA,'plain',0],[PR,'promise',w+g]].forEach(([L,n,x])=>{const kk=Math.min(s,L.length),mem=kk?L[kk-1][2]:1,reg=kk?L[kk-1][3]:'';b+=T(x+1,14,n,{fs:14,w:700});b+=rect(x+1,22,w-2,30,mix(B,kk&&L[kk-1][0]==='STG'&&s<=L.length?45:16),B)+T(x+10,42,'memory',{fs:12.5})+T(x+w-12,42,String(mem),{a:'end',fs:15,w:700});b+=rect(x+1,57,w-2,30,mix(A,16),A,{d:!kk})+T(x+10,77,'register',{fs:12.5})+T(x+w-12,77,reg,{a:'end',fs:15,w:700});
      L.forEach((l,i)=>{const y=98+i*rh,on=i<s,now=i===s-1;b+=rect(x+1,y,w-2,rh-5,now?mix(M,22):on?mix(M,7):'none',on?M:LN,{d:!on,c:now?'rd-new':'',sw:now?1.8:1})+code(x+8,y+18.5,l[0],12.5,{w:700,fill:on?I:M})+T(x+w-9,y+18.5,l[1],{a:'end',fs:W<400?11.5:12.5,fill:on?I:M})});if(kk===L.length)b+=T(x+8,98+L.length*rh+16,'leaves '+mem+(n==='plain'?': right':': wrong'),{fs:13,w:700,fill:n==='plain'?G:'var(--bad)'})});
    const N=['One place, holding 1. Two lists of instructions','Both read 1 into a register','Both calculate; only the left one follows the text','Left writes 2. Right writes 3, and is done','Left reads again, and sees its own 2','2 + 2 = 4','4 is what the text orders. The promise was broken'];
    return CUW.svg(W,98+6*rh+54,b+note(W,98+6*rh+25,N[s]),N[s])}
  const aa=RD.anim({card:'cm-fig-a',ctl:'cm-ctl-a',n:7,draw:i=>{ela.innerHTML=sceneA(RD.width(ela),i)},ms:4200,label:'Instruction'});RD.onResize(()=>aa.redraw());

  // which one does the driver take? NVIDIA's rules (CUDA Programming Guide 13.5, section 1.3)
  const PG=[['-arch=sm_120: code for card 12.0, PTX from 12.0',[[12,0]],[12,0]],['nothing said: code for card 7.5, PTX from 7.5',[[7,5]],[7,5]],['only machine code for card 9.0',[[9,0]],null],['only PTX for cards from 12.0',[],[12,0]],['code for cards 8.6 and 12.0, PTX from 12.0',[[8,6],[12,0]],[12,0]]],CD=[['RTX 5090 (card 12.0)',[12,0]],['H100 (card 9.0)',[9,0]],['A100 (card 8.0)',[8,0]],['RTX 4090 (card 8.9)',[8,9]],['a later card, say card 13.0',[13,0]]],DR=[['up to 9.1 (driver 590, this computer)',0],['up to 9.2 (driver 595)',1]],v2=c=>c[0]+'.'+c[1],le=(a,b)=>a[0]<b[0]||(a[0]===b[0]&&a[1]<=b[1]);
  window.CMW_TAKE=(p,c,d)=>{const card=CD[c][1],m=PG[p][1].filter(x=>x[0]===card[0]&&x[1]<=card[1])[0];if(m)return {k:'code',m};const x=PG[p][2];if(!x||!le(x,card))return {k:'none'};return DR[d][1]?{k:'ptx',m:x}:{k:'old',m:x}};
  [['cm-w-p',PG],['cm-w-c',CD],['cm-w-d',DR]].forEach(([id,L])=>{$(id).innerHTML=L.map((l,i)=>'<option value="'+i+'">'+l[0]+'</option>').join('')});
  function which(){const p=+$('cm-w-p').value,c=+$('cm-w-c').value,d=+$('cm-w-d').value,r=CMW_TAKE(p,c,d),el=$('cm-which-fig'),W=RD.width(el),card=v2(CD[c][1]);
    const Q=[['1. Machine code that fits card '+card+'?',r.k==='code'?'yes, for '+v2(r.m):'no',r.k==='code'],['2. PTX for card '+card+' or older?',r.k==='code'?'not asked':r.k==='none'?'no':'yes, for '+v2(r.m),r.k==='ptx'||r.k==='old'],['    Can the driver read its language?',r.k==='ptx'?'yes':r.k==='old'?'no':'not asked',r.k==='ptx']];let b='';
    Q.forEach((q,i)=>{const y=i*36+1,na=q[1]==='not asked',col=na?M:q[2]?(i===1&&r.k==='old'?G:G):'var(--bad)';b+=rect(1,y,W-2,31,na?'none':mix(col,14),na?LN:col,{d:na})+T(10,y+20.5,q[0].trim(),{fs:W<380?12:13,fill:na?M:I})+T(W-11,y+20.5,q[1],{a:'end',fs:13,w:700,fill:na?M:I})});
    el.innerHTML=CUW.svg(W,110,b,Q.map(q=>q[0]+' '+q[1]).join('; '));
    const ran=c===0&&d===0&&p<4,ok=r.k==='code'||r.k==='ptx';
    $('cm-w-say').innerHTML='<p class="say'+(ok?'':' bad')+'">'+({code:'The machine code for card '+(r.m?v2(r.m):'')+' runs at once. The PTX is not needed.',ptx:'The driver translates the PTX at the first start, stores the result, and that runs.',none:'Neither fits: "no kernel image is available for execution on the device".',old:'The PTX is written in language 9.2, and this driver knows only 9.1: "the provided PTX was compiled with an unsupported toolchain."'})[r.k]+(ran?' <b>We ran this one.</b>':' (By the rules; not run here.)')+'</p>'}
  ['cm-w-p','cm-w-c','cm-w-d'].forEach(id=>$(id).addEventListener('change',which));stat.push(which);

  fig('cm-when',W=>{const x=W*.56,rows=[['machine code inside','nvcc: all of it','run'],['PTX inside','nvcc: first half',W<430?'driver: 2nd half':'driver: second half, then run'],['text inside','(nothing)',W<430?'NVRTC: all of it':'NVRTC: all of it, then run']];let b=T(x-10,14,'before',{a:'end',fs:12.5,w:700})+T(x+10,14,'while it runs',{fs:12.5,w:700}),y=24;rows.forEach(([t,l,r],i)=>{const n=i;b+=T(1,y+14,t,{fs:13,w:700});const lw=[x-10,(x-10)*.6,0][i],rw=[ (W-x)*.22,(W-x)*.72,W-x-10][i];if(lw)b+=rect(1,y+22,lw,28,mix(A,30),A)+T(9,y+40.5,l,{fs:12,w:600});b+=rect(x+8,y+22,rw,28,mix(i?B:G,30),i?B:G);b+=T(x+8,y+66,r,{fs:12,w:600});y+=80});
    b+=line(x,20,x,y-4,I,{d:1});return CUW.svg(W,y,b,'Machine code inside: compiled before. PTX inside: the driver does the second half. Text inside: NVRTC does everything while the program runs')});

  fig('cm-fl',W=>{const st=1.1920929e-7,b0=1.66666639,X=v=>18+(W-36)*(v-b0)/(4.2*st),f=k=>1.66666663+(k-2)*st;let b=line(6,92,W-6,92,I,{w:1.5});for(let k=0;k<=4;k++){const x=X(b0+(k+.1)*st);b+=line(x,84,x,100,I,{w:1.5})+T(x,117,f(k).toFixed(8).slice(W<430?-3:-4),{a:'middle',fs:11.5,fill:M})}
    const xe=X(b0+(2+.1+(1.6666666666667-1.6666666269302)/st)*st),x2=X(b0+2.1*st),x3=X(b0+3.1*st);b+=line(xe,70,xe,92,A,{w:2.5})+T(xe+2,62,'5/3 exactly',{a:'middle',fs:12.5,w:700,fill:A});b+='<circle cx="'+r1(x2)+'" cy="92" r="6" fill="'+G+'"/><circle cx="'+r1(x3)+'" cy="92" r="6" fill="'+B+'"/>'+T(x2,142,'as always',{a:'middle',fs:12.5,w:700,fill:G})+T(x3,142,W<430?'fast':'-use_fast_math',{a:'middle',fs:12.5,w:700,fill:B})+T(6,20,W<430?'All begin with 1.66666; then the digits below':'All numbers begin with 1.6666; below the ticks: the digits that follow',{fs:12,fill:M});
    return CUW.svg(W,150,b,'Neighbouring float32 numbers around 5/3. The usual division gives 1.66666663, the nearest; -use_fast_math gives 1.66666675, the next one')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
