// The figures of lesson 3, 2D: the course's shared drawings (BMW, world_draw.js), the invented card (BM_CARD) and 40_js_kx_data.js (KXD: our runs and counts, Epoch AI's list).
(function(){
  if(!window.BMW||!window.RD||!window.KXD)return;const $=id=>document.getElementById(id),T=BMW.text,D=KXD,B='var(--c1)',G='var(--good)',R='var(--bad)',M='var(--mute)',L='var(--line)',I='var(--ink)',C='var(--card)',P='var(--c4)',r1=x=>Math.round(x*10)/10;
  $('kx-strip').innerHTML=BMW.strip({lesson:3});$('kx-place').textContent=BMW.place(3);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?4:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w,d)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const svg=(W,H,b,l)=>BMW.svg(W,H,b,l),stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(RD.width(el))})};

  // ---- the card's row, at the start and at the end
  $('kx-row1').innerHTML=BMW.row({card:BM_CARD,row:3,upTo:1});$('kx-row3').innerHTML=BMW.row({card:BM_CARD,row:3,upTo:3});
  fig('kx-hero',W=>BMW.axis({width:W,chance:25,ceiling:97.5,items:[{name:'GPT-4',v:35.7,kind:'Marram'}],real:'Epoch AI, own run of October 2025 and its review of the questions'}));

  // ---- stepper A: one question on its way
  const Q=['Atoms of which element are most likely to form a structure with the formula XF6?','A. Carbon  B. Nitrogen  C. Neon  D. Sulfur'];
  const SA=[{name:'The item',text:Q,by:'MMLU'},{name:'The prompt',text:['the question, the four options, and:','"Reply with the letter of the correct option only."'],by:'the program'},{name:'The output',text:'D',mono:1,by:'the small model'},{name:'The grader',text:'first letter "D", key "D": the same',by:'a few lines of code',kind:'plain'},{name:'The grade',text:['1 point','300 questions: 201 points = 67.0%'],kind:'good'}];
  RD.anim({card:'kx-fig-a',ctl:'kx-ctl-a',n:5,draw:i=>{const el=$('kx-dr-a');el.innerHTML=BMW.itemway({width:RD.width(el),steps:SA,upTo:i+1,real:'MMLU (MIT licence), high-school chemistry, question shortened; our own run'})},ms:4200,label:'Step of the question',list:'kx-sx-a'});

  // ---- widget: what is inside a score
  let gk=20,gn=4;const guess=()=>{const el=$('kx-guess'),W=RD.width(el),c=Math.min(30,(W-2)/10),ox=(W-10*c)/2,lucky=(100-gk)/gn,sc=gk+lucky,f=v=>Number.isInteger(r1(v))?String(r1(v)):r1(v).toFixed(1);let b='';
    for(let q=0;q<100;q++){const x=ox+(q%10)*c,y=Math.floor(q/10)*c,kn=q<gk,full=Math.min(1,Math.max(0,gk+lucky-q));b+=rect(x+1.5,y+1.5,c-3,c-3,kn?mix(B,62):mix(M,16),kn?B:L,{rx:3});if(!kn&&full>0)b+=rect(x+1.5,y+1.5,(c-3)*full,c-3,mix(G,62),G,{rx:3})}
    let y=10*c+20;[[B,'known: '+gk],[G,'lucky: '+(100-gk)+' / '+gn+' = '+f(lucky)],[M,'missed: '+f(100-sc)]].forEach(([k,t])=>{b+=rect(1,y-11,13,13,mix(k,k===M?16:62),k,{rx:3})+T(21,y,t,{fs:13.5,w:600});y+=21});
    b+=T(1,y+6,'score: '+f(sc)+'%',{fs:18,w:700})+T(1,y+27,'back again: ('+f(sc)+' − '+100/gn+') / '+(100-100/gn)+' = '+gk+'% known',{fs:13,fill:M});
    el.innerHTML=svg(W,y+36,b,'Known '+gk+', lucky '+f(lucky)+', score '+f(sc)+' percent with '+gn+' options')};stat.push(guess);
  $('kx-g-k').addEventListener('input',e=>{gk=+e.target.value;$('kx-g-kv').textContent=gk;guess()});RD.seg($('kx-g-n'),m=>{gn=+m;guess()});

  // ---- two readings: the probabilities of the first piece of the reply
  let rm='letter0';const read=()=>{const el=$('kx-read'),W=RD.width(el),q=D.q[rm],low=rm==='free',nm={A:'Carbon',B:'Nitrogen',C:'Neon',D:'Sulfur'},x0=96,x1=W-74,rest=1-'ABCD'.split('').reduce((s,k)=>s+q.p[k],0),pc=v=>v>=.001?(100*v).toFixed(1)+'%':v>0?(100*v).toFixed(4)+'%':'below 0.0001%';let b='',y=6;
    'ABCD'.split('').concat(['']).forEach(k=>{const v=k?q.p[k]:rest,hit=k===(low?'D':'D');b+=T(1,y+17,k?k+'. '+nm[k]:low?'"'+q.wrote+'" etc.':'other',{fs:13,w:hit&&k?700:400})+rect(x0,y+3,x1-x0,20,mix(M,10),'none',{rx:3})+rect(x0,y+3,Math.max(1.5,(x1-x0)*v),20,mix(k?(hit?G:B):M,55),k?(hit?G:B):M,{rx:3})+T(W-1,y+17,pc(v).replace('below ','< '),{a:'end',fs:v<.001?11.5:12.5});y+=31});
    b+=T(1,y+16,'written first: '+(low?'"'+q.wrote+'", no letter':'D, right'),{fs:13.5,w:700})+T(1,y+37,'most probable of A to D: D'+(low?', with 0.0033%':', right'),{fs:13.5,w:700});
    el.innerHTML=svg(W,y+46,b,'Probabilities of the first piece: '+'ABCD'.split('').map(k=>k+' '+pc(q.p[k])).join(', '));
    $('kx-r-cap').textContent=low?'Prompt 2: the model is about to write an explanation. Among the four letters D is still the largest and happens to be right here, but it is the largest of four numbers near zero.':'Prompt 1: nearly everything lies on one letter. Both readings say D. (The sizes of all bars of a prompt add up to 100%.)'};stat.push(read);RD.seg($('kx-r-m'),m=>{rm=m;read()});

  // ---- options only
  fig('kx-blindfig',W=>BMW.axis({width:W,chance:25,items:[{name:'Options only',v:'42.0',lo:36.4,hi:47.6,kind:'Sedge'},{name:'Question and options',v:'67.0',lo:61.7,hi:72.3,kind:'Marram'}],real:'our own run, 300 MMLU questions, Qwen3.5-4B, letter only'}));

  // ---- stepper B: four orders
  const EL=['Carbon','Nitrogen','Neon','Sulfur'],WR=['D','D','B','C'];
  const dB=i=>{const el=$('kx-dr-b'),W=RD.width(el);let b='';b+=T(1,15,'Order '+(i+1),{w:700,fs:14});
    for(let p=0;p<4;p++){const e=EL[(p-i+4)%4],ok=e==='Sulfur',hit='ABCD'[p]===WR[i],y=26+p*38;b+=rect(1,y,Math.min(230,W-116),31,ok?mix(G,16):mix(M,8),ok?G:L,{sw:ok?2.4:1.2})+T(13,y+20,'ABCD'[p]+'.  '+e,{fs:14,w:ok?700:400});
      if(hit){const x=Math.min(230,W-116)+8;b+='<g class="rd-new">'+line(x+12,y+15,x+34,y+15,I,2)+'<polygon points="'+x+','+(y+15)+' '+(x+13)+','+(y+9)+' '+(x+13)+','+(y+21)+'" fill="'+I+'"/>'+T(x+40,y+20,ok?'right':'wrong',{w:700,fs:13.5,fill:ok?G:R})+'</g>'}}
    b+=T(1,196,'so far: '+[1,1,2,3][i]+' of '+(i+1)+' right',{fs:13.5,w:600});el.innerHTML=svg(W,204,b,'Order '+(i+1)+': the model writes '+WR[i]+', '+(i===1?'wrong':'right'))};
  RD.anim({card:'kx-fig-b',ctl:'kx-ctl-b',n:4,draw:dB,ms:3600,label:'Order of the options',list:'kx-sx-b'});
  fig('kx-placefig',W=>{const x0=30,x1=W-2,t0=14,H=150,Y=v=>t0+(100-v)/100*H,w=(x1-x0)/4;let b='';[0,25,50,75,100].forEach(v=>{b+=line(x0,Y(v),x1,Y(v),L)+T(x0-5,Y(v)+4,v,{a:'end',fill:M})});
    'ABCD'.split('').forEach((k,i)=>{const v=D.place[k]/3;b+=rect(x0+i*w+w*.16,Y(v),w*.68,Y(0)-Y(v),mix(B,40),B,{rx:2})+T(x0+(i+.5)*w,Y(v)-6,v.toFixed(1)+'%',{a:'middle',w:700,fs:13,halo:1})+T(x0+(i+.5)*w,Y(0)+17,'at '+k,{a:'middle',fs:13})});
    return svg(W,t0+H+24,b+line(x0,Y(25),x1,Y(25),I,1.4,1),'Right answer at A 50.3 percent, B 71.0, C 75.0, D 77.3')});

  // ---- MMLU-Pro: the space, and the number of options
  const SP=D.space;let sm='0';const sp=()=>{$('kx-space').innerHTML=SP.options.map((o,i)=>'<li'+(sm==='1'&&/^ /.test(o)?' class="on"':'')+'>'+'ABCDEFGHIJ'[i]+'. '+(sm==='1'?o.replace(/^ /,'<u>space</u>'):o.trim())+'</li>').join('')};sp();RD.seg($('kx-s-m'),m=>{sm=m;sp()});
  fig('kx-nopt',W=>{const ks=[3,4,5,6,7,8,9,10],x0=66,x1=W-56;let b='',y=2;ks.forEach(k=>{const n=D.nopt[k]||D.nopt[String(k)];b+=T(1,y+14,k+' options',{fs:12.5,w:k===10?700:400})+rect(x0,y+2,Math.max(1,(x1-x0)*n/9981),15,mix(k===10?B:M,k===10?50:30),k===10?B:M,{rx:2})+T(x0+Math.max(1,(x1-x0)*n/9981)+6,y+14,n.toLocaleString('en-US'),{fs:12.5});y+=22});return svg(W,y+2,b,ks.map(k=>k+' options: '+D.nopt[k]).join(', '))});

  // ---- GPQA: the funnel
  fig('kx-funnel',W=>{let b='',y=2;[['Collected',564],['Extended set',546],['Main set: an expert agrees, not all outsiders right',448],['Diamond: the experts agree, at most one outsider right',198]].forEach(([n,v],i)=>{const on=i===3;const words=n.split(' ');let ln=[''];words.forEach(w=>{if((ln[ln.length-1]+' '+w).length*6.9>W)ln.push(w);else ln[ln.length-1]+=(ln[ln.length-1]?' ':'')+w});ln.forEach(s=>{b+=T(1,y+13,s,{fs:13,w:on?700:400});y+=17});const w=(W-44)*v/564;b+=rect(1,y+2,w,20,mix(on?B:M,on?55:28),on?B:M,{rx:3})+T(w+8,y+17,v,{w:700,fs:13.5});y+=36});return svg(W,y-4,b,'564 collected, 546 extended, 448 main, 198 Diamond')});

  // ---- 198 questions: two scores, and the coins
  fig('kx-two198',W=>BMW.axis({width:W,min:80,max:100,ceiling:97.5,items:[{name:'Gemini Helium',v:93.6,lo:90.2,hi:97.0,kind:'Marram'},{name:'Kimi K3.2 Flash',v:92.1,lo:88.3,hi:95.9,kind:'Osier'}],real:'Epoch AI, runs of December 2026; error bars are our calculation'}));
  fig('kx-coin',W=>{const R=[[3,0,'25'],[6,0,'3'],[10,4,'18'],[20,8,'4']],g=Math.min(15,(W-4)/28);let b='';R.forEach(([w,l,c],r)=>{const y=r*46;b+=T(2,y+14,w+' won, '+l+' lost',{w:600,fill:I})+T(W-2,y+14,c+' of 100',{a:'end',w:600,fill:+c<5?'var(--c3)':I});for(let i=0;i<w+l;i++)b+=rect(2+i*g,y+21,g-3,g-3,mix(i<w?B:'var(--c3)',50),i<w?B:'var(--c3)',{rx:g/2})});return svg(W,R.length*46-4,b,'Four invented cases: coins do as much as 3 to 0 in 25 of 100 series, 6 to 0 in 3, 10 to 4 in 18, 20 to 8 in 4')});

  // ---- full: the list by score
  fig('kx-hist',W=>{const x0=26,x1=W-4,t0=22,H=190,X=v=>x0+v/100*(x1-x0),Y=n=>t0+(65-n)/65*H;let b=rect(X(0),t0,X(25)-X(0),H,mix(M,16),'none',{rx:0})+rect(X(97.5),t0,X(100)-X(97.5),H,mix(R,34),'none',{rx:0});[0,20,40,60].forEach(n=>{b+=line(x0,Y(n),x1,Y(n),L)+T(x0-4,Y(n)+4,n,{a:'end',fill:M})});
    D.bands.forEach(([lo,n])=>{if(!n)return;const on=lo>=90;b+=rect(X(lo)+1,Y(n),X(5)-X(0)-2,Y(0)-Y(n),mix(on?B:M,on?60:34),on?B:M,{rx:1})});
    b+=T(X(85)-6,Y(61),'72 entries',{a:'end',w:700,fs:13,halo:1})+T(X(85)-6,Y(61)+16,'at 90% or more',{a:'end',fs:12.5,halo:1})+T(X(12.5),t0+15,'chance',{a:'middle',fs:12});[0,25,50,75,100].forEach((v,k)=>{b+=line(X(v),Y(0),X(v),Y(0)+5,M)+T(X(v),Y(0)+18,v+(v===100?'%':''),{a:k===4?'end':'middle',fill:M})});return svg(W,t0+H+24,b,'Entries in bands of 5 points: '+D.bands.map(x=>x[0]+': '+x[1]).join(', '))});

  const all=()=>stat.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();
})();
