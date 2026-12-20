// ---- Lesson 0 (Reading tab): the figures. Data: window.L0D (22_js_l0_data.js, written by src/lesson0/make_l0_data.py);
// shared figures drawn by window.INFWD (the course's world/world_draw.js).
(function(){
const D=window.L0D,H=window.INFWD;if(!D||!H)return;
const el=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r1=x=>Math.round(x*10)/10;
const fmt=H.fmt;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+esc(s)+'</text>'};
const svg=(w,h,b,label)=>'<svg class="infwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+esc(label)+'">'+b+'</svg>';
const tw=(s,fs)=>String(s).length*(fs||12)*0.56;
const O=D.one,N=D.naive,TR=D.trace;

// the desk card (section 1): the one-user number is the canonical run's 9.73 ms (vllm.one), not the card's default
function card(){const e=el('l0-desk');if(!e)return;H.draw(e,'deskCard',{card:{tpot_c1:O.tpot},foot:'One user: vllm.one (512 prompt tokens, 256 answer tokens). Many users: the sweep at 256 users. KV cache: the room vLLM leaves for what it keeps per token (lessons 1 and 4). Medians of 3 repeats, rough.'})}

// the desk's request as timeline segments, clipped at max (ms)
function deskRow(max,label){const segs=[{kind:'http',ms:O.front,label:'front end'},{kind:'queue',ms:O.queue},{kind:'prefill',ms:O.prefill,label:'prefill '+fmt(O.prefill,1)+' ms'}];
  let t=O.ttft;const clip=O.decode>max-t,n=clip?Math.max(1,Math.floor((max-t)/O.tpot)):255,dec=clip?n*O.tpot:O.decode;
  segs.push({kind:'decode',ms:dec,steps:n,label:clip?n+' steps of '+fmt(O.tpot,2)+' ms':'255 decode steps of '+fmt(O.tpot,2)+' ms'});t+=dec;
  return {label:label||'the desk',segs}}
function streamRow(max){const clip=O.decode>max-O.ttft,n=clip?Math.max(1,Math.floor((max-O.ttft)/O.tpot)):255;return {label:'tokens reach the client',start:O.ttft,segs:[{kind:'stream',ms:clip?n*O.tpot:O.decode,label:'one event per token'}]}}
function naiveRow(max){const t=N.ttft,clip=N.e2e-N.ttft>max-t,n=clip?Math.max(1,Math.floor((max-t)/N.tpot)):255,dec=clip?n*N.tpot:N.e2e-N.ttft;
  return {label:'plain generate()',segs:[{kind:'prefill',ms:t,label:'first token '+fmt(t,1)+' ms'},{kind:'decode',ms:dec,steps:n,label:clip?n+' steps of '+fmt(N.tpot,1)+' ms':'255 steps of '+fmt(N.tpot,1)+' ms'}]}}

// 1. the request's trip, one step per part (section 1)
const TRIP=[{z:0,hl:[]},{z:1,hl:['http']},{z:1,hl:['http']},{z:1,hl:['queue']},{z:1,hl:['prefill']},{z:0,hl:['decode']},{z:0,hl:['stream']},{z:0,hl:['decode','stream']}];
function tripDraw(i){const f=el('l0-trip');if(!f)return;const s=TRIP[i],max=s.z?95:O.e2e+10;
  H.draw(f,'requestTimeline',{rows:[deskRow(max,'server'),streamRow(max)],hl:s.hl,max,unit:'ms',label:'One request to the desk, step '+(i+1)})}
const trip=el('l0-trip-card')?RD.anim({card:'l0-trip-card',ctl:'l0-trip-ctl',n:TRIP.length,ms:4200,label:'Step',list:'sx-l0-trip',draw:tripDraw}):null;

// 2. tokens: message, template, pieces (section 2)
function toks(){const f=el('l0-tokfig');if(!f)return;
  const show=p=>p.replace(/^Ġ/,'␣').replace(/Ċ/g,'↵');
  const sp=p=>/^<\|.*\|>$/.test(p);let user=false,h='';
  h+='<p class="small"><b>The client sent</b></p><pre class="l0-code">{"role": "user", "content": "'+esc(TR.prompt)+'"}</pre>';
  h+='<p class="small"><b>After the chat template</b> (text)</p><pre class="l0-code">'+esc(TR.template).replace(/&lt;\|im_(start|end)\|&gt;/g,m=>'<span class="k">'+m+'</span>').replace(esc(TR.prompt),'<span class="u">'+esc(TR.prompt)+'</span>')+'</pre>';
  h+='<p class="small"><b>The '+TR.prompt_tokens+' tokens the model receives</b> (piece and id)</p><div class="l0-tok">';
  TR.pieces.forEach((p,i)=>{if(p==='user')user=true;const isU=user&&i>=24&&i<=33;h+='<span class="'+(sp(p)?'sp':isU?'us':'')+'" title="id '+TR.ids[i]+'">'+esc(show(p))+'<sub style="opacity:.55;font-size:9px"> '+TR.ids[i]+'</sub></span>'});
  f.innerHTML=h+'</div>'}

// 3. prefill zoom (section 3) and the whole request (section 4)
function pf(){const f=el('l0-pf');if(f)H.draw(f,'requestTimeline',{rows:[deskRow(60),naiveRow(60)],max:60,unit:'ms',label:'The first 60 ms of one request on both servers'})}
function dec(){const f=el('l0-dec');if(f)H.draw(f,'requestTimeline',{rows:[deskRow(N.e2e+20),naiveRow(N.e2e+20)],max:N.e2e+20,unit:'s',label:'The whole request on both servers'})}

// 4. SSE events and token arrivals (section 5)
function sse(){const e=el('l0-sse');if(!e)return;
  const short=s=>{if(s==='[DONE]')return 'data: [DONE]';let j;try{j=JSON.parse(s)}catch(_){return 'data: '+s}
    j.id='chatcmpl-…';delete j.created;delete j.model;['prompt_token_ids','prompt_text','kv_transfer_params','system_fingerprint'].forEach(k=>delete j[k]);
    (j.choices||[]).forEach(c=>{['token_ids','stop_reason','weight_versions'].forEach(k=>delete c[k]);if(c.logprobs&&c.logprobs.content)c.logprobs.content.forEach(x=>{delete x.bytes;delete x.top_logprobs;x.logprob=+x.logprob.toPrecision(2)})});
    return 'data: '+JSON.stringify(j)};
  const a=TR.raw_first.slice(0,3).map(short),b=TR.raw_last.map(short);
  e.innerHTML=esc(a.join('\n\n')+'\n\n  … '+(TR.desk.tokens-3)+' more events, one per token …\n\n'+b.join('\n\n'))}
function gaps(){const f=el('l0-gaps');if(!f)return;const t=TR.desk.chunk_ms;
  H.draw(f,'tokenGaps',{streams:[{label:'the desk',t}],range:[0,Math.ceil(t[t.length-1]/100)*100],threshold:50,label:'When each token of the polar-bear answer arrived'})}

// 5. floors (section 6): horizontal bars, ms per token
function floor(){const f=el('l0-floorfig');if(!f)return;const w=W(f),narrow=w<520,pad=8,labW=narrow?0:170,x0=pad+labW,x1=w-pad-40;
  // 2 FLOPs per multiplied weight and 2 bytes per weight (bf16): the FLOPs equal the bytes
  const comp=D.desk.multiplied_gb*1e9/(D.desk.matmul_tflops*1e12)*1e3,fr=v=>Math.round(D.desk.floor_ms/v*100);
  const rows=[{l:'arithmetic floor (calculated)',v:comp,c:'var(--c2)',t:fmt(comp,3)+' ms (14.1 billion FLOPs)'},{l:'memory floor (calculated)',v:D.desk.floor_ms,c:'var(--c4)',t:fmt(D.desk.floor_ms,2)+' ms'},
    {l:'the desk, vLLM (measured)',v:O.tpot,c:'var(--c1)',t:fmt(O.tpot,2)+' ms, '+fr(O.tpot)+'% of the floor\'s speed'},{l:'plain generate() (measured)',v:N.tpot,c:'var(--c3)',t:fmt(N.tpot,1)+' ms, '+fr(N.tpot)+'%'}];
  const max=13,sx=v=>x0+(x1-x0)*v/max;let y=pad,b='';
  rows.forEach(r=>{if(narrow){b+=T(pad,y+10,r.l,{fs:11.5,w:600});y+=14}else b+=T(x0-8,y+15,r.l,{fs:12,a:'end',w:600});
    b+='<rect x="'+x0+'" y="'+r1(y)+'" width="'+r1(Math.max(2,sx(r.v)-x0))+'" height="20" rx="3" fill="'+r.c+'" opacity="0.88"/>';
    const tx=sx(r.v)+6,inside=tx+tw(r.t,11)>w-pad;b+=T(inside?sx(r.v)-6:tx,y+14,r.t,{fs:11,a:inside?'end':'start',fill:inside?'#fff':'var(--ink)',w:600});y+=28});
  b+='<line x1="'+r1(sx(D.desk.floor_ms))+'" x2="'+r1(sx(D.desk.floor_ms))+'" y1="'+pad+'" y2="'+r1(y)+'" stroke="var(--c4)" stroke-dasharray="4 3"/>';
  [0,2,4,6,8,10,12].forEach(v=>{b+=T(sx(v),y+12,String(v),{fs:10.5,a:'middle',fill:'var(--mute)'})});b+=T(x1,y+26,'ms per answer token',{fs:10.5,a:'end',fill:'var(--mute)'});
  f.innerHTML=svg(w,y+32,b,'Time per token against the arithmetic and memory floors')}

// 6. two users (section 7)
function two(){const f=el('l0-two');if(!f)return;const A=D.two.naive.A,B=D.two.naive.B,dA=D.two.desk.A,dB=D.two.desk.B,max=B.sent+B.e2e+50;
  const nr=[{label:'naive: A',start:A.sent,segs:[{kind:'prefill',ms:A.ttft},{kind:'decode',ms:A.e2e-A.ttft,label:'A\'s answer, '+fmt(A.tpot,1)+' ms a token'}]},
    {label:'naive: B',start:B.sent,segs:[{kind:'queue',ms:B.wait,label:'B waits '+fmt(B.wait/1000,2)+' s'},{kind:'prefill',ms:B.ttft-B.wait},{kind:'decode',ms:B.e2e-B.ttft,label:'B\'s answer'}]},
    {label:'desk: A',start:dA.sent,segs:[{kind:'prefill',ms:dA.ttft},{kind:'decode',ms:dA.e2e-dA.ttft,label:fmt(dA.tpot,2)+' ms a token'}]},
    {label:'desk: B',start:dB.sent,segs:[{kind:'prefill',ms:dB.ttft},{kind:'decode',ms:dB.e2e-dB.ttft,label:fmt(dB.tpot,2)+' ms a token'}]}];
  H.draw(f,'requestTimeline',{rows:nr,max,unit:'s',label:'Two users on the naive server and on the desk'})}

// one engine step with two requests (section 7): A's newest token (decode) and B's 512 prompt tokens (prefill) in one forward pass
function step(){const f=el('l0-step');if(!f)return;const w=W(f),pad=8,narrow=w<520,gb=D.desk.multiplied_gb;
  const bx=pad,bw=w-2*pad,wh=34,y0=pad;let b='';
  b+='<rect x="'+bx+'" y="'+y0+'" width="'+bw+'" height="'+wh+'" rx="6" fill="var(--c4)" opacity="0.18" stroke="var(--c4)"/>';
  b+=T(bx+bw/2,y0+21,'the weights: '+fmt(gb,2)+' GB, read once for every row',{a:'middle',fs:narrow?11:12,w:600});
  const kvW=narrow?0:170,rx=bx,rw=bw-kvW-(narrow?0:12),ya=y0+wh+18,ha=14,yb=ya+ha+10,hb=narrow?92:110;
  b+=T(rx,ya-5,'one forward pass: its rows',{fs:11,fill:'var(--mute)'});
  b+='<rect x="'+rx+'" y="'+ya+'" width="'+rw+'" height="'+ha+'" rx="3" fill="var(--c1)"/>';
  b+=T(rx+6,ya+11,'A: 1 row, its newest token (decode)',{fs:11,fill:'#fff',w:600});
  b+='<rect x="'+rx+'" y="'+yb+'" width="'+rw+'" height="'+hb+'" rx="3" fill="var(--c2)"/>';
  b+=T(rx+6,yb+18,'B: 512 rows, its whole prompt (prefill)',{fs:11,fill:'#fff',w:600});
  b+=T(rx+6,yb+34,'they write B\'s keys and values',{fs:11,fill:'#fff'});
  if(!narrow){const kx=rx+rw+12;
    b+='<rect x="'+kx+'" y="'+(ya-3)+'" width="'+kvW+'" height="'+(ha+6)+'" rx="4" fill="none" stroke="var(--c1)"/>'+T(kx+6,ya+10,'A\'s kept keys and values',{fs:11});
    b+='<rect x="'+kx+'" y="'+yb+'" width="'+kvW+'" height="'+hb+'" rx="4" fill="none" stroke="var(--c2)"/>'+T(kx+6,yb+18,'B\'s keys and values',{fs:11})+T(kx+6,yb+34,'(new, kept for its',{fs:11})+T(kx+6,yb+50,'decode steps)',{fs:11});}
  const h=yb+hb+pad;
  f.innerHTML=svg(w,h,b,'One engine step: one forward pass whose rows are A\'s newest token and B\'s 512 prompt tokens, the weights read once')}

// 7. static batch of 8 (section 8)
function st8(){const f=el('l0-st8');if(!f)return;const S=D.static8,L=Math.max(...S.olens),step=S.e2e/L;
  const rows=S.olens.map((n,i)=>({label:'request '+(i+1)+' ('+n+')',segs:[{kind:'decode',ms:n*step,label:n>=60?n+' tokens':''},{kind:'idle',ms:(L-n)*step}]}));
  H.draw(f,'requestTimeline',{rows,max:S.e2e,unit:'s',label:'A static batch of 8 requests'})}

// 8. throughput against users (section 9)
function sweep(){const f=el('l0-sweep');if(!f)return;const P=D.sweep.points;
  H.draw(f,'latencyLoad',{series:[{name:'output tokens per second',points:P.map(p=>[p[0],p[1]]),labels:P.map(p=>fmt(p[2],1)+' ms')}],
    marks:[{x:256,label:'cap: 256 requests per step'}],xLabel:'users at once (log scale)',yLabel:'tokens per second (log)',yRange:[60,9000],label:'Throughput against users on the desk'})}

// summary figure: the whole request again, nothing lit
function sum(){const f=el('l0-sumfig');if(f)H.draw(f,'requestTimeline',{rows:[deskRow(O.e2e+10,'one request')],max:O.e2e+10,unit:'ms',label:'One request on the desk'})}

const all=()=>{card();toks();pf();dec();sse();gaps();floor();two();step();st8();sweep();sum()};
RD.onRender(all,'t-read');RD.onResize(()=>{all();if(trip)trip.redraw()},'t-read');
})();
