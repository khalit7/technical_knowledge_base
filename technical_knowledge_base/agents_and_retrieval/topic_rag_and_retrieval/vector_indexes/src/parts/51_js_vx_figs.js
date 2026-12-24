// ---- the lesson's figures (Reading tab): the 40-point picture from window.VXP (src/picture), the charts of the large set from window.VXD (src/large) ----
(function(){
const $=id=>document.getElementById(id);if(!$('vx-ivf')||!window.VXP)return;
const P=VXP,X=P.points,G=P.graph,IV=P.ivf,ex=new Set(P.exact),dq=p=>P.dq[p-1].toFixed(1),draws=[],draw=f=>{draws.push(f)};
const HUE=['#4e79a7','#59a14f','#b07aa1','#f28e2b','#76b7b2'];
// ---- the sheet: points as numbered circles. o: {st:{p:class}, ring:{p:colour}, links:[[a,b,class]], cells, q, extra(X,Y,s), hide:Set}
function sheet(el,o,label){const W=RD.width(el),pad=12,s=(W-2*pad)/100,H=Math.round(74*s+2*pad),x=v=>pad+v*s,y=v=>pad+v*s,r=Math.max(8.4,Math.min(12,s*2.55)),fs=Math.max(11,r*1.02);let b='';
  if(o.cells)b+=o.cells(x,y,W,H);
  (o.links||[]).forEach(l=>{const A=X[l[0]-1],B=X[l[1]-1],c=l[2]||'';b+='<line x1="'+x(A[0])+'" y1="'+y(A[1])+'" x2="'+x(B[0])+'" y2="'+y(B[1])+'" stroke="'+(c==='hot'?'var(--c4)':c==='keep'?'var(--good)':c==='no'?'var(--bad)':c==='far'?'var(--c1)':'var(--mute)')+'" stroke-width="'+(c?2.6:1)+'" opacity="'+(c?1:.42)+'"'+(c==='no'?' stroke-dasharray="5 4"':'')+(c&&l[3]?' class="rd-new"':'')+'/>';
    if(l[4]){const X1=x(A[0]),Y1=y(A[1]),X2=x(B[0]),Y2=y(B[1]),L=Math.hypot(X2-X1,Y2-Y1),u=(X2-X1)/L,v=(Y2-Y1)/L,q=r+1.5,e=7.5,h=3.6,tx=X2-u*q,ty=Y2-v*q;b+='<path d="M'+tx.toFixed(1)+' '+ty.toFixed(1)+'L'+(tx-u*e-v*h).toFixed(1)+' '+(ty-v*e+u*h).toFixed(1)+'L'+(tx-u*e+v*h).toFixed(1)+' '+(ty-v*e-u*h).toFixed(1)+'Z" fill="var(--mute)"/>'}});
  if(o.under)b+=o.under(x,y,s,r);
  X.forEach((p,i)=>{const n=i+1;if(o.hide&&o.hide.has(n))return;const c=(o.st||{})[n],F=c==='open'?'var(--c1)':c==='seen'?'color-mix(in srgb,var(--c1) 26%,var(--card))':c==='list'?'color-mix(in srgb,var(--c1) 55%,var(--card))':c==='new'?'var(--c5)':c==='off'?'var(--soft)':c&&c[0]==='#'?'color-mix(in srgb,'+c+' 34%,var(--card))':'var(--card)',
      T=c==='open'?'var(--card)':c==='off'?'var(--mute)':'var(--ink)',S=c==='off'?'var(--line)':c==='new'?'var(--c5)':'var(--mute)';
    b+='<g'+(c==='off'?' opacity=".75"':'')+'><circle cx="'+x(p[0])+'" cy="'+y(p[1])+'" r="'+r+'" fill="'+F+'" stroke="'+S+'" stroke-width="1.2"/>'+((o.ring||{})[n]?'<circle class="rd-new" cx="'+x(p[0])+'" cy="'+y(p[1])+'" r="'+(r+3.4)+'" fill="none" stroke="'+o.ring[n][0]+'" stroke-width="3"'+(o.ring[n][1]?' stroke-dasharray="4 3"':'')+'/>':'')+'<text class="vx-n" x="'+x(p[0])+'" y="'+(y(p[1])+fs*.36)+'" text-anchor="middle" font-size="'+fs+'" fill="'+T+'">'+n+'</text></g>'});
  if(o.q!==0){const qx=x(P.q[0]),qy=y(P.q[1]),R=r*1.25;let d='';for(let k=0;k<10;k++){const a=-Math.PI/2+k*Math.PI/5,t=k%2?R*.45:R;d+=(k?'L':'M')+(qx+t*Math.cos(a)).toFixed(1)+' '+(qy+t*Math.sin(a)).toFixed(1)}b+='<path d="'+d+'Z" fill="var(--c4)" stroke="var(--card)" stroke-width="1.5"/>'}
  if(o.over)b+=o.over(x,y,s,r);
  el.innerHTML=RD.svg(W,H,b,label)}
const ring=(a,miss)=>{const o={};a.forEach(p=>o[p]=['var(--good)']);(miss||[]).forEach(p=>o[p]=['var(--bad)',1]);return o};
const edges=(L,f)=>{const seen=new Set(),o=[];for(const a in L)L[a].forEach(b=>{const k=Math.min(a,b)+'-'+Math.max(a,b);if(!seen.has(k)){seen.add(k);o.push([+a,b,'',0,!(L[b]||[]).includes(+a)])}});return f?o.filter(f):o};
// ---- cells: each centre's region, by cutting the sheet with the half-way line to every other centre
function region(C,c){let P0=[[-4,-4],[104,-4],[104,78],[-4,78]];C.forEach((o,j)=>{if(j===c||!P0.length)return;const mx=(C[c][0]+o[0])/2,my=(C[c][1]+o[1])/2,nx=o[0]-C[c][0],ny=o[1]-C[c][1],f=p=>(p[0]-mx)*nx+(p[1]-my)*ny,N=[];
  P0.forEach((a,i)=>{const b=P0[(i+1)%P0.length],u=f(a),v=f(b);if(u<=0)N.push(a);if(u*v<0){const t=u/(u-v);N.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])])}});P0=N});return P0}
