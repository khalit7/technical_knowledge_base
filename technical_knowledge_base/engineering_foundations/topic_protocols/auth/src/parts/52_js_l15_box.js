// The live box: the picked token meets the five checks. The error text is the recorded one (L15D.box); which check it comes from is worked out here, and lesson15/check_lesson.mjs compares the two for all 64 tokens.
(function(){
  const $=i=>document.getElementById(i),S=[0,1,2,3].map(i=>$('l15-b'+i)),out=$('l15-br');if(!out||!window.L15D)return;const esc=RD.esc;
  const N=['method','signature','end','issuer','audience'];
  function draw(){const [c,e,a,h]=S.map(s=>s.value),rec=L15D.texts[L15D.box[[c,e,a,h].join('|')]];
    const R=[[h.startsWith('ES256'),h.startsWith('ES256')?'ES256, the one that the service has fixed':h+': the service accepts only ES256'],
      [h==='ES256 own'&&c==='ana',h!=='ES256 own'?'not made with the login server\'s signing key':c==='ana'?'fits the content':'was made for "ana", and the content says "ben"'],
      [e==='later'||e==='5',{later:'in 5 minutes','5':'5 seconds ago, within the 10 seconds allowed for the clocks','60':'over, by more than the 10 seconds allowed',none:'there is none, and the service asks for one'}[e]],
      [true,'https://login.test, as expected'],[a==='chat',a==='chat'?'chat.test: meant for this service':'calendar.test: meant for another service']];
    const k=R.findIndex(r=>!r[0]);out.dataset.stop=k<0?'':N[k];
    out.innerHTML='<p class="say'+(k<0?'':' bad')+'"><b>'+(k<0?'Accepted':'Refused')+'.</b> PyJWT: <code>'+esc(rec)+'</code></p>'+R.map((r,i)=>{const off=k>=0&&i>k;return '<div class="l15-gate '+(off?'off':r[0]?'ok':'no')+'"><b>'+(i+1)+' '+N[i]+'</b><span>'+(off?'not looked at any more'+(r[0]?'':', though this is wrong too'):(r[0]?'yes: ':'no: ')+esc(r[1]))+'</span></div>'}).join('')}
  S.forEach(s=>s.addEventListener('change',draw));draw();
})();
