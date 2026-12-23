// ---- Reading figures added in the 2026-10-24 rebuild: encodings on real values, row against vector execution,
// late materialisation bars, ClickHouse granules, the ASOF timeline (storage apart from compute, the commit race and ETL against ELT went to lesson 15) ----
(function(){
  const $=id=>document.getElementById(id);
  const tw=(s,fs)=>String(s).length*(fs||11)*0.6+12; // text box width estimate
  // a box with one or more lines of text
  function box(x,y,w,h,lines,o){o=o||{};let s='<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+h+'" rx="4" fill="'+(o.fill||'var(--bg)')+'" stroke="'+(o.stroke||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.dash?' stroke-dasharray="4 3"':'')+(o.op!=null?' opacity="'+o.op+'"':'')+'/>';
    const L=[].concat(lines),lh=14,y0=y+h/2-(L.length-1)*lh/2+4;
    L.forEach((t,i)=>{s+=RD.t(x+(o.left?6:w/2),y0+i*lh,t,{a:o.left?null:'middle',fs:o.fs||11,w:i===0&&o.bold?600:null,fill:o.ink})});return s}
  const arrow=(x1,y1,x2,y2,c)=>{const a=Math.atan2(y2-y1,x2-x1),h=6;return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+(c||'var(--mute)')+'" stroke-width="1.4"/><path d="M'+x2+' '+y2+' L'+(x2-h*Math.cos(a-0.45)).toFixed(1)+' '+(y2-h*Math.sin(a-0.45)).toFixed(1)+' L'+(x2-h*Math.cos(a+0.45)).toFixed(1)+' '+(y2-h*Math.sin(a+0.45)).toFixed(1)+'Z" fill="'+(c||'var(--mute)')+'"/>'};
  // flow a list of small boxes left to right, wrapping; returns {s, y}
  function flow(items,x0,y,W,o){o=o||{};let x=x0,s='';const h=22,g=4;
    items.forEach(it=>{const t=typeof it==='string'?it:it.t,w=Math.max(o.minw||0,tw(t));if(x+w>W&&x>x0){x=x0;y+=h+g}
      s+=box(x,y,w,h,t,{fill:it.fill||o.fill,stroke:it.stroke||o.stroke,ink:it.ink});x+=w+g});
    return {s,y:y+h}}

  // 1. encodings on real values (section 2)
  function enc(){const el=$('encDiag');if(!el)return;const W=RD.width(el);let s='',y=4;
    const M=D.lab?null:null;const cnt=[['large',2499355],['mini',2498787],['reasoning',2498218],['standard',2503640]];
    const rows=[
      {t:'1. Dictionary, then bit-packing: role',in:['user','assistant','user','assistant','user','assistant','user','assistant'],
       out:[{t:'dictionary: 0 = user, 1 = assistant',fill:'var(--acc2)'},{t:'codes 0 1 0 1 0 1 0 1'},{t:'1 bit each: byte aa',fill:'var(--c2)',ink:'var(--bg)'}]},
      {t:'2. Run-length: model, table sorted by model',in:['large','large','large','...','mini','...','reasoning','...','standard'],
       out:cnt.map((c,i)=>({t:i+' ('+c[0]+') x '+c[1].toLocaleString(),fill:i===0?'var(--c2)':'var(--acc2)',ink:i===0?'var(--bg)':null}))},
      {t:'3. Delta: id',in:['1','2','3','4','5','...','500'],
       out:[{t:'first value 1',fill:'var(--acc2)'},{t:'smallest delta 1'},{t:'offsets 0 0 0 0: 0 bits each',fill:'var(--c2)',ink:'var(--bg)'}]},
      {t:'4. Codec only: content (free text)',in:['835 MB plain'],
       out:[{t:'389 MB with Snappy',fill:'var(--acc2)'},{t:'223 MB with zstd',fill:'var(--c2)',ink:'var(--bg)'}]}];
    rows.forEach((r,i)=>{s+=RD.t(0,y+12,r.t,{fs:12,w:600});y+=18;
      let f=flow(r.in,0,y,W,{fill:'var(--soft)'});s+=f.s;y=f.y+4;
      s+=arrow(14,y,14,y+14,'var(--acc)')+RD.t(24,y+12,'stored as',{fs:11,fill:'var(--mute)'});y+=18;
      f=flow(r.out,0,y,W);s+=f.s;y=f.y+(i<rows.length-1?16:4)});
    el.innerHTML=RD.svg(W,y+2,s,'Four encodings applied to real values of the chat messages')}
  enc();RD.onRender(enc);RD.onResize(enc);

  // 2. row at a time against a vector at a time (section 4): now the 3D stage Fig. 2, 31_js_sc_vec.js

  // 3. late materialisation bars (section 4)
  if($('lateBars')){const f=D.lab.files.find(x=>x.sort==='random'&&x.rg===100000&&x.comp==='snappy').q.chat,C=D.full.counted;
    BARS($('lateBars'),[
      {nm:'One chat, shuffled: needed by footer',v:f.need_bytes,txt:FMT.mb(f.need_bytes),col:'var(--dim)'},
      {nm:'One chat, shuffled: DuckDB read',v:f.read_bytes,txt:FMT.mb(f.read_bytes),col:'var(--c3)',hl:true},
      {nm:'content, all 10M rows',v:C.content_all.bytes_read,txt:FMT.mb(C.content_all.bytes_read),col:'var(--dim)'},
      {nm:'content, 6,950 rows over 1,495 tokens',v:C.content_selective.bytes_read,txt:FMT.mb(C.content_selective.bytes_read),col:'var(--c2)',hl:true}]);}

  // 4. ClickHouse granules (section 7): now the 3D stage Fig. 3, 32_js_sc_ch.js

  // 8. the ASOF timeline for chat 13 (section 11)
  function asof(){const el=$('asofSvg');if(!el)return;const W=RD.width(el);let s='';
    const t0=Date.UTC(2025,8,1),t1=Date.UTC(2026,9,4),X=t=>8+(t-t0)/(t1-t0)*(W-16);
    const up=Date.UTC(2026,4,11),c13=Date.UTC(2025,8,1,1,15,18),y=40,h=22;
    s+=RD.t(8,y-8,'user of chat 13: plan history',{fs:11,fill:'var(--mute)'});
    s+='<rect x="'+X(t0)+'" y="'+y+'" width="'+(X(up)-X(t0)).toFixed(1)+'" height="'+h+'" fill="var(--acc2)"/>'+RD.t(X(t0)+6,y+15,'free',{fs:11.5,w:600});
    s+='<rect x="'+X(up).toFixed(1)+'" y="'+y+'" width="'+(X(t1)-X(up)).toFixed(1)+'" height="'+h+'" fill="var(--c4)" fill-opacity="0.75"/>'+RD.t(X(up)+6,y+15,'pro',{fs:11.5,w:600});
    s+=RD.t(X(up),y+h+14,'upgraded 2026-05-11',{a:'middle',fs:11,fill:'var(--mute)'});
    const cx=X(c13)+1;s+='<line x1="'+cx+'" x2="'+cx+'" y1="'+(y-2)+'" y2="'+(y+h+44)+'" stroke="var(--ink)" stroke-width="2"/>';
    s+=RD.t(cx+4,y+h+30,'chat 13 starts 2025-09-01',{fs:11,w:600});
    const nar=W<560,ny=y+h+56;s+=arrow(X(t1)-4,ny,cx+6,ny,'var(--bad)')+RD.t(X(t1)-6,ny-6,nar?'naive: latest plan, pro':'naive: the latest plan, pro (leak)',{a:'end',fs:11,fill:'var(--bad)',w:600});
    const ay=ny+26;s+=arrow(cx+40,ay,cx+6,ay,'var(--good)')+RD.t(cx+46,ay+4,nar?'ASOF: plan at start, free':'ASOF: the plan in force at the chat\'s start, free',{fs:11,fill:'var(--good)',w:600});
    s+=RD.t(W-8,y-8,'2026-10-04',{a:'end',fs:11,fill:'var(--mute)'});
    el.innerHTML=RD.svg(W,ay+12,s,'Timeline of one user\'s plan and the two joins')}
  asof();RD.onRender(asof);RD.onResize(asof);
  if($('asofBars')){const A=D.asof;BARS($('asofBars'),[
    {nm:'"pro" by the naive join',v:A.naive_pro,txt:A.naive_pro.toLocaleString(),col:'var(--bad)'},
    {nm:'"pro" by the ASOF join',v:A.asof_pro,txt:A.asof_pro.toLocaleString(),col:'var(--good)',hl:true},
    {nm:'leaked labels',v:A.leaked,txt:A.leaked.toLocaleString(),col:'var(--c2)'}]);}
})();
