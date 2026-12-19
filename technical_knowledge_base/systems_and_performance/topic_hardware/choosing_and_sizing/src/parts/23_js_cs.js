// ---- Lesson 13 (Reading tab): every figure and table, drawn from window.CSD (src/sizing.py) and the course world's world_draw.js (window.HWWD) ----
// The sizing widget repeats sizing.py's formulas (lesson 6's run and token costs, lesson 12's failure model); check/check_numbers.mjs compares them.
(function(){
  const C=window.CSD,$=id=>document.getElementById(id),HW=window.HWWD;
  if(!C){window.__jsErr&&window.__jsErr('page data missing');return}
  const esc=RD.esc,svg=RD.svg,T=RD.t;
  const f0=v=>Math.round(v).toLocaleString('en-US');
  const fx=(v,d)=>(+v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
  const sig=v=>{v=+v;const a=Math.abs(v);return a>=1000?f0(v):a>=100?fx(v,0):a>=10?fx(v,1):a>=1?fx(v,2):a>=0.01?fx(v,3):v.toPrecision(2)};
  const usd=v=>v>=1e6?'$'+fx(v/1e6,1)+'M':v>=100?'$'+f0(v):'$'+fx(v,2);
  const dur=d=>d>=2?fx(d,1)+' days':fx(d*24,1)+' h';
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>{try{f()}catch(e){}}));RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
  const A={};C.atlas.forEach(a=>A[a.id]=a);
  const WK={};C.work.forEach(w=>WK[w.id]=w);

  // ---- the hero: four rooflines and six kinds of work on the H100's roof
  const SHORT={dec1:'decode, batch 1',declong:'batch 8, 32k context',dec64:'decode, batch 64',dec512:'decode, batch 512',train:'training',pre:'prefill'};
  reg(()=>{const el=$('cs-hero');if(!el)return;const w=W(el),narrow=w<520;
    const roofs=[{name:'the bench, RTX 5090 (measured)',tflops:C.bench.bf16_meas,gbps:C.bench.dram_meas,c:'var(--c3)'},
      {name:'H100 SXM',tflops:A.h100.bf16,gbps:A.h100.bw*1000,c:'var(--c1)'},
      {name:'B200 (HGX B200)',tflops:A.b200.bf16,gbps:A.b200.bw*1000,c:'var(--c2)'},
      {name:'Rubin, per GPU (announced)',tflops:A.rubin.bf16,gbps:A.rubin.bw*1000,c:'var(--c4)',dash:true}];
    const order=['dec1','declong','dec64','dec512','train','pre'];
    const pts=order.map(k=>{const v=WK[k];return {ai:v.ai,tflops:Math.min(A.h100.bf16,v.ai*A.h100.bw),label:narrow&&(k==='declong'||k==='dec512')?'':SHORT[k],c:'var(--ink)',
      la:(k==='pre'||k==='train')?'end':'start',dy:k==='train'?-8:(k==='pre'?14:(k==='dec512'?14:4)),big:true}});
    HW.draw(el,'roofline',{width:w,roofs,points:pts,xRange:[0.5,30000],yRange:[1,6000],ridgeLabels:!narrow,label:'Rooflines of four chips with six kinds of work placed on the H100 roof'})});

  // ---- section 1: thirteen chips on one axis, and the table
  const AX={bf16:{k:'bf16',u:'TFLOP/s',cap:'Dense bf16 peak per chip, TFLOP/s (the bench row is its datasheet figure at 2,407 MHz; it measured 220.7 at a higher clock).',log:false},
    fp8:{k:'fp8',u:'TFLOP/s',cap:'Dense fp8 peak per chip, TFLOP/s. TPU v5p and Gaudi 3 list fp8 at their bf16 rate (no faster path); Rubin\'s fp8 is the 17.5 PF NVIDIA lists, more than four times its bf16 where the usual ratio is two.',log:false},
    mem:{k:'mem',u:'GB',cap:'Memory per chip, GB (HBM; the bench\'s is GDDR7 on the board).',log:false},
    bw:{k:'bw',u:'TB/s',cap:'Memory bandwidth per chip, TB/s (datasheet).',log:false},
    ridge:{k:'ridge',u:'FLOPs/B',cap:'Ridge point: dense bf16 peak divided by bandwidth, FLOPs per byte (derived). Left of it a step is memory-bound. The bench measured 131.',log:false},
    dom:{k:'dom',u:'chips',cap:'Scale-up domain: chips that share the fastest link without a NIC (log scale). The bench has none: PCIe only. TPU pods are tori of thousands.',log:true},
    tdp:{k:'tdp',u:'W',cap:'Maximum or typical board power per chip, W, as the vendor states it; TPU, Trainium2 and Rubin are not published.',log:false}};
  let axMode='bf16';
  reg(()=>{const el=$('cs-ax');if(!el)return;const ax=AX[axMode];
    const vals=C.atlas.map(a=>a[ax.k]).filter(v=>v!=null&&v>0),mx=Math.max(...vals);
    const frac=v=>ax.log?Math.log10(v+1)/Math.log10(mx+1):v/mx;
    el.innerHTML=C.atlas.map(a=>{const v=a[ax.k];const ok=v!=null&&v>0;
      const c=a.id==='rtx5090'?'var(--c3)':a.status!=='shipping'?'var(--c4)':/^(mi|gaudi)/.test(a.id)?'var(--c2)':/^(tpu|trn)/.test(a.id)?'var(--c6)':'var(--c1)';
      return '<div class="r'+(ok?'':' na')+'"><span class="nm" title="'+esc(a.name)+'">'+esc(a.name)+'</span><span class="tr">'+(ok?'<span class="fl" style="width:'+(100*frac(v)).toFixed(1)+'%;background:'+c+'"></span>':'')+'</span><span class="v">'+(ok?sig(v):'n/p')+'</span></div>'}).join('');
    $('cs-ax-cap').textContent=ax.cap+' Colours: NVIDIA blue, AMD and Intel orange, Google and AWS teal, announced purple, the bench green; n/p: not published in the sources read.'});
  const axSeg=$('cs-ax-mode');if(axSeg)RD.seg(axSeg,m=>{axMode=m;draws.forEach(f=>{try{f()}catch(e){}})});
  (function(){const t=$('cs-atlas-t');if(!t)return;
    const n=(v,d)=>v==null?'':fx(v,d==null?(v>=100?0:v>=10?1:2):d);
    let h='<tr><th>Chip</th><th class="n">bf16</th><th class="n">fp8</th><th class="n">fp4</th><th class="n">Memory GB</th><th class="n">TB/s</th><th class="n">Ridge</th><th>Scale-up domain, link GB/s</th><th class="n">Power W</th><th class="n">$ per hour</th></tr>';
    C.atlas.forEach(a=>{h+='<tr'+(a.id==='rtx5090'?' class="bench"':'')+'><td>'+esc(a.name)+(a.status!=='shipping'?' <span class="ann">'+esc(a.status)+'</span>':'')+'</td><td class="n">'+n(a.bf16,a.bf16%1?1:0)+'</td><td class="n">'+n(a.fp8,a.fp8%1?1:0)+'</td><td class="n">'+n(a.fp4,a.fp4%1?1:0)+'</td><td class="n">'+n(a.mem,0)+'</td><td class="n">'+n(a.bw,a.bw<10?2:1)+'</td><td class="n">'+n(a.ridge,0)+'</td><td>'+
      (a.dom>1?'<b>'+f0(a.dom)+'</b>: '+esc((a.domname||'').replace(/\s*\([^()]*\)\s*$/,''))+(a.link?'; '+f0(a.link):''):'none; PCIe '+(a.link?f0(a.link):''))+'</td><td class="n">'+(a.tdp?f0(a.tdp):'')+'</td><td class="n">'+(a.price?'$'+fx(a.price.usd,2)+' <span class="cs-note">'+esc(a.price.date)+'</span>':'')+'</td></tr>'});
    t.innerHTML=h})();

  // ---- section 2: the two floors per step, and the table
  reg(()=>{const el=$('cs-floors');if(!el)return;const w=W(el),narrow=w<520;
    const rows=C.work,lw=narrow?92:150,m={l:lw,r:narrow?44:60,t:8,b:30},rh=narrow?40:44,H=m.t+m.b+rows.length*rh,pw=w-m.l-m.r;
    const lo=0.01,hi=100000,sx=v=>m.l+pw*(Math.log10(Math.max(lo,v))-Math.log10(lo))/(Math.log10(hi)-Math.log10(lo));
    let b='';[0.01,0.1,1,10,100,1000,10000,100000].forEach(v=>{if(narrow&&[0.1,10,1000,100000].includes(v))return;b+='<line x1="'+sx(v).toFixed(1)+'" x2="'+sx(v).toFixed(1)+'" y1="'+m.t+'" y2="'+(H-m.b)+'" stroke="var(--line)"/>'+T(sx(v).toFixed(1),H-m.b+14,v>=1000?f0(v):String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})});
    b+=T(m.l+pw/2,H-4,'milliseconds per step on one H100 SXM (log)',{fs:11,a:'middle',fill:'var(--mute)'});
    const NM={dec1:['Decode','batch 1'],dec64:['Decode','batch 64'],dec512:['Decode','batch 512, short'],declong:['Decode, batch 8','32k context'],pre:['Prefill','8 x 2,048'],train:['Training','4,096 tokens']};
    rows.forEach((r,i)=>{const y=m.t+i*rh;const nm=NM[r.id]||[r.name,''];
      b+=T(lw-8,y+15,nm[0],{fs:12,a:'end',w:600})+T(lw-8,y+29,nm[1],{fs:11,a:'end',fill:'var(--mute)'});
      const bar=(v,yy,c,lab)=>'<rect x="'+m.l+'" y="'+yy+'" width="'+Math.max(1,sx(v)-m.l).toFixed(1)+'" height="12" rx="2" fill="'+c+'" opacity="'+(lab?1:0.45)+'"/>';
      const bc=r.binds==='compute',x1=sx(r.t_cmp_ms),x2=sx(r.t_mem_ms);
      b+=bar(r.t_cmp_ms,y+5,'var(--c1)',bc)+bar(r.t_mem_ms,y+20,'var(--c3)',!bc);
      b+=T((Math.max(x1,x2)+5).toFixed(1),y+22,(bc?'compute ':'memory ')+'&times;'+sig(r.ratio),{fs:11,w:600,fill:bc?'var(--c1)':'var(--c3)'})});
    b+='<rect x="'+m.l+'" y="'+(H-m.b+20)+'" width="0" height="0"/>';
    el.innerHTML=svg(w,H,b,'Compute and memory floors per step')+'<div class="cs-note"><span style="color:var(--c1);font-weight:600">&#9632; compute floor</span> &nbsp; <span style="color:var(--c3);font-weight:600">&#9632; memory floor</span>; the binding one drawn solid</div>'});
  (function(){const t=$('cs-work-t');if(!t)return;
    let h='<tr><th>Step</th><th class="n">GFLOP</th><th class="n">GB</th><th class="n">Intensity</th><th class="n">Compute floor ms</th><th class="n">Memory floor ms</th><th>Binds</th></tr>';
    C.work.forEach(r=>{h+='<tr><td>'+esc(r.name)+'</td><td class="n">'+sig(r.gflop)+'</td><td class="n">'+sig(r.gb)+'</td><td class="n">'+sig(r.ai)+'</td><td class="n">'+sig(r.t_cmp_ms)+'</td><td class="n">'+sig(r.t_mem_ms)+'</td><td><span class="bind '+(r.binds==='compute'?'c':'m')+'">'+r.binds+'</span> by '+sig(r.ratio)+' times</td></tr>'});
    t.innerHTML=h})();

  // ---- section 3: the failure model and the sizing widget (the same formulas as sizing.py)
  const RATE=C.rate,CK=C.ckpt;
  const mtbf=g=>24*60/(g/8*RATE/1000);
  const eff=(Tm,mu)=>Tm<=CK.C?0:(Tm-CK.C)/((mu+CK.D)*Math.exp(CK.R/mu)*Math.expm1(Tm/mu));
  function topt(mu){let a=Math.log(CK.C*1.0001+1e-9),b=Math.log(Math.max(50*mu,10*CK.C));const g=(Math.sqrt(5)-1)/2,f=x=>-eff(Math.exp(x),mu);
    let c=b-g*(b-a),d=a+g*(b-a);for(let i=0;i<200;i++){if(f(c)<f(d))b=d;else a=c;c=b-g*(b-a);d=a+g*(b-a)}return Math.exp((a+b)/2)}
  function goodput(g){const mu=mtbf(g),Tm=topt(mu);return {mu,T:Tm,ty:Math.sqrt(2*mu*CK.C)+CK.C,good:eff(Tm,mu)}}
  window.CS_MODEL={goodput,mtbf};
  const hm=min=>min>=1440*2?fx(min/1440,1)+' days':min>=120?fx(min/60,1)+' h':fx(min,1)+' min';
  (function(){const t=$('cs-gp-t');if(!t)return;
    let h='<tr><th>GPUs in the job</th><th>Job MTBF</th><th>Best checkpoint interval</th><th>Young\'s interval</th><th>Goodput</th></tr>';
    [185,2048,16384,131072].forEach(g=>{const r=goodput(g);h+='<tr><td>'+f0(g)+'</td><td>'+hm(r.mu)+'</td><td>'+hm(r.T)+'</td><td>'+hm(r.ty)+'</td><td><b>'+fx(100*r.good,2)+'%</b></td></tr>'});
    t.innerHTML=h+'<tr><td colspan="5" class="cs-note">Eight GPUs per server; checkpoint write 5 min (the write Kokolis et al. assume), downtime 10 min and recovery 5 min per failure (chosen): lesson 12\'s illustrative inputs; the rate is Llama 3\'s. <span class="der">derived</span></td></tr>'})();
  const PEAK=C.peak,PRICE=C.price;
  const CHN={rtx5090:'RTX 5090 (bf16 209.5 TFLOP/s, $'+fx(PRICE.rtx5090,2)+')',h100:'H100 SXM (bf16 989.5 TFLOP/s, $'+fx(PRICE.h100,2)+')',b200:'B200, HGX (bf16 2,250 TFLOP/s, $'+fx(PRICE.b200,2)+')'};
  function sizeTrain(p){const Cf=p.C||6*p.N*p.D*(1+p.attn);const gpuh=Cf/(PEAK[p.chip]*1e12*p.mfu)/3600;const g=p.fail?goodput(p.gpus).good:1;
    return {C:Cf,gpuh,good:g,days:gpuh/p.gpus/24/g,cost:gpuh*PRICE[p.chip]/g,cost0:gpuh*PRICE[p.chip]}}
  window.CS_SIZE=sizeTrain;
  (function(){const t=$('cs-runs-t');if(!t)return;
    let h='<tr><th>Run</th><th>FLOPs</th><th>GPU-hours</th><th>GPUs</th><th>Goodput</th><th>Wall time</th><th>Cost before goodput</th><th>Cost</th></tr>';
    Object.keys(C.presets).forEach(k=>{const p=Object.assign({fail:true},C.presets[k]),r=sizeTrain(p);
      h+='<tr><td>'+esc(p.lab)+'</td><td>'+r.C.toExponential(2).replace('e+','e')+'</td><td>'+f0(r.gpuh)+'</td><td>'+f0(p.gpus)+'</td><td>'+fx(100*r.good,1)+'%</td><td>'+dur(r.days)+'</td><td>'+usd(r.cost0)+'</td><td><b>'+usd(r.cost)+'</b></td></tr>'});
    t.innerHTML=h+'<tr><td colspan="8" class="cs-note">Prices per GPU-hour on demand: RTX 5090 $'+fx(PRICE.rtx5090,2)+' (RunPod), H100 SXM $'+fx(PRICE.h100,2)+' and HGX B200 $'+fx(PRICE.b200,2)+' (Lambda, read 2026-12-19; RunPod read 2026-12-18). The GPU counts for the guest runs are chosen so each takes about a month. Llama 3 405B used its published 3.8e25 FLOPs. Goodput is lesson 12\'s model with illustrative checkpoint and restart costs, a conservative figure: Meta reports higher than 90% effective training time for Llama 3 (section 3). <span class="der">derived</span></td></tr>'})();
  let tpre='guest_bench',spre='guest64';
  function setT(k){const p=C.presets[k];tpre=k;$('cs-tN').value=+(p.N/1e9).toPrecision(5);$('cs-tD').value=+(p.D/1e12).toPrecision(4);$('cs-tA').value=+(100*p.attn).toFixed(1);
    $('cs-tC').value=p.chip;$('cs-tM').value=+(100*p.mfu).toPrecision(3);$('cs-tG').value=p.gpus;$('cs-tF').value='1';calcT(k)}
  function calcT(k){const p={N:+$('cs-tN').value*1e9,D:+$('cs-tD').value*1e12,attn:+$('cs-tA').value/100,chip:$('cs-tC').value,mfu:+$('cs-tM').value/100,gpus:Math.max(1,Math.round(+$('cs-tG').value)),fail:$('cs-tF').value==='1'};
    if(k&&C.presets[k]&&C.presets[k].C)p.C=C.presets[k].C;
    const out=$('cs-tout');if(!(p.N>0&&p.D>0&&p.mfu>0)){out.innerHTML='<div><div class="k">Input</div><div class="v">check the values</div></div>';return}
    const r=sizeTrain(p),gp=goodput(p.gpus);
    out.innerHTML=RD.stat('Compute',r.C.toExponential(2).replace('e+','e'),'FLOPs, 6ND'+(p.attn?' plus attention':'')+(p.C?' (published)':''))+RD.stat('GPU-hours',f0(r.gpuh),'at '+fx(100*p.mfu,1)+'% MFU')+
      RD.stat('Goodput',fx(100*r.good,1)+'%',p.fail?'job MTBF '+hm(gp.mu)+', checkpoint every '+hm(gp.T):'failures ignored')+RD.stat('Wall time',dur(r.days),'on '+f0(p.gpus)+' GPUs')+RD.stat('Cost',usd(r.cost),'on-demand list price');
    $('cs-sz-note').textContent='GPU-hours = FLOPs / (peak x MFU) / 3,600; wall time = GPU-hours / GPUs / goodput; cost = GPU-hours x price / goodput. Peaks are dense bf16; prices on demand, Lambda read 2026-12-19, RunPod 2026-12-18.'}
  function setS(k){const p=C.spre[k];spre=k;$('cs-sB').value=p.bw;$('cs-sMem').value=p.mem;$('cs-sW').value=+p.w.toPrecision(4);$('cs-sK').value=+p.kv.toPrecision(4);$('cs-sb').value=p.batch;$('cs-sU').value=+(100*p.mbu).toPrecision(4);$('cs-sL').value=p.load;$('cs-sP').value=p.price;calcS()}
  function serveCeil(p){const by=p.w*1e9+p.batch*p.kv*1e6,step=by/(p.bw*1e9*p.mbu),tps=p.batch/step;return {step,tps,gpus:Math.ceil(p.load/tps),usdm:p.price/(tps*3600)*1e6,need:by/1e9}}
  window.CS_SERVE=serveCeil;
  function calcS(){const q=spre&&C.spre[spre];const p=q?{bw:q.bw,mem:q.mem,w:q.w,kv:q.kv,batch:q.batch,mbu:q.mbu,load:q.load,price:q.price}:{bw:+$('cs-sB').value,mem:+$('cs-sMem').value,w:+$('cs-sW').value,kv:+$('cs-sK').value,batch:Math.max(1,Math.round(+$('cs-sb').value)),mbu:+$('cs-sU').value/100,load:+$('cs-sL').value,price:+$('cs-sP').value};
    const out=$('cs-sout');if(!(p.bw>0&&p.w>0&&p.mbu>0&&p.load>0)){out.innerHTML='<div><div class="k">Input</div><div class="v">check the values</div></div>';return}
    const r=serveCeil(p);const fits=r.need<=p.mem;
    out.innerHTML=RD.stat('Step (TPOT)',fx(r.step*1e3,2)+' ms','bytes / (bandwidth x MBU)')+RD.stat('Tokens/s per GPU',f0(r.tps),'batch '+p.batch)+RD.stat('GPUs',f0(r.gpus),'for '+f0(p.load)+' tokens/s')+
      RD.stat('$ per million tokens','$'+(r.usdm<0.1?fx(r.usdm,3):fx(r.usdm,2)),'at $'+fx(p.price,2)+' per GPU-hour')+RD.stat('Memory needed',fx(r.need,1)+' GB',fits?'fits in '+fx(p.mem,0)+' GB':'<b style="color:var(--bad)">exceeds '+fx(p.mem,0)+' GB: shard or shrink the batch</b>');
    $('cs-sz-note').textContent='Decode only, at its bandwidth ceiling: tokens/s = batch x bandwidth x MBU / (weights + batch x KV per sequence). Prefill is a separate, compute-bound ceiling.'}
  (function(){if(!$('cs-tC'))return;
    $('cs-tC').innerHTML=Object.keys(CHN).map(k=>'<option value="'+k+'">'+esc(CHN[k])+'</option>').join('');
    $('cs-tpre').innerHTML=Object.keys(C.presets).map(k=>'<button data-k="'+k+'">'+esc({guest_bench:'0.5B guest on RTX 5090s',guest_h100:'on H100s',guest_b200:'on B200s',ft_h100:'8B fine-tune, 8 H100s',ft_b200:'on 8 B200s',llama405:'Llama 3 405B'}[k])+'</button>').join('');
    $('cs-spre').innerHTML=Object.keys(C.spre).map(k=>'<button data-k="'+k+'">'+esc({guest64:'0.5B guest, batch 64, ceiling',guest64m:'at measured MBU (23.4%)',l8h100:'Llama 3.1 8B, batch 1, H100',l8h100b:'batch 32'}[k])+'</button>').join('');
    const mark=(id,k)=>$(id).querySelectorAll('button').forEach(b=>b.classList.toggle('sel',b.dataset.k===k));
    $('cs-tpre').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;setT(b.dataset.k);mark('cs-tpre',b.dataset.k)});
    $('cs-spre').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;setS(b.dataset.k);mark('cs-spre',b.dataset.k)});
    ['cs-tN','cs-tD','cs-tA','cs-tC','cs-tM','cs-tG','cs-tF'].forEach(id=>$(id).addEventListener('input',()=>{mark('cs-tpre','');calcT()}));
    ['cs-sB','cs-sMem','cs-sW','cs-sK','cs-sb','cs-sU','cs-sL','cs-sP'].forEach(id=>$(id).addEventListener('input',()=>{mark('cs-spre','');spre=null;calcS()}));  // a preset computes from its exact values; an edited field from the fields
    RD.seg($('cs-sz-mode'),m=>{$('cs-sz-train').hidden=m!=='train';$('cs-sz-serve').hidden=m!=='serve';m==='train'?calcT():calcS()});
    setS('guest64');mark('cs-spre','guest64');setT('guest_bench');mark('cs-tpre','guest_bench')})();

  // ---- section 4: the headline peeled
  reg(()=>{const el=$('cs-peel');if(!el)return;const w=W(el),narrow=w<520,N=C.norm;
    const rows=N.peel.map((p,i)=>({lab:['As printed','Per GPU','Dense','Same format','Per die'][i],v:p.ratio}));
    rows.push({lab:'Per watt, chip limit',v:N.per_w_chip,c:'var(--c4)'},{lab:'Per watt, system',v:N.per_w_sys,c:'var(--c4)'},{lab:'Per dollar (HGX B200)',v:N.per_usd_hgx_b200,c:'var(--c2)',hatch:true},{lab:'Bandwidth',v:N.bw_ratio,c:'var(--c3)'},{lab:'Capacity',v:N.mem_ratio,c:'var(--c3)'});
    const lw=narrow?118:150,m={l:lw,r:narrow?46:56,t:6,b:26},rh=24,H=m.t+m.b+rows.length*rh,pw=w-m.l-m.r;
    const sx=v=>m.l+pw*Math.log10(v)/Math.log10(500);
    let b='<defs><pattern id="cs-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="3" height="6" fill="var(--c2)"/></pattern></defs>';
    [1,2,5,10,100].forEach(v=>{b+='<line x1="'+sx(v).toFixed(1)+'" x2="'+sx(v).toFixed(1)+'" y1="'+m.t+'" y2="'+(H-m.b)+'" stroke="var(--line)"/>'+T(sx(v).toFixed(1),H-m.b+14,v+'x',{fs:10.5,a:'middle',fill:'var(--mute)'})});
    rows.forEach((r,i)=>{const y=m.t+i*rh;b+=T(lw-8,y+15,r.lab,{fs:12,a:'end',w:i===3?700:400});
      b+='<rect x="'+m.l+'" y="'+(y+5)+'" width="'+Math.max(1,sx(r.v)-m.l).toFixed(1)+'" height="13" rx="2" fill="'+(r.hatch?'url(#cs-hatch)':(r.c||'var(--c1)'))+'"'+(r.hatch?' stroke="var(--c2)"':'')+'/>';
      b+=T((sx(r.v)+5).toFixed(1),y+16,sig(r.v),{fs:11.5,w:600})});
    el.innerHTML=svg(w,H,b,'The GB200 against H100 ratio, step by step')});

  // ---- section 5: prices
  (function(){const t=$('cs-price-t');if(!t)return;
    let h='<tr><th>Chip</th><th class="n">$ per hour</th><th>Provider and terms</th><th>Read</th><th class="n">TFLOP/s per $/h</th><th class="n">TB/s per $/h</th></tr>';
    C.prices.forEach(p=>{h+='<tr'+(p.id==='rtx5090'?' class="bench"':'')+'><td>'+esc(p.name)+'</td><td class="n">$'+fx(p.usd,2)+' <span class="cs-note">per '+esc(p.unit)+'</span></td><td><a href="'+esc(p.src)+'" target="_blank" rel="noopener noreferrer">'+esc(p.terms)+'</a></td><td>'+esc(p.date)+'</td><td class="n">'+fx(p.tf_per_usd,1)+'</td><td class="n">'+fx(p.tbs_per_usd,2)+'</td></tr>'});
    t.innerHTML=h})();
  (function(){const t=$('cs-tok-t');if(!t)return;
    let h='<tr><th>Serving case</th><th class="n">Tokens/s per GPU</th><th class="n">$ per GPU-hour</th><th class="n">$ per million tokens</th></tr>';
    C.tok.forEach(r=>{h+='<tr><td>'+esc(r.what)+'</td><td class="n">'+f0(r.tps)+'</td><td class="n">$'+fx(r.usd,2)+'</td><td class="n"><b>$'+(r.usd_per_m<0.1?fx(r.usd_per_m,3):fx(r.usd_per_m,2))+'</b></td></tr>'});
    const s=C.served_c;
    h+='<tr><td>Llama 3.1 8B, batch 1, 4,096-token context, H100 SXM at its bandwidth ceiling <span class="der">derived</span></td><td class="n">'+f0(s.l8h100.tps)+'</td><td class="n">$'+fx(C.spre.l8h100.price,2)+'</td><td class="n"><b>$'+fx(s.l8h100.usd_per_m,2)+'</b></td></tr>';
    h+='<tr><td>The same at batch 32 <span class="der">derived</span></td><td class="n">'+f0(s.l8h100b.tps)+'</td><td class="n">$'+fx(C.spre.l8h100b.price,2)+'</td><td class="n"><b>$'+fx(s.l8h100b.usd_per_m,2)+'</b></td></tr>';
    t.innerHTML=h+'<tr><td colspan="4" class="cs-note">The bench rows are measured decode rates (graphed, lesson 6) priced at RunPod\'s RTX 5090 rate; the H100 rows are ceilings (100% of the bandwidth), so real rates are lower and the cost higher.</td></tr>'})();
  let ppMode='tf';
  reg(()=>{const el=$('cs-pp');if(!el)return;const k=ppMode==='tf'?'tf_per_usd':'tbs_per_usd';
    const latest={};C.prices.forEach(p=>{const key=p.name;if(!latest[key]||p.date>latest[key])latest[key]=p.date});
    const rows=C.prices.slice().sort((a,b)=>b[k]-a[k]),mx=Math.max(...rows.map(r=>r[k]));
    el.innerHTML=rows.map(r=>{const old=r.date!==latest[r.name];const c=r.id==='rtx5090'?'var(--c3)':/^tpu/.test(r.id)?'var(--c6)':'var(--c1)';
      const MO=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];const nm=r.name.replace(/ \(.*\)$/,'').replace(' SXM 80GB','').replace(' SXM','')+', '+r.terms.split(/[ ,]/)[0]+' '+MO[+r.date.slice(5,7)-1];
      return '<div class="r"'+(old?' style="opacity:.5"':'')+'><span class="nm" title="'+esc(nm)+'">'+esc(nm)+'</span><span class="tr"><span class="fl" style="width:'+(100*r[k]/mx).toFixed(1)+'%;background:'+c+'"></span></span><span class="v">'+(k==='tf_per_usd'?fx(r[k],0):fx(r[k],2))+'</span></div>'}).join('')});
  const pp=$('cs-pp-mode');if(pp)RD.seg(pp,m=>{ppMode=m;draws.forEach(f=>{try{f()}catch(e){}})});
})();
