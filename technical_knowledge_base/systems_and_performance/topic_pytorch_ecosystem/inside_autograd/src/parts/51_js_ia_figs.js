// The figures of lesson 10, 2D, with the course's shared drawings (PTW). Recorded data is filled in by lesson10/build_data.py; the numbers of the one-place example are checked by lesson10/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10;
  $('ia-strip').innerHTML=PTW.strip({lesson:10});$('ia-place').textContent=PTW.place(10);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))',f4=v=>(v<0?'−':'')+Math.abs(v).toFixed(4);
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?7:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="4 4"':'')+'/>'};
  const path=(p,c,w,d)=>'<path d="M'+p.map(q=>r1(q[0])+' '+r1(q[1])).join('L')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round"'+(d?' stroke-dasharray="6 5"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})},ptw=(id,o)=>{const el=$(id);if(el)stat.push(()=>PTW.draw(el,'grid',o(RD.width(el))))};
  const axes=(W,H,L,Bm,xs,ys,x,y)=>ys.map(v=>'<line x1="'+L+'" x2="'+(W-6)+'" y1="'+r1(y(v))+'" y2="'+r1(y(v))+'" stroke="var(--line)"/>'+T(L-7,y(v)+4,v,{fs:12,a:'end',fill:M})).join('')+xs.map(v=>T(x(v),H-Bm+17,v,{fs:12,a:'middle',fill:M})).join('');

  // the record of one place, from the loss (top) to the leaf (bottom). look(k): {l2, l3, c, on, dash}; lab: text beside an arrow, by "from-to"
  const NODE=['minus (Neg)','logarithm (Log)','division (Div)','addition (Add)','exp (Exp)','AccumulateGrad'],EDGE=[[0,1],[1,2],[2,3],[2,4],[3,4],[4,5]];
  function record(W,look,lab,tag,label){const bw=Math.min(230,W*.485),rh=56,gap=30,xl=2,xr=W-bw-2,y=k=>2+[0,1,2,3,4,5][k]*(rh+gap),x=k=>k===3?xr:xl;let b='';
    EDGE.forEach(([i,j])=>{const s=lab[i+'-'+j],c=s?O:M,w=s?2.4:1.4;let p,t;
      if(i===2&&j===3){p=[xl+bw*.8,y(2)+rh+2,xr+bw*.3,y(3)-3];t=[xr+bw*.3+10,y(3)-10]}else if(i===3){p=[xr+bw*.3,y(3)+rh+2,xl+bw*.8,y(4)-3];t=[xr+bw*.3+10,y(3)+rh+18]}
      else{const cx=xl+bw*.22;p=[cx,y(i)+rh+2,cx,y(j)-3];t=[cx+10,i===2?y(3)+rh/2+4:y(i)+rh+gap/2+4.5]}
      b+=PTW.arrow(p[0],p[1],p[2],p[3],{c,w});if(s)b+='<g class="hl">'+T(t[0],t[1],s,{fs:13,w:700,fill:O})+'</g>'});
    NODE.forEach((n,k)=>{const o=look(k),c=o.c||I;b+='<g class="'+(o.on?'rd-new':'')+'">'+rect(x(k),y(k),bw,rh,o.c?mix(o.c,o.on?30:12):'var(--card)',o.c||'var(--dim)',{sw:o.on?3:1.3,d:o.dash})+T(x(k)+10,y(k)+20,n,{fs:13,w:700})+T(x(k)+10,y(k)+41,o.l2||'',{fs:12.5,fill:o.f||I,w:o.w})+'</g>'});
    if(tag)Object.entries(tag).forEach(([k,s])=>{b+=T(xl+bw+12,y(+k)+(+k===4?34:22),s,{fs:12.5,fill:M})});
    return RD.svg(W,y(5)+rh+4,b,label)}
  const MADE=['made the loss, 0.5108','made ln 0.6 = −0.5108','made prob, 0.6','made total, 10','made part, 6','for the leaf score, 1.7918'];
  fig('ia-f-nodes',W=>record(W,k=>({c:k===5?G:k===4?B:null,l2:MADE[k]}),{},{0:'loss.grad_fn',4:'two arrows lead here'},'The record of one place: minus points to logarithm, that to division; division points to addition and to exp; addition points to exp; exp points to AccumulateGrad'));
  const KEEP=['keeps nothing','keeps 0.6','keeps 6 and 10','keeps nothing','keeps 6','keeps nothing'];
  fig('ia-f-kept',W=>record(W,k=>/no/.test(KEEP[k])?{l2:KEEP[k],f:M}:{c:B,l2:KEEP[k],w:700},{},{1:'its input, prob',2:'its inputs, part and total',4:'its result, part'},'What the nodes keep: logarithm 0.6, division 6 and 10, exp 6; minus, addition and AccumulateGrad nothing'));

  // section 3: the engine's counts and the slopes, step by step
  const drA=$('ia-dr-a'),wait=[0,1,1,1,2,1],SEND=[[],['0-1','−1'],['1-2','−1.6667'],['2-3','+0.1','2-4','−0.1667'],['3-4','+0.1'],['4-5','−0.4']],RUN=[null,0,1,2,3,4];
  const stepA=i=>{const lab={},got=[1,0,0,0,0,0];for(let s=1;s<=i;s++)for(let q=0;q<SEND[s].length;q+=2){lab[SEND[s][q]]=SEND[s][q+1];got[+SEND[s][q][2]]++}
    const sum=k=>k===0?'1':k===1?'−1':k===2?'−1.6667':k===3?'0.1':k===4?(got[4]===1?'−0.1667':'−0.0667'):'−0.4',W=Math.min(560,RD.width(drA));
    drA.innerHTML=record(W,k=>{const now=RUN[i]===k,ran=RUN.slice(1,i).includes(k),left=wait[k]-(k?got[k]:0);
      if(k===5&&i===5)return {c:G,on:true,l2:'score.grad = −0.4',w:700};if(now)return {c:O,on:true,l2:'runs with '+sum(k),w:700};if(ran)return {l2:'has run',f:M,dash:true};
      if(left<=0)return {c:G,l2:'ready, has '+sum(k),w:600};return {l2:got[k]&&k?'has '+sum(k)+', waits for 1':'waits for '+left,c:got[k]&&k?O:null}},lab,null,'step '+(i+1)+' of the way back')};
  const A=RD.anim({card:'ia-fig-a',ctl:'ia-ctl-a',n:6,ms:6000,label:'Step of the way back',list:'ia-sx-a',draw:stepA});

  // section 4: the puzzle's lines, the two counters and the notes
  const drB=$('ia-dr-b'),LINE=['part = table.exp()','total = part.sum(...)','total += 1e-9','part /= total','loss.backward()'];
  const stepB=i=>{const W=Math.min(600,RD.width(drB)),cw=(W-22)/2,xr=W-cw-2,h=96,y1=66,y2=y1+h+22;let b=rect(2,2,W-4,32,'var(--soft)','var(--line)')+T(12,23,LINE[i],{fs:14,w:700})+T(2,55,'the tensors',{fs:12.5,fill:M,w:600})+T(xr,55,'what a node noted',{fs:12.5,fill:M,w:600});
    const box=(x,y,on,c,t,l,cnt,hot,cl)=>'<g class="'+(on?'rd-new':'')+'">'+rect(x,y,cw,h,on?mix(c,24):'var(--card)',c,{sw:on?2.8:1.3})+T(x+10,y+21,t,{fs:13,w:700})+T(x+10,y+44,l,{fs:12.5})+(cnt===null?'':T(x+10,y+78,cl,{fs:12.5,fill:M})+T(x+cw-12,y+81,cnt,{fs:21,w:700,a:'end',fill:hot?X:I}))+'</g>';
    const pc=i>=3?1:0,tc=i>=2?1:0,bad=i===4;
    b+=box(2,y1,i===0||i===3,bad?X:B,i>=3?'part, from the division':'part, from exp',i>=3?'0.1, 0.6, 0.3':'1, 6, 3',pc,bad,'counter');
    b+=box(xr,y1,i===0||bad,bad?X:B,'exp node',bad?'0 is not 1: error':i===3?'still holds this block':'keeps part',0,bad,'noted');
    if(i>=1)b+=box(2,y2,i===1||i===2,B,'total','10',tc,false,'counter');
    if(i>=3)b+=box(xr,y2,i===3,B,'division node',bad?'1 is 1: fine':'keeps total',1,false,'noted');else if(i>=1)b+=rect(xr,y2,cw,h,'none','var(--dim)',{d:1})+T(xr+10,y2+42,'nobody has kept',{fs:12.5,fill:M})+T(xr+10,y2+60,'total so far',{fs:12.5,fill:M});
    drB.innerHTML=RD.svg(W,y2+h+4,b,'line '+LINE[i]+': counter of part '+pc+', noted by exp 0; counter of total '+tc)};
  const Bm=RD.anim({card:'ia-fig-b',ctl:'ia-ctl-b',n:5,ms:6000,label:'Line of the puzzle',list:'ia-sx-b',draw:stepB});

  // the .data trap
  const DD=@@JSON data@@;
  ptw('ia-f-data',w=>({data:[DD.right.slopes[0].map(f4),DD.data.slopes[0].map(f4)],rows:['right','with .data'],cols:['e','h','s'],good:[[0,null]],bad:[[1,null]],cell:Math.min(96,(w-100)/3)}));

  // section 5: nodes that each backward runs
  const Q=@@JSON memory@@,ra=Q['retain, no update'].map(r=>r[2]),de=Q.detach.map(r=>r[2]);
  fig('ia-f-steps',W=>{const H=270,L=30,gw=(W-L-8)/8,x=k=>L+gw*k,y=v=>16+(30-v)/30*(H-66);let b=axes(W,H,L,46,[],[0,10,20,30],x,y);
    ra.forEach((v,k)=>{const w=gw*.36;b+=rect(x(k)+gw*.1,y(v),w,y(0)-y(v),O,null,{rx:2})+rect(x(k)+gw*.54,y(de[k]),w,y(0)-y(de[k]),G,null,{rx:2})+T(x(k)+gw*.1+w/2,y(v)-5,v,{fs:12,a:'middle',w:600})+T(x(k)+gw*.54+w/2,y(de[k])-5,de[k],{fs:12,a:'middle',w:600})+T(x(k)+gw/2,H-29,k,{fs:12.5,a:'middle',fill:M})});
    return RD.svg(W,H,b+T(L+gw*4,H-8,'step',{fs:12.5,a:'middle',fill:M})+T(L+4,12,'nodes run by backward()',{fs:12.5,fill:M}),'Nodes run in steps 0 to 7: '+ra.join(', ')+' with retain_graph, '+de.join(', ')+' with detach')});

  // section 6: the staircase and the line
  fig('ia-f-round',W=>{const H=290,L=30,x=v=>L+6+v/3.4*(W-L-16),y=v=>14+(3.4-v)/3.4*(H-62),s=1.7918;let b=axes(W,H,L,44,[0,1,2,3],[0,1,2,3],x,y)+path([[x(0),y(0)],[x(3.4),y(3.4)]],O,2.2,1);
    b+=path([[x(0),y(0)],[x(.5),y(0)]],B,3)+path([[x(.5),y(1)],[x(1.5),y(1)]],B,3)+path([[x(1.5),y(2)],[x(2.5),y(2)]],B,3)+path([[x(2.5),y(3)],[x(3.4),y(3)]],B,3);[.5,1.5,2.5].forEach((v,k)=>{b+=path([[x(v),y(k)],[x(v),y(k+1)]],M,1,1)});
    b+=path([[x(s),y(0)],[x(s),y(.25)]],M,1.2,1)+'<circle cx="'+r1(x(s))+'" cy="'+r1(y(2))+'" r="6" fill="'+I+'"/><g class="hl">'+T(x(s)-4,y(2)-14,'1.7918 becomes 2',{fs:13,w:700,a:'middle'})+T(x(3.35),y(1.62),'forward: slope 0',{fs:13,w:700,fill:B,a:'end'})+T(x(1.02),y(.52)+4,'backward: slope 1',{fs:13,w:700,fill:O})+'</g>';
    return RD.svg(W,H,b+T((L+W)/2,H-6,'score',{fs:12.5,a:'middle',fill:M}),'Rounding as a staircase and the straight line of slope 1 that the way back uses')});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
