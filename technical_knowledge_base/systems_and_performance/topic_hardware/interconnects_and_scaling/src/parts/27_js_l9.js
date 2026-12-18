// ---- Lesson 9 (Reading tab): the bench card, Fig. 3 (Llama 3's cluster, layer by layer), Fig. 4 (one all-reduce, three schedules) and the zoom ladder.
// Every number comes from window.IC.l9 (src/recompute.py, section 8) or the course world's world_draw.js (window.HWWD). ----
(function(){
  const IC=window.IC,D=window.HWWD,$=id=>document.getElementById(id);
  if(!IC||!IC.l9){window.__jsErr&&window.__jsErr('lesson 9 data missing');return}
  const L=IC.l9,LL=L.llama,H=L.hier,T=RD.t,svg=RD.svg,f0=v=>Math.round(v).toLocaleString('en-US'),f1=v=>(+v).toFixed(1);
  const rect=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'"'+(o.rx!=null?' rx="'+o.rx+'"':' rx="3"')+' fill="'+fill+'"'+(o.stroke?' stroke="'+o.stroke+'"'+(o.sw?' stroke-width="'+o.sw+'"':''):'')+(o.op!=null?' opacity="'+o.op+'"':'')+(o.cls?' class="'+o.cls+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+c+'" stroke-width="'+(o.w||1.5)+'"'+(o.dash?' stroke-dasharray="'+o.dash+'"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>'};
  const W=el=>Math.min(720,RD.width(el));
  const draws=[];const reg=f=>{draws.push(f);try{f()}catch(e){window.__jsErr&&window.__jsErr(String(e&&e.stack||e))}};
  RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));

  // opening: the bench card and the summary's zoom ladder (world figures)
  reg(()=>{const el=$('l9-bench');if(el&&D)D.draw(el,'benchCard',{})});
  reg(()=>{const el=$('l9-ladder');if(el&&D)D.draw(el,'zoomLadder',{hl:['cluster'],width:W(el)})});

  // ---- Fig. 3: Llama 3's cluster, layer by layer ----
  (function(){const box=$('l9-clu');if(!box)return;
    const caps=['A rack: 16 GPUs in two servers, one top-of-rack switch, 50 GB/s each way per GPU.',
      'A pod: 192 racks under the Cluster Switches, 3,072 GPUs, as much bandwidth up as down: full bisection.',
      'The cluster: 8 pods under the Aggregation Switches; each pod\'s uplinks carry one seventh of what its GPUs can send (7:1).',
      'The job: 16,384 GPUs, five and a third pods, so some of its traffic must cross the 7:1 layer.',
      'Per GPU, everyone sending at once: 50 GB/s to any GPU in its pod, about 7.1 GB/s across pods.'];
    function server(x,y,w,hl){let g=rect(x,y,w,26,'var(--soft)',{stroke:'var(--line)'});const gw=(w-18)/8;
      for(let k=0;k<8;k++)g+=rect(x+5+k*(gw+1),y+5,gw-1,16,hl?'var(--acc)':'var(--c1)',{op:hl?.85:.55,rx:2});return g}
    function draw(i){const w=W(box),nar=w<480;let g='';const cx=w/2;
      if(i===0){const sw=Math.min(300,w*0.42),x0=cx-sw-10,x1=cx+10,ys=170;
        g+=T(cx,16,'one rack',{a:'middle',fs:12,w:600});
        g+=rect(cx-70,48,140,26,'var(--c2)',{op:.85})+T(cx,65,'top-of-rack switch',{a:'middle',fs:11.5,fill:'var(--card)',w:600});
        [x0,x1].forEach((x,s)=>{g+=server(x,ys,sw,false)+T(x+sw/2,ys+44,'server '+s+': 8 H100s',{a:'middle',fs:11.5});
          const gw=(sw-18)/8;for(let k=0;k<8;k++){const gx=x+5+k*(gw+1)+gw/2;g+=line(gx,ys,cx-60+((s*8+k)/15)*120,74,'var(--c2)',{w:1.6,op:.8})}});
        g+=T(cx+78,58,nar?'16 × 50 GB/s':'16 NICs × 50 GB/s each way',{fs:11.5,fill:'var(--c2)',w:600});
        box.innerHTML=svg(w,ys+56,g,'One rack of Llama 3\'s cluster');}
      else if(i===1){const n=nar?8:12,rw=(w-40)/n,y0=150;
        g+=T(cx,16,'one pod: 192 racks, 3,072 GPUs',{a:'middle',fs:12,w:600});
        g+=rect(20,40,w-40,24,'var(--c2)',{op:.85})+T(cx,56,'Cluster Switches',{a:'middle',fs:11.5,fill:'var(--card)',w:600});
        for(let r=0;r<n;r++){const x=20+r*rw+rw*0.15,rx=rw*0.7,hl=r===0;
          if(r===n-2){g+=T(x+rx/2,y0+16,'…',{a:'middle',fs:16,w:700});continue}
          g+=rect(x,y0,rx,30,hl?'var(--acc)':'var(--c1)',{op:hl?.8:.45})+rect(x,y0-14,rx,10,'var(--c2)',{op:.7});
          for(let k=0;k<4;k++)g+=line(x+rx*(k+.5)/4,y0-14,20+(w-40)*(r*4+k+.5)/(n*4),64,'var(--c2)',{w:2,op:.7})}
        g+=T(20,y0+50,'each rack: 16 GPUs × 50 GB/s up',{fs:11.5,fill:'var(--mute)'})+T(w-20,y0+50,'up = down: full bisection',{a:'end',fs:11.5,fill:'var(--c2)',w:600});
        g+=T(cx,y0+72,'a pod\'s GPUs can send '+f1(LL.pod*LL.nic/1000)+' TB/s; inside the pod, all of it flows',{a:'middle',fs:11.5});
        box.innerHTML=svg(w,y0+84,g,'One pod of Llama 3\'s cluster');}
      else{const pw=(w-40)/8,y0=150,job=LL.pods_used;
        g+=T(cx,16,i===2?'the cluster: 8 pods, '+f0(LL.cluster)+' GPUs':i===3?'the job: '+f0(LL.used)+' GPUs, '+f1(job)+' pods':'per GPU, every GPU sending at once',{a:'middle',fs:12,w:600});
        g+=rect(20,34,w-40,22,'var(--bad)',{op:.75})+T(cx,49,'Aggregation Switches',{a:'middle',fs:11.5,fill:'var(--card)',w:600});
        for(let p=0;p<8;p++){const x=20+p*pw+pw*0.1,px=pw*0.8,fill=i>=3&&p<Math.ceil(job)?'var(--acc)':'var(--c1)',part=i>=3&&p===Math.floor(job)?job-Math.floor(job):1;
          g+=rect(x,y0,px,44,'var(--c1)',{op:.25})+(i>=3&&p<Math.ceil(job)?rect(x,y0,px*part,44,'var(--acc)',{op:.7}):'');
          g+=rect(x,y0-16,px,12,'var(--c2)',{op:.85});
          g+=line(x+px/2,y0-16,x+px/2,56,'var(--bad)',{w:1.2,dash:'4 3'});
          g+=T(x+px/2,y0+27,nar?'':'pod '+(p+1),{a:'middle',fs:10.5,fill:i>=3&&p<Math.ceil(job)?'var(--card)':'var(--ink)'})}
        g+=T(20,y0+62,'inside a pod: 1:1',{fs:11.5,fill:'var(--c2)',w:600})+T(w-20,y0+62,'up out of a pod: 7:1',{a:'end',fs:11.5,fill:'var(--bad)',w:600});
        let y=y0+82;
        if(i===2){g+=T(cx,y,'a pod offers '+f1(LL.pod*LL.nic/1000)+' TB/s; its uplinks carry '+f1(LL.pod_up/1000)+' TB/s',{a:'middle',fs:11.5});y+=8}
        if(i===3){g+=T(cx,y,f0(LL.used)+' GPUs = '+f0(LL.servers)+' servers = '+f1(job)+' pods of '+f0(LL.pod),{a:'middle',fs:11.5});y+=8}
        if(i===4){const bw=w-200,sc=bw/LL.nic,bx=nar?86:160;
          [[nar?'in its pod':'to a GPU in its pod',LL.nic,'var(--c2)'],[nar?'across pods':'across pods, all at once',LL.per_gpu_cross,'var(--bad)']].forEach(([n,v,c],k)=>{const yy=y-6+k*24;
            g+=T(bx-8,yy+12,n,{a:'end',fs:11.5})+rect(bx,yy,Math.max(2,v*sc*(w-bx-70)/bw),16,c,{op:.85})+T(bx+v*sc*(w-bx-70)/bw+6,yy+12,(v>=10?f0(v):f1(v))+' GB/s',{fs:11.5,w:600})});y+=44}
        box.innerHTML=svg(w,y+6,g,'Llama 3\'s cluster: 8 pods under a 7:1 layer');}
      $('l9-clu-cap').textContent=caps[i];
    }
    const an=RD.anim({card:'l9-clu-card',ctl:'l9-clu-ctl',n:5,draw,ms:4600,label:'Step',list:'sx-l9-clu'});RD.onResize(()=>an.redraw&&an.redraw());
  })();

  // ---- Fig. 4: one 16 GiB all-reduce on two servers, three schedules; then the latency term at 16,384 GPUs ----
  (function(){const box=$('l9-coll');if(!box)return;
    const ms=s=>s*1e3,inside=H.t_in,half=H.t_in/2,across=H.t_out,flat=H.flat,meas=H.meas;
    const caps=['Setup: two servers of 8 H100s; NVLink inside each (450 GB/s each way), one 50 GB/s NIC per GPU between them; 16 GiB per GPU to sum.',
      'A ring that ignores the servers: every hop crosses a NIC. '+f0(ms(flat))+' ms.',
      'Level 1: reduce-scatter inside each server over NVLink. '+f1(ms(half))+' ms.',
      'Level 2: GPU k with GPU k of the other server, each on its own NIC, an eighth of the buffer each. '+f1(ms(across))+' ms, overlapping the NVLink levels.',
      'Level 3: all-gather over NVLink. Model '+f1(ms(Math.max(inside,across)))+' ms; AWS measured '+f1(ms(meas))+' ms.',
      'At 16,384 GPUs and 5.6 µs per step, the latency alone: flat ring '+f0(ms(L.lat['16384'].ring))+' ms, ring over 2,048 servers '+f1(ms(L.lat['2048'].ring))+' ms, tree '+(ms(L.lat['16384'].tree)).toFixed(2)+' ms (a model).'];
    function draw(i){const w=W(box),nar=w<480;let g='';
      if(i<5){const sw=(w-50)/2,ys=[20,20],xs=[16,34+sw],gy=46,gw=(sw-20)/8;
        // servers
        xs.forEach((x,s)=>{const nv=i===2||i===4;g+=rect(x,ys[s],sw,70,'var(--soft)',{stroke:'var(--line)'})+T(x+6,ys[s]+13,'server '+s,{fs:11,fill:'var(--mute)'});
          g+=rect(x+8,ys[s]+56,sw-16,8,'var(--c3)',{op:nv?.95:.35});
          for(let k=0;k<8;k++){const gx=x+10+k*gw;g+=rect(gx,gy-10,gw-4,22,'var(--c1)',{op:.55,rx:3});
            if(i>=2)g+=rect(gx,gy-10,(gw-4)*(i>=4?1:1/8)+(i>=4?0:0),22,'var(--acc)',{op:.85,rx:3});
            g+=line(gx+(gw-4)/2,gy+12,gx+(gw-4)/2,ys[s]+56,'var(--c3)',{w:nv?2.2:1,op:nv?.9:.35})}
          g+=T(x+sw/2,ys[s]+84,nv?'NVLink 450 GB/s':'',{a:'middle',fs:11,fill:'var(--c3)',w:600})});
        // the network: one rail per GPU index
        const ny=128;g+=T(w/2,ny+30,i===3?'8 rails, one per GPU index: 2.15 GB each way':'network: 50 GB/s per GPU',{a:'middle',fs:11,fill:'var(--c2)',w:600});
        for(let k=0;k<8;k++){const xa=xs[0]+10+k*gw+(gw-4)/2,xb=xs[1]+10+k*gw+(gw-4)/2,on=i===3||i===1;
          const d='M'+xa.toFixed(1)+','+(gy+12)+' C'+xa.toFixed(1)+','+(ny+10)+' '+xb.toFixed(1)+','+(ny+10)+' '+xb.toFixed(1)+','+(gy+12);
          g+='<path d="'+d+'" fill="none" stroke="'+(i===1?'var(--bad)':'var(--c2)')+'" stroke-width="'+(on?2.2:1)+'" opacity="'+(on?.9:.3)+'"/>'}
        // time bars
        const by=ny+48,bx=nar?112:170,bw=w-bx-70,sc=bw/ms(flat),row=(lab,v,c,k,note)=>{const yy=by+k*24;return T(bx-8,yy+12,lab,{a:'end',fs:11})+rect(bx,yy,Math.max(2,ms(v)*sc),16,c,{op:.85})+T(bx+ms(v)*sc+6,yy+12,(note||f1(ms(v))+' ms'),{fs:11,w:600})};
        let k=0;
        if(i>=1)g+=row(nar?'ring, no servers':'ring ignoring servers',flat,'var(--bad)',k++,f0(ms(flat))+' ms');
        if(i>=2)g+=row(nar?'NVLink levels':'NVLink levels 1 and 3',i>=4?inside:half,'var(--c3)',k++);
        if(i>=3)g+=row(nar?'network level':'network level 2',across,'var(--c2)',k++);
        if(i>=4)g+=row('measured (AWS)',meas,'var(--acc)',k++);
        if(i===0)g+=T(bx,by+12,'time bars appear step by step',{fs:11,fill:'var(--mute)'});
        box.innerHTML=svg(w,by+Math.max(1,k)*24+8,g,'Hierarchical all-reduce on two servers');}
      else{const bx=nar?130:200,bw=w-bx-80,lo=Math.log10(1e-4),hi=Math.log10(0.3),sx=v=>bx+bw*(Math.log10(v)-lo)/(hi-lo);let y=40;
        g+=T(w/2,16,'the latency term alone at 16,384 GPUs, α = 5.6 µs (log scale)',{a:'middle',fs:12,w:600});
        [[1e-4,'0.1 ms'],[1e-3,'1 ms'],[1e-2,'10 ms'],[1e-1,'100 ms']].forEach(([v,s])=>{g+=line(sx(v),30,sx(v),y+3*28,'var(--line)')+T(sx(v),y+3*28+14,s,{a:'middle',fs:10.5,fill:'var(--mute)'})});
        [['flat ring, 2 × 16,383 steps',L.lat['16384'].ring,'var(--bad)'],['ring over 2,048 servers',L.lat['2048'].ring,'var(--c2)'],['tree, 2 × 14 steps',L.lat['16384'].tree,'var(--good)']].forEach(([n,v,c],k)=>{const yy=y+k*28;
          g+=T(bx-8,yy+13,n,{a:'end',fs:11})+rect(bx,yy,Math.max(2,sx(v)-bx),18,c,{op:.85})+T(sx(v)+6,yy+13,ms(v)>=100?f0(ms(v))+' ms':ms(v)>=1?f1(ms(v))+' ms':ms(v).toFixed(2)+' ms',{fs:11,w:600})});
        box.innerHTML=svg(w,y+3*28+24,g,'Latency term of ring and tree all-reduce at 16,384 GPUs');}
      $('l9-coll-cap').textContent=caps[i];
    }
    const an=RD.anim({card:'l9-coll-card',ctl:'l9-coll-ctl',n:6,draw,ms:4800,label:'Step',list:'sx-l9-coll'});RD.onResize(()=>an.redraw&&an.redraw());
  })();
})();
