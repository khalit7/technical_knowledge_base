// The figures of lesson 16, 2D: the course's shared drawings (OSW) and 40_js_kp_data.js (KPD, recorded runs and the world's small disk).
(function(){
  if(!window.OSW||!window.RD||!window.KPD)return;const $=id=>document.getElementById(id),T=OSW.text,D=KPD,P='var(--c1)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',N='var(--c2)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('kp-strip').innerHTML=OSW.strip({lesson:16});$('kp-place').textContent=OSW.place(16);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.2});
  const para=(x,y,s,w,o)=>{const Q=OSW.wrap(s,w,(o||{}).fs||12.5);return {b:Q.map((q,i)=>T(x,y+i*17,q,Object.assign({fs:12.5},o))).join(''),h:Q.length*17}};
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})},mid=(x,y,s,o)=>T(x,y,s,Object.assign({a:'middle'},o));
  const head=(W,s)=>{const q=para(12,21,s,W-24,{fs:13.5,w:600});return {b:rect(1,1,W-2,q.h+12,mix(K,14),K)+q.b,h:q.h+24}};
  const foot=(W,y,s,c)=>{const q=para(12,y+20,s,W-24,{fs:13.5,w:700});return {b:rect(1,y,W-2,q.h+12,mix(c,16),c)+q.b,h:q.h+16}};

  // ---- the puzzle: four runs
  fig('kp-hero',W=>{let b='',y=1;const w=(W-46)/2,h=50;D.puzzle.forEach(([old,s,f])=>{const o=old==='yes',c=f==='old, whole'?P:f==='new, whole'?G:R,t=f==='no file'?['no file','']:f==='0 bytes'?['ckpt','0 bytes']:['ckpt',f];
      b+=T(1,y+13,'saved, power cut '+s+' s later',{fs:13,w:600});y+=20;b+=rect(1,y,w,h,o?mix(P,18):'none',o?P:L,{d:!o})+mid(1+w/2,y+21,o?'ckpt':'no file',{fs:13.5,w:700,fill:o?I:M})+(o?mid(1+w/2,y+39,'old, whole',{fill:M}):'')+arr(w+7,y+h/2,w+39,y+h/2,M,2);
      b+=rect(W-w-1,y,w,h,f==='no file'?'none':mix(c,18),c,{d:f==='no file',sw:1.8})+mid(W-w/2-1,y+(t[1]?21:30),t[0],{fs:13.5,w:700})+(t[1]?mid(W-w/2-1,y+39,t[1],{w:600}):'');y+=h+15});
    return svg(W,y-8,b,D.puzzle.map(q=>(q[0]==='yes'?'old checkpoint':'no file')+', cut after '+q[1]+' s: '+q[2]).join('; '))});

  // ---- 1: three places, three crashes
  const SA=[[1,0],[1,0,2,'killed here'],[2,0],[2,0,1,'power cut'],[3,0],[3,0,1,'power cut']];
  const dA=i=>{const el=$('kp-dr-a'),s=SA[i],b=k=>s[0]>k?[{t:'1,000 bytes',kind:'new'}]:[];const o={width:RD.width(el),shelves:[{name:"the program's buffer",say:"memory of the program",blocks:s[0]===1?b(0):[]},{name:'the page cache',say:'memory of the kernel',blocks:b(1)},{name:'the disk',say:'keeps its bytes without power',blocks:b(2)}],moves:[s[0]>1?'f.flush()':'',s[0]>2?'os.fsync()':'']};
    if(s[2])o.cut=s[2];el.innerHTML=OSW.fileway(o).replace('>power cut<','>'+(s[3]||'power cut')+'<')};
  const aA=RD.anim({card:'kp-fig-a',ctl:'kp-ctl-a',n:6,ms:4200,label:'Picture',list:'kp-sx-a',draw:dA});

  // ---- 2: the cost
  fig('kp-cost',W=>{let b='',y=1;const bar=(t,v,mx,s,c)=>{b+=T(1,y+13,t,{});y+=19;b+=rect(1,y,Math.max(3,(W-90)*v/mx),24,mix(c,50),c,{rx:3})+T(Math.max(3,(W-90)*v/mx)+9,y+17,s,{fs:13,w:700});y+=36};
    b+=T(1,y+13,'10 MB',{fs:14,w:700});y+=20;bar('write returns after',D.big[0],D.big[1],D.big[0].toFixed(3)+' s',P);bar('write and fsync return after',D.big[1],D.big[1],D.big[1].toFixed(2)+' s',N);
    y+=8;b+=T(1,y+13,'a log of 100 lines',{fs:14,w:700});y+=20;bar('fsync after each line',D.log[0],D.log[0],D.log[0]+' orders',N);bar('one fsync at the end',D.log[1],D.log[0],D.log[1]+' orders',G);
    return svg(W,y-8,b,'10 MB: write '+D.big[0]+' s, with fsync '+D.big[1]+' s. 100 lines: '+D.log[0]+' orders with fsync after each line, '+D.log[1]+' with one fsync')});

  // ---- 3: in place, every possible disk. A disk: which of the changes on their way have arrived (bit 0: cut to 0 bytes, bits 1 to 3: the blocks)
  const disks=n=>{const o=[];for(let m=0;m<(1<<n);m++){const cut=m&1,c=[1,2,3].map(k=>m>>k&1?'new':'');let last=0;c.forEach((v,k)=>{if(v)last=k+1});const f=c.map((v,k)=>v||(!cut?'old':k<last?'zero':''));o.push({f:f,k:f.every(v=>v==='old')?'old':f.every(v=>v==='new')?'new':'broken'})}return o};
  const count=q=>{const c={old:0,broken:0,new:0};q.forEach(d=>c[d.k]++);return c};window.KP_PLACE=[0,1,2,3,4].map(n=>count(disks(n)));
  const SB=['Before: nothing is on its way','open: "cut to 0 bytes" is on its way','Block 1 is on its way too','Block 2 is on its way too','Block 3 is on its way too','fsync has returned: nothing is on its way'];
  const dB=i=>{const el=$('kp-dr-b'),W=RD.width(el),h=head(W,SB[i]),q=i===5?[{f:['new','new','new'],k:'new'}]:disks(i),c=count(q),n=W<430?3:4,g=8,w=(W-2-g*(n-1))/n;let b=h.b,y=h.h+6;b+=T(1,y+12,q.length+(q.length===1?' possible disk':' possible disks'),{fs:13.5,w:700});y+=22;
    q.forEach((d,j)=>{const x=1+(j%n)*(w+g),Y=y+Math.floor(j/n)*50,C=d.k==='old'?P:d.k==='new'?G:R,cw=(w-12)/3;b+=rect(x,Y,w,42,mix(C,10),C,{rx:5,sw:1.7});d.f.forEach((v,k)=>{b+=rect(x+6+k*cw,Y+6,cw-2,13,v==='old'?mix(P,55):v==='new'?mix(G,55):'none',v==='old'?P:v==='new'?G:M,{rx:2,sw:1,d:!v||v==='zero'});if(v==='zero')b+=mid(x+5+k*cw+cw/2,Y+16.5,'00',{fs:11,fill:M})});b+=mid(x+w/2,Y+35,d.k==='broken'&&!d.f.some(v=>v)?'0 bytes':d.k,{w:600})});
    y+=Math.ceil(q.length/n)*50+2;const f=foot(W,y,[c.old?c.old+' old':'',c.broken?c.broken+' broken':'',c.new?c.new+' new':''].filter(Boolean).join(', '),c.broken?R:G);b+=f.b;y+=f.h;
    b+=T(1,y+12,'three cells = three blocks; dashed: not there',{fill:M});y+=18;if(q.some(d=>d.f.includes('zero'))){b+=T(1,y+12,'00: a hole, which reads as zeros (lesson 15)',{fill:M});y+=18}el.innerHTML=svg(W,y+2,b,SB[i]+': '+c.old+' old, '+c.broken+' broken, '+c.new+' new')};
  const aB=RD.anim({card:'kp-fig-b',ctl:'kp-ctl-b',n:6,ms:4600,label:'Step of the save',list:'kp-sx-b',draw:dB});

  // ---- 4: beside, then rename. mem / dsk: lines of the folder; q: state of the new content ('', 'way', 'kept')
  const SC=[{t:'Before the save',mem:[['ckpt',7]],dsk:[['ckpt',7]],q:'',v:'ckpt: the old one'},{t:'open ckpt.tmp: a new name, a new inode',mem:[['ckpt',7],['ckpt.tmp',8]],dsk:[['ckpt',7]],q:'empty',v:'ckpt: the old one'},{t:'write: three blocks, only in memory so far',mem:[['ckpt',7],['ckpt.tmp',8]],dsk:[['ckpt',7]],q:'way',v:'ckpt: the old one'},{t:'fsync the file: inode 8 is kept',mem:[['ckpt',7],['ckpt.tmp',8]],dsk:[['ckpt',7]],q:'kept',v:'ckpt: the old one'},
    {t:'rename: the line in the folder changes',mem:[['ckpt',8]],dsk:[['ckpt','7 or 8']],q:'kept',v:'ckpt: the old or the new one, both whole'},{t:'fsync the folder: the line is kept',mem:[['ckpt',8]],dsk:[['ckpt',8]],q:'kept',v:'ckpt: the new one'}];
  const dC=i=>{const el=$('kp-dr-c'),W=RD.width(el),s=SC[i],h=head(W,s.t),w=(W-14)/2;let b=h.b,y=h.h+4;b+=T(1,y+13,'folder in memory',{fs:13,w:700})+T(w+13,y+13,'folder on the disk',{fs:13,w:700});y+=20;
    const box=(x,a,c,hot)=>{let o=rect(x,y,w,62,mix(c,10),c,{sw:hot?2.6:1.2});a.forEach(([n,v],k)=>{o+=T(x+9,y+24+k*24,n,{fs:13,w:700})+T(x+w-9,y+24+k*24,'→ '+v,{a:'end',fs:13,w:700,fill:String(v).includes('or')?R:I})});return o};
    b+=box(1,s.mem,K,i===1||i===4)+box(w+13,s.dsk,G,i===5);y+=78;
    const ino=(t,bl,c,st)=>{b+=T(1,y+13,t,{fs:13,w:700});y+=19;const cw=(W-2)/3;bl.forEach((v,k)=>{const no=st===''||st==='empty';b+=rect(1+k*cw,y,cw-6,30,no?'none':mix(c,st==='way'?16:40),no?L:c,{rx:4,d:st!=='kept',sw:1.6,c:st==='way'&&c===G?'rd-new':''})+mid(1+k*cw+(cw-6)/2,y+20,no?'':'block '+v,{w:600})});y+=43};
    ino(i===5?'inode 7: no name leads to it, its blocks are free again':'inode 7: the old checkpoint, kept',[4,9,5],P,i===5?'way':'kept');ino(s.q===''?'inode 8: free':s.q==='empty'?'inode 8: 0 bytes':s.q==='way'?'inode 8: the new one, only written':'inode 8: the new one, kept',[11,3,14],G,s.q);
    const f=foot(W,y,'If the power goes now, '+s.v,G);b+=f.b;y+=f.h;el.innerHTML=svg(W,y+2,b,s.t+'. If the power goes now, '+s.v)};
  const aC=RD.anim({card:'kp-fig-c',ctl:'kp-ctl-c',n:6,ms:5000,label:'Step of the save',list:'kp-sx-c',draw:dC});

  // ---- 5: one fsync missing
  fig('kp-left-fig',W=>{let b='',y=1;const nw=W*.36,x2=W*.5,w=W-x2-1,cw=(w-10)/3;const pan=(t,to,bl,c,v)=>{const q=para(1,y+14,t,W-4,{fs:13.5,w:700});b+=q.b;y+=q.h+8;b+=rect(1,y,nw,42,mix(K,16),K)+mid(1+nw/2,y+26,'ckpt → '+to,{fs:13.5,w:700})+arr(nw+6,y+21,x2-5,y+21,I,2)+rect(x2,y,w,42,mix(c,10),c,{sw:1.8});bl.forEach((k,i)=>{b+=rect(x2+6+i*cw,y+8,cw-3,26,k?mix(c,45):'none',k?c:R,{rx:3,d:!k,sw:1.4})+(k?mid(x2+4+i*cw+cw/2,y+25.5,k,{w:600}):'')});y+=48;const f=foot(W,y,v,c);b+=f.b;y+=f.h+14};
    pan('without fsync of the file',8,[0,3,0],R,'broken: 7 of 8 possible disks look like this or similar');pan('without fsync of the folder',7,[4,9,5],P,'whole, but the old one');
    return svg(W,y-10,b,'Without fsync of the file the name ckpt leads to inode 8, whose blocks may be missing: broken. Without fsync of the folder ckpt still leads to inode 7: whole, but old')});

  // ---- 6: the journal. n: notes written, e: end mark, r: real places changed
  const SD=[[0,0,0,'Before: nothing noted, nothing changed','nothing to do. The old state.'],[3,0,0,'Three notes are in the journal','no end mark: it throws the notes away. The old state.'],[3,1,0,'The end mark is written: now it counts','end mark found: it makes all three changes. The new state.'],[3,1,1,'The first real place is changed','end mark found: it makes all three changes again. The new state.'],[0,0,3,'All three places are changed','nothing to do. The new state.']];
  const dD=i=>{const el=$('kp-dr-d'),W=RD.width(el),[n,e,r,t,v]=SD[i],h=head(W,t),lab=[['folder','ckpt.tmp → 8'],['inode 8','20 bytes'],['free list','11, 3, 14 taken']];let b=h.b,y=h.h+4;b+=T(1,y+13,'the journal',{fs:13,w:700});y+=20;const w4=(W-2)/4,w3=(W-2)/3;
    lab.concat([['END','valid']]).forEach((l,k)=>{const on=k<3?k<n:e,c=k<3?K:G,x=1+k*w4;b+=rect(x,y,w4-6,50,on?mix(c,24):'none',on?c:L,{d:!on,sw:on?1.7:1.1,c:on&&(k<3?i===1:i===2)?'rd-new':''})+(on?mid(x+(w4-6)/2,y+20,l[0],{w:700})+mid(x+(w4-6)/2,y+38,W<380?(k===0?'tmp → 8':k===2?'3 taken':l[1]):l[1],{fs:11}):'')});y+=64;
    b+=T(1,y+13,'the real places on the disk',{fs:13,w:700});y+=20;const old=['no such line','not used','has 11, 3, 14'];lab.forEach((l,k)=>{const on=k<r,x=1+k*w3;b+=rect(x,y,w3-6,58,on?mix(G,22):mix(P,12),on?G:P,{sw:on?1.8:1.2,c:on&&(i===3&&k===0||i===4&&k>0)?'rd-new':''})+mid(x+(w3-6)/2,y+22,l[0],{fs:13,w:700})+mid(x+(w3-6)/2,y+42,on?l[1]:old[k],{fs:11.5,fill:on?I:M})});y+=72;
    const f=foot(W,y,'Power cut now. The restarted kernel: '+v,i>1?G:P);b+=f.b;y+=f.h;el.innerHTML=svg(W,y+2,b,t+'. Power cut now: '+v)};
  const aD=RD.anim({card:'kp-fig-d',ctl:'kp-ctl-d',n:5,ms:5200,label:'Step',list:'kp-sx-d',draw:dD});

  // ---- 7: the page after a failed fsync
  fig('kp-fail-fig',W=>{const w=(W-12)/2;let b=T(1,13,'page cache',{fs:13,w:700})+T(w+12,13,'disk',{fs:13,w:700}),y=24;[['written, not yet sent','new!','dirty',0],['fsync 1: error 5','new!','marked clean',1],['fsync 2: no error','new!','clean',1],['the kernel forgot its copy','nothing','read from the disk again',2]].forEach(([t,v,s,k])=>{b+=T(1,y+13,t,{w:600});y+=20;b+=rect(1,y,w,44,k===2?'none':mix(k?R:K,18),k===2?L:k?R:K,{d:k===2})+mid(1+w/2,y+19,v,{fs:14,w:700,fill:k===2?M:I})+mid(1+w/2,y+36,s,{fs:12,fill:M})+rect(w+11,y,w,44,mix(P,16),P)+mid(w+11+w/2,y+27,'old!',{fs:14,w:700});y+=56});
    return svg(W,y-6,b,'The page cache holds new!, dirty, then marked clean after the first failed fsync, still clean after the second, then nothing; the disk holds old! all the time')});

  // ---- 8: three ways to save
  fig('kp-back',W=>{let b='',y=1;const B=D.back,x0=1,n=10,w=(W-2)/n;const tr=(from,to,stop)=>{for(let k=0;k<n;k++){const out=k>=from&&k<to;if(out&&stop){if(k===from)b+=rect(x0+k*w,y,w*(to-from)-3,24,'none',R,{d:1,rx:3})+mid(x0+k*w+w*(to-from)/2,y+16.5,'waits',{w:600,fill:R});continue}b+=rect(x0+k*w,y,w-3,24,mix(P,k===from-1?48:22),P,{rx:3})+(k===from-1?mid(x0+k*w+w/2-1.5,y+16.5,'100',{w:700}):'')}y+=30};
    [['the training waits','wait',R,'file: all from step 100',G],['second thread, no copy','no copy',N,'file: steps 100 and 101 mixed',R],['second thread, from a copy','copy',N,'file: all from step 100',G]].forEach(([t,k,c,s,v],i)=>{b+=T(1,y+13,t,{fs:13.5,w:700})+T(W-1,y+13,'longest step '+B[k][0].toFixed(3)+' s',{a:'end',fill:M});y+=20;tr(3,8,i===0);
      if(i===2)b+=rect(x0+3*w-3,y,w*.9,24,mix(K,40),K,{rx:3})+mid(x0+3*w-3+w*.45,y+16.5,W<400?'':'copy',{w:600});const xs=x0+(i===2?3.95:3)*w;b+=rect(xs,y,(i===2?4.05:5)*w-3,24,mix(v,24),v,{rx:3})+mid(xs+(i===2?4.05:5)*w/2,y+16.5,'writes, fsync',{w:600});y+=40;b+=T(1,y,s,{w:600,fill:v});y+=20});
    return svg(W,y-8,b,'Waiting: the training stands still, the file is all from step 100. Second thread without a copy: the training goes on, the file mixes steps 100 and 101. From a copy: the training goes on, the file is all from step 100')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();[aA,aB,aC,aD].forEach(a=>a.redraw())});
})();
