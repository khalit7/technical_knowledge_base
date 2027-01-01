// The figures of lesson 4, 2D: the course's shared drawings (BMW, world_draw.js), the invented card (BM_CARD) and 40_js_wk_data.js (WKD: recorded numbers of the sources).
(function(){
  if(!window.BMW||!window.RD||!window.WKD)return;const $=id=>document.getElementById(id),T=BMW.text,D=WKD,B='var(--c1)',G='var(--good)',R='var(--bad)',M='var(--mute)',L='var(--line)',O='var(--c5)',r1=x=>Math.round(x*10)/10;
  $('wk-strip').innerHTML=BMW.strip({lesson:4});$('wk-place').textContent=BMW.place(4);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx===undefined?3:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.a!==undefined?' opacity="'+o.a+'"':'')+'/>'};
  const line=(x1,y1,x2,y2,c,w)=>'<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"/>';
  const cross=(x,y,s)=>'<path d="M'+r1(x+s*.28)+' '+r1(y+s*.28)+'L'+r1(x+s*.72)+' '+r1(y+s*.72)+'M'+r1(x+s*.72)+' '+r1(y+s*.28)+'L'+r1(x+s*.28)+' '+r1(y+s*.72)+'" stroke="var(--ink)" stroke-width="1.5" fill="none"/>';
  const svg=(W,H,b,l)=>BMW.svg(W,H,b,l),stat=[],adv=[],fig=(id,f,to)=>{const el=$(id);if(el)(to||stat).push(()=>{el.innerHTML=f(RD.width(el))})};
  // squares in groups with a legend under them: groups [[count, colour, words]]
  const squares=(W,cols,groups,max)=>{const c=Math.min(max||34,(W-2)/cols),n=groups.reduce((s,g)=>s+g[0],0),ox=(W-cols*c)/2;let b='',i=0;
    groups.forEach(([k,col])=>{for(let q=0;q<k;q++,i++){const x=ox+(i%cols)*c,y=Math.floor(i/cols)*c;b+=rect(x+1.5,y+1.5,c-3,c-3,mix(col,col===M?16:58),col)}});
    let y=Math.ceil(n/cols)*c+20;groups.forEach(([k,col,t])=>{b+=rect(1,y-11,13,13,mix(col,col===M?16:58),col);const w=Math.floor((W-24)/6.9),ws=t.split(' ');let ln=[k+''];ws.forEach(s=>{if((ln[ln.length-1]+' '+s).length>w)ln.push(s);else ln[ln.length-1]+=' '+s});ln.forEach((s,j)=>{b+=T(21,y+j*17,s,{fs:13,w:j?400:600})});y+=17*ln.length+5});
    return svg(W,y-8,b,groups.map(g=>g[0]+' '+g[2]).join('; '))};

  // ---- the card's row, at the start and in section 9
  $('wk-row1').innerHTML=BMW.row({card:BM_CARD,row:4,upTo:1});$('wk-row3').innerHTML=BMW.row({card:BM_CARD,row:4,upTo:3});
  fig('wk-hero',W=>squares(W,8,[[12,R,'cannot be answered as written'],[10,O,'clear, but a right answer can be marked wrong'],[26,M,'no such error found']]));

  // ---- stepper A: a right answer on its way to 0 points
  const SA=[{name:'The question',text:['Solve the equation −47 = g + 24.','A. −71   B. −23   C. 23   D. 71'],by:'MMLU'},{name:'Solve it',text:['g = −47 − 24 = −71: option A','check: −71 + 24 = −47'],by:'the taker',kind:'good'},{name:'The key',text:['B, −23','check: −23 + 24 = 1, not −47'],by:'MMLU',kind:'bad'},{name:'The grade',text:'answer A, key B: not the same, 0 points',by:'the grader',kind:'plain'}];
  RD.anim({card:'wk-fig-a',ctl:'wk-ctl-a',n:4,draw:i=>{const el=$('wk-dr-a');el.innerHTML=BMW.itemway({width:RD.width(el),steps:SA,upTo:i+1,real:'MMLU (MIT licence); key corrected in MMLU-Redux (CC BY 4.0)'})},ms:4200,label:'Step of the question',list:'wk-sx-a'});

  // ---- widget: a score from good and wrong keys
  const cw=$('wk-c-w'),cm=$('wk-c-m'),ca=$('wk-c-a');
  const sq=()=>{const w=+cw.value,m=+cm.value;ca.max=w;if(+ca.value>w)ca.value=w;const a=+ca.value;$('wk-c-wv').textContent=w;$('wk-c-mv').textContent=m;$('wk-c-av').textContent=a;
    const el=$('wk-sq'),W=RD.width(el),c=Math.min(25,(W-2)/10),ox=(W-10*c)/2,sc=100-w-m+a;let b='';
    for(let q=0;q<100;q++){const x=ox+(q%10)*c,y=Math.floor(q/10)*c,bad=q>=100-w,pt=bad?q<100-w+a:q<100-w-m,col=bad?R:B;b+=rect(x+1.5,y+1.5,c-3,c-3,mix(col,pt?62:10),col);if(!pt)b+=cross(x,y,c)}
    let y=10*c+20;[[B,'good key, point: '+(100-w-m)+(m?'   (crossed: '+m+' missed)':'')],[R,'wrong key, point for agreeing: '+a+(w-a?'   (crossed: '+(w-a)+')':'')]].forEach(([k,t])=>{b+=rect(1,y-11,13,13,mix(k,62),k)+T(21,y,t,{fs:13});y+=21});
    b+=T(1,y+7,'score '+(100-w-m)+' + '+a+' = '+sc,{fs:18,w:700})+T(1,y+28,'ceiling 100 − '+w+' = '+(100-w)+(sc>100-w?': the score lies above it':sc===100-w?': just reached':''),{fs:13.5,w:600,fill:sc>100-w?R:M});
    el.innerHTML=svg(W,y+37,b,'Score '+sc+', ceiling '+(100-w))};stat.push(sq);[cw,cm,ca].forEach(e=>e.addEventListener('input',sq));

  // ---- stepper B: the filter. 200 squares, 5 questions each: 190 good, 10 faulty; kept 19 and 9
  const dB=i=>{const el=$('wk-dr-b'),W=RD.width(el),cols=20,c=Math.min(21,(W-2)/cols),ox=(W-cols*c)/2;let b='';
    b+=T(1,14,['1,000 questions sent in','950 good questions: 95 stay','50 faulty questions: 45 stay','The finished exam: 140 questions'][i],{fs:14,w:700});
    for(let q=0;q<200;q++){const bad=q>=190,k=bad?q-190:q,keep=bad?k<9:k<19,tested=bad?i>=2:i>=1,out=tested&&!keep,x=ox+(q%cols)*c,y=24+Math.floor(q/cols)*c;b+=rect(x+1,y+1,c-2,c-2,mix(bad?R:B,out?6:62),out?L:bad?R:B,{rx:2})}
    let y=24+10*c+24;const g=i>=1?95:950,f=i>=2?45:50,tot=g+f,w=W-2,wf=w*f/tot;
    b+=rect(1,y,w-wf,22,mix(B,50),B,{rx:2})+rect(1+w-wf,y,wf,22,mix(R,60),R,{rx:2});y+=40;
    b+=T(1,y,g+' good',{fs:13,w:600})+T(W-1,y,f+' faulty: '+Math.round(100*f/tot)+'%',{a:'end',fs:13.5,w:700,fill:i===3?R:undefined});
    el.innerHTML=svg(W,y+8,b,g+' good, '+f+' faulty questions')};
  RD.anim({card:'wk-fig-b',ctl:'wk-ctl-b',n:4,draw:dB,ms:4400,label:'Step of the filter',list:'wk-sx-b'});

  // ---- bars: HLE's way, the eight fields
  fig('wk-funnel',W=>{let b='',y=2;[['Attempts on the models',70000,'70,000'],['Passed the filter, read by experts',13000,'about 13,000'],['The public exam',2500,'2,500']].forEach(([n,v,t],i)=>{b+=T(1,y+13,n,{fs:13,w:i===2?700:400});const w=(W-96)*v/70000;b+=rect(1,y+20,w,20,mix(i===2?B:M,i===2?55:28),i===2?B:M)+T(w+8,y+35,t,{w:700,fs:13.5});y+=56});return svg(W,y-8,b,'70,000 attempts, about 13,000 passed, 2,500 in the public exam')});
  fig('wk-fields',W=>{const x0=130,c=Math.min(26,(W-x0-52)/6);let b=T(W-1,12,'of the exam',{a:'end',fs:12,fill:M}),y=20;D.fields.slice().sort((p,q)=>q[1]-p[1]||q[2]-p[2]).forEach(([n,f,s])=>{b+=T(1,y+c/2+5,n,{fs:13,w:n==='Mathematics'?700:400});for(let i=0;i<6;i++)b+=rect(x0+i*c+1.5,y+1.5,c-3,c-3,mix(i<f?R:M,i<f?58:14),i<f?R:M);b+=T(W-1,y+c/2+5,s+'%',{a:'end',fs:13,w:n==='Mathematics'?700:400});y+=c+5});return svg(W,y,b,D.fields.map(f=>f[0]+' '+f[1]+' of 6').join(', '))});

  // ---- before and after: two dots on a line. rows [[name, a, b]]
  const dumb=(W,rows,o)=>{const X=v=>14+v/o.max*(W-70);let b='',y=o.y||0;rows.forEach(([n,p,q])=>{b+=T(1,y+13,n,{fs:13,w:600})+T(W-1,y+13,'+'+(q-p).toFixed(1),{a:'end',fs:13,w:700});y+=26;b+=line(X(p),y,X(q),y,mix(G,60),5)+'<circle cx="'+r1(X(p))+'" cy="'+y+'" r="5.5" fill="'+M+'"/><circle cx="'+r1(X(q))+'" cy="'+y+'" r="5.5" fill="'+G+'"/>'+T(X(p)-9<30?X(p):X(p)-10,X(p)-9<30?y+20:y+4,p.toFixed(1),{a:X(p)-9<30?'middle':'end',fs:12})+T(X(q)+10,y+4,q.toFixed(1),{fs:12});y+=X(p)-9<30?30:17});return [b,y]};
  let vm='all';const verif=()=>{const el=$('wk-verif'),W=RD.width(el),j=vm==='all'?0:4,rows=Object.entries(D.hv).map(([n,v])=>[n.replace(' reasoning','').replace('-Thinking',''),v[j],v[j+2]]).sort((p,q)=>q[1]-p[1]),[b,y]=dumb(W,rows,{max:60});
    el.innerHTML=svg(W,y,b,rows.map(r=>r[0]+' '+r[1]+' to '+r[2]).join(', '))};stat.push(verif);RD.seg($('wk-v-m'),m=>{vm=m;verif()});
  fig('wk-tools',W=>{let b='',y=0;D.tools.forEach(([g,rows])=>{b+=T(1,y+14,g,{fs:13.5,w:700,fill:B});const d=dumb(W,rows,{max:100,y:y+22});b+=d[0];y=d[1]+10});return svg(W,y,b,D.tools.map(g=>g[0]+': '+g[1].map(r=>r[0]+' '+r[1]+' to '+r[2]).join(', ')).join('; '))},adv);

  // ---- 69 keys, 98 answers
  fig('wk-waffle',W=>squares(W,10,[[34,R,'already corrected by people'],[29,O,'refuted by the authors\' check'],[6,M,'still open'],[0,G,'confirmed']],30));
  fig('wk-phys',W=>squares(W,14,[[86,R,'the question or its key is faulty'],[4,O,'right answer, not accepted by the grader'],[8,B,'the model was wrong']],26));
  $('wk-hv').innerHTML=Object.entries(D.hv).map(([n,v])=>'<tr><td>'+RD.esc(n)+'</td><td class="n">'+[v[0].toFixed(2),v[2].toFixed(1)].join(' → ')+', +'+(v[2]-v[0]).toFixed(2)+'</td><td class="n">'+[v[4].toFixed(2),v[6].toFixed(2)].join(' → ')+', +'+(v[6]-v[4]).toFixed(2)+'</td></tr>').join('');

  const all=()=>stat.forEach(f=>f()),ad=()=>adv.forEach(f=>f());RD.onRender(all);RD.onResize(all);all();RD.onRender(ad,'t-adv');RD.onResize(ad,'t-adv');ad();
})();
