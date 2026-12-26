// The live box of lesson 19: the reader is Ana's side. Every answer is recorded from the painter (lesson19/out/box.json: each order, and each method in each state).
(function(){
  const $=id=>document.getElementById(id);if(!window.RD||!window.H19D||!$('h19-box'))return;const esc=RD.esc,D=H19D,FINAL=['COMPLETED','FAILED','REJECTED','CANCELED'];
  const DO={message:'send "In the evening." with the task\'s number',GetTask:'GetTask: how do things stand?',SubscribeToTask:'SubscribeToTask: send me all further news',CancelTask:'CancelTask: call it off'};
  let st=null,n=0,log=null;   // st: the task's state, n: how many layers it has
  const opts=()=>{const o=Object.keys(D.new).map(t=>['new:'+t,'a new order: "'+t+'"']);if(!st)return o;const k=Object.keys(DO).map(d=>[d,d==='message'&&st==='AUTH_REQUIRED'?'send "Yes." with the task\'s number':DO[d]]);if(st==='WORKING')k.unshift(['wait','stay on the line']);if(st==='AUTH_REQUIRED')k.unshift(['yes','say yes on the painter\'s page']);return k.concat(o)};
  const said=e=>e[0]==='open'?'<span></span><span>nothing more; the connection stays open</span>':e[0]==='error'?'<code>error '+e[1]+'</code><span>'+esc(e[2])+'</span>':'<code>'+esc(e[1]||'a layer')+'</code><span>'+esc(e[2])+(e[3]?' <span class="mute">('+e[3]+(e[3]>1?' layers':' layer')+' so far)</span>':'')+'</span>';
  const why={'-32004':'Not allowed: the task is over. It takes no messages, and there is no further news.','-32002':'Not allowed: a task that is over cannot be called off.'};
  function apply(a){let ev,name,fresh=0;
    if(a.startsWith('new:')){const t=a.slice(4);name='a new order: "'+t+'"';ev=D.new[t];st=null;n=0;fresh=1;if(t==='Paint the sky at noon.')ev=ev.slice(0,3)}
    else if(a==='wait'){name='stay on the line';ev=D.new['Paint the sky at noon.'].slice(3)}
    else if(a==='yes'){name='say yes on the painter\'s page';ev=D.yes}
    else{name=opts().find(o=>o[0]===a)[1];ev=D.known[st][a]}
    const was=st;ev.forEach(e=>{if(e[0]==='error'||e[0]==='open')return;if(e[0]==='artifactUpdate')n++;else{st=e[1];if(e[3])n=e[3]}});
    const bad=ev.find(e=>e[0]==='error');let s=bad?why[bad[1]]:'Allowed.';
    if(!bad&&fresh)s=st==='WORKING'?'A new task. He is painting now. You may wait, or do something else.':FINAL.includes(st)?'A new task, and it is over already.':'A new task, and it waits for you.';
    else if(!bad&&a==='message')s=was==='WORKING'?'Allowed, but this painter pays no attention to it while he works. You only hear the rest of the news.':was==='AUTH_REQUIRED'?'Allowed, but nothing happens: this painter takes the yes only on his page.':'Allowed: he was waiting for this.';
    else if(!bad&&a==='CancelTask')s='Allowed: the task was not over yet.'+(n?' What was finished stays.':'');else if(!bad&&a==='GetTask')s='Allowed in every state.';
    else if(!bad&&a==='SubscribeToTask')s=was==='WORKING'?'Allowed: first the task as it is, then the rest.':'Allowed, but as long as nobody acts there is no news.';
    log={name,ev,s,bad:!!bad};draw()}
  function draw(){const c=!st?'var(--mute)':FINAL.includes(st)?(st==='COMPLETED'?'var(--good)':st==='CANCELED'?'var(--mute)':'var(--bad)'):/REQ/.test(st)?'var(--c2)':'var(--c1)';
    $('h19-now').innerHTML=st?'The task now: <b style="color:'+c+'">'+st+'</b><br>'+(n?n+' of 3 layers':'no layers')+', '+(FINAL.includes(st)?'over':/REQ/.test(st)?'waits for your side':'goes on'):'There is no task yet.';
    const v=$('h19-m').value,O=opts();$('h19-m').innerHTML=O.map(o=>'<option value="'+esc(o[0])+'">'+esc(o[1])+'</option>').join('');if(O.some(o=>o[0]===v)&&st&&!v.startsWith('new:'))$('h19-m').value=v;
    $('h19-box').innerHTML=log?'<p class="small" style="margin:10px 0 2px"><b>You:</b> '+esc(log.name)+'</p><div class="ev">'+log.ev.map(said).join('')+'</div><p class="say'+(log.bad?' bad':'')+'">'+esc(log.s)+'</p>':''}
  $('h19-send').addEventListener('click',()=>apply($('h19-m').value));$('h19-reset').addEventListener('click',()=>{st=null;n=0;log=null;draw()});window.H19BOX={opts,state:()=>[st,n],apply};draw();
})();
