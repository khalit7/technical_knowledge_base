// ---- Lesson 19's Reading figures. Every number drawn comes from window.FTD (22_js_ft_data.js, written by
// src/data/make_page_data.py from src/runs/*.json); the toy buffer of section 4 is computed here (illustrative). ----
(function(){
  const D=window.FTD,$=id=>document.getElementById(id);if(!D||!$('ft-shards'))return;
  const VIR=['#440154','#482878','#3e4989','#31688e','#26828e','#1f9e89','#35b779','#6ece58','#b5de2b','#fde725'];
  const T=(x,y,s,o)=>RD.t(x,y,s,o),css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim()||'#888';
  const W=el=>Math.max(260,Math.min(560,RD.width(el)||el.clientWidth||460));
  const rect=(x,y,w,h,f,o)=>'<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+Math.max(0,h).toFixed(1)+'" fill="'+f+'"'+(o||'')+'/>';
  const ARM={sorted:['(a) sorted','--c2'],buf1k:['(b) buffer','--c5'],global:['(c) global','--c1']};
  const pend=(el,what)=>{el.innerHTML='<p class="ft-pend">'+what+' appears here when the sparrow runs have finished.</p>'};

  // opening: 80 shards in 10 columns, and the bucket each step reads in the sorted order
  function shards(){const el=$('ft-shards'),w=W(el),cw=(w-20)/10,h=8*15+60;let s='';
    for(let b=0;b<10;b++){for(let k=0;k<8;k++)s+=rect(10+b*cw+2,20+k*15,cw-4,12,VIR[b],' rx="2"');s+=T(10+b*cw+cw/2,14,'b'+b,{a:'middle',fs:11,fill:css('--mute')})}
    s+=T(10,8*15+38,'written in order: bucket 0, then 1, ... then 9',{fs:11.5,fill:css('--ink')});
    s+=T(10,8*15+54,'read as written: step 1 \u2192 '+D.steps.toLocaleString('en-US'),{fs:11,fill:css('--mute')});
    el.innerHTML=RD.svg(w,h,s,'80 shards in 10 quality buckets')}

  // section 1: dealing shards to ranks and workers, and one global batch split into rank slices
  function deal(){const el=$('ft-deal'),w=W(el),R=4,Wk=2,lab=70,cw=(w-lab-6)/10;let s='',y=8;
    s+=T(0,y+8,'shard-based: 80 shards, 4 ranks \u00d7 2 workers',{fs:12,w:600,fill:css('--ink')});y+=18;
    for(let r=0;r<R;r++)for(let k=0;k<Wk;k++){const ids=[];for(let i=r+R*k;i<80;i+=R*Wk)ids.push(i);
      s+=T(0,y+11,'rank '+r+' w'+k,{fs:11,fill:css('--mute')});
      ids.forEach((id,j)=>{s+=rect(lab+j*cw,y,cw-2,14,VIR[Math.floor(id/8)],' rx="2"');s+=T(lab+j*cw+(cw-2)/2,y+10.5,id,{a:'middle',fs:8.5,fill:Math.floor(id/8)>=6?'#111':'#fff'})});y+=17}
    y+=12;s+=T(0,y+8,'index-based: one global batch of 32',{fs:12,w:600,fill:css('--ink')});y+=18;
    const g=D.orders.global.first400,bw=(w-lab-6)/32;
    s+=T(0,y+11,'global batch',{fs:11,fill:css('--mute')});
    for(let i=0;i<32;i++)s+=rect(lab+i*bw,y,bw-1,14,VIR[g[i]],' rx="1.5"');
    for(let r=0;r<R;r++){s+='<rect x="'+(lab+r*8*bw-0.5).toFixed(1)+'" y="'+(y-2)+'" width="'+(8*bw).toFixed(1)+'" height="18" fill="none" stroke="'+css('--ink')+'" stroke-width="1.2" rx="3"/>';
      s+=T(lab+r*8*bw+4*bw,y+30,'rank '+r,{a:'middle',fs:11,fill:css('--ink')})}
    y+=36;el.innerHTML=RD.svg(w,y,s,'shards dealt to ranks and workers; a global batch split into rank slices')}

  // section 2: training loss of (a) and (c), with the bucket band of (a)
  function loss(){const el=$('ft-loss'),w=W(el),a=D.runs.sorted_s0,c=D.runs.global_s0;if(!a&&!c){pend(el,'The loss curves');return}
    const h=230,L=40,B=48,top=8,pw=w-L-8,ph=h-top-B,all=[].concat(a?a.losses:[],c?c.losses:[]).filter(p=>p[0]>=200);
    let lo=Math.min(...all.map(p=>p[1])),hi=Math.max(...all.map(p=>p[1]));lo=Math.floor(lo*10)/10;hi=Math.ceil(hi*10)/10;
    const X=st=>L+pw*st/D.steps,Y=v=>top+ph*(1-(v-lo)/(hi-lo));let s='';
    const stp=(hi-lo)>1.2?0.5:0.1;for(let v=Math.ceil(lo/stp-1e-9)*stp;v<=hi+1e-9;v+=stp){s+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="'+css('--line')+'"/>';s+=T(L-4,Y(v)+4,v.toFixed(1),{a:'end',fs:10,fill:css('--mute')})}
    const f=D.orders.sorted.first;for(let b=0;b<10;b++){const x0=X(f[b]),x1=b<9?X(f[b+1]):L+pw;s+=rect(x0,top+ph+6,x1-x0,10,VIR[b]);if(b)s+='<line x1="'+x0.toFixed(1)+'" x2="'+x0.toFixed(1)+'" y1="'+top+'" y2="'+(top+ph+6)+'" stroke="'+css('--mute')+'" stroke-dasharray="2 3"/>'}
    const line=(r,col)=>{const p=r.losses.filter(q=>q[0]>=200);return '<polyline fill="none" stroke="'+css(col)+'" stroke-width="1.6" points="'+p.map(q=>X(q[0]).toFixed(1)+','+Y(Math.min(hi,q[1])).toFixed(1)).join(' ')+'"/>'};
    if(c)s+=line(c,'--c1');if(a)s+=line(a,'--c2');
    s+=T(L,h-14,'step 200',{fs:10,fill:css('--mute')});s+=T(L+pw,h-14,'step '+D.steps.toLocaleString('en-US'),{a:'end',fs:10,fill:css('--mute')});
    s+=T(L+pw,top+12,'(a) sorted',{a:'end',fs:11.5,w:600,fill:css('--c2')});s+=T(L+pw,top+26,'(c) global',{a:'end',fs:11.5,w:600,fill:css('--c1')});
    s+=T(L+pw/2,h-2,'bucket read by (a): 0 \u2192 9',{a:'middle',fs:10.5,fill:css('--mute')});
    el.innerHTML=RD.svg(w,h,s,'training loss by step for the sorted and the global orders')}

  // sections 3 and 4: the first 400 documents of each order, rows of 40
  function strips(id,keys){const el=$(id),w=W(el),lab=0,per=40,rows=10,cw=(w-4)/per,ch=Math.max(4,Math.min(7,cw*0.8));let s='',y=0;
    keys.forEach(([k,name])=>{const o=D.orders[k];s+=T(0,y+12,name+': '+o.bpb.toFixed(2)+' buckets a batch',{fs:11.5,w:600,fill:css('--ink')});y+=18;
      for(let i=0;i<per*rows;i++)s+=rect(lab+(i%per)*cw,y+Math.floor(i/per)*(ch+1),cw-0.6,ch,VIR[o.first400[i]]);y+=rows*(ch+1)+12});
    el.innerHTML=RD.svg(w,y,s,'the first 400 documents of each order coloured by quality bucket')}

  // section 4: the toy buffer, 3 shards of 4, B = 4, a seeded generator (illustrative)
  const toy=(function(){let z=7;const rnd=()=>{z=(z*1103515245+12345)%2147483648;return z/2147483648};
    const sh=[0,1,2].map(s=>[0,1,2,3].map(i=>({s,i}))),order=[2,0,1],steps=[];let buf=[],out=[],read=[];
    const snap=(cap,hl)=>steps.push({buf:buf.slice(),out:out.slice(),read:read.slice(),cap,hl});
    snap('Three shards of 4 examples (one colour each). Nothing read yet.',-1);
    snap('The shard order is shuffled with the seed: shard C first, then A, then B.',-1);
    const stream=[];order.forEach(k=>sh[k].forEach(e=>stream.push(e)));let p=0;
    while(buf.length<4){buf.push(stream[p]);read.push(stream[p]);p++}
    snap('Fill: the first 4 examples read go into the buffer; all come from shard C.',-1);
    let n=0;while(p<stream.length){const j=Math.floor(rnd()*4);out.push(buf[j]);buf[j]=stream[p];read.push(stream[p]);p++;n++;
      if(n===1)snap('Hand out slot '+(j+1)+', chosen at random, and read the next example (A1, the first of shard A) into that slot.',j);
      if(n===5)snap('Shard A\'s examples now replace shard C\'s one at a time: the buffer only holds examples from about the last 4 read.',j)}
    while(buf.length){const j=Math.floor(rnd()*buf.length);out.push(buf.splice(j,1)[0])}
    snap('Drain: all 12 are read; the 4 left in the buffer are handed out in random order.',-1);
    snap('Every example came out once, each within a few places of where it was read: a buffer of 4 mixes within about 4.',-1);
    return steps})();
  // the half-flush buffer of datasets 5.1+ on the same toy and shard order: fill to 4, shuffle, hand out 2, keep 2
  const toy2=(function(){let z=11;const rnd=()=>{z=(z*1103515245+12345)%2147483648;return z/2147483648};
    const perm=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
    const sh=[0,1,2].map(s=>[0,1,2,3].map(i=>({s,i}))),order=[2,0,1],steps=[];let buf=[],out=[],read=[];
    const snap=cap=>steps.push({buf:buf.slice(),out:out.slice(),read:read.slice(),cap,hl:-1});
    snap('The same three shards of 4 examples. Nothing read yet.');
    snap('The shard order is shuffled with the seed: shard C first, then A, then B.');
    const stream=[];order.forEach(k=>sh[k].forEach(e=>stream.push(e)));let p=0,n=0;
    while(p<stream.length){buf.push(stream[p]);read.push(stream[p]);p++;
      if(buf.length>=4){n++;if(n===1)snap('Fill: the buffer holds 4 examples, all from shard C.');
        buf=perm(buf);out.push(...buf.slice(0,2));buf=buf.slice(2);
        if(n===1)snap('Full: shuffle the 4, hand out 2 (half), keep the other 2.');
        if(n===2)snap('Read 2 more (shard A begins), shuffle the 4 again and hand out 2: only the 2 kept carry over.')}}
    buf=perm(buf);while(buf.length)out.push(buf.shift());
    snap('Drain: all 12 are read; the examples left are shuffled and handed out.');
    snap('Every example came out once, in pairs drawn from the last 4 read: it too mixes within about 4.');
    return steps})();
  let mode='cl';const TOY=()=>mode==='cl'?toy:toy2;
  const TC=['#c2703a','#2f6fb5','#3f7f56'];
  function bufDraw(i){const el=$('ft-buf-fig'),w=W(el),T0=TOY(),st=T0[Math.min(i,T0.length-1)],cw=Math.min(34,(w-90)/12);let s='',y=6;
    const cell=(x,yy,e,on)=>rect(x,yy,cw-4,22,e?TC[e.s]:'none',' rx="3"'+(e?'':' stroke="'+css('--line')+'" stroke-dasharray="3 2"')+(on?' stroke="'+css('--ink')+'" stroke-width="2.2"':''))+(e?T(x+(cw-4)/2,yy+15,'CAB'[e.s===2?0:e.s===0?1:2]+(e.i+1),{a:'middle',fs:10.5,fill:'#fff',w:600}):'');
    const label=(yy,t)=>T(0,yy+15,t,{fs:11,fill:css('--mute')});
    s+=label(y,'read');for(let k=0;k<12;k++)s+=cell(80+k*cw,y,st.read[k]);y+=34;
    s+=label(y,'buffer (B = 4)');for(let k=0;k<4;k++)s+=cell(80+k*cw,y,st.buf[k],k===st.hl);y+=34;
    s+=label(y,'handed out');for(let k=0;k<12;k++)s+=cell(80+k*cw,y,st.out[k]);y+=30;
    el.innerHTML=RD.svg(w,y,s,'a shuffle buffer step by step');$('ft-buf-cap').textContent=st.cap}

  // results: bits per byte per bucket for each arm
  function bucket(){const el=$('ft-bucket-fig'),w=W(el),arms=Object.keys(ARM).filter(k=>D.runs[k+'_s0']);if(!arms.length){pend(el,'The per-bucket scores');return}
    const h=230,L=42,B=30,top=10,pw=w-L-10,ph=h-top-B,BV=k=>(D.bmean&&D.bmean[k])||D.runs[k+'_s0'].final,vals=arms.flatMap(BV);
    let lo=Math.floor(Math.min(...vals)*20)/20,hi=Math.ceil(Math.max(...vals)*20)/20;const X=b=>L+pw*(b+0.5)/10,Y=v=>top+ph*(1-(v-lo)/(hi-lo));let s='';
    for(let v=lo;v<=hi+1e-9;v+=0.05){s+='<line x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="'+css('--line')+'"/>';s+=T(L-4,Y(v)+4,v.toFixed(2),{a:'end',fs:10,fill:css('--mute')})}
    for(let b=0;b<10;b++){s+=rect(X(b)-6,top+ph+6,12,8,VIR[b]);s+=T(X(b),h-4,b,{a:'middle',fs:10,fill:css('--mute')})}
    arms.forEach((k,j)=>{const v=BV(k),col=css(ARM[k][1]);s+='<polyline fill="none" stroke="'+col+'" stroke-width="1.8" points="'+v.map((x,b)=>X(b).toFixed(1)+','+Y(x).toFixed(1)).join(' ')+'"/>';
      v.forEach((x,b)=>s+='<circle cx="'+X(b).toFixed(1)+'" cy="'+Y(x).toFixed(1)+'" r="2.6" fill="'+col+'"/>');s+=T(L+pw,top+12+14*j,ARM[k][0],{a:'end',fs:11.5,w:600,fill:col})});
    el.innerHTML=RD.svg(w,h,s,'bits per byte on each bucket\'s held-out text')}

  // section 5: three ways from object storage to the GPU (schematic)
  function stream(){const el=$('ft-stream-fig'),w=W(el),bx=(x,y,bw,t,col)=>'<rect x="'+x+'" y="'+y+'" width="'+bw+'" height="30" rx="6" fill="'+css('--soft')+'" stroke="'+css(col||'--line')+'"/>'+T(x+bw/2,y+19,t,{a:'middle',fs:11,fill:css('--ink')});
    const arr=(x1,x2,y,t)=>'<line x1="'+x1+'" x2="'+(x2-4)+'" y1="'+y+'" y2="'+y+'" stroke="'+css('--mute')+'" stroke-width="1.4" marker-end="url(#ftar)"/>'+(t?T((x1+x2)/2,y-5,t,{a:'middle',fs:9.5,fill:css('--mute')}):'');
    const c=(w-20)/3;let s='<defs><marker id="ftar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="'+css('--mute')+'"/></marker></defs>',y=4;
    [['Copy first: all shards, before step 1','','local disk','global permutation'],['Stream with a cache: shards a few ahead','','bounded cache','shard order + buffer'],['Stream without a cache: row groups as needed','','(memory only)','shard order + buffer']].forEach(r=>{
      s+=T(0,y+12,r[0],{fs:12,w:600,fill:css('--ink')});y+=18;
      s+=bx(0,y,c-14,'object storage');s+=arr(c-14,c+2,y+15,r[1]);s+=bx(c+2,y,c-14,r[2],r[2]==='local disk'?'--c1':null);s+=arr(2*c-12,2*c+4,y+15,'');s+=bx(2*c+4,y,c-4,'GPU');
      s+=T(2*c+4+(c-4)/2,y+44,r[3],{a:'middle',fs:10,fill:css('--mute')});y+=58});
    el.innerHTML=RD.svg(w,y,s,'three ways from object storage to the GPU')}

  // section 6: resumed runs, one cell per position
  function rs(){const el=$('ft-rs-fig'),w=W(el),per=200,cw=(w-2)/per,ch=Math.max(3,Math.min(5,cw*1.1));let s='',y=0;
    const COL={s:css('--good'),o:css('--dim'),t:css('--bad')};
    [['index','Global permutation, one integer saved'],['restart_same','Epoch restarted, same seed'],['hf_shuffle','Stream with a buffer of 1,000']].forEach(([k,name])=>{const q=D.rseq[k];
      s+=T(0,y+12,name,{fs:11.5,w:600,fill:css('--ink')});y+=17;const n=q.status.length,rows=Math.ceil(n/per);
      for(let i=0;i<n;i++)s+=rect((i%per)*cw,y+Math.floor(i/per)*(ch+0.6),cw-0.3,ch,COL[q.status[i]]);
      y+=rows*(ch+0.6)+4;const cnt=c=>q.status.split('').filter(x=>x===c).length;
      s+=T(0,y+11,'same place '+cnt('s').toLocaleString('en-US')+' \u00b7 read twice '+cnt('t').toLocaleString('en-US')+' \u00b7 never read '+q.never.toLocaleString('en-US'),{fs:10.5,fill:css('--mute')});y+=24});
    el.innerHTML=RD.svg(w,y,s,'positions of a resumed run compared with an uninterrupted one')}

  // section 7: MosaicML's canonical nodes, worked example from src/runs/s7_example.json (orig.py's partition, exact)
  function canon(){const el=$('ft-el-fig'),E=D.s7;if(!E){el.innerHTML='';return}
    const w=W(el),lab=74,cw=Math.min(30,(w-lab-4)/8),ch=18,RC=[VIR[1],VIR[4],VIR[6],VIR[8]],TC=['#fff','#fff','#111','#111'];
    const rng=x=>Math.floor(x/8),pos2s=p=>E.shuffled[rng(p)][p%8];let s='',y=4;
    const cell=(x,yy,v,r,o)=>rect(x,yy,cw-2,ch,RC[r],' rx="2"'+(o||''))+T(x+(cw-2)/2,yy+13,String(v),{a:'middle',fs:10.5,fill:TC[r]});
    s+=T(0,y+11,'1. Shard order shuffled, cut into 4 ranges, each shuffled (illustrative)',{fs:11,w:600,fill:css('--ink')});y+=18;
    for(let c=0;c<4;c++){s+=T(0,y+13,'range '+c,{fs:11,fill:css('--mute')});for(let k=0;k<8;k++)s+=cell(lab+k*cw,y,E.shuffled[c][k],c);y+=ch+3}
    y+=8;s+=T(0,y+11,'2. Global order: the ranges interleaved',{fs:11,w:600,fill:css('--ink')});y+=18;
    const G=E.global_order_positions;for(let st=0;st<2;st++){s+=T(0,y+13,'step '+(st+1),{fs:11,fill:css('--mute')});
      for(let k=0;k<8;k++){const p=G[st*8+k];s+=cell(lab+k*cw,y,pos2s(p),rng(p))}y+=ch+3}
    y+=8;s+=T(0,y+11,'3. Who reads step 1',{fs:11,w:600,fill:css('--ink')});y+=18;
    [1,2,4,8].forEach(P=>{const q=E['P'+P];s+=T(0,y+13,P+' node'+(P>1?'s':''),{fs:11,fill:css('--ink')});let x=lab;
      q.step1_positions.forEach((nd,n)=>{nd.forEach(p=>{s+=cell(x,y,pos2s(p),rng(p));x+=cw});
        s+='<rect x="'+(x-nd.length*cw-1.5).toFixed(1)+'" y="'+(y-1.5)+'" width="'+(nd.length*cw).toFixed(1)+'" height="'+(ch+3)+'" fill="none" stroke="'+css('--ink')+'" stroke-width="1.2" rx="3"/>';x+=6});y+=ch+8});
    if(E.P8&&E.P8.positions_of_node){y+=4;s+=T(0,y+11,'4. 8 nodes: range 0 split in two',{fs:11,w:600,fill:css('--ink')});y+=18;
      [0,4].forEach(n=>{s+=T(0,y+13,'node '+n,{fs:11,fill:css('--ink')});let x=lab;const nd=E.P8.positions_of_node[n];nd.forEach(p=>{s+=cell(x,y,pos2s(p),rng(p));x+=cw});
        s+='<rect x="'+(lab-1.5)+'" y="'+(y-1.5)+'" width="'+(nd.length*cw).toFixed(1)+'" height="'+(ch+3)+'" fill="none" stroke="'+css('--ink')+'" stroke-width="1.2" rx="3"/>';y+=ch+6});y+=4}
    s+=T(0,y+13,'3 nodes \u2717',{fs:11,w:600,fill:css('--bad')});s+=T(lab,y+13,'4 ranges do not split among 3: refused',{fs:11,fill:css('--bad')});y+=24;
    el.innerHTML=RD.svg(w,y,s,'canonical nodes: four ranges, interleaved, read by 1, 2, 4 or 8 nodes')}
  let A=null;
  function all(){shards();deal();loss();strips('ft-perm-fig',[['sorted','Sorted, as written'],['global','Global permutation']]);
    strips('ft-buf-strips',[['shardonly','Shard order shuffled, no buffer'],['buf1k','Half-flush buffer, one shard at a time'],['buf1k_rr','Half-flush buffer, 10 shards at a time'],['global','Global permutation']]);
    bucket();stream();rs();canon();if(A)A.redraw();else bufDraw(0)}
  all();
  A=RD.anim({card:'ft-buf-card',ctl:'ft-buf-ctl',n:toy.length,draw:bufDraw,list:'sx-ftbuf',label:'Buffer step',ms:3800});
  document.querySelectorAll('#ft-buf-mode button').forEach(b=>b.addEventListener('click',()=>{if(b.dataset.m===mode)return;mode=b.dataset.m;
    document.querySelectorAll('#ft-buf-mode button').forEach(x=>x.classList.toggle('on',x===b));
    $('sx-ftbuf').hidden=mode!=='cl';$('sx-ftbuf2').hidden=mode==='cl';A.reset(TOY().length,mode==='cl'?'sx-ftbuf':'sx-ftbuf2')}));
  RD.onRender(all);RD.onResize(all);
})();
