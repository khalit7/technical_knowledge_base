// ---- Advanced: tables, ACME stepper, lifetimes, rotation, trust stores; from the older TLS page (its 23_js_read_a.js and 25_js_read_b.js) ----
window.TLS={fmt:n=>Number(n).toLocaleString('en-US')};
(function(){
  const D=window.D,fmt=TLS.fmt,esc=RD.esc;
  // the X.509 field table, from the api.anthropic.com leaf in the survey
  const host=D.pub.hosts.find(h=>h.host==='api.anthropic.com'),L=host.chain[0];
  const rows=[
    ['Subject',L.subject,'Who the certificate is about. Only informational now: names are checked in the SAN.'],
    ['Subject Alternative Name',L.san_first.join(', '),'The names the certificate is valid for ('+L.san_count+' here). The only place hostnames are matched.'],
    ['Issuer',L.issuer,'The CA that signed it. The next certificate in the chain must have this as its subject.'],
    ['Validity',L.not_before+' to '+L.not_after+' ('+L.validity_days.toFixed(0)+' days)','Outside this window every client refuses it.'],
    ['Public key',L.key,'The key whose private half signs CertificateVerify in every handshake.'],
    ['Signature algorithm',L.sig,'How the issuer signed this certificate.'],
    ['Extended Key Usage',L.eku.join(', '),'What it may be used for. serverAuth only: it cannot authenticate a client (section 7).'],
    ['Certificate policy',L.policy.join(', ')||'none','DV: the CA checked domain control only.'],
    ['Embedded SCTs',L.scts+' (two CT logs)','Proof it was published in Certificate Transparency logs (section 5).'],
    ['Revocation pointers',(L.crl_url?'CRL URL':'no CRL')+', '+(L.ocsp_url?'OCSP URL':'no OCSP URL'),'Where a client could check revocation (section 6).'],
    ['Issuer URL (AIA)',L.ca_issuers_url||'none','Where to download the issuer certificate; browsers use it to repair missing intermediates, most libraries do not.'],
    ['Size',fmt(L.der_bytes)+' bytes (DER)','Each certificate is sent in every full handshake.']];
  document.getElementById('x509-tab').innerHTML='<table><thead><tr><th>Field</th><th>Value</th><th>What it is for</th></tr></thead><tbody>'+rows.map(r=>'<tr><td><b>'+r[0]+'</b></td><td style="overflow-wrap:anywhere"><code>'+RD.esc(r[1])+'</code></td><td>'+r[2]+'</td></tr>').join('')+'</tbody></table>';

  // the public survey table
  const short=s=>{const m=/CN=([^,]+)/.exec(s);return m?m[1]:s};
  document.getElementById('pub-tab').innerHTML='<table><thead><tr><th>Host</th><th>Leaf issued by</th><th>Leaf key</th><th class="num">Validity</th><th class="num">Sent</th><th>Last certificate sent</th><th>Key exchange</th></tr></thead><tbody>'+
    D.pub.hosts.map(h=>{const c=h.chain,last=c[c.length-1];const pq=/MLKEM/.test(h.group||'');
      return '<tr><td><code>'+h.host+'</code></td><td>'+RD.esc(short(c[0].issuer))+'</td><td>'+c[0].key+'</td><td class="num">'+c[0].validity_days.toFixed(0)+' d</td><td class="num">'+c.length+'</td><td>'+RD.esc(short(last.subject))+(last.subject===last.issuer?'':' <span class="mute">signed by '+RD.esc(short(last.issuer))+'</span>')+'</td><td>'+(pq?'<span class="ok">X25519MLKEM768</span>':'X25519')+'</td></tr>'}).join('')+'</tbody></table>';
  // ACME stepper
  (function(){
    const L=D.acme.log,starts=[];L.forEach((e,i)=>{if(/^new order for/.test(e.step)&&!/retried/.test(e.step)&&!(i>0&&/^new order for/.test(L[i-1].step)))starts.push(i)});
    const segs=[{n:'HTTP-01 issuance (account, order, validation, finalize, ARI)',a:0,b:starts[1]},{n:'DNS-01, wildcard *.llm.test',a:starts[1],b:starts[2]},{n:'6-day "shortlived" profile',a:starts[2],b:starts[3]},{n:'Failed validation',a:starts[3],b:L.length}];
    let seg=0;const pick=document.getElementById('acme-pick'),out=document.getElementById('acme-step');
    pick.innerHTML=segs.map((s,i)=>'<button data-m="'+i+'"'+(i===0?' class="on"':'')+'>'+esc(s.n)+'</button>').join('');
    const js=o=>esc(typeof o==='string'?o:JSON.stringify(o,null,1));
    function draw(i){
      const s=segs[seg],e=L[s.a+i];if(!e)return;
      let h='<div class="an-cap">';
      if(e.m==='local')h+='<p>Done by the client on its own infrastructure (here, through the challenge test server\'s API): no ACME message.</p></div><pre class="blk">'+js(e.body)+'</pre>';
      else{
        h+='<p><code>'+esc(e.m)+' '+esc(e.url||'')+'</code> &rarr; <b>'+e.st+'</b>'+(e.loc?' <span class="mute">Location: '+esc(e.loc)+'</span>':'')+(e.ra?' <span class="mute">Retry-After: '+esc(e.ra)+'</span>':'')+'</p></div>';
        if(e.prot)h+='<div class="grid"><div><div class="small mute">JWS protected header (signed)</div><pre class="blk">'+js(e.prot)+'</pre></div><div><div class="small mute">payload'+(e.m==='POST-as-GET'?' (empty: a signed GET)':'')+'</div><pre class="blk">'+(e.pl==null?'""':js(e.pl))+'</pre></div></div>';
        h+='<div class="small mute">response</div><pre class="blk">'+js(e.body)+'</pre>';
      }
      out.innerHTML=h;
    }
    // the step list on the left: one item per recorded message (the step's name, then the method and status); the card keeps the JSON
    const ol=document.getElementById('sx-acme');
    function list(){const sg=segs[seg];ol.innerHTML=L.slice(sg.a,sg.b).map(e=>'<li><b>'+esc(e.step.charAt(0).toUpperCase()+e.step.slice(1))+'.</b> '+(e.m==='local'?'On the client\'s own infrastructure, no ACME message.':'<code>'+esc(e.m)+'</code> &rarr; '+e.st)+'</li>').join('')}
    list();
    const a=RD.anim({card:'acme-card',ctl:'acme-ctl',n:segs[0].b-segs[0].a,draw,ms:3800,label:'ACME message',list:'sx-acme'});
    RD.seg(pick,m=>{seg=+m;list();a.reset(segs[seg].b-segs[seg].a,'sx-acme')});
    const ari=L.find(e=>/ARI/.test(e.step));
    const w=ari.body.suggestedWindow,iss=L.find(e=>/download the certificate/.test(e.step));
    document.getElementById('ari-txt').textContent='from '+w.start.slice(0,10)+' to '+w.end.slice(0,10)+' for the 90-day certificate it issued on '+D.acme.recorded+', that is about two thirds of the way through its life';
  })();

  // CAA and CT summaries
  (function(){
    const c=D.ct.caa,doms=Object.keys(c);
    const issuers=d=>[...new Set(c[d].filter(x=>/issue "/.test(x)).map(x=>x.split('"')[1].split(';')[0]))];
    document.getElementById('caa-txt').innerHTML=doms.map(d=>'<code>'+d+'</code> '+(c[d].length?'allows '+issuers(d).join(', '):'<b>publishes none</b> (any CA may issue)')).join('; ')+'.';
    const logs=D.ct.logs;const ops=[...new Set(logs.map(l=>l.operator))];
    const per=D.pub.hosts.map(h=>h.chain[0].scts);
    document.getElementById('ct-txt').textContent=per.filter(n=>n===2).length+' leaves with 2 SCTs (all valid under 180 days) and '+per.filter(n=>n===3).length+' with 3 (the ones over 180 days), from '+logs.length+' different logs run by '+ops.join(', ')+'.';
  })();

  // lifetimes chart
  (function(){
    const el=document.getElementById('life-fig');
    const t=s=>Date.parse(s+'T00:00:00Z'),X0=t('2025-01-01'),X1=t('2030-01-01');
    const steps=[['2025-01-01',398,398],['2026-03-15',200,200],['2027-03-15',100,100],['2029-03-15',47,10]];
    function draw(){
      const W=Math.max(300,Math.min(860,RD.width(el))),H=230,ml=40,mr=22,mt=12,mb=34;
      const x=d=>ml+(W-ml-mr)*(t(d)-X0)/(X1-X0),y=v=>mt+(H-mt-mb)*(1-v/420);
      let s='';
      [0,100,200,300,400].forEach(v=>{s+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(ml-4,y(v)+4,v,{a:'end',fill:'var(--mute)'})});
      ['2025','2026','2027','2028','2029','2030'].forEach(yr=>{const xx=x(yr+'-01-01');s+='<line x1="'+xx+'" x2="'+xx+'" y1="'+mt+'" y2="'+(H-mb)+'" stroke="var(--line)"/>'+RD.t(xx,H-mb+14,yr,{a:'middle',fill:'var(--mute)'})});
      const path=k=>{let p='';steps.forEach((st,i)=>{const nx=i+1<steps.length?steps[i+1][0]:'2030-01-01';p+=(i?'L':'M')+x(st[0])+' '+y(st[k])+' L'+x(nx)+' '+y(st[k])});return p};
      s+='<path d="'+path(1)+'" fill="none" stroke="var(--c1)" stroke-width="2.5"/><path d="'+path(2)+'" fill="none" stroke="var(--c2)" stroke-width="2" stroke-dasharray="5 3"/>';
      const today=x('2026-10-05');s+='<line x1="'+today+'" x2="'+today+'" y1="'+mt+'" y2="'+(H-mb)+'" stroke="var(--ink)" stroke-dasharray="2 3"/>'+RD.t(today+3,mt+10,'today',{fill:'var(--ink)',fs:10.5});
      D.pub.hosts.forEach(h=>{const c=h.chain[0];s+='<circle cx="'+x(c.not_before)+'" cy="'+y(c.validity_days)+'" r="4.5" fill="var(--c3)" stroke="var(--bg)"><title>'+h.host+': '+c.validity_days.toFixed(0)+' days, issued '+c.not_before+'</title></circle>'});
      s+=RD.t(ml-30,mt+2,'days',{fill:'var(--mute)',fs:10});
      el.innerHTML=RD.svg(W,H,s,'Maximum certificate validity and domain validation reuse, 2025 to 2030, with surveyed leaves');
    }
    document.getElementById('life-leg').innerHTML='<span><svg width="22" height="8"><line x1="0" x2="22" y1="4" y2="4" stroke="var(--c1)" stroke-width="2.5"/></svg>maximum validity (398, 200, 100, 47 days)</span><span><svg width="22" height="8"><line x1="0" x2="22" y1="4" y2="4" stroke="var(--c2)" stroke-width="2" stroke-dasharray="5 3"/></svg>domain-validation reuse (398, 200, 100, 10)</span><span><svg width="10" height="10"><circle cx="5" cy="5" r="4.5" fill="var(--c3)"/></svg>a surveyed leaf (issue date, lifetime)</span>';
    draw();RD.onResize(draw,"t-adv");RD.onRender(draw,"t-adv");
  })();

  // mTLS recorded sizes
  (function(){
    const M=D.hs.mtls;let cr=0,cc=0;
    M.recs.forEach(r=>(r.m||[]).forEach(m=>{if(m.t==='CertificateRequest')cr=m.n;if(m.t==='Certificate'&&r.d==='c2s')cc=m.n}));
    document.getElementById('mt-cr').textContent=fmt(cr);document.getElementById('mt-cc').textContent=fmt(cc);document.getElementById('mt-c2s').textContent=fmt(M.wire.c2s);
  })();

  // certificate rotation
  (function(){
    const R=D.rot,fp=R.sha256_fingerprints,old=fp['old certificate (leaf)'],nw=fp['new certificate (leaf_b)'];
    const tag=v=>v===old?'<span class="pill mid">old '+v.slice(0,8)+'</span>':'<span class="pill ok">new '+v.slice(0,8)+'</span>';
    const s=R.steps;
    document.getElementById('rot-out').innerHTML='<ol class="tight">'+
      '<li>Connection 1 opens: the client sees '+tag(s[0].conn1_sees)+'</li>'+
      '<li>The server calls <code>load_cert_chain()</code> on the same <code>SSLContext</code> with the new certificate and key ('+s[1].ms+' ms).</li>'+
      '<li>Connection 2 opens: the client sees '+tag(s[2].conn2_sees)+'</li>'+
      '<li>Connection 1 still carries data ("'+esc(s[3].server_received)+'" received) under '+tag(s[3].conn1_still_sees)+'</li></ol>'+
      '<p class="small mute">Fingerprints are the first bytes of each certificate\'s SHA-256. Both certificates name api.llm.test and come from the same intermediate.</p>';
    document.getElementById('rot-ms').textContent=s[1].ms;document.getElementById('rot-ms2').textContent=s[1].ms;
  })();

  // trust-store matrix
  (function(){
    const T=D.tm;
    document.getElementById('tm-certifi').textContent=T.certifi;document.getElementById('tm-node').textContent=T.node;
    document.getElementById('tm-tab').innerHTML='<table class="tm"><thead><tr><th>Client</th>'+T.vars.map(v=>'<th>'+(v==='none'?'no variable':'<code>'+v+'</code>')+'</th>').join('')+'</tr></thead><tbody>'+
      T.rows.map(r=>'<tr><td>'+esc(r.c)+'</td>'+T.vars.map(v=>{const c=r.cells[v];return '<td title="'+esc(c[1])+'">'+(c[0]?'<span class="ok">trusted</span>':'<span class="no">fails</span>')+'</td>'}).join('')+'</tr>').join('')+'</tbody></table><p class="small mute">Hover a cell for the exact output. Each variable pointed at the lab root only.</p>';
    const rp=T.repl.filter(x=>x.var==='SSL_CERT_FILE');
    document.getElementById('tm-repl').innerHTML='with <code>SSL_CERT_FILE</code> pointing at the lab root alone, a call to the public <code>'+esc(T.repl.length?'api.anthropic.com':'')+'</code> '+rp.map(x=>'from '+esc(x.client)+(/^OK/.test(x.out)?' still worked (it ignores the variable)':' failed with <code>'+esc(x.out.replace(/^FAIL \w+ /,'').slice(0,60))+'</code>')).join('; ')+'.';
  })();
})();
