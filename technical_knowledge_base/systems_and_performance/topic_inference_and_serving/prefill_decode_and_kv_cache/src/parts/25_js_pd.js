// ---- Lesson 1's figures: the opening request, the two loops (drawn), the toy's step, the prefill sweep, the decode step, the context sweep,
// the cache of one token, the card's memory, the metrics on one timeline, the summary timeline; and the Advanced tab's two tables.
// Measured numbers come from window.PD (22_js_pd_data.js, written by src/code/l1_numbers.py); drawings from the world's INFWD.
(function(){
const $=id=>document.getElementById(id),F=INFWD.fmt,T=RD.t,r1=v=>Math.round(v*10)/10;
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el,RD.width(el))}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const leg=(items,x0,y,W)=>{let b='',lx=x0,ly=y;items.forEach(([c,t,o])=>{const w=t.length*6+24;if(lx+w>W-4&&lx>x0){lx=x0;ly+=15}
  b+='<rect x="'+lx+'" y="'+(ly-9)+'" width="11" height="11" rx="2" fill="'+(o==='out'?'none':c)+'"'+(o==='out'?' stroke="'+c+'" stroke-width="1.5"':'')+'/>'+T(lx+15,ly,t,{fs:10.5,fill:'var(--mute)'});lx+=w});return {b,h:ly-y+8}};
// ---- opening: lesson 0's request, its first 85 ms
on('pd-open',el=>{const O=PD.one,segs=[{kind:'http',ms:O.front+O.queue,label:'front end'},{kind:'prefill',ms:O.prefill,label:'prefill: 512 tokens'}];
  for(let i=0;i<5;i++)segs.push({kind:'decode',ms:O.tpot,label:i?'':'1 token'});
  INFWD.draw(el,'requestTimeline',{rows:[{label:'one request',segs}],max:85,unit:'ms',label:'The first 85 ms of one request on the desk'})});
// ---- sections 1 and 2: the two loops, drawn (4 prompt tokens, 4 answer tokens)
function grid(W,cache){const P=4,N=4,cols=P+N,narrow=W<480,l=narrow?66:96,top=22,c=Math.min(28,(W-l-16)/cols),g=3;let b='',y=top;
  b+=T(l,12,'positions 0 to 7, left to right',{fs:10.5,fill:'var(--mute)'});
  for(let s=0;s<N;s++){const len=P+s;b+=T(4,y+c*0.68,(s===0?(cache?'prefill':'pass 1'):(cache?'decode ':'pass ')+(s+1)),{fs:11,fill:'var(--mute)'});
    for(let j=0;j<=len;j++){const x=l+j*(c+g);
      if(j===len){b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(c)+'" height="'+r1(c)+'" rx="3" fill="none" stroke="var(--c3)" stroke-width="2" stroke-dasharray="3 2"/>'+T(r1(x+c/2),r1(y+c*0.68),'new',{fs:9,a:'middle',fill:'var(--c3)'});continue}
      const prompt=j<P,run=!cache||s===0||j===len-1,col=prompt?'var(--c1)':'var(--c2)';
      b+=run?'<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(c)+'" height="'+r1(c)+'" rx="3" fill="'+col+'" opacity=".9"/>':
        '<rect x="'+r1(x+1)+'" y="'+r1(y+1)+'" width="'+r1(c-2)+'" height="'+r1(c-2)+'" rx="3" fill="none" stroke="'+col+'" stroke-width="1.5"/>'}
    y+=c+g+4}
  const runN=cache?P+N-1:(P+P+1+P+2+P+3);
  b+=T(l,y+12,(cache?'positions run through the model: ':'positions run through the model: ')+runN,{fs:11.5,w:600});
  const L=leg(cache?[['var(--c1)','prompt, run'],['var(--c2)','answer token, run'],['var(--c1)','kept K and V, read','out'],['var(--c3)','token produced','out']]:
    [['var(--c1)','prompt token, run'],['var(--c2)','answer token, run'],['var(--c3)','token produced','out']],4,y+32,W);
  return RD.svg(W,y+32+L.h,b+L.b,cache?'With a KV cache: one prefill, then one position per step':'Without a cache: every pass runs every position')}
