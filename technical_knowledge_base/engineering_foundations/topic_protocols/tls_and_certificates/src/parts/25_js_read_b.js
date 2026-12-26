// ---- Advanced sections 3 and 8: 0-RTT lab, post-quantum survey text and speed bars ----
(function(){
  const D=window.D,fmt=TLS.fmt,esc=RD.esc;
  // 0-RTT replay results
  (function(){
    const fr={A:'front end A','A-rfc8470':'front end A (Early-Data header)',B:'front end B'};
    document.getElementById('zr-out').innerHTML=D.zr.runs.map(r=>'<h3 style="margin-top:6px">'+esc(r.label==='plain early data'?'Run 1: early data on, nothing else':'Run 2: nginx forwards Early-Data: 1, the backend answers 425 to early requests')+'</h3><div class="tw"><table><thead><tr><th>Step</th><th>Client saw</th><th>Backend</th></tr></thead><tbody>'+
      r.steps.map(s=>'<tr><td>'+esc(s.step)+(s.ff?'<div class="small mute">first flight: '+fmt(s.ff)+' bytes (ClientHello with the ticket, then the encrypted request)</div>':'')+'</td><td class="small">'+(s.cl.length?s.cl.map(l=>esc(l.replace(/---$/,'').replace(/closed$/,''))).join('<br>'):'<span class="mute">attacker: no keys, just resends bytes</span>')+'</td><td>'+
        (s.be.length?s.be.map(b=>(b[2]===200?'<span class="no">generation #'+b[3]+' billed</span>':'<span class="ok">'+b[2]+' Too Early, nothing run</span>')+'<div class="small mute">via '+esc(fr[b[0]]||b[0])+(b[1]?', Early-Data: '+b[1]:'')+'</div>').join(''):'<span class="mute">nothing</span>')+'</td></tr>').join('')+'</tbody></table></div>').join('')+
      '<p class="small mute">Recorded '+D.zr.recorded+', '+esc(D.zr.nginx)+', '+esc(D.zr.openssl)+'. Loopback; front ends A and B are two nginx processes sharing one session ticket key file.</p>';
  })();

  // post-quantum survey text and speed bars
  (function(){
    const H=D.pub.hosts,pq=H.filter(h=>/MLKEM/.test(h.group||'')),no=H.filter(h=>!/MLKEM/.test(h.group||''));
    document.getElementById('pq-txt').innerHTML=pq.length+' of '+H.length+' hosts negotiated X25519MLKEM768 when offered it on '+D.pub.recorded.slice(0,10)+'; '+no.map(h=>'<code>'+h.host+'</code>').join(' and ')+' answered with plain X25519.';
    const S=D.speed,rows=[['ECDSA P-256 sign',S.ecdsa_sign,1],['ECDSA P-256 verify',S.ecdsa_verify,1],['RSA-2048 sign',S.rsa_sign,2],['RSA-2048 verify',S.rsa_verify,2],['X25519 key agreement',S.x25519,3],['ML-KEM-768 encapsulate',S.mlkem_encaps,4],['ML-KEM-768 decapsulate',S.mlkem_decaps,4],['ML-DSA-44 sign',S.mldsa44_sign,5],['ML-DSA-44 verify',S.mldsa44_verify,5],['ML-DSA-65 sign',S.mldsa65_sign,6],['ML-DSA-65 verify',S.mldsa65_verify,6]];
    const mx=Math.max(...rows.map(r=>r[1]));
    document.getElementById('speed-bars').innerHTML=rows.map(r=>'<div class="row"><span class="nm" title="'+r[0]+'">'+r[0]+'</span><span class="track"><span class="fill" style="width:'+(100*r[1]/mx).toFixed(1)+'%;background:var(--c'+r[2]+')"></span></span><span class="val">'+fmt(Math.round(r[1]))+'/s</span></div>').join('')+'<p class="small mute">Operations per second on one core of an Apple M1 Pro, '+esc(S.ver.split(' (')[0])+', <code>openssl speed -seconds 2</code> (raw/speed.txt).</p>';
  })();
})();
