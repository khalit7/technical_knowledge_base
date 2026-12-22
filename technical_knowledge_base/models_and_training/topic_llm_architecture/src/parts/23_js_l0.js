// ---- Lesson 0 (Reading tab): the figures. Data: window.L0D (22_js_l0_data.js, written by src/lesson0/make_l0_data.py). ----
(function(){
const D=window.L0D;if(!D||!window.RD)return;
const el=id=>document.getElementById(id),esc=RD.esc,r1=x=>Math.round(x*10)/10;
const W=e=>Math.max(260,Math.min(720,Math.floor((e&&e.clientWidth)||RD.width(e))));
const T=(x,y,s,o)=>{o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'" font-size="'+(o.fs||12)+'" fill="'+(o.fill||'var(--ink)')+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.w?' font-weight="'+o.w+'"':'')+(o.halo?' stroke="var(--card)" stroke-width="4" paint-order="stroke" stroke-linejoin="round"':'')+'>'+esc(s)+'</text>'};
const R=(x,y,w,h,c,o)=>{o=o||{};return '<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(Math.max(0,w))+'" height="'+r1(h)+'" rx="'+(o.rx==null?3:o.rx)+'" fill="'+c+'"'+(o.op!=null?' opacity="'+o.op+'"':'')+(o.st?' stroke="'+o.st+'" stroke-width="'+(o.sw||1)+'"':'')+'/>'};
const L=(x1,y1,x2,y2,c,o)=>{o=o||{};return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+(c||'var(--line)')+'" stroke-width="'+(o.sw||1)+'"'+(o.d?' stroke-dasharray="'+o.d+'"':'')+(o.arr?' marker-end="url(#l0ar)"':'')+'/>'};
const DEF='<defs><marker id="l0ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" fill="var(--mute)"/></marker></defs>';
const put=(f,w,h,b,l)=>{f.innerHTML=RD.svg(r1(w),r1(h),DEF+b,esc(l)).replace('<svg ','<svg class="l0-figsvg" ')};
const pc=v=>(v*100).toFixed(v<.1?1:0)+'%',w_=s=>s.trim();
const AT='var(--c2)',FF='var(--c3)',ST='var(--c1)',OUT='var(--c4)';

// 1. tokens, ids and rows
function rows(){const f=el('l0-rows');if(!f)return;const w=W(f),nw=w<460,n=D.toks.length,rh=24,x0=nw?88:122,cw=(w-x0-4)/8,top=34;let b='';
  b+=T(4,14,'token',{fs:11.5,fill:'var(--mute)'})+T(x0-8,14,'id',{fs:11.5,a:'end',fill:'var(--mute)'})+T(x0,14,nw?'first 8 of its 512 numbers':'the first 8 of the 512 numbers in its row',{fs:11.5,fill:'var(--mute)'});
  D.toks.forEach((t,i)=>{const y=top-8+i*rh,same=w_(t)==='the';b+=R(2,y,x0-6,rh-3,same?'var(--acc2)':'var(--soft)',{st:same?'var(--acc)':'var(--line)'});
    b+=T(7,y+15,t==='start'?'(start)':w_(t),{fs:12,w:600})+T(x0-9,y+15,String(D.ids[i]),{fs:11,a:'end',fill:'var(--mute)'});
    D.embed[i].forEach((v,j)=>{const a=Math.min(1,Math.abs(v)/.12);b+=R(x0+j*cw,y,cw-2,rh-3,v>0?'var(--c1)':'var(--c5)',{op:.08+.42*a,rx:2});if(cw>=33)b+=T(x0+j*cw+cw/2-1,y+15,(v>-.005?'':'−')+Math.abs(v).toFixed(2).replace(/^0/,''),{fs:11,a:'middle'})})});
  put(f,w,top-8+n*rh+2,b,'The eleven tokens, their ids and the first eight numbers of each row')}

// 2a. two heads' weights from the last token
function head(){const f=el('l0-head');if(!f)return;const w=W(f),n=D.toks.length,rh=33,x0=74,x1=w-46,A=D.heads[0],B=D.heads[1];let b=R(x0,2,12,12,AT)+T(x0+17,12,'head A',{fs:11.5,w:600})+R(x0+80,2,12,12,OUT)+T(x0+97,12,'head B',{fs:11.5,w:600});
  A.forEach((v,i)=>{const y=22+i*rh;b+=T(x0-8,y+18,D.toks[i]==='start'?'(start)':w_(D.toks[i]),{fs:12,a:'end',w:i===5?700:400});[[v,AT],[B[i],OUT]].forEach((q,k)=>{const l=(x1-x0)*q[0]/.7;b+=R(x0,y+k*14,Math.max(1,l),12,q[1],{op:i===5?1:.55,rx:2})+T(x0+l+5,y+k*14+10,q[0].toFixed(3),{fs:11})})});
  put(f,w,22+n*rh,b,'Attention weights of two heads from the last token; head A puts 0.667 and head B 0.614 on bone')}
// 2b. hide one word
let hid=0;
function hide(){const f=el('l0-hide'),c=el('l0-hidec');if(!f||!c)return;
  if(!c.children.length){D.hide.forEach((h,i)=>{const x=document.createElement('button');x.type='button';x.textContent=i?w_(h[0]):'nothing';x.onclick=()=>{hid=i;hide()};c.appendChild(x)})}
  [...c.children].forEach((x,i)=>{x.classList.toggle('on',i===hid);x.setAttribute('aria-pressed',i===hid)});
  const w=W(f),x0=74,x1=w-52;let b='';D.hide[hid][1].forEach((t,k)=>{const y=4+k*28,co=w_(t[0])==='bone'?ST:w_(t[0])==='ball'?'var(--c5)':'var(--mute)';b+=T(x0-8,y+15,w_(t[0]),{fs:12.5,a:'end',w:600})+R(x0,y+1,Math.max(1.5,(x1-x0)*t[1]),20,co,{op:.85})+T(x0+(x1-x0)*t[1]+6,y+15,pc(t[1]),{fs:11.5})});
  put(f,w,88,b,'The three likeliest next words with one word hidden')}

// 3. the toy feed-forward layer
function ffn(){const f=el('l0-ffn');if(!f)return;const w=W(f),h=196,bw=Math.min(96,w*.26),xs=[4,(w-bw)/2,w-bw-4],y=[38,120];let b='';const t=D.toy;
  ['in: the vector','two hidden units','out: what it adds'].forEach((s,i)=>{b+=T(xs[i]+bw/2,16,w<400?['in','hidden','added'][i]:s,{fs:11.5,a:'middle',fill:'var(--mute)'})});
  const bx=(x,yy,a,c)=>R(x,yy,bw,42,'var(--card)',{st:c,sw:1.5,rx:7})+T(x+bw/2,yy+26,a,{fs:14,a:'middle',w:600});
  const lb=[],mid=(i,a,j,b_,s,on)=>{if(w<460&&!on)s='';const X1=xs[i]+bw,X2=xs[i+1]-3,Y1=y[a]+21,Y2=y[b_]+21,k=a===b_?.5:.3;lb.push(s?T(X1+(X2-X1)*k,Y1+(Y2-Y1)*k-5,s,{fs:11.5,a:'middle',fill:on?'var(--ink)':'var(--mute)',halo:1}):'');return L(X1,Y1,X2,Y2,on?FF:'var(--line)',{sw:on?2.4:1.2})};
  b+=mid(0,0,1,0,'× 1',1)+mid(0,1,1,0,'× −1',1)+mid(0,0,1,1,'× −1',0)+mid(0,1,1,1,'× 1',0)+mid(1,0,2,0,'× 0.5',1)+mid(1,1,2,1,'× 0.5',0)+lb.join('');
  b+=bx(xs[0],y[0],String(t.after_attention[0]),ST)+bx(xs[0],y[1],String(t.after_attention[1]),ST)+bx(xs[1],y[0],String(t.hidden[0]),FF)+bx(xs[1],y[1],'0','var(--line)')+bx(xs[2],y[0],String(t.ffn_adds[0]),FF)+bx(xs[2],y[1],'0','var(--line)');
  b+=T(xs[1]+bw/2,y[0]+57,'awake',{fs:11.5,a:'middle',fill:'var(--mute)'})+T(xs[1]+bw/2,y[1]+57,'asleep: −2.395 cut to 0',{fs:11.5,a:'middle',fill:'var(--mute)'});
  put(f,w,h,b,'The toy feed-forward layer: two inputs, two hidden units, two outputs')}

// 4. one block: two additions to the stream, toy numbers
function block(){const f=el('l0-block');if(!f)return;const w=W(f),sx=Math.min(w*.3,120),bx=sx+(w<420?34:70),bw=w-bx-4,v=a=>'('+a.join(', ')+')',t=D.toy;let b='';
  b+=L(sx,38,sx,318,ST,{sw:5});
  const st=(y,s,l)=>R(sx-62,y,124,40,'var(--card)',{st:ST,sw:1.6,rx:8})+T(sx,y+17,s,{fs:13,a:'middle',w:700})+T(sx,y+32,l,{fs:11,a:'middle',fill:'var(--mute)'});
  const bl=(y,c,n,s,add)=>L(sx+4,y-14,bx-3,y+8,'var(--mute)',{arr:1})+R(bx,y-6,bw,58,c,{op:.16,rx:8,st:c})+T(bx+10,y+14,n,{fs:13,w:700})+T(bx+10,y+31,s,{fs:11.5})+T(bx+10,y+46,'adds '+add,{fs:11.5,w:600})+L(bx,y+44,sx+14,y+64,c,{sw:2.4,arr:1})+'<circle cx="'+r1(sx)+'" cy="'+(y+66)+'" r="9" fill="var(--card)" stroke="'+c+'" stroke-width="2"/>'+T(sx,y+71,'+',{fs:15,a:'middle',w:700});
  b+=st(4,v(['1','0']),'row of "the"')+bl(64,AT,'attention',w<420?'reads earlier tokens':'reads this token and the earlier ones',v(t.average))+st(146,v(t.after_attention),'the sum so far')+bl(206,FF,'feed-forward',w<420?'this token alone':'works on this token alone',v([t.ffn_adds[0],0]))+st(288,v(t.end),'to the next block');
  put(f,w,332,b,'One block: attention and the feed-forward layer each add a vector to the stream')}

// 5. the whole trip
function trip(i){const f=el('l0-trip');if(!f)return;const w=W(f),nw=w<460,n=8,x0=nw?40:58,x1=w-(nw?44:62),g=(x1-x0)/n,y=74,h=78;let b='';
  const lit=k=>i===0?0:i===1||i===2?k===0:i===3?k>0&&k<4:i===4?k>3:0,past=k=>i>=5||(i===3&&k===0)||(i===4&&k<4);
  b+=T(4,16,'"… so Tim threw the"',{fs:12.5,w:600});b+=L(20,y+h/2,x1+16,y+h/2,ST,{sw:5});
  b+=R(4,y+16,nw?28:42,46,i===0?ST:'var(--card)',{st:ST,sw:1.6,rx:6})+T(nw?18:25,y+43,'row',{fs:11.5,a:'middle',fill:i===0?'#fff':'var(--ink)',w:600});
  for(let k=0;k<n;k++){const x=x0+k*g+2,on=lit(k),pa=past(k),oa=on&&i!==2,of=on&&i!==1;
    b+=R(x,y,g-5,h/2-7,AT,{op:oa?1:pa?.45:.16})+R(x,y+h/2+7,g-5,h/2-7,FF,{op:of?1:(pa||(i===2&&k===0))?.45:.16});b+=T(x+(g-5)/2,y+h+16,String(k+1),{fs:11.5,a:'middle',w:on?700:400,fill:on?'var(--ink)':'var(--mute)'})}
  b+=T(x0,y-10,'attention',{fs:11.5,fill:AT,w:600})+T(x0,y+h+34,'feed-forward',{fs:11.5,fill:FF,w:600})+T(x1,y+h+34,'blocks 1 to 8',{fs:11.5,a:'end',fill:'var(--mute)'});
  b+=R(x1+4,y+16,nw?36:52,46,i>=5?OUT:'var(--card)',{st:OUT,sw:1.6,rx:6})+T(x1+4+(nw?18:26),y+43,'scores',{fs:nw?11:12,a:'middle',fill:i>=5?'#fff':'var(--ink)',w:600});
  const yl=y+h+52,LN=[D.len[0],D.att1,D.len[1],D.len[4],D.len[8]][i];
  if(i<5){b+=T(4,yl+12,i===1?'length of what attention adds':'length of the vector so far',{fs:12,fill:'var(--mute)'})+R(4,yl+20,(w-70)*LN/90,18,i===1?AT:ST,{op:.85})+T(10+(w-70)*LN/90,yl+34,String(LN),{fs:12,w:600})}
  else D.logits.slice(0,3).forEach((q,k)=>{const yy=yl+k*24,P=D.top.find(t=>t[0]===q[0]);b+=T(52,yy+14,w_(q[0]),{fs:12.5,a:'end',w:600})+R(60,yy+1,(w-190)*P[1]/.5,17,k?'var(--mute)':OUT,{op:.85})+T(66+(w-190)*P[1]/.5,yy+14,pc(P[1])+'  (score '+q[1].toFixed(2)+')',{fs:11.5})});
  if(i===6)b+=T(w-4,16,'→ "bone", then again',{fs:12.5,a:'end',w:600,fill:OUT});
  put(f,w,yl+76,b,'The last token\'s vector through robin, step '+(i+1))}
const tr=el('l0-trip-card')?RD.anim({card:'l0-trip-card',ctl:'l0-trip-ctl',n:7,ms:4400,label:'Step',list:'sx-l0-trip',draw:trip}):null;

// 6a. the lens, block by block
function lens(){const f=el('l0-lens');if(!f)return;const w=W(f),nw=w<460,rh=31,x0=nw?52:70,xr=w-(nw?56:84),g=(xr-x0)/3,top=36;let b=T(2,14,'after',{fs:11.5,fill:'var(--mute)'})+T(x0,14,'first three guesses',{fs:11.5,fill:'var(--mute)'})+T(w-4,14,nw?'rank':'rank of "bone"',{fs:11.5,a:'end',fill:'var(--mute)'});
  D.lens.forEach((l,i)=>{const y=top-12+i*rh;b+=T(2,y+18,i?'block '+i:'the row',{fs:nw?11:12,w:600});
    l.top.forEach((t,k)=>{const n=w_(t[0]),c=n==='bone'?ST:n==='ball'?'var(--c5)':'var(--mute)',s=n==='bone'||n==='ball';b+=R(x0+k*g,y,g-4,rh-4,c,{op:s?.24+.5*t[1]:.1,rx:4});b+=T(x0+k*g+6,y+18,n+(t[1]>=.005?' '+pc(t[1]).replace(/\.\d/,''):''),{fs:nw?11:12,w:s?700:400})});
    b+=T(w-4,y+18,l.rank.toLocaleString('en-GB'),{fs:12,a:'end',w:600})});
  put(f,w,top-12+9*rh,b,'The logit lens on robin after each block')}
// 6b. who pushes where
let thing='bone';
function push(){const f=el('l0-push'),s=el('l0-pushs');if(!f)return;if(s&&!s.options.length){Object.keys(D.push).forEach(k=>{const o=document.createElement('option');o.textContent=k;s.appendChild(o)});s.value=thing;s.onchange=()=>{thing=s.value;push()}}
  const P=D.push[thing],w=W(f),rh=19,x0=78,mx=Math.max(...P.parts.map(p=>Math.abs(p[2])),1),cx=x0+(w-x0)/2,sc=(w-x0)/2-40;let b=T(cx-8,13,'← towards "ball"',{fs:11.5,a:'end',fill:'var(--mute)'})+T(cx+8,13,'towards "'+thing+'" →',{fs:11.5,fill:'var(--mute)'});
  [[0,'s',P.s]].concat(P.parts).forEach((p,i)=>{const y=22+i*rh,v=p[2],x=v>0?cx:cx+v/mx*sc,c=p[1]==='s'?ST:p[1]==='a'?AT:FF;b+=T(x0-6,y+13,p[1]==='s'?'starting row':p[0]+(p[1]==='a'?' attention':' feed-fwd'),{fs:11,a:'end'});b+=R(x,y+2,Math.max(1,Math.abs(v)/mx*sc),rh-5,c,{op:.85})+T(v>0?x+v/mx*sc+4:x-4,y+13,(v>0?'+':'−')+Math.abs(v).toFixed(2),{fs:11,a:v>0?'start':'end'})});
  b+=L(cx,18,cx,22+17*rh,'var(--ink)');put(f,w,26+17*rh,b,'Each part\'s push for '+thing);
  const q=el('l0-pusht'),g=v=>(v<0?'−':'+')+Math.abs(v).toFixed(2);if(q)q.textContent='Added up: starting row '+g(P.s)+', attention '+g(P.a)+', feed-forward '+g(P.f)+'; the final gap between the two scores is '+g(P.gap)+'.'}
// 6c. plain lens and translator, robin and the guest
function agree(){const f=el('l0-agree');if(!f)return;const w=W(f),h=322,x0=40,x1=w-12,y0=48,y1=h-44,X=u=>x0+(x1-x0)*u,Y=v=>y1-(y1-y0)*v;let b='';
  [0,.25,.5,.75,1].forEach(v=>{b+=L(x0,Y(v),x1,Y(v))+T(x0-6,Y(v)+4,v*100+'%',{fs:11,a:'end',fill:'var(--mute)'})+T(X(v),y1+16,v*100+'%',{fs:11,a:v===1?'end':'middle',fill:'var(--mute)'})});
  const S=[[D.robin.trans,ST,'5 4'],[D.robin.plain,ST,''],[D.guest.trans,'var(--c5)','5 4'],[D.guest.plain,'var(--c5)','']];
  S.forEach(s=>{const n=s[0].length-1;b+='<path d="'+s[0].map((v,i)=>(i?'L':'M')+r1(X(i/n))+','+r1(Y(v))).join('')+'" fill="none" stroke="'+s[1]+'" stroke-width="2.4"'+(s[2]?' stroke-dasharray="'+s[2]+'"':'')+'/>'});
  [['robin, plain lens',ST,''],['robin, translator',ST,'5 4'],['guest, plain lens','var(--c5)',''],['guest, translator','var(--c5)','5 4']].forEach((q,i)=>{const x=x0+(i%2)*(x1-x0)/2,y=10+(i>>1)*17;b+=L(x,y,x+24,y,q[1],{sw:2.4,d:q[2]})+T(x+30,y+4,q[0],{fs:11.5,w:600})});
  b+=T((x0+x1)/2,h-8,'how far through the blocks',{fs:11.5,a:'middle',fill:'var(--mute)'});put(f,w,h,b,'Share of tokens where the early reading matches the final first guess')}
const all=()=>{rows();head();hide();ffn();block();lens();push();agree()};
{const o=el('l0-other');if(o&&o.addEventListener)o.addEventListener('toggle',()=>{if(o.open)agree()})}
RD.onRender(all,'t-read');RD.onResize(()=>{all();if(tr)tr.redraw()},'t-read');
})();
