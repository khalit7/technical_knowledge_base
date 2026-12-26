// The live box of lesson 11: the server's memory for idempotency keys. The rules are those of lesson11/service.py; lesson11/check_lesson.mjs holds H11BOX.run against the 399 rows of steps recorded from the service (out/box.json).
(function(){
  const $=id=>document.getElementById(id);if(!window.RD||!$('h11-box'))return;const esc=RD.esc,KEEP=24,LATER=25;
  const fresh=()=>({credits:0,memory:{},hour:0});
  // one purchase: returns [status, body, an old answer?] and changes the state
  function buy(s,key,n){const old=s.memory[key];
    if(key!=='none'&&old&&old.until>s.hour){if(old.n!==n)return [422,'{"error": {"type": "key_reused", "message": "this Idempotency-Key was used for a different request"}}',false];return [200,old.answer,true]}
    s.credits+=n;const a='{"bought": '+n+', "credits": '+s.credits+'}';if(key!=='none')s.memory[key]={n,answer:a,until:s.hour+KEEP};return [200,a,false]}
  function run(row){const s=fresh(),answers=[];row.split(' ').forEach(q=>{if(q==='w'){s.hour+=LATER;return}const [k,n]=q.split('|');answers.push(buy(s,k,+n))});return {answers,balance:s.credits}}
  let st=fresh(),log=[];
  function draw(){const keys=Object.keys(st.memory).filter(k=>st.memory[k].until>st.hour);
    let h='<p><b>Credits booked: <span style="font-size:22px">'+st.credits+'</span></b>'+(st.hour?' &nbsp; <span class="small mute">'+st.hour+' hours later</span>':'')+'</p><p class="small" style="margin-bottom:2px"><b>The server remembers</b></p>';
    h+=keys.length?'<div class="tw"><table class="h11-t"><thead><tr><th>key</th><th>content</th><th>answer</th><th>for</th></tr></thead><tbody>'+keys.map(k=>'<tr><td><code>'+k+'</code></td><td>'+st.memory[k].n+' credits</td><td><code>'+esc(st.memory[k].answer)+'</code></td><td>'+(st.memory[k].until-st.hour)+' h</td></tr>').join('')+'</tbody></table></div>':'<p class="small mute">nothing</p>';
    h+='<p class="small" style="margin:10px 0 2px"><b>What happened</b></p>'+(log.length?'<ol reversed style="margin-top:2px">'+log.slice(-5).reverse().map((l,i)=>'<li value="'+(log.length-i)+'">'+l+'</li>').join('')+'</ol>':'<p class="small mute">Nothing yet. Choose, then Send.</p>');$('h11-box').innerHTML=h}
  $('h11-send').addEventListener('click',()=>{const k=$('h11-k').value,n=+$('h11-n').value,lost=$('h11-l').value==='lost',r=buy(st,k,n);
    log.push('Ana asks for <b>'+n+'</b> with '+(k==='none'?'no key':'<code>'+k+'</code>')+'. The server '+(r[0]===422?'refuses: this key stands for other content':r[2]?'knows the key and books nothing':'books '+n)+'. Ana hears '+(lost?'<b>nothing</b>.':'<b>'+r[0]+'</b>'+(r[2]?', the kept answer':'')+' <code>'+(r[0]===422?'key_reused':esc(r[1]))+'</code>'));draw()});
  $('h11-wait').addEventListener('click',()=>{const n=Object.keys(st.memory).filter(k=>st.memory[k].until>st.hour).length;st.hour+=LATER;log.push('25 hours pass. '+(n?'The server has forgotten '+(n===1?'the key':'the keys')+'.':'Nothing to forget.'));draw()});
  $('h11-reset').addEventListener('click',()=>{st=fresh();log=[];draw()});window.H11BOX={run};draw();
})();
