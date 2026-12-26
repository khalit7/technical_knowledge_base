// The live box of lesson 8: the same rules for the bytes as in lesson8/box_client.py, and the answer that was recorded for each combination (H8D.index, H8D.answers).
(function(){
  if(!window.H8D||!document.getElementById('h8-live'))return;const D=H8D,S=D.spec,$=id=>document.getElementById(id),esc=RD.esc;
  const OPT={m:S.methods.map(x=>[x,x]),p:S.paths.map(x=>[x,x]),b:[['question','a question, as JSON'],['title','a title, as JSON'],['text','plain words'],['none','no body']],k:[['json','application/json'],['form','application/x-www-form-urlencoded']],
    e:[['right','right'],['open','no empty line'],['short','length 8 too small'],['long','length 2 too large'],['none','no Content-Length']],i:[['no','not sent'],['yes','the present ETag'],['old','an old ETag']]};
  const SEL={m:'GET',p:'/v1/chats/2',b:'none',k:'json',e:'right',i:'no'};
  Object.keys(OPT).forEach(q=>{const el=$('h8-'+q);el.innerHTML=OPT[q].map(([v,t])=>'<option value="'+esc(v)+'">'+esc(t)+'</option>').join('');el.value=SEL[q];el.addEventListener('change',()=>{SEL[q]=el.value;draw()})});
  function request(m,p,kind,body,end,match){const b=S.bodies[body],L=[m+' '+p+' HTTP/1.1','Host: chat.test'];if(match!=='no')L.push('If-Match: '+S.match[match]);if(b){L.push('Content-Type: '+S.kinds[kind]);if(end!=='none')L.push('Content-Length: '+(b.length+{right:0,short:-8,long:2,open:0}[end]))}return {head:L,empty:end!=='open',body:b}}
  function now(){const s=Object.assign({},SEL);if(s.b==='none'){s.k='json';if(s.e!=='open')s.e='right'}if(s.m!=='PUT')s.i='no';return s}
  function words(s,A){const st=A.length?+A[0][0].split(' ')[1]:0,two=A.length>1,html=A.length&&/text\/html/.test(A[0].join('\n'));let t='';
    if(!st){if(s.e==='open')return ['bad',S.bodies[s.b]?'Silence. The body stands where the server expects the next header. It has no end of line and no empty line after it, so the server waits.':'Silence. The server waits for the next header or for the empty line.'];return ['bad','Silence. The server has counted the body and waits for 2 more bytes.']}
    if(s.e==='open')return ['bad','The server took the plain words for a header. They have no colon, so it refused at once.'];
    if(st===405)t='The path exists, but not with this method. Allow lists the methods that work.';else if(st===404)t='Nothing stands under this path. (It is /v1/messages, with an s.)';else if(st===415)t='This path does not take the label: it takes only application/json. It did not look at the body.';else if(st===412)t='The chat has another ETag by now. Nothing was changed.';
    else if(st===400)t=/not JSON/.test(A[0].join())?(s.e==='short'?'The server took only the announced bytes, and they are not JSON.':s.e==='none'?'Without a length the body counts as empty.':'The body is not JSON.'):s.e==='none'?'Without a length the body counts as empty, so everything is missing in it.':'The JSON is fine, but it does not hold what this path needs.';else if(st===201)t='A new chat was made. Location says where it is.';else if(st===204)t='Done. A 204 has no body.';
    else if(s.m==='PUT')t='The whole chat was replaced: pinned is gone.'+(s.i==='yes'?' The ETag was the present one.':' Without a condition nobody would have noticed a change in between.');else if(s.m==='POST')t='The question was answered.'+(s.k==='form'?' This path does not look at the content type.':'');else t='Here it is.';
    if(two)t+=' Then came a second answer, a 400: '+(s.e==='none'?'the '+S.bodies[s.b].length+' bytes of the body were':'the 8 bytes left over were')+' taken for the next request.';return [st<400&&!two?'':'bad',t]}
  function draw(){const s=now(),none=s.b==='none';$('h8-k').disabled=none;$('h8-i').disabled=s.m!=='PUT';[...$('h8-e').options].forEach(o=>{o.disabled=none&&!['right','open'].includes(o.value)});$('h8-e').value=s.e;
    const r=request(s.m,s.p,s.k,s.b,s.e,s.i),nl='<span class="c">↵</span>\n';$('h8-req').innerHTML=r.head.map(esc).join(nl)+nl+(r.empty?nl:'')+esc(r.body);
    const key=[s.m,s.p,s.k,s.b,s.e,s.i].join('|'),A=D.answers[D.index[key]],w=words(s,A);
    const cut=a=>a.map(l=>/^<html>/.test(l)?'<html> ... </html>':l).join('\n').trimEnd();
    $('h8-res').innerHTML=(A.length?A.map(a=>'<pre class="h8-code h8-out">'+esc(cut(a))+'</pre>').join(''):'<pre class="h8-code"><span class="c">(no answer)</span></pre>')+'<p class="say'+(w[0]?' bad':'')+'">'+esc(w[1])+'</p>'}
  window.H8BOX={request,keys:Object.keys(D.index),words,answer:k=>D.answers[D.index[k]]};draw();
})();
