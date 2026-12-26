// The live box "be the tool server's guard": 16 tokens. The verdict is worked out here by the four checks in the server's order;
// lesson18/check_lesson.mjs compares it with what the course's tool server answered (L18D.box, recorded by lesson18/box.py).
(function(){
  const $=i=>document.getElementById(i),S=[0,1,2,3].map(i=>$('l18-b'+i)),A=$('l18-br'),B=$('l18-bs');if(!S[0]||!window.L18D)return;const esc=RD.esc;
  const verdict=([aud,end,scope,sig])=>sig!=='right'?[401,'The signature does not fit. Nothing that stands in the token can be believed, so the guard looks no further.']:end!=='later'?[401,'Genuine, but its time is over. The client needs a new one.']:aud!=='tools'?[401,'Genuine and in time, but issued for the calendar. Not for me.'+(scope==='use'?' That the right is called tools.use does not help.':'')]:scope!=='use'?[403,'Genuine, in time, and for me. But the right is missing. The header names the one that is needed, so the client can ask the person for it.']:[200,'Genuine, in time, for me, and with the right. Here is the list of tools.'];
  const cur=()=>S.map(s=>s.value);
  function clear(){B.querySelectorAll('button').forEach(b=>b.classList.remove('on'));A.innerHTML='';A.dataset.v=''}
  function tell(m){const v=cur(),[st,why]=verdict(v),d=L18D.box[v.join(' ')];A.dataset.v=st;const ok=st===200;
    A.innerHTML='<p class="say'+(ok?'':' bad')+'"><b>'+(m==='show'?'':m===String(st)?'Yes: ':'Not here: ')+st+'.</b> '+esc(why)+'</p>'+(d.auth?'<p class="small" style="margin:8px 0 2px">The header <code>www-authenticate</code> that came back:</p><pre class="l18-code l18-out" style="margin:0">'+esc(d.auth.replace(/, (?=error_|resource_|scope)/g,',\n  '))+'</pre>':'')+(d.said?'<p class="small" style="margin:8px 0 2px">And in the server\'s own log:</p><pre class="l18-code l18-out" style="margin:0">'+esc(d.said)+'</pre>':'')}
  S.forEach(s=>s.addEventListener('change',clear));RD.seg(B,tell);clear();window.L18B={verdict};
})();
