// The figures of lesson 19, 2D: the course's shared drawings (OSW) and 40_js_vg_data.js (VGD, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.VGD)return;const $=id=>document.getElementById(id),T=OSW.text,D=VGD,P='var(--c1)',K='var(--c4)',V='var(--c5)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('vg-strip').innerHTML=OSW.strip({lesson:19});$('vg-place').textContent=OSW.place(19);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const cross=(x,y,s)=>line(x-s,y-s,x+s,y+s,R,3.4)+line(x-s,y+s,x+s,y-s,R,3.4);
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};if(el)stat.push(d);return d};
  const box=(x,y,w,h,c,a,b,o)=>{o=o||{};return rect(x,y,w,h,mix(c,o.lit?34:14),c,{sw:o.lit?2.4:1.3,d:o.d})+T(x+w/2,y+(b?h/2-3:h/2+5),a,{a:'middle',w:700,fs:o.fs||13})+(b?T(x+w/2,y+h/2+14,b,{a:'middle',fs:12,fill:M}):'')};

  // ---- hero: one kernel or two
  fig('vg-hero',W=>{const w=W/2-7,x2=W-w-1,n=W<420;let b=T(w/2,16,'container',{a:'middle',w:700,fs:14})+T(x2+w/2,16,'virtual machine',{a:'middle',w:700,fs:14});
    b+=rect(1,26,w,60,mix(K,5),K,{d:1,sw:1.6})+box(9,35,w-18,42,P,'programs','')+rect(x2,26,w,176,mix(V,6),V,{sw:2})+box(x2+8,35,w-16,42,P,'programs','')+arr(x2+w/2,79,x2+w/2,100,K);
    b+=rect(x2+8,103,w-16,46,mix(R,12),R,{sw:1.8})+T(x2+16,122,'its own kernel',{w:700,fs:13})+T(x2+16,140,'Linux '+D.kg,{fs:12.5})+cross(x2+w-26,126,9)+box(x2+8,157,w-16,36,M,n?'pretend hardware':'pretend hardware','',{fs:12.5,d:1});
    b+=arr(w/2,88,w/2,218,K)+T(w/2,150,'system calls',{a:'middle',halo:true,w:600})+arr(x2+w/2,204,x2+w/2,218,K);
    b+=rect(1,221,W-2,50,mix(K,22),K,{sw:1.8})+T(W/2,242,'the kernel of the PC, Linux '+D.kp,{a:'middle',w:700,fs:n?13:14})+T(W/2,260,'goes on working',{a:'middle',fs:12.5})+box(1,279,W-2,32,M,'CPUs, memory, disk','');
    return svg(W,315,b,'Left: the programs of a container send their system calls to the kernel of the PC. Right: the programs of a virtual machine ask its own kernel, which has crashed; below it pretend hardware, then the kernel of the PC, which goes on working')});

  // ---- a virtual machine from outside
  fig('vg-outside',W=>{const w=(W-18)/4,q=W-2*w-14;let b=box(1,2,w,150,M,'browser','',{fs:W<400?12:13})+box(w+7,2,w,150,M,'python3','',{fs:W<400?12:13});const x=2*w+13;
    b+=rect(x,2,q,150,mix(V,6),V,{sw:2})+T(x+10,21,'process QEMU',{w:700,fs:13})+rect(x+8,30,q-16,74,mix(G,8),G,{d:1})+T(x+16,49,'its memory:',{fs:12,fill:M})+T(x+16,67,'guest\'s kernel',{w:600,fs:12.5})+T(x+16,85,'and programs',{w:600,fs:12.5});
    b+=rect(x+8,112,q-16,32,mix('var(--c5)',34),V,{sw:1.6})+T(x+q/2,133,'thread CPU 0',{a:'middle',w:700,fs:12.5});
    [w/2,w*1.5+7,x+q/2].forEach(z=>b+=arr(z,154,z,178,K,2));
    b+=rect(1,181,W-2,62,mix(K,20),K,{sw:1.8})+T(12,203,'kernel of the host',{w:700,fs:13})+T(12,224,'its scheduler gives turns to threads',{fs:12.5})+(W>=330?rect(W-68,196,56,32,mix(K,40),K,{sw:1.8})+T(W-40,217,'KVM',{a:'middle',w:700,fs:13}):'')+box(1,251,W-2,32,M,'real CPUs, real memory','');
    return svg(W,287,b,'The kernel of the host with KVM sees three processes: a browser, python3 and QEMU. In the memory of QEMU lie the kernel and the programs of the guest; its thread CPU 0 is the CPU of the guest')});

  // ---- stepper A: who has the CPU
  const dA=i=>{const el=$('vg-dr-a'),W=RD.width(el),w=W/2-8,x2=W-w-1,yy=[28,58,150,190,232,316],Q=[['h','RUN'],['g','counts to 100,000'],['x','sends "H"','VM exit 1'],['h','prints H, RUN'],['x','"i", then "\\n"','VM exits 2, 3'],['x','halts','VM exit 4']];let b=T(w/2,16,'the guest',{a:'middle',w:700,fs:13.5})+T(x2+w/2,16,'our program (host)',{a:'middle',w:700,fs:13.5});
    b+=line(w/2,24,w/2,376,L,1.2,1)+line(x2+w/2,24,x2+w/2,376,L,1.2,1);
    const g=(y,h,t,on)=>rect(1,y,w,h,mix(G,on?40:16),G,{sw:on?2.4:1.2})+T(w/2,y+h/2+5,t,{a:'middle',w:600,fs:12.5}),h=(y,q,t,on)=>rect(x2,y,w,q,mix(K,on?40:16),K,{sw:on?2.4:1.2})+T(x2+w/2,y+q/2+5,t,{a:'middle',w:600,fs:12.5}),go=y=>arr(x2+w/2,y,w/2+8,y+12,G,2),ex=(y,t,on)=>arr(w/2+8,y,x2+w/2-8,y+12,R,on?3.4:2);
    b+=h(28,28,'RUN',i===0)+arr(x2-1,44,w+4,62,G,2);
    if(i>=1)b+=g(58,78,'counts to 100,000',i===1);
    if(i>=2)b+=g(140,28,'sends "H"',i===2)+arr(w+3,154,x2-2,176,R,i===2?3.4:2);
    if(i===2)b+=T(x2+w/2,164,'VM exit 1',{a:'middle',w:700,fs:13,fill:R});
    if(i>=3)b+=h(172,28,'prints H, RUN',i===3)+arr(x2-1,190,w+4,212,G,2);
    if(i>=4)b+=g(206,28,'sends "i"',i===4)+arr(w+3,220,x2-2,232,R,2)+h(228,28,'prints i, RUN',i===4)+arr(x2-1,246,w+4,262,G,2)+g(256,28,'sends "\\n"',i===4)+arr(w+3,270,x2-2,284,R,2)+h(280,28,'prints it, RUN',i===4)+arr(x2-1,298,w+4,320,G,2);
    if(i>=5)b+=g(312,28,'halts',true)+arr(w+3,326,x2-2,340,R,3.4)+h(334,42,'reads 100,000',true);
    b+=T(2,398,['0 VM exits: the host starts the guest','0 VM exits: nobody watches','1 VM exit','1 VM exit; the guest goes on','3 VM exits','4 VM exits, and the end'][i],{w:700,fs:13.5});
    el.innerHTML=svg(W,406,b,['Our program says RUN','The guest counts, no VM exit','The guest sends H: VM exit 1','We print H and say RUN again','Two more characters, VM exits 2 and 3','The guest halts: VM exit 4'][i])};
  const aA=RD.anim({card:'vg-fig-a',ctl:'vg-ctl-a',n:6,draw:dA,ms:4000,label:'Step of the run',list:'vg-sx-a'});

  // ---- VM exits for each piece of work
  fig('vg-counts',W=>{const B=D.bars,mx=Math.max(...B.map(q=>q[1])),lw=Math.min(118,W*.33),bw=W-lw-78;let b='';B.forEach(([n,v],i)=>{const y=6+i*42,s=v<.001?'almost 0':v<.05?v.toFixed(4):v.toFixed(1),q=Math.max(2,v/mx*bw);b+=T(2,y+20,n,{fs:13,w:600})+rect(lw,y,q,30,mix(v>.5?R:G,40),v>.5?R:G,{rx:3})+T(lw+q+7,y+20,s,{w:700,fs:13})});return svg(W,216,b,B.map(q=>q[0]+': '+q[1].toFixed(4)+' VM exits').join('; '))});

  // ---- stepper B: two tables
  const GT=[[0,5],[1,6],[2,4]],HT=[[4,7],[5,9],[6,2]];
  const dB=i=>{const el=$('vg-dr-b'),W=RD.width(el),cw=(W-55)/3,x=[1,cw+27,2*cw+53],rh=30,y0=66;let b='';const s=W<420?12:13;
    ['trainer\'s table','host\'s table','real memory'].forEach((t,j)=>b+=T(x[j]+cw/2,16,t,{a:'middle',w:700,fs:s}));['page: frame','guest: real','frames'].forEach((t,j)=>b+=T(x[j]+cw/2,33,t,{a:'middle',fs:12,fill:M}));
    b+=rect(x[0]-0,40,cw*2+26,8,'none','none');
    GT.forEach(([p,f],j)=>{const on=p===1&&i>=1&&i<3,y=y0+j*(rh+4);b+=rect(x[0],y,cw,rh,mix(P,on?44:12),P,{sw:on?2.6:1.1})+T(x[0]+cw/2,y+20,p+'  →  '+f,{a:'middle',w:700,fs:14})});
    HT.forEach(([g,f],j)=>{const on=g===6&&i===2,y=y0+j*(rh+4);b+=rect(x[1],y,cw,rh,mix(K,on?44:12),K,{sw:on?2.6:1.1})+T(x[1]+cw/2,y+20,g+'  →  '+f,{a:'middle',w:700,fs:14})});
    for(let f=0;f<10;f++){const y=44+f*24,m=HT.find(q=>q[1]===f),on=f===2&&i>=2;b+=rect(x[2],y,cw,21,on?'var(--hl)':m?mix(P,14):'none',on?I:m?P:M,{sw:on?2.6:1,d:!m,rx:3})+T(x[2]+7,y+15.5,f,{w:700,fs:12.5})+(m?T(x[2]+cw-6,y+15.5,W<420?'g. '+m[0]:'guest '+m[0],{a:'end',fs:12}):'')}
    if(i===1||i===2)b+=arr(x[0]+cw+2,y0+rh+4+15,x[1]-2,y0+(i>=1?2:0)*(rh+4)+15,I,2.6);
    if(i===2)b+=arr(x[1]+cw+2,y0+2*(rh+4)+15,x[2]-2,44+2*24+11,I,2.6);
    if(i===3)b+=rect(x[0],188,cw*2+26,44,mix(G,24),G,{sw:2.2})+T(x[0]+cw+13,206,'TLB remembers',{a:'middle',fs:12})+T(x[0]+cw+13,224,'page 1 → real frame 2',{a:'middle',w:700,fs:13})+arr(x[1]+cw+2,206,x[2]-2,104,G,2.6);
    b+=T(2,310,['134 = page 1, place 34','for the guest: 6 x 100 + 34 = 634','really: 2 x 100 + 34 = 234','next time: no table is read'][i],{w:700,fs:15});
    el.innerHTML=svg(W,318,b,['Address 134 is page 1, place 34','The trainer\'s table: page 1 is guest frame 6, byte 634 for the guest','The host\'s table: guest frame 6 is real frame 2, byte 234','The TLB keeps page 1, real frame 2'][i])};
  const aB=RD.anim({card:'vg-fig-b',ctl:'vg-ctl-b',n:4,draw:dB,ms:4400,label:'Step of the look-up',list:'vg-sx-b'});

  fig('vg-walk',W=>{const lw=W<420?58:70,cw=Math.min(46,(W-lw-6-(W<420?60:90))/5),g=5;let b='',n=0;for(let r=0;r<5;r++){const y=4+r*36;b+=T(2,y+20,r<4?'level '+(r+1):'your byte',{fs:12.5,w:600});for(let c=0;c<5;c++){const x=lw+c*cw+(c===4?8:0),last=r===4&&c===4;if(!last)n++;b+=rect(x,y,cw-g,29,mix(c<4?K:G,last?8:26),c<4?K:G,{rx:4,d:last})+(last?'':T(x+(cw-g)/2,y+19.5,n,{a:'middle',w:700,fs:12.5}))}b+=T(W-2,y+20,r<4?(W<420?'table':'guest\'s table'):'read it',{a:'end',fs:12,fill:M})}
    return svg(W,186,b,'Four rows of four reads in the host\'s tree and one read of a guest\'s table, then a last row of four reads: 24')});

  // ---- stepper C: one virtio read
  const dC=i=>{const el=$('vg-dr-c'),W=RD.width(el),h1=132;let b='';b+=rect(1,2,W-2,h1,mix(G,7),G,{sw:1.6})+T(11,21,'the guest',{w:700,fs:13.5})+rect(1,188,W-2,96,mix(K,8),K,{sw:1.6})+T(11,276,'the host',{w:700,fs:13.5});
    const w=W/2-18,x2=W-w-11;b+=rect(11,32,w,90,C,i===0?I:M,{sw:i===0?2.6:1.2})+T(19,50,'shared list',{w:700,fs:12.5});if(i>=0)b+=rect(17,58,w-12,26,i===4?mix(G,30):'var(--hl)',i===4?G:I,{rx:4})+T(11+w/2,75.5,i===4?'request: done':'request: read',{a:'middle',w:600,fs:12.5});b+=T(19,108,'more fit in here',{fs:12,fill:M});
    b+=rect(x2,32,w,90,C,i===3?I:M,{sw:i===3?2.6:1.2})+T(x2+8,50,'place for the data',{w:700,fs:W<400?11.5:12.5});if(i>=3)b+=rect(x2+6,58,w-12,54,mix(P,34),P,{rx:4})+T(x2+w/2,90,'4,096 bytes',{a:'middle',w:600,fs:12.5});
    b+=box(11,198,w,56,V,'QEMU','reads the list',{lit:i===1||i===3})+box(x2,198,w,56,M,'file','is the disk',{lit:i===3});
    if(i===1)b+=arr(11+w/2,136,11+w/2,195,R,3.6)+T(11+w/2+10,166,'rings: VM exit',{w:700,fs:13,fill:R,halo:true});
    if(i===2)b+=T(W/2,158,'the guest sleeps: VM exit',{a:'middle',w:700,fs:13,fill:R,halo:true})+T(W/2,176,'its CPU is free for others',{a:'middle',fs:12.5});
    if(i===3)b+=arr(x2+w/2,195,x2+w/2,116,P,3.6)+T(x2+w/2-10,166,'data, no copy by the guest',{a:'end',w:600,fs:12,halo:true});
    if(i===4)b+=arr(11+w/2,195,11+w/2,136,G,3.6)+T(11+w/2+10,166,'interrupt: wake up',{w:700,fs:13,fill:G,halo:true});
    b+=T(2,306,'VM exits so far: '+[0,1,2,2,2][i],{w:700,fs:14});el.innerHTML=svg(W,314,b,['The guest writes the request into the shared list','It rings: the first VM exit','It sleeps: the second VM exit','QEMU puts the data into the guest\'s memory','Done, and an interrupt wakes the guest'][i])};
  const aC=RD.anim({card:'vg-fig-c',ctl:'vg-ctl-c',n:5,draw:dC,ms:4200,label:'Step of the read',list:'vg-sx-c'});

  fig('vg-disks',W=>{const q=Math.min(24,(W-4)/14);let b='',y=0;[['pretend disk',D.ide,R],['virtio disk',D.virtio,G]].forEach(([t,n,c])=>{b+=T(2,y+16,t+': '+n,{w:700,fs:13});y+=24;for(let k=0;k<n;k++)b+=rect(2+(k%14)*q,y+Math.floor(k/14)*q,q-4,q-4,mix(c,40),c,{rx:3});y+=Math.ceil(n/14)*q+8});return svg(W,y,b,'Pretend disk '+D.ide+' VM exits for a read, virtio disk '+D.virtio)});

  // ---- the IOMMU
  fig('vg-iommu',W=>{const w=W/2-10,x2=W-w-1,fr=[[2,'guest 6',P],[6,'somebody else',M],[8,'somebody else',M]];let b=box(W/2-70,2,140,40,V,'GPU, lent','',{fs:14});
    const col=(x,t,c)=>T(x+w/2,64,t,{a:'middle',w:700,fs:13,fill:c});b+=col(1,'without IOMMU',R)+col(x2,'with IOMMU',G);
    b+=T(1+w/2,86,'"write to 634"',{a:'middle',fs:12.5})+arr(1+w/2,94,1+w/2,196,R,3)+T(x2+w/2,86,'"write to 634"',{a:'middle',fs:12.5})+arr(x2+w/2,94,x2+w/2,112,I,3);
    b+=rect(x2,115,w,56,mix(K,20),K,{sw:2})+T(x2+w/2,134,'6 → 2',{a:'middle',w:700,fs:14})+T(x2+w/2,158,'8 → no entry',{a:'middle',fs:12.5})+arr(x2+w/2,173,x2+w/2,196,G,3);
    b+=rect(1,200,w,54,mix(R,14),R,{sw:2})+T(1+w/2,221,'real frame 6',{a:'middle',w:700,fs:13})+T(1+w/2,241,'somebody else\'s',{a:'middle',fs:12.5})+rect(x2,200,w,54,mix(P,20),P,{sw:2})+T(x2+w/2,221,'real frame 2',{a:'middle',w:700,fs:13})+T(x2+w/2,241,'byte 234, right',{a:'middle',fs:12.5});
    b+=T(x2,280,'"write to 834":',{fs:12.5})+T(x2,298,'refused',{w:700,fs:13.5,fill:G})+T(1,280,'"write to 834":',{fs:12.5})+T(1,298,'real frame 8, too',{w:700,fs:13.5,fill:R});
    return svg(W,304,b,'Without an IOMMU the write to 634 lands in real frame 6, which belongs to somebody else. With it, guest frame 6 is looked up as real frame 2, byte 234; a write to 834 is refused')});

  // ---- stolen time
  fig('vg-steal',W=>{const S=D.steal,mx=Math.max(...S.map(q=>q[2]+q[3])),k=(W-4)/mx;let b='';S.forEach(([n,t,u,s],i)=>{const y=i*66;b+=T(2,y+16,i?n+', beside '+(n==='A'?'B':'A'):'A alone',{w:700,fs:13})+rect(2,y+24,u*k,28,mix(G,36),G,{rx:3})+T(2+u*k/2,y+43,u.toFixed(1)+' s',{a:'middle',w:700,fs:13});if(s*k>30)b+=rect(2+u*k,y+24,s*k,28,mix(R,30),R,{rx:3,d:1})+T(2+u*k+s*k/2,y+43,s.toFixed(1)+' s stolen',{a:'middle',w:700,fs:13})});return svg(W,196,b,S.map((q,i)=>(i?q[0]+' beside the other':'A alone')+': computed '+q[2]+' s, stolen '+q[3]+' s').join('; '))});

  // ---- walls
  fig('vg-walls',W=>{const w=W/2-8,x2=W-w-1;let b=T(1+w/2,16,'container',{a:'middle',w:700,fs:14})+T(x2+w/2,16,W<400?'small machine':'small virtual machine',{a:'middle',w:700,fs:14});
    [1,x2].forEach(x=>{b+=box(x,26,w,40,R,'strange program','',{fs:12.5})+arr(x+w/2,68,x+w/2,92,R,2.6)});
    b+=T(1+w/2,110,'system calls',{a:'middle',fs:12.5,fill:M})+arr(1+w/2,116,1+w/2,218,R,2.6)+box(x2,95,w,44,G,'its own kernel','may be lost',{fs:12.5})+arr(x2+w/2,141,x2+w/2,162,R,2.6)+box(x2,165,w,44,V,'KVM, few devices','second wall',{fs:12.5})+arr(x2+w/2,211,x2+w/2,218,R,2);
    b+=rect(1,221,W-2,44,mix(K,22),K,{sw:1.8})+T(W/2,248,'your kernel, your files, your other jobs',{a:'middle',w:700,fs:W<400?12.5:13.5});return svg(W,269,b,'In a container the strange program speaks to your kernel directly. In a small virtual machine it speaks to its own kernel; behind it stand KVM and a few devices, and only then your kernel')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw();aC.redraw()});
})();