on('pd-grid-nc',(el,W)=>{el.innerHTML=grid(Math.min(W,520),false)});
on('pd-grid-kv',(el,W)=>{el.innerHTML=grid(Math.min(W,520),true)});
// ---- sections 1 and 2: the toy's step against the tokens so far
const toyS=(kv)=>{const s=[{name:'no cache',points:PD.toy.map(r=>[r[0],r[1]]),c:'var(--c2)'}];if(kv)s.push({name:'KV cache',points:PD.toy.map(r=>[r[0],r[2]]),c:'var(--c1)'});return s};
on('pd-toy-nc',el=>INFWD.draw(el,'latencyLoad',{xRange:[48,11000],yRange:[4,160],xLabel:'tokens so far, n (log scale)',yLabel:'ms per step (log scale)',series:toyS(false),label:'The toy server: one step without a cache'}));
on('pd-toy-kv',el=>INFWD.draw(el,'latencyLoad',{xRange:[48,11000],yRange:[4,160],xLabel:'tokens so far, n (log scale)',yLabel:'ms per step (log scale)',series:toyS(true),label:'The toy server: one step with and without the KV cache'}));
// ---- section 3: prefill against the prompt's length, with the step-cost rule
on('pd-pre-fig',el=>INFWD.draw(el,'latencyLoad',{xRange:[0.8,11000],yRange:[6,800],xLabel:'prompt tokens, n (log scale)',yLabel:'prefill, ms (log scale)',
  series:[{name:'measured prefill',points:PD.prefill.map(r=>[r[0],r[1]]),c:'var(--c1)'},
          {name:'rule: max(8.40 ms read, n × 0.059 ms)',points:[[0.8,PD.floor]].concat(PD.prefill.filter(r=>r[0]<PD.cross).map(r=>[r[0],r[2]]),[[PD.cross,PD.floor]],PD.prefill.filter(r=>r[0]>PD.cross).map(r=>[r[0],r[2]]),[[11000,11000*PD.ms_tok]]),c:'var(--c4)',dash:'6 4'}],
  marks:[{x:PD.cross,label:'cross ≈ '+Math.round(PD.cross)}],label:'Prefill time against prompt length on the desk'}));
// ---- section 4: where a decode step's 9.73 ms go
on('pd-dec-bar',(el,W)=>{const O=PD.one,tot=O.tpot,narrow=W<480,l=8,r=8,w=W-l-r,sx=v=>w*v/tot,read=PD.floor,cache=0.02,rest=tot-read-cache;let b='',y=8;
  const parts=[['var(--c1)',read,'read the weights, 8.40'],['var(--c5)',cache,'read the cache'],['var(--mute)',rest,'rest '+rest.toFixed(2)]];
  let x=l;parts.forEach(([c,v,lab])=>{const ww=Math.max(2,sx(v));b+='<rect x="'+r1(x)+'" y="'+y+'" width="'+r1(ww)+'" height="26" fill="'+c+'" opacity=".9"/>';
    if(ww>tw(lab))b+=T(r1(x+ww/2),y+17,lab,{fs:11,a:'middle',fill:'#fff',w:600});x+=ww});
  y+=26;b+='<line x1="'+l+'" x2="'+(l+w)+'" y1="'+(y+4)+'" y2="'+(y+4)+'" stroke="var(--line)"/>';
  [0,2,4,6,8,9.73].forEach(v=>{const xx=l+sx(v);b+='<line x1="'+r1(xx)+'" x2="'+r1(xx)+'" y1="'+(y+4)+'" y2="'+(y+8)+'" stroke="var(--mute)"/>'+T(r1(xx),y+20,v===9.73?'9.73 ms':String(v),{fs:10.5,a:v===0?'start':v===9.73?'end':'middle',fill:'var(--mute)'})});
  const L=leg([['var(--c1)','weights 8.40 ms'],['var(--c5)','cache 0.02 ms'],['var(--mute)','rest '+rest.toFixed(2)+' ms, not split']],l,y+40,W);
  el.innerHTML=RD.svg(W,y+40+L.h,b+L.b,'A decode step of 9.73 ms on the desk, by part')});