const cells=(C,lit,strong)=>(x,y,W,H)=>C.map((c,i)=>{const p=region(C,i);return '<path d="M'+p.map(a=>x(Math.max(-3,Math.min(103,a[0]))).toFixed(1)+' '+y(Math.max(-3,Math.min(77,a[1]))).toFixed(1)).join('L')+'Z" fill="'+HUE[i]+'" fill-opacity="'+(lit&&!lit.includes(i)?.05:strong?.24:.14)+'" stroke="var(--mute)" stroke-width="1.4"/>'}).join('');
const centres=(C,lab,lines)=>(x,y,s,r)=>C.map((c,i)=>{const a=x(c[0]),b=y(c[1]),q=r*.8;return (lines&&lines.includes(i)?'<line x1="'+x(P.q[0])+'" y1="'+y(P.q[1])+'" x2="'+a+'" y2="'+b+'" stroke="var(--c4)" stroke-width="1.6" stroke-dasharray="5 4"/>':'')+'<path d="M'+(a-q)+' '+(b-q)+'L'+(a+q)+' '+(b+q)+'M'+(a-q)+' '+(b+q)+'L'+(a+q)+' '+(b-q)+'" stroke="var(--card)" stroke-width="7"/><path class="rd-new" d="M'+(a-q)+' '+(b-q)+'L'+(a+q)+' '+(b+q)+'M'+(a-q)+' '+(b+q)+'L'+(a+q)+' '+(b-q)+'" stroke="'+HUE[i]+'" stroke-width="4"/>'}).join('');
// the names of the centres go on top of the points, each on the side where there is room (by cell name)
const SIDE={A:[0,-12,'middle'],B:[-13,5,'end'],C:[13,4,'start'],D:[0,-13,'middle'],E:[0,25,'middle']};
const names=(C,lab)=>(x,y)=>C.map((c,i)=>{const o=SIDE[cname[i]];return '<g class="hl">'+RD.t(x(c[0])+o[0],y(c[1])+o[1],lab[i],{w:700,fs:12.5,a:o[2]})+'</g>'}).join('');
const NM=['A','B','C','D','E'],order=[3,1,0,4,2];                                    // cells are named by nearness to the question
const cname={};IV.near.forEach((c,i)=>cname[c]=NM[i]);
(function(){const say=['Forty stored points and a question (the star). Its three nearest points, 17, 12 and 24, have a green ring.',
  'Five of the points lend their places as first centres (the crosses). Every point takes the colour of its nearest cross.',
  'The crosses have moved to the middle of their points, and the points have chosen again, until nothing changed.',
  'Stored: five centres, and five lists. A: 4, 12, 17, 18, 37. B: ten points. C: six. D: ten. E: nine.',
  'Question to centres: A 17.4, B 29.7, C 32.8, D 65.4, E 71.3. Five comparisons.',
  'Cell A is opened: five more comparisons. Best three: 17, 12, 37.',
  'Two of the right three. 24 lies just over the border, in cell B, and was never compared.',
  'Cell B is opened too: ten more comparisons, twenty in all. Best three: 17, 12, 24.'];
 const inA=IV.near[0],inB=IV.near[1],mem=c=>IV.home.map((h,i)=>h===c?i+1:0).filter(Boolean),all0={},all1={};IV.home0.forEach((c,i)=>all0[i+1]=HUE[c]);IV.home.forEach((c,i)=>all1[i+1]=HUE[c]);
 const only=cs=>{const o={};IV.home.forEach((h,i)=>o[i+1]=cs.includes(h)?HUE[h]:'off');return o},lab=IV.centres.map((c,i)=>cname[i]),labd=IV.centres.map((c,i)=>cname[i]+' '+IV.dc[i].toFixed(1));
 RD.anim({card:'vx-ivc',ctl:'vx-ivk',n:8,ms:5200,list:'sx-vxiv',label:'Building and searching the cells',draw:i=>{const C=IV.centres;
  const o=i===0?{ring:ring(P.exact)}:i===1?{st:all0,cells:cells(IV.start),under:centres(IV.start)}:i===2?{st:all1,cells:cells(C),under:centres(C)}:i===3?{st:all1,cells:cells(C),under:centres(C,0),over:names(C,lab)}:i===4?{st:all1,cells:cells(C),under:centres(C,0,[0,1,2,3,4]),over:names(C,labd)}:
   i===5?{st:only([inA]),cells:cells(C,[inA],1),under:centres(C,0),over:names(C,lab),ring:ring(IV.found['1'])}:i===6?{st:only([inA]),cells:cells(C,[inA],1),under:centres(C,0),over:names(C,lab),ring:Object.assign(ring([17,12]),ring([],[24]))}:{st:only([inA,inB]),cells:cells(C,[inA,inB],1),under:centres(C,0),over:names(C,lab),ring:ring(IV.found['2'])};
  if(i>0&&i<4)o.q=0;sheet($('vx-ivf'),o,'Forty points in five cells');$('vx-ivs').textContent=say[i]}})})();
