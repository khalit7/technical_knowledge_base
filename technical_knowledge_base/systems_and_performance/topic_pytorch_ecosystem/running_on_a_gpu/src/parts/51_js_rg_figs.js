// The figures of lesson 11, 2D, with the course's shared drawings (PTW). Numbers: lesson11/card.json, checked by lesson11/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',L='var(--line)',B='var(--c1)',O='var(--c2)',G='var(--good)',r1=x=>Math.round(x*10)/10,num=PTW.num;
  $('rg-strip').innerHTML=PTW.strip({lesson:11});$('rg-place').textContent=PTW.place(11);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?6:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(640,RD.width(el)))})};

  // section 1: three matmuls, Python and the card; the calls are drawn wider than they are
  const da=$('rg-dr-a'),CALL=[['b',0,3],['c',3.2,6.2],['d',6.4,9.4]],WORK=[['b',.4,17],['c',17,33],['d',33,49]];
  const AT=[{t:0},{t:3,q:[]},{t:6.2,q:['c']},{t:9.4,q:['c','d']},{t:25,q:['d']},{t:49,q:[]}];
  const drawA=i=>{const W=Math.min(640,RD.width(da)),t=AT[i].t,p=[],g=[];CALL.forEach(([n,a,b],k)=>{if(i>k)p.push({from:a,to:b,label:n,kind:'call'})});if(i>=4)p.push({from:9.6,to:t,label:'waits',kind:'wait'});
    WORK.forEach(([n,a,b],k)=>{if(i>0&&t>a)g.push({from:a,to:Math.min(b,t),label:n,kind:'work'})});
    const top=PTW.lanes({lanes:[{name:'Python',bars:p},{name:'the card',bars:g}],end:50,width:W}),q=AT[i].q;
    const say=!q?'nothing handed over yet':q.length?'waiting in the queue: '+q.join(', '):i===5?'the queue is empty, the card is done':'the queue is empty: b has begun';
    da.innerHTML=top+PTW.svg(W,34,T(3,20,say,{fs:14,w:600}),say)};
  const A=RD.anim({card:'rg-fig-a',ctl:'rg-ctl-a',n:6,ms:4600,list:'rg-sx-a',label:'Step',draw:drawA});

  // section 6: one block through five lines
  const db=$('rg-dr-b'),ST=[['at the start',0,0,33125],['a is made',1000,1000,32125],['after del a',0,1000,32125],['a is made again',1000,1000,32125],['after empty_cache',0,0,33125]];
  const drawB=i=>{const W=Math.min(640,RD.width(db)),[n,a,r,f]=ST[i],w0=Math.max(46,W*.13),w1=W*.36,y=30,h=64;let b=T(2,16,n,{fs:15,w:700});
    b+=rect(2,y,W-4,h,'var(--card)',L,{rx:4})+rect(2,y,w0,h,'var(--soft)',L,{rx:4})+T(2+w0/2,y+h/2+5,'546',{fs:13,a:'middle',fill:M});
    if(r)b+='<g class="'+(i===1?'rd-new':'')+'">'+rect(2+w0,y,w1,h,mix(a?B:O,a?38:26),a?B:O,{rx:4,d:!a})+T(2+w0+w1/2,y+h/2+5,a?'a: 1,000':'empty: 1,000',{fs:14,a:'middle',w:600})+'</g>';
    const fx=2+w0+(r?w1:0);b+=T((fx+W-2)/2,y+h/2+5,'free: '+num(f),{fs:14,a:'middle'});
    [['allocated',a,B],['reserved',r,O],['free',f,M]].forEach(([k,v,c],j)=>{const x=2+j*(W-4)/3;b+=T(x+4,y+h+32,k,{fs:13,fill:M})+T(x+4,y+h+54,num(v),{fs:18,w:700})});
    db.innerHTML=PTW.svg(W,y+h+64,b,n+': allocated '+a+', reserved '+r+', free '+f+' MB')};
  const Bn=RD.anim({card:'rg-fig-b',ctl:'rg-ctl-b',n:5,ms:4600,list:'rg-sx-b',label:'Line of the output',draw:drawB});

  // section 7: 45 blocks, two places each
  fig('rg-f-pieces',W=>{const cols=W<480?9:15,rows=45/cols,g=5,bw=(W-4-(cols-1)*g)/cols,bh=30,H=rows*(bh+g);let b='';
    [['Every second one dropped: 45 pieces of 10 MB',k=>k%2===1],['The first 45 dropped: 22 empty blocks',k=>k>=45]].forEach(([t,keep],n)=>{const y0=n*(H+46);b+=T(2,y0+14,t,{fs:13,w:700});
      for(let i=0;i<45;i++){const x=2+(i%cols)*(bw+g),y=y0+24+Math.floor(i/cols)*(bh+g),k=[keep(2*i),keep(2*i+1)],none=!k[0]&&!k[1];b+=rect(x,y,bw,bh,none?mix(G,30):'var(--card)',none?G:'var(--dim)',{rx:3});k.forEach((v,j)=>{if(v)b+=rect(x+2+j*(bw-2)/2,y+3,(bw-6)/2,bh-6,mix(B,48),B,{rx:2,sw:1})})}});
    return PTW.svg(W,2*(H+46)-18,b,'Above: all 45 blocks hold one tensor and one hole. Below: 22 blocks are empty, one is half empty, 22 are full')});

  // the start: 1,000 MB, 494 in use, 450 reserved and unused, 56 not taken; below, the tensor that fails
  fig('rg-f-oom',W=>{const X=v=>2+v/1000*(W-4);let b='';[[0,494,B,'in use'],[494,944,O,'not in use'],[944,1000,null,'']].forEach(([p,q,c,t])=>{b+=rect(X(p),4,X(q)-X(p)-1,40,c?mix(c,34):'var(--card)',c||'var(--dim)',{rx:3});if(t)b+=T((X(p)+X(q))/2,29,t+(W>400?', '+(q-p)+' MB':''),{fs:13,a:'middle',w:600})});
    b+=rect(2,58,X(100)-2,30,'var(--card)','var(--bad)',{rx:3,d:true})+T(X(100)+8,78,'wanted: 100 MB',{fs:13,w:600});return PTW.svg(W,94,b,'494 MB in use, 450 MB reserved and not in use, 56 MB not taken; a tensor of 100 MB fails')});
  const lanes=(id,o)=>fig(id,W=>PTW.lanes({...o,width:W})),bar=(from,to,label,kind)=>({from,to,label,kind});
  // section 2: two steps; Python: 6 ms other work, 3 ms for the step's calls; the card: 8 ms for a step
  lanes('rg-f-item0',{lanes:[{name:'Python, no .item()',bars:[bar(0,6,'other','other'),bar(6,9,'step','call'),bar(9,15,'other','other'),bar(15,18,'step','call')]},{name:'the card',bars:[bar(6.4,14.4,'step 1','work'),bar(15.4,23.4,'step 2','work')]}],end:29});
  lanes('rg-f-item1',{lanes:[{name:'Python, .item() in every step',bars:[bar(0,6,'other','other'),bar(6,9,'step','call'),bar(9,14.1,'waits','wait'),bar(14.1,20.1,'other','other'),bar(20.1,23.1,'step','call'),bar(23.1,28.2,'waits','wait')]},{name:'the card',bars:[bar(6.1,14.1,'step 1','work'),bar(20.2,28.2,'step 2','work')]}],end:29});
  // section 3: three ways to read the clock
  const CARD={name:'the card',bars:[bar(0,9,'earlier work','other'),bar(9,19,'yours','work')]},R=[['no wait',[bar(3,5.5,'','call')],[3,5.5]],['wait at the end only',[bar(3,5.5,'','call'),bar(5.5,19,'waits','wait')],[3,19]],['wait before and at the end',[bar(3,9,'waits','wait'),bar(9,11.5,'','call'),bar(11.5,19,'waits','wait')],[9,19]]];
  R.forEach(([n,bars,[p,q]],i)=>lanes('rg-f-c'+i,{lanes:[{name:'Python: '+n,bars},CARD],end:20,marks:[{at:p,label:'clock'},{at:q,label:'clock again'}]}));
  // section 4: the late error
  lanes('rg-f-late',{lanes:[{name:'Python',bars:[bar(0,1.6,'','call'),bar(1.8,3.4,'','bad'),bar(3.6,5.2,'','call'),bar(5.4,7,'','call'),bar(7.2,17,'.item() waits','wait'),bar(17,20,'error','bad')]},{name:'the card',bars:[bar(.8,15,'matmul','work'),bar(15,17,'','bad')]}],end:20,links:[[0,2.6,1,16]],marks:[{at:2.6,label:'line 10, the look-up, is handed over'},{at:16,label:'it fails'},{at:18.5,label:'line 14 is named'}]});
  // section 5: a round of the loop, and the way of a batch
  [['ordinary memory: 30.9 ms',10.9,25.6,true],['pinned memory: 25.7 ms',5.7,20.4,true],['pinned, non_blocking: 20.3 ms',5.4,20.1,false]].forEach(([n,c,m,w],i)=>lanes('rg-f-loop'+i,{lanes:[{name:'Python, '+n,bars:w?[bar(0,c,'waits','wait'),bar(c,c+20,'other work, 20','other')]:[bar(0,20.3,'other work, 20','other')]},{name:'the card',bars:[bar(0,c,'copy','call'),bar(c,m,'matmul','work')]}],end:33}));
  fig('rg-f-path',W=>{const bw=W*.25,gx=(W-4-3*bw)/2,x=i=>2+i*(bw+gx),h=36,box=(i,y,t,c)=>rect(x(i),y,bw,h,mix(c,22),c)+T(x(i)+bw/2,y+23,t,{fs:13,a:'middle',w:600}),ar=(i,y,j)=>{const a=x(i)+bw+3,z=x(j)-4;return '<path d="M'+r1(a)+' '+(y+18)+'H'+r1(z-6)+'" stroke="var(--ink)" stroke-width="1.8" fill="none"/><path d="M'+r1(z-8)+' '+(y+13)+'l8 5l-8 5z" fill="var(--ink)"/>'};
    return PTW.svg(W,96,box(0,4,'ordinary',B)+ar(0,4,1)+box(1,4,'pinned',O)+ar(1,4,2)+box(2,4,'the card',G)+box(0,54,'pinned',O)+ar(0,54,2)+box(2,54,'the card',G),'ordinary memory, then a pinned place, then the card; or pinned memory, then the card')});
  // section 7: 240 dropped, 96 kept, 240 again, with and without expandable segments
  fig('rg-f-grow',W=>{const X=v=>v/490*(W-6);let b='';[['as usual: 482 MB reserved',[[0,96,1],[96,241,0],[242,485,1]],[[0,241],[242,486]]],['with the setting: 357 MB reserved',[[0,96,1],[96,336,1],[336,357,0]],[[0,357]]]].forEach(([t,parts,bl],n)=>{const y=n*72;b+=T(2,y+14,t,{fs:13,w:700});parts.forEach(([p,q,u])=>{b+=rect(3+X(p),y+22,X(q-p)-1,34,mix(u?B:O,u?40:26),u?B:O,{rx:2,sw:1});if(q-p>50)b+=T(3+X((p+q)/2),y+44,q-p<100?'96':u?'240':'145',{fs:13,a:'middle',w:600})});bl.forEach(([p,q])=>{b+=rect(2+X(p),y+21,X(q-p),36,'none','var(--ink)',{rx:3,sw:1.6})})});
    return PTW.svg(W,132,b,'As usual two blocks of 241 MB, the first with 96 MB in it and 145 empty; with the setting one block of 357 MB with both tensors')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bn.redraw()});
})();
