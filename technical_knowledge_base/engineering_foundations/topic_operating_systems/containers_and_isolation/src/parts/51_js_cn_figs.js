// The figures of lesson 17, 2D: the course's shared drawings (OSW) and 40_js_cn_data.js (CND, recorded).
(function(){
  if(!window.OSW||!window.RD||!window.CND)return;const $=id=>document.getElementById(id),T=OSW.text,D=CND,P='var(--c1)',W0='var(--c5)',W1='var(--c6)',K='var(--c4)',G='var(--good)',M='var(--mute)',L='var(--line)',R='var(--bad)',C='var(--card)',I='var(--ink)',r1=x=>Math.round(x*10)/10;
  $('cn-strip').innerHTML=OSW.strip({lesson:17});$('cn-place').textContent=OSW.place(17);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const arr=(x1,y1,x2,y2,c,w)=>OSW.arrow(x1,y1,x2,y2,{c:c,w:w||2.4});
  const cross=(x,y,s)=>line(x-s,y-s,x+s,y+s,R,3.4)+line(x-s,y+s,x+s,y-s,R,3.4);
  const svg=(W,H,b,l)=>OSW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id),d=()=>{el.innerHTML=f(RD.width(el))};if(el)stat.push(d);return d};
  const box=(x,y,w,h,c,a,b,o)=>{o=o||{};return rect(x,y,w,h,mix(c,o.lit?34:14),c,{sw:o.lit?2.4:1.3,d:o.d})+T(x+w/2,y+(b?h/2-3:h/2+5),a,{a:'middle',w:700,fs:o.fs||13})+(b?T(x+w/2,y+h/2+14,b,{a:'middle',fs:12,fill:M}):'')};
  const N=['trainer','worker 0','worker 1'],NC=[P,W0,W1];

  // ---- hero: two lists, one process each line
  fig('cn-hero',W=>{const w=Math.min(190,W*.42),x2=W-w-1,Y=[78,122,166];let b=T(2,16,'the PC\'s list',{w:700,fs:14})+T(2,34,D.pc+' processes',{fill:M})+T(x2,16,W<380?'the container\'s':'the container\'s list',{w:700,fs:14})+T(x2,34,'3 processes',{fill:M});
    b+=rect(1,44,w,216,C,L)+rect(x2,44,w,164,mix(K,8),K,{sw:1.8,d:1})+T(12,64,'...',{fill:M});
    N.forEach((n,i)=>{b+=rect(7,Y[i],w-12,34,mix(NC[i],18),NC[i])+T(15,Y[i]+22,D.out[i],{w:700,fs:14})+rect(x2+6,Y[i],w-12,34,mix(NC[i],18),NC[i])+T(x2+15,Y[i]+22,D.inn[i],{w:700,fs:17})+T(x2+38,Y[i]+22,n,{fs:13})+line(w-4,Y[i]+17,x2+5,Y[i]+17,NC[i],2.6)});
    b+=T(12,222,'...',{fill:M})+T(12,244,(D.pc-3)+' others',{fill:M})+T(x2,226,'sees nothing',{fill:M})+T(x2,242,'of the others',{fill:M});
    return svg(W,264,b,N.map((n,i)=>n+': '+D.out[i]+' in the list of the PC, '+D.inn[i]+' in the list of the container').join('; '))});

  // ---- one kernel
  fig('cn-kernel',W=>{const cw=W*.56,x0=W-cw-1,ow=x0-12;let b=T(1,16,'other programs',{fill:M})+T(x0,16,'the container',{w:700,fs:13});
    b+=box(1,26,ow,52,M,'browser','')+box(1,86,ow,52,M,'editor','')+rect(x0,26,cw,112,mix(K,6),K,{d:1,sw:2});
    const q=(cw-24)/3;N.forEach((n,i)=>{b+=box(x0+6+i*(q+6),42,q,80,NC[i],W<400&&i?'w. '+(i-1):n,'',{fs:12})+arr(x0+6+i*(q+6)+q/2,140,x0+6+i*(q+6)+q/2,186,K)});
    b+=arr(ow/2,140,ow/2,186,K)+T(W/2,168,'system calls',{a:'middle',halo:true,w:600})+rect(1,189,W-2,56,mix(K,22),K,{sw:1.8})+T(W/2,212,'the kernel, Linux 6.8',{a:'middle',w:700,fs:14})+T(W/2,232,'there is only one',{a:'middle',fs:13})+box(1,254,W-2,34,M,'CPUs, memory, disk','');
    return svg(W,292,b,'Browser, editor and the three processes of the container all send their system calls to the one kernel, which stands above CPUs, memory and disk')});

  // ---- stepper A: who asks which list
  const dA=i=>{const el=$('cn-dr-a'),W=RD.width(el),w=W/2-9,x2=W-w-1,y0=74,lh=36;let b='';const left=i!==2,q=[null,'trainer: who am I?','pgrep on the PC','signal to 8','signal to '+D.out[0]][i],hit=i===3?2:i===4?-1:0;
    b+=T(1,16,'container\'s list',{w:700,fs:13})+T(x2,16,'the PC\'s list',{w:700,fs:13});
    if(q)b+=rect(left?1:x2,24,w,28,'var(--hl)',I)+T((left?1:x2)+w/2,43,q,{a:'middle',w:700,fs:W<360?12:13})+arr((left?1:x2)+w/2,53,(left?1:x2)+w/2,y0-2,I,2.6);
    b+=rect(1,y0,w,4*lh+8,mix(K,7),K,{d:1,sw:i&&left?2.6:1.3})+rect(x2,y0,w,4*lh+8,C,i===2?I:L,{sw:i===2?2.6:1.2});
    N.forEach((n,j)=>{const y=y0+6+j*lh,on=hit===j;[[1,D.inn[j],left],[x2,D.out[j],!left||i===0]].forEach(([x,v,me])=>{b+=rect(x+6,y,w-12,lh-6,mix(NC[j],on&&(me||!i)?44:12),NC[j],{sw:on&&(me||!i)?2.4:1})+T(x+14,y+20,v,{w:700,fs:14})+(W>390||x===1?T(x+w-14,y+20,n,{a:'end'}):'')})});
    b+=T(x2+14,y0+3*lh+24,'... '+(D.pc-3)+' others',{fill:M});
    if(i===4)b+=cross(20,y0+3*lh+20,6)+T(34,y0+3*lh+24,W<380?'no '+D.out[0]:'no line '+D.out[0],{w:700,fill:R});
    const ey=y0+4*lh+46;if(i===4)b+=rect(1,ey,W-2,56,C,R,{d:1,sw:2})+T(W/2,ey+24,'No such process',{a:'middle',w:700,fs:14,fill:R})+T(W/2,ey+43,'not "forbidden": simply not there',{a:'middle'});
    else{const x=left?w/2:x2+w/2;if(i===0)b+=arr(w/2,y0+4*lh+9,w/2,ey-3,K)+arr(x2+w/2,y0+4*lh+9,x2+w/2,ey-3,K);else b+=arr(x,y0+4*lh+9,x,ey-3,K,3);b+=rect(1,ey,W-2,56,mix(NC[hit],22),NC[hit],{sw:1.8})+T(W/2,ey+24,'entry of '+(hit===2?'worker 1':'the trainer'),{a:'middle',w:700,fs:14})+T(W/2,ey+43,'numbers '+D.out[hit]+' and '+D.inn[hit],{a:'middle'})}
    el.innerHTML=svg(W,ey+60,b,['One entry, reached from both lists','The trainer asks: the container\'s list says 1','pgrep on the PC: '+D.out[0],'Signal to 8 inside: worker 1, outside '+D.out[2],'Signal to '+D.out[0]+' inside: no such line, No such process'][i])};
  const aA=RD.anim({card:'cn-fig-a',ctl:'cn-ctl-a',n:5,draw:dA,ms:4200,label:'Step of the question',list:'cn-sx-a'});

  // ---- ports
  fig('cn-ports',W=>{const w=W/2-8;let b='';[0,1].forEach(i=>{const x=i?W-w-1:1,c=i?W1:W0,m=x+w/2;b+=rect(x,2,w,150,mix(c,7),c,{d:1,sw:1.8})+T(x+10,22,'container '+(i?'B':'A'),{w:700,fs:13})+box(x+10,32,w-20,42,c,'server','')+T(m,94,'waits at',{a:'middle',fill:M})+rect(m-42,102,84,30,C,c,{sw:2})+T(m,122,'8000',{a:'middle',w:700,fs:15})+arr(m,218,m,136,K,3)+T(m+8,186,'-p ...'+(9000+i)+':8000',{halo:true,a:W<420?'middle':'start'})+rect(m-42,221,84,30,C,I,{sw:1.6})+T(m,241,9000+i,{a:'middle',w:700,fs:15})});
    b+=rect(1,204,W-2,84,'none',M)+T(W/2,276,'network of the PC',{a:'middle',w:600,fs:13});return svg(W,292,b,'Container A and container B each have a server at port 8000. Port 9000 of the PC leads to A, port 9001 to B')});

  // ---- stepper B: by hand, recorded
  const S=D.steps.slice(0,6),CALL=['nothing yet','os.unshare(...)','os.fork()','sethostname("by-hand")','chroot, chdir','mount proc'];
  const dB=i=>{const el=$('cn-dr-b'),W=RD.width(el),s=S[i],p=S[Math.max(0,i-1)],files=x=>x[4]==='image'?'the folder image':'the machine\'s';let b=rect(1,2,W-2,36,mix(K,18),K)+T(W/2,25,CALL[i],{a:'middle',w:700,fs:14});
    const rows=[['process number',s[1],p[1]],['processes in /proc',s[2],p[2]],['host name',s[3],p[3]],['files at /',files(s),files(p)]];
    rows.forEach(([n,v,o],j)=>{const y=52+j*46,ch=i>0&&v!==o&&!(i===2&&j===1);b+=rect(1,y,W-2,40,ch?'var(--hl)':C,ch?I:L,{sw:ch?2.2:1})+T(12,y+25,n,{fill:M,fs:13})+T(W-(ch?52:12),y+26,v,{a:'end',w:700,fs:15})+(ch?T(W-12,y+25,'new',{a:'end',w:700}):'')});
    const f=['one process, one set of lists','new lists wait for the first child','first in the new list; /proc is the old one','the machine is still called guest','/proc of the image is an empty folder','ready: exec python3 /job.py'][i];
    b+=T(2,256,f,{w:600,fs:13});el.innerHTML=svg(W,264,b,CALL[i]+': process number '+s[1]+', processes in /proc '+s[2]+', host name '+s[3]+', files of '+files(s))};
  const aB=RD.anim({card:'cn-fig-b',ctl:'cn-ctl-b',n:6,draw:dB,ms:4600,label:'Line of the program',list:'cn-sx-b'});

  // ---- stepper C: the overlay
  const dC=i=>{const el=$('cn-dr-c'),W=RD.width(el),lab=W<440?70:104,F=['notes.txt','readme.txt','train.py'],cw=(W-lab-4)/3,RH=[8,92,158,224],nm=['all','change','torch','debian'],sub=['what is seen','writable','only read','only read'];let b='';
    const v2=i===2||i===3,gone=i===3,top={0:gone?null:2,1:3,2:v2?1:3},X=j=>lab+j*cw;
    if(i===4)nm[1]='change B',sub[1]='container B';
    nm.forEach((n,r)=>{b+=rect(1,RH[r],W-2,r?56:58,r===0?mix(K,12):r===1?mix(W1,10):'var(--soft)',r===0?K:r===1?W1:L,{sw:r<2?1.8:1})+T(9,RH[r]+25,n,{w:700,fs:13})+T(9,RH[r]+42,sub[r],{fill:M,fs:W<440?11:12})});
    const file=(r,j,s,o)=>{o=o||{};const y=RH[r]+9,x=X(j)+3;return rect(x,y,cw-7,38,o.hid?'none':o.lit?'var(--hl)':C,o.lit?I:o.bad?R:M,{d:o.hid||o.bad,sw:o.lit?2.4:1.2,rx:4})+T(x+(cw-7)/2,y+16,F[j],{a:'middle',fs:W<440?11:12.5,w:600,fill:o.hid?M:I})+T(x+(cw-7)/2,y+31,s,{a:'middle',fs:W<440?11:12,fill:o.bad?R:M,w:o.bad?700:400})};
    b+=file(2,0,gone?'hidden':'PyTorch',{hid:gone})+file(3,1,'Debian')+file(3,2,v2?W<440?'1 l., hidden':'1 line, hidden':'1 line',{hid:v2,lit:i===1});
    if(v2)b+=file(1,2,'2 lines',{lit:i===2});if(gone)b+=file(1,0,'white-out',{bad:1});
    [0,1,2].forEach(j=>{const t=top[j];if(t===null){b+=T(X(j)+cw/2,RH[0]+33,'not there',{a:'middle',fill:M});return}const lit=i===1&&j===2||i===2&&j===2;b+=file(0,j,j===2?(v2?'2 lines':'1 line'):j?'Debian':'PyTorch',{lit})});
    const e=i===1||i===2?2:-1;[0,1,2].forEach(j=>{const t=top[j];if(t!==null)b+=line(X(j)+cw/2,RH[t]+8,X(j)+cw/2,RH[0]+50,j===e?I:M,j===e?3:1.2,j!==e)});
    if(i===2)b+=arr(X(2)+cw-9,RH[3]+8,X(2)+cw-9,RH[1]+50,R,3)+T(X(2)+cw-16,RH[2]+33,'copy up',{a:'end',w:700,fill:R,halo:true});
    b+=T(2,302,['Three files, from two layers','Found in debian, nothing copied','The whole file is copied, then changed','The file in torch is still there, but hidden','Same layers below, nothing copied'][i],{w:600,fs:13});
    el.innerHTML=svg(W,308,b,['all shows notes.txt from torch, readme.txt and train.py from debian','Reading train.py: found in debian, one line','Writing train.py: copied up into change with a second line; the old file is hidden','notes.txt deleted: a white-out in change hides the file in torch','Container B with its own empty folder sees notes.txt and the old train.py'][i])};
  const aC=RD.anim({card:'cn-fig-c',ctl:'cn-ctl-c',n:5,draw:dC,ms:4400,label:'Step of the overlay',list:'cn-sx-c'});

  // ---- two places to write
  fig('cn-vol',W=>{const w=W/2-8;let b='';b+=rect(1,2,W-2,158,mix(K,6),K,{d:1,sw:1.8})+T(12,22,'the container',{w:700,fs:13})+box(W/2-60,30,120,36,P,'your job','');
    b+=box(10,104,w-14,46,W1,'writable layer','/result.txt')+box(W-w+4,104,w-14,46,G,'/out','/out/result.txt')+arr(W/2-30,68,w/2,102,W1,3)+arr(W/2+30,68,W-w/2,102,G,3);
    b+=line(1,196,W-1,196,R,2.4,1)+T(W/2,186,'docker rm',{a:'middle',w:700,fill:R,halo:true});
    b+=rect(10,212,w-14,50,C,R,{d:1})+cross(28,237,7)+T(44,242,'gone',{w:700,fs:14,fill:R})+arr(W-w/2,152,W-w/2,209,G,3)+box(W-w+4,212,w-14,50,G,'folder of the PC','result.txt stays');
    return svg(W,266,b,'A result in the writable layer is gone after docker rm; one written to /out lies in a folder of the PC and stays')});

  // ---- live: the two orders of the Dockerfile
  (function(){let cur='good';$('cn-buildbox').innerHTML='<div class="seg" id="cn-bs" style="flex-wrap:wrap"><button data-m="good" class="on">libraries, then code</button><button data-m="bad">code with the libraries</button></div>';
    const d=fig('cn-buildfig',W=>{const S=D[cur];let b='',hit=false,y=2;S.forEach(([s,c],i)=>{const from=i===0,re=c||from;const first=!re&&!hit;if(first){hit=true;b+=T(2,y+15,'first change: from here on, again',{w:700,fill:R});y+=22}
        const pip=/pip/.test(s),t=/^RUN/.test(s)?'RUN pip install ...':s.replace(/"/g,'').replace('CMD [python3, train.py]','CMD python3 train.py'),col=re?G:R;b+=rect(1,y,W-2,34,mix(col,pip?32:12),col,{sw:pip?2.4:1.2})+T(11,y+22,t,{mono:1,fs:W<380?11.5:12.5,w:pip?700:500})+T(W-11,y+22,from?'there':re?'reused':'again',{a:'end',w:700,fill:col});y+=40});
      b+=T(2,y+18,cur==='good'?'The installation is reused.':'The installation runs again.',{w:700,fs:14,fill:cur==='good'?G:R});return svg(W,296,b,S.map(([s,c],i)=>s+': '+(i===0?'there':c?'reused':'again')).join('; '))});
    RD.seg($('cn-bs'),v=>{cur=v;$('cn-bs').querySelectorAll('button').forEach(q=>q.classList.toggle('on',q.dataset.m===v));d()})})();

  // ---- the chain
  fig('cn-chain',W=>{const Q=[['docker','your command',M,1],['dockerd','images, networks, volumes',W1],['containerd','layers, watches containers',W1],['shim','keeps output and exit code',W1],['runc','new lists, mounts, exec',K,1],['your process','python3 job.py',P]],w=Math.min(W-2,300),x=(W-w)/2;let b='';
    Q.forEach(([n,s,c,d],i)=>{const y=2+i*66;b+=box(x,y,w,46,c,n,s,{d})+(i<5?arr(W/2,y+48,W/2,y+64,K,2.2):'')});
    return svg(W,382,b,'docker, dockerd, containerd, shim, runc, your process, one after the other; docker and runc end after a moment')});

  // ---- hidden and shared
  fig('cn-notfig',W=>{const w=W/2-6;let b='';[['own list',K,['process numbers','files','network','host name']],['shared with all',R,['the kernel','32 CPUs','all the memory','user numbers']]].forEach(([t,c,a],i)=>{const x=i?W-w-1:1;b+=T(x+w/2,17,t,{a:'middle',w:700,fs:14});a.forEach((s,j)=>{b+=rect(x,28+j*44,w,37,mix(c,i?16:12),c,{d:!i,sw:1.4})+T(x+w/2,28+j*44+23,s,{a:'middle',w:600,fs:13})})});
    return svg(W,208,b,'Own list: process numbers, files, network, host name. Shared with all: the kernel, 32 CPUs, all the memory, user numbers')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();aA.redraw();aB.redraw();aC.redraw()});
})();