function tw(s){return String(s).length*6.2+8}
// ---- section 4: the step against the context
on('pd-ctx-fig',el=>{const C=PD.context,base=PD.tpot_c128;INFWD.draw(el,'latencyLoad',{yLog:false,xRange:[100,40000],yRange:[9,11.5],xLabel:'context, tokens in the cache (log scale)',yLabel:'ms per output token',
  series:[{name:'measured',points:C.map(r=>[r[0],r[1]]),c:'var(--c1)'},{name:'128-token step + extra cache read',points:C.map(r=>[r[0],base+r[5]]),c:'var(--c4)',dash:'6 4'}],
  label:'Time per output token against the context on the desk'})});
// ---- section 5: one token's cache in the 7B
on('pd-kv-shape',(el,W)=>{const narrow=W<480,l=narrow?40:58,top=24,L=28,H=4,cw=Math.min(9,(W-l-12)/(H*2*2+H)),rh=narrow?7:8;let b='';
  b+=T(l,14,'4 key-value heads per layer: K and V, 128 numbers each',{fs:10.5,fill:'var(--mute)'});
  for(let i=0;i<L;i++){const y=top+i*(rh+1.5);if(i%4===0||i===L-1)b+=T(l-6,y+rh-1,'L'+i,{fs:9,a:'end',fill:'var(--mute)'});
    for(let h=0;h<H;h++){const x=l+h*(cw*4+cw*0.9);b+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(cw*2-1)+'" height="'+rh+'" fill="var(--c1)" opacity=".85"/>'+
      '<rect x="'+r1(x+cw*2)+'" y="'+r1(y)+'" width="'+r1(cw*2-1)+'" height="'+rh+'" fill="var(--c2)" opacity=".85"/>'}}
  let y=top+L*(rh+1.5)+14;if(narrow){b+=T(4,y,'28 layers × 4 heads × (K + V)',{fs:11.5,w:600});y+=15;b+=T(4,y,'× 128 × 2 bytes = 57,344 B = 56 KiB',{fs:11.5,w:600})}else b+=T(l,y,'28 layers × 4 heads × (K + V) × 128 × 2 bytes = 57,344 B = 56 KiB',{fs:11.5,w:600});
  const Lg=leg([['var(--c1)','key (K)'],['var(--c2)','value (V)']],l,y+20,W);
  el.innerHTML=RD.svg(W,y+20+Lg.h,b+Lg.b,'The 7B keeps a key and a value for each of 4 heads in each of 28 layers')});
// ---- section 5: the card's memory
on('pd-mem',(el,W)=>{const l=8,r=8,w=W-l-r,max=PD.card_gib,sx=v=>w*v/max;let b='',y=18;
  b+=T(l,12,'RTX 5090 as vLLM sees it, '+PD.card_gib.toFixed(2)+' GiB; vLLM may use 90%: '+PD.budget_gib.toFixed(2)+' GiB',{fs:10.5,fill:'var(--mute)'});
  let x=l;[['var(--c4)',PD.weights_gib,'weights '+PD.weights_gib.toFixed(2)+' GiB'],['var(--mute)',PD.other_gib,''],['var(--c1)',PD.kv_gib,'KV room '+PD.kv_gib.toFixed(2)+' GiB']].forEach(([c,v,lab])=>{const ww=sx(v);
    b+='<rect x="'+r1(x)+'" y="'+y+'" width="'+r1(ww)+'" height="26" fill="'+c+'" opacity=".85"/>';if(lab&&ww>tw(lab))b+=T(r1(x+ww/2),y+17,lab,{fs:11,a:'middle',fill:'#fff',w:600});x+=ww});
  b+='<rect x="'+l+'" y="'+y+'" width="'+r1(w)+'" height="26" fill="none" stroke="var(--line)"/>';
  b+=T(l,y+42,'KV room: '+PD.kv_tokens.toLocaleString('en-US')+' tokens at 56 KiB',{fs:11,fill:'var(--ink)'});
  // demand rows, aligned with the KV room's start
  const k0=l+sx(PD.weights_gib+PD.other_gib),kw=sx(PD.kv_gib);y+=58;
  const rows=[['64 users × 4,096 tokens, GQA',PD.u64_gib,'var(--c2)'],['the same, one KV head per query head',PD.mha_gib,'var(--c5)']];
  rows.forEach(([lab,v,c])=>{b+=T(l,y+11,lab+': '+(v<50?v.toFixed(1):String(Math.round(v)))+' GiB',{fs:11,fill:'var(--ink)'});y+=16;
    const ww=Math.min(W-r-k0,kw*v/PD.kv_gib);b+='<rect x="'+r1(k0)+'" y="'+y+'" width="'+r1(ww)+'" height="16" fill="'+c+'" opacity=".85"/>';
    if(kw*v/PD.kv_gib>W-r-k0)b+=T(W-r-4,y+12,'cut off ▸',{fs:10,a:'end',fill:'#fff',w:600});y+=24});
  b+='<line x1="'+r1(k0+kw)+'" x2="'+r1(k0+kw)+'" y1="18" y2="'+y+'" stroke="var(--ink)" stroke-dasharray="3 3"/>'+T(r1(k0+kw-4),y+12,'room ends',{fs:10.5,a:'end',fill:'var(--ink)'});
  const Lg=leg([['var(--c4)','weights'],['var(--mute)','everything else '+PD.other_gib.toFixed(2)+' GiB'],['var(--c1)','KV cache room']],l,y+32,W);
  el.innerHTML=RD.svg(W,y+32+Lg.h,b+Lg.b,'The desk card\'s memory and what 64 long conversations need')});
