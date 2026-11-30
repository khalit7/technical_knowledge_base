// Section 4: the fingerprint toy. Builds each request's prompt the way src/recompute.py does (Python's json.dumps defaults on the
// "Python" side; the port with up to three bugs), records the first differing piece and byte, and groups records by piece and
// length gap. window.MR_FP.record is checked against every combination in inputs/fingerprints.json by src/check_page.mjs.
(function(){
  const F=window.ARTICLE&&window.ARTICLE.fp,box=document.getElementById('mr-fp');if(!F||!box)return;
  const hex=n=>'\\u'+n.toString(16).padStart(4,'0');
  // a string as Python's json.dumps writes it: ensure_ascii escapes everything outside space..~ (astral characters as a surrogate pair)
  function pyStr(s,ascii){let o='"';
    for(let k=0;k<s.length;k++){const c=s[k],u=s.charCodeAt(k);
      if(c==='"')o+='\\"';else if(c==='\\')o+='\\\\';else if(c==='\n')o+='\\n';else if(c==='\r')o+='\\r';else if(c==='\t')o+='\\t';
      else if(c==='\b')o+='\\b';else if(c==='\f')o+='\\f';else if(u<0x20)o+=hex(u);
      else if(ascii&&(u<0x20||u>0x7e))o+=hex(u);  // UTF-16 code units: an astral character is already its surrogate pair
      else o+=c}
    return o+'"'}
  function dumps(v,ascii){
    if(v===null)return 'null';if(typeof v==='boolean')return v?'true':'false';if(typeof v==='number')return String(v);
    if(typeof v==='string')return pyStr(v,ascii);
    if(Array.isArray(v))return '['+v.map(x=>dumps(x,ascii)).join(', ')+']';
    return '{'+Object.keys(v).map(k=>pyStr(k,ascii)+': '+dumps(v[k],ascii)).join(', ')+'}'}
  function pieces(req,bugs){bugs=bugs||[];
    const tools=req.tools.map(t0=>{const t=JSON.parse(JSON.stringify(t0));
      if(bugs.includes('desc')&&t.name==='web_search')t.description='';
      if(bugs.includes('order')){const p=t.input_schema.properties,q={};Object.keys(p).sort().forEach(k=>q[k]=p[k]);t.input_schema.properties=q}
      return t});
    const asc=!bugs.includes('emoji');
    return [F.system,dumps(tools,asc),dumps([{role:'user',content:req.text}],asc)]}
  const enc=new TextEncoder();
  function record(req,bugs){const a=pieces(req).map(p=>enc.encode(p)),b=pieces(req,bugs).map(p=>enc.encode(p));
    for(let k=0;k<3;k++){const x=a[k],y=b[k];let i=0;const m=Math.min(x.length,y.length);while(i<m&&x[i]===y[i])i++;
      if(i<m||x.length!==y.length)return {id:req.id,step:'build prompt',piece:k+1,byte:i,py:x.length,rs:y.length}}
    return {id:req.id,match:true}}
  window.MR_FP={record,pieces};
  const on=new Set(F.bugs);
  const out=document.getElementById('mr-fp-out'),tab=document.getElementById('mr-fp-tab'),tt=document.getElementById('mr-fp-t');
  const gapTxt=g=>g===0?'same length':g>0?'Python '+g+' bytes longer':'Rust '+(-g)+' bytes longer';
  function render(){
    const bugs=F.bugs.filter(b=>on.has(b)),recs=F.requests.map(r=>record(r,bugs)),d=recs.filter(r=>!r.match);
    const G=new Map();d.forEach(r=>{const k=r.piece+'|'+(r.py-r.rs);if(!G.has(k))G.set(k,[]);G.get(k).push(r)});
    out.innerHTML=RD.stat('requests that differ',d.length+' of '+recs.length,'')+RD.stat('fingerprints',G.size,'groups of records')+RD.stat('bugs in the port',bugs.length,bugs.length?'':'the port matches');
    let h='<tr><th>Fingerprint (piece, length gap)</th><th>Requests</th><th>First byte</th><th>Python / Rust bytes</th></tr>';
    [...G.entries()].sort((x,y)=>x[0]<y[0]?-1:1).forEach(([k,rs])=>{const [p,g]=k.split('|');
      const bytes=[...new Set(rs.map(r=>r.byte))].join(', ');
      h+='<tr><td>piece '+p+', '+gapTxt(+g)+'</td><td>'+rs.map(r=>'#'+r.id).join(' ')+'</td><td class="n">'+bytes+'</td><td class="n">'+rs.map(r=>r.py+' / '+r.rs).join('<br>')+'</td></tr>'});
    if(!G.size)h+='<tr><td colspan="4" class="mr-ok">Every request matches: no records.</td></tr>';
    tab.innerHTML=h;
    tt.textContent=bugs.length===3?'Records grouped by fingerprint for the port as it stands':bugs.length?'After fixing '+(3-bugs.length)+' bug'+(3-bugs.length>1?'s':'')+': '+G.size+' fingerprint'+(G.size===1?'':'s')+' left':'All three fixed: the versions match';
  }
  document.getElementById('mr-fp-bugs').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    const k=b.dataset.b;if(on.has(k))on.delete(k);else on.add(k);b.classList.toggle('on',on.has(k));b.setAttribute('aria-pressed',on.has(k));render()});
  render();
})();
