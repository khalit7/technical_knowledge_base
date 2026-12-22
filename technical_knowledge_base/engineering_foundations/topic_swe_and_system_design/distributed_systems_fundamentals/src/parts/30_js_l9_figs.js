// ---- Lesson 9's Reading figures: the system, the replica's log, the two lag charts, the split brain, the quorum steps.
// Data: window.L9 (22_js_l9_data.js, written by src/lab/l9_data.py from src/runs/); the world's figures: window.SWWD.
// Every figure is sized from its container and redrawn on resize.
(function(){
if(!window.L9||!window.SWWD)return;
const $=id=>document.getElementById(id),D=window.L9,W=window.SWWD;
const r1=x=>Math.round(x*10)/10;
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.cls?' class="'+o.cls+'"':'')+(o.rot?' transform="rotate('+o.rot+' '+r1(x)+' '+r1(y)+')"':'')+'>'+s+'</text>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(o.w||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+'/>'};
const R=(x,y,w,h,f,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(Math.max(0,h))+'" rx="'+(o.rx||0)+'" fill="'+f+'"'+(o.op?' opacity="'+o.op+'"':'')+(o.s?' stroke="'+o.s+'" stroke-width="'+(o.sw||1.2)+'"':'')+'/>'};
const SVG=(w,h,b,l)=>'<svg class="swwd" viewBox="0 0 '+r1(w)+' '+r1(h)+'" width="'+r1(w)+'" height="'+r1(h)+'" role="img" aria-label="'+(l||'')+'" style="display:block;max-width:100%">'+b+'</svg>';
const wid=el=>RD.width(el);
const fmt=(v,d)=>v.toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const draws=[];const reg=f=>{draws.push(f);RD.onRender(f)};RD.onResize(()=>draws.forEach(f=>{try{f()}catch(e){}}));
const med=a=>{const s=[...a].sort((x,y)=>x-y);return s[Math.floor(s.length/2)]};


// a box with a title and lines under it; an arrow; a stepper's frame
const DEFS='<defs><marker id="l9ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>';
const BX=(x,y,w,h,title,lines,o)=>{o=o||{};let b=R(x,y,w,h,o.dead?'var(--bad)':o.f||'var(--card)',{rx:8,s:o.dead?'var(--bad)':o.c||'var(--line)',sw:o.c?1.8:1.2,op:o.dead?0.2:0});
  b=b.replace(' opacity="0"','');b+=T(x+w/2,y+18,title,{fs:12,a:'middle',w:700,fill:o.tc||'var(--ink)'});
  (lines||[]).forEach((l,i)=>{const p=Array.isArray(l)?l:[l];b+=T(x+w/2,y+35+i*15,p[0],{fs:11,a:'middle',fill:p[1]||'var(--mute)',w:p[2]||400})});return b};
const AR=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--mute)')+'" stroke-width="'+(o.w||2)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+' marker-end="url(#l9ar)"/>'};
const cap=(id,i,n,s)=>{const c=$(id);if(c)c.textContent='Step '+(i+1)+' of '+n+'. '+s};
const stepper=(k,n,draw,label,ms)=>{if(!$('l9-'+k))return;const an=RD.anim({card:'l9-'+k+'-card',ctl:'l9-'+k+'-ctl',n:n,draw:draw,list:'sx-'+k,label:label,ms:ms||4600});RD.onResize(()=>an.redraw())};

// 0. the app with this lesson's block and wall, and the summary's diagram
reg(()=>{const el=$('l9-sys');if(el)W.draw(el,'systemDiagram',{blocks:['db','replica'],hl:'replica',notes:{replica:'a little behind'},wall:{at:'db',label:'one machine'}})});
reg(()=>{const el=$('l9-sumsys');if(el)W.draw(el,'systemDiagram',{blocks:['db','replica','queue','stream'],hl:'replica',notes:{queue:'a table + workers',replica:'a little behind'}})});

// 1. the replica replays the primary's log
const G='var(--good)',M='var(--mute)',Bd='var(--bad)',Ln='var(--line)';
const RP=[
 {p:[],r:[],pb:10,rb:10,cap:'Both machines end at log position 100: user 7 has 10 credits.'},
 {p:[101],r:[],pb:9,rb:10,on:'w',cap:'The primary writes the change to its log at position 101, and to its disk.'},
 {p:[101],r:[],pb:9,rb:10,on:'d',cap:'The primary answers "done". The replica still says 10.'},
 {p:[101],r:[101],pb:9,rb:10,on:'s',cap:'The entry travels to the replica, which writes it into its own log. Its table still says 10.'},
 {p:[101],r:[101],pb:9,rb:9,on:'r',cap:'The replica replays the entry. Both say 9.'}];
