// The figures of lesson 9, 2D: two sessions step by step, from 50_js_ti_data.js (TID, recorded on PostgreSQL 18.7) and the course's shared drawings (DBW).
(function(){
  if(!window.DBW||!window.RD||!window.TID)return;const $=id=>document.getElementById(id),T=DBW.text,D=window.TID,r1=x=>Math.round(x*10)/10;
  $('ti-strip').innerHTML=DBW.strip({lesson:9});$('ti-place').textContent=DBW.place(9);
  const cell=(k,v,c)=>'<div class="'+(c||'')+'"><div class="k">'+k+'</div><div class="v">'+v+'</div></div>';
  // the opening: 90 credits to scale, as it should be and as it was
  const bar=()=>{const el=$('ti-bar');if(!el)return;const W=RD.width(el),u=(W-2)/90,h=44;let s='',y=0;
    const row=(t,parts)=>{s+=T(1,y+14,t,{fs:13,w:700});let x=1;parts.forEach(([n,c,l])=>{const w=n*u;s+='<rect x="'+r1(x)+'" y="'+(y+22)+'" width="'+r1(w-2)+'" height="'+h+'" rx="5" fill="'+c+'" stroke="var(--line)"/>';
      s+=T(x+w/2-1,y+22+h/2-3,n,{a:'middle',fs:15,w:700})+T(x+w/2-1,y+22+h/2+14,l,{a:'middle',fs:12});x+=w});y+=h+42};
    const A='color-mix(in srgb,var(--c1) 30%,var(--card))',B='color-mix(in srgb,var(--c4) 30%,var(--card))',L='var(--soft)';
    row('What should happen to the 90 credits',[[50,A,'request 1'],[30,B,'request 2'],[10,L,'left']]);row('What happened',[[30,B,'request 2'],[60,L,'left']]);
    el.innerHTML=DBW.svg(W,y-14,s,'90 credits: 50 for request 1, 30 for request 2 and 10 left would be right; what happened: 30 for request 2 and 60 left')};
  // in a real system: the row lock during the call of the model, sketched
  const hold=()=>{const el=$('ti-hold');if(!el)return;const W=RD.width(el),x0=2,w=W-4,a=.09*w,h=30;let s='',y=0;
    const box=(x,ww,c,t)=>'<rect x="'+r1(x)+'" y="'+y+'" width="'+r1(ww)+'" height="'+h+'" rx="5" fill="'+c+'" stroke="var(--line)"/>'+(t?T(x+ww/2,y+20,t,{a:'middle',fs:13}):'');
    const L='color-mix(in srgb,var(--bad) 32%,var(--card))',M='var(--soft)';
    const part=(t,lock)=>{y+=16;s+=T(x0,y,t,{fs:13,w:700});y+=8;s+=box(x0+a,w-2*a,M,'the model answers');y+=h+5;lock.forEach(([x,ww,l])=>s+=box(x,ww,L,l));y+=h+16};
    part('One transaction around everything',[[x0,w,'row locked, his other charges wait']]);part('Reserve, call, settle',[[x0,a,''],[x0+w-a,a,'']]);
    s+=T(x0,y-1,'reserve',{fs:12.5})+T(x0+w,y-1,'settle',{a:'end',fs:12.5});
    el.innerHTML=DBW.svg(W,y+6,s,'One transaction locks the row for the whole call of the model; reserve and settle lock it only for a moment before and after')};
  hold();RD.onRender(hold);RD.onResize(hold);
  bar();RD.onRender(bar);RD.onResize(bar);
  // section 1: what request 1 sees and what everybody else sees
  if($('ti-fig-tx'))RD.anim({card:'ti-fig-tx',ctl:'ti-ctl-tx',n:4,ms:5000,label:'Step of the transaction',list:'ti-sx-tx',draw(i){const s=D.transaction[i],sql=['BEGIN;','INSERT INTO messages ... ;  (message 9)','UPDATE credits SET balance = balance - 50 WHERE user_id = 2;','COMMIT;'][i],b=i?D.transaction[i-1]:s;
    const side=(name,k,c)=>'<div class="dbw-t"><div class="nm" style="border-bottom:3px solid '+c+';padding-bottom:3px">'+name+'</div><table style="width:100%"><tbody>'+['messages stored',"Karim's balance"].map((t,j)=>'<tr><td>'+t+'</td><td class="r '+(s[k][j]!==b[k][j]?'good rd-new':'')+'" style="font-size:19px;font-weight:650;width:3.4em">'+s[k][j]+'</td></tr>').join('')+'</tbody></table></div>';
    $('ti-txview').innerHTML='<pre class="ti-code" style="white-space:pre-wrap;min-height:3.2em">'+sql+'</pre><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:0 14px">'+side('Request 1 sees','request 1','var(--c1)')+side('Everybody else sees','others','var(--dim)')+'</div>'}});
  // the two-session figures: o.to = the last recorded step that each item of the step list shows
  const short=s=>s.replace(/ VALUES \((\d), (\d),.*\)/,' VALUES ($1, $2, ...)');
  function two(key,run,o){const card='ti-fig-'+key;if(!$(card))return;const R=D.runs[run],S=R.steps.map(s=>Object.assign({},s,{sql:short(s.sql)})),host=$('ti-tl-'+key);let last=-1;
    const draw=i=>{const u=o.to[i],end=i===o.to.length-1;last=i;host.innerHTML='<div class="ti-now">'+o.now(u,R.now[u],end)+'</div>'+DBW.timeline({steps:S,names:o.names||{first:'Request 1',second:'Request 2'},upTo:u,lit:u,label:o.label}).replace(/waits for Request (\d): [^<]*/g,'waits for request $1')};
    const a=RD.anim({card,ctl:'ti-ctl-'+key,n:o.to.length,ms:5500,label:o.label,list:'ti-sx-'+key,draw});RD.onResize(()=>draw(Math.max(0,last)));return a}
  const spend={first:'Request 1: 50 credits',second:'Request 2: 30 credits'},left=(right)=>(u,v,end)=>cell('Balance that counts now',v[0]+(end?' <small>'+(v[0]===right?'right':'10 would be right')+'</small>':''),end?(v[0]===right?'good':'bad'):'');
  two('lost','lost',{to:[2,3,4,5,6,7,8],names:spend,now:left(10),label:'The lost update'});
  two('r1','repair update',{to:[2,3,4,5,6],names:spend,now:left(10),label:'Repair 1, compute inside the UPDATE'});
  two('r2','repair lock',{to:[2,3,4,5,6,7,8],names:spend,now:left(10),label:'Repair 2, lock and then read'});
  two('r3','repair level',{to:[2,4,5,6,7,8,10,12],names:spend,now:left(10),label:'Repair 3, a stricter level and a second try'});
  const rep={first:'Request 1: the report',second:'Request 2: the gift'},pair=(a,b)=>a+' + '+b+' = '+(+a+ +b);
  two('rc','report RC',{to:[2,5,6,7,8],names:rep,label:'A report at READ COMMITTED',now:(u,v,end)=>cell('Emma + Karim, what counts now',pair(v[0],v[1]))+cell('What the report has read',u<7?'500':pair(500,190),end?'bad':'')});
  two('rr','report RR',{to:[2,6,7,8],names:rep,label:'The same report at REPEATABLE READ',now:(u,v,end)=>cell('Emma + Karim, what counts now',pair(v[0],v[1]))+cell('The report’s snapshot, from its first statement',pair(500,90))+cell('What the report has read',u<7?'500':pair(500,90),end?'good':'')});
  const tabs={first:'Request 1: new chat',second:'Request 2: new chat'},chats=(u,v,end)=>cell("Karim's chats that count now",v[0]+' <small>3 are allowed</small>',end?(v[0]>3?'bad':'good'):'');
  two('sk','skew RR',{to:[2,4,6,8],names:tabs,now:chats,label:'Write skew at REPEATABLE READ'});
  two('se','skew SER',{to:[4,6,7,8,11],names:tabs,now:chats,label:'The same two requests at SERIALIZABLE'});
})();
