// Advanced: small files (A5) and the warehouse bill (A1)
window.FMT={
  mb:b=>b>=1e9?(b/1e9).toFixed(2)+' GB':b>=1e8?(b/1e6).toFixed(0)+' MB':b>=1e6?(b/1e6).toFixed(1)+' MB':b>=1e3?(b/1e3).toFixed(1)+' KB':b+' B',
  ms:v=>v>=1000?(v/1000).toFixed(2)+' s':v>=10?v.toFixed(0)+' ms':v.toFixed(1)+' ms',
  usd:v=>v>=100?'$'+Math.round(v).toLocaleString():v>=1?'$'+v.toFixed(2):v>=0.01?'$'+v.toFixed(3):'$'+v.toFixed(5)
};
// horizontal bars, log or linear; rows [{nm, v, txt, col, hl}]
window.BARS=function(el,rows,opt){opt=opt||{};
  const vs=rows.map(r=>r.v).filter(v=>v>0),mx=Math.max(...vs),mn=Math.min(...vs);
  const f=opt.log?(v=>v<=0?0:Math.max(2,100*(Math.log10(v)-Math.log10(mn/3))/(Math.log10(mx)-Math.log10(mn/3)))):(v=>Math.max(1,100*v/mx));
  el.innerHTML=rows.map(r=>'<div class="row'+(r.hl?' hl':'')+'"><div class="nm" title="'+RD.esc(r.nm)+'">'+r.nm+'</div><div class="track"><div class="fill" style="width:'+f(r.v).toFixed(1)+'%;background:'+(r.col||'var(--acc)')+'"></div></div><div class="val">'+r.txt+'</div></div>').join('');
};
(function(){
  const $=id=>document.getElementById(id),CHK=window.CHK=window.CHK||{};
  // small files
  const S=D.small,ks=Object.keys(S).sort((a,b)=>a-b);
  BARS($('sfBars'),ks.map(k=>({nm:S[k].files.toLocaleString()+' file'+(S[k].files>1?'s':''),v:S[k].ms,txt:FMT.ms(S[k].ms),col:k==='1'?'var(--c3)':'var(--c2)'})),{log:true});
  $('sfNote').innerHTML='Tokens per model over the same 10M rows, median of 5 warm runs (log scale). On disk: '+ks.map(k=>S[k].files.toLocaleString()+' files '+FMT.mb(S[k].bytes)).join('; ')+'. DuckDB split the requested 1,000 and 10,000 files into '+S['1000'].files.toLocaleString()+' and '+S['10000'].files.toLocaleString()+'. Compacting the '+D.compaction.from_files.toLocaleString()+' files back into one took '+D.compaction.seconds+' s.';
  // warehouse bill
  const ROWS=[1e7,1e8,1e9,1e10],REF=[1,24,288,1440,8640];
  // BigQuery logical bytes at 10M rows: model strings (2 + UTF-8 length) and tokens INT64 (8 bytes); see recompute.py
  const cnt={large:2499355,mini:2498787,reasoning:2498218,standard:2503640};
  const B10=Object.keys(cnt).reduce((a,k)=>a+cnt[k]*(2+k.length),0)+1e7*8;
  CHK.bq=B10;
  function wh(){
    const n=ROWS[+$('whRows').value],r=REF[+$('whRef').value];
    $('whRowsV').textContent=n.toLocaleString();$('whRefV').textContent=r.toLocaleString()+(r===288?' (every 5 minutes)':r===8640?' (every 10 s)':r===1440?' (every minute)':'');
    const bytes=Math.max(10e6,B10*n/1e7),bq=bytes/Math.pow(2,40)*6.25;
    const sf=60/3600*1*3,rsq=60/3600*8*0.375;
    const busy=r>=1440;
    $('whOut').innerHTML=RD.stat('BigQuery on demand',FMT.usd(bq)+' a query',FMT.mb(bytes)+' billed; '+FMT.usd(bq*r*30)+' a month (before the free TiB)')+
      RD.stat('Snowflake XS, Enterprise',busy?FMT.usd(24*3)+' a day':FMT.usd(sf)+' a refresh',busy?'never suspends: 24 credit-hours a day at $3; '+FMT.usd(24*3*30)+' a month':'60 s minimum = 1/60 credit at $3; '+FMT.usd(sf*r*30)+' a month')+
      RD.stat('Redshift Serverless, 8 RPU',busy?FMT.usd(24*8*0.375)+' a day':FMT.usd(rsq)+' a refresh',busy?'never idle: 8 RPU x 24 h x $0.375; '+FMT.usd(24*8*0.375*30)+' a month':'60 s x 8 RPU x $0.375 per RPU-hour; '+FMT.usd(rsq*r*30)+' a month');
    $('whNote').innerHTML='BigQuery scales with the bytes the query reads, so it grows with the table; the other two charge for time awake, so they grow with how often the dashboard refreshes, and at one refresh a minute or more the warehouse never suspends. Assumes the query runs in under a minute on the smallest size at every table size, which stops being true somewhere in the billions of rows. Prices: list, US region, 2026-10-04.';
  }
  $('whRows').addEventListener('input',wh);$('whRef').addEventListener('input',wh);wh();
})();