// ---- section 6: TTFT, ITL and TPOT on one request (a drawing)
on('pd-met-fig',(el,W)=>{const l=12,r=12,w=W-l-r,ts=[0,3.2,4.1,5.0,7.4,8.3,9.2,10.1],max=10.6,sx=v=>l+w*v/max,y=40;let b='';
  b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+y+'" y2="'+y+'" stroke="var(--line)" stroke-width="1.5"/>';
  ts.forEach((t,i)=>{const x=sx(t);b+=(i?'<circle cx="'+r1(x)+'" cy="'+y+'" r="4.5" fill="var(--c1)"/>':'<line x1="'+r1(x)+'" x2="'+r1(x)+'" y1="'+(y-8)+'" y2="'+(y+8)+'" stroke="var(--ink)" stroke-width="2"/>')+
    T(r1(x),y+22,i===0?'t<tspan baseline-shift="sub" font-size="8">0</tspan> sent':'t<tspan baseline-shift="sub" font-size="8">'+(i===ts.length-1?'N':i)+'</tspan>',{fs:10.5,a:i===0?'start':i===ts.length-1?'end':'middle',fill:'var(--mute)'})});
  const br=(a,c,yy,lab,col)=>'<line x1="'+r1(sx(a))+'" x2="'+r1(sx(c))+'" y1="'+yy+'" y2="'+yy+'" stroke="'+col+'" stroke-width="3"/>'+T(r1((sx(a)+sx(c))/2),yy-5,lab,{fs:11,a:'middle',fill:col,w:600});
  b+=br(0,3.2,y-14,'TTFT','var(--c2)');
  for(let i=1;i<ts.length-1;i++)b+='<line x1="'+r1(sx(ts[i])+5)+'" x2="'+r1(sx(ts[i+1])-5)+'" y1="'+(y+38)+'" y2="'+(y+38)+'" stroke="var(--c4)" stroke-width="3"/>';
  b+=T(r1(sx(6.2)),y+54,'ITL: each gap (one long)',{fs:11,a:'middle',fill:'var(--c4)',w:600});
  const n=ts.length-2,avg=(ts[ts.length-1]-ts[1])/n;for(let i=0;i<n;i++){const a=ts[1]+i*avg;b+='<line x1="'+r1(sx(a)+3)+'" x2="'+r1(sx(a+avg)-3)+'" y1="'+(y+74)+'" y2="'+(y+74)+'" stroke="var(--c5)" stroke-width="3"/>'}
  b+=T(r1(sx(6.6)),y+90,'TPOT: the same span, evened out',{fs:11,a:'middle',fill:'var(--c5)',w:600});
  b+='<line x1="'+r1(sx(0))+'" x2="'+r1(sx(ts[ts.length-1]))+'" y1="'+(y+108)+'" y2="'+(y+108)+'" stroke="var(--ink)" stroke-width="2"/>'+T(r1(sx(5.3)),y+124,'E2E = TTFT + (N − 1) × TPOT',{fs:11,a:'middle',fill:'var(--ink)',w:600});
  el.innerHTML=RD.svg(W,y+132,b,'TTFT, ITL, TPOT and E2E on one streamed request')});
