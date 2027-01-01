// ---- Lesson 1 figures (data: window.PC.l1, written by src/lesson/make_l1.py through build_data.py) ----
(function(){
  const D=window.PC&&window.PC.l1; if(!D||!document.getElementById('l1-ccbars'))return;
  const $=id=>document.getElementById(id), esc=RD.esc, fmt=x=>Math.round(x).toLocaleString('en-GB');
  const KCOL={'title':'var(--mute)','cookie notice':'var(--c2)','menu':'var(--c4)','site banner':'var(--c3)','headings':'var(--c1)','page text':'var(--good)','links to other pages':'var(--c5)','footer':'var(--c6)'};
  const cut=(s,n)=>s.length>n?s.slice(0,n-3)+'...':s;
  // opening: the first lines, plain
  function lines(el,upto,marked,skip){
    let h='',prev='';
    D.lines.slice(0,upto).forEach(([k,t],i)=>{
      if(skip&&i>=skip[0]&&i<skip[1]){if(i===skip[0])h+='<div class="gap" style="--k:var(--line)"><i></i><span class="cut">... lines '+(skip[0]+1)+' to '+skip[1]+': the rest of the menu, then the same menu again and a banner ...</span></div>';return}
      const tag=marked&&k!==prev?'<b style="color:'+KCOL[k]+';font-family:system-ui,sans-serif;font-size:11.5px">'+esc(k)+': </b>':'';
      prev=k;
      h+='<div class="'+(marked&&k==='page text'?'t':'')+'" style="--k:'+(marked?KCOL[k]:'var(--line)')+'" title="line '+(i+1)+(marked?', '+esc(k):'')+'"><i>'+(i+1)+'</i>'+tag+esc(cut(t,90))+'</div>';
    });
    el.innerHTML=h;
  }
  lines($('l1-open'),parseInt(D.facts.l1_first_text_line,10),false,[8,32]);
  // section 8: every line, in runs of one kind; runs that are not page text start closed (open one to read its lines)
  (function(){
    const runs=[];D.lines.forEach(([k,t],i)=>{const r=runs[runs.length-1];if(r&&r.k===k)r.l.push([i,t]);else runs.push({k,l:[[i,t]]})});
    const row=(i,t,k)=>'<div class="'+(k==='page text'?'t':'')+'" style="--k:'+KCOL[k]+'"><i>'+(i+1)+'</i>'+esc(cut(t,90))+'</div>';
    $('l1-boil-lines').innerHTML=runs.map(r=>{const a=r.l[0][0]+1,b=r.l[r.l.length-1][0]+1,n=r.l.length;
      const head='<b style="color:'+KCOL[r.k]+'">'+esc(r.k)+'</b>: line'+(n>1?'s '+a+' to '+b:' '+a);
      return r.k==='page text'?'<div class="run" style="--k:'+KCOL[r.k]+'">'+head+'</div>'+row(r.l[0][0],r.l[0][1],r.k)+(n>1?'<details class="run" style="--k:'+KCOL[r.k]+'"><summary>'+(n-1)+' more line'+(n>2?'s':'')+' of page text</summary>'+r.l.slice(1).map(([i,t])=>row(i,t,r.k)).join('')+'</details>':'')
        :'<details class="run" style="--k:'+KCOL[r.k]+'"><summary>'+head+'</summary>'+r.l.map(([i,t])=>row(i,t,r.k)).join('')+'</details>'}).join('');
  })();
  $('l1-boil-leg').innerHTML=Object.keys(KCOL).map(k=>'<span><i style="background:'+KCOL[k]+'"></i>'+esc(k)+' ('+D.kinds[k].lines+(D.kinds[k].lines===1?' line, ':' lines, ')+fmt(D.kinds[k].bytes)+' bytes)</span>').join('');
  // horizontal bars
  function bars(el,rows,max,unit){
    el.innerHTML=rows.map(r=>'<div class="lab">'+esc(r[0])+(r[2]?'<small>'+esc(r[2])+'</small>':'')+'</div><div><div class="b'+(r[3]?' m':'')+'" style="width:'+Math.max(0.4,100*r[1]/max)+'%"></div></div><div class="v">'+r[4]+'</div>').join('');
  }
  bars($('l1-ccbars'),D.cc.map(r=>[r[0],r[1],r[2],r[0]!=='WARC'&&r[0]!=='WET',r[1].toFixed(2)+' TiB']),76.08);
  const tot=D.after_url, L=D.langs.map(r=>[r[0],r[1],'',r[0]!=='English',fmt(r[1])+' ('+(100*r[1]/tot).toFixed(1)+'%)']);
  L.push(['other '+D.facts.l1_pool_langs_other+' languages, and no answer',D.other[0],'',true,fmt(D.other[0])+' ('+(100*D.other[0]/tot).toFixed(1)+'%)']);
  bars($('l1-langbars'),L,D.langs[0][1]);
  // the three records of one capture
  const KEYS=/^(WARC-Type|WARC-Target-URI|WARC-Date|WARC-Record-ID|Content-Length|WARC-Payload-Digest|WARC-Identified-Payload-Type|WARC-Concurrent-To|WARC-Refers-To|WARC-Identified-Content-Language)(:)/gm;
  const hl=s=>esc(s).replace(KEYS,'<b>$1</b>$2');
  const htmlLines=D.rec.html.split('\n').filter(l=>l.trim()).slice(0,9).map(l=>cut(l.trim().replace(/\s+/g,' '),110)).join('\n');
  const blk=(k,col,size,body)=>'<div class="l1-blk" style="--k:'+col+'"><div class="k">'+k+'<span>'+size+'</span></div><pre class="l1-rec">'+body+'</pre></div>';
  $('l1-rec').innerHTML=
    blk('1. request','var(--mute)','block 338 bytes',hl(D.rec.request.split('\n').slice(0,9).join('\n'))+'\n<span class="cut">... and the HTTP request: GET, User-Agent: CCBot/2.0 ...</span>')+
    blk('2. response','var(--c1)','block '+D.facts.l1_block+' bytes',hl(D.rec.response)+'\n\n'+esc(D.rec.http)+'\n\n<span class="cut">... then '+D.facts.l1_html_lines+' lines of HTML (section 3 shows the first ones)</span>')+
    blk('3. metadata','var(--c5)','block 201 bytes',hl(D.rec.metadata.split('\n').slice(0,3).join('\n'))+'\n<span class="cut">...</span>\n\n'+esc(D.rec.meta_body));
  // same capture three ways
  const wat=JSON.stringify(D.wat,null,1);
  const wetText=D.lines.slice(0,12).map(l=>cut(l[1],80)).join('\n');
  $('l1-three').innerHTML=
    '<details class="l1-more"><summary>WARC: the first lines of the HTML ('+D.facts.l1_html+' bytes in all)</summary>'+blk('WARC: the HTML','var(--c1)',D.facts.l1_html+' bytes',esc(htmlLines))+'</details>'+
    '<details class="l1-more"><summary>WAT: the start of its JSON record ('+D.facts.l1_wat_resp+' bytes in all)</summary>'+blk('WAT: metadata as JSON','var(--c3)',D.facts.l1_wat_resp+' bytes',esc(wat))+'</details>'+
    blk('WET: the text','var(--good)',D.facts.l1_wet_bytes+' bytes of text',hl(D.rec.wet_head.split('\n').filter(l=>/^(WARC-Type|WARC-Target-URI|WARC-Refers-To|WARC-Identified-Content-Language)/.test(l)).join('\n'))+'\n<span class="cut">... and the text, one line per block:</span>\n'+esc(wetText));
  // doc ids
  const ids=[[0,11998,'our page'],[17,42,'another page'],[155,317,'the check below']];
  $('l1-idfig').innerHTML=ids.map(([w,n,why])=>{const doc=w*100000+n;const s=String(doc);const nn=String(n).padStart(5,'0');const head=s.length>5?s.slice(0,s.length-5):'0';
    return '<div class="l1-id"><span class="a">'+head+'</span><span class="b2">'+nn+'</span></div><p class="small" style="text-align:center;margin:-4px 0 12px">doc '+s+' = WARC <b style="color:var(--c1)">'+w+'</b> × 100,000 + place <b style="color:var(--c5)">'+n+'</b> ('+why+')</p>'}).join('');
  // one sentence, three tokenizers
  const TN=[['sparrow','sparrow',D.facts.l1_v_sparrow],['gpt2','GPT-2',D.facts.l1_v_gpt2],['qwen2.5','Qwen2.5',D.facts.l1_v_qwen]];
  $('l1-tokfig').innerHTML=TN.map(([k,name,v])=>'<div class="l1-tkh">'+name+': '+D.split[k].length+' tokens <span>(vocabulary '+v+')</span></div><div class="l1-tk">'+D.split[k].map(t=>'<span>'+esc(t)+'</span>').join('')+'</div>').join('');
  // bits per byte
  const B=D.c4.bits, rowsT=[['sparrow',D.c4.tokens.sparrow,true],['GPT-2',D.c4.tokens.gpt2,false],['Qwen2.5',D.c4.tokens['qwen2.5'],false]];
  $('l1-bpbfig').innerHTML='<div class="l1-chain"><div>total, all of the C4 reference set<div class="v">'+fmt(B)+' bits</div></div><div class="op">divided by ...</div>'+
    rowsT.map(([n,t,m])=>'<div>... '+fmt(t)+' '+n+' tokens'+(m?' (measured)':' (same probability)')+'<div class="v">'+(B/t).toFixed(3)+' bits per token</div></div>').join('')+
    '<div style="border-color:var(--acc)">... '+fmt(D.c4.bytes)+' UTF-8 bytes (any tokenizer)<div class="v">'+(B/D.c4.bytes).toFixed(3)+' bits per byte</div></div></div>';
})();
