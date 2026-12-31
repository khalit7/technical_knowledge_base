// written by src/old/make_old.py from the older Decontamination page's 32_js_dgpii.js, 23_js_dg_rd2.js (sections 7, 8), 24_js_dg_vis.js (sections 7, 8), 33_js_dgprov.js at commit 8af9c10ea; draws in the Advanced tab; do not edit by hand
// ---- PII detector lab (t-dgpii) ----
(function(){
  const E=RD.esc,$=id=>document.getElementById(id),P=DG.pii;if(!P||!$('dgpl-rows'))return;
  const NOT_ID={DATE_TIME:1,URL:1,NRP:1};
  let det='datatrove';
  const short={EMAIL_ADDRESS:'EMAIL',PHONE_NUMBER:'PHONE',IP_ADDRESS:'IP',CREDIT_CARD:'CARD',IBAN_CODE:'IBAN',US_SSN:'ID',US_PASSPORT:'ID',UK_NINO:'ID',US_DRIVER_LICENSE:'ID',US_BANK_NUMBER:'ID'};
  function spans(r){const th=+$('dgpl-th').value,ids=$('dgpl-ty').value==='ids';
    return (r.det[det]||[]).filter(x=>det!=='presidio'||(x.p>=th&&!(ids&&x.t.split('/').every(t=>NOT_ID[t]))))}
  const ov=(a,b)=>a.s<b.e&&b.s<a.e;
  function render(){
    $('dgpl-thv').textContent=(+$('dgpl-th').value).toFixed(2);
    const pres=det==='presidio';$('dgpl-th').disabled=!pres;$('dgpl-ty').disabled=!pres;
    const masked=$('dgpl-view').value==='masked';
    let found={},tot={},fa=0,faN=0,h='';
    P.rows.forEach(r=>{const sp=spans(r);
      r.gold.forEach(g=>{tot[g.t]=(tot[g.t]||0)+1;if(sp.some(x=>ov(x,g)))found[g.t]=(found[g.t]||0)+1});
      sp.forEach(x=>{if(!r.gold.some(g=>ov(x,g)))fa++});
      // build marked text: boundaries from gold and spans
      const cuts=new Set([0,r.text.length]);r.gold.concat(sp).forEach(x=>{cuts.add(x.s);cuts.add(x.e)});
      const cs=[...cuts].sort((a,b)=>a-b);let s='';
      if(masked){let pos=0;sp.slice().sort((a,b)=>a.s-b.s).forEach(x=>{if(x.s<pos)return;s+=E(r.text.slice(pos,x.s))+'<span class="mask">&lt;'+E(short[x.t.split('/')[0]]||x.t.split('/')[0])+'&gt;</span>';pos=x.e});s+=E(r.text.slice(pos))}
      else for(let i=0;i+1<cs.length;i++){const a=cs[i],b=cs[i+1],seg={s:a,e:b};if(a===b)continue;
        const g=r.gold.find(x=>ov(x,seg)),d=sp.find(x=>ov(x,seg));const t=E(r.text.slice(a,b));
        if(g&&d)s+='<span class="hit" title="'+E(g.t)+' found as '+E(d.t)+'">'+t+'</span>';
        else if(g)s+='<span class="miss" title="'+E(g.t)+' missed">'+t+'</span>';
        else if(d)s+='<span class="fa" title="flagged as '+E(d.t)+'">'+t+'</span>';
        else s+=t;
        if(g&&b===g.e)s+='<span class="tg">'+E(g.t)+'</span>'}
      h+='<div class="dgpl-row"><span class="id">'+r.id+'</span>'+s+(r.neg?'<span class="neg">hard negative: '+E(r.neg)+'</span>':'')+'</div>'});
    $('dgpl-rows').innerHTML=h;
    const nf=Object.values(found).reduce((a,b)=>a+b,0),nt=Object.values(tot).reduce((a,b)=>a+b,0);
    $('dgpl-stats').innerHTML=RD.stat('recall',Math.round(100*nf/nt)+'%',nf+' of '+nt+' gold spans')+RD.stat('false alarms',fa,'detections overlapping no gold span')+
      RD.stat('missed types',Object.keys(tot).filter(t=>!found[t]).join(', ')||'none','no span of this type found')+RD.stat('best type',Object.keys(tot).sort((a,b)=>(found[b]||0)/tot[b]-(found[a]||0)/tot[a])[0],'highest recall');
  }
  $('dgpl-det').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;det=b.dataset.m;$('dgpl-det').querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));render()});
  ['dgpl-th','dgpl-ty','dgpl-view'].forEach(id=>$(id).addEventListener('input',render));
  // real text
  (function(){const R=P.real||{},dets=Object.keys(R);if(!dets.length){$('dgpl-real').innerHTML='<p class="small">Not run yet.</p>';return}
    const types=[...new Set(dets.flatMap(d=>Object.keys(R[d].spans||{})))].sort();
    let h='<div class="tw"><table><thead><tr><th>Detector, set</th>'+types.map(t=>'<th class="num">'+E(t)+'</th>').join('')+'</tr></thead><tbody>';
    dets.forEach(d=>{h+='<tr><td>'+E(d)+'</td>'+types.map(t=>'<td class="num">'+((R[d].spans||{})[t]||'')+'</td>').join('')+'</tr>'});
    $('dgpl-real').innerHTML=h+'</tbody></table></div><p class="small">Cells: detections (spans). '+E(P.real_note||'')+'</p>'})();
  RD.onRenderAdv(render);
  render();
})();