// ---- the walk and the list search on the graph
function run(o){const T=o.t,S=T.steps,n=S.length+2+(o.end?1:0),E=edges(G.links);
 RD.anim({card:o.card,ctl:o.ctl,n,ms:o.ms,list:o.list,label:o.label,draw:i=>{const k=Math.min(i-1,S.length),st={},hot=[];let list=[];
  if(i===0){sheet($(o.fig),{links:E,ring:ring(o.want)},'The graph of forty points');o.say(i,null);return}
  st[1]='list';list=[[1,50.0]];const op=[];for(let j=0;j<k-(0);j++){const s=S[j];op.push(s.open);s.new.forEach(v=>{st[v[0]]='seen'});list=s.list}
  Object.keys(st).forEach(p=>{if(st[p]!=='seen')st[p]='seen'});list.forEach(v=>st[v[0]]='list');op.forEach(p=>st[p]='open');
  if(k>0&&i<=S.length+1){const s=S[k-1];if(i<=S.length)0;s.new.forEach(v=>hot.push([s.open,v[0],'hot',1]))}
  const end=i>=S.length+1&&i===n-1&&o.end;
  for(let j=1;j<op.length;j++){}
  sheet($(o.fig),{links:E.concat(end?o.path||[]:hot),st,ring:end?ring(T.found.filter(p=>o.want.includes(p)),o.want.filter(p=>!T.found.includes(p))):{}},'A search on the graph');o.say(i,{list,op,s:k>0?S[k-1]:null,end,meas:1+S.slice(0,k).reduce((a,s)=>a+s.new.length,0)})}})}
