// The figures of lesson 5, 2D, with the course's shared drawings (PTW). Recorded data (filled in by lesson5/build_data.py); the numbers in the two steppers are checked by lesson5/check_numbers.py.
(function(){
  if(!window.PTW||!window.RD)return;const $=id=>document.getElementById(id),T=PTW.text,M='var(--mute)',I='var(--ink)',B='var(--c1)',O='var(--c2)',G='var(--good)',X='var(--bad)',r1=x=>Math.round(x*10)/10,num=PTW.num;
  $('tl-strip').innerHTML=PTW.strip({lesson:5});$('tl-place').textContent=PTW.place(5);
  const mix=(c,p)=>'color-mix(in srgb,'+c+' '+p+'%,var(--card))';
  const rect=(x,y,w,h,f,s,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" rx="'+(o.rx===undefined?8:o.rx)+'" fill="'+f+'" stroke="'+(s||'none')+'" stroke-width="'+(o.sw||1.2)+'"'+(o.d?' stroke-dasharray="5 4"':'')+'/>'};
  const path=(p,c,w,d)=>'<path d="M'+p.map(q=>r1(q[0])+' '+r1(q[1])).join('L')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round"'+(d?' stroke-dasharray="5 4"':'')+'/>';
  const stat=[],fig=(id,f)=>{const el=$(id);if(el)stat.push(()=>{el.innerHTML=f(Math.min(620,RD.width(el)))})};

  // section 1: five lines, four boxes
  const LINES=['batch','forward','backward','update','clear'];
  const SA=[ // one state per step: parameters, .grad, memory, generator; tag r (read), w (changed), rw
    [['3.5432',''],['None',''],['0.000410',''],['500 batches','']],
    [['3.5432',''],['None',''],['0.000410',''],['501 batches','rw']],
    [['3.5432','r'],['None',''],['0.000410',''],['501 batches','']],
    [['3.5432',''],['0.0046','w'],['0.000410',''],['501 batches','']],
    [['3.5404','rw'],['0.0046','r'],['0.000831','rw'],['501 batches','']],
    [['3.5404',''],['None','w'],['0.000831',''],['501 batches','']]];
  const BOX=['parameters','.grad','optimiser\'s memory','generator\'s state'],SUB=['score of \'e\' after \'h\'','slope of this score','mean of its slopes','it has made'];
  const NOTE=['Nothing has run yet.','Drawn: 8 windows of 64 characters.','Returned: the loss, 2.3098.','Read: the record behind the loss.','The only line that changes the parameters.','Ready for step 501.'];
  const drA=$('tl-dr-a'),TAG={r:'read',w:'changed',rw:'read, changed'};
  const stepA=i=>{const W=Math.min(620,RD.width(drA)),lw=(W-4)/5,bw=(W-14)/2,bh=92;let b='';
    LINES.forEach((t,k)=>{const on=k===i-1;b+=rect(2+k*lw+2,2,lw-4,32,on?mix(B,30):'var(--soft)',on?B:'var(--line)',{sw:on?2:1})+T(2+(k+.5)*lw,23,t,{fs:W<400?12:13.5,a:'middle',w:on?700:500,fill:on||k<i-1?I:M})});
    SA[i].forEach(([v,g],k)=>{const x=2+(k%2)*(bw+10),y=50+(k>>1)*(bh+12),c=g.includes('w')?O:g?B:'var(--line)',f=g.includes('w')?mix(O,22):g?mix(B,18):'var(--card)';
      b+='<g class="'+(g?'rd-new':'')+'">'+rect(x,y,bw,bh,f,c,{sw:g?2.2:1.2})+T(x+10,y+20,BOX[k],{fs:W<400?12.5:13.5,w:700})+T(x+10,y+39,SUB[k],{fs:12,fill:M})+T(x+10,y+63,v,{fs:17,w:700,fill:v==='None'?M:I})+(g?T(x+10,y+82,TAG[g],{fs:12.5,w:700,fill:c}):'')+'</g>'});
    const y=50+2*(bh+12)+14;b+=T(4,y,NOTE[i],{fs:13.5,w:600});drA.innerHTML=RD.svg(W,y+8,b,(i?LINES[i-1]:'before the step')+': '+SA[i].map((s,k)=>BOX[k]+' '+s[0]+(s[1]?' ('+TAG[s[1]]+')':'')).join(', '))};
  const A=RD.anim({card:'tl-fig-a',ctl:'tl-ctl-a',n:6,ms:4600,label:'Line of the training loop',list:'tl-sx-a',draw:stepA});

  // section 2: the moves of step 500, 35 bins of 0.002 from -0.035 to 0.035
  const H5=@@JSON step 500@@['histogram of moves x 1000, 35 bins from -35 to 35'];
  fig('tl-f-moves',W=>{const L=8,ph=118,x=v=>L+(v+35)/70*(W-2*L),mx=2600;let b='';
    H5.forEach((h,k)=>{const y0=40+k*(ph+72)+ph,c=k?O:B;b+=T(L,y0-ph-25,k?'an empty memory':'a memory of 500 steps',{fs:13.5,w:700,fill:c});
      h.forEach((n,j)=>{if(n){const hh=Math.max(1.5,n/mx*ph);b+='<rect x="'+r1(x(-35+2*j)+.6)+'" y="'+r1(y0-hh)+'" width="'+r1((W-2*L)/35-1.2)+'" height="'+r1(hh)+'" fill="'+c+'"/>';if(n>1000||(k&&n>100))b+=T(Math.max(x(-34+2*j),L+16),y0-hh-5,num(n),{fs:12.5,a:'middle',w:600})}});
      b+='<line x1="'+L+'" x2="'+(W-L)+'" y1="'+y0+'" y2="'+y0+'" stroke="var(--dim)"/>';[-30,-20,-10,0,10,20,30].forEach(v=>{b+=T(x(v),y0+17,v?(v<0?'−':'+')+'0.0'+Math.abs(v/10):'0',{fs:12,a:'middle',fill:M})})});
    return RD.svg(W,40+2*ph+72+40,b+T(W/2,40+2*ph+72+35,'move of a score',{fs:12.5,a:'middle',fill:M}),'Histogram of the moves of 2,665 scores: with a memory most lie near 0, with an empty one 2,515 lie at -0.03 and 150 at +0.03')});

  // section 6: two threads, two orders of adding
  fig('tl-f-threads',W=>{const P=[['thread 1 comes first',[[1,'0.1','0.1'],[2,'0.2','0.30000000000000004'],[2,'0.3','0.6000000000000001']]],['thread 2 comes first',[[2,'0.2','0.2'],[2,'0.3','0.5'],[1,'0.1','0.6']]]],bw=Math.min(118,W*.32),rx=bw+44,rw=W-rx-2,h=30,g=8;let b='',y=0;
    P.forEach(([t,r])=>{b+=T(2,y+15,t,{fs:13.5,w:700})+T(rx,y+15,'the number in the row',{fs:12.5,fill:M});y+=24;
      r.forEach(([k,v,s],i)=>{const c=k===1?B:O,last=i===2;b+=rect(2,y,bw,h,mix(c,22),c)+T(10,y+20,'thread '+k+':',{fs:12.5})+T(bw-6,y+20,'+ '+v,{fs:13.5,a:'end',w:700})+PTW.arrow(bw+8,y+h/2,rx-5,y+h/2,{c:c,w:2})+rect(rx,y,rw,h,last?mix(I,10):'var(--card)',last?I:'var(--line)',{sw:last?2:1.2})+T(rx+10,y+20,s,{fs:13.5,w:last?700:500});y+=h+g});y+=20});
    return RD.svg(W,y-18,b,'Adding 0.1, 0.2, 0.3 in this order gives 0.6000000000000001; 0.2, 0.3, 0.1 gives 0.6')});

  // section 5: one page and later pages
  const C=@@JSON curve@@;
  fig('tl-f-over',W=>{const H=310,L=30,x=v=>L+6+v/300*(W-L-18),y=v=>26+(4-v)/4*(H-72);let b=[0,1,2,3,4].map(v=>'<line x1="'+L+'" x2="'+(W-6)+'" y1="'+r1(y(v))+'" y2="'+r1(y(v))+'" stroke="var(--line)"/>'+T(L-8,y(v)+4,v,{fs:12,a:'end',fill:M})).join('')+[0,60,120,180,240,300].map(v=>T(x(v),H-29,v,{fs:12,a:v===300?'end':'middle',fill:M})).join('');
    b+=path([[x(60),y(2.5274)],[x(60),y(0)]],M,1.2,1)+path(C.map(q=>[x(q[0]),y(q[1])]),B,2.4)+path(C.map(q=>[x(q[0]),y(q[2])]),O,2.4)+'<circle cx="'+r1(x(60))+'" cy="'+r1(y(2.5274))+'" r="5" fill="'+O+'"/>';
    b+='<g class="hl">'+T(x(66),y(2.5274)-20,'lowest: 2.5274',{fs:12.5,w:600})+T(x(296),y(3.5511)-12,'later pages: 3.5511',{fs:13,a:'end',w:700,fill:O})+T(x(296),y(.5904)+22,'the page it learns: 0.5904',{fs:13,a:'end',w:700,fill:B})+'</g>'+T(2,10,'loss',{fs:12,fill:M})+T(x(150),H-6,'step',{fs:12.5,a:'middle',fill:M});
    return RD.svg(W,H,b,'Loss of the small GPT over 300 steps: on the page it learns it falls to 0.5904; on later pages it is lowest at step 60 with 2.5274 and rises to 3.5511')});

  // section 7: stop and restart with the first file
  const N3=['parameters','optimiser\'s memory','generator\'s state'],SB=[ // the program's boxes [value, look], look g (right), e (empty or fresh), b (wrong); file; arrows; line below
    {p:[['3.5432','g'],['500 steps','g'],['500 batches','g']],f:0,t:'The first program, after 500 steps'},
    {p:[['3.5432','g'],['500 steps','g'],['500 batches','g']],f:1,a:'down',t:'The first program saves'},
    {p:[['0','e'],['empty','e'],['0 batches','e']],f:1,t:'A new program has started'},
    {p:[['3.5432','g'],['empty','e'],['500 batches','g']],f:1,a:'up',t:'The new program loads'},
    {p:[['3.5432','g'],['empty','e'],['501 batches','g']],f:1,t:'Step 500, forward',l:['loss 2.3098','without a stop: 2.3098',1]},
    {p:[['3.5132','b'],['1 step','b'],['501 batches','g']],f:1,t:'Step 500, update',l:['score 3.5132','without a stop: 3.5404',0]},
    {p:[['3.5132','b'],['1 step','b'],['502 batches','g']],f:1,t:'Step 501, forward',l:['loss 2.3272','without a stop: 2.3283',0]}],drB=$('tl-dr-b');
  const stepB=i=>{const s=SB[i],W=Math.min(620,RD.width(drB)),n=W<440,gap=8,bw=(W-4-2*gap)/3,x=k=>2+k*(bw+gap),y1=26,bh=84,y2=y1+bh+66;
    const col={g:G,e:'var(--dim)',b:O};let b=T(2,14,s.t,{fs:14,w:700});
    const box=(k,y,v,look)=>{const nm=PTW.wrap(N3[k],bw-12,n?12:13);return rect(x(k),y,bw,bh,look==='e'?'none':mix(col[look],20),col[look],{d:look==='e',sw:look==='b'?2.2:1.4})+nm.map((q,j)=>T(x(k)+bw/2,y+18+j*15,q,{fs:n?12:13,a:'middle',w:600})).join('')+T(x(k)+bw/2,y+68,v,{fs:n?13:15,a:'middle',w:700,fill:look==='e'?M:I})};
    s.p.forEach((q,k)=>{const before=i&&SB[i-1].p[k];b+='<g class="'+(before&&before[0]!==q[0]?'rd-new':'')+'">'+box(k,y1,q[0],q[1])+'</g>'});
    b+=T(x(1)+bw/2,y2-10,'the file run.pt',{fs:n?13:14,a:'middle',w:700,fill:s.f?I:M});
    N3.forEach((_,k)=>{b+=box(k,y2,!s.f?'':k===0?'3.5432':k===1?(n?'missing':'not saved'):'500 batches',s.f&&k!==1?'g':'e');if(s.a&&k!==1)b+=s.a==='down'?PTW.arrow(x(k)+bw/2+(k?0:bw*.28),y1+bh+4,x(k)+bw/2+(k?0:bw*.28),y2-4,{c:B,w:2.2}):PTW.arrow(x(k)+bw/2+(k?0:bw*.28),y2-4,x(k)+bw/2+(k?0:bw*.28),y1+bh+4,{c:B,w:2.2})});
    const y3=y2+bh+12;if(s.l)b+='<g class="rd-new">'+rect(2,y3,W-4,34,mix(s.l[2]?G:O,20),s.l[2]?G:O)+T(14,y3+22,s.l[0],{fs:n?13:14.5,w:700})+T(W-14,y3+22,s.l[1],{fs:n?12.5:13.5,a:'end'})+'</g>';
    drB.innerHTML=RD.svg(W,y3+38,b,s.t+': '+s.p.map((q,k)=>N3[k]+' '+q[0]).join(', ')+(s.l?'; '+s.l[0]+', '+s.l[1]:''))};
  const Bm=RD.anim({card:'tl-fig-b',ctl:'tl-ctl-b',n:7,ms:4800,label:'Step of stopping and starting again',list:'tl-sx-b',draw:stepB});

  const all=()=>stat.forEach(f=>f());all();RD.onRender(all);RD.onResize(()=>{all();A.redraw();Bm.redraw()});
})();
