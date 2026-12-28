// ---- Launch calculator: NVIDIA's rules of cuda_occupancy.h (CUDA 13.2). Checked by lesson9/check_calc.mjs against launches on the card and against the header itself ----
window.RBCALC=(function(){
  const CARDS=[{name:'RTX 5090',cc:120,warps:48,slots:24,sm:100,block:99,sms:170},{name:'A100',cc:80,warps:64,slots:32,sm:164,block:163,sms:108},{name:'H100',cc:90,warps:64,slots:32,sm:228,block:227,sms:132},{name:'B200',cc:100,warps:64,slots:32,sm:228,block:227,sms:148}];
  const up=(x,m)=>Math.ceil(x/m)*m;
  function fit(c,regs,smem,threads){const wb=Math.ceil(threads/32),rw=up(regs*32,256),lim={'places for threads':Math.floor(c.warps/wb),registers:0,'shared memory':0,'thread blocks':c.slots};
    if(!(rw*up(wb,4)>65536||regs>256))lim.registers=Math.floor(Math.floor(16384/rw)*4/wb);
    if(smem<=c.block*1024)lim['shared memory']=Math.floor(c.sm*1024/up(smem+1024,128));
    let n=1e9,why='';for(const k in lim)if(lim[k]<n){n=lim[k];why=k}
    if(threads>1024)n=0;return {n,why,lim,wb,warps:n*wb,occ:n*wb/c.warps}}
  return {CARDS,fit,up};
})();
(function(){
  const $=id=>document.getElementById(id),C=RBCALC,T=CUW.text,num=v=>Math.round(v).toLocaleString('en-US'),D=RBD,A='var(--c1)',B='var(--bad)',M='var(--mute)',LN='var(--line)',K='var(--c3)',mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',r1=x=>Math.round(x*10)/10;
  if(!$('ca-gpu'))return;
  const rect=(x,y,w,h,f,s,x2)=>'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="3" fill="'+f+'" stroke="'+s+'"'+(x2||'')+'/>';
  const KER=D.kernels;   // [name, registers, shared bytes, threads in each, threads in all]
  $('ca-gpu').innerHTML=C.CARDS.map((c,i)=>'<option value="'+i+'">'+c.name+'</option>').join('');$('ca-ker').innerHTML=KER.map((k,i)=>'<option value="'+i+'">'+k[0]+'</option>').join('')+'<option value="own">your own</option>';
  const F=['ca-reg','ca-sh','ca-thr','ca-n'],val=id=>Math.max(+$(id).min,Math.min(+$(id).max,Math.floor(+$(id).value)||0));
  const load=()=>{const k=KER[$('ca-ker').value];if(k)F.forEach((f,i)=>$(f).value=k[i+1])};
  function render(){const c=C.CARDS[+$('ca-gpu').value],[regs,sh,thr,all]=F.map(val),f=C.fit(c,regs,sh,thr),blocks=Math.ceil(all/thr),us=blocks/(thr===1024?D.rate1k:D.rate)/1000,mine=c.cc===120&&(thr<=768||thr===1024);
    const box=(k,v)=>'<div><div class="k">'+k+'</div><div class="v">'+v+'</div></div>';
    $('ca-big').innerHTML=box('thread blocks on an SM',f.n||'none')+box('occupancy',Math.round(100*f.occ)+' %')+box('thread blocks to start',num(blocks))+(mine?box('the start takes',(us<10?us.toFixed(2):num(us))+' µs'):'');
    const W=RD.width($('ca-lim')),one={'places for threads':[c.warps*32,f.wb*32],registers:[65536,C.up(regs*32,256)*f.wb],'shared memory':[c.sm*1024,C.up(sh+1024,128)],'thread blocks':[c.slots,1]};let y=0,q='';
    for(const k in one){const [a,o]=one[k],n=f.lim[k],hit=k===f.why,w=W-4;q+=T(2,y+14,k+(k==='shared memory'?', bytes':''),{fs:13,w:700})+T(W-2,y+14,n+(n===1?' fits':' fit'),{fs:13,a:'end',w:hit?700:0,fill:hit?B:M})+rect(2,y+21,w,20,mix(M,7),LN);const bw=o/a*w;if(n>40)q+=rect(2.6,y+22,n*bw-1.2,18,mix(M,14),M,' stroke-dasharray="3 3"');for(let i=0;i<(n>40?Math.min(n,f.n):n);i++)q+=rect(2+i*bw+.6,y+22,bw-1.2,18,mix(i<f.n?K:M,i<f.n?50:14),i<f.n?K:M,i<f.n?'':' stroke-dasharray="3 3"');q+=T(2,y+57,'an SM has '+num(a)+', one thread block takes '+num(o),{fs:12,fill:M});y+=72}
    $('ca-lim').innerHTML=CUW.svg(W,y,q,Object.keys(f.lim).map(k=>k+': '+f.lim[k]).join('; '));
    const s=[];let bad=false;if(!f.n){s.push('This launch is refused: one thread block does not fit on an SM ('+f.why+').');bad=true}else{
      const per=Math.min(f.n,blocks/c.sms),w=per*f.wb;s.push('What runs out first: '+f.why+'.');
      if(thr%32){s.push(thr+' threads take '+f.wb+' warps, the room of '+f.wb*32+'. Use a multiple of 32.');bad=true}
      if(blocks<c.sms){s.push('Only '+num(blocks)+' thread blocks for '+c.sms+' SMs: some SMs get no work.');bad=true}else if(w<13){s.push('About '+(w<10?r1(w):num(w))+' warps on each SM. The squares of lesson 9 needed at least 13 by hand, in practice about 16 (24 to 48 with short thread blocks), on an RTX 5090.');bad=true}else if(w<16)s.push('About '+num(w)+' warps on each SM. For the squares of lesson 9 the time still fell up to about 16 (24 to 48 with short thread blocks), on an RTX 5090.');else if(w<48)s.push('About '+num(w)+' warps on each SM. On an RTX 5090 that was enough for the squares of lesson 9 when thread blocks stay long. With short ones, one thread for each number, they needed 24 to 48.');else s.push('About '+num(w)+' warps on each SM. That was enough for the squares of lesson 9 on an RTX 5090.');if(f.n===1&&blocks>c.sms)s.push('Only one thread block fits on an SM, so nobody works while the next one starts.');
      if(mine&&us>1)s.push('Compare the '+(us<10?us.toFixed(1):num(us))+' µs for the start with the time that the work needs. The start should be clearly shorter.')}
    $('ca-say').textContent=s.join(' ');$('ca-say').classList.toggle('bad',bad);
    const H=150,l=30,P=[...Array(32).keys()].map(i=>{const t=(i+1)*32;return [t,C.fit(c,regs,sh,t)]}),bw=(W-l-4)/32,Y=v=>8+(1-v/c.warps)*(H-36);q='';for(const v of [0,c.warps/2,c.warps])q+='<line x1="'+l+'" x2="'+(W-4)+'" y1="'+r1(Y(v))+'" y2="'+r1(Y(v))+'" stroke="'+LN+'"/>'+T(l-5,Y(v)+4,String(v),{a:'end',fs:12,fill:M});
    P.forEach(([t,g],i)=>{const on=t===C.up(thr,32);q+=rect(l+i*bw+1,Y(g.warps),bw-2,Y(0)-Y(g.warps),mix(on?K:A,on?80:35),on?K:A)});[32,256,512,768,1024].forEach(t=>q+=T(l+(t/32-.5)*bw,H-10,num(t),{a:t===1024?'end':'middle',fs:12,fill:M}));$('ca-sweep').innerHTML=CUW.svg(W,H,q,'Warps on an SM for each size of the thread block');
    let best=[0,0];for(let i=31;i>=0;i--)if(P[i][1].warps>best[0])best=[P[i][1].warps,P[i][0]];$('ca-cap').textContent='Your size is marked. The largest size that gives the most warps is '+num(best[1])+'. That is also what NVIDIA’s function for a suggested size looks for. It knows nothing about speed.'}
  $('ca-ker').addEventListener('change',()=>{load();render()});$('ca-gpu').addEventListener('change',render);F.forEach(f=>$(f).addEventListener('input',()=>{$('ca-ker').value='own';render()}));
  load();(window.TAB_RENDER=window.TAB_RENDER||{})['t-calc']=[render];addEventListener('resize',()=>{if(!$('t-calc').hidden)render()});render();
})();