const row=(p,d,op,cls)=>'<tr class="'+(cls||'')+'"><td style="width:42%">point '+p+'</td><td style="width:28%">'+d.toFixed(1)+'</td><td>'+(op?'opened':'not yet')+'</td></tr>';
run({t:G.walk,card:'vx-wkc',ctl:'vx-wkk',fig:'vx-wkf',list:'sx-vxwk',ms:4600,label:'A greedy walk',want:[17],end:1,path:[[1,9,'far'],[9,24,'far'],[24,12,'far']],say:(i,z)=>{$('vx-wks').innerHTML=!z?'The nearest point is 17 (green ring). The search does not know that. It starts at point 1.':z.end?'The walk went 1, 9, 24, 12 and stopped. Compared: 16 points of 40. The nearest, 17, was not among them.':z.s?'Open <b>'+z.s.open+'</b> ('+dq(z.s.open)+'). '+(z.s.new.length?'New: '+z.s.new.map(v=>v[0]+' at '+v[1].toFixed(1)).join(', ')+'.':'')+(z.list[0][0]!==z.s.open?' Nearest: <b>'+z.list[0][0]+'</b>.':' None is nearer than '+dq(z.s.open)+'.'):'Compare the question with point 1: <b>50.0</b>.'}});
run({t:G.list,card:'vx-lsc',ctl:'vx-lsk',fig:'vx-lsf',list:'sx-vxls',ms:5200,label:'The search with a list of three',want:P.exact,end:1,say:(i,z)=>{$('vx-lss').innerHTML='<div>'+(!z?'<b>The list</b> holds at most 3 points. It is empty.':z.end?'<b>The list</b>, all opened: this is the answer. Compared: 19 points of 40.':z.s?'<b>Opened '+z.s.open+'.</b> New: '+z.s.new.map(v=>v[0]+' ('+v[1].toFixed(1)+')').join(', '):'<b>The list</b> starts with point 1.')+'</div><table>'+[0,1,2].map(j=>z&&z.list[j]?row(z.list[j][0],z.list[j][1],z.op.includes(z.list[j][0]),z.end?'ok':z.s&&z.s.new.some(v=>v[0]===z.list[j][0])?'nw':''):'<tr><td colspan="3" class="mute">empty</td></tr>').join('')+'</table>'}});
// ---- one insert: point 24
(function(){const I=P.insert,E=edges(I.before),hide=new Set(X.map((_,i)=>i+1).filter(p=>p>24)),lines=[[],I.candidates.map(c=>c.p),[9],[9,11],[9,11,21,5],[9,11,21,5,12],I.candidates.map(c=>c.p),[9,12]];
 const say=['Twenty-three points are in. Point 24 (gold) is new.','The search returns eight near points: 9 (9.1), 11 (21.0), 21 (26.9), 5 (27.5), 12 (27.5), 17 (27.6), 4 (31.4), 13 (32.0).','9 is the nearest: link.','11: to 24 it is 21.0, to 9 only 12.2. Skip.','21: 19.1 from 9. 5: 18.4 from 9. Both nearer to 9 than to 24. Skip.','12: 27.5 from 24, but 35.9 from 9. Link.','17, 4 and 13 are nearer to 12 (13.0, 6.4, 17.7) than to 24. Skip.','Two links: 9, and 12 in another part of the sheet. Both also link back.'];
 RD.anim({card:'vx-inc',ctl:'vx-ink',n:8,ms:5000,list:'sx-vxin',label:'Adding point 24',draw:i=>{const st={24:'new'},L=lines[i];X.forEach((_,j)=>{if(j+1<24)st[j+1]=i&&I.candidates.some(c=>c.p===j+1)?'seen':undefined});
  const h=L.map(p=>[24,p,I.keep.includes(p)?'keep':i===1?'':'no',1]);if(i===1)h.forEach(e=>e[2]='hot');sheet($('vx-inf'),{links:E.concat(h),st,hide,q:0},'Point 24 chooses its links');$('vx-ins').textContent=say[i]}})})();