// ---- summary: the request to scale
on('pd-sum-tl',el=>{const O=PD.one;INFWD.draw(el,'requestTimeline',{rows:[{label:'one request',segs:[{kind:'http',ms:O.front+O.queue},{kind:'prefill',ms:O.prefill},{kind:'decode',ms:O.steps*O.tpot,steps:O.steps,label:'255 decode steps'}]}],hl:['prefill','decode'],unit:'s',label:'One request on the desk: prefill, then decode steps'})});
// ---- Advanced: the two sweeps in full
const fill=(id,rows)=>{const el=$(id);if(el)el.innerHTML=rows.map(r=>'<tr>'+r.map(v=>'<td class="n">'+v+'</td>').join('')+'</tr>').join('')};
fill('pd-a1-body',PD.prefill.map(r=>[r[0].toLocaleString('en-US'),r[1].toFixed(1),r[3].toFixed(1),r[2].toFixed(1),String(Math.round(r[4]))]));
fill('pd-a3-body',PD.context.map(r=>[r[0].toLocaleString('en-US'),r[1].toFixed(2),r[2].toFixed(2),r[3].toFixed(2),r[0]===128?'&ndash;':r[4].toFixed(2),r[0]===128?'&ndash;':r[5].toFixed(2)]));
// ---- section 6: one user's gaps at 64 users (static): 15 decode-only steps and one mixed step, from the sweep's measured
// median gap (PD.mix.dec) and p99 gap (PD.mix.mixed); the average over these 16 gaps against each gap
on('pd-mix-fig',(el,W)=>{const M=PD.mix,l=12,r=12,w=W-l-r,seq=[];for(let i=0;i<16;i++)seq.push(i===7?M.mixed:M.dec);
  const tot=seq.reduce((a,b)=>a+b,0),sx=v=>l+w*v/tot,avg=tot/seq.length;let b='',t=0,y=34;
  b+=T(l,14,'one user, 16 consecutive tokens (time runs right)',{fs:11,fill:'var(--mute)'});
  seq.forEach((d,i)=>{const x0=sx(t),x1=sx(t+d),mixed=d===M.mixed;
    b+='<rect x="'+r1(x0+0.5)+'" y="'+y+'" width="'+r1(Math.max(1,x1-x0-1))+'" height="22" rx="2" fill="'+(mixed?'var(--c2)':'var(--c1)')+'" opacity="'+(mixed?.9:.75)+'"/>';
    t+=d});
  const xm0=sx(7*M.dec),xm1=sx(7*M.dec+M.mixed);
  b+=T(r1((xm0+xm1)/2),y+15,'mixed step',{fs:10.5,a:'middle',fill:'#fff',w:600});
  b+=T(r1((xm0+xm1)/2),y+40,'64 decodes + about '+F(M.budget_prompt,0)+' prompt tokens: '+M.mixed+' ms (ITL p99)',{fs:10.5,a:'middle',fill:'var(--c2)',w:600});
  b+=T(l,y+58,'each blue step: 64 decodes only, '+M.dec.toFixed(1)+' ms (ITL median)',{fs:10.5,fill:'var(--c1)',w:600});
  const ya=y+82;for(let i=0;i<16;i++)b+='<line x1="'+r1(sx(i*avg)+1.5)+'" x2="'+r1(sx((i+1)*avg)-1.5)+'" y1="'+ya+'" y2="'+ya+'" stroke="var(--c5)" stroke-width="3"/>';
  b+=T(l,ya+17,'the same 16 gaps averaged: '+avg.toFixed(1)+' ms each (how TPOT sees them)',{fs:10.5,fill:'var(--c5)',w:600});
  el.innerHTML=RD.svg(W,ya+26,b,'One user\'s token gaps at 64 users: decode-only steps and one mixed step')});
})();
