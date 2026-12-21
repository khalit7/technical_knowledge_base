// ---- Lesson 5's figures: the desk card, token gaps with chunked prefill off and on, the budget trade-off, latency
// against offered load, goodput, the closed loop's first wave, coordinated omission, the summary timeline.
// Measured numbers come from window.SL (22_js_sl_data.js, written by src/code/l5_numbers.py); drawings from the world's INFWD
// where one fits (deskCard, tokenGaps, latencyLoad, requestTimeline) and a small scatter drawn here.
(function(){
if(!window.INFWD||!window.SL)return;
const $=id=>document.getElementById(id),F=INFWD.fmt;
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
on('sl-desk',el=>INFWD.draw(el,'deskCard',{}));
// ---- sections 1 and 2: six chat streams, documents arriving
function gaps(el,mode){const G=SL.gaps[mode],t0=4900,t1=6010;
  INFWD.draw(el,'tokenGaps',{streams:G.streams.map((t,i)=>({label:'chat '+(i+1),t:t.filter(x=>x>=t0&&x<=t1)})),range:[t0,t1],threshold:50,
    marks:[{t:G.docs[0][0],label:'document sent'},{t:G.docs[0][1],label:'its first token'}],label:'Chat token arrivals, chunked prefill '+mode})}
on('sl-gaps-off',el=>gaps(el,'off'));
on('sl-gaps-on',el=>gaps(el,'on'));
// ---- section 3: the budget trade-off
on('sl-budget-svg',el=>{const B=SL.budget.filter(r=>!r[4]),off=SL.budget.find(r=>r[4]);
  INFWD.draw(el,'latencyLoad',{xRange:[400,20000],yRange:[8,3000],xLabel:'token budget per step (log scale)',yLabel:'ms (log scale)',
    series:[{name:'chat: longest gap',points:B.map(r=>[r[0],r[1]]),c:'var(--bad)',labels:B.map(r=>F(r[1],0))},
            {name:'chat: p99 gap',points:B.map(r=>[r[0],r[2]]),c:'var(--c1)'},
            {name:'document: first token',points:B.map(r=>[r[0],r[3]]),c:'var(--c4)',labels:B.map(r=>F(r[3],0))},
            {name:'chunking off',points:off?[[16384,off[1]]]:[],c:'var(--mute)',labels:off?['off: '+F(off[1],0)]:[]}],
    marks:[{x:2048,label:'default 2,048'}],label:'Longest stall against the document\'s first token, by budget'})});
// ---- section 5: time per output token against the rate, the 30 ms target
on('sl-tpot-svg',el=>{const O=SL.open;
  INFWD.draw(el,'latencyLoad',{xLog:false,yLog:false,xRange:[0,19],yRange:[0,80],xLabel:'requests/s (Poisson)',yLabel:'time per output token, ms',height:RD.width(el)<520?220:240,
    series:[{name:'p99',points:O.map(r=>[r[0],r[4]]),c:'var(--bad)'},{name:'median',points:O.map(r=>[r[0],r[3]]),c:'var(--c1)'}],
    target:{y:SL.target.tpot_ms,label:'target, '+F(SL.target.tpot_ms)+' ms'},label:'Time per output token against the arrival rate'})});
// ---- section 6: latency against offered load (open loop)
on('sl-knee-svg',el=>{const O=SL.open;
  INFWD.draw(el,'latencyLoad',{xLog:false,xRange:[0,19],yRange:[30,30000],xLabel:'requests/s sent',yLabel:'first token, ms (log scale)',
    series:[{name:'p99',points:O.map(r=>[r[0],r[2]]),c:'var(--bad)',labels:O.map(r=>r[0]>=16?F(r[2],0):'')},
            {name:'median',points:O.map(r=>[r[0],r[1]]),c:'var(--c1)'},
            {name:'p99, evenly spaced',points:(SL.even||[]).map(r=>[r[0],r[2]]),c:'var(--mute)',dash:'5 4'}],
    target:{y:SL.target.ttft_ms,label:'target, '+F(SL.target.ttft_ms)+' ms'},
    marks:[{x:14,label:'14'},{x:16.1,label:'16.1'}],label:'First token against the arrival rate'})});
// ---- section 8: goodput
on('sl-good-svg',el=>{const O=SL.open;
  INFWD.draw(el,'latencyLoad',{xLog:false,yLog:false,xRange:[0,19],yRange:[0,16],xLabel:'requests/s sent (Poisson)',yLabel:'requests/s',
    series:[{name:'throughput (completed)',points:O.map(r=>[r[0],r[5]]),c:'var(--c1)'},
            {name:'goodput, 500 ms and 30 ms',points:O.map(r=>[r[0],r[6]]),c:'var(--good)',labels:O.map(r=>r[0]>=12&&r[0]<=15?(Math.round(r[6]*10)/10).toFixed(1):'')},
            {name:'goodput, 2 s and 100 ms',points:O.map(r=>[r[0],r[9]]),c:'var(--mute)',dash:'5 4'}],
    label:'Requests served against requests that met the targets'})});
// ---- a scatter of requests: x = send time (s), y = latency (ms, log); optional shaded band
function scatter(el,o){const W=RD.width(el),narrow=W<520,H=o.height||(narrow?220:250),pl=narrow?44:52,pr=10,pt=10,pb=34;
  const X=v=>pl+(v-o.x[0])/(o.x[1]-o.x[0])*(W-pl-pr),ly=Math.log10,Y=v=>pt+(1-(ly(Math.max(v,o.y[0]))-ly(o.y[0]))/(ly(o.y[1])-ly(o.y[0])))*(H-pt-pb);
  let s=`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${o.label}">`;
  if(o.band)s+=`<rect x="${X(o.band[0])}" y="${pt}" width="${Math.max(2,X(o.band[1])-X(o.band[0]))}" height="${H-pt-pb}" fill="var(--bad)" opacity=".12"/><text x="${X(o.band[0])+3}" y="${pt+12}" font-size="11.5" fill="var(--bad)">${o.bandLabel||''}</text>`;
  for(const v of o.yt){s+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)" stroke-width=".6"/><text x="${pl-4}" y="${Y(v)+4}" font-size="11" text-anchor="end" fill="var(--mute)">${v>=1000?F(v/1000)+' s':F(v)+' ms'}</text>`}
  const xt=o.xt||[0,1,2,3,4].map(i=>o.x[0]+(o.x[1]-o.x[0])*i/4);for(const v of xt){if(narrow&&o.xtNarrow&&!o.xtNarrow.includes(v))continue;s+=`<text x="${X(v)}" y="${H-pb+14}" font-size="11" text-anchor="middle" fill="var(--mute)">${F(v,0)}</text>`}
  s+=`<text x="${(pl+W-pr)/2}" y="${H-4}" font-size="11.5" text-anchor="middle" fill="var(--mute)">${o.xLabel}</text>`;
  if(o.line)s+=`<line x1="${pl}" x2="${W-pr}" y1="${Y(o.line.y)}" y2="${Y(o.line.y)}" stroke="var(--ink)" stroke-dasharray="5 4" stroke-width="1"/><text x="${W-pr-2}" y="${Y(o.line.y)-4}" font-size="11.5" text-anchor="end" fill="var(--ink)">${o.line.label}</text>`;
  for(const p of o.pts){if(p[0]<o.x[0]||p[0]>o.x[1])continue;const hot=o.hot&&p[1]>o.hot;s+=`<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="${hot?2.6:1.7}" fill="${hot?'var(--bad)':o.c||'var(--c1)'}" opacity="${hot?.9:.45}"/>`}
  el.innerHTML=s+'</svg>'}
on('sl-wave-svg',el=>{if(!SL.wave)return;scatter(el,{pts:SL.wave,x:[0,40],xt:[0,5,10,15,20,25,30,35,40],xtNarrow:[0,10,20,30,40],y:[50,5000],yt:[50,100,300,1000,3000],hot:1000,
  line:{y:1000,label:'1 s'},xLabel:'when the request was sent (s from the start)',label:'Closed loop at 64 users: first token of every request'})});
function co(el,k){if(!SL.co)return;const st=SL.co_stall[k==='closed'?0:1];
  scatter(el,{pts:SL.co[k],x:[0,105],y:[100,10000],yt:[100,300,1000,3000,10000],hot:1000,band:st,bandLabel:'3 s pause',xt:[0,15,30,45,60,75,90,105],xtNarrow:[0,30,60,90],
    line:{y:1000,label:'1 s'},xLabel:'when the request was sent (s)',label:'Each request\'s end-to-end time, '+k+' loop',height:RD.width(el)<520?170:190})}
on('sl-co-closed',el=>co(el,'closed'));
on('sl-co-open',el=>co(el,'open'));
// ---- summary: one request's life, the parts this lesson is about lit
on('sl-tl',el=>{const O=SL.open,g=k=>O.find(r=>r[0]===k);const row=(k,lab)=>{const r=g(k);return{label:lab,segs:[{kind:k>16?'queue':'prefill',ms:r[1],label:'first token '+(r[1]>=1000?F(r[1]/1000,1)+' s':F(r[1],0)+' ms')},{kind:'decode',ms:255*r[3],label:'255 tokens at '+F(r[3],1)+' ms'}]}};
  INFWD.draw(el,'requestTimeline',{rows:[row(2,'2 requests/s'),row(12,'12 requests/s'),row(18,'18 requests/s (overload)')],
  hl:['queue','prefill','decode'],unit:'ms',label:'One chat request at three arrival rates'})});
})();
