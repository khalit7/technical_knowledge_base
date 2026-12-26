// The live box "be the login server": ten requests, one thing changed in each. The verdict is worked out here from the request and the notes;
// lesson16/check_lesson.mjs compares it with what the world's login server did (L16D.box, recorded by lesson16/box.py).
(function(){
  const $=i=>document.getElementById(i),sel=$('l16-b0'),Q=$('l16-bq'),A=$('l16-br'),B=$('l16-bs');if(!sel||!window.L16D)return;const esc=RD.esc,D=L16D.box;
  const APP={back:'https://chat.test/callback',scopes:['calendar.read','calendar.write']},ask={client_id:'chat-app',redirect_uri:APP.back,scope:'calendar.read'},note={'made for':'chat-app','used':'no','fingerprint of':'verifier-1'},ex={client_id:'chat-app','client secret':'right',redirect_uri:APP.back,code:'code-1',code_verifier:'verifier-1'};
  const R=[
    ['good','A: a wish arrives','page',ask,'Everything is as registered. The login server shows Ana the page; whether the app gets its code is now up to her.'],
    ['address','B: a wish arrives','page',{...ask,redirect_uri:'https://prize.test/callback'},'The address is not the registered one. The code would go to somebody else. So the browser is not sent on at all, not even with an error.'],
    ['slash','C: a wish arrives','page',{...ask,redirect_uri:'https://chat.test/callback/'},'One "/" more, and it is another address. The two are compared letter by letter. This is the usual honest mistake.'],
    ['write','D: a wish arrives','page',{...ask,scope:'calendar.write'},'The app may ask for this right: it exists. Whether it is too much is Ana\'s decision, not the login server\'s.'],
    ['scope','E: a wish arrives','page',{...ask,scope:'calendar.everything'},'There is no such right at the calendar. The address is the registered one, so the app itself is told: the browser goes back with an error in place of a code.'],
    ['code','F: a code is to be exchanged','token',ex,'The app has shown its secret, the code is its own and unused, and the verifier gives the fingerprint of step 1.',note],
    ['again','G: a code is to be exchanged','token',ex,'The same request as F, a moment later. A code is good once.',{...note,used:'yes'}],
    ['verifier','H: a code is to be exchanged','token',{...ex,code_verifier:'verifier-2'},'The fingerprint of this verifier is another one than that of step 1. Whoever sends this did not start this try.',note],
    ['secret','I: a code is to be exchanged','token',{...ex,'client secret':'a guess'},'This is not the chat service, or its secret has been changed. The status is 401, because the question here is "who are you?".',note],
    ['other_app','J: a code is to be exchanged','token',{client_id:'laptop-agent','client secret':'none (this app has none)',redirect_uri:APP.back,code:'code-1',code_verifier:'verifier-1'},'The code was made for chat-app. Our login server answers just as it does for a code that it does not know.',note]];
  const verdict=r=>{const q=r[3],n=r[5];return r[2]==='page'?q.redirect_uri===APP.back&&APP.scopes.includes(q.scope):q['client secret']!=='a guess'&&q.client_id===n['made for']&&n.used==='no'&&q.redirect_uri===APP.back&&q.code_verifier===n['fingerprint of']};
  const tab=(t,o)=>'<div><div class="l16-ttl" style="margin:8px 0 2px;font-size:13.5px">'+t+'</div><div class="tw"><table class="l16-t" style="margin:0">'+Object.entries(o).map(([k,v])=>'<tr><td>'+esc(k)+'</td><td><code>'+esc(v)+'</code></td></tr>').join('')+'</table></div></div>';
  sel.innerHTML=R.map((r,i)=>'<option value="'+i+'">'+r[1]+'</option>').join('');
  const cur=()=>R[+sel.value];
  function draw(){const r=cur();B.querySelectorAll('button').forEach(b=>b.classList.remove('on'));A.innerHTML='';A.dataset.v='';
    Q.innerHTML='<div class="l16-pick">'+tab('The request',r[3])+tab('Your notes',r[2]==='page'?{'app':'chat-app','redirect address':APP.back,'rights at the calendar':APP.scopes.join(', ')}:{'the code':'code-1','made for':r[5]['made for'],'redirect address of step 1':APP.back,'used already':r[5].used,'fingerprint of step 1':'that of '+r[5]['fingerprint of']})+'</div>'}
  function tell(m){const r=cur(),d=D[r[0]],yes=verdict(r);A.dataset.v=yes?'yes':'no';
    A.innerHTML='<p class="say'+(yes?'':' bad')+'"><b>'+(m==='show'?'':m===(yes?'yes':'no')?'Yes: ':'Not here: ')+(yes?'accepted':'refused')+'.</b> '+esc(r[4])+'</p><p class="small">'+(d.own?'This lesson\'s':'The course\'s')+' login server: status '+d.status+(d.err?', back to <code>'+esc(d.to)+'</code> with <code>error=invalid_scope</code>.':', <code>'+esc(d.body)+'</code>')+''+(d.code?' After "Allow" it sent the browser to <code>'+esc(d.to)+'</code>, with a code.':'')+'</p>'}
  sel.addEventListener('change',draw);RD.seg(B,tell);window.L16B={R,verdict};draw();
})();