// ---- the same points with and without the rule
(function(){let m='rule';const cut=new Set(P.closest.cut_off),go=()=>{const st={},L=m==='rule'?G.links:P.closest.links;if(m!=='rule')cut.forEach(p=>st[p]='off');X.forEach((_,i)=>{if(!st[i+1])st[i+1]='seen'});
  sheet($('vx-rcf'),{links:edges(L),st,ring:ring(m==='rule'?P.exact:[],m==='rule'?[]:P.exact)},'Which points a walk from point 1 can reach');
  $('vx-rcs').innerHTML=m==='rule'?'<b>With the rule:</b> from point 1, all 40 points can be reached.':'<b>Three nearest instead:</b> 26 can be reached from point 1. The 14 grey ones cannot, and all three right answers are among them.'};RD.seg($('vx-rcg'),v=>{m=v;go()});draw(go)})();
// ---- the layers: three sheets above each other. Every dot is a member of its layer; blue dots and purple lines are the walk, which grows step by step
(function(){const Lq=P.layers.floors,hop=[];Lq.forEach(F=>F.opened.forEach(p=>hop.push([p,F.floor])));                       // [32: layer 2 -> layer 1] is one hop
 const upto=[0,2,3,5,6],say=['Every dot stands on that layer. Layer 2: points 1, 5, 21, 29 and 32. All of them stand on layer 1 too, and on the bottom layer.','Enter at 1 on layer 2. Compare with 5 (38.6), 29 (39.6) and 32 (32.2). Go to 32.','32 is the end of the walk on layer 2. Down to 32 on layer 1.','On layer 1: from 32 to 24 (16.3), then to 17 (11.3). Stop.','Down to 17 on the bottom layer. The search with a list of three finds 17, 12 and 24.'];
 RD.anim({card:'vx-lyc',ctl:'vx-lyk',n:5,ms:5200,list:'sx-vxly',label:'A search through the layers',draw:i=>{const el=$('vx-lyf'),W=RD.width(el),s=Math.min(5.4,(W-24)/132),wide=s>3.6,fh=74*s*.42,gap=Math.max(40,fh*.36),H=Math.round(3*fh+2*gap+34),X0=12,path=hop.slice(0,upto[i]);let b='';
 const pt=(p,f)=>{const top=18+(2-f)*(fh+gap);return [X0+p[0]*s+(74-p[1])*s*.42,top+p[1]*s*.42]};
 Lq.forEach(F=>{const f=F.floor,c=[[0,0],[100,0],[100,74],[0,74]].map(p=>pt(p,f));b+='<path d="M'+c.map(a=>a.map(v=>v.toFixed(1)).join(' ')).join('L')+'Z" fill="var(--soft)" stroke="var(--line)"/>'+RD.t(X0+132*s,pt([0,0],f)[1]-5,['bottom layer: all 40 points','layer 1: 15 points','layer 2: 5 points'][f],{a:'end',fs:12.5,w:600,fill:'var(--mute)'});
  edges(F.links).forEach(e=>{const A=pt(X[e[0]-1],f),B=pt(X[e[1]-1],f);b+='<line x1="'+A[0]+'" y1="'+A[1]+'" x2="'+B[0]+'" y2="'+B[1]+'" stroke="var(--mute)" opacity=".35"/>'})});
 for(let k=1;k<path.length;k++){const A=pt(X[path[k-1][0]-1],path[k-1][1]),B=pt(X[path[k][0]-1],path[k][1]),down=path[k-1][1]!==path[k][1];b+='<line x1="'+A[0]+'" y1="'+A[1]+'" x2="'+B[0]+'" y2="'+B[1]+'" stroke="var(--c4)" stroke-width="3"'+(down?' stroke-dasharray="5 4"':'')+'/>'}
 Lq.forEach(F=>{const f=F.floor,on=new Set(path.filter(h=>h[1]===f).map(h=>h[0]));F.points.forEach(p=>{const a=pt(X[p-1],f),good=!f&&i===4&&P.exact.includes(p),v=on.has(p),big=v||good||f===2||(f===1&&wide);
  b+='<circle cx="'+a[0]+'" cy="'+a[1]+'" r="'+(big?9:3.6)+'" fill="'+(good?'color-mix(in srgb,var(--good) 30%,var(--card))':v?'var(--c1)':big?'var(--card)':'var(--mute)')+'" stroke="'+(good?'var(--good)':v?'var(--card)':'var(--mute)')+'" stroke-width="1.5"/>'+(big?RD.t(a[0],a[1]+4,p,{a:'middle',fs:11,w:700,fill:v&&!good?'var(--card)':'var(--ink)'}):'')})});
 const q=pt(P.q,0);b+='<circle cx="'+q[0]+'" cy="'+q[1]+'" r="5" fill="var(--c4)"/>';el.innerHTML=RD.svg(W,H,b,'Three layers of the same points; the search enters at the top');$('vx-lys').textContent=say[i]}})})();