stepper('rp',RP.length,i=>{const el=$('l9-rp'),s=RP[i],w=wid(el),nar=w<460,gap=nar?54:110,bw=(w-8-gap)/2,x2=4+bw+gap,H=292;let b=DEFS;
  b+=T(4+bw/2,14,'user 7',{fs:12,a:'middle',w:700});
  b+=AR(4+bw/2-20,20,4+bw/2-20,52,s.on==='w'?'var(--acc)':Ln)+T(4+bw/2-26,40,'spend 1',{fs:11,a:'end',fill:s.on==='w'?'var(--acc)':M,w:s.on==='w'?700:400});
  b+=AR(4+bw/2+26,52,4+bw/2+26,20,s.on==='d'?G:Ln)+T(4+bw/2+32,40,'done',{fs:11,fill:s.on==='d'?G:M,w:s.on==='d'?700:400});
  const side=(x,name,log,bal,chg,isR)=>{b+=R(x,56,bw,204,'var(--card)',{rx:10,s:isR?'var(--acc)':Ln});b+=T(x+bw/2,76,name,{fs:13,a:'middle',w:700});
    b+=T(x+10,98,'log',{fs:11,fill:M});
    [['100',nar?'...':'earlier'],['101',nar?'10 to 9':'user 7: 10 to 9']].forEach((e,k)=>{const has=k===0||log.length,y=104+k*32,nw=k===1&&((s.on==='w'&&!isR)||(s.on==='s'&&isR));
      b+=R(x+10,y,bw-20,27,has?(nw?'var(--acc2)':'var(--soft)'):'none',{rx:5,s:nw?'var(--acc)':Ln});
      if(has)b+=T(x+16,y+18,e[0],{fs:11.5,w:700})+T(x+44,y+18,e[1],{fs:11.5,fill:'var(--ink)'});else if(s.p.length)b+=T(x+bw/2,y+18,nar?'not here':'not here yet',{fs:11,a:'middle',fill:Bd})});
    b+=T(x+10,190,'table: credits',{fs:11,fill:M});b+=R(x+10,197,bw-20,46,chg?'var(--acc2)':'var(--soft)',{rx:5,s:chg?'var(--acc)':Ln});
    b+=T(x+bw/2,217,'user 7',{fs:11,a:'middle',fill:M})+T(x+bw/2,235,bal+' credits',{fs:13,a:'middle',w:700,fill:isR&&bal!==s.pb?Bd:'var(--ink)'})};
  side(4,'Primary',s.p,s.pb,s.on==='w',false);side(x2,'Replica',s.r,s.rb,s.on==='r',true);
  b+=AR(4+bw+4,149,x2-5,149,s.on==='s'?'var(--acc)':Ln,{d:s.on==='s'?'':'5 4'})+T(4+bw+gap/2,141,nar?'log':'the log',{fs:11,a:'middle',fill:s.on==='s'?'var(--acc)':M});
  b+=T(w/2,H-10,s.pb===s.rb?'the same on both':'a read on the replica is stale',{fs:12.5,a:'middle',w:700,fill:s.pb===s.rb?G:Bd});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l9-rp-cap',i,RP.length,s.cap)},'Replication step');

// 2. the share of stale reads by the wait after the write
reg(()=>{const el=$('l9-pause');if(!el||!D.pause)return;const w=wid(el),H=230,m={l:46,r:14,t:14,b:38},pw=w-m.l-m.r,ph=H-m.t-m.b,xm=30,P=D.pause.filter(p=>p[0]<=xm),sx=v=>m.l+pw*v/xm,sy=v=>m.t+ph*(1-v/100);let b='';
  [0,25,50,75,100].forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),Ln)+T(m.l-5,sy(v)+4,v+'%',{fs:10.5,a:'end',fill:M})});
  [0,5,10,15,20,25,30].forEach(v=>{b+=T(sx(v),H-m.b+15,v,{fs:10.5,a:'middle',fill:M})});
  b+=T(m.l+pw/2,H-6,'wait between the write and the read (ms)',{fs:11,a:'middle',fill:M})+T(11,m.t+ph/2,'stale reads',{fs:11,a:'middle',fill:M,rot:-90});
  b+='<polyline fill="none" stroke="var(--c1)" stroke-width="2.4" stroke-linejoin="round" points="'+P.map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
  P.forEach(p=>{b+='<circle cx="'+r1(sx(p[0]))+'" cy="'+r1(sy(p[1]))+'" r="3.4" fill="var(--c1)"/>'});
  b+=T(sx(3),sy(P[0][1])+(P[0][1]>90?4:-6),'read at once (0 ms): '+P[0][1]+'% stale',{fs:11.5,w:700,fill:'var(--c1)',cls:'halo'});
  el.innerHTML=SVG(w,H,b,'Share of stale reads on the replica by the wait after the write')});

