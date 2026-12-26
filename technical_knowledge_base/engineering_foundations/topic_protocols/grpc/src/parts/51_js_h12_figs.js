// The figures of lesson 12, 2D: the course's shared drawings (NTW), 40_js_h12_data.js (H12D, recorded) and 45_js_h12_rule.js (H12R).
(function(){
  if(!window.NTW||!window.RD||!window.H12D)return;const $=id=>document.getElementById(id),T=NTW.text,D=H12D,B='var(--c1)',O='var(--c2)',G='var(--good)',P='var(--c4)',M='var(--mute)',S='var(--soft)',L='var(--line)',C='var(--card)',I='var(--ink)',X_='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('h12-strip').innerHTML=NTW.strip({lesson:12});$('h12-place').textContent=NTW.place(12);
  Object.assign(NTW.WORLD,{model2:['app','model2','10.0.0.13','the second copy'],model3:['app','model3','10.0.0.14','the third copy']});
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?5:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="4 4"':'')+(o.c?' class="'+o.c+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const mono=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" font-family="ui-monospace,Menlo,Consolas,monospace" fill="'+(o.fill||I)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+'>'+RD.esc(s)+'</text>'};
  const svg=(W,H,b,l)=>NTW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  fig('h12-map',W=>NTW.map({width:W,show:['laptop','router','middle','front','app','model','model2','model3'],lit:['app','model','model2','model3'],say:{laptop:"Ana's, outside",front:'chat.test, the door',model:'the first copy'}}));
  fig('h12-puz',W=>{const x0=58,cw=(W-x0-4)/3,rh=17;let b='';['model','model2','model3'].forEach((n,i)=>{const y=2+i*(4*rh+10);b+=T(1,y+2*rh+4,n,{fs:12.5,w:600})+rect(x0,y,W-x0-2,4*rh+2,S,L,{rx:4});if(i)b+=T(x0+(W-x0)/2,y+2*rh+5,'no question',{a:'middle',fs:12.5,fill:M});else for(let q=0;q<12;q++){const c=Math.floor(q/4),r=q%4;b+=rect(x0+2+c*cw,y+2+r*rh,cw-4,rh-3,mix(B,38),B,{rx:3})+T(x0+c*cw+cw/2,y+13+r*rh,String(q+1),{a:'middle',fs:11.5,w:600})}});
    const y=3*(4*rh+10)+12;[0,400,800,1200].forEach((t,k)=>{b+=T(k===3?W-2:x0+k*cw,y+2,t+(k===3?' ms':''),{a:k===3?'end':k?'middle':'start',fs:12,fill:M})});return svg(W,y+8,b,'model works on questions 1 to 4, 5 to 8 and 9 to 12, one round of 400 ms after the other; model2 and model3 get no question')});

  // ---- the contract and the code for both sides
  fig('h12-gen',W=>{const w=(W-40)/2,x2=W-w-1;let b=rect(W/2-78,1,156,46,mix(P,18),P)+T(W/2,20,'chat.proto',{a:'middle',fs:14,w:700})+T(W/2,38,'the contract, one file',{a:'middle',fs:12});
    b+=NTW.arrow(W/2-40,49,1+w/2,84,{c:P})+NTW.arrow(W/2+40,49,x2+w/2,84,{c:P})+T(W/2,80,'protoc',{a:'middle',fs:12.5,w:600,halo:true});
    [[1,'app',['ModelStub','Question, Answer'],['ask.py','calls model.Ask(...)']],[x2,'model',['ModelServicer','Question, Answer'],['serve.py','has def Ask(...)']]].forEach(([x,n,g,o])=>{b+=rect(x,88,w,146,C,M)+T(x+w/2,106,n,{a:'middle',fs:13.5,w:700})+rect(x+7,114,w-14,52,S,M,{d:1})+T(x+w/2,130,'generated',{a:'middle',fs:12,fill:M});g.forEach((s,i)=>{if(i<2)b+=T(x+w/2,145+i*15,s,{a:'middle',fs:12})});b+=rect(x+7,173,w-14,52,mix(G,14),G)+T(x+w/2,189,'written by you',{a:'middle',fs:12,fill:G,w:600});o.forEach((s,i)=>{b+=T(x+w/2,204+i*15,s,{a:'middle',fs:12})})});
    b+=NTW.arrow(w+3,132,x2-2,132,{c:B})+NTW.arrow(x2-2,150,w+3,150,{c:B})+T(W/2,252,'the bytes travel between the generated parts',{a:'middle',fs:12.5,fill:B});return svg(W,258,b,'From chat.proto, protoc generates code for the app and for the model; you write ask.py and serve.py')});

  // ---- bytes, one box each
  const Q='What colour is the sky?';
  function cells(W,title,A){const n=19,cw=(W-2)/n,ch=24;let b=T(1,14,title,{fs:13,w:700});A.forEach(([s,c],i)=>{const x=1+(i%n)*cw,y=22+Math.floor(i/n)*(ch+3);b+=rect(x,y,cw-1.5,ch,mix(c,c===O?42:20),c,{rx:2})+mono(x+cw/2-.7,y+16.5,s===' '?'\u00a0':s,{a:'middle',fs:s.length>1?11:12.5,w:600})});return svg(W,22+Math.ceil(A.length/n)*(ch+3),b,title)}
  fig('h12-by1',W=>cells(W,'protobuf: 2 + 23 = 25 bytes',[['0a',O],['17',O],...[...Q].map(s=>[s,B])]));
  fig('h12-by2',W=>cells(W,'JSON: 15 + 23 = 38 bytes',[...[...'{"question":"'].map(s=>[s,O]),...[...Q].map(s=>[s,B]),['"',O],['}',O]]));

  // ---- writer and reader with different contracts
  fig('h12-evo',W=>{const R=[['new app','at most 3','10 03','new model','at most 3',G,'3 pieces, as wished'],['old app','no such field','-','new model','no limit',G,'the whole answer'],['new app','at most 3','10 03','old model','skips it',M,'the whole answer, no error'],['next app','priority 1','10 01','new model','at most 1',X_,'only "The", and no error']],w=W*.345;let b='',y=1;
    R.forEach(([a,am,by,m,mm,c,res])=>{const x2=W-w-1;b+=rect(1,y,w,42,mix(B,14),B)+T(1+w/2,y+17,a,{a:'middle',fs:12.5,w:700})+T(1+w/2,y+34,am,{a:'middle',fs:12.5})+rect(x2,y,w,42,mix(c,15),c)+T(x2+w/2,y+17,m,{a:'middle',fs:12.5,w:700})+T(x2+w/2,y+34,mm,{a:'middle',fs:12.5})+mono(W/2,y+17,by==='-'?'nothing':by,{a:'middle',fs:12.5,w:700})+NTW.arrow(w+5,y+27,x2-4,y+27,{c:M})+T(W-1,y+59,res,{a:'end',fs:12.5,w:600,fill:c});y+=72});
    return svg(W,y-4,b,R.map(r=>r[0]+' sends '+r[2]+' for '+r[1]+', '+r[3]+' reads '+r[4]+': '+r[6]).join('; '))});

  // ---- one call
  fig('h12-lad',W=>{const xa=52,xm=W-34,R=D.frames,K=['headers: POST /chat.Model/Ask','data: the question','headers: status 200','data: the answer','trailers: grpc-status 0'];let b=T(xa,14,'app',{a:'middle',fs:13,w:700})+T(xm,14,'model',{a:'middle',fs:13,w:700})+T(1,14,'ms',{fs:12,fill:M}),y=40,Y=[];
    R.forEach(([t,who,,n],i)=>{if(i===2){Y.push(y);y+=54}const c=i===4?O:who==='app'||who==='client'?B:G,l=who==='client';b+=(i===0||i===2?T(1,y+4,String(t),{fs:12,fill:M}):'')+NTW.arrow(l?xa+2:xm-2,y,l?xm-2:xa+2,y,{c})+T((xa+xm)/2,y-6,K[i]+', '+n,{a:'middle',fs:W<370?11.5:12.5,w:i===4?700:400});y+=30});
    b=line(xa,20,xa,y-14,M,1.6)+line(xm,20,xm,y-14,M,1.6)+b+rect(xm-6,Y[0]-20,12,54,mix(P,45),P,{rx:3})+T(xm-14,Y[0]+11,'the model works',{a:'end',fs:12.5,fill:P,w:600});return svg(W,y-10,b,'The app sends headers and the question; about '+R[2][0]+' ms later the model sends headers with status 200, the answer, and trailers with grpc-status 0')});
  fig('h12-env',W=>NTW.bytes({width:W,title:'The data frame with the question: 9 + 5 + 25 = 39 bytes',numbers:false,fields:[{value:'00 00 1e 00 01 00 00 00 01',name:'HTTP/2: 30 bytes, data, the last, number 1',bytes:9,kind:'connection'},{value:'00',name:'gRPC: not compressed',bytes:1,kind:'again',lit:true},{value:'00 00 00 19',name:'gRPC: 25 bytes follow',bytes:4,kind:'again',lit:true},{value:'0a 17',name:'protobuf: field 1, 23 bytes',bytes:2,kind:'key'},{value:Q,name:'the text',bytes:23,kind:'answer'}]}));

  // ---- whole or in pieces
  fig('h12-two',W=>{const x0=4,X=t=>x0+(W-70)*t/400;let b='';const row=(y,n,A)=>{b+=T(1,y+13,n,{fs:13,w:700})+line(x0,y+52,W-4,y+52,L,1.5);A.forEach(([t,s])=>{const w=Math.max(26,NTW.textWidth(s,12)+8),x=Math.min(X(t),W-w-2);b+=rect(x,y+26,w,22,mix(G,28),G,{rx:4})+T(x+w/2,y+41.5,s,{a:'middle',fs:12,w:600})+line(X(t),y+48,X(t),y+56,I,1.4)+T(X(t),y+70,String(t),{a:'middle',fs:12,fill:M})})};
    row(2,'AskPieces',D.pieces.map(([t,s])=>[t,s.trim()]));row(86,'Ask',[[D.ask,'the whole']]);return svg(W,162,b,'AskPieces: pieces after '+D.pieces.map(p=>p[0]).join(', ')+' ms; Ask: the whole answer after '+D.ask+' ms')});

  // ---- animation a: the deadline of a chain
  const A=[0,100,400,430,500];
  function sceneA(W,t){const x0=62,X=v=>x0+(W-x0-8)*v/500,upto=(a,z)=>Math.min(z,Math.max(a,t));let b=T(1,15,t+' ms',{fs:15,w:700}),y=26;
    [['the checker passes on the rest',true],['the checker keeps it to itself',false]].forEach(([title,pass])=>{b+=T(1,y+13,title,{fs:13,w:700});const Y=[y+22,y+56,y+90];
      ['app','checker','model'].forEach((n,i)=>{b+=T(1,Y[i]+18,n,{fs:12.5,w:600})+rect(x0,Y[i],W-x0-4,28,S,L,{rx:4})});
      if(t>0){b+=rect(X(0),Y[0]+3,X(upto(0,430))-X(0),22,mix(t>=430?X_:B,22),t>=430?X_:B,{rx:3})+rect(X(0),Y[1]+3,X(upto(0,100))-X(0),22,mix(P,40),P,{rx:3});if(t>=100)b+=rect(X(100),Y[1]+3,X(upto(100,pass?430:500))-X(100),22,mix(P,10),P,{rx:3,d:1})}
      b+=T(X(0)+7,Y[0]+18.5,t===0?'430 ms for everything':t>=430?'gives up at 430':'waits',{fs:12.5,w:600});
      if(t>=100){b+=T(X(100)+7,Y[1]+18.5,pass?'"330 ms left"':'"no limit"',{fs:12.5,w:600,fill:pass?G:O});const end=pass?430:500;if(t>100)b+=rect(X(100),Y[2]+3,X(upto(100,end))-X(100),22,mix(G,12),G,{rx:3});if(!pass&&t>430)b+=rect(X(430),Y[2]+3,X(500)-X(430),22,mix(O,30),O,{rx:3});
        [300,350,400,450,500].forEach((p,i)=>{if(p<=t&&(p<430||!pass)){const x=X(p)-(i===4?4:0);b+='<circle cx="'+r1(x)+'" cy="'+(Y[2]+14)+'" r="9" fill="'+(p>430?O:G)+'"'+(p===t?' class="rd-new"':'')+'/>'+T(x,Y[2]+18.5,String(i+1),{a:'middle',fs:12,w:700,fill:'var(--card)'})}});
        if(t===100)b+=T(X(100)+7,Y[2]+18.5,'begins',{fs:12.5,w:600});else if(t>=430)b+=T(X(100)+6,Y[2]+18.5,pass?'stops':t>430?'for nobody':'goes on',{fs:12.5,w:600,fill:pass?G:O})}
      b+=line(X(430),y+20,X(430),Y[2]+30,X_,1.6,1);y+=132});
    b+=T(X(0),y+6,'0',{fs:12,fill:M})+T(X(430),y+6,'430',{a:'middle',fs:12,fill:X_,w:600})+T(X(100),y+6,'100',{a:'middle',fs:12,fill:M})+T(X(300),y+6,'300',{a:'middle',fs:12,fill:M});return svg(W,y+12,b,'At '+t+' ms: with the time left passed on, the model '+(t<100?'has not begun':t<430?'writes':'has stopped after three pieces')+'; without it, the model '+(t<100?'has not begun':t<500?'writes':'has written all five pieces'))}
  const elA=$('h12-dr-a'),anA=RD.anim({card:'h12-fig-a',ctl:'h12-ctl-a',n:A.length,draw:i=>{elA.innerHTML=sceneA(RD.width(elA),A[i])},ms:4600,label:'Moment',list:'h12-sx-a'});

  // ---- animation b: who chooses
  const Bs=[['three addresses, nothing said','one choice, by the app\u2019s library'],['three addresses, round_robin','a choice for each call, by the app\u2019s library'],['balancer per connection','one choice, by the balancer'],['balancer per call','a choice for each call, by the balancer']];
  function sceneB(W,i){const [k,who]=Bs[i],R=D.copies[k],bal=i>1,ax=62,mx=W-128,bx=ax+(mx-ax-68)*.45,H=214,my=q=>54+q*56;let b=T(1,15,who,{fs:13.5,w:700});const single=R.count.filter(Boolean).length===1,conn=(x1,y1,x2,y2,on,w)=>line(x1,y1,x2,y2,on?B:L,on?(w||3):1.4,!on);
    if(bal)b+=conn(ax,my(1)+20,bx,my(1)+20,true,5);[0,1,2].forEach(q=>{const on=R.count[q]>0;if(bal){if(on||i===3)b+=conn(bx+68,my(1)+20,mx,my(q)+20,on)}else if(on)b+=conn(ax,my(1)+20,mx,my(q)+20,on,single?5:3)});
    b+=rect(1,my(1)-6,ax-1,52,mix(B,18),B)+T(1+ax/2,my(1)+16,'app',{a:'middle',fs:13,w:700})+T(1+ax/2,my(1)+34,'12 calls',{a:'middle',fs:12});if(bal)b+=rect(bx,my(1)-6,68,52,mix(P,20),P)+T(bx+34,my(1)+16,'balancer',{a:'middle',fs:12.5,w:700})+T(bx+34,my(1)+34,i===2?'1 choice':'12 choices',{a:'middle',fs:12});
    [0,1,2].forEach(q=>{const n=R.count[q],y=my(q);b+=rect(mx,y-4,126,48,n?mix(single?O:G,16):S,n?(single?O:G):L)+T(mx+7,y+13,'model'+(q?q+1:''),{fs:12.5,w:700})+T(mx+119,y+13,String(n),{a:'end',fs:13,w:700});if(!n)b+=T(mx+7,y+33,'idle',{fs:12.5,fill:M});for(let c=0;c<n;c++)b+=rect(mx+7+c*9.4,y+22,7.6,14,single?O:G,'none',{rx:2,c:'rd-new'})});
    b+=T(1,H+18,'last answer after about '+R.last.toLocaleString('en-GB')+' ms',{fs:13,w:700,fill:single?O:G});return svg(W,H+26,b,k+': '+R.count.join(', ')+' calls, last answer after '+R.last+' ms')}
  const elB=$('h12-dr-b'),anB=RD.anim({card:'h12-fig-b',ctl:'h12-ctl-b',n:Bs.length,draw:i=>{elB.innerHTML=sceneB(RD.width(elB),i)},ms:5000,label:'Setup',list:'h12-sx-b'});RD.onResize(()=>{anA.redraw();anB.redraw()});

  // ---- the live box
  (function(){const N=$('h12-nr'),V=$('h12-val'),X=$('h12-tx'),PC=['The',' sky',' is',' blue','.'],hx=b=>b.toString(16).padStart(2,'0'),KC={tag:O,length:P,text:B,value:G};
    function go(){const f=+N.value,v=Math.min(100000,Math.max(0,Math.floor(+V.value||0))),F=H12R.write(X.value,f,v),A=H12R.flat(F),r=H12R.read(A);$('h12-nro').textContent=f;
      const chip=(p)=>'<i style="background:'+mix(KC[p.what],26)+'">'+p.bytes.map(hx).join(' ')+'</i>',row=q=>'<div class="h12-ln"><div class="h"><b>'+q.parts.map(chip).join(' ')+'</b></div>'+'field '+q.field+', kind '+q.kind+': '+q.field+' × 8 + '+q.kind+' = '+(q.field*8+q.kind)+(q.kind===2?'; then the length '+q.parts[2].bytes.length+', then the text':'; then the value '+v)+'</div>';
      const json=new TextEncoder().encode(JSON.stringify(v?{text:X.value,priority:v}:{text:X.value})).length,max=r.max_pieces,ans=PC.slice(0,max||undefined).join(''),bad=f===2&&v>0;
      $('h12-res').innerHTML='<div class="h12-big"><div><div class="k">protobuf</div><div class="v">'+A.length+' bytes</div></div><div><div class="k">the same as JSON</div><div class="v">'+json+' bytes</div></div></div>'+F.map(row).join('')+(v?'':'<div class="h12-ln no">priority is 0, the default value: not written</div>')+(X.value?'':'<div class="h12-ln no">the text is empty, the default value: not written</div>')+
        '<p class="say'+(bad?' bad':'')+'"><b>The model reads:</b> text "'+RD.esc(r.text)+'", max_pieces '+max+(max?'':' (no limit)')+'. '+(r.skipped.length?'It skips field '+r.skipped[0]+', which it does not know. ':'')+(bad?'It takes your priority for a limit and answers "'+ans+'", without an error.':'It answers "'+ans+'"')+'</p>'}
    [N,V,X].forEach(e=>e.addEventListener('input',go));go()})();

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(all);
})();