(function(){
  const E=RD.esc, $=id=>document.getElementById(id), f=n=>n==null?'-':Number(n).toLocaleString('en-GB');
  const C=DG.corpora;
  // section 7: PII detectors
  const ps=$('dg-pii-sum'), PI=DG.pii;
  if(ps&&PI){const S=PI.summary, G=PI.gold_types, types=Object.keys(G);
    const names={datatrove:'datatrove PIIFormatter',dolma:'Dolma pii_regex_v1',extra:'extra regexes (root lab)',presidio:'Presidio, all types',presidio_ids:'Presidio, identifiers only',presidio_05:'Presidio, identifiers, score at least 0.5'};
    let h='<div class="tw"><table><thead><tr><th>Detector</th>'+types.map(t=>'<th class="num">'+t+'<br><span class="mute">'+G[t]+'</span></th>').join('')+'<th class="num">recall</th><th class="num">false alarms</th></tr></thead><tbody>';
    Object.keys(names).forEach(k=>{const s=S[k];if(!s)return;h+='<tr><td>'+names[k]+'</td>'+types.map(t=>'<td class="num">'+(s.hit[t]||0)+'</td>').join('')+'<td class="num"><b>'+Math.round(100*s.recall)+'%</b></td><td class="num">'+s.false_alarms+'</td></tr>'});
    ps.innerHTML=h+'</tbody></table></div><p class="small mute">Columns: gold spans of each type (count under the name) that the detector overlapped. "Identifiers only" drops Presidio\'s DATE_TIME, URL and NRP results.</p>'}
  // section 8: opt-out signals
  const ov=$('dg-opt-view'), O=DG.optout, RN=DG.robots_now;
  if(ov&&O&&RN){const c=RN.counts,b=RN.blocked_by_agent;
    let h='<div class="out">'+RD.stat('raw responses, July 2024',f(O.records),'one WARC file')+RD.stat('with a noai tag or header',f((O.records_meta_noai||0)+(O.records_header_noai||0)),'meta robots or X-Robots-Tag')+
      RD.stat('with tdm-reservation: 1',f((O.records_meta_tdm_reservation||0)+(O.records_header_tdm_reservation||0)),'TDMRep meta or header')+RD.stat('with Content-Usage header',f(O.records_header_content_usage||0),'IETF aipref draft')+'</div>';
    h+='<div class="out">'+RD.stat('FineWeb kept from this WARC',f(c.docs),'documents')+RD.stat('whose host now has a robots.txt',f(c.with_robots),RN.date)+RD.stat('now blocked for an AI trainer',f(c.blocked_any_ai_trainer),(100*c.blocked_any_ai_trainer/c.docs).toFixed(1)+'% of kept documents')+RD.stat('now blocked for every crawler (*)',f(c.blocked_star),'')+'</div>';
    h+='<p class="small">Unreachable hosts: '+f(c.unreachable)+'; no robots.txt (4xx): '+f(c.no_robots_4xx_or_other)+'; server errors: '+f(c.server_error)+'. Documents kept in FineWeb that carried a noai signal in 2024: '+f((O.fineweb_kept_meta_noai||0)+(O.fineweb_kept_header_noai||0))+'.</p>';
    ov.innerHTML=h}
})();
(function(){
  if(!window.DG||!document.getElementById('dg-piisum-view'))return;
  const E=RD.esc,$=id=>document.getElementById(id),f=n=>Number(n).toLocaleString('en-GB');
  const T=(x,y,s,o)=>{o=o||{};return '<text x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" font-size="'+(o.fs||11)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.fill?' style="fill:'+o.fill+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+s+'</text>'};
  const R=(x,y,w,h,fill,o)=>{o=o||{};return '<rect x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" width="'+Math.max(0,w).toFixed(1)+'" height="'+h.toFixed(1)+'" rx="'+(o.rx==null?2:o.rx)+'" style="fill:'+fill+(o.stroke?';stroke:'+o.stroke+';stroke-width:'+(o.sw||1):'')+(o.dash?';stroke-dasharray:'+o.dash:'')+'"/>'};
  const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" style="stroke:'+c+';stroke-width:'+(o.sw||1)+(o.dash?';stroke-dasharray:'+o.dash:'')+'"/>'};
  const svg=(w,h,body,label)=>'<svg viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+E(label)+'">'+body+'</svg>';
  const COPY='var(--bad)',GREY='var(--c5)',FP='var(--dim)',ACC='var(--acc)';
  const FIG=[];const reg=(id,fn)=>FIG.push([id,fn]);
  function drawAll(){FIG.forEach(([id,fn])=>{const el=$(id);if(el&&el.offsetParent!==null)el.innerHTML=fn(Math.floor(RD.width(el)))})}
  const C={};DG.corpora.forEach(c=>C[c.key]=c);

  // ---------- section 7: PII detectors, recall and false alarms ----------
  reg('dg-piisum-view',w=>{
    const S=DG.pii.summary,names=[['datatrove','datatrove PIIFormatter'],['dolma','Dolma pii_regex_v1'],['extra','extra regexes'],['presidio','Presidio, all types'],['presidio_ids','Presidio, identifiers'],['presidio_05','Presidio, ids, score >= 0.5']];
    const narrow=w<560,lw=narrow?0:180,x0=lw,bw=w-x0-4,sc=bw*0.62/100,mfa=Math.max(...names.map(n=>S[n[0]].false_alarms));let y=4,h='';
    names.forEach(([k,n])=>{const s=S[k];let yy=y;if(narrow){h+=T(0,y+11,n,{w:600});yy+=14}else h+=T(0,y+15,n,{w:600});
      const r=Math.round(100*s.recall);h+=R(x0,yy+4,r*sc,11,ACC,{rx:1})+T(x0+r*sc+5,yy+14,r+'% recall',{})+
        R(x0,yy+18,s.false_alarms/mfa*bw*0.62,6,'var(--bad)',{rx:1})+T(x0+s.false_alarms/mfa*bw*0.62+5,yy+25,s.false_alarms+' false alarms',{cls:'m'});y+=narrow?46:34});
    return svg(w,y,h,'Recall and false alarms of each PII detector on the synthetic set')});

  // ---------- section 8: robots.txt now, per AI token ----------
  reg('dg-opt-svg',w=>{
    const b=DG.robots_now.blocked_by_agent,c=DG.robots_now.counts,ag=Object.keys(b).sort((x,y)=>b[y]-b[x]);
    const lw=Math.min(150,Math.round(w*0.38)),x0=lw+4,vw=110,bw=w-x0-vw,mx=c.blocked_any_ai_trainer;let y=4,h='';
    const row=(n,v,col,bold)=>{h+=T(0,y+14,n,{w:bold?600:400})+R(x0,y+4,bw*v/mx,13,col,{rx:1})+T(x0+bw*v/mx+4,y+14,f(v)+' ('+(100*v/c.docs).toFixed(1)+'%)',{});y+=22};
    row('any AI trainer',c.blocked_any_ai_trainer,COPY,true);ag.forEach(a=>row(E(a),b[a],ACC));
    return svg(w,y+2,h,'FineWeb documents from the running example whose site now blocks each AI crawler token')});

  RD.onRenderAdv(drawAll);RD.onResizeAdv(drawAll);
  document.querySelectorAll('#t-adv details.dp').forEach(d=>d.addEventListener('toggle',drawAll));
  drawAll();
})();
// ---- Reading 9, Fig. 4: the provenance stepper (was the Provenance tab). Its steps are explained by the step list sx-pv on the left (2026-11-09);
// the chain shows each step's title, and the current step's fields in full, so the card stays short enough to stay in view. ----
(function(){
  const E=RD.esc,$=id=>document.getElementById(id),V=DG.prov;if(!V||!$('pv-chain'))return;
  const f=n=>Number(n).toLocaleString('en-GB'),w=V.warc,fw=V.fineweb,fe=V.fineweb_edu||{},rn=V.robots_now||{agents:{}},r0=V.run0||{};
  const kv=o=>'<dl class="pv-kv">'+Object.entries(o).map(([k,v])=>'<dt>'+E(k)+'</dt><dd>'+E(v)+'</dd>').join('')+'</dl>';
  const ag=rn.agents||{};
  const S=[
    {h:'1. The page on its website',k:{url:w.url,'robots.txt now':Object.keys(ag).map(a=>a+(ag[a]?' allowed':' blocked')).join(', ')+' ('+(DG.robots_now?DG.robots_now.date:'')+')'},
     lic:'<b>Terms:</b> FDA: "Unless otherwise noted, the contents of the FDA website ... are not copyrighted. They are in the public domain". Most pages are not: the page\'s own copyright is the bottom licence layer.',
     rm:'Removal here is the site owner\'s: robots.txt, or taking the page down.'},
    {h:'2. Common Crawl fetches it',k:{crawl:w.crawl+', segment '+w.segment,'WARC file':w.file,'record id':w.record_id,'fetched':w.date,'offset, length':f(w.offset)+', '+f(w.length)+' bytes (gzip member)','HTTP':w.http_status+', '+w.content_type,'X-Robots-Tag':w.x_robots_tag||'none','meta robots':(w.meta_robots||[]).length?w.meta_robots.join(' '):'none'},
     lic:'<b>Terms:</b> Common Crawl\'s terms of use apply to the archive; they do not change the page\'s copyright.',
     rm:'Common Crawl honours CCBot rules at crawl time and publishes an opt-out ledger for later requests; old crawls stay downloadable.'},
    {h:'3. Extraction and filtering (run0)',k:{'HTML bytes':f(w.html_bytes),'extracted text':(r0.extracted?f(r0.extracted.chars):'?')+' characters (trafilatura)','language':'en, score '+(r0.filtered?r0.filtered.language_score.toFixed(3):'?'),'filters':'URL blocklist, Gopher repetition and quality, C4, FineWeb rules: passed','kept fields':(r0.final?r0.final.metadata_keys.join(', '):'')},
     lic:'<b>Terms:</b> unchanged: extraction is copying.',rm:'run0 writes every removed document with its reason under removed/<step>/, so "why was this dropped" is a lookup.'},
    {h:'4. Deduplication and PII',k:{'MinHash':'kept (its own cluster; the cluster id is in the metadata)','PII step':'PIIFormatter ran; no email or public IP in this page'},
     lic:'',rm:'If a person asked for removal here, the record id finds every copy; near-duplicates of it are found through the MinHash cluster id.'},
    {h:'5. FineWeb row',k:{id:fw.id,dump:fw.dump,date:fw.date,file_path:fw.file_path,token_count:f(fw.token_count)+' (GPT-2 tokens)',language_score:fw.language_score},
     lic:'<b>Terms:</b> FineWeb is released under ODC-By 1.0, and its card adds that use is subject to Common Crawl\'s terms: a second layer over the page\'s own.',
     rm:'FineWeb has a PII removal form; a removal is a filter on id or url.'},
    {h:'6. FineWeb-Edu row',k:{'educational score':fe.score!=null?fe.score.toFixed(2):'not in FineWeb-Edu','int_score':fe.int_score!=null?fe.int_score+' (kept: threshold 3)':''},
     lic:'',rm:'Same id again.'},
    {h:'7. Into a training run',k:{'tokenised shard':'ids of tokens, usually no document id','what to keep beside it':'document id, source, licence field, signals present, data version, decontamination and PII actions'},
     lic:'<b>Obligations:</b> an EU general-purpose model provider must publish a summary of training content (top domains, opt-out protocols honoured); it is computed from these fields.',
     rm:'Without a document-to-shard index, removing this page means re-tokenising; with one, it means rebuilding one shard.'}];
  $('pv-chain').innerHTML=S.map((s,i)=>'<div class="pv-st" id="pv-'+i+'"><h4>'+E(s.h)+'</h4>'+kv(s.k)+(s.lic?'<div class="pv-lic">'+s.lic+'</div>':'')+'<div class="pv-rm">'+E(s.rm)+'</div></div>').join('');
  function draw(i){S.forEach((_,k)=>{const el=$('pv-'+k);el.classList.toggle('done',k<i);el.classList.toggle('cur',k===i)})}
  RD.anim({card:'dg-prov',ctl:'pv-ctl',n:S.length,draw,ms:4200,label:'Step',list:'sx-pv'});
  const ds=[['Motivation','Teach data curation on real data: one WARC through a FineWeb-style pipeline so every page of the topic measures the same documents.'],
    ['Composition','20,991 responses from one Common Crawl WARC (CC-MAIN-2024-30, file 00000); 2,617 English documents kept. Web pages of every kind; may contain personal data and offensive text.'],
    ['Collection','Common Crawl\'s July 2024 crawl (CCBot, robots.txt honoured at crawl time), downloaded 2026-10-14 with sha256 recorded.'],
    ['Preprocessing','datatrove 0.10.1: URL filter, trafilatura, lid.176 English > 0.65, Gopher, C4 and FineWeb rules, MinHash within the file, PIIFormatter (emails, public IPs). Every removed document kept with its reason.'],
    ['Uses','Teaching and measurement on this topic\'s pages. Not for training models: one file is too small, and the removed sets are not scrubbed.'],
    ['Distribution','Not redistributed: the repository keeps ids, counts and short scrubbed excerpts; the data stays in a local scratch folder.'],
    ['Maintenance','Rebuildable from the README\'s commands and checksums; the macOS scratch cleaner deletes files after 3 days unused.']];
  $('pv-ds').innerHTML=ds.map(d=>'<div><b>'+E(d[0])+'</b>'+E(d[1])+'</div>').join('');
})();
