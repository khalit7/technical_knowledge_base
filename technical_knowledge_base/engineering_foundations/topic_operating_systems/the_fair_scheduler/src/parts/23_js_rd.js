// ---- Reading tab: tables and charts drawn from window.SC_DATA (measured) and from the page's formulas ----
(function(){
  const D=window.SC_DATA,$=id=>document.getElementById(id),esc=RD.esc;
  const f=(x,d)=>Number(x).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
  const med=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2};
  const set=(id,h)=>{const e=$(id);if(e)e.innerHTML=h};
  const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const W={};[88761,71755,56483,46273,36291,29154,23254,18705,14949,11916,9548,7620,6100,4904,3906,3121,2501,1991,1586,1277,
    1024,820,655,526,423,335,272,215,172,137,110,87,70,56,45,36,29,23,18,15].forEach((w,k)=>{W[k-20]=w});
  window.SC_W=W;
  // horizontal bars on a log or linear scale, each with an optional min-max range; rows: {name, v, lo, hi, txt, c}
  function bars(el,rows,o){o=o||{};const log=!!o.log;const all=rows.flatMap(r=>[r.v,r.hi==null?r.v:r.hi]);
    const mx=Math.max(...all)*1.05,mn=log?Math.min(...rows.map(r=>r.lo==null?r.v:r.lo))/2:0;
    const pos=v=>log?(Math.log10(v)-Math.log10(mn))/(Math.log10(mx)-Math.log10(mn))*100:v/mx*100;
    el.innerHTML='<div class="bars">'+rows.map(r=>'<div class="row"><span class="nm" title="'+esc(r.name)+'">'+esc(r.name)+'</span><span class="track">'+
      (r.lo!=null?'<span class="fill" style="left:'+pos(r.lo).toFixed(2)+'%;width:'+Math.max(.6,pos(r.hi)-pos(r.lo)).toFixed(2)+'%;background:var(--dim)"></span>':'')+
      '<span class="fill" style="width:'+Math.max(.6,pos(r.v)).toFixed(2)+'%;background:'+(r.c||'var(--c1)')+';opacity:.85;height:6px;top:4px"></span></span><span class="val">'+r.txt+'</span></div>').join('')+'</div>'+
      (o.note?'<p class="small mute" style="margin:2px 0 0">'+o.note+'</p>':'')}
  // simple line chart: series [{name,c,pts:[[x,y]],dash}]
  function lines(el,series,o){const w=RD.width(el),h=o.h||220,L=46,R=10,T=10,B=34;
    const xs=series.flatMap(s=>s.pts.map(p=>p[0])),ys=series.flatMap(s=>s.pts.map(p=>p[1]));
    const x0=o.x0!=null?o.x0:Math.min(...xs),x1=o.x1!=null?o.x1:Math.max(...xs),y0=o.y0!=null?o.y0:Math.min(...ys),y1=o.y1!=null?o.y1:Math.max(...ys)*1.05;
    const X=x=>L+(x-x0)/(x1-x0)*(w-L-R),Y=y=>T+(1-(y-y0)/(y1-y0))*(h-T-B);
    let b='';const nt=5;for(let i=0;i<=nt;i++){const yv=y0+(y1-y0)*i/nt;b+='<line x1="'+L+'" x2="'+(w-R)+'" y1="'+Y(yv).toFixed(1)+'" y2="'+Y(yv).toFixed(1)+'" stroke="var(--line)"/>'+RD.t(L-4,Y(yv)+4,f(yv,o.yd||0),{a:'end',fs:10,fill:'var(--mute)'})}
    for(let i=0;i<=4;i++){const xv=x0+(x1-x0)*i/4;b+=RD.t(X(xv),h-B+14,f(xv,o.xd||0),{a:'middle',fs:10,fill:'var(--mute)'})}
    b+=RD.t((L+w-R)/2,h-4,o.xl||'',{a:'middle',fs:10.5,fill:'var(--mute)'});
    (o.bands||[]).forEach(bd=>{b+='<rect x="'+X(bd[0]).toFixed(1)+'" y="'+T+'" width="'+(X(bd[1])-X(bd[0])).toFixed(1)+'" height="'+(h-T-B)+'" fill="var(--hl)" opacity=".55"/>'});
    series.forEach(s=>{b+='<polyline fill="none" stroke="'+s.c+'" stroke-width="2"'+(s.dash?' stroke-dasharray="5 4"':'')+' points="'+s.pts.map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'"/>'});
    el.innerHTML=RD.svg(w,h,b,o.label||'chart')+'<div class="tl-leg">'+series.map(s=>'<span style="--sw:'+s.c+'">'+esc(s.name)+'</span>').join('')+(o.bandName?'<span style="--sw:var(--hl)">'+esc(o.bandName)+'</span>':'')+'</div>'}
  window.SC_CH={bars,lines,med,f};

  // ---------- section 3: stride ----------
  (function(){const tk={A:100,B:50,C:250},st={},ps={A:0,B:0,C:0},o=[];Object.keys(tk).forEach(k=>st[k]=10000/tk[k]);
    for(let i=0;i<8;i++){const k=Object.keys(ps).sort((a,b)=>ps[a]-ps[b]||(a<b?-1:1))[0];o.push(k);ps[k]+=st[k]}
    set('sc-stride-v','A '+st.A+', B '+st.B+', C '+st.C);set('sc-stride-o',o.join(' '));})();

  // ---------- section 4: CFS ----------
  (function(){set('sc-share05',f(W[0]/(W[0]+W[5])*100,2)+'%');set('sc-setsid',f(D.setsid_share*100,2)+'%');
    $('sc-setsid-raw').textContent=D.RAW.setsid;
    const fac=3,lat=6*fac,g=0.75*fac,wg=1*fac;
    set('sc-tun','latency '+lat+' ms, min_granularity '+g+' ms, wake-up granularity '+wg+' ms, exactly the values in <code>/proc/sys/kernel/sched_latency_ns</code>, <code>sched_min_granularity_ns</code> and <code>sched_wakeup_granularity_ns</code> on this VM');
    const rows=[1,2,3,8,9,16].map(n=>{const p=n>8?n*g:lat;return '<tr><td class="num">'+n+'</td><td class="num">'+f(p,2)+' ms</td><td class="num">'+f(p/n,2)+' ms</td></tr>'});
    set('sc-slices','<table class="tbl-sm" style="max-width:420px"><thead><tr><th class="num">runnable nice-0 threads</th><th class="num">period</th><th class="num">slice each</th></tr></thead><tbody>'+rows.join('')+'</tbody></table>');
    const V=D.vrun,t0=V[0].t,base=Math.min(V[0].nice0[0],V[0].nice5[0],V[0].sleeper[0]),eb={n0:V[0].nice0[1],n5:V[0].nice5[1],s:V[0].sleeper[1]};
    let mode='vr';const C=['var(--c1)','var(--c2)','var(--c3)'];
    function draw(){const k=mode==='vr'?0:1;const sub=k?[eb.n0,eb.n5,eb.s]:[base,base,base];
      lines($('sc-vr'),[['busy loop, nice 0','nice0'],['busy loop, nice 5','nice5'],['sleeper, nice 0','sleeper']].map((x,i)=>({name:x[0],c:C[i],pts:V.map(r=>[(r.t-t0)/1000,r[x[1]][k]-sub[i]])})),
        {xl:'seconds since the first sample',xd:1,yd:0,y0:k?0:undefined,label:mode==='vr'?'virtual runtime':'CPU time received'})}
    draw();RD.onRender(draw,'t-adv');RD.onResize(draw,'t-adv');RD.seg($('sc-vr-mode'),m=>{mode=m;draw()});
    const L=V[V.length-1],F=V[0];const d0=L.nice0[1]-F.nice0[1],d5=L.nice5[1]-F.nice5[1];
    set('sc-vr-ratio',f(d0/d5,2));
    set('sc-vr-gap',f(Math.max(...V.map(r=>Math.abs(r.nice0[0]-r.nice5[0]))),2));
    set('sc-vr-lag',f(med(V.map(r=>Math.min(r.nice0[0],r.nice5[0])-r.sleeper[0])),1));
    set('sc-vr-note','Milliseconds, relative to the first sample; "virtual runtime" is se.vruntime, "CPU time" is se.sum_exec_runtime. /proc shows weights scaled by 1024 ('+D.vrun_weights.nice0+' for nice 0, '+D.vrun_weights.nice5+' for nice 5). src/exp/vrun.py; raw/vrun.txt.');})();

  // ---------- section 6: wake-up latency, RT ----------
  (function(){const K=D.wake;const nm={'alone':'alone','1 busy loop (nice 0)':'1 busy loop','4 busy loops (nice 0)':'4 busy loops',
      '4 busy loops (nice 0), the sleeper at nice -10':'4 loops, sleeper nice -10','4 busy loops (nice 0), the sleeper as SCHED_BATCH':'4 loops, sleeper SCHED_BATCH',
      '4 busy loops as SCHED_IDLE, the sleeper normal':'4 SCHED_IDLE loops','4 busy loops at nice 19, the sleeper normal':'4 nice-19 loops'};
    const draw=()=>bars($('sc-wake'),K.map(k=>({name:nm[k.case]||k.case,v:k.p50,lo:k.p50,hi:k.p99,txt:f(k.p50)+' us',c:/BATCH/.test(k.case)?'var(--c2)':'var(--c1)'})),
      {log:true,note:'Log scale. Bar: median delay; grey band: median to 99th percentile. 3,000 wake-ups each.'});
    draw();RD.onRender(draw,'t-adv');
    set('sc-wake-note','src/exp/schedlab.c mode wakelat, src/exp/wake.sh; container --cpus 1 --cpuset-cpus 3 --cap-add SYS_NICE; raw/wake.txt. Maxima: '+K.map(k=>f(k.max/1000,1)).join(', ')+' ms.');
    const g=s=>K.find(k=>k.case===s);set('sc-wk-alone',f(g('alone').p50));set('sc-wk-4',f(g('4 busy loops (nice 0)').p50));
    set('sc-wk-batch',f(g('4 busy loops (nice 0), the sleeper as SCHED_BATCH').p50));set('sc-wk-idle',f(g('4 busy loops as SCHED_IDLE, the sleeper normal').p50));
    set('sc-wk-n19',f(g('4 busy loops at nice 19, the sleeper normal').p50));
    $('sc-rt-raw').textContent=D.RAW.rt_limits;$('sc-dl-raw').textContent=D.RAW.rt_dl;$('sc-dl20-raw').textContent=D.RAW.rt_dl20;})();

})();