// 2b. a report and a migration hold the replica up
reg(()=>{const el=$('l9-stall');if(!el||!D.stall)return;const w=wid(el),H=240,m={l:42,r:14,t:18,b:38},pw=w-m.l-m.r,ph=H-m.t-m.b,xm=60,ym=40,S=D.stall,sx=v=>m.l+pw*Math.min(v,xm)/xm,sy=v=>m.t+ph*(1-v/ym);let b='';
  b+=R(sx(S.rep[0]),m.t,sx(S.rep[1])-sx(S.rep[0]),ph,'var(--c4)',{op:0.13})+T((sx(S.rep[0])+sx(S.rep[1]))/2,m.t+12,w<420?'report runs':'the report runs on the replica',{fs:11,a:'middle',fill:'var(--c4)',w:700});
  [0,10,20,30,40].forEach(v=>{b+=L(m.l,sy(v),m.l+pw,sy(v),Ln)+T(m.l-5,sy(v)+4,v,{fs:10.5,a:'end',fill:M})});
  [0,10,20,30,40,50,60].forEach(v=>{b+=T(sx(v),H-m.b+15,v,{fs:10.5,a:'middle',fill:M})});
  b+=T(m.l+pw/2,H-6,'time (s)',{fs:11,a:'middle',fill:M})+T(11,m.t+ph/2,'replica behind by (s)',{fs:11,a:'middle',fill:M,rot:-90});
  b+=L(sx(S.mig),m.t+20,sx(S.mig),H-m.b,'var(--ink)',{d:'4 3'})+T(sx(S.mig)+5,m.t+30,'migration',{fs:11,fill:'var(--ink)',w:600,cls:'halo'});
  b+='<polyline fill="none" stroke="var(--bad)" stroke-width="2.4" stroke-linejoin="round" points="'+S.pts.map(p=>r1(sx(p[0]))+','+r1(sy(p[1]))).join(' ')+'"/>';
  const k=S.pts.reduce((a,p)=>p[1]>a[1]?p:a,[0,0]);b+=T(sx(k[0])+8,sy(k[1])+12,fmt(k[1],1)+' s',{fs:12,w:700,fill:Bd,cls:'halo'});
  el.innerHTML=SVG(w,H,b,'How old the replica is, second by second, while a report runs on it')});

// 4. the split brain
const SB=[
 {l:10,r:10,cap:'One primary, one replica, 10 credits on both.'},
 {l:10,r:10,cut:1,cap:'The network between the machines breaks. The primary is healthy; the replica hears nothing.'},
 {l:10,r:10,cut:1,two:1,cap:'The replica is promoted. Nobody told the old primary: there are two.'},
 {l:0,r:0,cut:1,two:1,la:10,ra:10,cap:'20 messages are tried on each side. Each side accepts 10 and stops at 0 credits.'},
 {l:0,r:0,two:1,la:10,ra:10,end:1,cap:'The network is back: 20 messages were accepted for 10 credits, in two versions of the account.'}];
