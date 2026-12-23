// The two figures of the map: the course as a graph, and the path from a problem to a method. Text helpers come from the course's shared drawings (MLW).
(function(){
  if(!window.MLW||!window.RD)return;const $=id=>document.getElementById(id),T=MLW.text,AR=MLW.arrow,B='var(--c1)',O='var(--c2)',M='var(--mute)';
  const strip=$('mm-strip');if(strip)strip.innerHTML=MLW.strip({lesson:15});const pl=$('mm-place');if(pl)pl.textContent=MLW.place(15);
  const wide=el=>Math.max(280,Math.floor(RD.width(el))),wrap=(s,n)=>{const o=[''];s.split(' ').forEach(w=>{const l=o[o.length-1];if(l&&(l+' '+w).length>n)o.push(w);else o[o.length-1]=l?l+' '+w:w});return o};
  // 1 the graph. NEEDS is mk_lessons.py's list, checked by check_numbers.py; [column (part), row]
  const NEEDS=/*NEEDS*/{"0":[],"1":[0],"2":[1],"3":[2],"4":[3],"5":[4],"6":[2],"7":[1],"8":[7],"9":[8],"10":[9,2],"11":[10],"12":[8],"13":[8],"14":[4,7],"15":[5,6,11]}/*END*/;
  const AT={0:[0,0],1:[0,1],2:[0,2],3:[0,3],4:[0,4],6:[1,3],5:[1,5],7:[2,2],8:[2,3],9:[2,4],10:[2,5],11:[2,6],12:[3,4],13:[3,5],14:[3,6]},
    NM={0:'the idea',1:'lines',2:'honest splits',3:'metrics',4:'losses',5:'trees',6:'no labels',7:'hidden layers',8:'starts, norms',9:'optimisers',10:'brakes',11:'debugging',12:'pictures',13:'sentences',14:'pairs'};
  const graph=()=>{const el=$('mm-grf');if(!el)return;const W=wide(el),g=W<420?8:16,cw=(W-3*g)/4,h=40,rh=62,top=24,X=c=>c*(cw+g),Y=r=>top+r*rh,mid=W/2,yl=Y(7);let s='';
    ['1 Examples','2 Tables','3 Networks','4 Look at'].forEach((t,i)=>{s+='<rect x="'+X(i)+'" y="0" width="'+cw+'" height="'+(Y(6)+h+4)+'" rx="8" fill="var(--c'+(i+1)+')" fill-opacity=".09"/>'+T(X(i)+cw/2,15,W<420?String(i+1):t,{a:'middle',fs:12,w:650})});
    const box=(x,y,w,n)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="7" fill="var(--card)" stroke="var(--c'+(n===15?5:AT[n][0]+1)+')" stroke-width="1.7"/>';
    // edges first, boxes over them: right angles with round corners, in the gaps between the columns and rows, so that no line runs behind a lesson
    const C=c=>X(c)+cw/2,R=c=>X(c)+cw-3,m=r=>Y(r)+h/2,G=c=>X(c)-g/2,bar=Y(7)-11,poly=q=>{let d='M'+q[0].join(' ');for(let i=1;i<q.length;i++){const [x,y]=q[i],[u,v]=q[i-1];if(i===q.length-1){d+='L'+x+' '+(y-5);break}const [a,b]=q[i+1],r=Math.min(6,Math.hypot(x-u,y-v)/2,Math.hypot(a-x,b-y)/2),s1=Math.hypot(x-u,y-v),s2=Math.hypot(a-x,b-y);d+='L'+(x-(x-u)/s1*r)+' '+(y-(y-v)/s1*r)+'Q'+x+' '+y+' '+(x+(a-x)/s2*r)+' '+(y+(b-y)/s2*r)}return d};
    const WAY={'1-7':[[R(0),m(1)],[C(2),m(1)],[C(2),Y(2)]],'2-6':[[R(0),m(2)],[C(1),m(2)],[C(1),Y(3)]],'2-10':[[R(0),m(2)+11],[G(1),m(2)+11],[G(1),Y(4)-11],[X(2)-g-9,Y(4)-11],[X(2)-g-9,Y(5)-11],[X(2)+20,Y(5)-11],[X(2)+20,Y(5)]],'4-5':[[R(0),m(4)],[C(1),m(4)],[C(1),Y(5)]],
      '4-14':[[R(0),m(4)+11],[G(1),m(4)+11],[G(1),Y(6)-11],[C(3)-9,Y(6)-11],[C(3)-9,Y(6)]],'8-12':[[R(2),m(3)-6],[C(3),m(3)-6],[C(3),Y(4)]],'8-13':[[R(2),m(3)+9],[G(3)+3,m(3)+9],[G(3)+3,Y(5)-11],[X(3)+20,Y(5)-11],[X(3)+20,Y(5)]],'7-14':[[R(2),m(2)],[G(3)-3,m(2)],[G(3)-3,Y(6)-17],[C(3)+9,Y(6)-17],[C(3)+9,Y(6)]],
      '5-15':[[C(1),Y(5)+h],[C(1),bar],[mid-26,bar],[mid-26,Y(7)]],'6-15':[[R(1),m(3)],[mid,m(3)],[mid,Y(7)]],'11-15':[[C(2),Y(6)+h],[C(2),bar],[mid+26,bar],[mid+26,Y(7)]]};
    Object.keys(NEEDS).forEach(k=>NEEDS[k].forEach(a=>{const q=WAY[a+'-'+k]||[[C(AT[a][0]),Y(AT[a][1])+h],[C(AT[k][0]),Y(AT[k][1])]],e=q[q.length-1],y1=e[1]-1;
      s+='<path d="'+poly(q)+'" fill="none" stroke="'+M+'" stroke-width="1.4"/><path d="M'+(e[0]-4)+' '+(y1-6)+'L'+e[0]+' '+y1+'L'+(e[0]+4)+' '+(y1-6)+'Z" fill="'+M+'"/>'}));
    Object.keys(AT).forEach(k=>{const [c,r]=AT[k],x=X(c),y=Y(r),n=wrap(NM[k],W<420?10:14);s+=box(x+3,y,cw-6,+k)+T(x+cw/2,y+(n.length>1&&W<420?13:16),k,{a:'middle',fs:13,w:700})+(n.length>1&&W<420?n.map((t,i)=>T(x+cw/2,y+24+i*11,t,{a:'middle',fs:10.5})).join(''):T(x+cw/2,y+32,NM[k],{a:'middle',fs:W<420?11:12.5}))});
    s+=box(mid-60,yl,120,15)+T(mid,yl+16,'15',{a:'middle',fs:13,w:700})+T(mid,yl+32,'this page',{a:'middle',fs:12.5});
    el.innerHTML=MLW.svg(W,yl+h+4,s,'The course as a graph. Part 1: lesson 0 leads to 1, 2, 3 and 4 in a row. Part 2: 5 needs 4, 6 needs 2. Part 3: 7 needs 1; then 8, 9, 10 and 11 in a row, and 10 also needs 2. Part 4: 12 and 13 need 8, 14 needs 4 and 7. Lesson 15 needs 5, 6 and 11.')};
  // 2 the path: questions on the left, starts on the right
  const PATH=[['Are the answers marked?',[['no','Neighbours, k-means, odd ones out','scale first','lesson 6']],'yes'],
    ['What is one answer?',[['','','a number, yes or no, one of many, an order: this sets the ending and the loss of every start below','']],'any'],
    ['What does the data look like?',[['a table','A line, then boosted trees','LightGBM, step size 0.05','lessons 1, 5'],['text','Word counts and a line, then a probe','logistic regression, try alpha for both','lessons 13, 14'],['a stream','Clues from the last stretch, or an LSTM','keep gate started open: base 1','lesson 13']],'pictures'],
    ['How many are marked?',[['up to about ten thousand','A trained network','prepare the pictures, test it, train last','lesson 12'],['more than that','A trained network, then your own','AdamW, search around 0.001','lessons 9, 11, 12']],'']];
  const path=()=>{const el=$('mm-dtf');if(!el)return;const W=wide(el),qw=Math.round(W*.3),ex=Math.round(W*.42),ew=W-ex-2,cq=Math.max(9,Math.floor((qw-10)/7.1)),ce=Math.floor((ew-14)/6.7),L=15.5;let y=4,s='';
    PATH.forEach((q,i)=>{const ends=q[1].map(e=>{const t=e[1]?wrap(e[1],ce).map(v=>[v,1]):[];wrap(e[2],ce).forEach(v=>t.push([v,0]));if(e[3])t.push([e[3],2]);return {lab:e[0],t,h:t.length*L+13,note:!e[1]}}),hs=ends.reduce((a,e)=>a+e.h+(e.lab?17:0)+8,-8),ql=wrap(q[0],cq),qh=ql.length*L+16,y0=y;
      s+='<rect x="1" y="'+y0+'" width="'+(qw-1)+'" height="'+qh+'" rx="8" fill="var(--card)" stroke="'+B+'" stroke-width="1.8"/>'+ql.map((v,j)=>T(qw/2,y0+20+j*L,v,{a:'middle',fs:13,w:650})).join('');
      let ye=y0;ends.forEach((e,j)=>{if(e.lab){s+=T(ex+2,ye+12,e.lab,{fs:12.5,w:650});ye+=17}
        const cy=ye+e.h/2,c=e.note?M:O;if(!e.note)s+='<rect x="'+ex+'" y="'+ye+'" width="'+ew+'" height="'+e.h+'" rx="8" fill="var(--soft)" stroke="'+c+'" stroke-width="1.6"/>';s+=e.t.map((v,k)=>T(ex+(e.note?2:8),ye+18+k*L,v[0],{fs:v[1]===1?13:12.5,w:v[1]===1?650:undefined,fill:v[1]===2?M:undefined})).join('');
        const gx=qw+(ex-qw)*.5,yq=y0+qh/2;if(!e.note)s+=(Math.abs(cy-yq)<3?'<path d="M'+qw+' '+cy+'L'+(ex-6)+' '+cy+'"':'<path d="M'+qw+' '+yq+'L'+gx+' '+yq+'L'+gx+' '+cy+'L'+(ex-6)+' '+cy+'"')+' fill="none" stroke="'+O+'" stroke-width="1.6"/><path d="M'+(ex-7)+' '+(cy-4)+'L'+(ex-1)+' '+cy+'L'+(ex-7)+' '+(cy+4)+'Z" fill="'+O+'"/>';
        ye+=e.h+8});
      y=y0+Math.max(qh+(q[2]?34:0),hs)+16;
      if(i<PATH.length-1)s+=AR(qw/2,y0+qh+2,qw/2,y-3,B,1.8)+wrap(q[2],Math.floor((qw/2+(ex-qw)*.5-16)/7)).map((v,j)=>T(qw/2+9,y0+qh+18+j*14,v,{fs:12.5,w:650})).join('')});
    el.innerHTML=MLW.svg(W,y,s,'Decision path. No marked answers: neighbours, k-means, odd ones out, lesson 6. Marked: the kind of answer sets the ending and the loss. A table: a line, then boosted trees, lessons 1 and 5. Text: word counts and a line, then a probe, lessons 13 and 14. A stream: clues from the last stretch, or an LSTM, lesson 13. Pictures with up to about ten thousand marked: a trained network, on prepared pictures, tested first and trained last, lesson 12; with more than that: a trained network, then your own, lessons 9, 11 and 12.')};
  const draw=()=>{graph();path()};RD.onRender(draw);draw();let w0=innerWidth,tm=0;addEventListener('resize',()=>{clearTimeout(tm);tm=setTimeout(()=>{if(innerWidth!==w0){w0=innerWidth;draw()}},150)});
})();