// ---- charts of the large set
const D=window.VXD;if(D){
 const col={exact:'var(--mute)',ivf:'var(--c5)',graph:'var(--c1)',flat:'var(--c2)',closest:'var(--bad)'};
 // o: {x:[lo,hi,ticks], y:[...], xlog, ylog, xf, yf, xl, yl, series:[{c,pts,lab:[i,text,anchor,dx,dy],dash}]}
 const chart=(id,o)=>draw(()=>{const el=$(id);if(!el)return;const W=RD.width(el),H=Math.round(Math.min(370,Math.max(290,W*.62))),l=o.l||48,r=16,t=26,b=46,tx=v=>o.xlog?Math.log10(v):v,ty=v=>o.ylog?Math.log10(v):v,x=v=>l+(W-l-r)*(tx(v)-tx(o.x[0]))/(tx(o.x[1])-tx(o.x[0])),y=v=>t+(H-t-b)*(1-(ty(v)-ty(o.y[0]))/(ty(o.y[1])-ty(o.y[0])));let s='';
  (W<430&&o.x[3]||o.x[2]).filter(v=>v>=o.x[0]&&v<=o.x[1]).forEach(v=>{s+='<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+t+'" y2="'+(H-b)+'" stroke="var(--line)"/>'+RD.t(x(v),H-b+18,o.xf?o.xf(v):v,{a:'middle',fill:'var(--mute)'})});
  o.y[2].filter(v=>v>=o.y[0]&&v<=o.y[1]).forEach(v=>{s+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)"/>'+RD.t(l-7,y(v)+4,o.yf?o.yf(v):v,{a:'end',fill:'var(--mute)'})});
  s+=RD.t((l+W-r)/2,H-7,o.xl,{a:'middle',fill:'var(--mute)'})+RD.t(4,13,o.yl,{fill:'var(--mute)'});
  o.series.forEach(S=>{const c=col[S.c]||S.c,p=S.pts.filter(a=>a[0]>=o.x[0]*.999&&a[0]<=o.x[1]*1.001&&a[1]>=o.y[0]*.999&&a[1]<=o.y[1]*1.001);if(p.length>1)s+='<path d="M'+p.map(a=>x(a[0]).toFixed(1)+' '+y(a[1]).toFixed(1)).join('L')+'" fill="none" stroke="'+c+'" stroke-width="2.6"'+(S.dash?' stroke-dasharray="6 5"':'')+'/>';p.forEach(a=>{s+='<circle cx="'+x(a[0])+'" cy="'+y(a[1])+'" r="'+(S.dash?3.2:4.4)+'" fill="'+c+'"><title>'+(a[2]||'')+'</title></circle>'});
   (S.labs||[]).forEach(L=>{const a=S.pts[L[0]];s+=RD.t(x(a[0])+L[3],y(a[1])+L[4],L[1],{a:L[2],fs:12.5,w:600})})});
  el.innerHTML='<div class="hl">'+RD.svg(W,H,s,o.label||'')+'</div>'});
 window.VXCH=chart;(window.VXCHQ||[]).forEach(a=>chart(...a));D.charts.forEach(a=>chart(a[0],Object.assign({},a[1],{xf:({n:v=>v>=1e6?v/1e6+' M':v>=1e3?v/1e3+' k':v,ms:v=>v<1?String(v):v.toLocaleString('en-US')})[a[1].xf],yf:({n:v=>v>=1e6?v/1e6+' M':v>=1e3?v/1e3+' k':v,ms:v=>String(v)})[a[1].yf]})))}
RD.onRender(()=>draws.forEach(f=>f()));RD.onResize(()=>draws.forEach(f=>f()));draws.forEach(f=>f());
})();