stepper('sb',SB.length,i=>{const el=$('l9-sb'),s=SB[i],w=wid(el),nar=w<460,gap=nar?44:96,bw=(w-8-gap)/2,x2=4+bw+gap,H=226;let b=DEFS;
  const side=(x,app,role,bal,acc,c)=>{b+=BX(x+bw*0.12,8,bw*0.76,46,app,[[s.la?'sends 20 messages':'',M]]);
    b+=AR(x+bw/2,56,x+bw/2,82,s.la?'var(--acc)':Ln);
    b+=BX(x,86,bw,78,role,[[bal+' credits','var(--ink)',700],[acc?'accepted: '+acc:'',G,700],[acc?'refused: '+acc:'',M]],{c:c,tc:c||'var(--ink)'})};
  side(4,'the app','Primary',s.l,s.la,s.two?Bd:'var(--acc)');
  if(s.two)side(x2,nar?'the app':'the app, second process','Primary',s.r,s.ra,Bd);else{b+=BX(x2,86,bw,78,'Replica',[[s.r+' credits','var(--ink)',700],[s.cut?'hears nothing':'follows',s.cut?Bd:M,s.cut?700:400]]);b+=BX(x2+bw*0.12,8,bw*0.76,46,nar?'the app':'the app, second process',[])}
  if(s.cut){const cx=4+bw+gap/2;b+=L(4+bw+3,126,x2-3,126,Bd,{w:2,d:'4 4'})+T(cx,130,'✕',{fs:16,a:'middle',w:700,fill:Bd,cls:'halo'})+T(cx,108,nar?'cut':'cut off',{fs:11,a:'middle',fill:Bd,w:700})}
  else b+=s.two?L(4+bw+3,126,x2-3,126,M,{w:2}):AR(4+bw+3,126,x2-4,126,'var(--acc)');
  b+=T(w/2,H-36,s.end?'20 messages accepted for 10 credits':s.two?'two primaries':'one primary',{fs:13.5,a:'middle',w:700,fill:s.two?Bd:G});
  if(s.end)b+=T(w/2,H-16,'neither database reported an error',{fs:12,a:'middle',fill:M});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l9-sb-cap',i,SB.length,s.cap)},'Split brain step');

// 6. three copies, write quorum 2, read quorum 2
const NEW=[['1','New'],['2','Trip'],['3','Rome']];
const QS=[
 {v:[0,0,0],cap:'Three copies, all with version 1, "New". Every write waits for 2 answers, every read for 2.'},
 {v:[1,1,0],w:[0,1],wt:'Ana sets "Trip"',wr:'done: 2 of 3 answered',cap:'Ana\'s write is sent to all three. Copies 1 and 2 answer: done. Copy 3 is late.'},
 {v:[1,1,0],q:[1,2],rt:'Ben reads',res:'"Trip": version 2 is newer than 1',ok:1,cap:'Ben hears from copies 2 and 3 and keeps the newest version.'},
 {v:[2,1,1],w:[0],wt:'Ana sets "Rome"',wr:'not done: 1 of 3 answered',cap:'A write that is half done: only copy 1 has version 3. (Copy 3 has caught up with "Trip".)'},
 {v:[2,1,1],w:[0],wt:'Ana sets "Rome"',wr:'still not done',q:[0,1],q2:[1,2],cap:'Cy hears from copies 1 and 2: "Rome". Then Di hears from copies 2 and 3: "Trip".'}];
stepper('qs',QS.length,i=>{const el=$('l9-qs'),s=QS[i],w=wid(el),nar=w<460,g=10,bw=(w-8-2*g)/3,H=276,y=78;let b=DEFS;const X=k=>4+k*(bw+g);
  b+=T(4,16,s.wt||'No write running',{fs:12.5,w:700,fill:s.wt?G:M})+T(4,33,s.wr||'',{fs:11.5,fill:s.wr&&s.wr.indexOf('done:')===0?G:'var(--c4)',w:600});
  for(let k=0;k<3;k++){const v=NEW[s.v[k]],hit=(s.w||[]).indexOf(k)>=0;
    if(s.wt)b+=AR(X(k)+bw/2,42,X(k)+bw/2,y-4,hit?G:Ln,{d:hit?'':'5 4'});
    b+=BX(X(k),y,bw,66,'copy '+(k+1),[['version '+v[0],M],['"'+v[1]+'"',s.v[k]===2?'var(--c4)':s.v[k]===1?G:'var(--ink)',700]],{c:hit?G:''})}
  const read=(q,yy,who,res,c)=>{const a=X(q[0])+4,z=X(q[1])+bw-4;b+=L(a,yy,z,yy,c,{w:3})+L(a,yy,a,yy-8,c,{w:3})+L(z,yy,z,yy-8,c,{w:3});b+=T((a+z)/2,yy+17,who+': '+res,{fs:12,a:'middle',w:700,fill:c,cls:'halo'})};
  if(s.q2){read(s.q,162,'first Cy reads','"Rome"','var(--c4)');read(s.q2,212,'then Di reads','"Trip"',Bd)}
  else if(s.q)read(s.q,162,s.rt,nar?'"Trip", the newest':'"Trip", the newest version heard',G);
  if(!i)b+=T(w/2,186,'2 answers to write, 2 to read',{fs:12.5,a:'middle',w:700,fill:M});
  if(s.q2)b+=T(w/2,H-10,'new, then old: not linearizable',{fs:12.5,a:'middle',w:700,fill:Bd});
  el.innerHTML=SVG(w,H,b,'Step '+(i+1)+': '+s.cap);cap('l9-qs-cap',i,QS.length,s.cap)},'Quorum step');
})();
