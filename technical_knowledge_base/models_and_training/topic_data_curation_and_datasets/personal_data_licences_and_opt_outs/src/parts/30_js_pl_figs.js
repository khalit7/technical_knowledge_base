// ---- Reading tab figures (lesson 10). Data: window.PL (22_js_pl_data.js, written by data/make_page_data.py) ----
(function(){
  if(!window.PL||!window.RD)return;
  const $=id=>document.getElementById(id),esc=RD.esc,P=window.PL;
  const f0=n=>Number(n).toLocaleString('en-GB');
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" font-size="'+(o.fs||12)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+' fill="'+(o.c||'var(--ink)')+'">'+esc(s)+'</text>'};
  const svg=(w,h,b,l)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
  // horizontal bars: rows [{nm, v (0..1 share), txt, c (css colour var), hl}]
  const bars=(rows,max)=>'<div class="pl-bars">'+rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><span class="nm" title="'+esc(r.nm)+'">'+esc(r.nm)+'</span><span class="track"><span class="fill" style="width:'+Math.max(0.6,100*r.v/max).toFixed(1)+'%;background:var('+(r.c||'--c1')+')"></span></span><span class="val">'+esc(r.txt)+'</span></div>').join('')+'</div>';
  const card=(cls,hd,meta,body,ft)=>'<div class="pl-page '+cls+'"><div class="hd"><b>'+esc(hd)+'</b><span class="m">'+esc(meta)+'</span></div>'+body+'<div class="ft">'+ft+'</div></div>';

  // opening: four pages, four reasons
  function four(){const el=$('pl-four');if(!el||!P.four)return;const F=Object.assign({rob:{where:'',text:'(measurement pending)'}},P.four);
    el.innerHTML=
      card('bad','1. Names a person',F.pii.where,'<pre>'+esc(F.pii.text)+'</pre>','Personal data: a name, an e-mail address and a phone number (masked here)')+
      card('bad','2. Sexual spam',F.tox.where,'<pre>'+esc(F.tox.text)+'</pre>','Toxic by Dolma\'s NSFW classifier: almost every sentence is above both thresholds')+
      card('bad','3. Its owner said no',F.rob.where,'<pre>'+esc(F.rob.text)+'</pre>','Its site\'s robots.txt, July 2024: AI crawlers refused')+
      card('bad','4. No licence to copy',F.lic.where,'<pre>'+esc(F.lic.text)+'</pre>','Its footer: all rights reserved; no licence given');}

  // section 1: one sentence, three versions; then what each scrubber touched
  function pii(){const el=$('pl-pii-fig');if(!el)return;const E=P.pii.ex;
    const box=(t,m,s,c)=>'<div class="pl-page '+c+'"><div class="hd"><b>'+esc(t)+'</b><span class="m">'+esc(m)+'</span></div><pre>'+s+'</pre></div>';
    const hlx=s=>esc(s).replace(/(email@example\.com|firstname\.lastname@example\.org|\|\|\|[A-Z_]+\|\|\|)/g,'<mark class="pl-rep">$1</mark>').replace(/(\[first name\] \[surname\])/g,'<mark class="pl-left">$1</mark>');
    el.innerHTML=box('As it entered','WET text, a church\'s page',hlx(E.before),'')+
      box('After FineWeb\'s scrubber','e-mail replaced; phone and name left',hlx(E.fineweb),'')+
      box('After Dolma\'s rules','2 spans: masked (1 to 5)',hlx(E.dolma),'')+
      '<p class="pl-key"><mark class="pl-rep">replaced</mark> by the scrubber &nbsp; <mark class="pl-left">left in place</mark></p>';
    const b=$('pl-pii-bars');if(!b)return;const B=P.pii.bars,mx=Math.max(...B.map(r=>r.v));
    b.innerHTML='<div class="pl-sub">Pages touched, of '+f0(P.n_pages)+'</div>'+bars(B.map(r=>({nm:r.nm,v:r.v,txt:r.txt,c:r.c})),mx);}

  // section 2: histogram of sentence scores (log10 bins), thresholds marked
  function tox(){const el=$('pl-tox-fig');if(!el)return;const W=RD.width(el),H=230,L=46,R=8,Tp=14,B=44;const h=P.tox.hist;
    const pw=W-L-R,ph=H-Tp-B,n=h.length,bw=pw/n;const mx=Math.max(...h);const ly=v=>v>0?Math.log10(v)/Math.log10(mx):0;
    let s='';const ticks=[1,10,100,1e3,1e4,1e5,1e6,1e7].filter(t=>t<=mx*1.01);
    ticks.forEach(t=>{const y=Tp+ph-ph*ly(t);s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--line)"/>'+T(L-5,y+4,t>=1e6?(t/1e6)+'M':t>=1e3?(t/1e3)+'k':String(t),{a:'end',fs:10.5,c:'var(--mute)'})});
    // bin b>=1 covers log10(score) in [-6+(b-1)/10, -6+b/10), drawn at bar units [b, b+1): log10 value v sits at (v+6)*10+1
    h.forEach((v,i)=>{if(!v)return;const x=L+i*bw,hh=ph*ly(v);const sc=i===0?-7:-6+(i-1)/10;const col=sc>=Math.log10(0.4)?'--bad':sc>=Math.log10(0.0004)?'--c4':'--good';
      s+='<rect x="'+x.toFixed(1)+'" y="'+(Tp+ph-hh).toFixed(1)+'" width="'+Math.max(1,bw-0.6).toFixed(1)+'" height="'+hh.toFixed(1)+'" fill="var('+col+')" opacity=".85"><title>'+f0(v)+' sentences</title></rect>'});
    [[0.0004,'0.0004 (strict)'],[0.4,'0.4 (lenient)']].forEach(([t,lb],k)=>{const x=L+pw*((Math.log10(t)+6)*10+1)/n;s+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+(Tp-4)+'" y2="'+(Tp+ph)+'" stroke="var(--ink)" stroke-dasharray="4 3"/>'+T(x-3,Tp+10+k*14,'\u03c4 = '+lb,{a:'end',fs:11,w:600})});
    [-6,-5,-4,-3,-2,-1,0].forEach(e=>{const x=L+pw*((e+6)*10+1)/n;s+=T(x,Tp+ph+15,e===0?'1':'1e'+e,{a:'middle',fs:10.5,c:'var(--mute)'})});
    s+=T(L+pw/2,H-6,W<480?'higher score (log); bars: sentences (log)':'higher of the two scores (log scale); bars: number of sentences (log scale)',{a:'middle',fs:11,c:'var(--mute)'});
    el.innerHTML=svg(W,H,s,'Histogram of sentence toxicity scores with the two thresholds')+'<p class="pl-key"><span class="sw" style="background:var(--good)"></span>kept at both &nbsp; <span class="sw" style="background:var(--c4)"></span>removed only at 0.0004 &nbsp; <span class="sw" style="background:var(--bad)"></span>removed at both</p>';}

  // section 3: one robots.txt; bars by crawler name
  function rob(){const el=$('pl-rob-file');if(el){const R=P.rob.file;
      el.innerHTML='<div class="pl-page"><div class="hd"><b>'+esc(R.host)+'/robots.txt</b><span class="m">captured '+esc(R.date)+'; first '+R.lines.length+' of '+R.n_lines+' lines</span></div><pre>'+esc(R.lines.join('\n'))+'</pre></div>'+
        '<div class="pl-can">'+R.verdicts.map(v=>'<span class="'+(v.ok?'ok':'no')+'">'+(v.ok?'&#10003; ':'&#10007; ')+esc(v.name)+'</span>').join('')+'</div>';}
    const b=$('pl-rob-bars');if(!b)return;const B=P.rob.bars,mx=Math.max(...B.map(r=>r.v));
    b.innerHTML=bars(B.map(r=>({nm:r.nm,v:r.v,txt:r.txt,c:r.hl?'--bad':'--c4',hl:r.hl})),mx);}

  // section 4: the main measure, each seed a dot, chance beside
  function gap(){const el=$('pl-gap-fig');if(!el)return;const G=P.gap;if(!G||!G.measures){el.innerHTML='<p class="pl-cap">The runs are pending: this figure fills in when they finish.</p>';return;}const W=RD.width(el);let html='';
    G.measures.forEach(m=>{const vals=m.full.concat(m.comp);let lo=Math.min(...vals),hi=Math.max(...vals);const pad=Math.max((hi-lo)*0.6,m.floor*3);lo-=pad;hi+=pad;
      const H=58,L=118,R=12,pw=W-L-R;const X=v=>L+pw*(v-lo)/(hi-lo);let s=T(0,16,m.label,{fs:12.5,w:650})+T(0,32,m.sub,{fs:11,c:'var(--mute)'});
      [['full',m.full,'--mute','all pages'],['comp',m.comp,'--c1','opted-out pages dropped']].forEach(([k,v,c,lb],i)=>{const y=20+i*20;
        s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y+'" y2="'+y+'" stroke="var(--line)"/>';
        v.forEach((x,j)=>{s+='<circle cx="'+X(x).toFixed(1)+'" cy="'+y+'" r="5" fill="var('+c+')" stroke="var(--card)"><title>'+lb+', seed '+j+': '+x.toFixed(m.digits)+'</title></circle>'});
        const mean=v.reduce((a,b)=>a+b,0)/v.length;s+=T(W-R,y-7,mean.toFixed(m.digits),{a:'end',fs:10.5,c:'var('+c+')'})});
      s+=T(L,H-2,lo.toFixed(m.digits),{fs:10,c:'var(--mute)'})+T(W-R,H-2,hi.toFixed(m.digits),{a:'end',fs:10,c:'var(--mute)'});
      html+='<div class="pl-gaprow">'+svg(W,H,s,m.label)+'<div class="pl-verdict '+(m.verdict==='cannot tell'?'ct':'')+'">'+esc(m.verdict_line)+'</div></div>'});
    el.innerHTML='<p class="pl-key"><span class="sw" style="background:var(--mute)"></span>all pages (2 seeds) &nbsp; <span class="sw" style="background:var(--c1)"></span>opted-out pages dropped (2 seeds)</p>'+html;}

  // section 5: four layers
  function lic(){const el=$('pl-lic-fig');if(!el)return;const W=RD.width(el),L=P.lic.layers,g=8;
    // the description wraps to the box: about 6.3 px per character at 11.5 px
    const cap=Math.max(20,Math.floor((W-20)/6.3));const wrap=t=>{const out=[];let ln='';t.split(' ').forEach(w=>{if(ln&&(ln+' '+w).length>cap){out.push(ln);ln=w}else ln=ln?ln+' '+w:w});if(ln)out.push(ln);return out};
    const rows=L.slice().reverse().map(r=>({r,ls:wrap(r.d)}));let y=0,s='';
    rows.forEach(({r,ls},i)=>{const bh=40+16*ls.length;const c=i===L.length-1?'--bad':i===1?'--c1':'--c4';
      s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+bh+'" rx="8" fill="color-mix(in srgb,var('+c+') 14%,var(--card))" stroke="var('+c+')"/>'+T(10,y+20,r.n+'. '+r.t,{w:650,fs:12.5});
      ls.forEach((t,k)=>{s+=T(10,y+38+16*k,t,{fs:11.5,c:'var(--mute)'})});y+=bh+g});const H=y;
    el.innerHTML=svg(W,H,s,'Four licence layers');}

  // section 6: the join
  function prov(){const el=$('pl-prov-fig');if(!el)return;const W=RD.width(el),D=P.td,n=W<520;const H=n?300:210;let s='';
    const bx=(x,y,w,h,t,lines,c)=>{let o='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="8" fill="color-mix(in srgb,var('+c+') 12%,var(--card))" stroke="var('+c+')"/>'+T(x+8,y+17,t,{w:650,fs:12});lines.forEach((l,i)=>{o+=T(x+8,y+34+i*15,l,{fs:11,c:'var(--mute)'})});return o};
    if(!n){const w1=W*0.36,w2=W*0.26,x2=W-w2;
      s+=bx(0,0,w1,92,'pool: doc id, URL',[f0(D.pool_pages)+' rows','doc = WARC \u00d7 100,000 + n','+ side files keyed by doc'],'--c1');
      s+=bx(0,104,w1,62,'side files (this lesson)',['pii, toxicity, opt-out flags','ids/<recipe>/<stage>.removed'],'--c5');
      s+=bx(x2,0,w2,62,'the notice',[D.domains+' domains','22 Jan 2025'],'--c4');
      const cx=W*0.5;s+='<circle cx="'+cx+'" cy="60" r="20" fill="var(--card)" stroke="var(--ink)"/>'+T(cx,65,'join',{a:'middle',fs:12,w:650});
      s+='<path d="M'+w1+' 46 L'+(cx-21)+' 58" stroke="var(--mute)" fill="none"/><path d="M'+x2+' 31 L'+(cx+21)+' 56" stroke="var(--mute)" fill="none"/><path d="M'+cx+' 81 L'+cx+' 128" stroke="var(--mute)" fill="none"/>';
      s+=bx(cx-W*0.12,130,W*0.36+W*0.12-W*0.0,62,'ids to drop',[D.pool+' pool pages; '+D.fw+' in our recipe',D.fineweb+' FineWeb v1.4.0 rows'],'--bad');
    }else{s+=bx(0,0,W,58,'pool: doc id, URL, side files',[f0(D.pool_pages)+' rows, keyed by doc id'],'--c1');s+=bx(0,70,W,58,'the notice',[D.domains+' domains, 22 Jan 2025'],'--c4');
      s+='<circle cx="'+W/2+'" cy="158" r="20" fill="var(--card)" stroke="var(--ink)"/>'+T(W/2,163,'join',{a:'middle',fs:12,w:650});
      s+=bx(0,196,W,62,'ids to drop',[D.pool+' pool pages; '+D.fw+' in our recipe',D.fineweb+' FineWeb v1.4.0 rows'],'--bad');}
    el.innerHTML=svg(W,H,s,'A takedown as a join on document id');}

  function all(){four();pii();tox();rob();gap();lic();prov()}
  all();RD.onRender(all);RD.onResize(all);
})();
