// ---- Lesson 2's figures. Measured numbers come from window.L2 (22_js_l2_data.js, written by src/code/l2_numbers.py);
// the summary's timeline from the world's INFW_FIG and INFWD. Each figure states its setup in the HTML above it.
(function(){
const $=id=>document.getElementById(id),F=INFWD.fmt;
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const width=el=>Math.max(260,Math.min(640,Math.floor(el.clientWidth||(el.parentNode&&el.parentNode.clientWidth)||560)));
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
// a token's text made visible: a leading space as a open box, line breaks as arrows
const vis=s=>s==null?'':esc(String(s).replace(/\r/g,'\u240d').replace(/\n/g,'\u21b5').replace(/^ /,'\u2423'));
const pct=(p,d)=>{const v=100*p;return (d!=null?v.toFixed(d):v>=10?v.toFixed(1):v>=1?v.toFixed(2):v>=0.01?v.toFixed(3):v.toExponential(1))+'%'};
const T=RD.t;
window.SD_FIG=window.SD_FIG||{};

// horizontal bars: rows [{label, v (0..1 of max), text, c, op, bold}]
function hbars(rows,W,o){o=o||{};const lw=o.lw||(W<420?92:120),vw=o.vw||64,rh=o.rh||20,top=o.top||4;let b='';
  rows.forEach((r,i)=>{const y=top+i*rh,bw=Math.max(0,(W-lw-vw-8)*Math.min(1,r.v));
    b+=T(lw-6,y+rh*0.68,r.label,{a:'end',fs:11.5,w:r.bold?700:null,fill:r.lc||null});
    b+='<rect x="'+lw+'" y="'+(y+3)+'" width="'+(W-lw-vw-8).toFixed(1)+'" height="'+(rh-6)+'" fill="var(--soft)" opacity=".6"/>';
    if(bw>0)b+='<rect x="'+lw+'" y="'+(y+3)+'" width="'+Math.max(1.5,bw).toFixed(1)+'" height="'+(rh-6)+'" fill="'+(r.c||'var(--c1)')+'" opacity="'+(r.op==null?0.9:r.op)+'"/>';
    b+=T(W-vw+2,y+rh*0.68,r.text,{fs:11.5,fill:r.tc||'var(--ink)',w:r.bold?700:null})});
  return {svg:b,h:top+rows.length*rh+4}}

// ---- opening: the end of one decode step, as this lesson's ideas in vLLM's order
on('sd-map',el=>{const W=width(el),items=[
  [1,'Logits and softmax','the 7B\u2019s last layer scores all 152,064 rows'],
  [6,'Grammar mask','tokens that break the schema: \u2212\u221e'],
  [5,'Logit processors, penalties','bias added, repeats penalised'],
  [3,'Temperature','every logit \u00f7 T'],
  [4,'Min-p, top-k, top-p','the tail cut, the rest renormalised'],
  [2,'Greedy or sampling','argmax, or a seeded random draw'],
  [7,'Stop conditions','end token, stop id, max_tokens'],
  [8,'Incremental detokenization','ids to complete text, then streamed'],
  [9,'Batch invariance','same logits whatever the batch?']];
  const bh=38,gap=12,l=6,bw=W-12;let b='';
  items.forEach((it,i)=>{const y=6+i*(bh+gap),last=i===items.length-1,c=last?'var(--c4)':'var(--acc)';
    b+='<rect x="'+l+'" y="'+y+'" width="'+bw+'" height="'+bh+'" rx="8" fill="var(--card)" stroke="'+c+'" stroke-width="1.3"'+(last?' stroke-dasharray="5 4"':'')+'/>';
    b+='<circle cx="'+(l+18)+'" cy="'+(y+bh/2)+'" r="11" fill="'+c+'"/>'+T(l+18,y+bh/2+4,String(it[0]),{a:'middle',fs:12,fill:'#fff',w:700});
    b+=T(l+36,y+15,it[1],{fs:12.5,w:700})+T(l+36,y+30,it[2],{fs:11,fill:'var(--mute)'});
    if(i<items.length-2)b+='<path d="M'+(l+18)+' '+(y+bh+1)+' v'+(gap-3)+'" stroke="var(--mute)" stroke-width="1.3"/><path d="M'+(l+14)+' '+(y+bh+gap-6)+' l4 4 l4 -4" fill="none" stroke="var(--mute)" stroke-width="1.3"/>'});
  const H=6+items.length*(bh+gap);
  el.innerHTML=RD.svg(W,H,b,'The end of one decode step: logits, mask, processors, temperature, truncation, choice, stop check, detokenizing; and batch invariance')});

// ---- section 6: the grammar mask, step by step; and the first step without and with it
let maskMode='mask';
function maskDraw(el){const M=L2.mask,W=width(el),cap=$('sd-mask-cap');
  if(maskMode==='mask'){const n=M.allowed.length,l=W<420?38:46,r=6,top=10,ph=170,bot=W<420?70:62,cw=(W-l-r)/n,V=152064;
    const ly=v=>top+ph-ph*Math.log10(v)/Math.log10(V);let b='';
    [1,10,100,1000,10000,152064].forEach(v=>{const y=ly(v);b+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--line)"/>'+T(l-4,y+4,v===152064?'152k':F(v),{a:'end',fs:10,fill:'var(--mute)'})});
    M.allowed.forEach((a,i)=>{const x=l+i*cw,y=ly(Math.max(1,a)),h=top+ph-y,str=a>100000;
      b+='<rect x="'+(x+1.5).toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(2,cw-3).toFixed(1)+'" height="'+Math.max(2,h).toFixed(1)+'" fill="'+(str?'var(--c2)':'var(--c1)')+'"/>';
      if(cw>=17)b+=T((x+cw/2).toFixed(1),(y-3).toFixed(1),a>=1000?Math.round(a/1000)+'k':String(a),{a:'middle',fs:9.5,fill:'var(--mute)'});
      const tx=x+cw/2,ty=top+ph+8;b+='<text x="'+tx.toFixed(1)+'" y="'+ty+'" font-size="10.5" text-anchor="end" transform="rotate(-60 '+tx.toFixed(1)+' '+ty+')">'+vis(M.pieces[i])+'</text>'});
    el.innerHTML=RD.svg(W,top+ph+bot,b,'Tokens the grammar allows at each of 19 steps, log scale');
    if(cap)cap.textContent='Blue: steps where the grammar allows a few tokens (7, 425, 4, 19, 822, ... 1); orange: inside the string "Maria Lopez", where it allows 147,124 of 152,064. Labels under the bars: the token chosen at each step (\u2423 a leading space, \u21b5 a line break).';
  }else{const free=M.free_first.slice(0,4),con=M.model[0];let rows=[{label:'Without the mask',v:0,text:'',bold:true}];
    free.forEach(([s,p])=>rows.push({label:vis(s),v:p,text:pct(p),c:'var(--mute)'}));
    rows.push({label:'With the mask',v:0,text:'',bold:true});
    con.forEach(([s,p])=>rows.push({label:vis(s),v:p,text:pct(p),c:'var(--c1)'}));
    const hb=hbars(rows,W,{});el.innerHTML=RD.svg(W,hb.h,hb.svg,'First token of the extraction answer without and with the grammar mask');
    if(cap)cap.textContent='The model\u2019s probabilities for the first token. Without the mask, three backticks (the Markdown fence) at 99.71%. With it, only 7 opening braces are allowed; they held about 0.0035% of the probability, and renormalised the brace with a line break gets 99.57%. Top 3 of each shown.'}}
on('sd-mask-svg',maskDraw);
{const m=$('sd-mask-m');if(m)RD.seg(m,v=>{maskMode=v;maskDraw($('sd-mask-svg'))})}

// ---- section 7: where each stop condition cut the answer (scale 0..60 tokens; the full answer runs off the scale)
on('sd-stop-svg',el=>{const W=width(el),S=L2.stops,rows=[['Nothing added (end token)',L2.polar_len,'engine'],['stop_token_ids [" fur"]',S.stop_fur_id[0],'engine'],
    ['max_tokens 30',S.max30[0],'engine'],['stop ["Arctic"]',S.stop_arctic[0],'text']];
  const lw=W<420?146:170,fl=W<420?10:11,r=40,top=8,rh=26,X=60,sx=v=>lw+(W-lw-r)*Math.min(v,X)/X;let b='';
  [0,10,20,30,40,50,60].forEach(v=>{const x=sx(v);b+='<line x1="'+x+'" x2="'+x+'" y1="'+top+'" y2="'+(top+rows.length*rh)+'" stroke="var(--line)"/>'+T(x,top+rows.length*rh+13,String(v),{a:'middle',fs:10,fill:'var(--mute)'})});
  rows.forEach(([lab,n,k],i)=>{const y=top+i*rh,c=k==='text'?'var(--c2)':'var(--c1)';
    b+=T(lw-6,y+rh*0.62,lab,{a:'end',fs:fl});
    b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+(sx(n)-lw).toFixed(1)+'" height="'+(rh-10)+'" fill="'+c+'" opacity=".9"/>';
    b+=T(Math.min(sx(n)+4,W-r+2),y+rh*0.62,n>X?n+' \u2192':String(n),{fs:11,w:700})});
  b+=T(lw,top+rows.length*rh+27,'answer tokens (the first 60 of 359)',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,top+rows.length*rh+32,b,'Where each stop condition ended the polar-bear answer')});

// ---- section 8: the 13 tokens, decoded alone and incrementally
on('sd-detok-t',el=>{if(el.dataset.done)return;const t=L2.detok[0].tokens;
  let h='<table class="dl-t sd-bytes"><tr><th>Id</th><th>Bytes</th><th>Alone</th><th>Sent</th></tr>';
  t.forEach(r=>{const sent=r.stream==null;h+='<tr><td>'+r.id+'</td><td>'+r.bytes+'</td><td>'+vis(r.alone)+'</td><td class="'+(sent?'no':'ok')+'">'+(sent?'\u2013':vis(r.stream.replace('\u200d','\u200d(joiner)')))+'</td></tr>'});
  el.innerHTML=h+'</table>';el.dataset.done=1});

// ---- section 9: where each of the 16 greedy answers first changed, default against batch-invariant
let detMode='def';
function detDraw(el){const W=width(el),bi=detMode==='bi',lens=bi?L2.detbi_len:L2.det_len,cap=$('sd-det-cap');
  const runs=[['together16','16 at once','circle','var(--c2)'],['batch64_1','among 64','tri','var(--c4)'],['batch64_2','among 64, again','sq','var(--c5)']];
  const l=28,r=10,top=26,rh=15,X=256,sx=v=>l+(W-l-r)*v/X;let b='';
  // legend
  let lx=l;runs.forEach(([k,lab,sh,c])=>{b+=mark(sh,lx+5,12,c)+T(lx+13,16,lab,{fs:10.5});lx+=W<420?84:118});
  [0,64,128,192,256].forEach(v=>{const x=sx(v);b+='<line x1="'+x+'" x2="'+x+'" y1="'+top+'" y2="'+(top+16*rh)+'" stroke="var(--line)"/>'+T(x,top+16*rh+13,String(v),{a:'middle',fs:10,fill:'var(--mute)'})});
  lens.forEach((n,i)=>{const y=top+i*rh;b+=T(l-5,y+rh*0.72,String(i+1),{a:'end',fs:10,fill:'var(--mute)'});
    b+='<rect x="'+l+'" y="'+(y+3)+'" width="'+(sx(n)-l).toFixed(1)+'" height="'+(rh-6)+'" fill="var(--c1)" opacity=".35"/>';
    if(!bi)runs.forEach(([k,lab,sh,c],j)=>{const f=L2.det[k].first[i];if(f!=null)b+=mark(sh,sx(f),y+rh/2+(j-1)*2.5,c)})});
  b+=T(l,top+16*rh+27,'answer tokens (position of the first difference)',{fs:10.5,fill:'var(--mute)'});
  el.innerHTML=RD.svg(W,top+16*rh+32,b,'Sixteen greedy answers and where each first changed in another batch');
  if(cap)cap.textContent=bi?'With VLLM_BATCH_INVARIANT=1 no answer changed in any run: 3,661 tokens each time, the bars are this mode\u2019s own answers (they differ from the default mode\u2019s). Each token took 3.3 times as long at 1 user.':
    'In the default mode 14 answers changed with 16 at once, 14 among 64 and 13 among 64 again; only question 6 never changed in any run. Each mark sits where the first run\u2019s top two tokens were tied or one or two bf16 steps apart.'}
function mark(sh,x,y,c){if(sh==='circle')return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="4" fill="'+c+'"/>';
  if(sh==='tri')return '<path d="M'+x.toFixed(1)+' '+(y-4.5).toFixed(1)+' l4.5 8 h-9 z" fill="'+c+'"/>';
  return '<rect x="'+(x-3.6).toFixed(1)+'" y="'+(y-3.6).toFixed(1)+'" width="7.2" height="7.2" fill="'+c+'"/>'}
on('sd-det-svg',detDraw);
{const m=$('sd-det-m');if(m)RD.seg(m,v=>{detMode=v;detDraw($('sd-det-svg'))})}

// ---- section 1: token 146's logits and probabilities
let heroMode='z';
function heroDraw(el){const P=L2.pos.uncertain,W=width(el),cap=$('sd-hero-cap'),top=P.top.slice(0,12),p1=P.temps['1.0'].p;
  let rows;if(heroMode==='z'){const zmax=top[0][1],zmin=10;
    rows=top.map(([s,z],i)=>({label:vis(s),v:(z-zmin)/(zmax-zmin),text:Number.isInteger(z)?z.toFixed(1):String(+z.toFixed(3)),c:i?'var(--c1)':'var(--acc)',bold:!i}));
    const t20=P.top.slice(12,20);
    rows.push({label:'ranks 13 to 20',v:(t20[0][1]-zmin)/(zmax-zmin),text:t20[7][1].toFixed(2)+' to '+t20[0][1].toFixed(2),c:'var(--mute)'});
    rows.push({label:'152,044 others',v:0,text:'\u2264 '+t20[7][1].toFixed(2),c:'var(--mute)'});
    if(cap)cap.textContent='Logits: bars start at 10 so the gaps are visible. "Compact" leads "Small" by 1.0. Ranks 13 to 20 score '+t20[7][1].toFixed(2)+' to '+t20[0][1].toFixed(2)+'; the 152,044 rows outside the top 20 score at most '+t20[7][1].toFixed(2)+'; the lowest token scores '+P.min_real+', the 399 spare rows at most '+P.pad_max+'.'}
  else{const b=P.temps['1.0'].beyond,s12=p1.reduce((a,c)=>a+c,0),mid=1-b-s12;rows=top.map(([t,z],i)=>({label:vis(t),v:p1[i]/0.35,text:pct(p1[i],1),c:i?'var(--c1)':'var(--acc)',bold:!i}));
    rows.push({label:'ranks 13 to 20',v:mid/0.35,text:pct(mid,1),c:'var(--mute)'});
    rows.push({label:'152,044 others',v:b/0.35,text:pct(b,1),c:'var(--mute)'});
    if(cap)cap.textContent='Softmax at T 1: "Compact" 30.4%, e^1.0 = 2.72 times "Small". Ranks 13 to 20 hold '+pct(mid,1)+' together; the 152,044 rows outside the top 20 are each tiny, but together hold '+pct(b,1)+'.'}
  const hb=hbars(rows,W,{});el.innerHTML=RD.svg(W,hb.h,hb.svg,'Token 146: top 12 logits or probabilities, then ranks 13 to 20 and the rest')}
on('sd-hero-svg',heroDraw);
{const m=$('sd-hero-m');if(m)RD.seg(m,v=>{heroMode=v;heroDraw($('sd-hero-svg'))})}

// ---- section 2: the ruler, greedy or draws (a seeded generator of this page, not vLLM's)
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
let rulerMode='greedy';
function rulerDraw(el){const P=L2.pos.uncertain,W=width(el),cap=$('sd-ruler-cap'),n=6,p=P.temps['1.0'].p.slice(0,n),names=P.top.slice(0,n).map(x=>x[0]);
  const segs=p.map((x,i)=>({name:names[i],p:x})),rest=1-p.reduce((a,b)=>a+b,0);segs.push({name:'others',p:rest});
  const l=8,r=8,y=34,h=34,sx=v=>l+(W-l-r)*v,cols=['var(--acc)','var(--c1)','var(--c2)','var(--c3)','var(--c5)','var(--c6)','var(--mute)'];
  let b='',c=0;segs.forEach((s,i)=>{const x0=sx(c),x1=sx(c+s.p);b+='<rect x="'+x0.toFixed(1)+'" y="'+y+'" width="'+Math.max(1,x1-x0-1).toFixed(1)+'" height="'+h+'" fill="'+cols[i]+'" opacity=".85"/>';
    if(x1-x0>46)b+=T(((x0+x1)/2).toFixed(1),y+h/2+4,esc(s.name),{a:'middle',fs:11,fill:'#fff',w:700});s.a=c;c+=s.p});
  [0,0.25,0.5,0.75,1].forEach(v=>{b+=T(sx(v).toFixed(1),y+h+14,String(v),{a:v===0?'start':v===1?'end':'middle',fs:10,fill:'var(--mute)'})});
  let H=y+h+22,txt='';
  if(rulerMode==='greedy'){b+=T(sx(segs[0].p/2).toFixed(1),y-8,'argmax: "Compact", every time',{a:'start',fs:11.5,w:700});txt='Greedy ignores the ruler and takes the longest stretch, "Compact" (30.4%).'}
  else if(rulerMode==='one'){const u=mulberry(1)(),k=segs.findIndex(s=>u>=s.a&&u<s.a+s.p),x=sx(u);
    b+='<path d="M'+x.toFixed(1)+' '+(y-2)+' l-5 -9 h10 z" fill="var(--ink)"/>'+T(Math.min(Math.max(x,60),W-60).toFixed(1),y-14,'u = '+u.toFixed(3)+' \u2192 '+esc(segs[k].name),{a:'middle',fs:11.5,w:700});
    txt='One uniform number u (seed 1 of this page\u2019s generator) lands in the stretch of "'+segs[k].name+'". Another seed gives another u.'}
  else{const rnd=mulberry(7),cnt=segs.map(()=>0),N=1000;for(let i=0;i<N;i++){const u=rnd();const k=segs.findIndex(s=>u>=s.a&&u<s.a+s.p);cnt[k<0?segs.length-1:k]++}
    const rows=segs.map((s,i)=>({label:esc(s.name),v:cnt[i]/N/0.35,text:cnt[i]+' ('+pct(s.p,1)+')',c:cols[i]}));
    const hb=hbars(rows,W,{top:H+6,vw:96});b+=hb.svg;H=hb.h+4;
    txt='1,000 draws (seed 7): each count is close to 1,000 \u00d7 its probability, in brackets. "Others" are the 152,058 rows after the top 6.'}
  el.innerHTML=RD.svg(W,H,b,'Token 146 as a ruler of probabilities');if(cap)cap.textContent=txt}
on('sd-ruler',rulerDraw);
{const m=$('sd-ruler-m');if(m)RD.seg(m,v=>{rulerMode=v;rulerDraw($('sd-ruler'))})}

// ---- section 3: temperature slider
const TS=['0','0.5','0.7','1.0','1.5','2.0'];
function tempDraw(){const el=$('sd-temp-svg');if(!el)return;const r=$('sd-temp-r'),k=TS[+r.value],P=L2.pos.uncertain,W=width(el),names=P.top.slice(0,8).map(x=>x[0]);
  $('sd-temp-v').textContent=k==='0'?'0 (greedy)':(+k).toString();let rows;
  if(k==='0'){rows=names.map((s,i)=>({label:vis(s),v:i?0:1,text:i?'0%':'100%',c:i?'var(--c1)':'var(--acc)',bold:!i}));rows.push({label:'ranks 9 to 20',v:0,text:'0%',c:'var(--c5)'},{label:'other 152,044',v:0,text:'0%',c:'var(--mute)'})}
  else{const t=P.temps[k],p=t.p,top8=p.slice(0,8).reduce((a,b)=>a+b,0),mid=Math.max(0,1-t.beyond-top8);
    rows=names.map((s,i)=>({label:vis(s),v:p[i],text:pct(p[i],1),c:i?'var(--c1)':'var(--acc)',bold:!i}));
    rows.push({label:'ranks 9 to 20',v:mid,text:pct(mid,1),c:'var(--c5)'},{label:'other 152,044',v:t.beyond,text:pct(t.beyond,t.beyond<0.01?2:1),c:'var(--mute)'})}
  const hb=hbars(rows,W,{});el.innerHTML=RD.svg(W,hb.h,hb.svg,'Token 146 at temperature '+k);
  const cap=$('sd-temp-cap');if(cap)cap.textContent=k==='0'?'T 0 is greedy: all the probability on the argmax.':'At T '+(+k)+': "Compact" '+pct(P.temps[k].p[0],1)+'; outside the top 20, '+pct(P.temps[k].beyond,P.temps[k].beyond<0.01?2:1)+'. Bars to scale (100% is the full width).'}
{const r=$('sd-temp-r');if(r){r.addEventListener('input',tempDraw);RD.onRender(tempDraw);RD.onResize(tempDraw);tempDraw()}}

// ---- section 4: tokens kept by each rule, log scale
let trPos='uncertain',trT='1.0';
function truncDraw(el){const W=width(el),P=L2.pos[trPos],t=P.temps[trT],K=t.kept,rules=[['Top-k 20','top_k_20'],['Top-p 0.8','top_p_0.8'],['Top-p 0.95','top_p_0.95'],['Min-p 0.1','min_p_0.1'],['Top-k 20, then top-p 0.8','qwen_topk20_then_topp0.8']];
  const lw=W<420?136:160,r=70,top=6,rh=26,V=152064,sx=v=>lw+(W-lw-r)*Math.log10(Math.max(1,v))/Math.log10(V);let b='';
  [1,10,100,1000,10000,100000].forEach(v=>{const x=sx(v);b+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+top+'" y2="'+(top+rules.length*rh)+'" stroke="var(--line)"/>'+T(x.toFixed(1),top+rules.length*rh+13,v>=1000?(v/1000)+'k':String(v),{a:'middle',fs:10,fill:'var(--mute)'})});
  rules.forEach(([lab,k],i)=>{const y=top+i*rh,n=K[k];b+=T(lw-6,y+rh*0.64,lab,{a:'end',fs:W<420?10:11});
    b+='<rect x="'+lw+'" y="'+(y+5)+'" width="'+Math.max(2,sx(n)-lw).toFixed(1)+'" height="'+(rh-10)+'" fill="'+(k.startsWith('min')?'var(--c3)':k.startsWith('top_p')?'var(--c2)':'var(--c1)')+'"/>';
    b+=T(Math.max(sx(n),lw+2)+5,y+rh*0.64,n.toLocaleString('en-US'),{fs:11,w:700})});
  el.innerHTML=RD.svg(W,top+rules.length*rh+20,b,'Tokens kept by each truncation rule');
  const cap=$('sd-trunc-cap'),pt=t.p[0];if(cap)cap.textContent='Token '+(trPos==='uncertain'?'146':'75')+' at T '+(+trT)+': top token "'+P.top[0][0]+'" '+pct(pt,1)+', outside the top 20 '+pct(t.beyond,t.beyond<0.01?2:1)+'. Counts are over all 152,064 rows; the last bar is the 7B\u2019s own pair of cuts (its own temperature is 0.7).'}
on('sd-trunc-svg',truncDraw);
{const a=$('sd-trunc-pos'),b=$('sd-trunc-T');if(a)RD.seg(a,v=>{trPos=v;truncDraw($('sd-trunc-svg'))});if(b)RD.seg(b,v=>{trT=v;truncDraw($('sd-trunc-svg'))})}

// ---- section 5: the penalty on a correct repeat
let penMode='none';
function penDraw(el){const W=width(el),R=L2.repeat[penMode],cap=$('sd-pen7-cap');
  const rows=R[1].map(([s,p],i)=>({label:vis(s),v:p,text:pct(p,1),c:s===' Polar'?'var(--c2)':'var(--c1)',bold:i===0}));
  const hb=hbars(rows,W,{});el.innerHTML=RD.svg(W,hb.h,hb.svg,'Token 150 under a penalty');
  if(cap)cap.textContent={none:'No penalty: " Polar" 49.3%, greedy writes it.','rep_1.05':'Repetition 1.05 divides " Polar"\u2019s logit 26.875 by 1.05 (minus 1.28): 21.3%, and " Their" becomes the argmax.','rep_1.3':'Repetition 1.3: " Polar" falls to 0.2%.','freq_0.5':'Frequency 0.5 subtracts 0.5 per earlier use (one here): 37.1%, still enough to flip the argmax.'}[penMode]}
on('sd-pen7-svg',penDraw);
{const m=$('sd-pen7-m');if(m)RD.seg(m,v=>{penMode=v;penDraw($('sd-pen7-svg'))})}

// ---- summary: the request timeline with this lesson's parts lit
on('sd-tl',el=>{const O=INFW_FIG.one,segs=O.segs.map(s=>Object.assign({},s)),ttft=segs.slice(0,3).reduce((a,s)=>a+s.ms,0);
  INFWD.draw(el,'requestTimeline',{rows:[{label:'the desk',segs:segs},{label:'tokens reach the client',start:ttft,segs:[{kind:'stream',ms:segs[3].ms,label:'one event per token'}]}],hl:['decode','stream'],unit:'s',label:'One request on the desk with the decode steps and the stream lit'})});
})();
