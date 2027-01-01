// ---- Lesson 18 figures (Reading tab): sizes, zstd levels, Parquet layout and timings, random access, the token file,
// the 16-bit trap, the packing stepper, the two masks, the results. Data: window.L18 (40_js_l18_0data.js, written by lesson/make_l18.py).
(function(){
  const L=window.L18,$=id=>document.getElementById(id);if(!L||!window.RD)return;
  const esc=RD.esc,MB=b=>(b/1e6).toFixed(2),fmt=x=>Math.round(x).toLocaleString('en-GB');
  const bars=(rows,max,unit)=>'<div class="l18-bars">'+rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><span class="nm" title="'+esc(r.nm)+'">'+esc(r.nm)+'</span><span class="track"><span class="fill" style="width:'+Math.max(.6,100*r.v/max).toFixed(2)+'%;background:'+(r.c||'var(--c1)')+'"></span></span><span class="val">'+r.t+'</span></div>').join('')+'</div>'+(unit?'<p class="small mute" style="margin:2px 0 0">'+unit+'</p>':'');
  const DOC='var(--c1)',PQ='var(--c4)',AR='var(--c6)',TOK='var(--c2)';
  // the opening figure: five forms of the 20,000 documents
  function two(){const el=$('l18-two');if(!el)return;const s=L.s20;
    const r=[{nm:'JSONL',v:s.jsonl,c:DOC},{nm:'JSONL + zstd 3',v:s.jsonl_zstd3,c:DOC},{nm:'Parquet, zstd 3',v:s.parquet_zstd3,c:PQ},{nm:'Arrow (memory-mappable)',v:s.arrow_uncompressed,c:AR},{nm:'Token file + index',v:s.token_file_uint16+s.token_index_int64,c:TOK,hl:1}];
    r.forEach(x=>x.t=MB(x.v));el.innerHTML=bars(r,s.jsonl,'MB on disk')}
  // section 1: compression of the 2,000 documents
  function zst(){const el=$('l18-zst');if(!el)return;const s=L.s2;
    const r=[{nm:'JSONL, plain',v:s.jsonl},{nm:'gzip, level 6',v:s.jsonl_gzip6},{nm:'zstd, level 3',v:s.jsonl_zstd3,hl:1},{nm:'zstd, level 19',v:s.jsonl_zstd19}];
    r.forEach(x=>{x.t=MB(x.v);x.c=DOC});el.innerHTML=bars(r,s.jsonl,'MB on disk, '+fmt(L.s2n||2000)+' documents')}
  // section 2: rows against columns, two row groups, the footer's statistics
  function pq(){const el=$('l18-pqfig');if(!el)return;const W=Math.min(460,RD.width(el)),sc=L.six;
    const F=[['text','var(--c1)'],['url','var(--c3)'],['date','var(--c5)'],['score','var(--c4)']],fw=[4,1.6,1.1,1],tot=fw.reduce((a,b)=>a+b,0);
    let b='',y=16;b+=RD.t(0,y-4,'JSON Lines: one record after another',{fs:12,w:600});
    // rows: six records drawn as a ribbon of fields
    const rw=(W-4)/6;for(let i=0;i<6;i++){let x=2+i*rw;F.forEach((f,k)=>{const w=rw*fw[k]/tot;b+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+(w-1).toFixed(1)+'" height="18" fill="'+f[1]+'" opacity=".75"/>';x+=w})}
    b+=RD.t(2,y+32,'record 1',{fs:10,fill:'var(--mute)'})+RD.t(W-2,y+32,'record 6',{fs:10,fill:'var(--mute)',a:'end'});
    y+=58;b+=RD.t(0,y-4,'Parquet: two row groups, a column chunk per field',{fs:12,w:600});
    const gw=(W-10)/2;for(let g=0;g<2;g++){let x=2+g*(gw+6);b+='<rect x="'+(x-1)+'" y="'+(y-1)+'" width="'+(gw+2)+'" height="20" fill="none" stroke="var(--line)"/>';
      F.forEach((f,k)=>{const w=gw*fw[k]/tot;for(let j=0;j<3;j++)b+='<rect x="'+(x+j*w/3).toFixed(1)+'" y="'+y+'" width="'+(w/3-.8).toFixed(1)+'" height="18" fill="'+f[1]+'" opacity=".75"/>';
        if(k===3)b+='<rect x="'+x.toFixed(1)+'" y="'+(y-3)+'" width="'+w.toFixed(1)+'" height="24" fill="none" stroke="var(--ink)" stroke-width="1.5" rx="2"/>';x+=w});
      b+=RD.t(2+g*(gw+6),y+34,'row group '+(g+1)+' (rows '+(g*3+1)+' to '+(g*3+3)+')',{fs:10,fill:'var(--mute)'})}
    y+=62;b+=RD.t(0,y-4,'Footer: where each chunk is, and its min and max',{fs:12,w:600});
    for(let g=0;g<2;g++){const v=sc.slice(g*3,g*3+3),mn=Math.min(...v),mx=Math.max(...v),skip=mx<0.96;
      b+='<rect x="2" y="'+(y+g*24)+'" width="'+(W-4)+'" height="20" fill="'+(skip?'var(--soft)':'var(--hl)')+'" stroke="var(--line)" rx="3"/>';
      b+=RD.t(8,y+g*24+14,'group '+(g+1)+': score '+mn.toFixed(3)+' to '+mx.toFixed(3)+(skip?': skip (&gt; 0.96 wanted)':': read'),{fs:11})}
    y+=52;let lx=2;F.forEach(f=>{b+='<rect x="'+lx+'" y="'+y+'" width="10" height="10" fill="'+f[1]+'" opacity=".75"/>'+RD.t(lx+14,y+9,f[0],{fs:11});lx+=f[0].length*7+30});
    el.innerHTML=RD.svg(W,y+16,b,'Six records as rows and as two Parquet row groups with a footer')}
  function pqt(){const el=$('l18-pqt');if(!el)return;const t=L.t20,a=1000*t['jsonl_zstd_count_score_over_0.9'],p=1000*t['parquet_count_score_over_0.9'];
    el.innerHTML=bars([{nm:'JSONL + zstd: read everything',v:a,t:a.toFixed(0),c:DOC},{nm:'Parquet: one column',v:p,t:p.toFixed(1),c:PQ,hl:1}],a,'milliseconds')}
  // section 3: fetching 200 random documents, log scale
  function ra(){const el=$('l18-ra');if(!el)return;const t=L.t20,r=[{nm:'JSONL + zstd',v:t.jsonl_zstd_fetch_200_random,c:DOC},{nm:'Parquet',v:t.parquet_fetch_200_random,c:PQ},{nm:'Arrow, memory-mapped',v:t.arrow_mmap_fetch_200_random,c:AR,hl:1},{nm:'Token file (ids only)',v:t.token_file_fetch_200_random_docs,c:TOK}];
    const lo=Math.log10(0.05),hi=Math.log10(200);r.forEach(x=>{const ms=1000*x.v;x.t=ms<1?ms.toFixed(2):ms<10?ms.toFixed(1):ms.toFixed(0);x.v=Math.log10(ms)-lo});
    el.innerHTML=bars(r,hi-lo,'milliseconds, log scale (each bar starts at 0.05 ms)')}
  // section 5: the token file around document 5, and the 16-bit trap
  function tok(){const el=$('l18-tokfig');if(!el)return;const e=L.tok_example,ix=L.idx_first;
    let h='<div class="small"><b>index</b> (int64, one start per document): <code>'+ix.slice(0,7).map((v,i)=>i===4||i===5?'<b style="background:var(--hl)">'+fmt(v)+'</b>':fmt(v)).join(', ')+', ...</code></div>';
    const cell=(id,p,c)=>'<span style="display:inline-block;margin:2px;padding:2px 5px;border-radius:5px;background:color-mix(in srgb,'+c+' 20%,transparent);font-size:12px;text-align:center"><code>'+id+'</code><br><span style="color:var(--mute)">'+esc(JSON.stringify(p)).replace(/^"|"$/g,'').replace(/ /g,'&middot;')+'</span></span>';
    h+='<div class="small" style="margin-top:8px"><b>ids</b> (uint16) from position '+fmt(e.start)+':</div><div>'+e.first_ids.map((d,i)=>cell(d,e.first_pieces[i],TOK)).join('')+' <span class="mute">... '+fmt(e.n-14)+' more ...</span> '+e.last_ids.map((d,i)=>cell(d,e.last_pieces[i],d===0?'var(--bad)':TOK)).join('')+'</div>';
    h+='<div class="small mute">Positions '+fmt(e.start)+' to '+fmt(e.end)+' (end excluded): '+fmt(e.n)+' ids, the last one the EOT (id 0); the next document starts at '+fmt(e.end)+'.</div>';
    el.innerHTML=h;
    const q=$('l18-q16');if(!q)return;const w=L.qwen;
    q.innerHTML='<table class="l18-t"><tr><th>Piece</th><th class="n">Qwen3 id</th><th class="n">read from 16 bits</th><th>becomes</th></tr>'+w.ids.map((d,i)=>'<tr'+(d>=65536?' class="on"':'')+'><td><code>'+esc(JSON.stringify(w.pieces[i]))+'</code></td><td class="n">'+fmt(d)+'</td><td class="n">'+fmt(w.ids_uint16[i])+'</td><td><code>'+esc(JSON.stringify(w.pieces_uint16[i]))+'</code></td></tr>').join('')+'</table>'}
  // section 7: the packing stepper over the twelve documents
  const T=1024,tp=L.tp,lens=tp.lens,COL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)'];
  const CAP=['Twelve documents in sparrow\'s seed-0 order, each with its EOT; only the first is longer than a window.',
    'Padding: one document (or piece) per window: '+tp.pad_windows+' windows, '+(100*tp.pad_real).toFixed(1)+'% of positions real; grey is padding.',
    'Concatenation: the documents end to end, cut every 1,024 ids: '+tp.concat_windows+' windows; red marks a document cut at a window edge ('+tp.concat_cut_docs+' documents).',
    'Best-fit packing: pieces placed longest first into the fullest window they fit: '+tp.bestfit_windows+' windows, only the long document cut.'];
  function packDraw(i){const el=$('l18-packfig');if(!el)return;const W=Math.min(470,RD.width(el)),lab=26,sc=(W-lab-6)/T,rh=13,gap=4;let b='',rows=[];
    if(i===0)rows=lens.map((l,k)=>[[k,0,l,false]]);
    else if(i===1){lens.forEach((l,k)=>{for(let a=0;a<l;a+=T)rows.push([[k,0,Math.min(T,l-a),a>0]])})}
    else if(i===2){let pos=0;const tot=tp.total,nw=tp.concat_windows;for(let w=0;w<nw;w++)rows.push([]);
      lens.forEach((l,k)=>{let a=pos,e=pos+l;while(a<e){const w=Math.floor(a/T),x=a-w*T,s=Math.min(e,(w+1)*T)-a;rows[w].push([k,x,s,a>pos,a+s<e]);a+=s}pos=e})}
    else{let fill=[];tp.bestfit_bins.forEach(bn=>{let x=0;rows.push(bn.map(([s,k,cont])=>{const r=[k,x,s,cont];x+=s;return r}))})}
    const H=rows.length*(rh+gap)+8;
    rows.forEach((r,j)=>{const y=4+j*(rh+gap);if(i>0){b+='<rect x="'+lab+'" y="'+y+'" width="'+(T*sc).toFixed(1)+'" height="'+rh+'" fill="var(--soft)" stroke="var(--line)"/>';b+=RD.t(lab-4,y+10,(j+1),{fs:9,a:'end',fill:'var(--mute)'})}
      r.forEach(([k,x,s,c0,c1],m)=>{const X=lab+(i===0?0:x*sc),w=Math.min(s,i===0?s:T)*sc;
        b+='<rect class="rd-new" x="'+X.toFixed(1)+'" y="'+y+'" width="'+Math.max(1,w-.6).toFixed(1)+'" height="'+rh+'" fill="'+COL[k%6]+'" opacity=".8"/>';
        if(w>22)b+=RD.t(X+3,y+10,k+1,{fs:9,fill:'var(--bg)'});
        if(i===2&&c0)b+='<rect x="'+X.toFixed(1)+'" y="'+(y-1)+'" width="2.5" height="'+(rh+2)+'" fill="var(--bad)"/>';
        if(i===2&&c1)b+='<rect x="'+(X+w-2.5).toFixed(1)+'" y="'+(y-1)+'" width="2.5" height="'+(rh+2)+'" fill="var(--bad)"/>'});
      if(i===0)b+=RD.t(lab-4,y+10,(j+1),{fs:9,a:'end',fill:'var(--mute)'})});
    if(i===0)b+='<line x1="'+(lab+T*sc)+'" y1="0" x2="'+(lab+T*sc)+'" y2="'+H+'" stroke="var(--mute)" stroke-dasharray="3 3"/>'+RD.t(lab+T*sc-3,H-1,'1,024',{fs:10,a:'end',fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,H+4,b,CAP[i]);const c=$('l18-packcap');if(c)c.textContent=CAP[i]}
  let packA=null;
  // section 8: the two masks on the worked window (document colours kept away from red)
  const MC=['var(--c1)','var(--c3)','var(--c4)'];
  function mask(){const el=$('l18-maskfig');if(!el)return;const sg=L.window.segment_lengths,Tw=sg.reduce((a,b)=>a+b,0),Wd=RD.width(el),side=Math.min(210,(Math.min(Wd,470)-30)/2),n=64,cs=side/n;
    const seg=[];sg.forEach((l,k)=>{for(let j=0;j<l;j++)seg.push(k)});const sAt=p=>seg[Math.min(Tw-1,Math.floor(p*Tw/n))];
    const one=(ox,doc)=>{let b='';for(let q=0;q<n;q++)for(let k=0;k<=q;k++){const same=sAt(q)===sAt(k);if(doc&&!same)continue;
        b+='<rect x="'+(ox+k*cs).toFixed(1)+'" y="'+(20+q*cs).toFixed(1)+'" width="'+(cs+.2).toFixed(1)+'" height="'+(cs+.2).toFixed(1)+'" fill="'+(same?MC[sAt(q)]:'var(--bad)')+'" opacity="'+(same?.7:.8)+'"/>'}
      b+='<rect x="'+ox+'" y="20" width="'+side+'" height="'+side+'" fill="none" stroke="var(--line)"/>';
      b+=RD.t(ox,14,doc?'document mask':'causal mask',{fs:12,w:600});
      // positions under the square
      let x=ox;sg.forEach((l,k)=>{const w=side*l/Tw;b+='<rect x="'+x.toFixed(1)+'" y="'+(26+side)+'" width="'+(w-1).toFixed(1)+'" height="8" fill="'+MC[k]+'" opacity=".7"/>';x+=w});
      b+=RD.t(ox,side+48,doc?'positions 0..'+(sg[0]-1)+', 0..'+(sg[1]-1)+', 0..'+(sg[2]-1):'positions 0..'+(Tw-1),{fs:10,fill:'var(--mute)'});return b};
    el.innerHTML=RD.svg(2*side+30,side+56,one(0,false)+one(side+30,true),'Causal mask against document mask on a window of three documents')}
  // the results: table and dots
  const ARM=[['a','(a) padding'],['b','(b) concat, causal'],['c','(c) concat, doc mask'],['d','(d) best-fit, doc mask']];
  const MET=[['bpb_c4_domains','C4 bits per byte',null],['hellaswag_acc','HellaSwag',.25],['arc_easy_acc','ARC-Easy',.25],['piqa_acc','PIQA',.5],['sciq_acc','SciQ',.25]];
  const finals=a=>Object.values(L.runs[a]||{}).filter(Boolean).map(r=>r.final);
  const mean=xs=>xs.reduce((s,x)=>s+x,0)/xs.length;
  function res(){const el=$('l18-restab');if(el){const real={a:L.pack.pad.real_share,b:1,c:1,d:L.pack.bestfit.real_share_all||L.pack.bestfit.real_share};
      el.innerHTML='<div class="tw"><table class="l18-t"><tr><th>Arm</th><th class="n">real</th>'+MET.map(m=>'<th class="n">'+(m[2]?m[1]+'<br>('+m[2]+')':'C4<br>bits/byte')+'</th>').join('')+'</tr>'+
        ARM.map(([a,nm])=>{const f=finals(a);return '<tr><td>'+nm+' <span class="mute">'+(f.length?f.length+(f.length>1?' seeds':' seed'):'')+'</span></td><td class="n">'+(100*real[a]).toFixed(1)+'%</td>'+MET.map(m=>'<td class="n">'+(f.length?mean(f.map(x=>x[m[0]])).toFixed(3):'pending')+'</td>').join('')+'</tr>'}).join('')+'</table></div><p class="small mute">Means over seeds (per seed: Advanced, A3); real: share of positions holding real tokens; accuracy with chance in brackets; concat: concatenation, doc: document.</p>'}
    const fg=$('l18-resfig');if(!fg)return;const W=Math.min(440,RD.width(fg)),all=ARM.flatMap(([a])=>finals(a).map(x=>x.bpb_c4_domains));if(!all.length){fg.innerHTML='<p class="small mute">Pending: the runs are queued.</p>';return}
    const bm=finals('b').length?mean(finals('b').map(x=>x.bpb_c4_domains)):null,band=3*L.floor.bpb_c4_domains;
    let lo=Math.min(...all,bm!==null?bm-band:9)-.01,hi=Math.max(...all,bm!==null?bm+band:0)+.01;const lab=150,sx=v=>lab+(v-lo)/(hi-lo)*(W-lab-10);let b='';
    if(bm!==null)b+='<rect x="'+sx(bm-band).toFixed(1)+'" y="4" width="'+(sx(bm+band)-sx(bm-band)).toFixed(1)+'" height="'+(ARM.length*30)+'" fill="var(--soft)"/>';
    ARM.forEach(([a,nm],j)=>{const y=20+j*30,f=finals(a).map(x=>x.bpb_c4_domains);b+=RD.t(lab-8,y+4,nm.split(',')[0],{fs:11,a:'end'});
      if(!f.length){b+=RD.t(lab+4,y+4,'pending',{fs:11,fill:'var(--mute)'});return}
      const m=mean(f);b+='<line x1="'+sx(m)+'" y1="'+(y-9)+'" x2="'+sx(m)+'" y2="'+(y+9)+'" stroke="var(--ink)" stroke-width="2"/>';
      f.forEach(v=>b+='<circle cx="'+sx(v).toFixed(1)+'" cy="'+y+'" r="4.5" fill="'+COL[j]+'"/>');b+=RD.t(sx(m)+6,y-8,m.toFixed(3),{fs:10})});
    b+=RD.t(lab,ARM.length*30+18,lo.toFixed(2),{fs:10,fill:'var(--mute)'})+RD.t(W-10,ARM.length*30+18,hi.toFixed(2),{fs:10,a:'end',fill:'var(--mute)'});
    fg.innerHTML=RD.svg(W,ARM.length*30+24,b,'C4 bits per byte by packing rule')}
  function all(){two();zst();pq();pqt();ra();tok();mask();res();if(packA)packA.redraw()}
  function init(){all();if($('l18-packcard')&&$('l18-packctl'))packA=RD.anim({card:'l18-packcard',ctl:'l18-packctl',n:4,draw:packDraw,ms:4200,label:'Packing step',list:'l18-sx-pack'})}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
  RD.onRender(all);RD.onResize(all);
})();
