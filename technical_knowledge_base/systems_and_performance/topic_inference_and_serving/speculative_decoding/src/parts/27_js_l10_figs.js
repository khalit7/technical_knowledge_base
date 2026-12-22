// ---- Lesson 10's figures (Reading tab): the puzzle, the verification pass, the rounds of a real answer (animation), accept or
// resample by hand and at a real place, tokens per pass and time per token against k, the drafters served, the EAGLE-3 head,
// the crossover. Measured numbers come from window.L10 (22_js_l10_data.js, written by src/code/sd_numbers.py from src/runs/).
(function(){
const $=id=>document.getElementById(id),T=RD.t,esc=RD.esc,D=window.L10||{};
const F=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
function on(id,f){const el=$(id);if(!el)return;const go=()=>{try{f(el)}catch(e){console.error(e)}};RD.onRender(go);RD.onResize(go);go()}
const box=(x,y,w,h,fill,stroke,rx,extra)=>'<rect x="'+(+x).toFixed(1)+'" y="'+(+y).toFixed(1)+'" width="'+Math.max(0,+w).toFixed(1)+'" height="'+Math.max(0,+h).toFixed(1)+'" rx="'+(rx==null?4:rx)+'" fill="'+fill+'" stroke="'+(stroke||'none')+'"'+(extra||'')+'/>';
const line=(x1,y1,x2,y2,c,w,dash)=>'<line x1="'+(+x1).toFixed(1)+'" y1="'+(+y1).toFixed(1)+'" x2="'+(+x2).toFixed(1)+'" y2="'+(+y2).toFixed(1)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(w||1.2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const dot=(x,y,r,c)=>'<circle cx="'+(+x).toFixed(1)+'" cy="'+(+y).toFixed(1)+'" r="'+r+'" fill="'+c+'"/>';
const path=(pts,c,w,dash)=>'<path d="'+pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('')+'" fill="none" stroke="'+c+'" stroke-width="'+(w||2)+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>';
const put=(el,W,h,b,lab)=>{el.innerHTML=RD.svg(W,Math.ceil(h),b,lab)};
const C={ng:'var(--c3)',ea:'var(--c1)',dr:'var(--c2)',sch:'var(--c4)',plain:'var(--mute)'},N={ng:'n-gram lookup',ea:'EAGLE-3 head',dr:'0.5B draft model',sch:'EAGLE-3, off from 64 users'};
function legend(items,x,y,W){let b='',lx=x,ly=y;items.forEach(it=>{const w=it.l.length*6.4+28;if(lx+w>W&&lx>x){lx=x;ly+=17}
  b+=(it.line?line(lx,ly-4,lx+14,ly-4,it.c,2,it.dash):box(lx,ly-10,12,10,it.f||it.c,it.o||'none',2))+T(lx+19,ly,esc(it.l),{fs:11.5,fill:'var(--mute)'});lx+=w});return {b,y:ly+8}}
// axes with log or linear scales; returns helpers
function axes(W,o){const l=o.l||44,pad=10,top=o.top||24,H=o.h||180,lg=(v,a,b)=>Math.log(v/a)/Math.log(b/a),li=(v,a,b)=>(v-a)/(b-a);
  const sx=v=>l+(W-l-pad)*(o.xlog?lg:li)(v,o.x[0],o.x[1]),sy=v=>top+H-H*(o.ylog?lg:li)(v,o.y[0],o.y[1]);let b=T(4,12,o.title,{fs:12,w:700});
  o.yt.forEach(v=>{b+=line(l,sy(v),W-pad,sy(v),'var(--line)',1,'2 3')+T(l-5,sy(v)+4,o.yf?o.yf(v):F(v),{fs:11,a:'end',fill:'var(--mute)'})});
  o.xt.forEach(v=>{b+=T(sx(v),top+H+15,F(v),{fs:11,a:'middle',fill:'var(--mute)'})});b+=T(W-pad,top+H+30,o.xl,{fs:11,a:'end',fill:'var(--mute)'});
  return {sx,sy,b,bot:top+H+30}}

// speed ratios as bars around 1
function ratioBars(el,groups,lab){const W=RD.width(el),nar=W<440,l=nar?96:126,rr=nar?92:104,rh=17,g=5;let y=6,b='';
  const mx=Math.max(1.2,...groups.flatMap(x=>x.rows.map(r=>r.v)))*1.02,sx=v=>(W-l-rr)*v/mx;const y0=y;
  groups.forEach(gr=>{b+=T(4,y+12,esc(gr.t),{fs:12,w:700});y+=20;gr.rows.forEach(r=>{b+=T(l-6,y+rh/2+4,esc(nar&&r.s||N[r.k]),{fs:11.5,a:'end'})+box(l,y,sx(r.v),rh,C[r.k],'none',3,r.v<1?' opacity="0.55"':'')+T(l+Math.max(sx(r.v),sx(1))+6,y+rh/2+4,F(r.v,2)+'×'+(r.n?' ('+r.n+')':''),{fs:11.5,w:600});y+=rh+g});y+=8});
  b+=line(l+sx(1),y0+16,l+sx(1),y-6,'var(--ink)',1.4,'4 3')+T(l+sx(1),y+6,'1.00 = no guesses',{fs:11,a:'middle',fill:'var(--mute)'});put(el,W,y+12,b,lab)}
const S={ng:'n-gram',ea:'EAGLE-3',dr:'0.5B draft'};
on('l10-puz',el=>{if(D.puz)ratioBars(el,D.puz.map(g=>({t:g.t,rows:g.rows.map(r=>Object.assign({s:S[r.k]},r))})),'Speed against no guesses')});
on('l10-served',el=>{if(D.served1)ratioBars(el,D.served1.map(g=>({t:g.t,rows:g.rows.map(r=>Object.assign({s:S[r.k]},r))})),'One user: speed against no guesses by drafter')});

// ---- section 1
on('l10-pass',el=>{const P=D.pass;if(!P)return;const W=RD.width(el),t1=P.pts[0][1];
  const A=axes(W,{title:'Milliseconds a pass, by new tokens in it',xlog:1,ylog:1,x:[1,560],y:[5,560],h:210,yt:[5,10,20,50,100,200,500],xt:W<440?[1,5,17,65,513]:[1,2,5,9,17,33,65,129,257,513],xl:'new tokens in the pass'});let b=A.b;
  const sep=[[1,t1],[560/t1,560]];b+=path(sep.map(p=>[A.sx(p[0]),A.sy(p[1])]),'var(--mute)',2);
  b+=path([[1,P.floor],[560,P.floor]].map(p=>[A.sx(p[0]),A.sy(p[1])]),'var(--ink)',1.3,'5 4');
  b+=path([[5/P.per,5],[560,560*P.per]].map(p=>[A.sx(p[0]),A.sy(p[1])]),'var(--c2)',1.3,'5 4');
  b+=path(P.pts.map(p=>[A.sx(p[0]),A.sy(p[1])]),'var(--acc)',2.4);P.pts.forEach(p=>{b+=dot(A.sx(p[0]),A.sy(p[1]),3.4,'var(--acc)')});
  const p5=P.pts.find(p=>p[0]===5);b+=T(A.sx(5),A.sy(p5[1])-10,'5 tokens: '+F(p5[1],1)+' ms',{fs:11.5,a:'middle',w:600});
  const lg=legend([{c:'var(--acc)',l:'one pass, measured',line:1},{c:'var(--mute)',l:'n passes of one token',line:1},{c:'var(--ink)',l:'the read, '+F(P.floor,1)+' ms',line:1,dash:'5 4'},{c:'var(--c2)',l:'the arithmetic',line:1,dash:'5 4'}],6,A.bot+18,W);
  put(el,W,lg.y,b+lg.b,'Time of one pass against the number of tokens in it')});

// ---- section 2: the rounds, as HTML token strips (they wrap on a phone); two steps a round
(function(){const el=$('l10-round'),cap=$('l10-rcap');if(!el||!D.rounds)return;let m='chat';const NR=6;
  const sp=(t,c)=>'<span class="'+c+'">'+esc(t||'·')+'</span>';
  function draw(i){const R=D.rounds[m],r=Math.floor(i/2),chk=i%2===1,x=R[r];let done='';
    for(let j=0;j<r;j++)done+=R[j].g.slice(0,R[j].k).map(t=>sp(t,'k')).join('')+sp(R[j].o,'o');
    const g=x.g.map((t,j)=>sp(t,chk?(j<x.k?'k':j===x.k?'x':'z'):''));
    const t=x.t.map((s,j)=>chk?sp(s,j<x.k?'k':j===x.k?'o':'z'):sp('?','e'));
    let n=0;for(let j=0;j<r+(chk?1:0);j++)n+=R[j].k+1;const p=r+(chk?1:0);
    el.innerHTML='<div class="l10-row"><span class="nm">Written so far</span><div class="l10-strip" style="min-height:5.6em;align-content:flex-start">'+(done||sp('(nothing yet)','z'))+'</div></div>'+
      '<div class="l10-row"><span class="nm">0.5B guesses</span><div class="l10-strip" style="min-height:1.9em">'+g.join('')+'</div></div>'+
      '<div class="l10-row"><span class="nm">7B, one pass</span><div class="l10-strip" style="min-height:1.9em">'+t.join('')+'</div></div>'+
      '<div class="l10-row"><span class="nm">Passes of the 7B</span><div>'+p+' passes, '+n+' tokens'+(p?' ('+F(n/p,2)+' a pass)':'')+'</div></div>';
    cap.innerHTML='<b>Round '+(r+1)+', '+(chk?'check':'draft')+'.</b> '+(chk?(x.k===4?'All four guesses are the 7B\'s own top tokens: kept, plus the bonus token "'+esc(x.o)+'".':(x.k?'The first '+(x.k===1?'guess is':x.k+' guesses are')+' kept; at the next place':'At the first place')+' the 7B wants "'+esc(x.o)+'" ('+F(100*x.pt[x.k],0)+'%), not "'+esc(x.g[x.k])+'". Its token is written and the rest is dropped.'):'The 0.5B reads the text so far and writes four guesses, one small pass each.')}
  const A=RD.anim({card:'l10-rcard',ctl:'l10-rctl',n:NR*2,draw,ms:3400,label:'Step'});
  RD.seg($('l10-rmode'),v=>{m=v;A.reset(NR*2)})})();

// ---- section 3
on('l10-hand',el=>{const W=RD.width(el),l=60,rh=26,g=16,R=[['stay',20,20,30,50],['keep',30,30,0,30],['remain',50,20,0,20]];let b='',y=6;const sx=v=>(W-l-64)*v/56;
  R.forEach(r=>{b+=T(l-8,y+rh/2+4,r[0],{fs:12.5,a:'end',w:600});b+=box(l,y,sx(r[1]),rh,'none','var(--c2)',3,' stroke-dasharray="4 3"');b+=box(l,y+5,sx(r[2]),rh-10,'var(--good)','none',2);if(r[3])b+=box(l+sx(r[2]),y+5,sx(r[3]),rh-10,'var(--acc)','none',2);
    b+=line(l+sx(r[4]),y-4,l+sx(r[4]),y+rh+4,'var(--ink)',2);b+=T(l+sx(Math.max(r[1],r[4]))+8,y+rh/2+4,r[3]?r[2]+' + '+r[3]+' = '+r[4]:r[2]+' of '+r[1],{fs:12,w:600});y+=rh+g});
  const lg=legend([{c:'none',o:'var(--c2)',l:'offered: 100 × q'},{c:'var(--good)',l:'kept'},{c:'var(--acc)',l:'replacements'},{c:'var(--ink)',l:'target: 100 × p',line:1}],6,y+8,W);put(el,W,lg.y,b+lg.b,'A hundred guesses under the rule')});
on('l10-real',el=>{const R=D.real;if(!R)return;const W=RD.width(el),l=74,rh=15,g=7,mx=Math.max(...R.map(r=>Math.max(r.p,r.q)))*1.02,sx=v=>(W-l-92)*v/mx;let b='',y=6;
  R.forEach(r=>{const o=Math.min(r.p,r.q);b+=T(l-6,y+rh/2+4,esc(r.t),{fs:11.5,a:'end'});b+=box(l,y,sx(o),rh,'var(--good)','none',2);if(r.p>o)b+=box(l+sx(o),y,sx(r.p-o),rh,'var(--acc)','none',2);if(r.q>o)b+=box(l+sx(o),y,sx(r.q-o),rh,'none','var(--c2)',2,' stroke-dasharray="3 2"');
    b+=T(l+sx(Math.max(r.p,r.q))+6,y+rh/2+4,'p '+F(100*r.p,1)+'%, q '+F(100*r.q,1)+'%',{fs:11,fill:'var(--mute)'});y+=rh+g});
  const lg=legend([{c:'var(--good)',l:'overlap'},{c:'var(--acc)',l:'residual (p above q)'},{c:'none',o:'var(--c2)',l:'q above p'}],6,y+10,W);put(el,W,lg.y,b+lg.b,'The two models at one real place')});

// ---- section 4
const WC={chat:'var(--c1)',edit:'var(--c3)'};
on('l10-yk',el=>{const Y=D.yk;if(!Y)return;const W=RD.width(el),A=axes(W,{title:'Tokens per pass, by guesses a round (k)',x:[0.5,8.5],y:[0,9],h:170,yt:[1,3,5,7,9],xt:[1,2,3,4,6,8],xl:'guesses a round, k'});let b=A.b;
  for(const w of ['edit','chat']){const a=Y[w].a,p=[];for(let k=1;k<=8;k+=.25)p.push([A.sx(k),A.sy((1-Math.pow(a,k+1))/(1-a))]);b+=path(p,WC[w],1.8);Y[w].pts.forEach(q=>{b+=dot(A.sx(q[0]),A.sy(q[1]),4,WC[w])});const e=Y[w].pts[Y[w].pts.length-1];b+=T(A.sx(e[0]),A.sy(e[1])-9,w+' '+F(e[1],2),{fs:12,a:'end',w:600})}
  put(el,W,A.bot+6,b,'Tokens per pass against k')});
on('l10-ms',el=>{const M=D.ms;if(!M)return;const W=RD.width(el),A=axes(W,{title:'Milliseconds a token, by guesses a round',x:[0.5,8.5],y:[0,24],h:170,yt:[0,6,12,18,24],xt:[1,2,3,4,6,8],xl:'guesses a round, k'});let b=A.b;const pl=(D.plain_ms.chat+D.plain_ms.edit)/2;
  b+=line(A.sx(.5),A.sy(pl),A.sx(8.5),A.sy(pl),'var(--ink)',1.4,'5 4')+T(A.sx(8.5),A.sy(pl)+15,'the 7B alone, '+F(pl,1)+' ms',{fs:11.5,a:'end'});
  for(const w of ['chat','edit']){b+=path(M[w].map(q=>[A.sx(q[0]),A.sy(q[1])]),WC[w],2);M[w].forEach(q=>{b+=dot(A.sx(q[0]),A.sy(q[1]),4,WC[w])});const e=M[w][M[w].length-1];b+=T(A.sx(e[0]),A.sy(e[1])+(w==='chat'?-9:17),w+' '+F(e[1],1),{fs:12,a:'end',w:600})}
  put(el,W,A.bot+6,b,'Time per token against k')});

// ---- section 5: lookup on the text to correct, rounds as strips
on('l10-lk',el=>{const L=D.lookup;if(!L)return;const sp=(t,c)=>'<span class="'+c+'">'+esc(t)+'</span>';
  el.innerHTML=L.map(r=>'<div class="l10-row"><span class="nm">after</span><div class="l10-strip">'+r.tail.map(t=>sp(t,'')).join('')+'</div></div><div class="l10-row" style="margin-bottom:12px"><span class="nm">copied, checked</span><div class="l10-strip">'+r.draft.map((t,j)=>sp(t,j<r.kept?'k':j===r.kept?'x':'z')).join('')+sp(r.own,'o')+'</div></div>').join('')});

// ---- section 6: what each drafter reads, and acceptance by position
on('l10-head',el=>{const W=RD.width(el),nar=W<440;let b='',x=nar?70:90,w=nar?92:120,h=15,y0=26;const lay=[2,14,25].map(v=>v-1),n=28,H=196,ly=i=>y0+H-(i+1)*(H/n);
  b+=T(x+w/2,14,'the 7B, 28 layers',{fs:12,a:'middle',w:700});for(let i=0;i<n;i++)b+=box(x,ly(i),w,H/n-1.6,lay.includes(i)?'var(--acc)':'var(--dim)','none',1.5);
  const hx=x+w+(nar?46:80),hw=W-hx-8,hy=y0+70;b+=box(hx,hy,hw,56,'color-mix(in srgb,var(--c2) 22%,var(--card))','var(--c2)',6)+T(hx+hw/2,hy+24,'EAGLE-3 head',{fs:12.5,a:'middle',w:700})+T(hx+hw/2,hy+42,'one layer',{fs:11.5,a:'middle'});
  lay.forEach((i,j)=>{const y=ly(i)+H/n/2;b+=path([[x+w,y],[hx-14,hy+14+(2-j)*14],[hx,hy+14+(2-j)*14]],'var(--acc)',1.6);b+=T(x-6,y+4,'layer '+(i+1),{fs:11,a:'end',fill:'var(--mute)'})});
  b+=line(x+w/2,y0+H+22,x+w/2,y0+H+4,'var(--mute)',1.6)+T(x+w/2,y0+H+36,'tokens so far',{fs:11.5,a:'middle',fill:'var(--mute)'});
  b+=line(hx+hw/2,hy,hx+hw/2,hy-22,'var(--c2)',1.8)+T(hx+hw/2,hy-28,'4 guesses, one by one',{fs:11.5,a:'middle'})+path([[hx+hw/2+4,hy-14],[hx+hw-6,hy-14],[hx+hw-6,hy]],'var(--c2)',1.4,'3 2');
  b+=T(hx+hw/2,hy+76,'2 to 4: from its own output',{fs:11,a:'middle',fill:'var(--mute)'});put(el,W,y0+H+46,b,'The EAGLE-3 head reads three of the target model\'s layers')});
on('l10-ek',el=>{const K=D.ek;if(!K)return;const W=RD.width(el),mx=Math.max(...K.chat.concat(K.edit).map(p=>p[1]))*1.12,st=mx>260?100:50,yt=[];for(let v=0;v<mx;v+=st)yt.push(v);
  const A=axes(W,{title:'Tokens a second, one user',x:[-.3,8.4],y:[0,mx],h:150,yt:yt,xt:[0,1,2,3,4,6,8],xl:'guesses a step, k'});let b=A.b;
  for(const w of ['edit','chat']){b+=path(K[w].map(p=>[A.sx(p[0]),A.sy(p[1])]),WC[w],2);K[w].forEach(p=>{b+=dot(A.sx(p[0]),A.sy(p[1]),3.8,WC[w])});const e=K[w][K[w].length-1];b+=T(A.sx(e[0]),A.sy(e[1])+(w==='chat'?18:-9),w+' '+F(e[1]),{fs:12,a:'end',w:600})}
  put(el,W,A.bot+6,b,'Tokens a second against guesses a step with the EAGLE-3 head')});

// ---- section 7: speed-up against users
function xo(el,wl){const X=D.xo&&D.xo[wl];if(!X)return;const W=RD.width(el),mx=wl==='edit'?3.6:2;
  const A=axes(W,{title:'Tokens a second against no guesses, '+wl,xlog:1,x:[.85,300],y:[0,mx],h:wl==='edit'?170:180,yt:wl==='edit'?[0,1,2,3]:[0,.5,1,1.5,2],yf:v=>F(v,wl==='edit'?0:1)+'×',xt:[1,4,16,64,256],xl:'users at once'});let b=A.b;
  b+=line(A.sx(.85),A.sy(1),A.sx(300),A.sy(1),'var(--ink)',1.4,'5 4');
  X.forEach(s=>{b+=path(s.pts.map(p=>[A.sx(p[0]),A.sy(p[1])]),C[s.k],2.2,s.k==='sch'?'6 4':'');s.pts.forEach(p=>{b+=dot(A.sx(p[0]),A.sy(p[1]),3.8,C[s.k])})});
  const lg=legend(X.map(s=>({c:C[s.k],l:N[s.k],line:1,dash:s.k==='sch'?'6 4':''})).concat([{c:'var(--ink)',l:'no guesses',line:1,dash:'5 4'}]),6,A.bot+18,W);put(el,W,lg.y,b+lg.b,'Speed-up against number of users, '+wl)}
on('l10-xc',el=>xo(el,'chat'));on('l10-xe',el=>xo(el,'edit'));

// ---- summary: one round as a picture
on('l10-one',el=>{const W=RD.width(el),g=['P','olar',' bears',','],n=5,gap=5,l=4,cw=(W-2*l-gap*(n-1))/n,x=i=>l+i*(cw+gap),h=28;let b='',y=16;
  const cell=(i,y,t,f,s,o)=>box(x(i),y,cw,h,f,s,5,o||'')+T(x(i)+cw/2,y+18,esc(t.trim()),{fs:12.5,a:'middle',w:600});
  b+=T(l,y-4,'0.5B: four small passes, one guess each',{fs:11.5,fill:'var(--mute)'});y+=4;g.forEach((t,i)=>{b+=cell(i,y,t,'var(--card)','var(--c2)')});y+=h+14;
  b+=box(l,y,W-2*l,34,'color-mix(in srgb,var(--acc) 14%,var(--card))','var(--acc)',7)+T(W/2,y+21,'7B: one pass, one read of 14.14 GB',{fs:12.5,a:'middle',w:700});y+=34+22;
  b+=T(l,y-6,'its own top token at each place',{fs:11.5,fill:'var(--mute)'});['P','olar',' bears',' have','?'].forEach((t,i)=>{b+=cell(i,y,i===4?'unused':t,i<3?'var(--open2)':i===3?'var(--acc2)':'none',i<3?'var(--good)':i===3?'var(--acc)':'var(--line)',i===4?' stroke-dasharray="3 3"':'')});y+=h+22;
  b+=T(l,y-6,'written: 4 tokens',{fs:11.5,fill:'var(--mute)'});['P','olar',' bears',' have'].forEach((t,i)=>{b+=cell(i,y,t,i<3?'var(--open2)':'var(--acc2)',i<3?'var(--good)':'var(--acc)')});put(el,W,y+h+6,b,'One round: guesses, one pass, three kept, one own token')});
})();
